import os
import tempfile
import unittest
from unittest import mock

from unity_store import backends
from unity_store.backends import (
    AptBackend,
    DnfBackend,
    EmergeBackend,
    FlatpakBackend,
    PacmanBackend,
    SnapBackend,
    ZypperBackend,
    detect_backends,
    family_from_os_release,
    file_extension_backend,
    parse_emerge_search,
    parse_flatpak_search,
    parse_pacman_search,
    parse_snap_table,
)
from unity_store.models import CommandResult, InstalledRecord, Package


class FakeRunner:
    def __init__(self, responses=None, default=None):
        self.responses = list(responses or [])
        self.calls = []
        self.default = default or CommandResult(True, "", "")

    def __call__(self, argv, timeout=30):
        self.calls.append(list(argv))
        if self.responses:
            response = self.responses.pop(0)
            if callable(response):
                return response(argv)
            return response
        return self.default


class OsFamilyTests(unittest.TestCase):
    def test_debian_family(self):
        self.assertEqual(
            family_from_os_release({"ID": "ubuntu", "ID_LIKE": "debian"}),
            "debian",
        )
        self.assertEqual(family_from_os_release({"ID": "linuxmint"}), "debian")

    def test_arch_family(self):
        self.assertEqual(
            family_from_os_release({"ID": "biglinux", "ID_LIKE": "arch"}),
            "arch",
        )
        self.assertEqual(family_from_os_release({"ID": "manjaro"}), "arch")

    def test_fedora_suse_gentoo(self):
        self.assertEqual(
            family_from_os_release({"ID": "fedora", "ID_LIKE": "rhel"}),
            "fedora",
        )
        self.assertEqual(family_from_os_release({"ID": "rocky"}), "fedora")
        self.assertEqual(
            family_from_os_release({"ID": "opensuse-tumbleweed"}),
            "suse",
        )
        self.assertEqual(
            family_from_os_release({"ID": "gentoo", "ID_LIKE": "gentoo"}),
            "gentoo",
        )
        self.assertEqual(family_from_os_release({"ID": "mystery"}), "unknown")


class PacmanParserTests(unittest.TestCase):
    SAMPLE = (
        "extra/vlc 3.0.24-6 [installed]\n"
        "    Free and open source cross-platform multimedia player\n"
        "extra/vlc-plugin-jack 3.0.24-6\n"
        "    JACK audio plugin for VLC\n"
        "extra/vlc-cli 3.0.24-6\n"
        "    Command line interface for VLC\n"
    )

    def test_parse_pacman_search(self):
        found = parse_pacman_search(self.SAMPLE, "pacman", limit=8)
        self.assertEqual(len(found), 3)
        first = found[0]
        self.assertEqual(first.name, "vlc")
        self.assertEqual(first.sources, {"pacman": "vlc"})
        self.assertEqual(first.version, "3.0.24-6")
        self.assertIn("multimedia player", first.summary)
        self.assertTrue(first.external)

    def test_parse_pacman_limit(self):
        self.assertEqual(len(parse_pacman_search(self.SAMPLE, "pacman", limit=2)), 2)

    def test_pacman_commands(self):
        backend = PacmanBackend(runner=FakeRunner())
        self.assertEqual(
            backend.install_argv("vlc"), ["pacman", "-S", "--noconfirm", "vlc"]
        )
        self.assertEqual(
            backend.remove_argv("vlc"), ["pacman", "-R", "--noconfirm", "vlc"]
        )
        self.assertEqual(
            backend.install_file_argv("/tmp/app.pkg.tar.zst"),
            ["pacman", "-U", "--noconfirm", "/tmp/app.pkg.tar.zst"],
        )
        self.assertIsNone(backend.install_file_argv("/tmp/app.deb"))

    def test_pacman_list_installed(self):
        runner = FakeRunner(
            [
                CommandResult(
                    True,
                    "vlc 3.0.24-6\ngeany 2.1-2\n\n",
                )
            ]
        )
        backend = PacmanBackend(runner=runner)
        records = backend.list_installed()
        self.assertEqual([r.package_id for r in records], ["vlc", "geany"])
        self.assertEqual(records[0].version, "3.0.24-6")
        self.assertEqual(records[0].source, "pacman")


class AptBackendTests(unittest.TestCase):
    def test_list_installed_filters_status(self):
        out = (
            "vlc\t3.0.20\tinstall ok installed\tmultimedia player\n"
            "ghost\t1.0\tdeinstall ok config-files\tdummy\n"
            "geany\t2.0\tinstall ok installed\tIDE\n"
        )
        backend = AptBackend(runner=FakeRunner([CommandResult(True, out)]))
        records = backend.list_installed()
        self.assertEqual([r.package_id for r in records], ["vlc", "geany"])
        self.assertEqual(records[0].summary, "multimedia player")

    def test_search_parser(self):
        out = "vlc - multimedia player and streamer\nvlc-data - data files for VLC\nbad line\n"
        backend = AptBackend(runner=FakeRunner([CommandResult(True, out)]))
        found = backend.search("vlc")
        self.assertEqual([p.name for p in found], ["vlc", "vlc-data"])
        self.assertEqual(found[0].sources, {"apt": "vlc"})

    def test_commands_and_deb(self):
        backend = AptBackend(runner=FakeRunner())
        self.assertEqual(
            backend.install_argv("vlc"),
            ["apt-get", "install", "-y", "vlc"],
        )
        self.assertEqual(
            backend.remove_argv("vlc"),
            ["apt-get", "remove", "-y", "vlc"],
        )
        path = backend.install_file_argv("./app.deb")
        self.assertEqual(path[0:3], ["apt-get", "install", "-y"])
        self.assertTrue(os.path.isabs(path[3]))
        self.assertIsNone(backend.install_file_argv("app.rpm"))


class RpmBackendTests(unittest.TestCase):
    def test_dnf_search_parser(self):
        out = (
            "Last metadata expiration check: 0:01:00 ago\n"
            "vlc.x86_64 : The cross-platform open-source multimedia framework\n"
            "vlc-core.x86_64 : VLC core shared libraries\n"
            "vlc-plugins.noarch : Plugins for VLC\n"
        )
        backend = DnfBackend(runner=FakeRunner([CommandResult(True, out)]))
        found = backend.search("vlc")
        self.assertEqual([p.name for p in found], ["vlc", "vlc-core", "vlc-plugins"])
        self.assertIn("multimedia", found[0].summary)

    def test_dnf_installed_and_commands(self):
        out = "vlc\t3.0.21-1.fc40\tVLC media player\nbash\t5.2-1\tBourne shell\n"
        runner = FakeRunner([CommandResult(True, out)])
        backend = DnfBackend(runner=runner)
        with mock.patch.object(backends, "which", side_effect=lambda name: "/usr/bin/rpm" if name == "rpm" else None):
            records = backend.list_installed()
        self.assertEqual([r.package_id for r in records], ["vlc", "bash"])
        self.assertEqual(records[0].version, "3.0.21-1.fc40")
        with mock.patch.object(backends, "which", side_effect=lambda name: "/usr/bin/dnf" if name == "dnf" else None):
            self.assertEqual(
                backend.install_argv("vlc"), ["dnf", "install", "-y", "vlc"]
            )
            self.assertEqual(
                backend.remove_argv("vlc"), ["dnf", "remove", "-y", "vlc"]
            )
            self.assertEqual(
                backend.install_file_argv("/tmp/vlc.rpm")[0:3],
                ["dnf", "install", "-y"],
            )

    def test_zypper_search(self):
        out = (
            "S  | Name | Summary | Type\n"
            "---+------+---------+-----------\n"
            "   | vlc  | VLC media player | package\n"
            "   | vlc-codecs | Extra codecs | package\n"
        )
        backend = ZypperBackend(runner=FakeRunner([CommandResult(True, out)]))
        found = backend.search("vlc")
        self.assertEqual([p.name for p in found], ["vlc", "vlc-codecs"])
        self.assertEqual(found[0].sources, {"zypper": "vlc"})
        self.assertEqual(
            backend.install_argv("vlc"),
            ["zypper", "--non-interactive", "install", "vlc"],
        )
        self.assertEqual(
            backend.remove_argv("vlc"),
            ["zypper", "--non-interactive", "remove", "vlc"],
        )


class EmergeTests(unittest.TestCase):
    def test_parse_emerge_search(self):
        out = (
            "*  media-video/vlc\n"
            "      description: VLC media player - a multimedia player\n"
            "      homepage: https://www.videolan.org/\n"
            "*  media-video/vlc-plugins\n"
            "      description: Plugins for VLC\n"
        )
        found = parse_emerge_search(out, "emerge", limit=8)
        self.assertEqual(len(found), 2)
        self.assertEqual(found[0].name, "vlc")
        self.assertEqual(found[0].sources, {"emerge": "media-video/vlc"})
        self.assertIn("multimedia player", found[0].summary)

    def test_installed_from_vdb(self):
        with tempfile.TemporaryDirectory() as tmp:
            cat = os.path.join(tmp, "media-video")
            os.makedirs(os.path.join(cat, "vlc-3.0.20-r1"))
            os.makedirs(os.path.join(cat, "smplayer-24.5.0"))
            backend = EmergeBackend(runner=FakeRunner())
            backend.vdb_path = tmp
            records = backend.list_installed()
        ids = {r.package_id: r.version for r in records}
        self.assertEqual(ids.get("media-video/vlc"), "3.0.20-r1")
        self.assertEqual(ids.get("media-video/smplayer"), "24.5.0")

    def test_commands(self):
        backend = EmergeBackend(runner=FakeRunner())
        self.assertEqual(
            backend.install_argv("media-video/vlc"),
            ["emerge", "--ask=n", "media-video/vlc"],
        )
        self.assertEqual(
            backend.remove_argv("media-video/vlc"),
            ["emerge", "--unmerge", "--ask=n", "media-video/vlc"],
        )
        self.assertIsNone(backend.install_file_argv("/tmp/foo.ebuild"))


class SnapTests(unittest.TestCase):
    FIND = (
        "Name     Version  Publisher  Notes    Summary\n"
        "vlc      3.0.21   videolan   -        The ultimate media player\n"
        "spotify  1.2.31   spotify    -        Music for everyone\n"
        "code     1.90     ms         classic  Code editing. Redefined.\n"
    )

    def test_parse_snap_find_table(self):
        rows = parse_snap_table(self.FIND)
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0]["Name"], "vlc")
        self.assertEqual(rows[0]["Version"], "3.0.21")
        self.assertIn("media player", rows[0]["Summary"])
        self.assertEqual(rows[2]["Notes"], "classic")

    def test_parse_snap_list_without_summary(self):
        text = (
            "Name    Version   Rev    Tracking       Publisher   Notes\n"
            "core22  20240408  1380   latest/stable  canonical✓  base\n"
            "vlc     3.0.21    77     latest/stable  videolan✓   -\n"
        )
        rows = parse_snap_table(text)
        self.assertEqual([r["Name"] for r in rows], ["core22", "vlc"])
        self.assertEqual(rows[1]["Version"], "3.0.21")

    def test_search_and_commands(self):
        backend = SnapBackend(runner=FakeRunner([CommandResult(True, self.FIND)]))
        found = backend.search("media")
        self.assertEqual([p.name for p in found], ["vlc", "spotify", "code"])
        self.assertEqual(found[0].sources, {"snap": "vlc"})
        self.assertEqual(
            backend.install_argv("vlc"), ["snap", "install", "vlc"]
        )
        self.assertEqual(
            backend.install_argv("code"),
            ["snap", "install", "--classic", "code"],
        )
        self.assertEqual(
            backend.remove_argv("vlc"), ["snap", "remove", "vlc"]
        )
        self.assertEqual(
            backend.install_file_argv("/tmp/app.snap")[0:3],
            ["snap", "install", "--dangerous"],
        )
        self.assertEqual(
            backend.launch_argv("vlc"), ["snap", "run", "vlc"]
        )

    def test_list_installed(self):
        text = (
            "Name  Version  Rev  Tracking  Publisher  Notes\n"
            "vlc   3.0.21   77   latest/stable  videolan✓  -\n"
        )
        backend = SnapBackend(runner=FakeRunner([CommandResult(True, text)]))
        records = backend.list_installed()
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0].package_id, "vlc")
        self.assertEqual(records[0].version, "3.0.21")


class FlatpakTests(unittest.TestCase):
    SEARCH = (
        "org.videolan.VLC\tVLC\tVLC media player, the open source multimedia player\t3.0.24\n"
        "org.videolan.VLC.Plugin.pause_click\tPause Click\tVLC plugin\t2.2.0\n"
    )

    def test_parse_flatpak_search(self):
        found = parse_flatpak_search(self.SEARCH, "flatpak", limit=8)
        self.assertEqual(len(found), 2)
        first = found[0]
        self.assertEqual(first.name, "VLC")
        self.assertEqual(first.sources, {"flatpak": "org.videolan.VLC"})
        self.assertEqual(first.version, "3.0.24")

    def test_list_installed(self):
        out = (
            "org.vinegarhq.Sober\tSober\t1.8.0\tflathub\tsystem\n"
            "org.gimp.GIMP\tGNU Image Manipulation Program\t2.10.38\tflathub\tuser\n"
        )
        backend = FlatpakBackend(runner=FakeRunner([CommandResult(True, out)]))
        records = backend.list_installed()
        self.assertEqual(len(records), 2)
        self.assertEqual(records[0].package_id, "org.vinegarhq.Sober")
        self.assertEqual(records[1].extra["installation"], "user")

    def test_install_argv_depends_on_user_remote(self):
        backend = FlatpakBackend(
            runner=FakeRunner(
                [
                    CommandResult(True, "flathub\n"),
                ],
                default=CommandResult(True, ""),
            )
        )
        self.assertEqual(
            backend.install_argv("org.gnome.gedit"),
            ["flatpak", "install", "--noninteractive", "--user", "flathub", "org.gnome.gedit"],
        )
        backend_system = FlatpakBackend(
            runner=FakeRunner(
                [CommandResult(True, "")],
                default=CommandResult(True, ""),
            )
        )
        self.assertEqual(
            backend_system.install_argv("org.gnome.gedit"),
            ["flatpak", "install", "--noninteractive", "flathub", "org.gnome.gedit"],
        )

    def test_remove_and_file_commands(self):
        backend = FlatpakBackend(
            runner=FakeRunner([CommandResult(True, "")])
        )
        record = InstalledRecord(
            "flatpak", "org.gimp.GIMP", extra={"installation": "user"}
        )
        self.assertEqual(
            backend.remove_argv(record.package_id, record),
            ["flatpak", "uninstall", "--noninteractive", "--user", "org.gimp.GIMP"],
        )
        self.assertEqual(
            backend.install_file_argv("/tmp/app.flatpakref")[0:3],
            ["flatpak", "install", "--user"],
        )

    def test_ensure_ready_adds_flathub(self):
        runner = FakeRunner(
            [
                CommandResult(True, ""),  # remotes --columns=name -> empty
                CommandResult(True, ""),  # remote-add
            ]
        )
        backend = FlatpakBackend(runner=runner)
        result = backend.ensure_ready()
        self.assertTrue(result.ok)
        self.assertEqual(len(runner.calls), 2)
        self.assertIn("remote-add", runner.calls[1])
        self.assertIn("flathub", runner.calls[1])


class DetectionTests(unittest.TestCase):
    def _detect_with(self, family, commands, snap=False, flatpak=False):
        def fake_which(name):
            return "/usr/bin/" + name if name in commands else None

        with mock.patch.object(backends, "which", side_effect=fake_which), \
                mock.patch.object(backends, "snap_probe", return_value=snap), \
                mock.patch.object(backends, "flatpak_probe", return_value=flatpak), \
                mock.patch.object(backends, "SNAP_SOCKET", "/etc/hostname"):
            return detect_backends(family=family)

    def test_arch_selects_pacman(self):
        found = self._detect_with("arch", {"pacman", "flatpak"}, flatpak=True)
        self.assertEqual(list(found.keys()), ["pacman", "flatpak"])
        self.assertIsInstance(found["pacman"], PacmanBackend)

    def test_ubuntu_selects_apt_then_flatpak_and_snap(self):
        found = self._detect_with(
            "debian",
            {"apt-get", "dpkg-query", "flatpak", "snap"},
            snap=True,
            flatpak=True,
        )
        self.assertEqual(list(found.keys()), ["apt", "flatpak", "snap"])
        self.assertIsInstance(found["apt"], AptBackend)

    def test_fedora_selects_dnf(self):
        found = self._detect_with("fedora", {"dnf"})
        self.assertEqual(list(found.keys()), ["dnf"])
        self.assertIsInstance(found["dnf"], DnfBackend)

    def test_suse_selects_zypper(self):
        found = self._detect_with("suse", {"zypper"})
        self.assertEqual(list(found.keys()), ["zypper"])
        self.assertIsInstance(found["zypper"], ZypperBackend)

    def test_gentoo_selects_emerge(self):
        found = self._detect_with("gentoo", {"emerge"})
        self.assertEqual(list(found.keys()), ["emerge"])
        self.assertIsInstance(found["emerge"], EmergeBackend)

    def test_unknown_family_uses_first_available(self):
        found = self._detect_with("unknown", {"dnf", "pacman"})
        self.assertEqual(list(found.keys()), ["pacman"])

    def test_only_one_native_backend(self):
        found = self._detect_with(
            "arch", {"pacman", "apt-get", "dpkg-query", "dnf", "zypper", "emerge"}
        )
        native = [k for k, b in found.items() if b.native]
        self.assertEqual(native, ["pacman"])


class FileExtensionTests(unittest.TestCase):
    def test_backend_choice(self):
        self.assertEqual(file_extension_backend("app.deb", ["apt", "flatpak"]), "apt")
        self.assertEqual(
            file_extension_backend("app.pkg.tar.zst", ["pacman"]), "pacman"
        )
        self.assertEqual(file_extension_backend("app.rpm", ["dnf"]), "dnf")
        self.assertEqual(file_extension_backend("app.rpm", ["zypper"]), "zypper")
        self.assertEqual(
            file_extension_backend("app.flatpakref", ["apt", "flatpak"]),
            "flatpak",
        )
        self.assertEqual(file_extension_backend("app.snap", ["snap"]), "snap")
        self.assertEqual(file_extension_backend("app.ebuild", ["emerge"]), "emerge")
        self.assertIsNone(file_extension_backend("notes.txt", ["apt"]))
        self.assertEqual(
            file_extension_backend("app.deb", ["pacman"]), "unsupported:apt"
        )
        self.assertEqual(
            file_extension_backend("app.pkg.tar.zst", ["pacman", "flatpak"]),
            "pacman",
        )


if __name__ == "__main__":
    unittest.main()
