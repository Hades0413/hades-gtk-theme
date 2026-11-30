#!/usr/bin/env bash
# Recarga el tema en GNOME para ver al momento los cambios hechos en hades/.
# Alterna a Adwaita y vuelve: GTK 3, la barra de títulos y GNOME Shell
# (extensión User Themes) releen los archivos. Las apps GTK 4 / libadwaita
# no recargan en caliente: ciérralas y ábrelas de nuevo.
#   scripts/recargar.sh [nombre-del-tema]   (por defecto: hades)
set -euo pipefail

TEMA="${1:-hades}"
USER_THEME=/org/gnome/shell/extensions/user-theme/name

if [ ! -f "$HOME/.local/share/themes/$TEMA/index.theme" ]; then
  echo "❌ No está instalado ~/.local/share/themes/$TEMA (ejecuta ./install.sh o crea el enlace al repositorio)" >&2
  exit 1
fi

gsettings set org.gnome.desktop.interface gtk-theme Adwaita
gsettings set org.gnome.desktop.wm.preferences theme Adwaita
dconf write "$USER_THEME" "''"
sleep 1
gsettings set org.gnome.desktop.interface gtk-theme "$TEMA"
gsettings set org.gnome.desktop.wm.preferences theme "$TEMA"
dconf write "$USER_THEME" "'$TEMA'"
echo "✔ Tema «$TEMA» recargado"
