# Changelog

Todos los cambios notables de este proyecto se documentan en este archivo.

El formato se basa en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/)
y este proyecto se adhiere al [Versionado Semántico](https://semver.org/lang/es/).

## [Unreleased]

### Cambiado
- El CSS de GTK 3, GTK 4, GNOME Shell y Cinnamon se genera desde fuentes SCSS en `src/`
  (`pnpm build`, con Dart Sass y Prettier fijados): una paleta con los 421 colores del tema
  y un parcial por sección. El CSS generado es **idéntico byte a byte** al anterior, así que
  el aspecto no cambia. Se sigue versionando en `hades/`. Detalles en
  `docs/migracion-scss.md`.

### Añadido
- `scripts/comparar-css.py`: compara dos CSS byte a byte, línea a línea y regla a regla, y
  comprueba `hades/` contra la línea base (`scripts/scss-linea-base.json`).
- `scripts/medir-carga.py` (`pnpm bench`): tiempo de análisis del CSS de GTK 3 y GTK 4.
- CI: job «Compilar SCSS y comprobar», que falla si el CSS versionado no coincide con el
  que generan las fuentes o con la línea base.

### Corregido
- GNOME Shell: el menú de ajustes rápidos (GNOME 43+) no tenía margen a los lados
  porque heredaba `padding: 15px 0` de los menús; ahora tiene 18 px como en GNOME 46.
- GNOME Shell: los botones de ese menú saltaban al pasar el ratón (el estado
  `:hover`/`:focus`/`:active` añadía un borde de 1 px); el borde ya no cambia y el
  cambio se suaviza en 150 ms.
- GTK 4 / Nautilus: `* { padding: 0 }` anulaba los rellenos propios de Nautilus y los
  archivos quedaban pegados a los bordes; se restauran sus valores (18 px en la vista
  de iconos, 6 px por elemento, 24/16 px en la vista de lista).

Ningún color cambia.

## [1.0.0] - 2026-11-29

### Añadido

- Primera versión pública del tema GTK `hades`, basado en Sweet-Dark de
  Eliver Lara.
- Soporte para GTK 2, GTK 3, GTK 4 / libadwaita, GNOME Shell, Cinnamon,
  Metacity y Xfwm4.
- Script `install.sh` para instalar el tema a nivel de usuario, con la opción
  `--apply` para activarlo en GNOME.
- Validación automática de la estructura del tema y de las referencias CSS.
- CI con ShellCheck y Gitleaks.
- Workflow de release que publica `hades-gtk-theme.tar.xz` y `SHA256SUMS`.

[Unreleased]: https://github.com/Hades0413/hades-gtk-theme/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/Hades0413/hades-gtk-theme/releases/tag/v1.0.0
