# Unity Store

A nostalgic Ubuntu Software Center style software store for the **Ubuntu Unity**
project and the wider **GTK 3 desktop** community (Lomiri, Xfce, MATE,
Cinnamon, Budgie, GNOME Flashback, and other GTK 3 desktops). It looks back to
the Unity 7 days: a category sidebar, "What's New", "Recommended For You",
"Top Rated", rating stars, and a classic top toolbar. Under that familiar
surface it installs software from whichever package sources your computer
actually has.

Built for Ubuntu Unity and GTK 3 desktops:

- Follows the active GTK 3 theme and icon theme (Yaru, Adwaita, Breeze, dark
  variants, ...), so it belongs on any GTK 3 desktop.
- Registers a real global menu with the Unity 7 and Lomiri appmenu registrars,
  and falls back to an in-window menu button on other desktops.
- Installs Snap, Flatpak and native distro packages (APT, Pacman, DNF, Zypper,
  Portage) from one window.

## Features

- **Nostalgic Ubuntu Software Center layout**
  - Category sidebar with the 14 classic categories.
  - "What's New", "Turn On Recommendations" and "Top Rated" panels.
  - 184 curated apps, including games, emulators, office suites, graphics
    editors, game engines, photo tools, messengers and system utilities.
  - Package cards with icon, name, category, summary, star rating, votes and
    a New badge.
  - Section headers show the app count. Category and section lists can be
    sorted by popularity, rating or name. The details page shows
    "More in <category>" with related apps, plus description, source choice,
    version and Install / Remove actions.
  - Installed view with a fast searchable table of every installed package,
    real application icons and names, and a live filter box that updates the
    item count.
  - History view that records installs, removals and failed actions.
  - Live search across the built-in catalog and every available package source.
- **Uses your GTK 3 theme and icon theme**
  - All colours come from the active GTK theme (`@theme_fg_color`,
    `@theme_bg_color`, `@theme_base_color`, `@theme_selected_bg_color`,
    `@borders`). Yaru, Adwaita, Breeze and their dark variants apply as-is.
  - Window controls, buttons, entries, the Install button
    (`suggested-action`), the Remove button (`destructive-action`) and trees
    are drawn by your theme.
  - Package icons, toolbar icons, category icons, rating stars and menu
    icons are real icons from the active icon theme (and from the Flatpak
    and Snap icon exports). Unity Store reads installed `.desktop` entries
    to show the real application name, icon and summary for APT, Pacman,
    DNF, Zypper, Portage, Flatpak and Snap packages. Packages without any
    installed app icon use the theme's generic package icon.
  - The window re-renders when the desktop changes the GTK theme or icon
    theme.
- **Global menu support for Unity 7 and Lomiri**
  - The same menu description builds a `Gio.Menu` with theme icons (for
    `appmenu-gtk` modules) and a real `com.canonical.dbusmenu` object on the
    session bus.
  - The GMenu menubar is attached before the window maps, so Unity 7 and
    Lomiri show the menu immediately.
  - On launch it registers the window with `com.canonical.AppMenu.Registrar`
    (Unity 7) or `com.lomiri.AppMenu.Registrar` (Lomiri), using the X11 window
    id, and unregisters it cleanly on exit.
  - Menus: File (install package file, refresh, quit), Edit (find, back,
    forward), View (all software, installed, history, toggle sidebar), Help
    (about).
  - On any other GTK desktop (GNOME, XFCE, KDE, MATE, ...), or when no
    registrar is present, an in-window menu button appears in the headerbar.
    `--local-menu` forces this button on Unity/Lomiri too.
- **Installs from Snap, Flatpak and native distro packages**
  - Native backend picked from `/etc/os-release` and available tools:
    - APT / dpkg (Debian, Ubuntu, Mint, Pop!_OS, ...)
    - Pacman (Arch, Manjaro, BigLinux, EndeavourOS, ...)
    - DNF / yum with RPM (Fedora, RHEL, Rocky, AlmaLinux, ...)
    - Zypper with RPM (openSUSE, SLES)
    - Portage / emerge (Gentoo, Funtoo, ...)
  - Flatpak (uses Flathub; adds the user Flathub remote if none exists).
  - Snap (enabled only when `snap` exists, `/run/snapd.socket` exists and
    `snap version` answers, so a dead snapd never freezes the app).
  - Package files: `.deb` (APT), `.rpm` (DNF or Zypper),
    `.pkg.tar.zst/.xz/.gz` (Pacman), `.flatpakref/.flatpak/.flatpakrepo`
    (Flatpak), `.snap` (Snap), `.tbz2` (Portage binary). `.ebuild` files are
    recipes, so the app explains how to use them with a local overlay.
  - Administrators rights use `pkexec`, then `sudo -n`, or direct execution
    when already root.
- **Fast and resilient**
  - Package listing and search run in background threads; backends are
    queried in parallel.
  - One broken or slow source never stops the other sources or the UI.
  - Commands use a short timeout and English output for reliable parsing.
  - Snap install retries with `--classic` when a snap asks for classic
    confinement.
  - Search results from backends are cached per query.
  - Escape clears the search or goes back; `F5` refreshes, `Ctrl+F` finds,
    `Ctrl+O` opens a package file, `Ctrl+1/2/3` switch views, `F9` toggles the
    sidebar, `Alt+Left/Right` navigate.
  - File manager integration: `.desktop` entry accepts package file arguments
    and `unity-store path/to/file.deb` installs the file after opening.

## Logo

The app icon comes from `unity-store.webp` (3840x3840 lossless WebP).
`make icon` converts it to PNG:

- `assets/unity-store.png` (512x512, window and About logo)
- `assets/unity-store-256.png`
- `assets/unity-store-128.png`
- `assets/unity-store-48.png`

`install.sh` installs the 256, 128 and 48 pixel PNGs into the user's hicolor
icon theme, so desktop panels, docks and app menus pick up the new logo.

## Requirements

- Python 3.8 or newer
- PyGObject (`python3-gi`)
- GTK 3 (`gir1.2-gtk-3.0`)
- Optional: the package tools listed above, and `pkexec` (polkit) for
  installing native packages.

No extra Python packages are needed.

On Debian/Ubuntu:

```sh
sudo apt install python3-gi gir1.2-gtk-3.0
```

On Arch/Manjaro/BigLinux:

```sh
sudo pacman -S python-gobject gtk3
```

On Fedora:

```sh
sudo dnf install python3-gobject gtk3
```

## Run from the source folder

```sh
./unity-store
```

Useful options:

```sh
./unity-store --version          # print the version
./unity-store --list-sources     # show OS family, sources and catalog size
./unity-store --local-menu       # always use the in-window menu button
./unity-store app.deb            # open the store and install a package file
```

## Install

Clone the repository and run the installer:

```sh
git clone https://github.com/floatingskies/unity-store.git
cd unity-store
./install.sh
```

This installs to `~/.local` by default (`PREFIX=/usr/local ./install.sh` or
`PREFIX=/usr ./install.sh` with sufficient rights changes the prefix):

- `$PREFIX/bin/unity-store`
- `$PREFIX/share/unity-store/unity_store/` (Python package)
- `$PREFIX/share/unity-store/assets/` (stylesheet and logo PNGs)
- `$HOME/.local/share/applications/unity-store.desktop`
- `$HOME/.local/share/icons/hicolor/{256x256,128x128,48x48}/apps/unity-store.png`

The `.desktop` file uses the absolute launcher path and `Icon=unity-store`.
After installation, open "Unity Store" from the application menu or run
`unity-store`.

## Tests

```sh
make test
```

or:

```sh
python3 -m unittest discover -s tests -v
```

The tests cover catalog filtering and source priority, every backend parser
and command builder, OS detection, Store install/remove/search/file handling
and history, and the dbusmenu/global-menu protocol methods.

## Code layout

```
unity-store                  launcher script
unity_store/
  app.py                     GTK 3 window, views, workers, dialogs
  backends.py                Snap, Flatpak, APT, Pacman, DNF, Zypper, Portage
  catalog.py                 curated catalog with per-source package ids
  desktops.py                .desktop entry index, real names and app icons
  globalmenu.py              Gio.Menu + com.canonical.dbusmenu + registrar
  models.py                  Package, InstalledRecord, categories, sources
  state.py                   JSON history and preferences (~/.config/unity-store)
  store.py                   catalog views, search, install/remove/launch logic
assets/
  style.css                  theme-aware GTK 3 stylesheet
  unity-store*.png           logo converted from unity-store.webp
unity-store.webp             original logo source
unity-store.desktop          desktop entry (package files supported)
install.sh                   per-user installer
tests/                       unit tests
```

## Notes and limits

- Unity Store never installs anything by itself without your action. Installing
  native packages, Snap packages and package files asks for administrator
  approval through the system polkit agent (`pkexec`).
- Flatpak installs use the user installation when a user Flathub remote is
  present; otherwise they use the system installation.
- App icons on cards and in the Installed view come from the active icon
  theme, Flatpak and Snap icon exports, or the package's `.desktop` entry.
  When no application icon exists on the system, Unity Store shows the
  theme's generic package icon, so no card ever shows a broken image.
- The catalog ships common apps; live search asks the backend package caches
  and repositories for anything else.
