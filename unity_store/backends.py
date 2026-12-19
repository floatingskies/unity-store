"""Package manager backends for Snap, Flatpak and native distro tools."""

import os
import re
import shutil
import subprocess
from collections import OrderedDict
from typing import Callable, Dict, Iterable, List, Optional

from .desktops import desktop_entry_for
from .models import (
    CATEGORIES,
    FILE_EXTENSIONS,
    NATIVE_SOURCES,
    SOURCE_GLYPHS,
    SOURCE_LABELS,
    SOURCE_ORDER,
    SOURCE_SHORT,
    SOURCE_TINTS,
    CommandResult,
    InstalledRecord,
    Package,
)


SNAP_SOCKET = "/run/snapd.socket"
FLATHUB_REPO = "https://dl.flathub.org/repo/flathub.flatpakrepo"
CLASSIC_SNAPS = {"code", "spotify"}


# ---------------------------------------------------------------------------
# Process helpers
# ---------------------------------------------------------------------------


def which(name: str) -> Optional[str]:
    return shutil.which(name)


def run_command(argv: List[str], timeout: int = 30) -> CommandResult:
    """Run a command with a clean English locale and captured output."""
    env = dict(os.environ)
    env["LC_ALL"] = "C"
    env["LANG"] = "C"
    try:
        proc = subprocess.run(
            argv,
            capture_output=True,
            text=True,
            timeout=timeout,
            env=env,
        )
    except FileNotFoundError:
        return CommandResult(False, "", "{} was not found.".format(argv[0]), 127)
    except subprocess.TimeoutExpired:
        return CommandResult(
            False, "", "{} did not answer in time.".format(argv[0]), 124
        )
    except OSError as exc:
        return CommandResult(False, "", str(exc), 126)
    return CommandResult(
        proc.returncode == 0,
        proc.stdout or "",
        proc.stderr or "",
        proc.returncode,
    )


def snap_probe() -> bool:
    """Check that snapd is alive. A missing daemon makes snap hang."""
    return run_command(["snap", "version"], timeout=3).ok


def flatpak_probe() -> bool:
    return run_command(["flatpak", "--version"], timeout=3).ok


def escalate(argv: List[str]) -> Optional[List[str]]:
    """Prefix a command with a graphical privilege tool when needed."""
    if not argv:
        return argv
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        return argv
    pkexec = which("pkexec")
    if pkexec:
        return [pkexec] + argv
    sudo = which("sudo")
    if sudo:
        return [sudo, "-n"] + argv
    return None


# ---------------------------------------------------------------------------
# OS detection
# ---------------------------------------------------------------------------


def read_os_release(path: str = "/etc/os-release") -> Dict[str, str]:
    data: Dict[str, str] = {}
    for candidate in (path, "/usr/lib/os-release"):
        try:
            with open(candidate, "r", encoding="utf-8") as handle:
                lines = handle.readlines()
        except OSError:
            continue
        for line in lines:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            value = value.strip().strip('"').strip("'")
            data[key.strip()] = value
        if data:
            break
    return data


def family_from_os_release(rel: Dict[str, str]) -> str:
    ident = str(rel.get("ID", "")).lower()
    likes = str(rel.get("ID_LIKE", "")).lower().split()
    tokens = [ident] + likes

    def any_token(names):
        return any(t in names for t in tokens)

    if any_token(
        {
            "ubuntu", "debian", "linuxmint", "pop", "elementary", "zorin",
            "kali", "raspbian", "devuan", "mx", "neon",
        }
    ) or "debian" in tokens or "ubuntu" in tokens:
        return "debian"
    if any_token(
        {
            "arch", "manjaro", "biglinux", "endeavouros", "garuda",
            "artix", "cachyos", "arcolinux", "rebornos",
        }
    ) or "arch" in tokens:
        return "arch"
    if any_token(
        {
            "fedora", "rhel", "centos", "rocky", "almalinux", "oracle",
            "nobara", "ultramarine", "ol",
        }
    ) or "rhel" in tokens or "fedora" in tokens:
        return "fedora"
    if any("suse" in token for token in tokens):
        return "suse"
    if any_token({"gentoo", "funtoo", "calculate", "exherbo"}) or "gentoo" in tokens:
        return "gentoo"
    return "unknown"


def os_family() -> str:
    return family_from_os_release(read_os_release())


# ---------------------------------------------------------------------------
# Backend base and helpers
# ---------------------------------------------------------------------------


def external_package(
    source: str,
    package_id: str,
    name: str = "",
    summary: str = "",
    version: str = "",
    size: str = "",
) -> Package:
    return Package(
        slug="{}:{}".format(source, package_id.lower()),
        name=name or package_id,
        category="",
        summary=summary,
        description=summary,
        rating=0.0,
        votes=0,
        icon="",
        glyph=SOURCE_GLYPHS.get(source, "?"),
        tint=SOURCE_TINTS.get(source, "#777777"),
        sources={source: package_id},
        version=version,
        size=size,
        external=True,
    )


class Backend:
    kind = ""
    label = ""
    native = False
    requires_root = False

    def __init__(self, runner: Callable[..., CommandResult] = None):
        self.runner = runner or run_command

    @classmethod
    def available(cls) -> bool:
        return False

    def run(self, argv: List[str], timeout: int = 60) -> CommandResult:
        return self.runner(argv, timeout=timeout)

    def list_installed(self) -> List[InstalledRecord]:
        return []

    def search(self, query: str, limit: int = 8) -> List[Package]:
        return []

    def install_argv(self, package_id: str) -> List[str]:
        raise NotImplementedError

    def remove_argv(
        self, package_id: str, record: Optional[InstalledRecord] = None
    ) -> List[str]:
        raise NotImplementedError

    def install_file_argv(self, path: str) -> Optional[List[str]]:
        return None

    def default_installation(self) -> str:
        return "system"

    def ensure_ready(self) -> CommandResult:
        return CommandResult(True)

    def launch_argv(
        self, package_id: str, launch: str = ""
    ) -> Optional[List[str]]:
        exe = launch or package_id
        found = which(exe)
        if found:
            return [found]
        entry = desktop_entry_for(
            self.kind, package_id, package_id, launch or package_id
        )
        if entry is not None:
            if which("gtk-launch"):
                return ["gtk-launch", entry.desktop_id]
            if which("gio") and os.path.exists(entry.path):
                return ["gio", "launch", entry.path]
        return None


# ---------------------------------------------------------------------------
# Native backends
# ---------------------------------------------------------------------------


class PacmanBackend(Backend):
    kind = "pacman"
    label = "Pacman (Arch)"
    native = True
    requires_root = True

    @classmethod
    def available(cls) -> bool:
        return bool(which("pacman"))

    def list_installed(self) -> List[InstalledRecord]:
        result = self.run(["pacman", "-Q"], timeout=30)
        if not result.ok:
            return []
        records: List[InstalledRecord] = []
        for line in result.stdout.splitlines():
            parts = line.split()
            if len(parts) >= 2:
                records.append(
                    InstalledRecord(
                        source=self.kind,
                        package_id=parts[0],
                        name=parts[0],
                        version=parts[1],
                        summary="Installed Arch package",
                    )
                )
        return records

    def search(self, query: str, limit: int = 8) -> List[Package]:
        result = self.run(["pacman", "-Ss", query], timeout=20)
        if not result.ok:
            return []
        return parse_pacman_search(result.stdout, self.kind, limit)

    def install_argv(self, package_id: str) -> List[str]:
        return ["pacman", "-S", "--noconfirm", package_id]

    def remove_argv(
        self, package_id: str, record: Optional[InstalledRecord] = None
    ) -> List[str]:
        return ["pacman", "-R", "--noconfirm", package_id]

    def install_file_argv(self, path: str) -> Optional[List[str]]:
        if path.endswith((".pkg.tar.zst", ".pkg.tar.xz", ".pkg.tar.gz")):
            return ["pacman", "-U", "--noconfirm", path]
        return None

    def launch_argv(self, package_id: str, launch: str = "") -> Optional[List[str]]:
        return super().launch_argv(package_id, launch or package_id)


class AptBackend(Backend):
    kind = "apt"
    label = "APT (Debian/Ubuntu)"
    native = True
    requires_root = True

    @classmethod
    def available(cls) -> bool:
        return bool(which("apt-get")) and bool(which("dpkg-query"))

    def list_installed(self) -> List[InstalledRecord]:
        result = self.run(
            [
                "dpkg-query",
                "-W",
                "-f",
                "${Package}\t${Version}\t${Status}\t${binary:Summary}\n",
            ],
            timeout=30,
        )
        if not result.ok:
            return []
        records: List[InstalledRecord] = []
        for line in result.stdout.splitlines():
            parts = line.split("\t")
            if len(parts) < 3:
                continue
            name, version, status = parts[0], parts[1], parts[2]
            summary = parts[3].strip() if len(parts) > 3 else ""
            if status.strip() != "install ok installed":
                continue
            records.append(
                InstalledRecord(
                    source=self.kind,
                    package_id=name,
                    name=name,
                    version=version,
                    summary=summary or "Installed Debian package",
                )
            )
        return records

    def search(self, query: str, limit: int = 8) -> List[Package]:
        result = self.run(["apt-cache", "search", query], timeout=20)
        if not result.ok:
            return []
        found: List[Package] = []
        seen = set()
        for line in result.stdout.splitlines():
            match = re.match(r"^(\S+)\s+-\s+(.*)$", line.strip())
            if not match:
                continue
            name, summary = match.group(1), match.group(2).strip()
            if name in seen:
                continue
            seen.add(name)
            found.append(external_package(self.kind, name, name, summary))
            if len(found) >= limit:
                break
        return found

    def install_argv(self, package_id: str) -> List[str]:
        return ["apt-get", "install", "-y", package_id]

    def remove_argv(
        self, package_id: str, record: Optional[InstalledRecord] = None
    ) -> List[str]:
        return ["apt-get", "remove", "-y", package_id]

    def install_file_argv(self, path: str) -> Optional[List[str]]:
        if path.endswith(".deb"):
            return ["apt-get", "install", "-y", os.path.abspath(path)]
        return None


class DnfBackend(Backend):
    kind = "dnf"
    label = "DNF (Fedora/RHEL)"
    native = True
    requires_root = True

    @classmethod
    def available(cls) -> bool:
        return bool(which("dnf") or which("yum"))

    def _tool(self) -> str:
        return "dnf" if which("dnf") else "yum"

    def _rpm_installed(self) -> List[InstalledRecord]:
        if not which("rpm"):
            return []
        result = self.run(
            [
                "rpm",
                "-qa",
                "--qf",
                "%{NAME}\t%{VERSION}-%{RELEASE}\t%{SUMMARY}\n",
            ],
            timeout=30,
        )
        if not result.ok:
            return []
        records: List[InstalledRecord] = []
        for line in result.stdout.splitlines():
            parts = line.split("\t")
            if not parts or not parts[0].strip():
                continue
            name = parts[0].strip()
            version = parts[1].strip() if len(parts) > 1 else ""
            summary = parts[2].strip() if len(parts) > 2 else ""
            records.append(
                InstalledRecord(
                    source=self.kind,
                    package_id=name,
                    name=name,
                    version=version,
                    summary=summary or "Installed RPM package",
                )
            )
        return records

    def list_installed(self) -> List[InstalledRecord]:
        records = self._rpm_installed()
        if records:
            return records
        result = self.run([self._tool(), "-q", "list", "--installed"], timeout=30)
        if not result.ok:
            return []
        records = []
        for line in result.stdout.splitlines():
            parts = line.split()
            if len(parts) < 2 or parts[0] in ("Installed", "Available"):
                continue
            name = parts[0].split(".", 1)[0]
            version = parts[1].split(":", 1)[-1]
            records.append(
                InstalledRecord(
                    source=self.kind,
                    package_id=name,
                    name=name,
                    version=version,
                    summary="Installed RPM package",
                )
            )
        return records

    def search(self, query: str, limit: int = 8) -> List[Package]:
        result = self.run([self._tool(), "-q", "search", query], timeout=25)
        if not result.ok:
            return []
        found: List[Package] = []
        seen = set()
        for line in result.stdout.splitlines():
            line = line.strip()
            if not line or ":" not in line:
                continue
            if line.startswith(("Last metadata", "No matches", "====")):
                continue
            left, summary = line.split(":", 1)
            left = left.strip()
            if not left or " " in left:
                continue
            name = left.split(".", 1)[0] if left.rsplit(".", 1)[-1] in (
                "x86_64", "noarch", "aarch64", "i686", "armv7hl", "ppc64le",
                "s390x", "src",
            ) else left
            if name in seen:
                continue
            seen.add(name)
            found.append(external_package(self.kind, name, name, summary.strip()))
            if len(found) >= limit:
                break
        return found

    def install_argv(self, package_id: str) -> List[str]:
        return [self._tool(), "install", "-y", package_id]

    def remove_argv(
        self, package_id: str, record: Optional[InstalledRecord] = None
    ) -> List[str]:
        return [self._tool(), "remove", "-y", package_id]

    def install_file_argv(self, path: str) -> Optional[List[str]]:
        if path.endswith(".rpm"):
            return [self._tool(), "install", "-y", os.path.abspath(path)]
        return None


class ZypperBackend(Backend):
    kind = "zypper"
    label = "Zypper (openSUSE)"
    native = True
    requires_root = True

    @classmethod
    def available(cls) -> bool:
        return bool(which("zypper"))

    def _rpm_installed(self) -> List[InstalledRecord]:
        if not which("rpm"):
            return []
        result = self.run(
            [
                "rpm",
                "-qa",
                "--qf",
                "%{NAME}\t%{VERSION}-%{RELEASE}\t%{SUMMARY}\n",
            ],
            timeout=30,
        )
        if not result.ok:
            return []
        records: List[InstalledRecord] = []
        for line in result.stdout.splitlines():
            parts = line.split("\t")
            if not parts or not parts[0].strip():
                continue
            name = parts[0].strip()
            records.append(
                InstalledRecord(
                    source=self.kind,
                    package_id=name,
                    name=name,
                    version=parts[1].strip() if len(parts) > 1 else "",
                    summary=(parts[2].strip() if len(parts) > 2 else "")
                    or "Installed RPM package",
                )
            )
        return records

    def list_installed(self) -> List[InstalledRecord]:
        return self._rpm_installed()

    def search(self, query: str, limit: int = 8) -> List[Package]:
        result = self.run(
            ["zypper", "--non-interactive", "--no-refresh", "search", query],
            timeout=25,
        )
        if not result.ok:
            return []
        found: List[Package] = []
        seen = set()
        for line in result.stdout.splitlines():
            if "|" not in line:
                continue
            parts = [part.strip() for part in line.split("|")]
            if len(parts) < 3:
                continue
            name, summary = parts[1], parts[2]
            if not name or name == "Name" or set(name) <= {"-", "+", " "}:
                continue
            if name in seen:
                continue
            seen.add(name)
            found.append(external_package(self.kind, name, name, summary))
            if len(found) >= limit:
                break
        return found

    def install_argv(self, package_id: str) -> List[str]:
        return ["zypper", "--non-interactive", "install", package_id]

    def remove_argv(
        self, package_id: str, record: Optional[InstalledRecord] = None
    ) -> List[str]:
        return ["zypper", "--non-interactive", "remove", package_id]

    def install_file_argv(self, path: str) -> Optional[List[str]]:
        if path.endswith(".rpm"):
            return ["zypper", "--non-interactive", "install", os.path.abspath(path)]
        return None


class EmergeBackend(Backend):
    kind = "emerge"
    label = "Portage (Gentoo)"
    native = True
    requires_root = True
    vdb_path = "/var/db/pkg"

    @classmethod
    def available(cls) -> bool:
        return bool(which("emerge"))

    def list_installed(self) -> List[InstalledRecord]:
        records: List[InstalledRecord] = []
        vdb = self.vdb_path
        if os.path.isdir(vdb):
            try:
                categories = sorted(os.listdir(vdb))
            except OSError:
                categories = []
            for category in categories:
                cat_dir = os.path.join(vdb, category)
                if not os.path.isdir(cat_dir):
                    continue
                try:
                    entries = sorted(os.listdir(cat_dir))
                except OSError:
                    continue
                for entry in entries:
                    match = re.match(r"^(.+?)-(\d[^-]*(?:-r\d+)?)$", entry)
                    if not match:
                        name, version = entry, ""
                    else:
                        name, version = match.group(1), match.group(2)
                    full_id = "{}/{}".format(category, name)
                    records.append(
                        InstalledRecord(
                            source=self.kind,
                            package_id=full_id,
                            name=name,
                            version=version,
                            summary="Installed Gentoo package",
                        )
                    )
        if records:
            return records
        if which("qlist"):
            result = self.run(["qlist", "-ICv"], timeout=20)
            for line in result.stdout.splitlines():
                text = line.strip()
                if "/" not in text:
                    continue
                parts = text.split("/", 1)
                match = re.match(r"^(.+?)-(\d[^-]*(?:-r\d+)?)$", parts[1])
                if not match:
                    continue
                records.append(
                    InstalledRecord(
                        source=self.kind,
                        package_id="{}/{}".format(parts[0], match.group(1)),
                        name=match.group(1),
                        version=match.group(2),
                        summary="Installed Gentoo package",
                    )
                )
        return records

    def search(self, query: str, limit: int = 8) -> List[Package]:
        result = self.run(["emerge", "--searchdesc", query], timeout=25)
        if not result.ok:
            return []
        return parse_emerge_search(result.stdout, self.kind, limit)

    def install_argv(self, package_id: str) -> List[str]:
        return ["emerge", "--ask=n", package_id]

    def remove_argv(
        self, package_id: str, record: Optional[InstalledRecord] = None
    ) -> List[str]:
        return ["emerge", "--unmerge", "--ask=n", package_id]

    def install_file_argv(self, path: str) -> Optional[List[str]]:
        if path.endswith((".tbz2", ".gpkg.tar")):
            return ["emerge", "--usepkgonly", "--ask=n", os.path.abspath(path)]
        return None

    def launch_argv(self, package_id: str, launch: str = "") -> Optional[List[str]]:
        exe = launch or package_id.split("/")[-1]
        found = which(exe)
        return [found] if found else None


# ---------------------------------------------------------------------------
# Flatpak and Snap backends
# ---------------------------------------------------------------------------


class FlatpakBackend(Backend):
    kind = "flatpak"
    label = "Flatpak"
    native = False
    requires_root = False

    @classmethod
    def available(cls) -> bool:
        return bool(which("flatpak")) and flatpak_probe()

    def _remotes(self, extra: List[str] = None) -> List[str]:
        argv = ["flatpak", "remotes"] + (extra or []) + ["--columns=name"]
        result = self.run(argv, timeout=8)
        if not result.ok:
            return []
        return [line.strip() for line in result.stdout.splitlines() if line.strip()]

    def has_flathub(self) -> bool:
        return "flathub" in self._remotes()

    def _user_has_flathub(self) -> bool:
        return "flathub" in self._remotes(["--user"])

    def default_installation(self) -> str:
        if self._user_has_flathub():
            return "user"
        return "system"

    def ensure_ready(self) -> CommandResult:
        if self.has_flathub():
            return CommandResult(True)
        result = self.run(
            [
                "flatpak", "remote-add", "--if-not-exists", "--user",
                "flathub", FLATHUB_REPO,
            ],
            timeout=60,
        )
        if not result.ok:
            return result
        return CommandResult(True)

    def list_installed(self) -> List[InstalledRecord]:
        result = self.run(
            [
                "flatpak", "list", "--app", "--columns=application,name,version,origin,installation",
            ],
            timeout=20,
        )
        if not result.ok:
            # Older Flatpak versions may not know the installation column.
            result = self.run(
                [
                    "flatpak", "list", "--app", "--columns=application,name,version,origin",
                ],
                timeout=20,
            )
        if not result.ok:
            return []
        records: List[InstalledRecord] = []
        for line in result.stdout.splitlines():
            if not line.strip():
                continue
            parts = line.split("\t")
            if len(parts) < 2:
                continue
            app_id = parts[0].strip()
            name = parts[1].strip() or app_id
            version = parts[2].strip() if len(parts) > 2 else ""
            origin = parts[3].strip() if len(parts) > 3 else ""
            installation = parts[4].strip() if len(parts) > 4 else "system"
            if not app_id:
                continue
            records.append(
                InstalledRecord(
                    source=self.kind,
                    package_id=app_id,
                    name=name,
                    version=version,
                    summary="Installed Flatpak application",
                    extra={"origin": origin, "installation": installation},
                )
            )
        return records

    def search(self, query: str, limit: int = 8) -> List[Package]:
        result = self.run(
            [
                "flatpak", "search",
                "--columns=application,name,description,version",
                query,
            ],
            timeout=15,
        )
        if not result.ok:
            return []
        return parse_flatpak_search(result.stdout, self.kind, limit)

    def install_argv(self, package_id: str) -> List[str]:
        argv = ["flatpak", "install", "--noninteractive"]
        if self.default_installation() == "user":
            argv.append("--user")
        argv.extend(["flathub", package_id])
        return argv

    def remove_argv(
        self, package_id: str, record: Optional[InstalledRecord] = None
    ) -> List[str]:
        argv = ["flatpak", "uninstall", "--noninteractive"]
        installation = record.extra.get("installation") if record else None
        if installation == "user":
            argv.append("--user")
        argv.append(package_id)
        return argv

    def install_file_argv(self, path: str) -> Optional[List[str]]:
        if path.endswith((".flatpakref", ".flatpakrepo", ".flatpak")):
            return ["flatpak", "install", "--user", "--noninteractive", os.path.abspath(path)]
        return None

    def launch_argv(self, package_id: str, launch: str = "") -> Optional[List[str]]:
        return ["flatpak", "run", package_id]


class SnapBackend(Backend):
    kind = "snap"
    label = "Snap"
    native = False
    requires_root = True

    @classmethod
    def available(cls) -> bool:
        if not which("snap"):
            return False
        if not os.path.exists(SNAP_SOCKET):
            return False
        return snap_probe()

    def list_installed(self) -> List[InstalledRecord]:
        result = self.run(["snap", "list"], timeout=15)
        if not result.ok:
            return []
        records: List[InstalledRecord] = []
        rows = parse_snap_table(result.stdout)
        for row in rows:
            name = row.get("Name", "").strip()
            if not name:
                continue
            records.append(
                InstalledRecord(
                    source=self.kind,
                    package_id=name,
                    name=name,
                    version=row.get("Version", "").strip(),
                    summary="Installed Snap package",
                )
            )
        return records

    def search(self, query: str, limit: int = 8) -> List[Package]:
        result = self.run(["snap", "find", query], timeout=20)
        if not result.ok:
            return []
        found: List[Package] = []
        seen = set()
        for row in parse_snap_table(result.stdout):
            name = row.get("Name", "").strip()
            if not name or name in seen:
                continue
            seen.add(name)
            summary = row.get("Summary", "").strip()
            version = row.get("Version", "").strip()
            found.append(
                external_package(self.kind, name, name, summary, version)
            )
            if len(found) >= limit:
                break
        return found

    def install_argv(self, package_id: str) -> List[str]:
        argv = ["snap", "install"]
        if package_id in CLASSIC_SNAPS:
            argv.append("--classic")
        argv.append(package_id)
        return argv

    def remove_argv(
        self, package_id: str, record: Optional[InstalledRecord] = None
    ) -> List[str]:
        return ["snap", "remove", package_id]

    def install_file_argv(self, path: str) -> Optional[List[str]]:
        if path.endswith(".snap"):
            return ["snap", "install", "--dangerous", os.path.abspath(path)]
        return None

    def launch_argv(self, package_id: str, launch: str = "") -> Optional[List[str]]:
        return ["snap", "run", package_id]


# ---------------------------------------------------------------------------
# Output parsers
# ---------------------------------------------------------------------------


def parse_pacman_search(text: str, source: str, limit: int = 8) -> List[Package]:
    found: List[Package] = []
    seen = set()
    lines = text.splitlines()
    index = 0
    while index < len(lines) and len(found) < limit:
        line = lines[index]
        match = re.match(r"^(\S+)/(\S+)\s+(\S+)(?:\s+\[.*\])?\s*$", line)
        if match:
            name = match.group(2)
            version = match.group(3)
            summary = ""
            if index + 1 < len(lines) and lines[index + 1][:1].isspace():
                summary = lines[index + 1].strip()
                index += 1
            index += 1
            if name in seen:
                continue
            seen.add(name)
            found.append(
                external_package(source, name, name, summary, version)
            )
        else:
            index += 1
    return found


def parse_snap_table(text: str) -> List[Dict[str, str]]:
    lines = text.splitlines()
    header_index = None
    columns: List[str] = []
    starts: List[int] = []
    for idx, line in enumerate(lines):
        if "Name" in line and (
            "Summary" in line or "Notes" in line or "Rev" in line
        ):
            matches = list(re.finditer(r"\S+", line))
            columns = [m.group(0) for m in matches]
            starts = [m.start() for m in matches]
            header_index = idx
            break
    if header_index is None:
        return []
    rows: List[Dict[str, str]] = []
    for line in lines[header_index + 1:]:
        if not line.strip():
            continue
        stripped = line.strip()
        if set(stripped) <= {"-", " "}:
            continue
        if stripped.startswith(("error:", "No matching")):
            continue
        if len(starts) == 1:
            values = [stripped]
        else:
            values = []
            for pos, start in enumerate(starts):
                end = starts[pos + 1] if pos + 1 < len(starts) else len(line)
                values.append(line[start:end].strip() if start < len(line) else "")
        row = {}
        for column, value in zip(columns, values):
            row[column] = value
        rows.append(row)
    return rows


def parse_flatpak_search(text: str, source: str, limit: int = 8) -> List[Package]:
    found: List[Package] = []
    seen = set()
    for line in text.splitlines():
        if not line.strip() or "\t" not in line:
            continue
        parts = line.split("\t")
        if len(parts) < 2:
            continue
        app_id = parts[0].strip()
        name = parts[1].strip() if len(parts) > 1 else app_id
        description = parts[2].strip() if len(parts) > 2 else ""
        version = parts[3].strip() if len(parts) > 3 else ""
        if not app_id or app_id in seen:
            continue
        seen.add(app_id)
        found.append(
            external_package(
                source, app_id, name or app_id, description, version
            )
        )
        if len(found) >= limit:
            break
    return found


def parse_emerge_search(text: str, source: str, limit: int = 8) -> List[Package]:
    found: List[Package] = []
    current = None
    summary = ""
    lines = text.splitlines()

    def flush():
        nonlocal current, summary
        if current and "/" in current and len(found) < limit:
            name = current.split("/")[-1]
            found.append(external_package(source, current, name, summary, ""))
        current = None
        summary = ""

    for line in lines:
        stripped = line.strip()
        header = re.match(r"^\*\s+(\S+)", stripped)
        if header:
            flush()
            current = header.group(1)
            continue
        if current is not None and ("description:" in stripped or "Homepage:" in stripped):
            if "description:" in stripped:
                summary = stripped.split("description:", 1)[1].strip()
            continue
        if current is not None and stripped.startswith("*") and not stripped.startswith("* "):
            flush()
    flush()
    return found[:limit]


# ---------------------------------------------------------------------------
# Detection
# ---------------------------------------------------------------------------


NATIVE_FOR_FAMILY = {
    "debian": [AptBackend],
    "arch": [PacmanBackend],
    "fedora": [DnfBackend],
    "suse": [ZypperBackend],
    "gentoo": [EmergeBackend],
}

NATIVE_FALLBACK = [AptBackend, PacmanBackend, DnfBackend, ZypperBackend, EmergeBackend]


def detect_backends(
    family: Optional[str] = None,
    runner: Callable[..., CommandResult] = None,
) -> "OrderedDict[str, Backend]":
    """Detect the native backend for this OS plus Flatpak and Snap."""
    if family is None:
        family = os_family()
    found: Dict[str, Backend] = {}

    candidates = NATIVE_FOR_FAMILY.get(family, [])
    if not candidates:
        candidates = NATIVE_FALLBACK
    for cls in candidates:
        if cls.available():
            backend = cls(runner=runner)
            found[backend.kind] = backend
            break

    if FlatpakBackend.available():
        found["flatpak"] = FlatpakBackend(runner=runner)
    if SnapBackend.available():
        found["snap"] = SnapBackend(runner=runner)

    ordered: "OrderedDict[str, Backend]" = OrderedDict()
    for kind in SOURCE_ORDER:
        if kind in found:
            ordered[kind] = found[kind]
    return ordered


def file_extension_backend(path: str, available_sources: Iterable[str]) -> Optional[str]:
    """Pick the available backend that can install a package file."""
    available = set(available_sources)
    lower = path.lower()
    # RPM files work with either DNF or Zypper, depending on the RPM distro.
    if lower.endswith(".rpm"):
        for source in ("dnf", "zypper"):
            if source in available:
                return source
        return "unsupported:rpm"
    # Check longest extensions first (pkg.tar.zst before others).
    candidates = []
    for source, exts in FILE_EXTENSIONS.items():
        for ext in exts:
            candidates.append((len(ext), source, ext))
    candidates.sort(reverse=True)
    for _, source, ext in candidates:
        if lower.endswith(ext):
            if source == "emerge" and ext == ".ebuild":
                return "emerge"
            if source in available:
                return source
            # A matching extension with no matching source is reported by caller.
            return "unsupported:" + source
    return None
