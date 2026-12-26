# Hades GTK Theme

[![CI](https://github.com/Hades0413/hades-gtk-theme/actions/workflows/ci.yml/badge.svg)](https://github.com/Hades0413/hades-gtk-theme/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Hades0413/hades-gtk-theme?label=release)](https://github.com/Hades0413/hades-gtk-theme/releases/latest)
[![Licencia: GPL-3.0](https://img.shields.io/badge/licencia-GPL--3.0-blue.svg)](hades/LICENSE)

Tema GTK oscuro y personal llamado **hades**, basado en
[Sweet-Dark](https://github.com/EliverLara/Sweet) de Eliver Lara.

## Contenido

El tema se encuentra en el directorio [`hades/`](hades) e incluye:

| Componente        | Directorio           |
| ----------------- | -------------------- |
| GTK 2             | `hades/gtk-2.0/`     |
| GTK 3             | `hades/gtk-3.0/`     |
| GTK 4 / libadwaita| `hades/gtk-4.0/`     |
| GNOME Shell       | `hades/gnome-shell/` |
| Cinnamon          | `hades/cinnamon/`    |
| Metacity / Mutter | `hades/metacity-1/`  |
| Xfwm4 (Xfce)      | `hades/xfwm4/`       |

El identificador del tema es `hades`: es el nombre que se usa con `gsettings`
y el nombre del directorio dentro de `~/.local/share/themes/`.

## Requisitos

- Una distribución Linux con GNOME (probado en Ubuntu 24.04) u otro escritorio
  basado en GTK.
- Para el tema de GNOME Shell: la extensión
  [User Themes](https://extensions.gnome.org/extension/19/user-themes/).
- Opcional: [GNOME Tweaks](https://gitlab.gnome.org/GNOME/gnome-tweaks) para
  aplicarlo desde una interfaz gráfica.

## Instalación

### Desde la última release (recomendado)

Cada release publica el tarball `hades-gtk-theme.tar.xz` y el archivo
`SHA256SUMS` para verificar su integridad:

```bash
cd "$(mktemp -d)"
base="https://github.com/Hades0413/hades-gtk-theme/releases/latest/download"
curl -fsSLO "${base}/hades-gtk-theme.tar.xz"
curl -fsSLO "${base}/SHA256SUMS"
sha256sum -c SHA256SUMS

mkdir -p ~/.local/share/themes
rm -rf ~/.local/share/themes/hades
tar -xJf hades-gtk-theme.tar.xz -C ~/.local/share/themes
```

El tarball contiene un único directorio de primer nivel, `hades/`.

### Desde el código fuente

```bash
git clone https://github.com/Hades0413/hades-gtk-theme.git
cd hades-gtk-theme
./install.sh            # solo instala
./install.sh --apply    # instala y activa el tema en GNOME
```

`install.sh` instala el tema en `~/.local/share/themes/hades` (respeta
`XDG_DATA_HOME`), no requiere `sudo` y se puede ejecutar varias veces: cada
ejecución reemplaza la copia anterior.

Con `--apply`, además:

- establece el tema GTK (`org.gnome.desktop.interface gtk-theme`);
- establece el tema de ventanas (`org.gnome.desktop.wm.preferences theme`);
- si la extensión User Themes está instalada, establece también el tema de
  GNOME Shell.

## Aplicar el tema en GNOME

### Con `gsettings`

```bash
gsettings set org.gnome.desktop.interface gtk-theme 'hades'
gsettings set org.gnome.desktop.wm.preferences theme 'hades'

# Tema de GNOME Shell (requiere la extensión User Themes)
gsettings set org.gnome.shell.extensions.user-theme name 'hades'
```

### Con GNOME Tweaks

Abre **Retoques (GNOME Tweaks) → Apariencia** y selecciona `hades` en
**Aplicaciones antiguas** y, si tienes User Themes, en **Shell**.

### Aplicaciones GTK 4 / libadwaita

Las aplicaciones libadwaita ignoran el ajuste `gtk-theme`. Para que también
usen el tema, enlaza sus hojas de estilo en tu configuración de GTK 4:

```bash
mkdir -p ~/.config/gtk-4.0
ln -sf ~/.local/share/themes/hades/gtk-4.0/gtk.css      ~/.config/gtk-4.0/gtk.css
ln -sf ~/.local/share/themes/hades/gtk-4.0/gtk-dark.css ~/.config/gtk-4.0/gtk-dark.css
ln -sf ~/.local/share/themes/hades/assets               ~/.config/assets
```

> **Nota:** estos comandos reemplazan cualquier `gtk.css` personalizado que ya
> tengas en `~/.config/gtk-4.0/`. Haz una copia de seguridad antes si lo
> necesitas.

## Desinstalación

```bash
# Volver al tema por defecto de GNOME
gsettings reset org.gnome.desktop.interface gtk-theme
gsettings reset org.gnome.desktop.wm.preferences theme
gsettings reset org.gnome.shell.extensions.user-theme name 2>/dev/null || true

# Quitar los enlaces de GTK 4 (solo si los creaste)
rm -f ~/.config/gtk-4.0/gtk.css ~/.config/gtk-4.0/gtk-dark.css ~/.config/assets

# Eliminar el tema
rm -rf ~/.local/share/themes/hades
```

## Desarrollo

Para editar el tema y verlo al momento, enlaza la carpeta del repositorio en lugar de
copiarla, y recarga tras cada cambio:

```bash
rm -rf ~/.local/share/themes/hades            # quita la copia instalada (si la hay)
ln -s "$PWD/hades" ~/.local/share/themes/hades
scripts/recargar.sh                           # tras cada cambio en hades/
python3 scripts/validate_theme.py             # antes de hacer commit
```

`recargar.sh` alterna a Adwaita y vuelve, así GTK 3, la barra de títulos y GNOME Shell
releen los archivos; las apps GTK 4 / libadwaita hay que cerrarlas y abrirlas.

- `scripts/validate_theme.py` verifica la estructura del tema y que cada
  `url()` / `@import` de los CSS de GTK 3 y GTK 4 apunte a un archivo existente.
  Las referencias rotas heredadas de Sweet-Dark están listadas en
  `scripts/known-missing-refs.txt`.
- La CI ejecuta esa validación, prueba `install.sh`, compila el SCSS y comprueba que el
  CSS versionado coincide con el generado y con la línea base, lo analiza con ShellCheck y
  busca secretos con Gitleaks.
- Al publicar una etiqueta `vX.Y.Z` (que debe existir en `CHANGELOG.md`), el
  workflow de release genera `hades-gtk-theme.tar.xz` y `SHA256SUMS` y los
  adjunta a la release de GitHub.

### Desarrollo con SCSS

Los CSS de GTK 3, GTK 4, GNOME Shell y Cinnamon se generan desde las fuentes SCSS de
[`src/`](src); **no edites a mano los `.css` de `hades/`**. El CSS generado se sigue
versionando en `hades/`, así que el enlace de desarrollo y la release no cambian.

```bash
mise exec -- pnpm install     # una vez: Dart Sass y Prettier, versiones fijadas
# edita src/… (colores en src/_palette.scss)
mise exec -- pnpm build       # src/ → hades/
scripts/recargar.sh           # para verlo en el escritorio
mise exec -- pnpm check       # compila aparte y compara con hades/ y con la línea base
```

| Fuente | Genera |
| ------ | ------ |
| `src/_palette.scss` | todos los colores del tema, uno por variable |
| `src/gtk-3.0/gtk.scss` + `secciones/` | `hades/gtk-3.0/gtk.css` y `gtk-dark.css` |
| `src/gtk-4.0/gtk.scss` + `secciones/` + `_hades-nautilus.scss` | `hades/gtk-4.0/gtk.css` y `gtk-dark.css` |
| `src/gnome-shell/gnome-shell.scss` + `secciones/` + `_hades-ajustes-rapidos.scss` | `hades/gnome-shell/gnome-shell.css` |
| `src/cinnamon/cinnamon.scss` + `secciones/` | `hades/cinnamon/cinnamon.css` y `cinnamon-dark.css` |

- Cada parcial de `secciones/` es una sección del CSS, en el mismo orden: en CSS el orden
  importa, no lo cambies.
- `scripts/build.mjs` compila con Dart Sass y pasa el resultado por Prettier 2.8.8 (el CSS
  original tenía ese formato). Detalles de la migración en
  [`docs/migracion-scss.md`](docs/migracion-scss.md).
- `scripts/comparar-css.py` compara dos CSS byte a byte, línea a línea y regla a regla.
- `mise exec -- pnpm bench` mide el tiempo de carga del CSS de GTK 3 y GTK 4
  (`scripts/medir-carga.py`, con el Python del sistema y PyGObject).
- Si cambias el aspecto a propósito, regenera la línea base:
  `python3 scripts/comparar-css.py --generar-linea-base scripts/scss-linea-base.json`.

## Créditos

Este tema es un trabajo derivado de **[Sweet](https://github.com/EliverLara/Sweet)**
(variante Sweet-Dark), creado por [Eliver Lara](https://github.com/EliverLara)
y distribuido bajo la licencia GPL-3.0. Todo el mérito del diseño original es
de su autor y de los contribuidores de Sweet.

## Licencia

Distribuido bajo la licencia **GNU General Public License v3.0**, igual que el
proyecto original. Consulta el archivo [`hades/LICENSE`](hades/LICENSE).
