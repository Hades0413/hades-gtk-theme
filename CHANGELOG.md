# Changelog

Todos los cambios notables de este proyecto se documentan en este archivo.

El formato se basa en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/)
y este proyecto se adhiere al [Versionado Semántico](https://semver.org/lang/es/).

## [Unreleased]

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
