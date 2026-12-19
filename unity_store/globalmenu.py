"""Global menu integration for Unity7 and Lomiri, with a local fallback.

The app menu is described once, in MENU_SPEC. From that single description
we build:

* a Gio.Menu for Gtk.Application (used by appmenu-gtk modules), and
* a com.canonical.dbusmenu object exported on the session bus and
  registered with com.canonical.AppMenu.Registrar (used by Unity7 and by
  Lomiri's Ayatana AppMenu).

When no global menu host is available (plain GNOME, XFCE, KDE, MATE, ...)
the window shows a classic menu button instead.
"""

import itertools
import os
from typing import Any, Callable, Dict, List, Optional, Tuple

import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gio, GLib, Gtk  # noqa: E402


MENU_SPEC: List[Dict[str, Any]] = [
    {
        "label": "File",
        "children": [
            {
                "label": "Install Package File…",
                "action": "app.install-package-file",
                "accel": "<Control>o",
                "icon": "document-open-symbolic",
            },
            {
                "label": "Refresh Sources",
                "action": "app.refresh",
                "accel": "F5",
                "icon": "view-refresh-symbolic",
            },
            {"type": "separator"},
            {
                "label": "Quit",
                "action": "app.quit",
                "accel": "<Control>q",
                "icon": "application-exit-symbolic",
            },
        ],
    },
    {
        "label": "Edit",
        "children": [
            {
                "label": "Find…",
                "action": "app.find",
                "accel": "<Control>f",
                "icon": "edit-find-symbolic",
            },
            {
                "label": "Back",
                "action": "app.back",
                "accel": "<Alt>Left",
                "icon": "go-previous-symbolic",
            },
            {
                "label": "Forward",
                "action": "app.forward",
                "accel": "<Alt>Right",
                "icon": "go-next-symbolic",
            },
        ],
    },
    {
        "label": "View",
        "children": [
            {
                "label": "All Software",
                "action": "app.view-all",
                "accel": "<Control>1",
                "icon": "view-grid-symbolic",
            },
            {
                "label": "Installed",
                "action": "app.view-installed",
                "accel": "<Control>2",
                "icon": "computer-symbolic",
            },
            {
                "label": "History",
                "action": "app.view-history",
                "accel": "<Control>3",
                "icon": "document-open-recent-symbolic",
            },
            {"type": "separator"},
            {
                "label": "Toggle Sidebar",
                "action": "app.toggle-sidebar",
                "accel": "F9",
                "icon": "view-sidebar-symbolic",
            },
        ],
    },
    {
        "label": "Help",
        "children": [
            {
                "label": "About Unity Store",
                "action": "app.about",
                "accel": "F1",
                "icon": "help-about-symbolic",
            },
        ],
    },
]

MENU_OBJECT_PATH = "/io/github/floatingskies/UnityStore/Menu"
REGISTRAR_NAMES = ["com.canonical.AppMenu.Registrar", "com.lomiri.AppMenu.Registrar"]
REGISTRAR_PATHS = ["/com/canonical/AppMenu/Registrar", "/"]


def accels_from_spec(spec: Optional[List[Dict[str, Any]]] = None) -> Dict[str, str]:
    accels: Dict[str, str] = {}

    def walk(items):
        for item in items:
            action = item.get("action")
            accel = item.get("accel")
            if action and accel:
                accels[action] = accel
            walk(item.get("children", []))

    walk(spec or MENU_SPEC)
    return accels


def build_gio_menu(spec: Optional[List[Dict[str, Any]]] = None) -> Gio.Menu:
    """Turn MENU_SPEC into a Gio.Menu tree."""
    menu = Gio.Menu()
    for top in spec or MENU_SPEC:
        section = Gio.Menu()
        for child in top.get("children", []):
            if child.get("type") == "separator":
                section.append_item(Gio.MenuItem.new(None, None))
                continue
            item = Gio.MenuItem.new(child.get("label", ""), child.get("action"))
            accel = child.get("accel")
            if accel:
                item.set_attribute_value("accel", GLib.Variant("s", accel))
            icon = child.get("icon")
            if icon:
                try:
                    item.set_icon(Gio.ThemedIcon.new(icon))
                except Exception:
                    pass
            section.append_item(item)
        menu.append_submenu(top.get("label", ""), section)
    return menu


DBUSMENU_XML = """<node>
  <interface name="com.canonical.dbusmenu">
    <property name="Version" type="u" access="read"/>
    <property name="TextDirection" type="s" access="read"/>
    <property name="Status" type="s" access="read"/>
    <property name="IconThemePath" type="as" access="read"/>
    <method name="GetLayout">
      <arg type="i" name="parentId" direction="in"/>
      <arg type="i" name="recursionDepth" direction="in"/>
      <arg type="as" name="propertyNames" direction="in"/>
      <arg type="(ia{sv}av)" name="layout" direction="out"/>
    </method>
    <method name="GetGroupProperties">
      <arg type="ai" name="ids" direction="in"/>
      <arg type="as" name="propertyNames" direction="in"/>
      <arg type="a(ia{sv})" name="properties" direction="out"/>
    </method>
    <method name="GetProperty">
      <arg type="i" name="id" direction="in"/>
      <arg type="s" name="name" direction="in"/>
      <arg type="v" name="value" direction="out"/>
    </method>
    <method name="Event">
      <arg type="i" name="id" direction="in"/>
      <arg type="s" name="eventId" direction="in"/>
      <arg type="v" name="data" direction="in"/>
      <arg type="u" name="timestamp" direction="in"/>
    </method>
    <method name="EventGroup">
      <arg type="a(isvu)" name="events" direction="in"/>
      <arg type="ai" name="idErrors" direction="out"/>
    </method>
    <method name="AboutToShow">
      <arg type="i" name="id" direction="in"/>
      <arg type="b" name="needUpdate" direction="out"/>
    </method>
    <method name="AboutToShowGroup">
      <arg type="ai" name="ids" direction="in"/>
      <arg type="ai" name="updatesNeeded" direction="out"/>
      <arg type="ai" name="idErrors" direction="out"/>
    </method>
    <signal name="ItemsPropertiesUpdated">
      <arg type="a(ia{sv})" name="updatedProps"/>
      <arg type="a(ia{sv})" name="removedProps"/>
    </signal>
    <signal name="LayoutUpdated">
      <arg type="u" name="revision"/>
      <arg type="i" name="parent"/>
    </signal>
    <signal name="ItemActivationRequested">
      <arg type="i" name="id"/>
      <arg type="u" name="timestamp"/>
    </signal>
  </interface>
</node>"""


class DBusMenu:
    """Exports a menu tree through the com.canonical.dbusmenu protocol."""

    def __init__(
        self,
        spec: Optional[List[Dict[str, Any]]] = None,
        on_action: Optional[Callable[[str], None]] = None,
    ):
        self.spec = spec or MENU_SPEC
        self.on_action = on_action or (lambda action: None)
        self.items: Dict[int, Dict[str, Any]] = {}
        self._build()
        self.node_info = Gio.DBusNodeInfo.new_for_xml(DBUSMENU_XML)
        self.interface_info = self.node_info.interfaces[0]

    def _build(self) -> None:
        counter = itertools.count(1)

        def create(node: Dict[str, Any]) -> int:
            item_id = next(counter)
            is_separator = node.get("type") == "separator"
            item = {
                "id": item_id,
                "label": node.get("label", ""),
                "action": node.get("action", "") or "",
                "children": [],
                "type": "separator" if is_separator else "standard",
                "enabled": bool(node.get("action")),
            }
            self.items[item_id] = item
            for child in node.get("children", []):
                item["children"].append(create(child))
            return item_id

        root_children = [create(top) for top in self.spec]
        self.items[0] = {
            "id": 0,
            "label": "",
            "action": "",
            "children": root_children,
            "type": "root",
            "enabled": True,
        }

    # -- layout helpers -------------------------------------------------

    def item_properties(
        self, item: Dict[str, Any], names: Optional[List[str]] = None
    ) -> Dict[str, GLib.Variant]:
        if item["type"] == "root":
            props: Dict[str, GLib.Variant] = {}
        elif item["type"] == "separator":
            props = {
                "type": GLib.Variant("s", "separator"),
                "visible": GLib.Variant("b", True),
            }
        else:
            has_children = bool(item["children"])
            props = {
                "label": GLib.Variant("s", item["label"]),
                "enabled": GLib.Variant("b", True if has_children else item["enabled"]),
                "visible": GLib.Variant("b", True),
            }
            if has_children:
                props["children-display"] = GLib.Variant("s", "submenu")
        if names:
            wanted = set(names)
            props = {key: value for key, value in props.items() if key in wanted}
        return props

    def layout_variant(
        self,
        item_id: int = 0,
        depth: int = -1,
        names: Optional[List[str]] = None,
    ) -> GLib.Variant:
        item = self.items[item_id]
        props = self.item_properties(item, names)
        children: List[GLib.Variant] = []
        if depth != 0:
            child_depth = depth - 1 if depth > 0 else depth
            for child_id in item["children"]:
                children.append(self.layout_variant(child_id, child_depth, names))
        return GLib.Variant("(ia{sv}av)", (item_id, props, children))

    def get_layout(
        self, parent_id: int = 0, depth: int = -1, names: Optional[List[str]] = None
    ) -> GLib.Variant:
        if parent_id not in self.items:
            raise KeyError("Unknown menu id {}".format(parent_id))
        return self.layout_variant(parent_id, depth, names)

    def group_properties(
        self, ids: List[int], names: Optional[List[str]] = None
    ) -> List[Tuple[int, Dict[str, GLib.Variant]]]:
        groups = []
        for item_id in ids:
            item = self.items.get(item_id)
            if item is None:
                continue
            groups.append((item_id, self.item_properties(item, names)))
        return groups

    def get_dbus_property(self, item_id: int, name: str):
        item = self.items.get(item_id)
        if item is None:
            return None
        return self.item_properties(item).get(name)

    def event(self, item_id: int, event_id: str, data: Any = None) -> None:
        if event_id != "clicked":
            return
        item = self.items.get(item_id)
        if not item or not item.get("action"):
            return
        action = item["action"]
        GLib.idle_add(lambda: (self._dispatch(action), False)[1])

    def _dispatch(self, action: str) -> None:
        try:
            self.on_action(action)
        except Exception:
            pass

    # -- D-Bus plumbing -------------------------------------------------

    def method_call(
        self,
        connection,
        sender,
        object_path,
        interface_name,
        method_name,
        parameters,
        invocation,
    ):
        try:
            args = parameters.unpack()
            if method_name == "GetLayout":
                parent_id, depth, names = args
                if parent_id not in self.items:
                    invocation.return_dbus_error(
                        "com.canonical.dbusmenu.Error",
                        "Unknown menu id {}".format(parent_id),
                    )
                    return
                layout = self.layout_variant(
                    parent_id, int(depth), list(names) if names else None
                )
                invocation.return_value(GLib.Variant.new_tuple(layout))
            elif method_name == "GetGroupProperties":
                ids, names = args
                groups = self.group_properties(
                    [int(item_id) for item_id in ids],
                    list(names) if names else None,
                )
                invocation.return_value(
                    GLib.Variant("(a(ia{sv}))", (groups,))
                )
            elif method_name == "GetProperty":
                item_id, name = args
                value = self.get_dbus_property(int(item_id), str(name))
                if value is None:
                    invocation.return_dbus_error(
                        "com.canonical.dbusmenu.Error", "Unknown property"
                    )
                    return
                invocation.return_value(GLib.Variant("(v)", (value,)))
            elif method_name == "Event":
                item_id, event_id, _data, _timestamp = args
                self.event(int(item_id), str(event_id))
                invocation.return_value(None)
            elif method_name == "EventGroup":
                events, = args
                failed: List[int] = []
                for entry in events:
                    item_id, event_id, _data, _timestamp = entry
                    if int(item_id) not in self.items:
                        failed.append(int(item_id))
                    else:
                        self.event(int(item_id), str(event_id))
                invocation.return_value(GLib.Variant("(ai)", (failed,)))
            elif method_name == "AboutToShow":
                invocation.return_value(GLib.Variant("(b)", (False,)))
            elif method_name == "AboutToShowGroup":
                invocation.return_value(GLib.Variant("(aiai)", ([], [])))
            else:
                invocation.return_dbus_error(
                    "org.freedesktop.DBus.Error.UnknownMethod", method_name
                )
        except Exception as exc:
            try:
                invocation.return_dbus_error(
                    "com.canonical.dbusmenu.Error", str(exc)
                )
            except Exception:
                pass

    def dbus_get_property(
        self,
        connection,
        sender,
        object_path,
        interface_name,
        property_name,
    ):
        if property_name == "Version":
            return GLib.Variant("u", 3)
        if property_name == "TextDirection":
            return GLib.Variant("s", "ltr")
        if property_name == "Status":
            return GLib.Variant("s", "normal")
        if property_name == "IconThemePath":
            return GLib.Variant("as", [])
        return None


# ---------------------------------------------------------------------------
# Global menu installation
# ---------------------------------------------------------------------------


def session_bus():
    try:
        return Gio.bus_get_sync(Gio.BusType.SESSION, None)
    except Exception:
        return None


def name_has_owner(connection, name: str) -> bool:
    if connection is None:
        return False
    try:
        result = connection.call_sync(
            "org.freedesktop.DBus",
            "/org/freedesktop/DBus",
            "org.freedesktop.DBus",
            "NameHasOwner",
            GLib.Variant("(s)", (name,)),
            GLib.VariantType("(b)"),
            Gio.DBusCallFlags.NONE,
            1000,
            None,
        )
        return bool(result.unpack()[0])
    except Exception:
        return False


def is_unity_desktop(env: Optional[Dict[str, str]] = None) -> bool:
    env = env if env is not None else os.environ
    desktop = " ".join(
        [
            env.get("XDG_CURRENT_DESKTOP", ""),
            env.get("DESKTOP_SESSION", ""),
            env.get("XDG_SESSION_DESKTOP", ""),
        ]
    ).lower()
    return any(word in desktop for word in ("unity", "lomiri", "ayatana"))


def detect_menu_host(connection=None, env: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
    env = env if env is not None else os.environ
    unity_env = is_unity_desktop(env)
    if connection is None:
        connection = session_bus()
    registrar = None
    for candidate in REGISTRAR_NAMES:
        if name_has_owner(connection, candidate):
            registrar = candidate
            break
    has_bus = connection is not None
    return {
        "unity_env": unity_env,
        "registrar": registrar,
        "bus": has_bus,
        "host": bool((unity_env or registrar) and has_bus),
    }


def set_app_menubar(app, spec: Optional[List[Dict[str, Any]]] = None) -> bool:
    """Attach the GMenu menubar once so appmenu-gtk-module can export it."""
    try:
        if app.__dict__.get("_unity_store_menubar_set"):
            return True
    except Exception:
        pass
    try:
        app.set_menubar(build_gio_menu(spec))
    except Exception:
        return False
    try:
        app.__dict__["_unity_store_menubar_set"] = True
    except Exception:
        pass
    return True


def window_xid(window) -> int:
    try:
        gdk_window = window.get_window()
        if gdk_window is None:
            return 0
        xid = gdk_window.get_xid()
        return int(xid) if xid else 0
    except Exception:
        # Wayland windows have no X11 id. Lomiri's appmenu-gtk module or the
        # in-window menu button covers this case.
        return 0


class GlobalMenuHandle:
    """Holds the D-Bus registration so it can be removed cleanly."""

    def __init__(self):
        self.info: Dict[str, Any] = {
            "active": False,
            "mode": "fallback",
            "registrar": None,
            "unity_env": False,
            "error": None,
        }
        self.connection = None
        self.registration_id = None
        self.menu: Optional[DBusMenu] = None
        self.xid = 0
        self.registrar = None
        self.registrar_path = None

    def unregister(self) -> None:
        if self.connection is not None and self.xid and self.registrar:
            interface = self.registrar
            for path in REGISTRAR_PATHS:
                try:
                    self.connection.call_sync(
                        self.registrar,
                        path,
                        interface,
                        "UnregisterWindow",
                        GLib.Variant("(u)", (self.xid,)),
                        None,
                        Gio.DBusCallFlags.NONE,
                        800,
                        None,
                    )
                    break
                except Exception:
                    continue
        if self.connection is not None and self.registration_id is not None:
            try:
                self.connection.unregister_object(self.registration_id)
            except Exception:
                pass
        self.registration_id = None


def install_global_menu(
    app,
    window,
    spec: Optional[List[Dict[str, Any]]] = None,
    on_action: Optional[Callable[[str], None]] = None,
    logger: Optional[Callable[[str], None]] = None,
) -> GlobalMenuHandle:
    """Export the menu globally when Unity7 or Lomiri is present.

    Returns a handle. ``handle.info["active"]`` tells the window whether to
    hide its local menu button.
    """
    handle = GlobalMenuHandle()
    connection = session_bus()
    host = detect_menu_host(connection)
    if not host.get("bus", True):
        host = dict(host)
        host["host"] = False
    handle.info["unity_env"] = host["unity_env"]
    handle.info["registrar"] = host["registrar"]

    # Unity7 and Lomiri both ship an appmenu-gtk module that reads the
    # GtkApplication menubar. Set it only when we are on such a desktop, so
    # other GTK desktops keep the compact in-window menu button instead.
    if host["unity_env"] and host["host"]:
        if not set_app_menubar(app, spec):
            handle.info["error"] = "Could not set the application menubar."

    # Direct dbusmenu export works with Unity7 and Lomiri even when no
    # appmenu-gtk module is loaded.
    if connection is not None and host["registrar"]:
        xid = window_xid(window)
        if xid:
            menu = DBusMenu(spec, on_action=on_action)
            try:
                registration_id = connection.register_object(
                    MENU_OBJECT_PATH,
                    menu.interface_info,
                    menu.method_call,
                    menu.dbus_get_property,
                    None,
                )
            except Exception as exc:
                handle.info["error"] = str(exc)
                registration_id = None
            if registration_id is not None:
                handle.connection = connection
                handle.registration_id = registration_id
                handle.menu = menu
                handle.xid = xid
                handle.registrar = host["registrar"]
                last_error = None
                for path in REGISTRAR_PATHS:
                    try:
                        connection.call_sync(
                            host["registrar"],
                            path,
                            host["registrar"],
                            "RegisterWindow",
                            GLib.Variant("(uo)", (xid, MENU_OBJECT_PATH)),
                            None,
                            Gio.DBusCallFlags.NONE,
                            1500,
                            None,
                        )
                        handle.registrar_path = path
                        handle.info["active"] = True
                        handle.info["mode"] = "dbusmenu"
                        handle.info["xid"] = xid
                        last_error = None
                        break
                    except Exception as exc:
                        last_error = str(exc)
                if not handle.info["active"] and last_error:
                    handle.info["error"] = last_error
        elif logger:
            logger("No X11 window id; using the local menu button.")
    elif host["unity_env"] and host["host"]:
        # appmenu-gtk module may still consume the GtkApplication menubar.
        handle.info["active"] = True
        handle.info["mode"] = "menubar"
    return handle


def build_menu_button() -> Gtk.MenuButton:
    """Classic fallback menu button for desktops without a global menu."""
    button = Gtk.MenuButton()
    icon_name = "open-menu-symbolic"
    try:
        theme = Gtk.IconTheme.get_default()
        for candidate in ("open-menu-symbolic", "open-menu", "menu-symbolic"):
            if theme is not None and theme.has_icon(candidate):
                icon_name = candidate
                break
    except Exception:
        pass
    image = Gtk.Image.new_from_icon_name(icon_name, Gtk.IconSize.BUTTON)
    button.set_image(image)
    button.set_tooltip_text("Main menu")
    try:
        popover = Gtk.PopoverMenu.new_from_model(build_gio_menu())
        button.set_popover(popover)
    except Exception:
        pass
    button.get_style_context().add_class("menu-button")
    return button
