#!/usr/bin/env python3
"""Mide cuánto tarda GTK en analizar el CSS del tema (GTK 3 y GTK 4).

Para cada archivo carga N veces la hoja con `Gtk.CssProvider.load_from_path` (un
proveedor nuevo en cada carga) y da la mediana, el mínimo y el máximo en ms. GTK 3 y
GTK 4 no pueden cargarse en el mismo proceso, así que cada versión se mide en un
subproceso aparte.

Necesita PyGObject con GTK 3 y GTK 4 (paquetes del sistema). No abre ventanas ni
cambia el tema del escritorio: solo analiza los archivos.

Uso:
  /usr/bin/python3 -I scripts/medir-carga.py [-n 15] [--tema DIR]
  pnpm bench
"""

from __future__ import annotations

import argparse
import json
import statistics
import subprocess
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ARCHIVOS = {
    "3.0": ["gtk-3.0/gtk.css", "gtk-3.0/gtk-dark.css"],
    "4.0": ["gtk-4.0/gtk.css", "gtk-4.0/gtk-dark.css"],
}


def medir_en_este_proceso(
    version: str, rutas: list[Path], n: int
) -> dict[str, list[float]]:
    import gi  # solo existe en el Python del sistema

    gi.require_version("Gtk", version)
    from gi.repository import Gtk

    if version == "4.0":
        Gtk.init()
    resultados: dict[str, list[float]] = {}
    for ruta in rutas:
        tiempos = []
        # una carga de calentamiento (caché de disco, inicialización perezosa de GTK)
        Gtk.CssProvider().load_from_path(str(ruta))
        for _ in range(n):
            proveedor = Gtk.CssProvider()
            inicio = time.perf_counter()
            proveedor.load_from_path(str(ruta))
            tiempos.append((time.perf_counter() - inicio) * 1000)
        resultados[str(ruta)] = tiempos
    return resultados


def main() -> int:
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    p.add_argument(
        "-n", type=int, default=15, help="cargas por archivo (por defecto 15)"
    )
    p.add_argument(
        "--tema", type=Path, default=RAIZ / "hades", help="directorio del tema"
    )
    p.add_argument("--json", action="store_true", help="salida en JSON")
    p.add_argument("--hijo", choices=ARCHIVOS, help=argparse.SUPPRESS)
    args = p.parse_args()

    if args.hijo:
        rutas = [args.tema / r for r in ARCHIVOS[args.hijo]]
        print(json.dumps(medir_en_este_proceso(args.hijo, rutas, args.n)))
        return 0

    filas = []
    for version in ARCHIVOS:
        cmd = [
            sys.executable,
            "-I",
            __file__,
            "--hijo",
            version,
            "-n",
            str(args.n),
            "--tema",
            str(args.tema),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if proc.returncode != 0:
            print(f"ERROR al medir GTK {version}:\n{proc.stderr}", file=sys.stderr)
            return 1
        ultima = proc.stdout.strip().splitlines()[-1]
        for ruta, tiempos in json.loads(ultima).items():
            filas.append(
                {
                    "gtk": version,
                    "archivo": Path(ruta).relative_to(args.tema.resolve()).as_posix()
                    if Path(ruta).is_relative_to(args.tema.resolve())
                    else ruta,
                    "cargas": len(tiempos),
                    "mediana_ms": round(statistics.median(tiempos), 1),
                    "min_ms": round(min(tiempos), 1),
                    "max_ms": round(max(tiempos), 1),
                }
            )

    if args.json:
        print(json.dumps(filas, indent=2, ensure_ascii=False))
        return 0
    print(
        f"Tiempo de análisis con Gtk.CssProvider.load_from_path ({args.n} cargas por archivo)"
    )
    print(f"{'archivo':<24} {'mediana':>9} {'mín':>8} {'máx':>8}")
    for f in filas:
        print(
            f"{f['archivo']:<24} {f['mediana_ms']:>7.1f}ms {f['min_ms']:>6.1f}ms {f['max_ms']:>6.1f}ms"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
