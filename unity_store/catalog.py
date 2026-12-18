"""Curated catalog of applications.

Each entry lists the package ids used by every source that ships it. At
runtime only the sources available on the current system are kept, so the
store adapts to Debian, Arch, Fedora, openSUSE, Gentoo, Flatpak and Snap.
"""

from typing import Dict, Iterable, List

from .models import (
    CATEGORIES,
    NATIVE_SOURCES,
    SOURCE_ORDER,
    Package,
)


def E(
    slug,
    name,
    category,
    summary,
    description,
    rating,
    votes,
    icon,
    glyph,
    tint,
    sources,
    new=False,
    recommended=False,
    launch="",
):
    return {
        "slug": slug,
        "name": name,
        "category": category,
        "summary": summary,
        "description": description,
        "rating": rating,
        "votes": votes,
        "icon": icon,
        "glyph": glyph,
        "tint": tint,
        "sources": sources,
        "new": new,
        "recommended": recommended,
        "launch": launch,
    }


CATALOG_RAW: List[Dict] = [
    # ----- Accessories -------------------------------------------------
    E(
        "sevenzip", "7-Zip", "Accessories",
        "File archiver with a high compression ratio",
        "7-Zip packs and unpacks 7z, zip, tar, gzip, xz and many other archive "
        "formats. It is fast, free, and includes both a command-line tool and "
        "a simple graphical front end.",
        4.8, 461, "7z", "7z", "#c49a2c",
        {"apt": "p7zip-full", "pacman": "7zip", "dnf": "p7zip-plugins",
         "zypper": "p7zip", "emerge": "app-arch/p7zip"},
        launch="7z",
    ),
    E(
        "mc", "Midnight Commander", "Accessories",
        "Twin-panel text mode file manager",
        "Midnight Commander is a classic two-pane file manager for the "
        "terminal. It copies, moves, edits, and views files, and it can browse "
        "archives and remote folders.",
        4.6, 36, "mc", "▐", "#3d6e9e",
        {"apt": "mc", "pacman": "mc", "dnf": "mc", "zypper": "mc",
         "emerge": "app-misc/mc"},
        launch="mc",
    ),
    E(
        "gedit", "gedit", "Accessories",
        "Text editor for the desktop",
        "gedit is a clean and simple text editor with syntax highlighting, "
        "search, plugins, and support for many character encodings.",
        4.4, 210, "org.gnome.gedit", "✎", "#5b8c5a",
        {"apt": "gedit", "pacman": "gedit", "dnf": "gedit",
         "zypper": "gedit", "emerge": "app-editors/gedit",
         "flatpak": "org.gnome.gedit"},
        launch="gedit",
    ),
    E(
        "gnome-calculator", "Calculator", "Accessories",
        "Solve arithmetic, scientific, and financial problems",
        "GNOME Calculator has basic, advanced, financial, and programming "
        "modes. It keeps a history, converts units, and supports many "
        "number bases.",
        4.3, 175, "org.gnome.Calculator", "+", "#4f7f99",
        {"apt": "gnome-calculator", "pacman": "gnome-calculator",
         "dnf": "gnome-calculator", "zypper": "gnome-calculator",
         "emerge": "gnome-extra/gnome-calculator"},
        launch="gnome-calculator",
    ),
    # ----- Books & Magazines -------------------------------------------
    E(
        "calibre", "Calibre", "Books & Magazines",
        "Manage, convert, and read e-books",
        "Calibre is a complete e-book library manager. It organizes your "
        "books, converts between formats, edits covers and metadata, and "
        "reads books on many devices.",
        4.6, 730, "calibre-gui", "C", "#b8863b",
        {"apt": "calibre", "pacman": "calibre", "dnf": "calibre",
         "zypper": "calibre", "emerge": "app-text/calibre",
         "flatpak": "com.calibre_ebook.calibre"},
        recommended=True, launch="calibre",
    ),
    # ----- Developer Tools ---------------------------------------------
    E(
        "geany", "Geany", "Developer Tools",
        "Fast and lightweight IDE",
        "Geany is a small and fast integrated development environment. It "
        "supports many languages, has a built-in terminal, code completion, "
        "and a clean tabbed editor.",
        4.7, 395, "geany", "✎", "#4a8c5c",
        {"apt": "geany", "pacman": "geany", "dnf": "geany",
         "zypper": "geany", "emerge": "dev-util/geany"},
        recommended=True, launch="geany",
    ),
    E(
        "code", "Visual Studio Code", "Developer Tools",
        "Code editor with rich extensions",
        "Visual Studio Code is a light editor with debugging, Git, terminal, "
        "and a large library of extensions for many languages.",
        4.7, 7200, "vscode", "{ }", "#007acc",
        {"pacman": "code", "flatpak": "com.visualstudio.code",
         "snap": "code"},
        new=True, launch="code",
    ),
    E(
        "neovim", "Neovim", "Developer Tools",
        "Modern fork of Vim",
        "Neovim is a refactor of Vim with asynchronous plugins, an embedded "
        "terminal, Lua configuration, and a fast, friendly editor core.",
        4.8, 610, "nvim", "N", "#57a143",
        {"apt": "neovim", "pacman": "neovim", "dnf": "neovim",
         "zypper": "neovim", "emerge": "app-editors/neovim",
         "flatpak": "io.neovim.nvim"},
        launch="neovim",
    ),
    E(
        "emacs", "GNU Emacs", "Developer Tools",
        "Extensible text editor and toolchain",
        "GNU Emacs is a highly customizable editor. It edits code, mail, "
        "documents, and more, with thousands of packages available.",
        4.7, 480, "emacs", "E", "#7f5ab6",
        {"apt": "emacs", "pacman": "emacs", "dnf": "emacs",
         "zypper": "emacs", "emerge": "app-editors/emacs",
         "flatpak": "org.gnu.emacs"},
        launch="emacs",
    ),
    E(
        "kate", "Kate", "Developer Tools",
        "Powerful text editor from KDE",
        "Kate is an advanced editor with multiple tabs, split views, syntax "
        "highlighting, code folding, and a built-in terminal.",
        4.6, 350, "kate", "K", "#2f77b5",
        {"apt": "kate", "pacman": "kate", "dnf": "kate",
         "zypper": "kate", "emerge": "app-editors/kate",
         "flatpak": "org.kde.kate"},
        launch="kate",
    ),
    # ----- Education ---------------------------------------------------
    E(
        "tuxpaint", "Tux Paint", "Education",
        "Drawing program for children",
        "Tux Paint is a free drawing program made for children. It has large "
        "buttons, sounds, and a friendly mascot that guides young artists.",
        4.6, 170, "tuxpaint", "T", "#e3a51e",
        {"apt": "tuxpaint", "pacman": "tuxpaint", "dnf": "tuxpaint",
         "zypper": "tuxpaint", "flatpak": "org.tuxpaint.Tuxpaint"},
        recommended=True, launch="tuxpaint",
    ),
    E(
        "gcompris", "GCompris", "Education",
        "Educational games for young children",
        "GCompris is a set of more than 100 educational activities for "
        "children from two to ten years old, covering math, reading, science, "
        "and discovery.",
        4.7, 145, "org.kde.gcompris", "G", "#e07b39",
        {"apt": "gcompris-qt", "pacman": "gcompris-qt",
         "dnf": "gcompris-qt", "flatpak": "org.kde.gcompris"},
        launch="gcompris-qt",
    ),
    # ----- Fonts -------------------------------------------------------
    E(
        "font-manager", "Font Manager", "Fonts",
        "Preview, compare, and install fonts",
        "Font Manager lets you browse installed and downloaded fonts, compare "
        "families, inspect glyphs, and enable or remove fonts from your user "
        "font library.",
        4.4, 190, "font-manager", "Ag", "#7a5ba6",
        {"apt": "font-manager", "pacman": "font-manager",
         "dnf": "font-manager", "flatpak": "org.gnome.FontManager"},
        recommended=True, launch="font-manager",
    ),
    # ----- Games -------------------------------------------------------
    E(
        "steam", "Steam", "Games",
        "Launcher for PC games",
        "Steam is a game platform with a store, cloud saves, friends, and a "
        "library that runs native Linux titles and many Windows games through "
        "Proton.",
        4.5, 8400, "steam", "S", "#1b2838",
        {"apt": "steam", "pacman": "steam", "zypper": "steam",
         "flatpak": "com.valvesoftware.Steam", "snap": "steam"},
        new=True, launch="steam",
    ),
    E(
        "supertuxkart", "SuperTuxKart", "Games",
        "Arcade racing game with Tux",
        "SuperTuxKart is a free kart racing game with many characters, "
        "tracks, and game modes. Play alone, with friends, or online.",
        4.7, 540, "supertuxkart", "S", "#3f8fd2",
        {"apt": "supertuxkart", "pacman": "supertuxkart",
         "dnf": "supertuxkart", "zypper": "supertuxkart",
         "emerge": "games-action/supertuxkart",
         "flatpak": "net.supertuxkart.SuperTuxKart", "snap": "supertuxkart"},
        new=True, launch="supertuxkart",
    ),
    E(
        "spacecadetpinball", "Space Cadet Pinball", "Games",
        "Classic 3D pinball table",
        "Space Cadet Pinball is the beloved table from the Windows XP days, "
        "rebuilt as open source software with full sound and table missions.",
        4.5, 95, "pinball", "◉", "#5a7d52",
        {"flatpak": "com.github.k4zmu2a.spacecadetpinball"},
        new=True,
    ),
    E(
        "zeroad", "0 A.D.", "Games",
        "Free, open-source real-time strategy game",
        "0 A.D. is a historical real-time strategy game set between 500 BC "
        "and 500 AD. Build a city, raise an army, and fight for victory.",
        4.6, 410, "0ad", "0", "#8a5a2b",
        {"apt": "0ad", "pacman": "0ad", "dnf": "0ad", "zypper": "0ad",
         "emerge": "games-strategy/0ad", "flatpak": "com.play0ad.zeroad"},
        new=True, launch="0ad",
    ),
    # ----- Graphics ----------------------------------------------------
    E(
        "hugin", "Hugin", "Graphics",
        "Panorama photo stitcher",
        "Hugin stitches overlapping photos into wide panoramas and 360 degree "
        "views. It includes control point editing, exposure blending, and HDR "
        "tools.",
        4.9, 54, "hugin", "◉", "#4a8fb0",
        {"apt": "hugin", "pacman": "hugin", "dnf": "hugin",
         "zypper": "hugin", "emerge": "media-gfx/hugin",
         "flatpak": "org.hugin.Hugin"},
        recommended=True, launch="hugin",
    ),
    E(
        "gimp", "GIMP", "Graphics",
        "GNU Image Manipulation Program",
        "GIMP is a powerful image editor for photo retouching, drawing, and "
        "design. It supports layers, masks, filters, scripts, and many file "
        "formats.",
        4.7, 4100, "gimp", "✎", "#6b5b4b",
        {"apt": "gimp", "pacman": "gimp", "dnf": "gimp", "zypper": "gimp",
         "emerge": "media-gfx/gimp", "flatpak": "org.gimp.GIMP",
         "snap": "gimp"},
        recommended=True, launch="gimp",
    ),
    E(
        "inkscape", "Inkscape", "Graphics",
        "Vector graphics editor",
        "Inkscape draws and edits vector art with SVG as its native format. "
        "It has precise tools for paths, shapes, text, clones, and bitmap "
        "tracing.",
        4.8, 1800, "inkscape", "✒", "#333333",
        {"apt": "inkscape", "pacman": "inkscape", "dnf": "inkscape",
         "zypper": "inkscape", "emerge": "media-gfx/inkscape",
         "flatpak": "org.inkscape.Inkscape", "snap": "inkscape"},
        launch="inkscape",
    ),
    E(
        "blender", "Blender", "Graphics",
        "3D creation suite",
        "Blender is a complete 3D pipeline for modeling, animation, "
        "simulation, rendering, video editing, and motion tracking.",
        4.7, 2600, "blender", "◎", "#e87d0d",
        {"apt": "blender", "pacman": "blender", "dnf": "blender",
         "zypper": "blender", "emerge": "media-gfx/blender",
         "flatpak": "org.blender.Blender", "snap": "blender"},
        new=True, launch="blender",
    ),
    E(
        "krita", "Krita", "Graphics",
        "Professional painting program",
        "Krita is made for digital painters, illustrators, and comic artists. "
        "It has over 100 brush engines, stabilizers, animation tools, and "
        "layer management.",
        4.8, 1200, "krita", "K", "#6b3fa0",
        {"apt": "krita", "pacman": "krita", "dnf": "krita",
         "zypper": "krita", "emerge": "media-gfx/krita",
         "flatpak": "org.kde.krita", "snap": "krita"},
        new=True, launch="krita",
    ),
    E(
        "darktable", "darktable", "Graphics",
        "Virtual lighttable and darkroom",
        "darktable is a photography workflow application. It manages your "
        "photos and edits RAW files non-destructively with a large set of "
        "modules.",
        4.7, 540, "darktable", "◐", "#3a3a3a",
        {"apt": "darktable", "pacman": "darktable", "dnf": "darktable",
         "zypper": "darktable", "emerge": "media-gfx/darktable",
         "flatpak": "org.darktable.Darktable"},
        launch="darktable",
    ),
    E(
        "rawtherapee", "RawTherapee", "Graphics",
        "RAW photo processing program",
        "RawTherapee develops raw camera images with advanced demosaicing, "
        "color tools, noise reduction, and batch processing.",
        4.6, 210, "rawtherapee", "R", "#444444",
        {"apt": "rawtherapee", "pacman": "rawtherapee",
         "dnf": "rawtherapee", "zypper": "rawtherapee",
         "emerge": "media-gfx/rawtherapee",
         "flatpak": "com.rawtherapee.RawTherapee"},
        launch="rawtherapee",
    ),
    # ----- Internet ----------------------------------------------------
    E(
        "firefox", "Firefox", "Internet",
        "Fast, private web browser",
        "Firefox is a free web browser from Mozilla with strong privacy "
        "tools, tab management, extensions, and sync across devices.",
        4.7, 8921, "firefox", "F", "#e66000",
        {"apt": "firefox", "pacman": "firefox", "dnf": "firefox",
         "zypper": "firefox", "emerge": "www-client/firefox",
         "flatpak": "org.mozilla.firefox", "snap": "firefox"},
        new=True, launch="firefox",
    ),
    E(
        "chromium", "Chromium", "Internet",
        "Open-source web browser",
        "Chromium is the free and open-source browser project behind Chrome. "
        "It is fast, standards compliant, and supports extensions.",
        4.5, 3120, "chromium", "◐", "#4a7edb",
        {"apt": "chromium", "pacman": "chromium", "dnf": "chromium",
         "zypper": "chromium", "emerge": "www-client/chromium",
         "flatpak": "org.chromium.Chromium", "snap": "chromium"},
        launch="chromium",
    ),
    E(
        "thunderbird", "Thunderbird", "Internet",
        "Email, calendar, and chat client",
        "Thunderbird is a full-featured mail client with a calendar, address "
        "book, encryption, filters, and tabbed messages.",
        4.6, 2040, "thunderbird", "✉", "#2a6fb0",
        {"apt": "thunderbird", "pacman": "thunderbird",
         "dnf": "thunderbird", "zypper": "thunderbird",
         "emerge": "mail-client/thunderbird",
         "flatpak": "org.mozilla.Thunderbird", "snap": "thunderbird"},
        launch="thunderbird",
    ),
    E(
        "filezilla", "FileZilla", "Internet",
        "Fast FTP, FTPS, and SFTP client",
        "FileZilla transfers files between your computer and remote servers. "
        "It supports FTP, FTPS, and SFTP, drag and drop, queues, and site "
        "bookmarks.",
        4.7, 437, "filezilla", "⇄", "#b33a3a",
        {"apt": "filezilla", "pacman": "filezilla", "dnf": "filezilla",
         "zypper": "filezilla", "emerge": "net-ftp/filezilla",
         "flatpak": "org.filezilla-project.FileZilla"},
        recommended=True, launch="filezilla",
    ),
    E(
        "qbittorrent", "qBittorrent", "Internet",
        "Feature-rich BitTorrent client",
        "qBittorrent has a clean Qt interface, RSS filters, search plugins, "
        "bandwidth scheduling, and support for many torrent features.",
        4.6, 790, "qbittorrent", "qB", "#2f67b1",
        {"apt": "qbittorrent", "pacman": "qbittorrent",
         "dnf": "qbittorrent", "zypper": "qbittorrent",
         "emerge": "net-p2p/qbittorrent",
         "flatpak": "org.qbittorrent.qBittorrent"},
        recommended=True, launch="qbittorrent",
    ),
    E(
        "transmission", "Transmission", "Internet",
        "Lightweight BitTorrent client",
        "Transmission is a simple, fast torrent client with a clean GTK "
        "interface and a strong focus on usability.",
        4.3, 500, "transmission-gtk", "⇣", "#c0392b",
        {"apt": "transmission-gtk", "pacman": "transmission-gtk",
         "dnf": "transmission-gtk", "zypper": "transmission-gtk",
         "emerge": "net-p2p/transmission",
         "flatpak": "com.transmissionbt.Transmission"},
        launch="transmission-gtk",
    ),
    E(
        "discord", "Discord", "Internet",
        "Voice, video, and text chat",
        "Discord lets you talk with friends and communities through voice, "
        "video, and organized text channels.",
        4.4, 9800, "discord", "D", "#5865f2",
        {"flatpak": "com.discordapp.Discord", "snap": "discord"},
        new=True,
    ),
    E(
        "telegram", "Telegram Desktop", "Internet",
        "Fast and secure messenger",
        "Telegram is a cloud-based messenger for phones and computers. It "
        "sends messages, photos, files, and secret chats.",
        4.7, 6700, "telegram", "➤", "#2aabee",
        {"apt": "telegram-desktop", "pacman": "telegram-desktop",
         "dnf": "telegram-desktop", "zypper": "telegram-desktop",
         "emerge": "net-im/telegram-desktop",
         "flatpak": "org.telegram.desktop", "snap": "telegram-desktop"},
        new=True, launch="telegram-desktop",
    ),
    # ----- Office ------------------------------------------------------
    E(
        "libreoffice", "LibreOffice", "Office",
        "Office suite with documents, sheets, and slides",
        "LibreOffice is a free office suite. It includes Writer for "
        "documents, Calc for spreadsheets, Impress for presentations, Draw, "
        "Math, and Base. It opens Microsoft Office files too.",
        4.7, 5400, "libreoffice-startcenter", "L", "#3c8d40",
        {"apt": "libreoffice", "pacman": "libreoffice-still",
         "dnf": "libreoffice", "zypper": "libreoffice",
         "emerge": "app-office/libreoffice",
         "flatpak": "org.libreoffice.LibreOffice"},
        recommended=True, launch="libreoffice",
    ),
    # ----- Science & Engineering ---------------------------------------
    E(
        "geogebra", "GeoGebra", "Science & Engineering",
        "Dynamic mathematics software",
        "GeoGebra joins geometry, algebra, spreadsheets, graphing, statistics, "
        "and calculus in one easy tool for learning and teaching.",
        4.8, 66, "geogebra", "△", "#7b5ea7",
        {"apt": "geogebra", "pacman": "geogebra",
         "flatpak": "org.geogebra.GeoGebra"},
        recommended=True, launch="geogebra",
    ),
    E(
        "stellarium", "Stellarium", "Science & Engineering",
        "Planetarium on your desktop",
        "Stellarium shows a realistic sky in real time. Explore planets, "
        "stars, constellations, and deep-sky objects from anywhere on Earth.",
        4.8, 399, "stellarium", "✦", "#28306b",
        {"apt": "stellarium", "pacman": "stellarium",
         "dnf": "stellarium", "zypper": "stellarium",
         "emerge": "sci-astronomy/stellarium",
         "flatpak": "org.stellarium.Stellarium", "snap": "stellarium"},
        new=True, recommended=True, launch="stellarium",
    ),
    E(
        "freecad", "FreeCAD", "Science & Engineering",
        "Parametric 3D CAD modeler",
        "FreeCAD is a general-purpose parametric 3D CAD modeler for product "
        "design, mechanical engineering, and architecture.",
        4.6, 410, "freecad", "⬢", "#3b7fb3",
        {"apt": "freecad", "pacman": "freecad", "dnf": "freecad",
         "zypper": "freecad", "emerge": "sci-geosciences/freecad",
         "flatpak": "org.freecad.FreeCAD"},
        launch="freecad",
    ),
    E(
        "kicad", "KiCad", "Science & Engineering",
        "Electronics design automation suite",
        "KiCad designs printed circuit boards and electronic schematics. It "
        "includes schematic capture, PCB layout, 3D viewer, and footprint "
        "libraries.",
        4.8, 280, "kicad", "K", "#1f6e43",
        {"apt": "kicad", "pacman": "kicad", "dnf": "kicad",
         "zypper": "kicad", "emerge": "sci-electronics/kicad",
         "flatpak": "org.kicad.KiCad"},
        recommended=True, launch="kicad",
    ),
    E(
        "octave", "GNU Octave", "Science & Engineering",
        "Scientific programming language",
        "GNU Octave is a high-level language for numerical computations, "
        "mostly compatible with MATLAB. It has powerful matrix tools and "
        "plotting.",
        4.6, 260, "octave", "∫", "#e06c2b",
        {"apt": "octave", "pacman": "octave", "dnf": "octave",
         "zypper": "octave", "emerge": "sci-mathematics/octave",
         "flatpak": "org.octave.Octave"},
        launch="octave",
    ),
    E(
        "r-base", "R", "Science & Engineering",
        "Language for statistics and graphics",
        "R is a language and environment for statistical computing, data "
        "analysis, and graphics. It has a huge collection of extension "
        "packages.",
        4.5, 230, "R", "R", "#276dc3",
        {"apt": "r-base", "pacman": "r", "dnf": "R", "zypper": "R-base",
         "emerge": "dev-lang/R"},
        launch="R",
    ),
    # ----- Sound & Video -----------------------------------------------
    E(
        "vlc", "VLC media player", "Sound & Video",
        "Plays most multimedia files and DVDs",
        "VLC is a free and open-source media player. It plays videos, music, "
        "DVDs, streams, and webcams without extra codec packs.",
        4.7, 1647, "vlc", "▶", "#f28c28",
        {"apt": "vlc", "pacman": "vlc", "dnf": "vlc", "zypper": "vlc",
         "emerge": "media-video/vlc", "flatpak": "org.videolan.VLC",
         "snap": "vlc"},
        new=True, recommended=True, launch="vlc",
    ),
    E(
        "smplayer", "SMPlayer", "Sound & Video",
        "Media player with built-in codecs",
        "SMPlayer is a graphical front end for MPlayer and mpv. It remembers "
        "playback settings, supports subtitles, filters, and many formats.",
        4.6, 336, "smplayer", "▶", "#d94f4f",
        {"apt": "smplayer", "pacman": "smplayer", "dnf": "smplayer",
         "zypper": "smplayer", "emerge": "media-video/smplayer"},
        launch="smplayer",
    ),
    E(
        "mpv", "mpv", "Sound & Video",
        "Lightweight command-line media player",
        "mpv is a free media player focused on quality and performance. It "
        "has high-quality video output, subtitles, and a scriptable interface.",
        4.7, 420, "mpv", "▶", "#5b3a8a",
        {"apt": "mpv", "pacman": "mpv", "dnf": "mpv", "zypper": "mpv",
         "emerge": "media-video/mpv", "flatpak": "io.mpv.Mpv"},
        launch="mpv",
    ),
    E(
        "audacity", "Audacity", "Sound & Video",
        "Record and edit audio",
        "Audacity is an easy multi-track audio editor and recorder. Cut, "
        "mix, add effects, remove noise, and export many audio formats.",
        4.5, 1500, "audacity", "∿", "#3a6ea5",
        {"apt": "audacity", "pacman": "audacity", "dnf": "audacity",
         "zypper": "audacity", "emerge": "media-sound/audacity",
         "flatpak": "org.audacityteam.Audacity"},
        recommended=True, launch="audacity",
    ),
    E(
        "obs-studio", "OBS Studio", "Sound & Video",
        "Live streaming and screen recording",
        "OBS Studio records your screen and streams to many services. It "
        "mixes scenes, sources, audio, and transitions in real time.",
        4.6, 1300, "obs", "●", "#2f2f2f",
        {"apt": "obs-studio", "pacman": "obs-studio",
         "dnf": "obs-studio", "zypper": "obs-studio",
         "emerge": "media-video/obs-studio",
         "flatpak": "com.obsproject.Studio", "snap": "obs-studio"},
        new=True, launch="obs",
    ),
    E(
        "kdenlive", "Kdenlive", "Sound & Video",
        "Non-linear video editor",
        "Kdenlive is a full video editor with multi-track timeline, effects, "
        "transitions, proxies, and support for many formats.",
        4.5, 890, "kdenlive", "✂", "#3c7ab8",
        {"apt": "kdenlive", "pacman": "kdenlive", "dnf": "kdenlive",
         "zypper": "kdenlive", "emerge": "media-video/kdenlive",
         "flatpak": "org.kde.kdenlive", "snap": "kdenlive"},
        launch="kdenlive",
    ),
    E(
        "shotcut", "Shotcut", "Sound & Video",
        "Free cross-platform video editor",
        "Shotcut is a video editor with a wide format support, filters, "
        "keyframes, and a simple multi-track timeline.",
        4.5, 360, "shotcut", "✂", "#3688a8",
        {"flatpak": "org.shotcut.Shotcut", "snap": "shotcut"},
        new=True,
    ),
    E(
        "spotify", "Spotify", "Sound & Video",
        "Music streaming service",
        "Listen to millions of songs, podcasts, and playlists with the "
        "Spotify desktop client for Linux.",
        4.5, 12000, "spotify", "♪", "#1db954",
        {"flatpak": "com.spotify.Client", "snap": "spotify"},
        new=True,
    ),
    E(
        "handbrake", "HandBrake", "Sound & Video",
        "Open-source video transcoder",
        "HandBrake converts video from nearly any format to modern codecs. "
        "It has ready presets, filters, and batch queue support.",
        4.6, 620, "handbrake", "⇥", "#c97b2a",
        {"apt": "handbrake", "pacman": "handbrake", "dnf": "handbrake",
         "zypper": "handbrake", "emerge": "media-video/handbrake",
         "flatpak": "fr.handbrake.ghb"},
        launch="handbrake",
    ),
    E(
        "kodi", "Kodi", "Sound & Video",
        "Home theater media center",
        "Kodi turns your computer into a media center for movies, TV shows, "
        "music, and photos, with a remote-friendly interface and add-ons.",
        4.4, 1100, "kodi", "K", "#17b2e7",
        {"apt": "kodi", "pacman": "kodi", "dnf": "kodi",
         "zypper": "kodi", "emerge": "media-tv/kodi",
         "flatpak": "tv.kodi.Kodi"},
        recommended=True, launch="kodi",
    ),
    E(
        "lmms", "LMMS", "Sound & Video",
        "Digital audio workstation",
        "LMMS makes music on your computer. Compose melodies and beats, "
        "synthesize sounds, mix tracks, and use VST instruments.",
        4.4, 390, "lmms", "♫", "#c84b4b",
        {"apt": "lmms", "pacman": "lmms", "dnf": "lmms",
         "zypper": "lmms", "emerge": "media-sound/lmms",
         "flatpak": "io.lmms.LMMS"},
        launch="lmms",
    ),
    E(
        "musescore", "MuseScore", "Sound & Video",
        "Write, play, and print sheet music",
        "MuseScore is a music notation program. Create scores with a mouse "
        "or keyboard, play them back, and print or export them.",
        4.5, 310, "musescore", "𝄞", "#1f6fa5",
        {"apt": "musescore3", "pacman": "musescore",
         "dnf": "musescore", "flatpak": "org.musescore.MuseScore",
         "snap": "musescore"},
        launch="musescore",
    ),
    # ----- System ------------------------------------------------------
    E(
        "gparted", "GParted", "System",
        "Create, reorganize, and delete partitions",
        "GParted is a graphical partition editor. Resize, copy, move, create, "
        "check, and delete disk partitions and file systems.",
        4.8, 453, "gparted", "▤", "#6fa36f",
        {"apt": "gparted", "pacman": "gparted", "dnf": "gparted",
         "zypper": "gparted", "emerge": "sys-block/gparted"},
        recommended=True, launch="gparted",
    ),
    E(
        "ubuntu-restricted-extras", "Ubuntu restricted extras", "System",
        "Codecs, fonts, and tools for Ubuntu",
        "Installs common media codecs, Microsoft core fonts, Flash plugin "
        "support, and unrar for Ubuntu systems.",
        4.6, 316, "ubuntu-restricted-extras", "u", "#dd4814",
        {"apt": "ubuntu-restricted-extras"},
    ),
    E(
        "synaptic", "Synaptic Package Manager", "System",
        "Graphical package management tool",
        "Synaptic is a graphical front end for APT. It installs, removes, "
        "upgrades, and searches Debian packages with full dependency details.",
        4.5, 285, "synaptic", "⚙", "#5a7fa6",
        {"apt": "synaptic"},
        recommended=True, launch="synaptic",
    ),
    E(
        "bleachbit", "BleachBit", "System",
        "Clean your system and free disk space",
        "BleachBit deletes unnecessary files, clears caches, and removes "
        "traces of activity to free space and protect privacy.",
        4.3, 155, "bleachbit", "B", "#3f8f6a",
        {"apt": "bleachbit", "pacman": "bleachbit", "dnf": "bleachbit",
         "zypper": "bleachbit", "emerge": "app-admin/bleachbit",
         "flatpak": "org.bleachbit.BleachBit"},
        launch="bleachbit",
    ),
    E(
        "stacer", "Stacer", "System",
        "System optimizer and monitoring tool",
        "Stacer shows live system information and helps you clean caches, "
        "manage startup apps, and uninstall packages.",
        4.3, 175, "stacer", "S", "#3c7a9e",
        {"flatpak": "io.github.oguzhaninan.Stacer"},
    ),
    # ----- Themes & Tweaks ---------------------------------------------
    E(
        "gnome-tweaks", "GNOME Tweaks", "Themes & Tweaks",
        "Customize the GNOME desktop",
        "GNOME Tweaks changes fonts, themes, window title bars, startup "
        "applications, and other desktop settings.",
        4.5, 260, "org.gnome.tweaks", "⚙", "#6b7c8f",
        {"apt": "gnome-tweaks", "pacman": "gnome-tweaks",
         "dnf": "gnome-tweaks", "zypper": "gnome-tweaks",
         "emerge": "gnome-extra/gnome-tweaks",
         "flatpak": "org.gnome.tweaks"},
        recommended=True, launch="gnome-tweaks",
    ),
    E(
        "kvantum", "Kvantum Manager", "Themes & Tweaks",
        "SVG theme engine for Qt applications",
        "Kvantum is a theme engine for Qt that draws widgets from SVG files. "
        "It changes the look of Qt programs to match your desktop.",
        4.5, 120, "kvantum", "◈", "#7c5cbf",
        {"apt": "qt5-style-kvantum", "pacman": "kvantum",
         "dnf": "kvantum", "zypper": "kvantum",
         "emerge": "x11-themes/kvantum"},
        launch="kvantummanager",
    ),
    # ----- Universal Access --------------------------------------------
    E(
        "orca", "Orca Screen Reader", "Universal Access",
        "Screen reader for the GNOME desktop",
        "Orca is a flexible screen reader. It reads the screen aloud and "
        "works with braille displays so blind users can use the desktop.",
        4.6, 90, "orca", "◉", "#4d8b9c",
        {"apt": "orca", "pacman": "orca", "dnf": "orca",
         "zypper": "orca", "emerge": "app-accessibility/orca",
         "flatpak": "org.gnome.Orca"},
        launch="orca",
    ),
]


def build_catalog(available_sources: Iterable[str]) -> List[Package]:
    """Return catalog packages that have at least one available source.

    Sources are ordered with the native backend first, then Flatpak, then
    Snap, so the preferred install source is predictable.
    """
    available = set(available_sources)
    native = [s for s in SOURCE_ORDER if s in NATIVE_SOURCES and s in available]
    others = [s for s in ("flatpak", "snap") if s in available]
    ordered = native + others
    packages: List[Package] = []
    for item in CATALOG_RAW:
        sources = {}
        for source in ordered:
            package_id = item["sources"].get(source)
            if package_id:
                sources[source] = package_id
        if not sources:
            continue
        packages.append(
            Package(
                slug=item["slug"],
                name=item["name"],
                category=item["category"],
                summary=item["summary"],
                description=item["description"],
                rating=item["rating"],
                votes=item["votes"],
                icon=item["icon"],
                glyph=item["glyph"],
                tint=item["tint"],
                new=item["new"],
                recommended=item["recommended"],
                launch=item["launch"],
                sources=sources,
            )
        )
    return packages


def catalog_categories() -> List[str]:
    return list(CATEGORIES)
