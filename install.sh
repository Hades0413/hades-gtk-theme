#!/usr/bin/env bash
# Instala el tema GTK "hades" a nivel de usuario (sin sudo).
#
# Uso: ./install.sh [--apply] [--help]
#   --apply   Además de instalar, activa el tema en GNOME (gsettings).

set -euo pipefail

readonly THEME_NAME="hades"
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
readonly SCRIPT_DIR
readonly SRC_DIR="${SCRIPT_DIR}/${THEME_NAME}"
readonly THEMES_DIR="${XDG_DATA_HOME:-${HOME}/.local/share}/themes"
readonly DEST_DIR="${THEMES_DIR}/${THEME_NAME}"

apply=false

usage() {
  sed -n '2,5p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'
}

log() { printf '==> %s\n' "$*"; }
warn() { printf 'AVISO: %s\n' "$*" >&2; }
die() {
  printf 'ERROR: %s\n' "$*" >&2
  exit 1
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --apply) apply=true ;;
    -h | --help)
      usage
      exit 0
      ;;
    *) die "opción desconocida: $1 (usa --help)" ;;
  esac
  shift
done

[[ -f "${SRC_DIR}/index.theme" ]] || die "no se encontró ${SRC_DIR}/index.theme"

mkdir -p "${THEMES_DIR}"

# Copia a un directorio temporal y luego reemplaza, para que una
# instalación interrumpida nunca deje el tema a medias.
staging="$(mktemp -d "${THEMES_DIR}/.${THEME_NAME}.XXXXXX")"
trap 'rm -rf -- "${staging}"' EXIT

log "Copiando el tema a ${DEST_DIR}"
cp -R -- "${SRC_DIR}/." "${staging}/"
chmod 755 "${staging}"
rm -rf -- "${DEST_DIR}"
mv -- "${staging}" "${DEST_DIR}"
trap - EXIT

log "Tema '${THEME_NAME}' instalado."

if [[ "${apply}" == true ]]; then
  command -v gsettings >/dev/null 2>&1 || die "gsettings no está disponible; no se puede aplicar el tema"

  # Sin "grep -q" para evitar SIGPIPE en gsettings con pipefail.
  has_schema() { gsettings list-schemas | grep -x -- "$1" >/dev/null; }

  log "Aplicando el tema GTK"
  gsettings set org.gnome.desktop.interface gtk-theme "${THEME_NAME}"

  if has_schema org.gnome.desktop.wm.preferences; then
    gsettings set org.gnome.desktop.wm.preferences theme "${THEME_NAME}"
  fi

  readonly user_theme_schema="org.gnome.shell.extensions.user-theme"
  user_theme_dir="${XDG_DATA_HOME:-${HOME}/.local/share}/gnome-shell/extensions/user-theme@gnome-shell-extensions.gcampax.github.com/schemas"
  if has_schema "${user_theme_schema}"; then
    log "Aplicando el tema de GNOME Shell (extensión User Themes)"
    gsettings set "${user_theme_schema}" name "${THEME_NAME}"
  elif [[ -f "${user_theme_dir}/gschemas.compiled" ]]; then
    log "Aplicando el tema de GNOME Shell (extensión User Themes, instalación de usuario)"
    gsettings --schemadir "${user_theme_dir}" set "${user_theme_schema}" name "${THEME_NAME}"
  else
    warn "la extensión User Themes no está instalada; se omite el tema de GNOME Shell"
  fi

  log "Listo. Algunas aplicaciones pueden requerir reiniciarse."
else
  log "Para activarlo: ./install.sh --apply  (o usa GNOME Tweaks)"
fi
