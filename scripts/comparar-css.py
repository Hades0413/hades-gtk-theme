#!/usr/bin/env python3
"""Compara hojas de estilo CSS línea por línea para la migración a SCSS.

Criterios, del más estricto al más laxo:

  1. Idéntico byte a byte (sha256 y comparación byte a byte, como `cmp`).
     Es el criterio que se exige.
  2. Idéntico línea a línea tras normalizar solo los espacios al final de
     línea y las líneas en blanco. Se informa de cada línea que falta, sobra
     o cambia, con su número de línea en cada archivo.
  3. Diagnóstico regla a regla (selector → declaraciones, en orden), para
     localizar dónde está una diferencia.

Usos:

  comparar-css.py ORIGINAL GENERADO
      Compara dos archivos.
  comparar-css.py --directorios DIR_ORIGINAL DIR_GENERADO
      Compara todos los .css de DIR_ORIGINAL con los de DIR_GENERADO
      (misma ruta relativa).
  comparar-css.py --linea-base scripts/scss-linea-base.json
      Comprueba que los CSS de hades/ siguen teniendo el sha256, el número de
      líneas y de reglas guardados en la línea base.
  comparar-css.py --generar-linea-base scripts/scss-linea-base.json
      Guarda la línea base de los CSS actuales de hades/.

Sale con código 0 solo si no hay ninguna diferencia. Con `--criterio 2` se
acepta como igual un par que cumple el criterio 2 (aunque no el 1).

Solo usa la biblioteca estándar.
"""

from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
TEMA = RAIZ / "hades"
MAX_DIFERENCIAS = 200  # líneas de detalle por criterio, para no inundar la salida


# ---------------------------------------------------------------------------
# Análisis mínimo de CSS (para contar reglas y para el criterio 3)
# ---------------------------------------------------------------------------


@dataclass
class Regla:
    """Un bloque `preludio { ... }` con sus declaraciones en orden."""

    preludio: str
    linea: int
    declaraciones: list[str] = field(default_factory=list)
    contexto: str = ""  # at-regla que la contiene (p. ej. @keyframes), si la hay

    @property
    def clave(self) -> str:
        return f"{self.contexto} {self.preludio}".strip()


def _normalizar_espacios(texto: str) -> str:
    return " ".join(texto.split())


def analizar_css(texto: str) -> tuple[list[Regla], list[str]]:
    """Devuelve las reglas (en orden) y las sentencias sueltas (`@define-color …;`).

    Ignora los comentarios. Es un analizador tolerante, pensado para CSS
    generado: no valida la sintaxis.
    """
    reglas: list[Regla] = []
    sentencias: list[str] = []
    pila: list[Regla | str] = []  # Regla abierta o nombre de at-regla con bloque
    buffer: list[str] = []
    linea = 1
    linea_inicio = 1
    i = 0
    n = len(texto)
    comillas: str | None = None
    parentesis = 0

    def contexto_actual() -> str:
        return " ".join(p for p in pila if isinstance(p, str))

    while i < n:
        c = texto[i]
        if comillas:
            buffer.append(c)
            if c == "\\" and i + 1 < n:
                buffer.append(texto[i + 1])
                i += 1
            elif c == comillas:
                comillas = None
        elif texto.startswith("/*", i):
            fin = texto.find("*/", i + 2)
            fin = n if fin < 0 else fin + 2
            linea += texto.count("\n", i, fin)
            i = fin
            continue
        elif c in "\"'":
            comillas = c
            buffer.append(c)
        elif c == "(":
            parentesis += 1
            buffer.append(c)
        elif c == ")":
            parentesis -= 1
            buffer.append(c)
        elif c == "{" and parentesis == 0:
            preludio = _normalizar_espacios("".join(buffer))
            buffer = []
            if preludio.startswith("@"):
                pila.append(preludio)
            else:
                regla = Regla(preludio, linea_inicio, contexto=contexto_actual())
                reglas.append(regla)
                pila.append(regla)
        elif c == ";" and parentesis == 0:
            sentencia = _normalizar_espacios("".join(buffer))
            buffer = []
            if sentencia:
                if pila and isinstance(pila[-1], Regla):
                    pila[-1].declaraciones.append(sentencia)
                else:
                    sentencias.append(sentencia)
        elif c == "}" and parentesis == 0:
            resto = _normalizar_espacios("".join(buffer))
            buffer = []
            if pila:
                cerrada = pila.pop()
                if resto and isinstance(cerrada, Regla):
                    cerrada.declaraciones.append(resto)
        else:
            if not c.isspace() and not "".join(buffer).strip():
                linea_inicio = linea
            buffer.append(c)
        if c == "\n":
            linea += 1
        i += 1
    return reglas, sentencias


# ---------------------------------------------------------------------------
# Datos de un archivo
# ---------------------------------------------------------------------------


@dataclass
class Huella:
    sha256: str
    lineas: int
    reglas: int
    bytes: int


def huella(datos: bytes) -> Huella:
    texto = datos.decode("utf-8")
    reglas, _ = analizar_css(texto)
    return Huella(
        sha256=hashlib.sha256(datos).hexdigest(),
        lineas=texto.count("\n") + (0 if texto.endswith("\n") or not texto else 1),
        reglas=len(reglas),
        bytes=len(datos),
    )


# ---------------------------------------------------------------------------
# Criterios
# ---------------------------------------------------------------------------


def criterio_1(a: bytes, b: bytes) -> tuple[bool, str]:
    """Byte a byte: sha256 y primera posición distinta (como `cmp`)."""
    ha, hb = hashlib.sha256(a).hexdigest(), hashlib.sha256(b).hexdigest()
    if a == b:
        return True, f"idéntico byte a byte (sha256 {ha})"
    limite = min(len(a), len(b))
    pos = next((k for k in range(limite) if a[k] != b[k]), limite)
    linea = a.count(b"\n", 0, pos) + 1
    if pos == limite:
        detalle = f"uno es prefijo del otro (fin de archivo en el byte {limite + 1})"
    else:
        detalle = f"primer byte distinto: {pos + 1}, línea {linea}"
    return (
        False,
        f"DISTINTO: sha256 {ha} ≠ {hb}; {detalle}; tamaños {len(a)} y {len(b)} bytes",
    )


def _lineas_normalizadas(texto: str) -> list[tuple[int, str]]:
    """(número de línea original, línea sin espacios finales), sin líneas en blanco."""
    return [
        (num, linea.rstrip())
        for num, linea in enumerate(texto.split("\n"), start=1)
        if linea.strip()
    ]


def criterio_2(a: str, b: str) -> tuple[bool, list[str]]:
    """Línea a línea, ignorando solo espacios finales y líneas en blanco."""
    la, lb = _lineas_normalizadas(a), _lineas_normalizadas(b)
    sa, sb = [t for _, t in la], [t for _, t in lb]
    if sa == sb:
        return True, []
    salida: list[str] = []
    matcher = difflib.SequenceMatcher(a=sa, b=sb, autojunk=False)
    for op, i1, i2, j1, j2 in matcher.get_opcodes():
        if op == "equal":
            continue
        if op in ("delete", "replace"):
            for k in range(i1, i2):
                etiqueta = "cambia" if op == "replace" else "falta "
                salida.append(f"  {etiqueta} original:{la[k][0]:>6}  - {la[k][1]}")
        if op in ("insert", "replace"):
            for k in range(j1, j2):
                etiqueta = "cambia" if op == "replace" else "sobra "
                salida.append(f"  {etiqueta} generado:{lb[k][0]:>6}  + {lb[k][1]}")
    return False, salida


def criterio_3(a: str, b: str) -> tuple[bool, list[str]]:
    """Regla a regla: mismo selector y mismas declaraciones, en el mismo orden."""
    ra, sa = analizar_css(a)
    rb, sb = analizar_css(b)
    salida: list[str] = []
    if sa != sb:
        for linea in difflib.unified_diff(
            sa, sb, "original", "generado", lineterm="", n=0
        ):
            salida.append(f"  sentencias: {linea}")
    ka = [(r.clave, tuple(r.declaraciones)) for r in ra]
    kb = [(r.clave, tuple(r.declaraciones)) for r in rb]
    matcher = difflib.SequenceMatcher(a=ka, b=kb, autojunk=False)
    for op, i1, i2, j1, j2 in matcher.get_opcodes():
        if op == "equal":
            continue
        for k in range(i1, i2):
            r = ra[k]
            salida.append(
                f"  regla falta/cambia (original línea {r.linea}): {r.clave[:120]}"
            )
            if op == "replace" and j1 + (k - i1) < j2:
                otra = rb[j1 + (k - i1)]
                for linea in difflib.unified_diff(
                    r.declaraciones, otra.declaraciones, lineterm="", n=0
                ):
                    if not linea.startswith(("---", "+++", "@@")):
                        salida.append(f"      {linea}")
        for k in range(j1, j2):
            r = rb[k]
            salida.append(
                f"  regla sobra/cambia (generado línea {r.linea}): {r.clave[:120]}"
            )
    if len(ra) != len(rb):
        salida.append(f"  número de reglas: original {len(ra)}, generado {len(rb)}")
    return not salida, salida


def _imprimir_limitado(lineas: list[str]) -> None:
    for linea in lineas[:MAX_DIFERENCIAS]:
        print(linea)
    if len(lineas) > MAX_DIFERENCIAS:
        print(f"  … y {len(lineas) - MAX_DIFERENCIAS} líneas más")


def comparar(original: Path, generado: Path, criterio_aceptado: int) -> bool:
    """Compara dos archivos e imprime el informe. Devuelve True si se aceptan como iguales."""
    print(f"== {original}  ⇄  {generado}")
    if not original.is_file() or not generado.is_file():
        falta = original if not original.is_file() else generado
        print(f"  ERROR: no existe {falta}")
        return False
    a, b = original.read_bytes(), generado.read_bytes()
    ok1, msg1 = criterio_1(a, b)
    print(f"  criterio 1 (byte a byte): {msg1}")
    if ok1:
        return True
    ta, tb = a.decode("utf-8"), b.decode("utf-8")
    ok2, dif2 = criterio_2(ta, tb)
    estado2 = "idéntico" if ok2 else f"DISTINTO ({len(dif2)} líneas)"
    print(
        f"  criterio 2 (línea a línea, sin espacios finales ni líneas en blanco): {estado2}"
    )
    _imprimir_limitado(dif2)
    ok3, dif3 = criterio_3(ta, tb)
    print(f"  criterio 3 (regla a regla): {'idéntico' if ok3 else 'DISTINTO'}")
    _imprimir_limitado(dif3)
    return ok2 and criterio_aceptado >= 2


# ---------------------------------------------------------------------------
# Línea base
# ---------------------------------------------------------------------------


def css_del_tema(raiz: Path) -> list[Path]:
    return sorted(p for p in raiz.rglob("*.css") if p.is_file())


def generar_linea_base(destino: Path) -> int:
    archivos = {}
    for css in css_del_tema(TEMA):
        h = huella(css.read_bytes())
        archivos[css.relative_to(RAIZ).as_posix()] = {
            "sha256": h.sha256,
            "lineas": h.lineas,
            "reglas": h.reglas,
            "bytes": h.bytes,
        }
    datos = {
        "descripcion": (
            "Línea base de los CSS de hades/ antes de migrar a SCSS. El CSS que genera "
            "`pnpm build` debe coincidir byte a byte con estos sha256."
        ),
        "reglas": "bloques `selector { … }` (sin contar las at-reglas que los contienen)",
        "archivos": archivos,
    }
    destino.write_text(
        json.dumps(datos, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(f"Línea base guardada en {destino} ({len(archivos)} archivos)")
    return 0


def comprobar_linea_base(origen: Path) -> int:
    datos = json.loads(origen.read_text(encoding="utf-8"))
    fallos = 0
    for ruta, esperado in datos["archivos"].items():
        css = RAIZ / ruta
        if not css.is_file():
            print(f"✗ {ruta}: no existe")
            fallos += 1
            continue
        h = huella(css.read_bytes())
        diferencias = [
            f"{clave} {esperado[clave]} → {getattr(h, clave)}"
            for clave in ("sha256", "lineas", "reglas", "bytes")
            if esperado[clave] != getattr(h, clave)
        ]
        if diferencias:
            fallos += 1
            print(f"✗ {ruta}: " + "; ".join(diferencias))
        else:
            print(
                f"✓ {ruta}: idéntico byte a byte ({h.lineas} líneas, {h.reglas} reglas)"
            )
    sobrantes = {p.relative_to(RAIZ).as_posix() for p in css_del_tema(TEMA)} - set(
        datos["archivos"]
    )
    for ruta in sorted(sobrantes):
        print(f"✗ {ruta}: no está en la línea base")
        fallos += 1
    if fallos:
        print(
            f"\n{fallos} archivo(s) distintos de la línea base. Para ver cada línea: "
            "scripts/comparar-css.py <(git show main:RUTA) RUTA"
        )
        return 1
    print("\nTodos los CSS coinciden con la línea base.")
    return 0


# ---------------------------------------------------------------------------


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    p.add_argument("archivos", nargs="*", type=Path, help="ORIGINAL GENERADO")
    p.add_argument(
        "--directorios", nargs=2, type=Path, metavar=("ORIGINAL", "GENERADO")
    )
    p.add_argument("--linea-base", type=Path, metavar="JSON")
    p.add_argument("--generar-linea-base", type=Path, metavar="JSON")
    p.add_argument(
        "--criterio",
        type=int,
        choices=(1, 2),
        default=1,
        help="criterio mínimo para dar un par por igual (por defecto 1: byte a byte)",
    )
    args = p.parse_args(argv)

    if args.generar_linea_base:
        return generar_linea_base(args.generar_linea_base)
    if args.linea_base:
        return comprobar_linea_base(args.linea_base)

    pares: list[tuple[Path, Path]] = []
    if args.directorios:
        dir_a, dir_b = args.directorios
        pares = [(a, dir_b / a.relative_to(dir_a)) for a in css_del_tema(dir_a)]
        if not pares:
            print(f"ERROR: no hay archivos .css en {dir_a}")
            return 2
    elif len(args.archivos) == 2:
        pares = [(args.archivos[0], args.archivos[1])]
    else:
        p.print_usage()
        return 2

    distintos = [par for par in pares if not comparar(*par, args.criterio)]
    print()
    if distintos:
        print(f"✗ {len(distintos)} de {len(pares)} archivo(s) con diferencias")
        return 1
    print(f"✓ {len(pares)} archivo(s) sin diferencias")
    return 0


if __name__ == "__main__":
    sys.exit(main())
