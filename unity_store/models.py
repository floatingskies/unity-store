"""Shared data types and helpers for Unity Store."""

from dataclasses import dataclass, field
from typing import Dict, List, Optional


CATEGORIES = [
    "Accessories",
    "Books & Magazines",
    "Developer Tools",
    "Education",
    "Fonts",
    "Games",
    "Graphics",
    "Internet",
    "Office",
    "Science & Engineering",
    "Sound & Video",
    "System",
    "Themes & Tweaks",
    "Universal Access",
]

# Human-readable names for every package source we can talk to.
SOURCE_LABELS = {
    "apt": "APT (Debian/Ubuntu)",
    "pacman": "Pacman (Arch)",
    "dnf": "DNF (Fedora/RHEL)",
    "zypper": "Zypper (openSUSE)",
    "emerge": "Portage (Gentoo)",
    "flatpak": "Flatpak",
    "snap": "Snap",
}

SOURCE_SHORT = {
    "apt": "APT",
    "pacman": "Pacman",
    "dnf": "DNF",
    "zypper": "Zypper",
    "emerge": "Portage",
    "flatpak": "Flatpak",
    "snap": "Snap",
}

SOURCE_ORDER = ["apt", "pacman", "dnf", "zypper", "emerge", "flatpak", "snap"]
NATIVE_SOURCES = ("apt", "pacman", "dnf", "zypper", "emerge")

SOURCE_TINTS = {
    "apt": "#dd4814",
    "pacman": "#1793d1",
    "dnf": "#294172",
    "zypper": "#73ba25",
    "emerge": "#54487a",
    "flatpak": "#4588d6",
    "snap": "#82be28",
}

SOURCE_GLYPHS = {
    "apt": "A",
    "pacman": "P",
    "dnf": "D",
    "zypper": "Z",
    "emerge": "G",
    "flatpak": "F",
    "snap": "S",
}

FILE_EXTENSIONS = {
    "apt": (".deb",),
    "pacman": (".pkg.tar.zst", ".pkg.tar.xz", ".pkg.tar.gz"),
    "dnf": (".rpm",),
    "zypper": (".rpm",),
    "emerge": (".ebuild", ".tbz2", ".gpkg.tar"),
    "flatpak": (".flatpakref", ".flatpakrepo", ".flatpak"),
    "snap": (".snap",),
}


@dataclass
class Package:
    """An application shown in the store.

    A package can be available from one or more sources. ``sources`` maps a
    source name (for example ``"flatpak"``) to the source-specific package id.
    """

    slug: str
    name: str
    category: str = "Accessories"
    summary: str = ""
    description: str = ""
    rating: float = 0.0
    votes: int = 0
    icon: str = ""
    glyph: str = ""
    tint: str = "#e9a23b"
    new: bool = False
    recommended: bool = False
    price: str = "Free"
    homepage: str = ""
    launch: str = ""
    sources: Dict[str, str] = field(default_factory=dict)
    # Set only for packages that come from a live backend search and have no
    # catalog entry. Filled in by the backend parser.
    version: str = ""
    size: str = ""
    external: bool = False

    def source_ids(self) -> List[str]:
        return list(self.sources.keys())

    def primary_id(self, source: str) -> str:
        return self.sources.get(source, "")

    def first_glyph(self) -> str:
        if self.glyph:
            return self.glyph
        for ch in self.name:
            if ch.isalnum():
                return ch.upper()
        return "?"


@dataclass
class InstalledRecord:
    """A package that is installed on the system."""

    source: str
    package_id: str
    name: str = ""
    version: str = ""
    summary: str = ""
    extra: Dict[str, str] = field(default_factory=dict)

    def display_name(self) -> str:
        return self.name or self.package_id


@dataclass
class CommandResult:
    ok: bool
    stdout: str = ""
    stderr: str = ""
    code: int = 0

    def message(self) -> str:
        text = (self.stderr or self.stdout or "").strip()
        if not text:
            return "The command failed." if not self.ok else ""
        lines = [line for line in text.splitlines() if line.strip()]
        return "\n".join(lines[-6:])


def star_rating(rating: float) -> int:
    """Return 0..5 full stars for a rating in the 0..5 range."""
    try:
        value = float(rating)
    except (TypeError, ValueError):
        return 0
    value = max(0.0, min(5.0, value))
    return int(value + 0.5)


def stars_markup(rating: float) -> str:
    count = star_rating(rating)
    if count <= 0:
        return '<span foreground="#b9b6b0">☆☆☆☆☆</span>'
    return (
        '<span foreground="#f0a000">' + "★" * count + "</span>"
        + '<span foreground="#b9b6b0">' + "☆" * (5 - count) + "</span>"
    )


def format_votes(votes: int) -> str:
    if votes <= 0:
        return ""
    return "({})".format(votes)
