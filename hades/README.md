# hades

Tema GTK personal para GNOME (GTK 3/4, GNOME Shell, Metacity).

## Instalación

```bash
cp -r hades ~/.local/share/themes/
gsettings set org.gnome.desktop.interface gtk-theme 'hades'
gsettings set org.gnome.desktop.wm.preferences theme 'hades'
```

Apps GTK4/libadwaita:

```bash
mkdir -p ~/.config/gtk-4.0
ln -sf ~/.local/share/themes/hades/gtk-4.0/gtk.css      ~/.config/gtk-4.0/gtk.css
ln -sf ~/.local/share/themes/hades/gtk-4.0/gtk-dark.css ~/.config/gtk-4.0/gtk-dark.css
ln -sf ~/.local/share/themes/hades/assets               ~/.config/assets
```

## Créditos

Basado en [Sweet](https://github.com/EliverLara/Sweet) de Eliver Lara, bajo licencia GPL-3.0 (ver `LICENSE`).
