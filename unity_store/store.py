"""Application state and package actions, independent of GTK."""

import os
import subprocess
from concurrent.futures import ThreadPoolExecutor
from typing import Callable, Dict, Iterable, List, Optional, Tuple

from .backends import (
    Backend,
    escalate,
    file_extension_backend,
    os_family,
    detect_backends,
)
from .catalog import build_catalog
from .desktops import app_comment_for, app_name_for, icon_names_for
from .models import (
    CATEGORIES,
    FILE_EXTENSIONS,
    SOURCE_LABELS,
    SOURCE_SHORT,
    CommandResult,
    InstalledRecord,
    Package,
)
from .state import StateStore


class Store:
    """Combines the catalog, backends and installed package records."""

    def __init__(
        self,
        backends: Optional[Dict[str, Backend]] = None,
        state: Optional[StateStore] = None,
        family: Optional[str] = None,
        escalator: Callable[[List[str]], Optional[List[str]]] = escalate,
        runner: Callable[..., CommandResult] = None,
    ):
        self.family = family if family is not None else os_family()
        if backends is None:
            backends = detect_backends(self.family, runner=runner)
        # Keep only real backend objects, in a deterministic order.
        self.backends: Dict[str, Backend] = dict(backends)
        self.available_sources: List[str] = list(self.backends.keys())
        self.state = state or StateStore()
        self.escalator = escalator
        self.catalog: List[Package] = build_catalog(self.available_sources)
        self._catalog_by_source: Dict[Tuple[str, str], Package] = {}
        for pkg in self.catalog:
            for source, package_id in pkg.sources.items():
                self._catalog_by_source[(source, package_id.lower())] = pkg
        self.installed: Dict[str, Dict[str, InstalledRecord]] = {
            source: {} for source in self.available_sources
        }
        self.installed_records: Dict[str, List[InstalledRecord]] = {
            source: [] for source in self.available_sources
        }
        self.installed_errors: Dict[str, str] = {}

    # ------------------------------------------------------------------
    # Installed state
    # ------------------------------------------------------------------

    def refresh_installed(self) -> None:
        def fetch(source, backend):
            try:
                return source, backend.list_installed() or [], None
            except Exception as exc:  # one broken backend must not stop the UI
                return source, [], str(exc)

        sources = list(self.backends.items())
        results = []
        if len(sources) > 1:
            with ThreadPoolExecutor(max_workers=min(8, len(sources))) as pool:
                futures = [pool.submit(fetch, src, b) for src, b in sources]
                for future in futures:
                    results.append(future.result())
        else:
            results = [fetch(src, b) for src, b in sources]

        for source, records, error in results:
            if error is None:
                self.installed_errors.pop(source, None)
            else:
                self.installed_errors[source] = error
            # Some package managers return duplicates; the last one wins.
            self.installed_records[source] = list(records)
            self.installed[source] = {
                record.package_id.lower(): record for record in records
            }

    def installed_count(self) -> int:
        return sum(len(records) for records in self.installed_records.values())

    def installed_record(
        self, pkg: Package, source: Optional[str] = None
    ) -> Optional[InstalledRecord]:
        sources = [source] if source else self.preferred_sources(pkg)
        for src in sources:
            package_id = pkg.sources.get(src)
            if not package_id:
                continue
            record = self.installed.get(src, {}).get(package_id.lower())
            if record is not None:
                return record
        return None

    def installed_sources(
        self, pkg: Package
    ) -> List[Tuple[str, InstalledRecord]]:
        matches = []
        for src in pkg.sources:
            package_id = pkg.sources.get(src, "")
            record = self.installed.get(src, {}).get(package_id.lower())
            if record is not None:
                matches.append((src, record))
        return matches

    def is_installed(self, pkg: Package, source: Optional[str] = None) -> bool:
        return self.installed_record(pkg, source) is not None

    def preferred_sources(self, pkg: Package) -> List[str]:
        sources = list(pkg.sources.keys())
        installed = []
        for src in sources:
            record = self.installed.get(src, {}).get(
                pkg.sources[src].lower()
            )
            if record is not None:
                installed.append(src)
        return installed + [src for src in sources if src not in installed]

    def preferred_source(self, pkg: Package) -> str:
        sources = self.preferred_sources(pkg)
        return sources[0] if sources else ""

    # ------------------------------------------------------------------
    # Catalog views
    # ------------------------------------------------------------------

    def whats_new(self) -> List[Package]:
        return [pkg for pkg in self.catalog if pkg.new]

    def top_rated(self) -> List[Package]:
        return sorted(
            self.catalog,
            key=lambda pkg: (-pkg.rating, -pkg.votes, pkg.name.lower()),
        )

    def recommended(self) -> List[Package]:
        return [pkg for pkg in self.catalog if pkg.recommended]

    def in_category(self, category: str) -> List[Package]:
        return [pkg for pkg in self.catalog if pkg.category == category]

    def find_catalog_package(self, slug: str, source: str, package_id: str):
        return self._catalog_by_source.get((source, package_id.lower()))

    def search_local(self, query: str) -> List[Package]:
        text = query.strip().casefold()
        if not text:
            return []
        terms = text.split()
        found = []
        for pkg in self.catalog:
            haystack = " ".join(
                [
                    pkg.name,
                    pkg.category,
                    pkg.summary,
                    pkg.description,
                    " ".join(pkg.sources.values()),
                ]
            ).casefold()
            if all(term in haystack for term in terms):
                found.append(pkg)
        return found

    def search_external(
        self, query: str, limit: int = 8
    ) -> Tuple[List[Package], List[Tuple[str, str]]]:
        """Search every available backend. Returns (packages, errors)."""
        results: List[Package] = []
        errors: List[Tuple[str, str]] = []
        text = query.strip()
        if not text:
            return results, errors

        def search_one(source, backend):
            try:
                return source, backend.search(text, limit=limit) or [], None
            except Exception as exc:
                return source, [], str(exc)

        sources = list(self.backends.items())
        batch = []
        if len(sources) > 1:
            with ThreadPoolExecutor(max_workers=min(8, len(sources))) as pool:
                futures = [pool.submit(search_one, src, b) for src, b in sources]
                for future in futures:
                    batch.append(future.result())
        else:
            batch = [search_one(src, b) for src, b in sources]

        for source, found, error in batch:
            if error is not None:
                errors.append((source, error))
                continue
            for pkg in found:
                if not isinstance(pkg, Package):
                    continue
                package_id = pkg.sources.get(source)
                if not package_id:
                    continue
                existing = self._catalog_by_source.get(
                    (source, package_id.lower())
                )
                if existing is not None:
                    results.append(existing)
                    continue
                pkg.sources = {source: package_id}
                pkg.slug = "{}:{}".format(source, package_id.lower())
                pkg.external = True
                if not pkg.glyph:
                    pkg.glyph = pkg.first_glyph()
                results.append(pkg)
        seen = set()
        unique: List[Package] = []
        for pkg in results:
            if pkg.slug in seen:
                continue
            seen.add(pkg.slug)
            unique.append(pkg)
        return unique, errors

    # ------------------------------------------------------------------
    # Command execution and actions
    # ------------------------------------------------------------------

    def _run(
        self, backend: Backend, argv: List[str], timeout: int = 600
    ) -> CommandResult:
        full = list(argv)
        if getattr(backend, "requires_root", False):
            elevated = self.escalator(full)
            if elevated is None:
                return CommandResult(
                    False,
                    "",
                    "Administrator rights are needed, but pkexec and sudo "
                    "were not found.",
                )
            full = elevated
        try:
            return backend.run(full, timeout=timeout)
        except Exception as exc:
            return CommandResult(False, "", str(exc))

    def _fail(self, action: str, name: str, source: str, message: str) -> CommandResult:
        self.state.add_history(action, name, source, "failed", message)
        return CommandResult(False, "", message)

    def install(self, pkg: Package, source: Optional[str] = None) -> CommandResult:
        source = source or self.preferred_source(pkg)
        backend = self.backends.get(source)
        package_id = pkg.sources.get(source)
        if backend is None or not package_id:
            return self._fail(
                "install", pkg.name, source,
                "The {} source is not available on this system.".format(
                    SOURCE_SHORT.get(source, source or "selected")
                ),
            )
        ready = backend.ensure_ready()
        if not ready.ok:
            message = ready.message() or "The package source is not ready."
            return self._fail("install", pkg.name, source, message)
        try:
            argv = backend.install_argv(package_id)
        except Exception as exc:
            return self._fail("install", pkg.name, source, str(exc))
        result = self._run(backend, argv, timeout=1800)
        if (
            not result.ok
            and source == "snap"
            and "--classic" not in argv
            and "classic" in (result.stderr + result.stdout).lower()
        ):
            result = self._run(
                backend, ["snap", "install", "--classic", package_id],
                timeout=1800,
            )
        self.state.add_history(
            "install",
            pkg.name,
            source,
            "ok" if result.ok else "failed",
            result.message(),
        )
        if result.ok:
            self.refresh_installed()
        return result

    def remove(self, pkg: Package, source: Optional[str] = None) -> CommandResult:
        if source is None:
            record = self.installed_record(pkg)
            source = record.source if record else self.preferred_source(pkg)
        backend = self.backends.get(source)
        if backend is None:
            return self._fail(
                "remove", pkg.name, source,
                "The {} source is not available on this system.".format(
                    SOURCE_SHORT.get(source, source or "selected")
                ),
            )
        record = self.installed_record(pkg, source)
        if record is None:
            return self._fail(
                "remove", pkg.name, source, "This package is not installed."
            )
        package_id = record.package_id or pkg.sources.get(source, "")
        if not package_id:
            return self._fail(
                "remove", pkg.name, source, "This package is not installed."
            )
        try:
            argv = backend.remove_argv(package_id, record)
        except Exception as exc:
            return self._fail("remove", pkg.name, source, str(exc))
        result = self._run(backend, argv, timeout=1800)
        self.state.add_history(
            "remove",
            pkg.name,
            source,
            "ok" if result.ok else "failed",
            result.message(),
        )
        if result.ok:
            self.refresh_installed()
        return result

    def install_file(self, path: str) -> Tuple[CommandResult, str]:
        name = os.path.basename(path)
        source = file_extension_backend(path, self.available_sources)
        if source is None:
            message = (
                "Unsupported package file. Unity Store can open .deb, .rpm, "
                ".pkg.tar.*, .flatpakref, .flatpak, .snap and .tbz2 packages."
            )
            return self._fail("install-file", name, "", message), ""
        if source.startswith("unsupported:"):
            needed = source.split(":", 1)[1]
            if needed == "rpm":
                message = (
                    "{} needs an RPM package source (DNF or Zypper), but none "
                    "is available on this system.".format(name)
                )
            else:
                message = (
                    "{} needs {}, but that package source is not available on "
                    "this system.".format(name, SOURCE_LABELS.get(needed, needed))
                )
            return self._fail("install-file", name, needed, message), needed
        if source == "emerge" and path.lower().endswith(".ebuild"):
            message = (
                "Gentoo ebuild files are build recipes, not binary packages. "
                "Copy the ebuild into a local overlay and run emerge "
                "<category>/<name>."
            )
            return self._fail("install-file", name, "emerge", message), "emerge"
        backend = self.backends.get(source)
        if backend is None:
            message = "The {} source is not available.".format(
                SOURCE_SHORT.get(source, source)
            )
            return self._fail("install-file", name, source, message), source
        ready = backend.ensure_ready()
        if not ready.ok:
            return self._fail(
                "install-file", name, source,
                ready.message() or "The package source is not ready.",
            ), source
        argv = backend.install_file_argv(path)
        if argv is None:
            message = "{} cannot install {} directly.".format(
                SOURCE_SHORT.get(source, source), name
            )
            return self._fail("install-file", name, source, message), source
        if source == "flatpak" and path.lower().endswith(".flatpakrepo"):
            remote_name = os.path.splitext(name)[0]
            argv = [
                "flatpak", "remote-add", "--if-not-exists", "--user",
                remote_name, os.path.abspath(path),
            ]
        result = self._run(backend, argv, timeout=1800)
        self.state.add_history(
            "install-file",
            name,
            source,
            "ok" if result.ok else "failed",
            result.message(),
        )
        if result.ok:
            self.refresh_installed()
        return result, source

    def launch_argv(
        self, pkg: Package, source: Optional[str] = None
    ) -> Optional[List[str]]:
        source = source or self.preferred_source(pkg)
        backend = self.backends.get(source)
        package_id = pkg.sources.get(source)
        if backend is None or not package_id:
            return None
        record = self.installed_record(pkg, source)
        try:
            argv = backend.launch_argv(package_id, pkg.launch or "")
        except Exception:
            argv = None
        if not argv and record is not None:
            try:
                argv = backend.launch_argv(record.package_id, pkg.launch or "")
            except Exception:
                argv = None
        return argv

    def _spawn(self, argv: List[str]) -> None:
        subprocess.Popen(
            argv,
            start_new_session=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

    def launch(self, pkg: Package, source: Optional[str] = None) -> CommandResult:
        source = source or self.preferred_source(pkg)
        if not self.is_installed(pkg, source):
            return CommandResult(
                False, "", "{} is not installed from {}.".format(
                    pkg.name, SOURCE_SHORT.get(source, source)
                )
            )
        argv = self.launch_argv(pkg, source)
        if not argv:
            return CommandResult(
                False, "", "No launcher was found for {}.".format(pkg.name)
            )
        try:
            self._spawn(argv)
        except OSError as exc:
            return CommandResult(False, "", str(exc))
        return CommandResult(True, "")

    # ------------------------------------------------------------------
    # Desktop integration helpers (real names and icons)
    # ------------------------------------------------------------------

    def _desktop_ids(
        self, pkg: Package, source: Optional[str] = None
    ) -> Tuple[str, str, str]:
        source = source or self.preferred_source(pkg)
        package_id = pkg.sources.get(source, "") if source else ""
        return source, package_id, pkg.launch or package_id

    def icon_names(self, pkg: Package, source: Optional[str] = None) -> List[str]:
        source, package_id, launch = self._desktop_ids(pkg, source)
        return icon_names_for(
            icon=pkg.icon,
            source=source,
            package_id=package_id,
            name=pkg.name,
            launch=launch,
        )

    def display_name(self, pkg: Package, source: Optional[str] = None) -> str:
        source, package_id, launch = self._desktop_ids(pkg, source)
        return app_name_for(pkg.name, source, package_id, launch)

    def display_comment(self, pkg: Package, source: Optional[str] = None) -> str:
        source, package_id, launch = self._desktop_ids(pkg, source)
        return app_comment_for(pkg.summary, source, package_id, pkg.name, launch)

    # ------------------------------------------------------------------
    # Presentation helpers
    # ------------------------------------------------------------------

    def source_summary(self) -> str:
        if not self.available_sources:
            return "No package sources found"
        names = [SOURCE_SHORT.get(s, s) for s in self.available_sources]
        return "Sources: " + " · ".join(names)

    def family_label(self) -> str:
        labels = {
            "debian": "Debian/Ubuntu",
            "arch": "Arch",
            "fedora": "Fedora/RHEL",
            "suse": "openSUSE",
            "gentoo": "Gentoo",
            "unknown": "Unknown",
        }
        return labels.get(self.family, self.family)
