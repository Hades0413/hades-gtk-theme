#!/usr/bin/env python3
"""Valida la estructura del tema y las referencias de los CSS de GTK 3/4."""

import configparser
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
THEME = ROOT / "hades"

REQUIRED_DIRS = [
    "assets",
    "gtk-2.0",
    "gtk-3.0",
    "gtk-4.0",
    "gnome-shell",
    "cinnamon",
    "metacity-1",
    "xfwm4",
]
REQUIRED_FILES = [
    "index.theme",
    "LICENSE",
    "gtk-2.0/gtkrc",
    "gtk-3.0/gtk.css",
    "gtk-3.0/gtk-dark.css",
    "gtk-4.0/gtk.css",
    "gtk-4.0/gtk-dark.css",
    "gnome-shell/gnome-shell.css",
]

KNOWN_MISSING_FILE = ROOT / "scripts" / "known-missing-refs.txt"

REF_RE = re.compile(
    r"""@import\s+(?:url\(\s*)?["']?([^"')\s;]+)["']?|url\(\s*["']?([^"')]+?)["']?\s*\)"""
)


def main() -> int:
    errors: list[str] = []

    if not THEME.is_dir():
        print(f"ERROR: no existe el directorio del tema: {THEME}")
        return 1

    for d in REQUIRED_DIRS:
        if not (THEME / d).is_dir():
            errors.append(f"falta el directorio requerido: hades/{d}")
    for f in REQUIRED_FILES:
        if not (THEME / f).is_file():
            errors.append(f"falta el archivo requerido: hades/{f}")

    index = THEME / "index.theme"
    if index.is_file():
        cp = configparser.ConfigParser(interpolation=None)
        cp.read(index, encoding="utf-8")
        if cp.get("X-GNOME-Metatheme", "GtkTheme", fallback=None) != "hades":
            errors.append("index.theme: GtkTheme debe ser 'hades'")

    known_missing: set[str] = set()
    if KNOWN_MISSING_FILE.is_file():
        for line in KNOWN_MISSING_FILE.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                known_missing.add(line)

    checked = 0
    tolerated = 0
    for css in sorted(THEME.glob("gtk-[34].0/*.css")):
        text = css.read_text(encoding="utf-8")
        for m in REF_RE.finditer(text):
            ref = m.group(1) or m.group(2)
            if re.match(r"^(resource|https?|data|file):", ref):
                continue
            checked += 1
            target = (css.parent / ref).resolve()
            if not target.is_file():
                if ref in known_missing:
                    tolerated += 1
                    continue
                errors.append(f"{css.relative_to(ROOT)}: referencia rota -> {ref}")

    if errors:
        for e in errors:
            print(f"ERROR: {e}")
        return 1

    print(
        f"OK: estructura válida, {checked} referencias CSS verificadas "
        f"({tolerated} rotas conocidas heredadas de upstream)."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
