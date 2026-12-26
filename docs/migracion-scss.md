# Migración del CSS a SCSS

Los CSS de GTK 3, GTK 4, GNOME Shell y Cinnamon pasan a generarse desde fuentes SCSS en
`src/`. En esta fase se convirtió **el CSS que había**, regla a regla, sin partir de las
fuentes de Sweet. El objetivo: que el CSS generado sea **idéntico byte a byte** al anterior.
No se quitó ni se reordenó nada.

## Resultado: verificación línea por línea

Los 7 archivos salen **idénticos byte a byte** (criterio 1: mismo sha256 y `cmp` sin
diferencias). No hizo falta recurrir al criterio 2 en ningún archivo.

| Archivo (`hades/…`) | Líneas originales | Líneas generadas | sha256 original | sha256 generado | ¿Idéntico? | Colores en variables | Parciales | Escapes |
| --- | ---: | ---: | --- | --- | :---: | ---: | ---: | --- |
| `cinnamon/cinnamon.css` | 2 116 | 2 116 | `feea60bf6eb2a8e1b396a5db4ca8559527f828516ad9d6c0524050ea338898b3` | `feea60bf6eb2a8e1b396a5db4ca8559527f828516ad9d6c0524050ea338898b3` | ✅ byte a byte | 70 | 6 | 0 |
| `cinnamon/cinnamon-dark.css` | 2 116 | 2 116 | `a03b5083dfbc83119123203f6afee82c93f8b1cd038a3a4cf3d982d2f9e0e52f` | `a03b5083dfbc83119123203f6afee82c93f8b1cd038a3a4cf3d982d2f9e0e52f` | ✅ byte a byte | (misma fuente) | (misma fuente) | 0 |
| `gnome-shell/gnome-shell.css` | 2 715 | 2 715 | `d5e4b62fb65c5d582c595301d33cc5b1fec71f755382feca3af17c36369345d9` | `d5e4b62fb65c5d582c595301d33cc5b1fec71f755382feca3af17c36369345d9` | ✅ byte a byte | 94 | 41 + 1 anexo | 0 |
| `gtk-3.0/gtk.css` | 9 379 | 9 379 | `797702b1b10fb56cc33b5dd65359b1d9dd18032d66cce7bc430a02d4f1288b2a` | `797702b1b10fb56cc33b5dd65359b1d9dd18032d66cce7bc430a02d4f1288b2a` | ✅ byte a byte | 317 | 71 | 33 declaraciones + 108 `@define-color` |
| `gtk-3.0/gtk-dark.css` | 9 379 | 9 379 | `ce3fef152c81df7015fb4080a8a54934b6a44f32de30dba64653d75fece1ab69` | `ce3fef152c81df7015fb4080a8a54934b6a44f32de30dba64653d75fece1ab69` | ✅ byte a byte | (misma fuente) | (misma fuente) | (misma fuente) |
| `gtk-4.0/gtk.css` | 10 027 | 10 027 | `4375707300eb21626cbbdd8cb4d41ac450f9920e51c0e59166709a14ab8e10d7` | `4375707300eb21626cbbdd8cb4d41ac450f9920e51c0e59166709a14ab8e10d7` | ✅ byte a byte | 308 | 73 + 1 anexo | 36 declaraciones + 108 `@define-color` |
| `gtk-4.0/gtk-dark.css` | 10 027 | 10 027 | `0f83922d2b71118c64962b1fc54a332afb82bd214b4e499ed56ed092a96430ca` | `0f83922d2b71118c64962b1fc54a332afb82bd214b4e499ed56ed092a96430ca` | ✅ byte a byte | (misma fuente) | (misma fuente) | (misma fuente) |

- **Colores en variables:** número de literales de color distintos del componente que ahora son
  variables de `src/_palette.scss`. La paleta compartida tiene **421** variables, sin valores
  repetidos. Ningún literal de color queda fuera de la paleta, salvo los que están dentro de
  comentarios `/* */`, que se copian tal cual.
- **Parciales:** archivos de `secciones/`, uno por sección del CSS. El anexo son las reglas
  añadidas a mano tras la línea `sourceMappingURL` (ver abajo).
- Cómo repetirlo: `mise exec -- pnpm check` compila en `build/css/` y compara con `hades/`
  (`scripts/comparar-css.py --directorios`) y con la línea base
  (`scripts/comparar-css.py --linea-base scripts/scss-linea-base.json`).

La línea base (sha256, líneas, reglas y bytes de cada CSS antes de migrar) está en
[`scripts/scss-linea-base.json`](../scripts/scss-linea-base.json). Se guardó antes de tocar
nada.

## Proceso

1. Línea base y `scripts/comparar-css.py`, en un commit propio.
2. Conversión componente a componente, cada uno en su commit: Cinnamon, GNOME Shell, GTK 3 y
   GTK 4. Tras cada uno se compiló y se comparó con el original byte a byte, y no se pasó al
   siguiente hasta tener 0 diferencias.
3. La conversión se hizo con un script de un solo uso que no forma parte del repo. El script
   parte el CSS en elementos de primer nivel y extrae los colores a la paleta. También divide
   el resultado por los comentarios de sección y reproduce el agrupado (ver abajo). Lo que
   prueba que el resultado es correcto es la comparación byte a byte, no el script.

## Estructura

```text
src/
├── _palette.scss                    # 421 colores: fondos, texto, acento, bordes, estados, transparencias
├── cinnamon/cinnamon.scss           # entrada → cinnamon.css y cinnamon-dark.css
│   └── secciones/_001-….scss        # 6 parciales
├── gnome-shell/gnome-shell.scss     # entrada → gnome-shell.css
│   ├── secciones/                   # 41 parciales (/* Buttons */, /* Slider */…)
│   └── _hades-ajustes-rapidos.scss  # reglas añadidas a mano al final
├── gtk-3.0/gtk.scss                 # entrada → gtk.css y gtk-dark.css
│   └── secciones/                   # 71 parciales (colores con nombre + una por sección)
└── gtk-4.0/gtk.scss                 # entrada → gtk.css y gtk-dark.css
    ├── secciones/                   # 73 parciales
    └── _hades-nautilus.scss         # rellenos de Nautilus añadidos a mano al final
```

- Cada entrada carga sus secciones con `@use`, **en el orden del CSS**. Cada parcial carga la
  paleta con `@use "palette" as *`; `build.mjs` usa `src/` como ruta de carga.
- GTK 3 y GTK 4 **no comparten parciales** en esta fase. Se parecen mucho, pero compartir
  partes habría complicado la verificación byte a byte.
- Las variantes oscuras (`gtk-dark.css`, `cinnamon-dark.css`) salen de la misma fuente. Solo
  cambia su línea `sourceMappingURL`. No se convirtieron en `@import`: eso queda para más
  adelante.

## Cómo se genera cada archivo (`scripts/build.mjs`)

1. **Dart Sass 2.3.0**, estilo `expanded`, `sourceMap: false` (equivale a `--no-source-map`)
   y `charset: false` (sin `@charset`).
2. **Prettier 2.8.8** (analizador `css`, opciones por defecto). El CSS original **había pasado
   por Prettier** después de compilarse. Se comprobó que los 4 CSS no cambian al formatearlos
   con Prettier 2.8.8 (con la 3.x sí cambian). Prettier es quien parte los valores largos en
   varias líneas (`linear-gradient(\n    to bottom,\n    …\n  )`: unos 145 en cada CSS de GTK)
   y los selectores de más de 80 columnas (2 en GNOME Shell). Dart Sass siempre los escribe en
   una línea y no hay forma de evitarlo desde el SCSS: así que este paso es el que permite el
   byte a byte. Prettier va fijado como dependencia de desarrollo, igual que Sass.
3. **La línea `/*# sourceMappingURL=<archivo>.map */`**. Sass la añadía al compilar el
   original. Con `--no-source-map` no la escribe, y además Dart Sass elimina cualquier
   comentario que empiece por `/*# sourceMappingURL=`. Por eso `build.mjs` la añade tal como
   estaba, precedida de una línea en blanco. En GNOME Shell y GTK 4 esa línea está **en medio**
   del archivo: detrás van reglas añadidas a mano. Esas reglas están en su anexo
   (`_hades-ajustes-rapidos.scss`, `_hades-nautilus.scss`); se compilan aparte y se añaden
   tras la línea, como en el original.

## Detalles para que el CSS salga idéntico

### Reglas seguidas, sin línea en blanco: `&` y `@at-root`

Dart Sass deja una línea en blanco después de cada regla de primer nivel y de todo lo que se
genera dentro de ella. El original no tiene línea en blanco entre reglas que venían anidadas
en las fuentes de Sweet. Para reproducir esos grupos, la primera regla de cada grupo es la
regla padre y las siguientes se anidan dentro de ella:

- con **`&`** si su selector deriva del padre (`&:hover`, `& > check`, `&:focus, &:hover`);
- con **`@at-root`** si no deriva. Una regla `@at-root` no puede tener hermanas detrás: Sass
  añadiría una línea en blanco. Así que estas reglas se **encadenan**, cada una dentro de la
  anterior. Se escriben con la misma sangría que el CSS y sus llaves se cierran juntas al final
  del grupo (`}}} // fin del grupo encadenado con @at-root (3 reglas)`);
- un comentario dentro de un grupo va en `@at-root { /* … */ }`, para que salga entre las
  reglas y no dentro de la regla padre.

### Construcciones de GTK y St

| Construcción | Qué hace Sass | Cómo queda |
| --- | --- | --- |
| Valores con `@nombre` (`@STRAWBERRY_300`, `alpha(@theme_fg_color, 0.03)`) | error de sintaxis | escapado como cadena: `#{"alpha(@theme_fg_color, 0.03)"}` |
| `alpha(currentColor, 0.3)` | lo toma por su función `alpha()` (1 argumento): error | escapado |
| `mix(@theme_base_color, #000000, 0.35)` | lo toma por `mix()` de Sass: error | escapado; el color va interpolado: `#{"1px solid mix(@theme_base_color, #{$negro}, 0.35)"}` |
| `opacity(…)` (GTK 4) | función propia de Sass | escapado |
| `1/0` en `border-image` | lo escribe `1 / 0` | escapado |
| `@define-color nombre valor;` | at-regla desconocida: la deja tal cual | sus colores van interpolados: `@define-color theme_bg_color #{$fondo};`. Para `rgba(0, 0, 0, 0)` y `#000` se usa `#{"" + $color}`: Sass avisa al interpolar un color que tiene nombre CSS (`transparent`, `black`) |
| `shade()`, `-gtk-icontheme()`, `-gtk-scaled()`, `-gtk-gradient()`, `image()`, `url("assets/…")` | funciones que Sass no conoce: las deja tal cual | sin escapar; sus colores pasan a variables |
| propiedades `-gtk-*`, `-st-*`, `-arrow-*`; unidades `turn`, `em`, `pt` | las deja tal cual | sin escapar |

Escapes por archivo:

- **GTK 3**: 33 declaraciones escapadas (25 con `@nombre`, 10 con `alpha()`, 2 con `mix()` y
  1 con barra; algunas tienen más de un motivo) y 108 `@define-color` con color interpolado.
- **GTK 4**: 36 declaraciones (25 con `@nombre`, 12 con `alpha()`, 2 con `mix()`, 1 con
  `opacity()` y 1 con barra) y 108 `@define-color`.
- **GNOME Shell y Cinnamon**: ninguno.

`lighter()`, `darker()`, `-gtk-recolor()` y `cross-fade()` no aparecen en ningún CSS del tema.

### Colores

- Sass conserva la grafía de un color literal que no se modifica: `#C3C7D1` sigue saliendo
  `#C3C7D1` y `rgba(0, 0, 0, 0.5)` sigue siendo `rgba()`. Por eso las variables guardan el
  literal tal cual.
- Un mismo color escrito de dos formas son **dos variables**: `$texto` (`#c3c7d1`) y
  `$texto-mayus` (`#C3C7D1`); `$blanco` (`#ffffff`) y `$blanco-corto` (`#fff`).
- Nombres: el papel del color en GTK cuando lo tiene (`theme_fg_color` → `$texto`,
  `theme_selected_bg_color` → `$acento`, `borders` → `$borde`, `error_color` → `$error`…). Si
  no, el nombre de la paleta de elementary que define el propio CSS (`STRAWBERRY_500` →
  `$fresa-500`). Si tampoco, su grupo y su valor (`$fondo-1c1f2e`, `$gris-98abb2`). Las
  variantes `rgba` llevan `-a<opacidad en %>` (`$texto-a30`, `$negro-a50`).
- Grupos en `_palette.scss`: fondos (57), texto, blanco, negro y grises claros (55), acento y
  tonos cálidos (11), bordes (12), estados y paleta de elementary (102) y transparencias (184).

### Comentarios

Los comentarios `/* */` se copian tal cual. En un comentario de varias líneas, Dart Sass
recoloca las líneas 2 y siguientes según la columna de la primera. Por eso la primera línea se
deja en su columna original y el resto se copia sin tocar.

## Tiempo de carga (`scripts/medir-carga.py`)

Se mide `Gtk.CssProvider.load_from_path`, mediana de 51 cargas por archivo, con
`/usr/bin/python3 -I` y PyGObject del sistema (Ubuntu 24.04). Son dos tandas, en ms:

| Archivo | Original (`main`) | Generado (`refactor/scss`) |
| --- | --- | --- |
| `gtk-3.0/gtk.css` | 36,3 · 40,1 | 36,0 · 32,3 |
| `gtk-3.0/gtk-dark.css` | 33,0 · 36,7 | 35,8 · 34,5 |
| `gtk-4.0/gtk.css` | 31,8 · 32,0 | 31,7 · 32,0 |
| `gtk-4.0/gtk-dark.css` | 31,3 · 30,6 | 35,4 · 28,9 |

Los bytes son idénticos, así que las diferencias son ruido de medida (± 5 ms entre tandas). La
referencia para fases futuras: **≈ 30–36 ms con GTK 3 y ≈ 29–32 ms con GTK 4**; los mínimos
son ≈ 30 ms y ≈ 27 ms. Son menos que los 70–100 ms del diagnóstico del plan, que se midieron de
otra forma; para comparar en el futuro, usar siempre este script (`mise exec -- pnpm bench`).

## Pendiente para decidir

- **Selector sospechoso en GNOME Shell** (se conserva tal cual):
  `.message-list-section-close:focus > StIcon .message-list-section-close:active > StIcon`.
  Parece una coma perdida al formatear (`…:focus > StIcon, …:active > StIcon`). Tal como está,
  esa parte del selector no se aplica nunca.
- **`gtk-dark.css` como `@import`** y **quitar lo que no se usa** (Cinnamon, Xfwm4/Metacity,
  estilos de otras apps y escritorios): fuera de esta fase, como se acordó.
- **Compartir parciales entre GTK 3 y GTK 4**, ahora que la verificación existe.
- **Prettier 2.8.8** es una versión antigua. Es la que reproduce el formato actual. Si algún
  día se acepta que cambie el formato del CSS (no su contenido), se podría quitar o actualizar.
