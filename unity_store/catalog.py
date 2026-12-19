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
         "flatpak": "net.sourceforge.Hugin"},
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
         "flatpak": "org.filezillaproject.Filezilla"},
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
        {"pacman": "telegram-desktop", "dnf": "telegram-desktop",
         "zypper": "telegram-desktop", "emerge": "net-im/telegram-desktop",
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
         "flatpak": "org.stellarium.Stellarium"},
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
    # ----- Themes & Tweaks ---------------------------------------------
    E(
        "gnome-tweaks", "GNOME Tweaks", "Themes & Tweaks",
        "Customize the GNOME desktop",
        "GNOME Tweaks changes fonts, themes, window title bars, startup "
        "applications, and other desktop settings.",
        4.5, 260, "org.gnome.tweaks", "⚙", "#6b7c8f",
        {"apt": "gnome-tweaks", "pacman": "gnome-tweaks",
         "dnf": "gnome-tweaks", "zypper": "gnome-tweaks",
         "emerge": "gnome-extra/gnome-tweaks"},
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
         "zypper": "orca", "emerge": "app-accessibility/orca"},
        launch="orca",
    ),
    # ----- Games (classic open source titles) -------------------------
    E(
        "supertux", "SuperTux 2", "Games",
        "Run and jump through the icy world of Tux",
        "SuperTux is a classic side-scrolling platform game. Guide Tux "
        "through snowy hills, defeat enemies, and collect bonuses across "
        "many hand-made levels.",
        4.8, 512, "supertux", "❄", "#4f8fbf",
        {"apt": "supertux", "pacman": "supertux", "dnf": "supertux",
         "zypper": "supertux", "emerge": "games-arcade/supertux",
         "flatpak": "org.supertuxproject.SuperTux"},
        new=True, launch="supertux",
    ),
    E(
        "hedgewars", "Hedgewars", "Games",
        "Turn-based artillery game with funny hedgehogs",
        "Hedgewars is a 2D artillery game. Teams of hedgehogs take turns "
        "to blow each other up with a strange mix of weapons.",
        4.5, 186, "hedgewars", "♞", "#8a6d3b",
        {"apt": "hedgewars", "pacman": "hedgewars", "dnf": "hedgewars",
         "zypper": "hedgewars", "emerge": "games-arcade/hedgewars"},
        launch="hedgewars",
    ),
    E(
        "wesnoth", "The Battle for Wesnoth", "Games",
        "Turn-based strategy game in a fantasy world",
        "Wesnoth is a turn-based strategy game with tactical battles on "
        "hex maps. It includes many campaigns, multiplayer play, and a "
        "map editor.",
        4.7, 640, "wesnoth", "⚔", "#a05a2c",
        {"apt": "wesnoth", "pacman": "wesnoth", "dnf": "wesnoth",
         "zypper": "wesnoth", "emerge": "games-strategy/wesnoth",
         "flatpak": "org.wesnoth.Wesnoth"},
        recommended=True, launch="wesnoth",
    ),
    E(
        "openttd", "OpenTTD", "Games",
        "Transport simulation game",
        "OpenTTD is an open source transport simulation. Build rail "
        "lines, roads, ships, and airports, and grow a transport company.",
        4.8, 588, "openttd", "⛟", "#3f7f4f",
        {"apt": "openttd", "pacman": "openttd", "dnf": "openttd",
         "zypper": "openttd", "emerge": "games-simulation/openttd",
         "flatpak": "org.openttd.OpenTTD"},
        recommended=True, launch="openttd",
    ),
    E(
        "frozen-bubble", "Frozen Bubble", "Games",
        "Bubble shooter puzzle game",
        "Frozen Bubble is a colorful puzzle game. Shoot colored bubbles to "
        "match three or more and clear the screen.",
        4.4, 148, "frozen-bubble", "●", "#4a90c2",
        {"apt": "frozen-bubble", "pacman": "frozen-bubble",
         "dnf": "frozen-bubble", "emerge": "games-puzzle/frozen-bubble"},
        launch="frozen-bubble",
    ),
    E(
        "xonotic", "Xonotic", "Games",
        "Fast-paced first-person shooter",
        "Xonotic is a free first-person shooter with fast movement and "
        "many game modes. It runs on its own engine and has online play.",
        4.6, 214, "xonotic", "✹", "#b5533c",
        {"pacman": "xonotic", "dnf": "xonotic",
         "emerge": "games-fps/xonotic", "flatpak": "org.xonotic.Xonotic",
         "snap": "xonotic"},
        launch="xonotic",
    ),
    E(
        "openarena", "OpenArena", "Games",
        "Free arena first-person shooter",
        "OpenArena is a free shooter in the style of classic arena "
        "games. It has bots, online play, and many maps.",
        4.2, 132, "openarena", "✹", "#7a5a9a",
        {"apt": "openarena", "pacman": "openarena", "dnf": "openarena",
         "emerge": "games-fps/openarena"},
        launch="openarena",
    ),
    E(
        "warzone2100", "Warzone 2100", "Games",
        "Real-time strategy and tactics game",
        "Warzone 2100 is a real-time strategy game set in a future "
        "wasteland. Design units, build bases, and fight for control.",
        4.6, 274, "warzone2100", "⚙", "#8c6239",
        {"apt": "warzone2100", "pacman": "warzone2100",
         "dnf": "warzone2100", "zypper": "warzone2100",
         "emerge": "games-strategy/warzone2100",
         "flatpak": "net.wz2100.wz2100"},
        launch="warzone2100",
    ),
    E(
        "luanti", "Luanti", "Games",
        "Open source voxel sandbox",
        "Luanti, formerly Minetest, is a voxel game engine and sandbox "
        "game. Build, mine, and explore, or install many community games.",
        4.7, 830, "minetest", "■", "#5c8a3c",
        {"apt": "minetest", "pacman": "minetest", "dnf": "minetest",
         "zypper": "minetest", "emerge": "games-action/minetest",
         "flatpak": "org.luanti.luanti"},
        new=True, launch="minetest",
    ),
    E(
        "pingus", "Pingus", "Games",
        "Puzzle game with little penguins",
        "Pingus is a free puzzle game in the style of Lemmings. Guide "
        "penguins through each level and save them all.",
        4.4, 96, "pingus", "☃", "#5f9ea0",
        {"apt": "pingus", "pacman": "pingus", "dnf": "pingus",
         "emerge": "games-puzzle/pingus"},
        launch="pingus",
    ),
    E(
        "extremetuxracer", "Extreme Tux Racer", "Games",
        "Downhill racing on snow and ice",
        "Extreme Tux Racer is a fast downhill racing game. Slide down "
        "snowy slopes, collect fish, and beat the clock.",
        4.3, 118, "extremetuxracer", "⛷", "#3f8fbf",
        {"apt": "extremetuxracer", "pacman": "extremetuxracer",
         "dnf": "extremetuxracer", "zypper": "extremetuxracer",
         "emerge": "games-sports/extremetuxracer"},
        launch="etr",
    ),
    E(
        "endless-sky", "Endless Sky", "Games",
        "Space trading and combat game",
        "Endless Sky is a 2D space game. Trade, explore, upgrade your "
        "ship, and take part in a long story campaign.",
        4.7, 226, "endless-sky", "➤", "#3d5a80",
        {"apt": "endless-sky", "pacman": "endless-sky",
         "dnf": "endless-sky", "zypper": "endless-sky",
         "emerge": "games-action/endless-sky"},
        launch="endless-sky",
    ),
    E(
        "openrct2", "OpenRCT2", "Games",
        "Roller coaster theme park simulator",
        "OpenRCT2 is an open source theme park simulator. Build rides, "
        "manage guests, and share parks with the community.",
        4.8, 342, "openrct2", "🎢", "#a85d3b",
        {"apt": "openrct2", "pacman": "openrct2", "dnf": "openrct2",
         "flatpak": "io.openrct2.OpenRCT2"},
        new=True, launch="openrct2",
    ),
    E(
        "pychess", "PyChess", "Games",
        "Chess client and game analysis tool",
        "PyChess is a chess game and analysis tool. Play against the "
        "computer, study games, and play online.",
        4.5, 104, "pychess", "♟", "#6b6b6b",
        {"apt": "pychess", "pacman": "pychess", "dnf": "pychess"},
        launch="pychess",
    ),
    # ----- Games (launchers and emulators) ----------------------------
    E(
        "lutris", "Lutris", "Games",
        "Game launcher for many platforms",
        "Lutris is a game manager. It installs and starts games from "
        "Steam, GOG, emulators, and other sources in one place.",
        4.6, 388, "lutris", "♜", "#c27b2c",
        {"apt": "lutris", "pacman": "lutris", "dnf": "lutris",
         "flatpak": "net.lutris.Lutris"},
        recommended=True, launch="lutris",
    ),
    E(
        "heroic-games-launcher", "Heroic Games Launcher", "Games",
        "Epic, GOG, and Amazon game launcher",
        "Heroic is an open source game launcher for Epic Games, GOG, and "
        "Amazon Games on Linux.",
        4.7, 256, "heroic", "⚔", "#5b4a8a",
        {"flatpak": "com.heroicgameslauncher.hgl"},
        new=True, launch="heroic",
    ),
    E(
        "bottles", "Bottles", "Games",
        "Run Windows software with Wine",
        "Bottles manages Wine prefixes in a simple graphical interface. "
        "Install Windows apps and games, then start them easily.",
        4.5, 204, "bottles", "🍾", "#3f6e7a",
        {"flatpak": "com.usebottles.bottles"},
        launch="com.usebottles.bottles",
    ),
    E(
        "wine", "Wine", "Games",
        "Run Windows applications on Linux",
        "Wine lets Windows programs run on Linux without an emulator. "
        "It provides the libraries that Windows applications need.",
        4.4, 472, "wine", "🍷", "#8a3b4a",
        {"apt": "wine", "pacman": "wine", "dnf": "wine",
         "zypper": "wine", "emerge": "app-emulation/wine-vanilla"},
        launch="wine",
    ),
    E(
        "playonlinux", "PlayOnLinux", "Games",
        "Graphical front end for Wine",
        "PlayOnLinux helps you install and run Windows games and "
        "programs with Wine. It sets up separate prefixes for each app.",
        4.1, 138, "playonlinux", "🍷", "#7a5a8a",
        {"apt": "playonlinux", "pacman": "playonlinux",
         "dnf": "playonlinux", "zypper": "playonlinux"},
        launch="playonlinux",
    ),
    E(
        "retroarch", "RetroArch", "Games",
        "Multi-system emulator front end",
        "RetroArch runs many classic game systems through emulator cores. "
        "It has a unified menu, shaders, and online features.",
        4.7, 610, "retroarch", "🎮", "#3a3a4a",
        {"apt": "retroarch", "pacman": "retroarch", "dnf": "retroarch",
         "zypper": "retroarch", "emerge": "games-emulation/retroarch",
         "flatpak": "org.libretro.RetroArch", "snap": "retroarch"},
        recommended=True, launch="retroarch",
    ),
    E(
        "dolphin-emu", "Dolphin Emulator", "Games",
        "GameCube and Wii emulator",
        "Dolphin plays Nintendo GameCube and Wii games in high "
        "definition. It supports controllers, save states, and fixes for "
        "many games.",
        4.8, 486, "dolphin-emu", "🐬", "#2f79b8",
        {"apt": "dolphin-emu", "pacman": "dolphin-emu",
         "dnf": "dolphin-emu", "zypper": "dolphin-emu",
         "emerge": "games-emulation/dolphin",
         "flatpak": "org.DolphinEmu.dolphin-emu"},
        new=True, launch="dolphin-emu",
    ),
    E(
        "ppsspp", "PPSSPP", "Games",
        "PlayStation Portable emulator",
        "PPSSPP plays PSP games on your desktop. It scales to high "
        "resolution and supports save states, cheats, and controllers.",
        4.7, 392, "ppsspp", "🎮", "#2c6e9c",
        {"pacman": "ppsspp", "dnf": "ppsspp",
         "emerge": "games-emulation/ppsspp",
         "flatpak": "org.ppsspp.PPSSPP"},
        launch="ppsspp",
    ),
    E(
        "pcsx2", "PCSX2", "Games",
        "PlayStation 2 emulator",
        "PCSX2 emulates the PlayStation 2. It runs many games with "
        "upscaled graphics, save states, and controller support.",
        4.7, 428, "pcsx2", "🎮", "#3b4a8a",
        {"apt": "pcsx2", "pacman": "pcsx2", "dnf": "pcsx2",
         "flatpak": "net.pcsx2.PCSX2"},
        new=True, launch="pcsx2-qt",
    ),
    E(
        "duckstation", "DuckStation", "Games",
        "PlayStation 1 emulator",
        "DuckStation is a fast PlayStation emulator. It adds high "
        "resolution graphics, save states, and rewind.",
        4.6, 184, "duckstation", "🦆", "#c9a227",
        {"flatpak": "org.duckstation.DuckStation"},
        new=True, launch="duckstation-qt",
    ),
    E(
        "rpcs3", "RPCS3", "Games",
        "PlayStation 3 emulator",
        "RPCS3 emulates the PlayStation 3 on modern PCs. It runs a "
        "growing list of games and homebrew software.",
        4.4, 168, "rpcs3", "🎮", "#4a4a5a",
        {"flatpak": "net.rpcs3.RPCS3"},
        launch="rpcs3",
    ),
    E(
        "dosbox", "DOSBox", "Games",
        "Run classic DOS programs and games",
        "DOSBox emulates an MS-DOS computer. It runs old games and "
        "software in a simple window.",
        4.5, 214, "dosbox", "◰", "#6b7a8a",
        {"apt": "dosbox", "pacman": "dosbox", "dnf": "dosbox",
         "zypper": "dosbox", "emerge": "games-emulation/dosbox"},
        launch="dosbox",
    ),
    E(
        "scummvm", "ScummVM", "Games",
        "Run classic point-and-click adventures",
        "ScummVM plays many classic adventure games on modern systems. "
        "It supports a long list of game engines and languages.",
        4.7, 268, "scummvm", "🗺", "#4f7a4f",
        {"apt": "scummvm", "pacman": "scummvm", "dnf": "scummvm",
         "zypper": "scummvm", "emerge": "games-emulation/scummvm",
         "flatpak": "org.scummvm.ScummVM"},
        launch="scummvm",
    ),
    E(
        "mame", "MAME", "Games",
        "Arcade machine emulator",
        "MAME keeps arcade history alive. It emulates thousands of "
        "classic arcade machines and their games.",
        4.6, 196, "mame", "🕹", "#8a4a3a",
        {"apt": "mame", "pacman": "mame", "dnf": "mame",
         "emerge": "games-emulation/mame"},
        launch="mame",
    ),
    E(
        "fceux", "FCEUX", "Games",
        "NES and Famicom emulator",
        "FCEUX is an emulator for the Nintendo Entertainment System. It "
        "has tools for debugging, cheats, and network play.",
        4.4, 92, "fceux", "🎮", "#a04a4a",
        {"apt": "fceux", "pacman": "fceux", "dnf": "fceux",
         "emerge": "games-emulation/fceux"},
        launch="fceux",
    ),
    E(
        "snes9x", "Snes9x", "Games",
        "Super Nintendo emulator",
        "Snes9x is an emulator for the Super Nintendo. It runs most SNES "
        "games with good speed and sound.",
        4.5, 108, "snes9x", "🎮", "#5a4a9a",
        {"pacman": "snes9x-gtk", "dnf": "snes9x", "zypper": "snes9x",
         "flatpak": "com.snes9x.Snes9x"},
        launch="snes9x-gtk",
    ),
    E(
        "stella", "Stella", "Games",
        "Atari 2600 emulator",
        "Stella emulates the Atari 2600. It runs classic cartridges and "
        "has debugging tools for developers.",
        4.3, 74, "stella", "🕹", "#a06a3a",
        {"apt": "stella", "pacman": "stella", "dnf": "stella",
         "emerge": "games-emulation/stella"},
        launch="stella",
    ),
    E(
        "melonds", "melonDS", "Games",
        "Nintendo DS emulator",
        "melonDS is an emulator for the Nintendo DS. It focuses on speed "
        "and accuracy, and it supports local wireless play.",
        4.6, 126, "melonds", "🎮", "#8a4a8a",
        {"pacman": "melonds", "flatpak": "net.kuribo64.melonDS",
         "snap": "melonds"},
        launch="melonDS",
    ),
    # ----- Developer Tools (game engines and tools) -------------------
    E(
        "godot", "Godot Engine", "Developer Tools",
        "2D and 3D game engine",
        "Godot is a free game engine for 2D and 3D games. It has a full "
        "editor, its own scripting language, and exports to many platforms.",
        4.8, 640, "godot", "🤖", "#3f7fbf",
        {"apt": "godot3", "pacman": "godot", "dnf": "godot",
         "zypper": "godot", "emerge": "dev-games/godot",
         "flatpak": "org.godotengine.Godot"},
        new=True, recommended=True, launch="godot",
    ),
    E(
        "love", "LÖVE", "Developer Tools",
        "Framework for making 2D games in Lua",
        "LÖVE is a framework for 2D games. You write games in Lua, and "
        "LÖVE runs them on Windows, macOS, Linux, and mobile.",
        4.6, 246, "love", "♥", "#c94f7c",
        {"apt": "love", "pacman": "love", "dnf": "love",
         "zypper": "love", "emerge": "dev-games/love",
         "flatpak": "org.love2d.love2d"},
        launch="love",
    ),
    E(
        "renpy", "Ren'Py", "Developer Tools",
        "Visual novel engine",
        "Ren'Py is an engine for visual novels and story games. It has a "
        "script language, save and load support, and many effects.",
        4.5, 152, "renpy", "✎", "#7a5aa0",
        {"apt": "renpy", "pacman": "renpy", "dnf": "renpy",
         "zypper": "renpy"},
        launch="renpy",
    ),
    E(
        "tic80", "TIC-80", "Developer Tools",
        "Fantasy console for small games",
        "TIC-80 is a tiny fantasy computer. Make small games with built-in "
        "tools for code, graphics, sound, and music.",
        4.5, 118, "tic80", "▣", "#3f8a7a",
        {"flatpak": "com.tic80.TIC_80"},
        launch="tic80",
    ),
    E(
        "qtcreator", "Qt Creator", "Developer Tools",
        "IDE for Qt and C++ development",
        "Qt Creator is an integrated development environment. It has a "
        "code editor, visual designer, debugger, and build tools.",
        4.5, 186, "qtcreator", "⌘", "#4a9a5a",
        {"apt": "qtcreator", "pacman": "qtcreator", "dnf": "qtcreator",
         "zypper": "qtcreator", "emerge": "dev-qt/qt-creator"},
        launch="qtcreator",
    ),
    E(
        "vscodium", "VSCodium", "Developer Tools",
        "Code editor without telemetry",
        "VSCodium is a community build of VS Code. It has the same "
        "editor and extensions without Microsoft telemetry.",
        4.6, 312, "vscodium", "⌨", "#3f6fa8",
        {"pacman": "vscodium-bin", "flatpak": "com.vscodium.codium",
         "snap": "codium"},
        new=True, launch="codium",
    ),
    E(
        "zed", "Zed", "Developer Tools",
        "Fast collaborative code editor",
        "Zed is a fast code editor. It focuses on speed, clean UI, and "
        "live collaboration.",
        4.5, 142, "zed", "✎", "#4a7a8a",
        {"flatpak": "dev.zed.Zed"},
        new=True, launch="zed",
    ),
    E(
        "thonny", "Thonny", "Developer Tools",
        "Python IDE for beginners",
        "Thonny is a Python editor made for beginners. It shows how the "
        "interpreter runs your code, step by step.",
        4.5, 128, "thonny", "🐍", "#4a8a6a",
        {"apt": "thonny", "pacman": "thonny", "dnf": "thonny",
         "zypper": "thonny", "flatpak": "org.thonny.Thonny"},
        launch="thonny",
    ),
    E(
        "spyder", "Spyder", "Developer Tools",
        "Scientific Python IDE",
        "Spyder is an IDE for data science. It has a code editor, IPython "
        "console, variable explorer, and plots.",
        4.4, 164, "spyder", "🕸", "#a04a5a",
        {"apt": "spyder", "pacman": "spyder", "dnf": "spyder",
         "zypper": "python3-spyder"},
        launch="spyder",
    ),
    E(
        "bluefish", "Bluefish", "Developer Tools",
        "Editor for web and script languages",
        "Bluefish is a light editor for web pages and scripts. It has "
        "syntax highlighting, code snippets, and a file browser.",
        4.3, 112, "bluefish", "✎", "#3f7f9a",
        {"apt": "bluefish", "pacman": "bluefish", "dnf": "bluefish",
         "zypper": "bluefish", "emerge": "app-editors/bluefish"},
        launch="bluefish",
    ),
    E(
        "gitg", "gitg", "Developer Tools",
        "Git repository viewer",
        "gitg shows the history of Git repositories. Browse commits, "
        "branches, and changes with a clear interface.",
        4.2, 86, "gitg", "⎇", "#5a7a5a",
        {"apt": "gitg", "pacman": "gitg", "dnf": "gitg",
         "flatpak": "org.gnome.gitg"},
        launch="gitg",
    ),
    E(
        "git-cola", "Git Cola", "Developer Tools",
        "Graphical Git client",
        "Git Cola is a Git client. Stage files, write commits, and "
        "browse history from a simple window.",
        4.3, 94, "git-cola", "⎇", "#8a6a3a",
        {"apt": "git-cola", "pacman": "git-cola", "dnf": "git-cola",
         "zypper": "git-cola"},
        launch="git-cola",
    ),
    E(
        "arduino-ide", "Arduino IDE", "Developer Tools",
        "Write code for Arduino boards",
        "Arduino IDE writes, builds, and uploads code for Arduino boards. "
        "It includes many libraries and board profiles.",
        4.4, 232, "arduino", "⚡", "#3f8a8a",
        {"apt": "arduino", "pacman": "arduino-ide",
         "flatpak": "cc.arduino.IDE2"},
        launch="arduino",
    ),
    # ----- Office suites and productivity -----------------------------
    E(
        "onlyoffice", "ONLYOFFICE Desktop Editors", "Office",
        "Office suite for documents, sheets, and slides",
        "ONLYOFFICE edits text documents, spreadsheets, and presentations. "
        "It works with Microsoft Office formats and team collaboration.",
        4.5, 284, "onlyoffice-desktopeditors", "▤", "#c94f2c",
        {"flatpak": "org.onlyoffice.desktopeditors",
         "snap": "onlyoffice-desktopeditors"},
        new=True, recommended=True, launch="onlyoffice-desktopeditors",
    ),
    E(
        "wps-office", "WPS Office", "Office",
        "Light office suite with a familiar look",
        "WPS Office has Writer, Spreadsheets, and Presentation. It opens "
        "Microsoft Office files and has a PDF viewer.",
        4.3, 196, "wps-office", "▤", "#b83a3a",
        {"flatpak": "com.wps.Office", "snap": "wps-office"},
        launch="wps",
    ),
    E(
        "collabora-office", "Collabora Office", "Office",
        "Office suite for documents, sheets, and slides",
        "Collabora Office edits text documents, spreadsheets, and "
        "presentations. It opens Microsoft Office files and runs on "
        "desktop and mobile.",
        4.2, 134, "com.collaboraoffice.Office", "▤", "#2f6fa8",
        {"flatpak": "com.collaboraoffice.Office"},
        new=True,
    ),
    E(
        "calligra", "Calligra Suite", "Office",
        "KDE office and creative suite",
        "Calligra is an office suite with Words, Sheets, Stage, and Karbon. "
        "It has a modern interface that fits the KDE desktop.",
        4.2, 118, "calligrawords", "▤", "#4a7a9a",
        {"apt": "calligra", "pacman": "calligra", "dnf": "calligra",
         "zypper": "calligra", "emerge": "app-office/calligra"},
        launch="calligrawords",
    ),
    E(
        "abiword", "AbiWord", "Office",
        "Lightweight word processor",
        "AbiWord is a light word processor. It opens many document "
        "formats and runs well on older computers.",
        4.1, 126, "abiword", "✎", "#3f7f8a",
        {"apt": "abiword", "pacman": "abiword", "dnf": "abiword",
         "zypper": "abiword", "emerge": "app-office/abiword"},
        launch="abiword",
    ),
    E(
        "gnumeric", "Gnumeric", "Office",
        "Fast spreadsheet application",
        "Gnumeric is a spreadsheet program. It has many functions, good "
        "import and export, and accurate calculations.",
        4.4, 142, "gnumeric", "▦", "#4a8a5a",
        {"apt": "gnumeric", "pacman": "gnumeric", "dnf": "gnumeric",
         "zypper": "gnumeric", "emerge": "app-office/gnumeric"},
        launch="gnumeric",
    ),
    E(
        "scribus", "Scribus", "Office",
        "Desktop publishing and page layout",
        "Scribus is a desktop publishing tool. Design books, posters, "
        "flyers, and magazines, then export print-ready PDF files.",
        4.4, 172, "scribus", "▤", "#3f6f9a",
        {"apt": "scribus", "pacman": "scribus", "dnf": "scribus",
         "zypper": "scribus", "emerge": "app-office/scribus"},
        launch="scribus",
    ),
    E(
        "evolution", "Evolution", "Office",
        "Mail, calendar, and contacts",
        "Evolution is a personal information manager. It handles email, "
        "calendars, contacts, tasks, and notes in one app.",
        4.2, 148, "org.gnome.Evolution", "✉", "#7a5a9a",
        {"apt": "evolution", "pacman": "evolution", "dnf": "evolution",
         "zypper": "evolution", "emerge": "mail-client/evolution",
         "flatpak": "org.gnome.Evolution"},
        launch="evolution",
    ),
    E(
        "focuswriter", "FocusWriter", "Office",
        "Distraction-free writing environment",
        "FocusWriter is a simple writing tool. It hides everything except "
        "your text and tracks daily writing goals.",
        4.4, 106, "focuswriter", "✍", "#6a8a5a",
        {"apt": "focuswriter", "pacman": "focuswriter",
         "flatpak": "org.gottcode.FocusWriter"},
        launch="focuswriter",
    ),
    E(
        "zim", "Zim", "Office",
        "Personal wiki and note organizer",
        "Zim keeps notes in a personal wiki. Link pages, add tasks, and "
        "organize your ideas in a desktop notebook.",
        4.4, 122, "zim", "▤", "#6a6a9a",
        {"apt": "zim", "pacman": "zim", "dnf": "zim",
         "flatpak": "org.zim_wiki.Zim"},
        launch="zim",
    ),
    E(
        "joplin", "Joplin", "Office",
        "Open source note taking app",
        "Joplin stores notes and to-do lists. It supports Markdown, "
        "attachments, search, and sync with many services.",
        4.6, 218, "joplin", "✎", "#3f5f8a",
        {"flatpak": "net.cozic.joplin_desktop", "snap": "joplin-desktop"},
        new=True, launch="joplin",
    ),
    E(
        "obsidian", "Obsidian", "Office",
        "Markdown knowledge base",
        "Obsidian writes notes in Markdown files on your computer. Link "
        "notes together and view them as a graph.",
        4.6, 246, "obsidian", "◆", "#6a4a9a",
        {"flatpak": "md.obsidian.Obsidian", "snap": "obsidian"},
        new=True, launch="obsidian",
    ),
    E(
        "xournalpp", "Xournal++", "Office",
        "Handwriting notes and PDF annotation",
        "Xournal++ takes handwritten notes, draws sketches, and writes on "
        "PDF files. It works with pen tablets and touch screens.",
        4.6, 182, "xournalpp", "✎", "#4a7a9a",
        {"apt": "xournalpp", "pacman": "xournalpp", "dnf": "xournalpp",
         "zypper": "xournalpp", "emerge": "app-text/xournalpp",
         "flatpak": "com.github.xournalpp.xournalpp"},
        launch="xournalpp",
    ),
    E(
        "okular", "Okular", "Office",
        "Universal document viewer",
        "Okular opens PDF, EPUB, images, and many other documents. It "
        "supports annotations, forms, and text selection.",
        4.5, 204, "okular", "▤", "#3f7a9a",
        {"apt": "okular", "pacman": "okular", "dnf": "okular",
         "zypper": "okular", "emerge": "kde-apps/okular",
         "flatpak": "org.kde.okular"},
        launch="okular",
    ),
    E(
        "evince", "Document Viewer", "Office",
        "Simple document viewer for the desktop",
        "Evince opens PDF, PostScript, and many other document formats. "
        "It is simple, fast, and easy to read.",
        4.3, 189, "org.gnome.Evince", "▤", "#8a5a4a",
        {"apt": "evince", "pacman": "evince", "dnf": "evince",
         "zypper": "evince", "emerge": "app-text/evince",
         "flatpak": "org.gnome.Evince"},
        launch="evince",
    ),
    E(
        "gnucash", "GnuCash", "Office",
        "Personal and small business accounting",
        "GnuCash tracks income, expenses, bank accounts, and stocks. It "
        "works for personal budgets and small business books.",
        4.3, 156, "gnucash", "§", "#5a8a5a",
        {"apt": "gnucash", "pacman": "gnucash", "dnf": "gnucash",
         "zypper": "gnucash", "emerge": "app-office/gnucash",
         "flatpak": "org.gnucash.GnuCash"},
        launch="gnucash",
    ),
    # ----- Graphics editors and photo tools ---------------------------
    E(
        "pinta", "Pinta", "Graphics",
        "Simple raster image editor",
        "Pinta is a light image editor. Draw, paint, add effects, and edit "
        "layers in a simple window.",
        4.4, 212, "pinta", "🎨", "#b86a3c",
        {"apt": "pinta", "pacman": "pinta", "dnf": "pinta",
         "flatpak": "com.github.PintaProject.Pinta", "snap": "pinta"},
        new=True, launch="pinta",
    ),
    E(
        "mypaint", "MyPaint", "Graphics",
        "Painting program for digital artists",
        "MyPaint is for fast painting and sketching. It has many brushes "
        "and an endless canvas.",
        4.3, 118, "mypaint", "🖌", "#5a8a8a",
        {"apt": "mypaint", "pacman": "mypaint", "dnf": "mypaint",
         "zypper": "mypaint", "emerge": "media-gfx/mypaint",
         "flatpak": "org.mypaint.MyPaint"},
        launch="mypaint",
    ),
    E(
        "kolourpaint", "KolourPaint", "Graphics",
        "Easy-to-use paint program",
        "KolourPaint is a simple paint tool. It is good for quick edits, "
        "screenshots, and basic drawing.",
        4.1, 84, "kolourpaint", "🎨", "#3f7a9a",
        {"apt": "kolourpaint", "pacman": "kolourpaint",
         "dnf": "kolourpaint", "zypper": "kolourpaint",
         "emerge": "kde-apps/kolourpaint"},
        launch="kolourpaint",
    ),
    E(
        "gthumb", "gThumb", "Graphics",
        "Image viewer and browser",
        "gThumb views images and organizes photo folders. It can crop, "
        "resize, rotate, and convert pictures.",
        4.2, 96, "gthumb", "▣", "#6a8a5a",
        {"apt": "gthumb", "pacman": "gthumb", "dnf": "gthumb",
         "zypper": "gthumb", "emerge": "media-gfx/gthumb",
         "flatpak": "org.gnome.gThumb"},
        launch="gthumb",
    ),
    E(
        "shotwell", "Shotwell", "Graphics",
        "Photo organizer and viewer",
        "Shotwell imports, tags, and edits photos. It has basic tools for "
        "crop, color, and rotation.",
        4.3, 144, "org.gnome.Shotwell", "📷", "#4a7a8a",
        {"apt": "shotwell", "pacman": "shotwell", "dnf": "shotwell",
         "zypper": "shotwell", "emerge": "media-gfx/shotwell",
         "flatpak": "org.gnome.Shotwell"},
        launch="shotwell",
    ),
    E(
        "digikam", "digiKam", "Graphics",
        "Advanced photo management suite",
        "digiKam manages large photo collections. It has tags, faces, "
        "RAW support, and batch editing.",
        4.5, 162, "digikam", "📷", "#5a7a9a",
        {"apt": "digikam", "pacman": "digikam", "dnf": "digikam",
         "zypper": "digikam", "emerge": "media-gfx/digikam",
         "flatpak": "org.kde.digikam"},
        launch="digikam",
    ),
    E(
        "openscad", "OpenSCAD", "Graphics",
        "Script-based 3D CAD modeling",
        "OpenSCAD makes 3D models with a simple script language. It is "
        "made for parametric design and 3D printing.",
        4.5, 208, "openscad", "⬡", "#c9a227",
        {"apt": "openscad", "pacman": "openscad", "dnf": "openscad",
         "zypper": "openscad", "emerge": "media-gfx/openscad",
         "flatpak": "org.openscad.OpenSCAD"},
        launch="openscad",
    ),
    E(
        "sweethome3d", "Sweet Home 3D", "Graphics",
        "Interior design application",
        "Sweet Home 3D designs house interiors in 2D and 3D. Place "
        "furniture, change walls, and view the result in 3D.",
        4.4, 152, "sweethome3d", "🏠", "#8a6a4a",
        {"apt": "sweethome3d", "pacman": "sweethome3d",
         "flatpak": "com.sweethome3d.Sweethome3d"},
        launch="sweethome3d",
    ),
    E(
        "librecad", "LibreCAD", "Graphics",
        "2D computer-aided design tool",
        "LibreCAD draws 2D technical plans. Use it for floor plans, "
        "mechanical parts, and DXF files.",
        4.3, 128, "librecad", "⌗", "#a04a3a",
        {"apt": "librecad", "pacman": "librecad", "dnf": "librecad",
         "zypper": "librecad", "emerge": "media-gfx/librecad"},
        launch="librecad",
    ),
    E(
        "homebank", "HomeBank", "Office",
        "Personal finance manager",
        "HomeBank tracks accounts, budgets, and scheduled payments. It has "
        "clear charts and import tools.",
        4.4, 118, "homebank", "€", "#4a8a7a",
        {"apt": "homebank", "pacman": "homebank", "dnf": "homebank",
         "zypper": "homebank", "emerge": "app-office/homebank"},
        launch="homebank",
    ),
    # ----- Science, education, books, and fonts -----------------------
    E(
        "qgis", "QGIS", "Science & Engineering",
        "Geographic information system",
        "QGIS views, edits, and analyzes map data. It handles many "
        "formats and supports plugins.",
        4.6, 184, "qgis", "🌍", "#4a8a3a",
        {"apt": "qgis", "pacman": "qgis", "dnf": "qgis",
         "zypper": "qgis", "emerge": "sci-geosciences/qgis",
         "flatpak": "org.qgis.qgis"},
        launch="qgis",
    ),
    E(
        "rstudio", "RStudio", "Science & Engineering",
        "IDE for R and data analysis",
        "RStudio is an environment for R. It has a console, editor, plots, "
        "and project tools.",
        4.6, 212, "rstudio", "📊", "#3f6fa8",
        {"snap": "rstudio"},
        launch="rstudio",
    ),
    E(
        "kstars", "KStars", "Science & Engineering",
        "Desktop planetarium",
        "KStars shows the night sky from any place on Earth. It includes "
        "many stars, planets, and deep-sky objects.",
        4.5, 146, "kstars", "✦", "#3a4a7a",
        {"apt": "kstars", "pacman": "kstars", "dnf": "kstars",
         "zypper": "kstars", "emerge": "sci-astronomy/kstars"},
        launch="kstars",
    ),
    E(
        "celestia", "Celestia", "Science & Engineering",
        "Real-time 3D space simulation",
        "Celestia lets you travel through the solar system and beyond. It "
        "shows planets, moons, and stars in 3D.",
        4.4, 132, "celestia", "🪐", "#4a5a8a",
        {"pacman": "celestia", "dnf": "celestia", "zypper": "celestia",
         "emerge": "sci-astronomy/celestia"},
        launch="celestia-gtk",
    ),
    E(
        "maxima", "Maxima", "Science & Engineering",
        "Computer algebra system",
        "Maxima does symbolic and numeric math. It handles algebra, "
        "calculus, matrices, and plotting.",
        4.4, 118, "maxima", "∑", "#8a5a3a",
        {"apt": "maxima", "pacman": "maxima", "dnf": "maxima",
         "zypper": "maxima", "emerge": "sci-mathematics/maxima"},
        launch="maxima",
    ),
    E(
        "avogadro", "Avogadro", "Science & Engineering",
        "Molecular editor and visualizer",
        "Avogadro builds and views 3D molecules. It is used for chemistry "
        "teaching and research.",
        4.3, 92, "avogadro", "⚛", "#4a7a8a",
        {"apt": "avogadro", "pacman": "avogadro", "dnf": "avogadro",
         "zypper": "avogadro", "emerge": "sci-chemistry/avogadro"},
        launch="avogadro",
    ),
    E(
        "fritzing", "Fritzing", "Science & Engineering",
        "Electronics design tool",
        "Fritzing helps design electronic circuits and printed circuit "
        "boards. It has a library of common parts.",
        4.3, 164, "fritzing", "⚡", "#a04a3a",
        {"apt": "fritzing", "pacman": "fritzing",
         "flatpak": "org.fritzing.Fritzing"},
        launch="fritzing",
    ),
    E(
        "tuxtype", "Tux Typing", "Education",
        "Typing tutor game for children",
        "Tux Typing teaches typing with fun games. It has several game "
        "modes and many word lists.",
        4.2, 68, "tuxtype", "⌨", "#3f7a9a",
        {"apt": "tuxtype", "pacman": "tuxtype", "dnf": "tuxtype",
         "zypper": "tuxtype"},
        launch="tuxtype",
    ),
    E(
        "tuxmath", "Tux of Math Command", "Education",
        "Math arcade game for children",
        "Tux of Math Command trains arithmetic skills with arcade-style "
        "games. It is made for young learners.",
        4.2, 74, "tuxmath", "➗", "#8a6a3a",
        {"apt": "tuxmath", "pacman": "tuxmath", "dnf": "tuxmath",
         "zypper": "tuxmath"},
        launch="tuxmath",
    ),
    E(
        "kturtle", "KTurtle", "Education",
        "Learn programming with turtle graphics",
        "KTurtle teaches basic programming. Write simple commands and "
        "watch the turtle draw.",
        4.3, 86, "kturtle", "🐢", "#4a8a5a",
        {"apt": "kturtle", "pacman": "kturtle", "dnf": "kturtle",
         "zypper": "kturtle", "emerge": "kde-apps/kturtle"},
        launch="kturtle",
    ),
    E(
        "anki", "Anki", "Education",
        "Flashcards for memory training",
        "Anki helps you remember facts with spaced repetition. Make decks, "
        "add images and audio, and sync your progress.",
        4.7, 392, "anki", "▣", "#3f6fa8",
        {"pacman": "anki", "flatpak": "net.ankiweb.Anki"},
        recommended=True, launch="anki",
    ),
    E(
        "foliate", "Foliate", "Books & Magazines",
        "Modern e-book reader",
        "Foliate reads EPUB and other e-books. It has a clean reading "
        "view, themes, bookmarks, and annotations.",
        4.5, 128, "com.github.johnfactotum.Foliate", "▤", "#5a7a5a",
        {"apt": "foliate", "pacman": "foliate", "dnf": "foliate",
         "flatpak": "com.github.johnfactotum.Foliate"},
        new=True, launch="foliate",
    ),
    E(
        "zathura", "Zathura", "Books & Magazines",
        "Minimal document and e-book viewer",
        "Zathura is a fast document viewer. It opens PDF, EPUB, and "
        "comic book files with keyboard controls.",
        4.4, 112, "zathura", "▤", "#5a5a7a",
        {"apt": "zathura", "pacman": "zathura", "dnf": "zathura",
         "zypper": "zathura", "emerge": "app-text/zathura"},
        launch="zathura",
    ),
    E(
        "fontforge", "FontForge", "Fonts",
        "Create and edit fonts",
        "FontForge is a font editor. Design new fonts, edit existing "
        "ones, and convert between font formats.",
        4.3, 98, "fontforge", "A", "#8a6a4a",
        {"apt": "fontforge", "pacman": "fontforge", "dnf": "fontforge",
         "zypper": "fontforge", "emerge": "media-fonts/fontforge"},
        launch="fontforge",
    ),
    # ----- Music, audio, and video ------------------------------------
    E(
        "ardour", "Ardour", "Sound & Video",
        "Digital audio workstation",
        "Ardour records and mixes audio. It supports multitrack editing, "
        "MIDI, and plugin effects.",
        4.5, 148, "ardour", "♫", "#a04a4a",
        {"apt": "ardour", "pacman": "ardour", "dnf": "ardour",
         "flatpak": "org.ardour.Ardour"},
        launch="ardour",
    ),
    E(
        "hydrogen", "Hydrogen", "Sound & Video",
        "Advanced drum machine",
        "Hydrogen makes drum beats and patterns. It has sample layers, "
        "patterns, and a song editor.",
        4.4, 102, "hydrogen", "♩", "#4a6a8a",
        {"apt": "hydrogen", "pacman": "hydrogen", "dnf": "hydrogen",
         "zypper": "hydrogen", "emerge": "media-sound/hydrogen"},
        launch="hydrogen",
    ),
    E(
        "mixxx", "Mixxx", "Sound & Video",
        "DJ mixing software",
        "Mixxx is a DJ application. Mix tracks, use effects, and connect "
        "DJ controllers.",
        4.6, 168, "mixxx", "♫", "#7a4a9a",
        {"apt": "mixxx", "pacman": "mixxx", "dnf": "mixxx",
         "zypper": "mixxx", "emerge": "media-sound/mixxx",
         "flatpak": "org.mixxx.Mixxx"},
        launch="mixxx",
    ),
    E(
        "easyeffects", "Easy Effects", "Sound & Video",
        "Audio effects for speakers and microphones",
        "Easy Effects adds equalizers, limiters, and other effects to "
        "audio output and input.",
        4.6, 124, "com.github.wwmm.easyeffects", "♫", "#4a7a7a",
        {"apt": "easyeffects", "pacman": "easyeffects",
         "emerge": "media-sound/easyeffects",
         "flatpak": "com.github.wwmm.easyeffects"},
        new=True, launch="easyeffects",
    ),
    E(
        "pitivi", "Pitivi", "Sound & Video",
        "Easy video editor",
        "Pitivi edits videos with a simple timeline. It has transitions, "
        "effects, and titles.",
        4.2, 96, "pitivi", "▤", "#5a7a8a",
        {"apt": "pitivi", "pacman": "pitivi", "dnf": "pitivi",
         "zypper": "pitivi", "flatpak": "org.pitivi.Pitivi"},
        launch="pitivi",
    ),
    E(
        "openshot", "OpenShot", "Sound & Video",
        "Simple and powerful video editor",
        "OpenShot edits videos with drag and drop. It supports "
        "transitions, effects, and audio mixing.",
        4.3, 194, "openshot", "▤", "#3f7a9a",
        {"apt": "openshot-qt", "pacman": "openshot", "dnf": "openshot",
         "flatpak": "org.openshot.OpenShot"},
        launch="openshot-qt",
    ),
    E(
        "shortwave", "Shortwave", "Sound & Video",
        "Internet radio player",
        "Shortwave plays radio stations from around the world. It has a "
        "station library and recording.",
        4.6, 112, "de.haeckerfelix.Shortwave", "📻", "#c97a3c",
        {"flatpak": "de.haeckerfelix.Shortwave"},
        new=True, launch="shortwave",
    ),
    E(
        "celluloid", "Celluloid", "Sound & Video",
        "Simple GTK media player",
        "Celluloid plays video and music. It is built for the GNOME desktop "
        "and uses mpv as its player.",
        4.5, 158, "io.github.celluloid_player.Celluloid", "▶", "#5a5a5a",
        {"apt": "celluloid", "pacman": "celluloid", "dnf": "celluloid",
         "flatpak": "io.github.celluloid_player.Celluloid"},
        launch="celluloid",
    ),
    E(
        "rhythmbox", "Rhythmbox", "Sound & Video",
        "Music player and library",
        "Rhythmbox organizes and plays your music. It handles podcasts, "
        "internet radio, and portable players.",
        4.3, 176, "rhythmbox", "♫", "#8a6a5a",
        {"apt": "rhythmbox", "pacman": "rhythmbox", "dnf": "rhythmbox",
         "emerge": "media-sound/rhythmbox",
         "flatpak": "org.gnome.Rhythmbox3"},
        launch="rhythmbox",
    ),
    E(
        "elisa", "Elisa", "Sound & Video",
        "Clean music player from KDE",
        "Elisa plays your local music library. It has a simple interface "
        "and online radio support.",
        4.4, 122, "elisa", "♫", "#4a7a9a",
        {"apt": "elisa", "pacman": "elisa", "flatpak": "org.kde.elisa"},
        launch="elisa",
    ),
    E(
        "strawberry", "Strawberry", "Sound & Video",
        "Music player for collectors",
        "Strawberry plays music and manages large libraries. It has tag "
        "editing and audio analysis.",
        4.5, 136, "strawberry", "🍓", "#a04a5a",
        {"apt": "strawberry", "pacman": "strawberry", "dnf": "strawberry",
         "flatpak": "org.strawberrymusicplayer.strawberry"},
        launch="strawberry",
    ),
    # ----- Internet and communication ---------------------------------
    E(
        "brave", "Brave", "Internet",
        "Fast browser with ad blocking",
        "Brave is a web browser with built-in ad and tracker blocking. "
        "It is based on Chromium and protects your privacy.",
        4.6, 428, "brave-browser", "🦁", "#c94f2c",
        {"flatpak": "com.brave.Browser", "snap": "brave"},
        new=True, launch="brave-browser",
    ),
    E(
        "vivaldi", "Vivaldi", "Internet",
        "Feature-rich web browser",
        "Vivaldi is a browser with many tools: tabs, notes, mail, and "
        "custom panels. You can adjust almost every part of it.",
        4.4, 212, "vivaldi-stable", "Ⓥ", "#c94a4a",
        {"flatpak": "com.vivaldi.Vivaldi", "snap": "vivaldi"},
        launch="vivaldi-stable",
    ),
    E(
        "librewolf", "LibreWolf", "Internet",
        "Private browser without telemetry",
        "LibreWolf is a Firefox build for privacy. It blocks tracking "
        "and removes telemetry.",
        4.5, 164, "librewolf", "🦊", "#3f6fa8",
        {"flatpak": "io.gitlab.librewolf-community"},
        new=True, launch="librewolf",
    ),
    E(
        "element", "Element", "Internet",
        "Secure chat on the Matrix network",
        "Element is a chat app for Matrix. Send messages, make calls, and "
        "join rooms with end-to-end encryption.",
        4.5, 228, "element-desktop", "✉", "#3f8a7a",
        {"pacman": "element-desktop", "flatpak": "im.riot.Riot",
         "snap": "element-desktop"},
        launch="element-desktop",
    ),
    E(
        "signal", "Signal", "Internet",
        "Private messenger and calls",
        "Signal sends private messages and makes voice and video calls. "
        "All chats are end-to-end encrypted.",
        4.6, 356, "signal-desktop", "✉", "#3f6fa8",
        {"flatpak": "org.signal.Signal"},
        launch="signal-desktop",
    ),
    E(
        "zoom", "Zoom Workplace", "Internet",
        "Video meetings and chat",
        "Zoom holds video meetings, webinars, and chats. Join a meeting "
        "with a link or start your own.",
        4.0, 288, "zoom", "📹", "#3f6fa8",
        {"flatpak": "us.zoom.Zoom", "snap": "zoom-client"},
        launch="zoom",
    ),
    E(
        "remmina", "Remmina", "Internet",
        "Remote desktop client",
        "Remmina connects to remote desktops. It supports VNC, RDP, SSH, "
        "and other protocols.",
        4.4, 132, "remmina", "⇄", "#4a7a8a",
        {"apt": "remmina", "pacman": "remmina", "dnf": "remmina",
         "zypper": "remmina", "emerge": "net-misc/remmina",
         "flatpak": "org.remmina.Remmina"},
        launch="remmina",
    ),
    E(
        "deluge", "Deluge", "Internet",
        "Lightweight BitTorrent client",
        "Deluge downloads torrents with a small and fast client. It can "
        "run a daemon and be controlled from another computer.",
        4.3, 108, "deluge", "⇩", "#3f7a9a",
        {"apt": "deluge", "pacman": "deluge", "dnf": "deluge",
         "zypper": "deluge", "emerge": "net-p2p/deluge"},
        launch="deluge",
    ),
    E(
        "pidgin", "Pidgin", "Internet",
        "Multi-protocol instant messaging",
        "Pidgin chats on several networks at once from one window. It "
        "supports many chat protocols and plugins.",
        4.0, 94, "pidgin", "💬", "#7a6a3a",
        {"apt": "pidgin", "pacman": "pidgin", "dnf": "pidgin",
         "zypper": "pidgin", "emerge": "net-im/pidgin"},
        launch="pidgin",
    ),
    # ----- Accessories and system tools -------------------------------
    E(
        "file-roller", "Archive Manager", "Accessories",
        "Open and create archive files",
        "Archive Manager opens zip, tar, 7z, and many other archive "
        "formats. It is simple and fits the desktop.",
        4.3, 128, "org.gnome.FileRoller", "🗜", "#8a7a5a",
        {"apt": "file-roller", "pacman": "file-roller", "dnf": "file-roller",
         "zypper": "file-roller", "emerge": "app-arch/file-roller"},
        launch="file-roller",
    ),
    E(
        "flameshot", "Flameshot", "Accessories",
        "Powerful screenshot tool",
        "Flameshot takes screenshots and adds arrows, text, and boxes "
        "before saving or uploading.",
        4.6, 186, "flameshot", "📷", "#b85a3c",
        {"apt": "flameshot", "pacman": "flameshot", "dnf": "flameshot",
         "flatpak": "org.flameshot.Flameshot", "snap": "flameshot"},
        launch="flameshot",
    ),
    E(
        "keepassxc", "KeePassXC", "Accessories",
        "Offline password manager",
        "KeePassXC stores passwords in an encrypted local database. It "
        "has browser support and a strong password generator.",
        4.7, 328, "keepassxc", "🔒", "#4a7a5a",
        {"apt": "keepassxc", "pacman": "keepassxc", "dnf": "keepassxc",
         "zypper": "keepassxc", "emerge": "app-admin/keepassxc",
         "flatpak": "org.keepassxc.KeePassXC", "snap": "keepassxc"},
        recommended=True, launch="keepassxc",
    ),
    E(
        "bitwarden", "Bitwarden", "Accessories",
        "Password manager with sync",
        "Bitwarden keeps passwords and passkeys in a secure vault. Sync "
        "the vault across devices.",
        4.5, 246, "bitwarden", "🔒", "#3f6fa8",
        {"flatpak": "com.bitwarden.desktop", "snap": "bitwarden"},
        launch="bitwarden",
    ),
    E(
        "syncthing", "Syncthing", "Accessories",
        "Continuous file synchronization",
        "Syncthing syncs folders between computers. Files move directly "
        "between devices without a central server.",
        4.4, 162, "syncthing", "⇄", "#3f7a8a",
        {"apt": "syncthing", "pacman": "syncthing", "dnf": "syncthing",
         "zypper": "syncthing", "emerge": "net-misc/syncthing"},
        launch="syncthing",
    ),
    E(
        "nextcloud", "Nextcloud Desktop", "Accessories",
        "Sync files with your Nextcloud server",
        "Nextcloud Desktop syncs folders with a private cloud. Share "
        "files and keep copies on all your devices.",
        4.4, 208, "com.nextcloud.desktopclient.nextcloud", "☁", "#3f6fa8",
        {"apt": "nextcloud-desktop", "pacman": "nextcloud-client",
         "dnf": "nextcloud-client", "zypper": "nextcloud-desktop",
         "flatpak": "com.nextcloud.desktopclient.nextcloud"},
        launch="nextcloud",
    ),
    E(
        "clamtk", "ClamTk", "Accessories",
        "Antivirus scanner for the desktop",
        "ClamTk is a graphical front end for ClamAV. It scans files and "
        "folders for viruses.",
        4.0, 76, "clamtk", "🛡", "#4a6a8a",
        {"apt": "clamtk", "pacman": "clamtk", "dnf": "clamtk",
         "zypper": "clamtk"},
        launch="clamtk",
    ),
    E(
        "gnome-disks", "Disks", "Accessories",
        "Manage disks, partitions, and drives",
        "Disks views and formats drives. Create partitions, check disk "
        "health, and mount file systems.",
        4.4, 134, "org.gnome.DiskUtility", "◉", "#6a7a8a",
        {"apt": "gnome-disk-utility", "pacman": "gnome-disk-utility",
         "dnf": "gnome-disk-utility", "zypper": "gnome-disk-utility",
         "emerge": "gnome-base/gnome-disk-utility"},
        launch="gnome-disks",
    ),
    E(
        "timeshift", "Timeshift", "Accessories",
        "System restore tool",
        "Timeshift takes snapshots of your system. Restore a snapshot if "
        "an update or change breaks something.",
        4.4, 176, "timeshift", "⏱", "#4a6a8a",
        {"apt": "timeshift", "pacman": "timeshift", "dnf": "timeshift",
         "zypper": "timeshift", "emerge": "app-backup/timeshift"},
        launch="timeshift-launcher",
    ),
    E(
        "kdeconnect", "KDE Connect", "Accessories",
        "Connect your phone and desktop",
        "KDE Connect links your phone to your computer. Share files, "
        "control media, and sync notifications.",
        4.6, 214, "kdeconnect-app", "📱", "#3f6fa8",
        {"apt": "kdeconnect", "pacman": "kdeconnect", "dnf": "kdeconnect",
         "zypper": "kdeconnect",
         "emerge": "kde-misc/kdeconnect"},
        launch="kdeconnect-app",
    ),
    E(
        "copyq", "CopyQ", "Accessories",
        "Clipboard manager with history",
        "CopyQ saves your clipboard history. Search, edit, and paste old "
        "clips from a list.",
        4.4, 112, "copyq", "📋", "#7a6a4a",
        {"apt": "copyq", "pacman": "copyq", "dnf": "copyq",
         "flatpak": "com.github.hluk.copyq"},
        launch="copyq",
    ),
    E(
        "flatseal", "Flatseal", "System",
        "Manage Flatpak app permissions",
        "Flatseal shows the permissions of Flatpak apps. Toggle access to "
        "files, devices, and the network.",
        4.5, 142, "com.github.tchx84.Flatseal", "🔒", "#5a7a9a",
        {"flatpak": "com.github.tchx84.Flatseal"},
        new=True, launch="flatseal",
    ),
    E(
        "mission-center", "Mission Center", "System",
        "Monitor system performance",
        "Mission Center shows CPU, memory, disk, network, and GPU use. "
        "View and stop running processes.",
        4.6, 158, "io.missioncenter.MissionCenter", "◉", "#4a7a8a",
        {"flatpak": "io.missioncenter.MissionCenter",
         "snap": "mission-center"},
        new=True, launch="mission-center",
    ),
    E(
        "resources", "Resources", "System",
        "System resource monitor",
        "Resources shows running processes and hardware use. It has a "
        "clean view of CPU, memory, and disks.",
        4.4, 102, "net.nokyan.Resources", "◉", "#5a6a8a",
        {"flatpak": "net.nokyan.Resources"},
        new=True, launch="resources",
    ),
    E(
        "baobab", "Disk Usage Analyzer", "System",
        "Inspect disk space use",
        "Disk Usage Analyzer shows which folders take the most space. It "
        "draws a simple treemap.",
        4.3, 116, "org.gnome.baobab", "◔", "#7a7a4a",
        {"apt": "baobab", "pacman": "baobab", "dnf": "baobab",
         "zypper": "baobab", "flatpak": "org.gnome.baobab"},
        launch="baobab",
    ),
    E(
        "gufw", "Firewall Configuration", "System",
        "Simple firewall control panel",
        "Firewall Configuration controls the system firewall. Switch it on "
        "and manage simple rules.",
        4.2, 88, "gufw", "🛡", "#4a6a7a",
        {"apt": "gufw", "pacman": "gufw", "dnf": "gufw",
         "zypper": "gufw"},
        launch="gufw",
    ),
    E(
        "dconf-editor", "dconf Editor", "Themes & Tweaks",
        "Advanced desktop settings editor",
        "dconf Editor changes hidden desktop settings. Use it with care.",
        4.1, 72, "ca.desrt.dconf-editor", "⚙", "#6a6a7a",
        {"apt": "dconf-editor", "pacman": "dconf-editor",
         "dnf": "dconf-editor", "flatpak": "ca.desrt.dconf-editor"},
        launch="dconf-editor",
    ),
    E(
        "papirus-icon-theme", "Papirus Icon Theme", "Themes & Tweaks",
        "Clean and colorful icon theme",
        "Papirus is a popular icon theme. It has many app icons, folders, "
        "and several color variants.",
        4.6, 198, "papirus-icon-theme", "◈", "#4a8a8a",
        {"apt": "papirus-icon-theme", "pacman": "papirus-icon-theme",
         "dnf": "papirus-icon-theme", "zypper": "papirus-icon-theme"},
        launch="",
    ),
    E(
        "grub-customizer", "GRUB Customizer", "Themes & Tweaks",
        "Configure the GRUB boot menu",
        "GRUB Customizer edits boot menu entries. Change the order, "
        "timeout, and look of the boot menu.",
        4.1, 84, "grub-customizer", "⚙", "#8a6a4a",
        {"pacman": "grub-customizer", "dnf": "grub-customizer"},
        launch="grub-customizer",
    ),
    E(
        "extension-manager", "Extension Manager", "Themes & Tweaks",
        "Install GNOME Shell extensions",
        "Extension Manager finds and installs GNOME Shell extensions. "
        "Turn them on and off in one window.",
        4.4, 124, "com.mattjakeman.ExtensionManager", "⚙", "#5a7a6a",
        {"apt": "gnome-shell-extension-manager", "pacman": "gnome-shell-extensions",
         "flatpak": "com.mattjakeman.ExtensionManager"},
        new=True, launch="extension-manager",
    ),
    E(
        "onboard", "Onboard On-Screen Keyboard", "Universal Access",
        "Flexible on-screen keyboard",
        "Onboard shows a keyboard on the screen. Type with a mouse, "
        "touch screen, or pointing device.",
        4.3, 96, "onboard", "⌨", "#4a7a8a",
        {"apt": "onboard", "pacman": "onboard", "dnf": "onboard",
         "zypper": "onboard", "emerge": "app-accessibility/onboard"},
        launch="onboard",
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
