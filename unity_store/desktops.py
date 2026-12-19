"""Desktop-entry and real icon lookup for installed and catalog applications.

Unity Store reads the desktop entries that the system, Flatpak and Snap
already install, so package cards and the Installed view show the real
application name and icon.
"""

import os
import re
import threading
from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional


# Extra application directories used by Flatpak, Snap and user installs.
FLATPAK_SYSTEM_EXPORTS = "/var/lib/flatpak/exports/share"
FLATPAK_USER_EXPORTS = "~/.local/share/flatpak/exports/share"
SNAP_DESKTOP = "/var/lib/snapd/desktop"

# Generic theme icons used when a package has no application icon at all.
GENERIC_PACKAGE_ICONS = (
    "package-x-generic",
    "application-x-executable",
    "system-software-install",
    "applications-other",
)

_FIELD_CODES = re.compile(r"%[fFuUdDnNickvm]")


@dataclass
class DesktopEntry:
    desktop_id: str
    path: str
    name: str = ""
    comment: str = ""
    icon: str = ""
    exec_name: str = ""
    no_display: bool = False
    hidden: bool = False
    x_flatpak: str = ""
    x_snap: str = ""

    def is_app(self) -> bool:
        return not self.hidden and not self.no_display


def _expand(path: str) -> str:
    return os.path.abspath(os.path.expanduser(path))


def data_dirs() -> List[str]:
    """Return XDG data directories, including Flatpak and Snap exports."""
    home = os.path.expanduser("~")
    env_dirs = os.environ.get(
        "XDG_DATA_DIRS", "/usr/local/share:/usr/share:/var/lib/snapd/desktop"
    )
    candidates = [os.path.join(home, ".local", "share")]
    candidates.extend(part for part in env_dirs.split(":") if part)
    candidates.extend(
        [
            SNAP_DESKTOP,
            _expand(FLATPAK_USER_EXPORTS),
            _expand(FLATPAK_SYSTEM_EXPORTS),
        ]
    )
    unique: List[str] = []
    for path in candidates:
        expanded = _expand(path)
        if expanded not in unique:
            unique.append(expanded)
    return unique


def desktop_dirs() -> List[str]:
    return [os.path.join(base, "applications") for base in data_dirs()]


def icon_search_paths() -> List[str]:
    """Icon theme roots from the system, Flatpak and Snap."""
    return [
        path
        for path in (os.path.join(base, "icons") for base in data_dirs())
        if os.path.isdir(path)
    ]


def _exec_name(exec_line: str) -> str:
    text = _FIELD_CODES.sub("", exec_line or "").strip()
    if not text:
        return ""
    if text[0] in "\"'":
        end = text.find(text[0], 1)
        command = text[1:end] if end != -1 else text[1:]
    else:
        command = text.split()[0]
    return os.path.basename(command).lower()


def parse_desktop_file(
    path: str, desktop_id: Optional[str] = None
) -> Optional[DesktopEntry]:
    """Read the [Desktop Entry] group of a .desktop file."""
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as handle:
            lines = handle.readlines()
    except OSError:
        return None
    if desktop_id is None:
        desktop_id = os.path.basename(path)
    values: Dict[str, str] = {}
    in_entry = False
    found_entry = False
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("[") and line.endswith("]"):
            if found_entry:
                break
            in_entry = line == "[Desktop Entry]"
            found_entry = in_entry
            continue
        if in_entry and "=" in line:
            key, value = line.split("=", 1)
            # First occurrence wins, per the Desktop Entry Specification.
            values.setdefault(key.strip(), value.strip())
    if values.get("Type", "Application") != "Application":
        return None
    if not values.get("Name") and not values.get("Exec"):
        return None
    return DesktopEntry(
        desktop_id=desktop_id,
        path=path,
        name=values.get("Name", ""),
        comment=values.get("Comment", ""),
        icon=values.get("Icon", ""),
        exec_name=_exec_name(values.get("Exec", "")),
        no_display=values.get("NoDisplay", "").lower() == "true",
        hidden=values.get("Hidden", "").lower() == "true",
        x_flatpak=values.get("X-Flatpak", ""),
        x_snap=values.get("X-SnapInstanceName", ""),
    )


class AppIndex:
    """Index of desktop entries for icon, name and launch lookup."""

    def __init__(self, entries: Optional[List[DesktopEntry]] = None):
        self.entries: List[DesktopEntry] = list(entries or [])
        self._by_id: Dict[str, DesktopEntry] = {}
        self._by_exec: Dict[str, DesktopEntry] = {}
        self._by_name: Dict[str, DesktopEntry] = {}
        self._by_flatpak: Dict[str, DesktopEntry] = {}
        self._by_snap: Dict[str, DesktopEntry] = {}
        self._build()

    @classmethod
    def scan(cls, directories: Optional[Iterable[str]] = None) -> "AppIndex":
        dirs = list(directories) if directories is not None else desktop_dirs()
        entries: List[DesktopEntry] = []
        seen_ids = set()
        for folder in dirs:
            try:
                names = sorted(os.listdir(folder))
            except OSError:
                continue
            for name in names:
                if not name.endswith(".desktop") or name in seen_ids:
                    continue
                entry = parse_desktop_file(os.path.join(folder, name), name)
                if entry is not None:
                    seen_ids.add(name)
                    entries.append(entry)
        return cls(entries)

    def _put(
        self, table: Dict[str, DesktopEntry], key: str, entry: DesktopEntry
    ) -> None:
        key = (key or "").strip().lower()
        if not key:
            return
        existing = table.get(key)
        if existing is None or (not existing.is_app() and entry.is_app()):
            table[key] = entry

    def _build(self) -> None:
        for entry in self.entries:
            if entry.hidden:
                continue
            self._put(self._by_id, entry.desktop_id, entry)
            if entry.desktop_id.endswith(".desktop"):
                self._put(
                    self._by_id, entry.desktop_id[: -len(".desktop")], entry
                )
            self._put(self._by_exec, entry.exec_name, entry)
            self._put(self._by_name, entry.name, entry)
            self._put(self._by_flatpak, entry.x_flatpak, entry)
            self._put(self._by_snap, entry.x_snap, entry)

    def find_for(
        self,
        source: str = "",
        package_id: str = "",
        name: str = "",
        launch: str = "",
    ) -> Optional[DesktopEntry]:
        """Find the desktop entry that belongs to a package."""
        package_id = (package_id or "").strip()
        snap_name = package_id.split(":", 1)[0]
        candidates: List[Optional[DesktopEntry]] = []
        if source == "flatpak" and package_id:
            candidates.append(self._by_flatpak.get(package_id.lower()))
        if source == "snap" and package_id:
            candidates.append(self._by_snap.get(snap_name.lower()))
        keys = []
        if package_id:
            keys.extend([package_id, package_id.rsplit("/", 1)[-1]])
            if source == "snap":
                keys.append("{}_{}".format(snap_name, snap_name))
        if launch:
            keys.append(launch)
        if name:
            keys.append(name)
        for key in keys:
            key = (key or "").strip().lower()
            if not key:
                continue
            if key.endswith(".desktop"):
                variants = (key, key[: -len(".desktop")])
            else:
                variants = (key, key + ".desktop")
            for variant in variants:
                candidates.append(self._by_id.get(variant))
                candidates.append(self._by_exec.get(variant))
                candidates.append(self._by_name.get(variant))
        entries = [entry for entry in candidates if entry is not None]
        for entry in entries:
            if entry.is_app():
                return entry
        return entries[0] if entries else None


_INDEX_LOCK = threading.Lock()
_INDEX: Optional[AppIndex] = None


def get_app_index() -> AppIndex:
    """Return a cached index of installed desktop entries."""
    global _INDEX
    with _INDEX_LOCK:
        if _INDEX is None:
            _INDEX = AppIndex.scan()
        return _INDEX


def desktop_entry_for(
    source: str = "",
    package_id: str = "",
    name: str = "",
    launch: str = "",
) -> Optional[DesktopEntry]:
    return get_app_index().find_for(source, package_id, name, launch)


def icon_names_for(
    icon: str = "",
    source: str = "",
    package_id: str = "",
    name: str = "",
    launch: str = "",
) -> List[str]:
    """Return candidate icon names, most specific first, ending in a generic icon."""
    names: List[str] = [icon] if icon else []
    entry = desktop_entry_for(source, package_id, name, launch)
    if entry is not None:
        candidates = [entry.icon]
        # The desktop id often matches the themed app icon too, for example
        # org.gnome.gedit.desktop -> org.gnome.gedit.
        base = entry.desktop_id
        if base.endswith(".desktop"):
            base = base[: -len(".desktop")]
        candidates.append(base)
        for candidate in candidates:
            if candidate and candidate not in names:
                names.append(candidate)
    for fallback in GENERIC_PACKAGE_ICONS:
        if fallback not in names:
            names.append(fallback)
    return names


def app_name_for(
    fallback_name: str,
    source: str = "",
    package_id: str = "",
    launch: str = "",
) -> str:
    entry = desktop_entry_for(source, package_id, fallback_name, launch)
    if entry is not None and entry.is_app() and entry.name:
        return entry.name
    return fallback_name


def app_comment_for(
    fallback: str,
    source: str = "",
    package_id: str = "",
    name: str = "",
    launch: str = "",
) -> str:
    entry = desktop_entry_for(source, package_id, name, launch)
    if entry is not None and entry.comment:
        return entry.comment
    return fallback
