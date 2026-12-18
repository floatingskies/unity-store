import os
import tempfile
import unittest

from unity_store.models import CommandResult, InstalledRecord, Package
from unity_store.state import StateStore
from unity_store.store import Store


class FakeBackend:
    def __init__(self, kind, records=None, search_results=None, result=None):
        self.kind = kind
        self.label = kind
        self.native = kind in ("apt", "pacman", "dnf", "zypper", "emerge")
        self.requires_root = self.native or kind == "snap"
        self.records = list(records or [])
        self.search_results = list(search_results or [])
        self.result = result or CommandResult(True, "done", "")
        self.calls = []
        self.ready_result = CommandResult(True, "", "")
        self.search_error = None
        self.install_became = None
        self.launch = None
        self.file_argv = None

    def ensure_ready(self):
        return self.ready_result

    def run(self, argv, timeout=30):
        self.calls.append(list(argv))
        if self.result.ok and self.install_became is not None:
            self.records.append(self.install_became)
        return self.result

    def list_installed(self):
        return list(self.records)

    def search(self, query, limit=8):
        if self.search_error:
            raise RuntimeError(self.search_error)
        return list(self.search_results)[:limit]

    def install_argv(self, package_id):
        return [self.kind, "install", package_id]

    def remove_argv(self, package_id, record=None):
        return [self.kind, "remove", package_id]

    def install_file_argv(self, path):
        if self.file_argv is None:
            return None
        return list(self.file_argv) + [path]

    def launch_argv(self, package_id, launch=""):
        return self.launch


class StoreTestBase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.state = StateStore(os.path.join(self.tmp.name, "state.json"))
        self.pacman = FakeBackend("pacman")
        self.flatpak = FakeBackend("flatpak")
        self.backends = {"pacman": self.pacman, "flatpak": self.flatpak}
        self.store = Store(
            backends=self.backends,
            state=self.state,
            family="arch",
            escalator=lambda argv: ["ELEVATED"] + list(argv),
        )

    def tearDown(self):
        self.tmp.cleanup()


class CatalogAndInstalledTests(StoreTestBase):
    def test_catalog_uses_only_available_sources(self):
        self.assertEqual(self.store.available_sources, ["pacman", "flatpak"])
        slugs = {pkg.slug for pkg in self.store.catalog}
        self.assertIn("vlc", slugs)
        self.assertIn("spotify", slugs)
        self.assertNotIn("ubuntu-restricted-extras", slugs)
        vlc = next(pkg for pkg in self.store.catalog if pkg.slug == "vlc")
        self.assertEqual(list(vlc.sources.keys()), ["pacman", "flatpak"])

    def test_refresh_installed_and_detection(self):
        self.pacman.records = [
            InstalledRecord("pacman", "vlc", name="vlc", version="3.0.24-6"),
            InstalledRecord("pacman", "some-unknown", name="some-unknown"),
        ]
        self.flatpak.records = [
            InstalledRecord(
                "flatpak",
                "org.gimp.GIMP",
                name="GIMP",
                version="2.10.38",
                extra={"installation": "system"},
            )
        ]
        self.store.refresh_installed()
        self.assertEqual(self.store.installed_count(), 3)
        vlc = next(pkg for pkg in self.store.catalog if pkg.slug == "vlc")
        gimp = next(pkg for pkg in self.store.catalog if pkg.slug == "gimp")
        self.assertTrue(self.store.is_installed(vlc))
        self.assertTrue(self.store.is_installed(vlc, "pacman"))
        self.assertFalse(self.store.is_installed(vlc, "flatpak"))
        self.assertTrue(self.store.is_installed(gimp))
        self.assertEqual(self.store.preferred_source(gimp), "flatpak")
        self.assertEqual(self.store.installed_record(vlc).version, "3.0.24-6")

    def test_installed_source_wins_preference(self):
        self.flatpak.records = [
            InstalledRecord("flatpak", "org.videolan.VLC", name="VLC", version="3.0.24")
        ]
        self.store.refresh_installed()
        vlc = next(pkg for pkg in self.store.catalog if pkg.slug == "vlc")
        self.assertEqual(self.store.preferred_source(vlc), "flatpak")
        self.assertEqual(
            [src for src, _ in self.store.installed_sources(vlc)], ["flatpak"]
        )

    def test_views(self):
        self.assertTrue(self.store.whats_new())
        self.assertTrue(self.store.recommended())
        top = self.store.top_rated()
        self.assertEqual(top[0].rating, max(pkg.rating for pkg in self.store.catalog))
        games = self.store.in_category("Games")
        self.assertTrue(games)
        self.assertTrue(all(pkg.category == "Games" for pkg in games))
        self.assertEqual(self.store.in_category("Nonexistent"), [])

    def test_search_local(self):
        results = self.store.search_local("media player")
        names = {pkg.slug for pkg in results}
        self.assertIn("vlc", names)
        self.assertEqual(self.store.search_local("  "), [])
        self.assertEqual(self.store.search_local("zzzzzz-nothing"), [])

    def test_search_external_merges_catalog_and_unknown(self):
        self.pacman.search_results = [
            Package(
                slug="pacman:vlc",
                name="vlc",
                summary="media player",
                sources={"pacman": "vlc"},
                external=True,
            ),
            Package(
                slug="pacman:cool-tool",
                name="cool-tool",
                summary="A cool tool",
                sources={"pacman": "cool-tool"},
                external=True,
            ),
        ]
        self.flatpak.search_results = [
            Package(
                slug="flatpak:org.videolan.VLC",
                name="VLC",
                summary="media player",
                sources={"flatpak": "org.videolan.VLC"},
                external=True,
            )
        ]
        results, errors = self.store.search_external("vlc")
        self.assertEqual(errors, [])
        slugs = [pkg.slug for pkg in results]
        self.assertIn("vlc", slugs)
        self.assertIn("pacman:cool-tool", slugs)
        self.assertEqual(len(slugs), len(set(slugs)))
        catalog_vlc = next(pkg for pkg in results if pkg.slug == "vlc")
        self.assertIn("flatpak", catalog_vlc.sources)

    def test_search_external_reports_backend_errors(self):
        self.pacman.search_error = "pacman broke"
        self.flatpak.search_results = [
            Package(
                slug="flatpak:org.gnome.gedit",
                name="gedit",
                sources={"flatpak": "org.gnome.gedit"},
                external=True,
            )
        ]
        results, errors = self.store.search_external("gedit")
        self.assertEqual(len(errors), 1)
        self.assertEqual(errors[0][0], "pacman")
        self.assertEqual(len(results), 1)


class InstallRemoveTests(StoreTestBase):
    def _vlc(self):
        return next(pkg for pkg in self.store.catalog if pkg.slug == "vlc")

    def test_install_native_escalates_and_logs_history(self):
        self.pacman.install_became = InstalledRecord(
            "pacman", "vlc", name="vlc", version="3.0.24-6"
        )
        vlc = self._vlc()
        result = self.store.install(vlc, "pacman")
        self.assertTrue(result.ok)
        self.assertEqual(
            self.pacman.calls[0], ["ELEVATED", "pacman", "install", "vlc"]
        )
        self.assertEqual(self.flatpak.calls, [])
        self.assertTrue(self.store.is_installed(vlc))
        history = self.state.history()
        self.assertEqual(history[0]["action"], "install")
        self.assertEqual(history[0]["status"], "ok")
        self.assertEqual(history[0]["source"], "pacman")
        self.assertEqual(history[0]["name"], "VLC media player")

    def test_install_flatpak_is_not_escalated(self):
        self.flatpak.records = []
        spotify = next(pkg for pkg in self.store.catalog if pkg.slug == "spotify")
        result = self.store.install(spotify)
        self.assertTrue(result.ok)
        self.assertEqual(self.flatpak.calls[0], ["flatpak", "install", "com.spotify.Client"])

    def test_install_failure_logs_failed(self):
        self.pacman.result = CommandResult(False, "", "error: target not found: vlc")
        result = self.store.install(self._vlc(), "pacman")
        self.assertFalse(result.ok)
        self.assertIn("target not found", result.message())
        entry = self.state.history()[0]
        self.assertEqual(entry["status"], "failed")
        self.assertIn("target not found", entry["detail"])
        self.assertFalse(self.store.is_installed(self._vlc()))

    def test_install_unknown_source_fails(self):
        apt_only = Package(
            slug="ubuntu-restricted-extras",
            name="Ubuntu restricted extras",
            sources={"apt": "ubuntu-restricted-extras"},
        )
        result = self.store.install(apt_only)
        self.assertFalse(result.ok)
        self.assertIn("not available", result.message())
        self.assertEqual(self.state.history()[0]["status"], "failed")

    def test_install_ready_failure(self):
        self.pacman.ready_result = CommandResult(False, "", "no network")
        result = self.store.install(self._vlc(), "pacman")
        self.assertFalse(result.ok)
        self.assertEqual(result.message(), "no network")
        self.assertEqual(self.pacman.calls, [])

    def test_install_snap_retries_classic(self):
        snap = FakeBackend(
            "snap",
            result=CommandResult(
                False, "", "error: This revision of snap requires classic confinement"
            ),
        )
        snap.calls = []
        store = Store(
            backends={"snap": snap, "flatpak": self.flatpak},
            state=self.state,
            family="arch",
            escalator=lambda argv: ["ELEVATED"] + list(argv),
        )
        spotify = next(pkg for pkg in store.catalog if pkg.slug == "spotify")
        # First call fails, retry would also fail with the same fake result;
        # check that a classic retry was attempted.
        result = store.install(spotify, "snap")
        self.assertFalse(result.ok)
        commands = [call[:3] for call in snap.calls]
        self.assertIn(["ELEVATED", "snap", "install"], commands)
        self.assertEqual(len(snap.calls), 2)
        self.assertIn("--classic", snap.calls[1])

    def test_remove_uses_installed_record(self):
        self.pacman.records = [
            InstalledRecord("pacman", "vlc", name="vlc", version="3.0.24-6")
        ]
        self.store.refresh_installed()
        vlc = self._vlc()
        result = self.store.remove(vlc)
        self.assertTrue(result.ok)
        self.assertEqual(
            self.pacman.calls[0], ["ELEVATED", "pacman", "remove", "vlc"]
        )
        entry = self.state.history()[0]
        self.assertEqual(entry["action"], "remove")
        self.assertEqual(entry["status"], "ok")

    def test_remove_missing_fails(self):
        result = self.store.remove(self._vlc(), "pacman")
        self.assertFalse(result.ok)
        self.assertIn("not installed", result.message())

    def test_launch_installed_and_missing(self):
        self.pacman.records = [
            InstalledRecord("pacman", "vlc", name="vlc")
        ]
        self.pacman.launch = ["/usr/bin/vlc"]
        self.store.refresh_installed()
        vlc = self._vlc()
        spawned = []
        self.store._spawn = lambda argv: spawned.append(list(argv))
        result = self.store.launch(vlc)
        self.assertTrue(result.ok)
        self.assertEqual(spawned, [["/usr/bin/vlc"]])

        self.pacman.records = []
        self.store.refresh_installed()
        result = self.store.launch(vlc)
        self.assertFalse(result.ok)
        self.assertIn("not installed", result.message())

    def test_launch_without_launcher_fails(self):
        self.pacman.records = [
            InstalledRecord("pacman", "vlc", name="vlc")
        ]
        self.pacman.launch = None
        self.store.refresh_installed()
        result = self.store.launch(self._vlc())
        self.assertFalse(result.ok)
        self.assertIn("No launcher", result.message())


class InstallFileTests(StoreTestBase):
    def test_install_deb_without_apt_explains(self):
        result, source = self.store.install_file("/tmp/app.deb")
        self.assertFalse(result.ok)
        self.assertEqual(source, "apt")
        self.assertIn("APT", result.message())
        self.assertEqual(self.state.history()[0]["action"], "install-file")

    def test_install_rpm_without_rpm_source_explains(self):
        result, source = self.store.install_file("/tmp/app.rpm")
        self.assertFalse(result.ok)
        self.assertEqual(source, "rpm")
        self.assertIn("DNF or Zypper", result.message())

    def test_install_pkg_tar_zst_with_pacman(self):
        self.pacman.file_argv = ["pacman", "-U", "--noconfirm"]
        self.pacman.install_became = InstalledRecord("pacman", "newpkg", name="newpkg")
        result, source = self.store.install_file("/tmp/newpkg.pkg.tar.zst")
        self.assertTrue(result.ok)
        self.assertEqual(source, "pacman")
        self.assertEqual(
            self.pacman.calls[0],
            ["ELEVATED", "pacman", "-U", "--noconfirm", "/tmp/newpkg.pkg.tar.zst"],
        )
        self.assertEqual(self.state.history()[0]["status"], "ok")

    def test_install_ebuild_is_not_directly_installable(self):
        emerge = FakeBackend("emerge")
        store = Store(
            backends={"emerge": emerge},
            state=self.state,
            family="gentoo",
            escalator=lambda argv: argv,
        )
        result, source = store.install_file("/tmp/app-1.0.ebuild")
        self.assertFalse(result.ok)
        self.assertEqual(source, "emerge")
        self.assertIn("ebuild", result.message())
        self.assertEqual(emerge.calls, [])

    def test_install_flatpak_file(self):
        self.flatpak.file_argv = ["flatpak", "install", "--user", "--noninteractive"]
        result, source = self.store.install_file("/tmp/app.flatpakref")
        self.assertTrue(result.ok)
        self.assertEqual(source, "flatpak")
        self.assertEqual(
            self.flatpak.calls[0],
            [
                "flatpak", "install", "--user", "--noninteractive",
                "/tmp/app.flatpakref",
            ],
        )

    def test_install_flatpakrepo_adds_remote(self):
        self.flatpak.file_argv = ["flatpak", "install", "--user", "--noninteractive"]
        result, source = self.store.install_file("/tmp/myrepo.flatpakrepo")
        self.assertTrue(result.ok)
        self.assertEqual(source, "flatpak")
        self.assertEqual(
            self.flatpak.calls[0],
            [
                "flatpak", "remote-add", "--if-not-exists", "--user",
                "myrepo", "/tmp/myrepo.flatpakrepo",
            ],
        )

    def test_install_snap_file(self):
        snap = FakeBackend("snap")
        snap.file_argv = ["snap", "install", "--dangerous"]
        store = Store(
            backends={"snap": snap},
            state=self.state,
            family="arch",
            escalator=lambda argv: ["ELEVATED"] + list(argv),
        )
        result, source = store.install_file("/tmp/app.snap")
        self.assertTrue(result.ok)
        self.assertEqual(source, "snap")
        self.assertEqual(
            snap.calls[0],
            ["ELEVATED", "snap", "install", "--dangerous", "/tmp/app.snap"],
        )

    def test_unsupported_file(self):
        result, source = self.store.install_file("/tmp/readme.txt")
        self.assertFalse(result.ok)
        self.assertEqual(source, "")
        self.assertIn("Unsupported", result.message())


class HelperTests(StoreTestBase):
    def test_source_summary(self):
        self.assertEqual(
            self.store.source_summary(), "Sources: Pacman · Flatpak"
        )
        empty = Store(
            backends={}, state=self.state, family="unknown", escalator=lambda a: a
        )
        self.assertEqual(empty.source_summary(), "No package sources found")
        self.assertEqual(empty.catalog, [])

    def test_family_label(self):
        self.assertEqual(self.store.family_label(), "Arch")


class StateStoreTests(unittest.TestCase):
    def test_history_and_preferences_persist(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "state.json")
            state = StateStore(path)
            self.assertEqual(state.history(), [])
            self.assertFalse(state.recommendations_enabled)
            state.add_history("install", "VLC", "pacman", "ok", "done")
            state.set_recommendations_enabled(True)
            reloaded = StateStore(path)
            self.assertEqual(len(reloaded.history()), 1)
            entry = reloaded.history()[0]
            self.assertEqual(entry["name"], "VLC")
            self.assertEqual(entry["action"], "install")
            self.assertEqual(entry["status"], "ok")
            self.assertTrue(reloaded.recommendations_enabled)

    def test_history_is_capped(self):
        with tempfile.TemporaryDirectory() as tmp:
            state = StateStore(os.path.join(tmp, "state.json"))
            for index in range(130):
                state.add_history("install", "pkg{}".format(index))
            self.assertEqual(len(state.history()), 100)
            self.assertEqual(state.history()[0]["name"], "pkg129")

    def test_corrupt_file_falls_back(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "state.json")
            with open(path, "w", encoding="utf-8") as handle:
                handle.write("{not json")
            state = StateStore(path)
            self.assertEqual(state.history(), [])


if __name__ == "__main__":
    unittest.main()
