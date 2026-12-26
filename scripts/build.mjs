#!/usr/bin/env node
// Compila las fuentes SCSS de src/ y escribe el CSS del tema en hades/.
//
//   node scripts/build.mjs                 → escribe en hades/
//   node scripts/build.mjs --salida DIR    → escribe en DIR/ (misma estructura que hades/)
//   node scripts/build.mjs --solo gtk-3.0  → solo ese componente (cinnamon, gnome-shell…)
//
// Cada archivo se genera en tres pasos, los mismos con los que se hizo el CSS original:
//   1. Dart Sass, estilo `expanded`, sin mapa de fuentes ni `@charset`.
//   2. Prettier 2.8.8 con el analizador `css` y sus opciones por defecto. El CSS de hades
//      pasó por Prettier después de compilarse (valores y selectores largos partidos en
//      varias líneas); sin este paso Sass los escribe en una sola línea.
//   3. La línea `/*# sourceMappingURL=… */` que añadió Sass al compilar el original, y
//      detrás, si lo hay, el anexo de reglas añadidas a mano después de esa línea.
// El resultado tiene que ser idéntico byte a byte al CSS versionado; lo comprueba
// `pnpm check` (y la CI).

import { mkdirSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import prettier from "prettier";
import * as sass from "sass";

const RAIZ = resolve(dirname(fileURLToPath(import.meta.url)), "..");

// entrada:  punto de entrada SCSS.
// anexo:    reglas añadidas a mano tras la línea sourceMappingURL (opcional).
// salidas:  archivos generados; las variantes oscuras salen de la misma fuente y solo
//           cambia el nombre del mapa en su línea sourceMappingURL.
const OBJETIVOS = [
  {
    entrada: "src/cinnamon/cinnamon.scss",
    salidas: ["cinnamon/cinnamon.css", "cinnamon/cinnamon-dark.css"],
  },
  {
    entrada: "src/gnome-shell/gnome-shell.scss",
    anexo: "src/gnome-shell/_hades-ajustes-rapidos.scss",
    salidas: ["gnome-shell/gnome-shell.css"],
  },
  {
    entrada: "src/gtk-3.0/gtk.scss",
    salidas: ["gtk-3.0/gtk.css", "gtk-3.0/gtk-dark.css"],
  },
  {
    entrada: "src/gtk-4.0/gtk.scss",
    anexo: "src/gtk-4.0/_hades-nautilus.scss",
    salidas: ["gtk-4.0/gtk.css", "gtk-4.0/gtk-dark.css"],
  },
];

function compilar(ruta) {
  const { css } = sass.compile(join(RAIZ, ruta), {
    style: "expanded",
    sourceMap: false, // equivale a --no-source-map
    charset: false, // equivale a --no-charset: sin @charset ni BOM
    loadPaths: [join(RAIZ, "src")],
  });
  return prettier.format(css, { parser: "css" });
}

function opcion(argv, nombre) {
  const i = argv.indexOf(nombre);
  if (i === -1) return undefined;
  if (!argv[i + 1]) throw new Error(`${nombre} necesita un valor`);
  return argv[i + 1];
}

const argv = process.argv.slice(2);
const destino = resolve(opcion(argv, "--salida") ?? join(RAIZ, "hades"));
const solo = opcion(argv, "--solo");
const objetivos = solo ? OBJETIVOS.filter((o) => o.entrada.split("/")[1] === solo) : OBJETIVOS;
if (objetivos.length === 0) throw new Error(`componente desconocido: ${solo}`);
let total = 0;
for (const { entrada, anexo, salidas } of objetivos) {
  const principal = compilar(entrada);
  const extra = anexo ? `\n${compilar(anexo)}` : "";
  for (const salida of salidas) {
    const mapa = `/*# sourceMappingURL=${salida.split("/").pop()}.map */`;
    const archivo = join(destino, salida);
    mkdirSync(dirname(archivo), { recursive: true });
    writeFileSync(archivo, `${principal}\n${mapa}\n${extra}`);
    total += 1;
  }
}
console.log(`✔ ${total} archivos CSS generados en ${destino}`);
