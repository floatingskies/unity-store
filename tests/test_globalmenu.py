import unittest
from unittest import mock

import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gio, GLib  # noqa: E402

from unity_store import globalmenu  # noqa: E402
from unity_store.globalmenu import (  # noqa: E402
    DBusMenu,
    MENU_SPEC,
    accels_from_spec,
    build_gio_menu,
    detect_menu_host,
    install_global_menu,
)


class FakeInvocation:
    def __init__(self):
        self.value = None
        self.error = None

    def return_value(self, variant):
        self.value = variant

    def return_dbus_error(self, name, message):
        self.error = (name, message)


class MenuSpecTests(unittest.TestCase):
    def test_top_level_menus(self):
        labels = [item["label"] for item in MENU_SPEC]
        self.assertEqual(labels, ["File", "Edit", "View", "Help"])

    def test_accels(self):
        accels = accels_from_spec()
        self.assertEqual(accels["app.quit"], "<Control>q")
        self.assertEqual(accels["app.find"], "<Control>f")
        self.assertEqual(accels["app.install-package-file"], "<Control>o")
        self.assertEqual(accels["app.back"], "<Alt>Left")

    def test_build_gio_menu(self):
        menu = build_gio_menu()
        self.assertIsInstance(menu, Gio.Menu)
        self.assertEqual(menu.get_n_items(), 4)
        submenu = menu.get_item_link(0, Gio.MENU_LINK_SUBMENU)
        self.assertIsNotNone(submenu)
        self.assertEqual(menu.get_item_attribute_value(0, "label", None).get_string(), "File")
        self.assertGreater(submenu.get_n_items(), 1)


class DBusMenuTests(unittest.TestCase):
    def test_layout_structure(self):
        menu = DBusMenu()
        layout = menu.layout_variant(0, -1)
        self.assertEqual(layout.get_type_string(), "(ia{sv}av)")
        root_id, root_props, children = layout.unpack()
        self.assertEqual(root_id, 0)
        self.assertEqual(root_props, {})
        self.assertEqual(len(children), 4)
        labels = [child[1]["label"] for child in children]
        self.assertEqual(labels, ["File", "Edit", "View", "Help"])
        for child in children:
            self.assertEqual(child[1]["children-display"], "submenu")
        file_children = children[0][2]
        file_labels = [item[1].get("label") for item in file_children]
        self.assertIn("Install Package File…", file_labels)
        self.assertIn("Quit", file_labels)
        # Separator carries the dbusmenu type property.
        separator = [item for item in file_children if item[1].get("type") == "separator"]
        self.assertEqual(len(separator), 1)

    def test_depth_limit(self):
        menu = DBusMenu()
        shallow = menu.layout_variant(0, 1).unpack()
        self.assertEqual(len(shallow[2]), 4)
        # Children are present as nodes but their own children are cut off.
        self.assertEqual(shallow[2][0][2], [])
        no_children = menu.layout_variant(0, 0).unpack()
        self.assertEqual(no_children[2], [])

    def test_property_filter(self):
        menu = DBusMenu()
        layout = menu.layout_variant(0, 1, ["label"]).unpack()
        self.assertEqual(layout[2][0][1], {"label": "File"})

    def test_method_get_layout(self):
        menu = DBusMenu()
        invocation = FakeInvocation()
        menu.method_call(
            None, None, None, None, "GetLayout",
            GLib.Variant("(iias)", (0, -1, [])), invocation,
        )
        self.assertIsNone(invocation.error)
        self.assertEqual(invocation.value.get_type_string(), "((ia{sv}av))")
        unpacked = invocation.value.unpack()
        self.assertEqual(unpacked[0][0], 0)
        self.assertEqual(len(unpacked[0][2]), 4)

    def test_method_get_layout_unknown_id(self):
        menu = DBusMenu()
        invocation = FakeInvocation()
        menu.method_call(
            None, None, None, None, "GetLayout",
            GLib.Variant("(iias)", (999, -1, [])), invocation,
        )
        self.assertIsNone(invocation.value)
        self.assertIsNotNone(invocation.error)

    def test_method_get_group_properties(self):
        menu = DBusMenu()
        invocation = FakeInvocation()
        menu.method_call(
            None, None, None, None, "GetGroupProperties",
            GLib.Variant("(aias)", ([0, 1], [])), invocation,
        )
        self.assertIsNone(invocation.error)
        self.assertEqual(invocation.value.get_type_string(), "(a(ia{sv}))")
        (groups,) = invocation.value.unpack()
        self.assertEqual(groups[0][0], 0)
        self.assertEqual(groups[1][1]["label"], "File")

    def test_method_get_property(self):
        menu = DBusMenu()
        invocation = FakeInvocation()
        menu.method_call(
            None, None, None, None, "GetProperty",
            GLib.Variant("(is)", (1, "label")), invocation,
        )
        self.assertIsNone(invocation.error)
        self.assertEqual(invocation.value.unpack(), ("File",))
        missing = FakeInvocation()
        menu.method_call(
            None, None, None, None, "GetProperty",
            GLib.Variant("(is)", (1, "nope")), missing,
        )
        self.assertIsNotNone(missing.error)

    def test_event_clicked_dispatches_action(self):
        actions = []
        menu = DBusMenu(on_action=actions.append)
        quit_id = None
        for item_id, item in menu.items.items():
            if item.get("label") == "Quit":
                quit_id = item_id
        self.assertIsNotNone(quit_id)
        menu.event(quit_id, "clicked")
        # event() queues the action on the GLib main loop.
        context = GLib.MainContext.default()
        for _ in range(10):
            while context.pending():
                context.iteration(False)
            if actions:
                break
        self.assertEqual(actions, ["app.quit"])

    def test_event_unknown_id_ignored(self):
        actions = []
        menu = DBusMenu(on_action=actions.append)
        menu.event(999, "clicked")
        menu.event(1, "hovered")
        context = GLib.MainContext.default()
        while context.pending():
            context.iteration(False)
        self.assertEqual(actions, [])

    def test_event_group(self):
        actions = []
        menu = DBusMenu(on_action=actions.append)
        view_all_id = None
        for item_id, item in menu.items.items():
            if item.get("label") == "All Software":
                view_all_id = item_id
        invocation = FakeInvocation()
        menu.method_call(
            None, None, None, None, "EventGroup",
            GLib.Variant(
                "(a(isvu))",
                ([(view_all_id, "clicked", GLib.Variant("s", ""), 0), (999, "clicked", GLib.Variant("s", ""), 0)],),
            ),
            invocation,
        )
        self.assertIsNone(invocation.error)
        self.assertEqual(invocation.value.unpack(), ([999],))
        context = GLib.MainContext.default()
        for _ in range(10):
            while context.pending():
                context.iteration(False)
            if actions:
                break
        self.assertIn("app.view-all", actions)

    def test_about_to_show(self):
        menu = DBusMenu()
        invocation = FakeInvocation()
        menu.method_call(
            None, None, None, None, "AboutToShow",
            GLib.Variant("(i)", (0,)), invocation,
        )
        self.assertEqual(invocation.value.unpack(), (False,))
        invocation = FakeInvocation()
        menu.method_call(
            None, None, None, None, "AboutToShowGroup",
            GLib.Variant("(ai)", ([0, 1],)), invocation,
        )
        self.assertEqual(invocation.value.get_type_string(), "(aiai)")

    def test_dbus_properties(self):
        menu = DBusMenu()
        self.assertEqual(
            menu.dbus_get_property(None, None, None, None, "Version").unpack(), 3
        )
        self.assertEqual(
            menu.dbus_get_property(None, None, None, None, "Status").unpack(), "normal"
        )
        self.assertEqual(
            menu.dbus_get_property(None, None, None, None, "IconThemePath").unpack(), []
        )
        self.assertIsNone(
            menu.dbus_get_property(None, None, None, None, "Unknown")
        )


class HostDetectionTests(unittest.TestCase):
    def test_unity_env_detects_host(self):
        with mock.patch.object(globalmenu, "name_has_owner", return_value=False):
            info = detect_menu_host(
                connection=object(),
                env={"XDG_CURRENT_DESKTOP": "Unity:Unity7"},
            )
        self.assertTrue(info["unity_env"])
        self.assertTrue(info["host"])
        self.assertIsNone(info["registrar"])

    def test_lomiri_env_detects_host(self):
        with mock.patch.object(globalmenu, "name_has_owner", return_value=False):
            info = detect_menu_host(
                connection=object(),
                env={"XDG_CURRENT_DESKTOP": "Lomiri"},
            )
        self.assertTrue(info["unity_env"])
        self.assertTrue(info["host"])

    def test_registrar_without_unity_env(self):
        def owner(_conn, name):
            return name == "com.lomiri.AppMenu.Registrar"

        with mock.patch.object(globalmenu, "name_has_owner", side_effect=owner):
            info = detect_menu_host(
                connection=object(),
                env={"XDG_CURRENT_DESKTOP": "GNOME"},
            )
        self.assertFalse(info["unity_env"])
        self.assertEqual(info["registrar"], "com.lomiri.AppMenu.Registrar")
        self.assertTrue(info["host"])

    def test_plain_desktop_has_no_host(self):
        with mock.patch.object(globalmenu, "name_has_owner", return_value=False):
            info = detect_menu_host(
                connection=object(),
                env={"XDG_CURRENT_DESKTOP": "KDE"},
            )
        self.assertFalse(info["host"])
        self.assertEqual(info["mode"] if "mode" in info else "", "")


class InstallGlobalMenuTests(unittest.TestCase):
    def test_fallback_when_no_menu_host(self):
        class FakeWindow:
            def get_window(self):
                return None

        app = mock.Mock()
        with mock.patch.object(globalmenu, "session_bus", return_value=None):
            handle = install_global_menu(app, FakeWindow())
        self.assertFalse(handle.info["active"])
        self.assertEqual(handle.info["mode"], "fallback")
        app.set_menubar.assert_not_called()
        handle.unregister()

    def test_unity_env_sets_menubar(self):
        class FakeWindow:
            def get_window(self):
                return None

        app = mock.Mock()
        with mock.patch.object(globalmenu, "session_bus", return_value=None):
            handle = install_global_menu(app, FakeWindow())
        # Without a session bus there is no environment detection; simulate
        # unity directly with a patched host.
        with mock.patch.object(
            globalmenu,
            "detect_menu_host",
            return_value={"unity_env": True, "registrar": None, "host": True},
        ), mock.patch.object(globalmenu, "session_bus", return_value=None):
            handle = install_global_menu(app, FakeWindow())
        self.assertTrue(handle.info["active"])
        self.assertEqual(handle.info["mode"], "menubar")
        app.set_menubar.assert_called_once()
        handle.unregister()

    def test_registrar_path_exports_menu(self):
        class FakeWindow:
            def get_window(self):
                class GdkWindow:
                    def get_xid(self):
                        return 12345

                return GdkWindow()

        calls = []

        class FakeConnection:
            def register_object(self, path, interface, method_call, get_prop, set_prop):
                calls.append(("register", path))
                return 7

            def call_sync(self, dest, path, iface, method, params, reply_type, flags, timeout, cancellable):
                calls.append(("call", dest, path, method, params.unpack()))
                return None

            def unregister_object(self, reg_id):
                calls.append(("unregister", reg_id))

        app = mock.Mock()
        fake_conn = FakeConnection()
        with mock.patch.object(
            globalmenu,
            "detect_menu_host",
            return_value={
                "unity_env": False,
                "registrar": "com.canonical.AppMenu.Registrar",
                "host": True,
            },
        ), mock.patch.object(globalmenu, "session_bus", return_value=fake_conn):
            handle = install_global_menu(app, FakeWindow(), on_action=lambda a: None)
        self.assertTrue(handle.info["active"])
        self.assertEqual(handle.info["mode"], "dbusmenu")
        self.assertIn(("register", globalmenu.MENU_OBJECT_PATH), calls)
        self.assertTrue(
            any(
                call[0] == "call"
                and call[3] == "RegisterWindow"
                and call[4] == (12345, globalmenu.MENU_OBJECT_PATH)
                for call in calls
            )
        )
        handle.unregister()
        self.assertIn(("unregister", 7), calls)
        self.assertTrue(
            any(call[0] == "call" and call[3] == "UnregisterWindow" for call in calls)
        )


if __name__ == "__main__":
    unittest.main()
