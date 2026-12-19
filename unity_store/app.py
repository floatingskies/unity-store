"""GTK3 user interface for Unity Store."""

import argparse
import os
import sys
import threading
from typing import Any, Callable, Dict, List, Optional, Tuple

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("GdkPixbuf", "2.0")
gi.require_version("Pango", "1.0")
from gi.repository import Gdk, GdkPixbuf, Gio, GLib, Gtk, Pango  # noqa: E402

from . import APP_ID, PROGRAM_NAME, __version__  # noqa: E402
from .desktops import GENERIC_PACKAGE_ICONS, icon_search_paths  # noqa: E402
from .globalmenu import (  # noqa: E402
    MENU_SPEC,
    accels_from_spec,
    build_menu_button,
    install_global_menu,
    is_unity_desktop,
    set_app_menubar,
)
from .models import (  # noqa: E402
    CATEGORIES,
    SOURCE_LABELS,
    SOURCE_SHORT,
    Package,
    format_votes,
    star_rating,
    stars_markup,
)
from .store import Store  # noqa: E402


# ---------------------------------------------------------------------------
# Asset helpers
# ---------------------------------------------------------------------------


def asset_path(name: str) -> str:
    here = os.path.dirname(os.path.realpath(__file__))
    return os.path.join(os.path.dirname(here), "assets", name)


def load_pixbuf(name: str, size: int) -> Optional[GdkPixbuf.Pixbuf]:
    path = asset_path(name)
    if not os.path.exists(path):
        return None
    try:
        return GdkPixbuf.Pixbuf.new_from_file_at_size(path, size, size)
    except Exception:
        return None


def theme_has_icon(name: str) -> bool:
    try:
        theme = Gtk.IconTheme.get_default()
        return theme is not None and bool(name) and theme.has_icon(name)
    except Exception:
        return False


def pick_icon_name(*names: str) -> str:
    """Return the first icon name that exists in the active icon theme."""
    for name in names:
        if name and theme_has_icon(name):
            return name
    return names[0] if names else ""


def make_icon_image(*names: str, size=Gtk.IconSize.LARGE_TOOLBAR) -> Gtk.Image:
    return Gtk.Image.new_from_icon_name(pick_icon_name(*names), size)


# ---------------------------------------------------------------------------
# Widgets
# ---------------------------------------------------------------------------


# Real themed icons for the sidebar categories.
CATEGORY_ICONS = {
    "Accessories": ("applications-utilities", "applications-accessories"),
    "Books & Magazines": ("applications-ebooks", "x-office-document"),
    "Developer Tools": ("applications-development", "applications-engineering"),
    "Education": ("applications-science", "applications-education"),
    "Fonts": ("preferences-desktop-font", "font-x-generic"),
    "Games": ("applications-games", "input-gaming"),
    "Graphics": ("applications-graphics", "applications-multimedia"),
    "Internet": ("applications-internet", "web-browser"),
    "Office": ("applications-office", "x-office-calendar"),
    "Science & Engineering": ("applications-engineering", "applications-science"),
    "Sound & Video": ("applications-multimedia", "audio-x-generic"),
    "System": ("applications-system", "preferences-system"),
    "Themes & Tweaks": ("preferences-desktop-theme", "applications-graphics"),
    "Universal Access": (
        "preferences-desktop-accessibility", "accessibility", "applications-other",
    ),
}

_ICON_CHECK_CACHE: Dict[str, bool] = {}
_ICON_PIXBUF_CACHE: Dict[Tuple[str, int, str], Optional[GdkPixbuf.Pixbuf]] = {}


def _current_icon_theme_name() -> str:
    try:
        settings = Gtk.Settings.get_default()
        if settings is not None:
            return str(settings.get_property("gtk-icon-theme-name") or "")
    except Exception:
        pass
    return ""


def clear_icon_caches() -> None:
    _ICON_CHECK_CACHE.clear()
    _ICON_PIXBUF_CACHE.clear()


def install_icon_search_paths() -> None:
    """Tell the icon theme about Flatpak and Snap icon directories."""
    try:
        theme = Gtk.IconTheme.get_default()
    except Exception:
        return
    if theme is None:
        return
    for path in icon_search_paths():
        try:
            theme.append_search_path(path)
        except Exception:
            pass


def theme_has_icon(name: str) -> bool:
    if not name:
        return False
    key = "{}|{}".format(_current_icon_theme_name(), name)
    cached = _ICON_CHECK_CACHE.get(key)
    if cached is not None:
        return cached
    try:
        theme = Gtk.IconTheme.get_default()
        found = bool(theme is not None and theme.has_icon(name))
    except Exception:
        found = False
    _ICON_CHECK_CACHE[key] = found
    return found


def pick_icon_name(*names: str) -> str:
    """Return the first icon name that exists in the active icon theme."""
    for name in names:
        if name and theme_has_icon(name):
            return name
    for name in names:
        if name:
            return name
    return "image-missing"


def pick_optional_icon_name(*names: str) -> str:
    """Return the first icon name that exists, or an empty string."""
    for name in names:
        if name and theme_has_icon(name):
            return name
    return ""


def make_icon_image(*names: str, size=Gtk.IconSize.LARGE_TOOLBAR) -> Gtk.Image:
    return Gtk.Image.new_from_icon_name(pick_icon_name(*names), size)


def load_icon_pixbuf(name: str, size: int) -> Optional[GdkPixbuf.Pixbuf]:
    """Load one icon from the theme (or an absolute path), with a cache."""
    if not name:
        return None
    key = (name, size, _current_icon_theme_name())
    if key in _ICON_PIXBUF_CACHE:
        return _ICON_PIXBUF_CACHE[key]
    pixbuf: Optional[GdkPixbuf.Pixbuf] = None
    try:
        if os.path.isabs(name) and os.path.exists(name):
            pixbuf = GdkPixbuf.Pixbuf.new_from_file_at_size(name, size, size)
        else:
            theme = Gtk.IconTheme.get_default()
            if theme is not None and theme.has_icon(name):
                pixbuf = theme.load_icon(
                    name, size, Gtk.IconLookupFlags.FORCE_SIZE
                )
                if pixbuf is not None and (
                    pixbuf.get_width() != size or pixbuf.get_height() != size
                ):
                    pixbuf = pixbuf.scale_simple(
                        size, size, GdkPixbuf.InterpType.BILINEAR
                    )
    except Exception:
        pixbuf = None
    _ICON_PIXBUF_CACHE[key] = pixbuf
    return pixbuf


def make_icon_pixbuf(
    icon_names: List[str], size: int
) -> Optional[GdkPixbuf.Pixbuf]:
    for name in icon_names:
        pixbuf = load_icon_pixbuf(name, size)
        if pixbuf is not None:
            return pixbuf
    return None


def make_package_icon(
    pkg: Package,
    size: int = 48,
    store: Optional[Store] = None,
    source: Optional[str] = None,
) -> Gtk.Widget:
    """Return the real application icon from the active icon theme."""
    names: List[str] = []
    if store is not None:
        try:
            names = list(store.icon_names(pkg, source))
        except Exception:
            names = []
    if not names:
        if pkg.icon:
            names.append(pkg.icon)
        names.extend(GENERIC_PACKAGE_ICONS)
    pixbuf = make_icon_pixbuf(names, size)
    if pixbuf is not None:
        image = Gtk.Image.new_from_pixbuf(pixbuf)
        image.set_halign(Gtk.Align.CENTER)
        image.set_valign(Gtk.Align.START)
        return image
    image = Gtk.Image.new_from_icon_name(
        "package-x-generic", Gtk.IconSize.DIALOG
    )
    try:
        image.set_pixel_size(size)
    except Exception:
        pass
    image.set_halign(Gtk.Align.CENTER)
    image.set_valign(Gtk.Align.START)
    return image


def make_stars_row(pkg: Package) -> Gtk.Widget:
    row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=1)
    count = star_rating(pkg.rating)
    on_icon = pick_optional_icon_name(
        "starred-symbolic", "starred", "emblem-favorite-symbolic"
    )
    off_icon = pick_optional_icon_name("non-starred-symbolic", "non-starred")
    if on_icon and off_icon:
        for index in range(5):
            image = Gtk.Image.new_from_icon_name(
                on_icon if index < count else off_icon, Gtk.IconSize.MENU
            )
            image.get_style_context().add_class(
                "star-on" if index < count else "star-off"
            )
            image.set_valign(Gtk.Align.CENTER)
            row.pack_start(image, False, False, 0)
        if pkg.rating > 0 or pkg.votes > 0:
            row.set_tooltip_text(
                "Rated {:.1f} out of 5".format(pkg.rating)
            )
        else:
            row.set_tooltip_text("Not rated yet")
    else:
        stars = Gtk.Label()
        stars.set_markup(stars_markup(pkg.rating))
        stars.get_style_context().add_class("stars")
        row.pack_start(stars, False, False, 0)
    if pkg.rating > 0 or pkg.votes > 0:
        votes = Gtk.Label(label=format_votes(pkg.votes))
        votes.get_style_context().add_class("votes")
        row.pack_start(votes, False, False, 0)
    else:
        note = Gtk.Label(label="Not rated")
        note.get_style_context().add_class("votes")
        row.pack_start(note, False, False, 0)
    return row


class PackageCard(Gtk.Button):
    def __init__(
        self, window: "StoreWindow", pkg: Package, show_category: bool = True
    ):
        super().__init__()
        self.window = window
        self.pkg = pkg
        self.set_relief(Gtk.ReliefStyle.NONE)
        self.set_can_focus(True)
        self.get_style_context().add_class("pkg-card")
        tip = pkg.summary or pkg.name
        self.set_tooltip_text(tip + "\nClick to view details")
        try:
            self.get_accessible().set_name(
                "{} — {}".format(pkg.name, pkg.summary or pkg.category)
            )
        except Exception:
            pass
        self.set_can_focus(True)

        outer = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        outer.set_size_request(160, 82)
        display_name = window.store.display_name(pkg)
        icon = make_package_icon(pkg, 48, store=window.store)
        icon.set_valign(Gtk.Align.START)
        outer.pack_start(icon, False, False, 0)

        text = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=1)
        text.set_valign(Gtk.Align.START)
        name = Gtk.Label(label=display_name)
        name.set_xalign(0.0)
        name.set_ellipsize(Pango.EllipsizeMode.END)
        name.set_max_width_chars(18)
        name.set_line_wrap(False)
        name.get_style_context().add_class("pkg-name")
        text.pack_start(name, False, False, 0)

        if show_category or not pkg.category:
            category = pkg.category
            if not category:
                source = next(iter(pkg.sources), "")
                category = "{} package".format(SOURCE_SHORT.get(source, "System"))
            cat_label = Gtk.Label(label=category)
            cat_label.set_xalign(0.0)
            cat_label.set_ellipsize(Pango.EllipsizeMode.END)
            cat_label.set_max_width_chars(18)
            cat_label.set_line_wrap(False)
            cat_label.get_style_context().add_class("pkg-cat")
            text.pack_start(cat_label, False, False, 0)

        summary = pkg.summary or pkg.description
        if summary:
            desc = Gtk.Label(label=summary)
            desc.set_xalign(0.0)
            desc.set_ellipsize(Pango.EllipsizeMode.END)
            desc.set_max_width_chars(20)
            desc.set_line_wrap(False)
            desc.get_style_context().add_class("pkg-desc")
            text.pack_start(desc, False, False, 0)

        text.pack_start(make_stars_row(pkg), False, False, 0)

        price_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        installed = window.store.is_installed(pkg)
        if installed:
            badge = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=3)
            badge.get_style_context().add_class("pkg-installed")
            ok_icon = pick_optional_icon_name(
                "emblem-ok-symbolic", "object-select-symbolic", "dialog-apply"
            )
            if ok_icon:
                ok_image = Gtk.Image.new_from_icon_name(
                    ok_icon, Gtk.IconSize.MENU
                )
                badge.pack_start(ok_image, False, False, 0)
            badge_label = Gtk.Label(label="Installed")
            badge.pack_start(badge_label, False, False, 0)
            price_row.pack_start(badge, False, False, 0)
        if pkg.new:
            new_badge = Gtk.Label(label="New")
            new_badge.get_style_context().add_class("pkg-new")
            price_row.pack_start(new_badge, False, False, 0)
        if not installed:
            price = Gtk.Label(label=pkg.price or "Free")
            price.set_xalign(0.0)
            price.get_style_context().add_class("pkg-price")
            price_row.pack_start(price, False, False, 0)
        text.pack_start(price_row, False, False, 0)

        outer.pack_start(text, True, True, 0)
        self.add(outer)
        self.connect("clicked", self._on_clicked)

    def _on_clicked(self, *_args):
        self.window.show_details(self.pkg)


# ---------------------------------------------------------------------------
# Main window
# ---------------------------------------------------------------------------


class StoreWindow(Gtk.ApplicationWindow):
    def __init__(self, app: "UnityStoreApp"):
        super().__init__(application=app)
        self.app = app
        self.store: Store = app.store
        self.set_title("Unity Store")
        self.set_default_size(1000, 840)
        self.set_size_request(760, 600)
        pixbuf = load_pixbuf("unity-store.png", 64)
        if pixbuf is not None:
            self.set_icon(pixbuf)

        self.view: Tuple[str, Any] = ("all", None)
        self.back_stack: List[Tuple[str, Any]] = []
        self.forward_stack: List[Tuple[str, Any]] = []
        self._sidebar_guard = False
        self._setting_search = False
        self._search_timeout_id: Optional[int] = None
        self._search_pending_query: Optional[str] = None
        self._external_cache: Dict[str, List[Package]] = {}
        self._external_errors: Dict[str, List[Tuple[str, str]]] = {}
        self._busy_slug: Optional[str] = None
        self._detail_progress: str = ""
        self._detail_source: Dict[str, str] = {}
        self._detail_messages: Dict[str, Tuple[str, str]] = {}
        self._setting_detail_source = False
        self._setting_sort = False
        self._sort_mode = "popular"
        self._installed_rows: List[Package] = []
        self.menu_handle = None

        self._build_ui()
        self.connect("key-press-event", self._on_key_press)
        self._sync_chrome()
        self.render_current()

    # ------------------------------------------------------------------
    # Chrome: headerbar, toolbar, sidebar, statusbar
    # ------------------------------------------------------------------

    def _build_ui(self):
        header = Gtk.HeaderBar()
        header.set_show_close_button(True)
        header.set_title("Unity Store")
        header.set_subtitle("All Software")
        header.get_style_context().add_class("unity-headerbar")
        self.header = header
        title_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        title_box.set_valign(Gtk.Align.CENTER)
        logo = load_pixbuf("unity-store.png", 18)
        if logo is not None:
            title_box.pack_start(Gtk.Image.new_from_pixbuf(logo), False, False, 0)
        title = Gtk.Label(label="Unity Store")
        title.get_style_context().add_class("app-title")
        title_box.pack_start(title, False, False, 0)
        header.set_custom_title(title_box)
        self.menu_button = build_menu_button()
        self.menu_button.set_valign(Gtk.Align.CENTER)
        header.pack_end(self.menu_button)
        self.set_titlebar(header)

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.add(root)

        root.pack_start(self._build_toolbar(), False, False, 0)

        middle = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        middle.set_vexpand(True)
        root.pack_start(middle, True, True, 0)

        self.sidebar = self._build_sidebar()
        middle.pack_start(self.sidebar, False, False, 0)

        self.content_area = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.content_area.set_hexpand(True)
        self.content_area.set_vexpand(True)
        middle.pack_start(self.content_area, True, True, 0)

        root.pack_start(self._build_statusbar(), False, False, 0)

    def _tool_button(self, icon_names, label: str, callback, width: int = 104):
        if isinstance(icon_names, str):
            icon_names = (icon_names,)
        button = Gtk.Button()
        button.set_relief(Gtk.ReliefStyle.NONE)
        button.get_style_context().add_class("tool-button")
        button.set_size_request(width, 52)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        box.set_valign(Gtk.Align.CENTER)
        image = make_icon_image(*icon_names)
        image.set_halign(Gtk.Align.CENTER)
        image.get_style_context().add_class("tool-icon")
        box.pack_start(image, False, False, 0)
        text = Gtk.Label(label=label)
        text.set_halign(Gtk.Align.CENTER)
        text.get_style_context().add_class("tool-label")
        box.pack_start(text, False, False, 0)
        button.add(box)
        button.set_tooltip_text(label)
        button.connect("clicked", lambda *_args: callback())
        return button

    def _nav_button(self, icon_names, tooltip: str, callback):
        if isinstance(icon_names, str):
            icon_names = (icon_names,)
        button = Gtk.Button()
        button.set_relief(Gtk.ReliefStyle.NONE)
        button.get_style_context().add_class("nav-button")
        button.set_image(make_icon_image(*icon_names))
        button.set_tooltip_text(tooltip)
        button.set_valign(Gtk.Align.CENTER)
        button.set_size_request(40, 40)
        button.connect("clicked", lambda *_args: callback())
        return button

    def _toolbar_separator(self):
        sep = Gtk.Separator(orientation=Gtk.Orientation.VERTICAL)
        sep.get_style_context().add_class("toolbar-sep")
        sep.set_margin_top(6)
        sep.set_margin_bottom(6)
        sep.set_margin_start(4)
        sep.set_margin_end(4)
        return sep

    def _build_toolbar(self):
        toolbar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=2)
        toolbar.get_style_context().add_class("toolbar")
        toolbar.set_size_request(-1, 60)

        self.btn_back = self._nav_button(
            ("go-previous-symbolic", "go-previous", "pan-start-symbolic"),
            "Back (Alt+Left)",
            self.go_back,
        )
        self.btn_forward = self._nav_button(
            ("go-next-symbolic", "go-forward-symbolic", "go-forward",
             "pan-end-symbolic"),
            "Forward (Alt+Right)",
            self.go_forward,
        )
        toolbar.pack_start(self.btn_back, False, False, 0)
        toolbar.pack_start(self.btn_forward, False, False, 0)
        toolbar.pack_start(self._toolbar_separator(), False, False, 0)

        self.btn_all = self._tool_button(
            ("system-software-install-symbolic", "system-software-install",
             "applications-system-symbolic", "applications-other",
             "view-grid-symbolic"),
            "All Software",
            lambda: self.navigate(("all", None)),
        )
        toolbar.pack_start(self.btn_all, False, False, 0)
        toolbar.pack_start(self._toolbar_separator(), False, False, 0)

        self.btn_installed = self._tool_button(
            ("computer-symbolic", "computer", "drive-harddisk-symbolic",
             "system-run-symbolic"),
            "Installed",
            lambda: self.navigate(("installed", None)),
        )
        toolbar.pack_start(self.btn_installed, False, False, 0)
        toolbar.pack_start(self._toolbar_separator(), False, False, 0)

        self.btn_history = self._tool_button(
            ("document-open-recent-symbolic", "document-open-recent",
             "view-history-symbolic", "folder-recent-symbolic"),
            "History",
            lambda: self.navigate(("history", None)),
        )
        toolbar.pack_start(self.btn_history, False, False, 0)

        toolbar.pack_start(
            Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL), True, True, 0
        )

        self.search_entry = Gtk.SearchEntry()
        self.search_entry.set_placeholder_text("Search")
        self.search_entry.set_width_chars(24)
        self.search_entry.set_valign(Gtk.Align.CENTER)
        self.search_entry.get_style_context().add_class("toolbar-search")
        self.search_entry.set_margin_end(8)
        self.search_entry.connect("changed", self._on_search_changed)
        self.search_entry.connect("activate", self._on_search_activate)
        toolbar.pack_end(self.search_entry, False, False, 0)
        return toolbar

    def _build_sidebar(self):
        sidebar = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        sidebar.get_style_context().add_class("sidebar")
        sidebar.set_size_request(188, -1)

        scrolled = Gtk.ScrolledWindow()
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scrolled.set_vexpand(True)
        scrolled.set_shadow_type(Gtk.ShadowType.NONE)

        self.category_list = Gtk.ListBox()
        self.category_list.set_selection_mode(Gtk.SelectionMode.SINGLE)
        self.category_list.get_style_context().add_class("sidebar-list")
        self._category_rows: Dict[str, Gtk.ListBoxRow] = {}
        for category in CATEGORIES:
            row = Gtk.ListBoxRow()
            box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
            box.set_margin_start(10)
            box.set_margin_end(8)
            box.set_margin_top(4)
            box.set_margin_bottom(4)
            icon_name = pick_optional_icon_name(
                *CATEGORY_ICONS.get(category, ("applications-other",))
            )
            if icon_name:
                image = Gtk.Image.new_from_icon_name(
                    icon_name, Gtk.IconSize.MENU
                )
                image.get_style_context().add_class("sidebar-icon")
                image.set_valign(Gtk.Align.CENTER)
                box.pack_start(image, False, False, 0)
            label = Gtk.Label(label=category)
            label.set_xalign(0.0)
            label.set_valign(Gtk.Align.CENTER)
            label.get_style_context().add_class("sidebar-item")
            box.pack_start(label, True, True, 0)
            count = len(self.store.in_category(category))
            if count:
                count_label = Gtk.Label(label=str(count))
                count_label.set_valign(Gtk.Align.CENTER)
                count_label.get_style_context().add_class("sidebar-count")
                box.pack_end(count_label, False, False, 0)
            row.add(box)
            row.category = category
            self.category_list.add(row)
            self._category_rows[category] = row
        self.category_list.connect("row-selected", self._on_category_selected)
        scrolled.add(self.category_list)
        sidebar.pack_start(scrolled, True, True, 0)
        return sidebar

    def _build_statusbar(self):
        bar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        bar.get_style_context().add_class("statusbar")
        self.status_count = Gtk.Label(label="0 items")
        self.status_count.set_hexpand(True)
        self.status_count.set_halign(Gtk.Align.CENTER)
        self.status_count.get_style_context().add_class("status-count")
        bar.pack_start(self.status_count, True, True, 0)
        self.status_sources = Gtk.Label(label=self.store.source_summary())
        self.status_sources.set_halign(Gtk.Align.END)
        self.status_sources.get_style_context().add_class("status-sources")
        bar.pack_end(self.status_sources, False, False, 0)
        return bar

    # ------------------------------------------------------------------
    # Global menu
    # ------------------------------------------------------------------

    def setup_global_menu(self):
        if self.app.force_menu_button:
            self.menu_button.set_visible(True)
            return
        self.menu_handle = install_global_menu(
            self.app,
            self,
            MENU_SPEC,
            on_action=self.app.dispatch_global_action,
        )
        active = bool(self.menu_handle.info.get("active"))
        self.menu_button.set_visible(not active)

    def _on_destroy(self, *_args):
        if self.menu_handle is not None:
            self.menu_handle.unregister()
            self.menu_handle = None

    # ------------------------------------------------------------------
    # Navigation
    # ------------------------------------------------------------------

    def navigate(self, view: Tuple[str, Any], push: bool = True):
        if push and view != self.view:
            self.back_stack.append(self.view)
            self.forward_stack.clear()
        self.view = view
        self._enter_view()

    def _enter_view(self):
        self._sync_search_entry()
        self._sync_chrome()
        self.render_current()

    def go_back(self):
        if not self.back_stack:
            return
        self.forward_stack.append(self.view)
        self.view = self.back_stack.pop()
        self._enter_view()

    def go_forward(self):
        if not self.forward_stack:
            return
        self.back_stack.append(self.view)
        self.view = self.forward_stack.pop()
        self._enter_view()

    def focus_search(self):
        self.search_entry.grab_focus()

    def _on_key_press(self, _widget, event):
        try:
            if event.keyval == Gdk.KEY_Escape:
                if self.view[0] == "search":
                    self._setting_search = True
                    try:
                        self.search_entry.set_text("")
                    finally:
                        self._setting_search = False
                    self._search_now("")
                    return True
                if self.back_stack:
                    self.go_back()
                    return True
        except Exception:
            pass
        return False

    def toggle_sidebar(self):
        self.sidebar.set_visible(not self.sidebar.get_visible())

    def _sync_chrome(self):
        mode = self.view[0]
        subtitle = {
            "all": "All Software",
            "section": str(self.view[1]).replace("-", " ").title()
            if mode == "section" else "",
            "category": str(self.view[1]) if mode == "category" else "",
            "search": "Search: {}".format(self.view[1])
            if mode == "search" else "",
            "installed": "Installed Software",
            "history": "History",
            "details": self.view[1].name if mode == "details" else "",
        }.get(mode, "All Software")
        try:
            self.header.set_subtitle(subtitle)
        except Exception:
            pass
        all_active = mode in ("all", "section", "category", "search", "details")
        for button, active in (
            (self.btn_all, all_active),
            (self.btn_installed, mode == "installed"),
            (self.btn_history, mode == "history"),
        ):
            ctx = button.get_style_context()
            if active:
                ctx.add_class("active")
            else:
                ctx.remove_class("active")
        self.btn_back.set_sensitive(bool(self.back_stack))
        self.btn_forward.set_sensitive(bool(self.forward_stack))

        self._sidebar_guard = True
        try:
            if mode == "category":
                row = self._category_rows.get(self.view[1])
                if row is not None:
                    self.category_list.select_row(row)
                else:
                    self.category_list.unselect_all()
            else:
                self.category_list.unselect_all()
        finally:
            self._sidebar_guard = False

    def _sync_search_entry(self):
        desired = self.view[1] if self.view[0] == "search" else ""
        if self._search_timeout_id is not None:
            try:
                GLib.source_remove(self._search_timeout_id)
            except Exception:
                pass
            self._search_timeout_id = None
        if self.search_entry.get_text() != desired:
            self._setting_search = True
            try:
                self.search_entry.set_text(desired or "")
            finally:
                self._setting_search = False

    def _on_category_selected(self, _listbox, row):
        if self._sidebar_guard or row is None:
            return
        self.navigate(("category", row.category))

    # ------------------------------------------------------------------
    # Search
    # ------------------------------------------------------------------

    def _on_search_changed(self, _entry):
        if self._setting_search:
            return
        if self._search_timeout_id is not None:
            try:
                GLib.source_remove(self._search_timeout_id)
            except Exception:
                pass
        self._search_timeout_id = GLib.timeout_add(250, self._search_debounced)

    def _on_search_activate(self, _entry):
        if self._search_timeout_id is not None:
            try:
                GLib.source_remove(self._search_timeout_id)
            except Exception:
                pass
            self._search_timeout_id = None
        self._search_now(self.search_entry.get_text())

    def _search_debounced(self):
        self._search_timeout_id = None
        self._search_now(self.search_entry.get_text())
        return False

    def _search_now(self, raw_query: str):
        query = (raw_query or "").strip()
        if query:
            if self.view[0] == "search":
                if self.view[1] != query:
                    self.view = ("search", query)
                    self._sync_chrome()
                    self.render_current()
            else:
                self.navigate(("search", query), push=True)
        elif self.view[0] == "search":
            self.navigate(("all", None), push=False)

    def _start_external_search(self, query: str):
        self._search_pending_query = query

        def work():
            return self.store.search_external(query)

        self._run_async(work, lambda result, error: self._finish_external_search(query, result, error))

    def _finish_external_search(self, query, result, error):
        if error is not None:
            self._external_cache.setdefault(query, [])
            self._external_errors[query] = [("backend", str(error))]
        else:
            results, errors = result
            self._external_cache[query] = results
            self._external_errors[query] = errors
        if self._search_pending_query == query:
            self._search_pending_query = None
        if self.view[0] == "search" and self.view[1] == query:
            self.render_current()

    # ------------------------------------------------------------------
    # Rendering: shared helpers
    # ------------------------------------------------------------------

    def _clear_content(self):
        for child in list(self.content_area.get_children()):
            self.content_area.remove(child)

    def _scrolled(self, child: Gtk.Widget) -> Gtk.ScrolledWindow:
        scrolled = Gtk.ScrolledWindow()
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scrolled.set_shadow_type(Gtk.ShadowType.NONE)
        scrolled.set_hexpand(True)
        scrolled.set_vexpand(True)
        scrolled.add(child)
        return scrolled

    def _view_box(self, spacing: int = 8):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=spacing)
        box.set_margin_start(8)
        box.set_margin_end(8)
        box.set_margin_top(8)
        box.set_margin_bottom(10)
        return box

    def _make_banner(self):
        banner = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        banner.get_style_context().add_class("hero-banner")
        banner.set_size_request(-1, 46)
        title = Gtk.Label(label="A MAJORITY FOR YOU")
        title.set_halign(Gtk.Align.CENTER)
        title.set_valign(Gtk.Align.CENTER)
        title.get_style_context().add_class("hero-title")
        banner.pack_start(title, True, True, 0)
        count = len(self.store.catalog)
        if count:
            sources = " · ".join(
                SOURCE_SHORT.get(s, s) for s in self.store.available_sources
            )
            subtitle = "Software for everyone · {} app{} · {}".format(
                count, "" if count == 1 else "s", sources
            )
        else:
            subtitle = (
                "Software for everyone · the classic software center feeling"
            )
        sub = Gtk.Label(label=subtitle)
        sub.set_halign(Gtk.Align.CENTER)
        sub.set_valign(Gtk.Align.START)
        sub.get_style_context().add_class("hero-sub")
        banner.pack_start(sub, False, False, 0)
        return banner

    def _sort_packages(self, items: List[Package]) -> List[Package]:
        if self._sort_mode == "name":
            return sorted(items, key=lambda p: (p.name.lower(), p.slug))
        if self._sort_mode == "rating":
            return sorted(
                items, key=lambda p: (-p.rating, -p.votes, p.name.lower())
            )
        return sorted(
            items, key=lambda p: (-p.votes, -p.rating, p.name.lower())
        )

    def _sort_combo(self) -> Gtk.ComboBoxText:
        combo = Gtk.ComboBoxText()
        self._setting_sort = True
        try:
            for key, label in (
                ("popular", "Most popular"),
                ("rating", "Top rated"),
                ("name", "Name A–Z"),
            ):
                combo.append(key, label)
            combo.set_active_id(self._sort_mode)
        finally:
            self._setting_sort = False
        combo.set_tooltip_text("Sort this list")
        combo.set_valign(Gtk.Align.CENTER)
        combo.get_style_context().add_class("sort-combo")
        combo.connect("changed", self._on_sort_changed)
        return combo

    def _on_sort_changed(self, combo):
        if self._setting_sort:
            return
        mode = combo.get_active_id()
        if mode and mode != self._sort_mode:
            self._sort_mode = mode
            self.render_current()

    def _section_header(
        self,
        title: str,
        more_view: Optional[Tuple[str, Any]] = None,
        count: Optional[int] = None,
        total: Optional[int] = None,
        sortable: bool = False,
    ):
        header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        header.get_style_context().add_class("section-header")
        header.set_margin_start(10)
        header.set_margin_end(6)
        header.set_margin_top(5)
        header.set_margin_bottom(5)
        label = Gtk.Label(label=title)
        label.set_xalign(0.0)
        label.get_style_context().add_class("section-title")
        header.pack_start(label, True, True, 0)
        shown = total if total is not None else count
        if shown:
            count_label = Gtk.Label(
                label="{} app{}".format(shown, "" if shown == 1 else "s")
            )
            count_label.set_valign(Gtk.Align.CENTER)
            count_label.get_style_context().add_class("section-count")
            header.pack_end(count_label, False, False, 0)
        if sortable:
            header.pack_end(self._sort_combo(), False, False, 0)
        if more_view is not None:
            more = Gtk.Button(label="More")
            more.set_relief(Gtk.ReliefStyle.NONE)
            more.get_style_context().add_class("link-button")
            more.set_valign(Gtk.Align.CENTER)
            more.set_tooltip_text("Show all " + title)
            more.connect(
                "clicked",
                lambda *_args: self.navigate(more_view),
            )
            header.pack_end(more, False, False, 0)
        return header

    def _section_panel(
        self,
        title: str,
        items: List[Package],
        more_view: Optional[Tuple[str, Any]] = None,
        columns: int = 4,
        empty_text: str = "No packages to show here.",
        show_categories: bool = True,
        total: Optional[int] = None,
        sortable: bool = False,
    ):
        panel = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        panel.get_style_context().add_class("section-panel")
        panel.pack_start(
            self._section_header(
                title,
                more_view,
                count=len(items) if items else None,
                total=total,
                sortable=sortable,
            ),
            False, False, 0,
        )
        body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        body.set_margin_start(8)
        body.set_margin_end(8)
        body.set_margin_top(4)
        body.set_margin_bottom(8)
        if not items:
            empty = Gtk.Label(label=empty_text)
            empty.set_xalign(0.0)
            empty.set_margin_start(4)
            empty.get_style_context().add_class("empty-inline")
            body.pack_start(empty, False, False, 0)
        else:
            grid = Gtk.Grid()
            grid.set_column_homogeneous(True)
            grid.set_column_spacing(2)
            grid.set_row_spacing(2)
            for index, pkg in enumerate(items):
                card = PackageCard(
                    self, pkg, show_category=show_categories
                )
                card.set_hexpand(True)
                grid.attach(card, index % columns, index // columns, 1, 1)
            body.pack_start(grid, False, False, 0)
        panel.pack_start(body, False, False, 0)
        return panel

    def _make_recommendations_panel(self):
        panel = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        panel.get_style_context().add_class("section-panel")
        enabled_now = self.store.state.recommendations_enabled
        rec_total = len(self.store.recommended()) if enabled_now else 0
        panel.pack_start(
            self._section_header(
                "Recommended For You",
                more_view=("section", "recommended")
                if rec_total
                else None,
                total=rec_total or None,
            ),
            False, False, 0,
        )
        body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        body.set_margin_start(12)
        body.set_margin_end(12)
        body.set_margin_top(9)
        body.set_margin_bottom(10)
        enabled = self.store.state.recommendations_enabled
        button = Gtk.Button(
            label="Turn Off Recommendations" if enabled else "Turn On Recommendations"
        )
        button.set_relief(Gtk.ReliefStyle.NONE)
        button.set_halign(Gtk.Align.START)
        button.get_style_context().add_class("rec-button")
        button.connect("clicked", lambda *_args: self.toggle_recommendations())
        body.pack_start(button, False, False, 0)
        if enabled:
            note_text = (
                "Recommendations are on. Unity Store shows a few popular picks "
                "from the package sources available on this computer."
            )
        else:
            note_text = (
                "To make recommendations, Unity Store will occasionally pick "
                "popular software from the package sources available on this "
                "computer."
            )
        note = Gtk.Label(label=note_text)
        note.set_xalign(0.0)
        note.set_line_wrap(True)
        note.set_max_width_chars(95)
        note.get_style_context().add_class("rec-note")
        body.pack_start(note, False, False, 0)
        if enabled:
            picks = self.store.recommended()[:8]
            if picks:
                grid = Gtk.Grid()
                grid.set_column_homogeneous(True)
                grid.set_column_spacing(2)
                grid.set_row_spacing(2)
                for index, pkg in enumerate(picks):
                    card = PackageCard(self, pkg)
                    card.set_hexpand(True)
                    grid.attach(card, index % 4, index // 4, 1, 1)
                body.pack_start(grid, False, False, 0)
            else:
                empty = Gtk.Label(label="No recommendations are available yet.")
                empty.set_xalign(0.0)
                empty.get_style_context().add_class("empty-inline")
                body.pack_start(empty, False, False, 0)
        panel.pack_start(body, False, False, 0)
        return panel

    def toggle_recommendations(self):
        enabled = self.store.state.recommendations_enabled
        self.store.state.set_recommendations_enabled(not enabled)
        self.render_current()

    def _set_count(self, count: int):
        self.status_count.set_text(
            "1 item" if count == 1 else "{} items".format(count)
        )

    def render_current(self):
        mode = self.view[0]
        if mode == "all":
            self.render_all()
        elif mode == "section":
            self.render_section(self.view[1])
        elif mode == "category":
            self.render_category(self.view[1])
        elif mode == "search":
            self.render_search(self.view[1])
        elif mode == "installed":
            self.render_installed()
        elif mode == "history":
            self.render_history()
        elif mode == "details":
            self.render_details(self.view[1])
        else:
            self.render_all()

    # ------------------------------------------------------------------
    # Rendering: catalog views
    # ------------------------------------------------------------------

    def _empty_sources_panel(self):
        panel = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        panel.get_style_context().add_class("section-panel")
        panel.set_margin_start(12)
        panel.set_margin_end(12)
        panel.set_margin_top(10)
        panel.pack_start(self._section_header("No package sources found"), False, False, 0)
        label = Gtk.Label(
            label=(
                "Unity Store could not find a package tool on this system.\n\n"
                "Install one of these to fill the store with software:\n"
                "• APT (Debian/Ubuntu)\n"
                "• Pacman (Arch)\n"
                "• DNF or Zypper (Fedora/RHEL/openSUSE)\n"
                "• Portage (Gentoo)\n"
                "• Flatpak or Snap\n\n"
                "The window still opens so the interface works on any GTK desktop."
            )
        )
        label.set_xalign(0.0)
        label.set_line_wrap(True)
        label.set_max_width_chars(80)
        label.set_margin_start(12)
        label.set_margin_end(12)
        label.set_margin_bottom(14)
        label.set_margin_top(8)
        label.get_style_context().add_class("empty-label")
        panel.pack_start(label, False, False, 0)
        return panel

    def render_all(self):
        self._clear_content()
        box = self._view_box()
        box.pack_start(self._make_banner(), False, False, 0)
        if not self.store.catalog:
            panel = self._empty_sources_panel()
            panel.set_margin_start(0)
            panel.set_margin_end(0)
            box.pack_start(panel, False, False, 0)
            self._set_count(0)
        else:
            whats_new_all = self.store.whats_new()
            whats_new = whats_new_all[:12]
            box.pack_start(
                self._section_panel(
                    "What's New",
                    whats_new,
                    more_view=("section", "whats-new"),
                    total=len(whats_new_all),
                ),
                False, False, 0,
            )
            box.pack_start(self._make_recommendations_panel(), False, False, 0)
            top = self.store.top_rated()[:12]
            box.pack_start(
                self._section_panel(
                    "Top Rated",
                    top,
                    more_view=("section", "top-rated"),
                    total=len(self.store.catalog),
                ),
                False, False, 0,
            )
            self._set_count(len(self.store.catalog))
        self.content_area.pack_start(self._scrolled(box), True, True, 0)
        self.content_area.show_all()

    def render_section(self, section: str):
        self._clear_content()
        box = self._view_box()
        if section == "whats-new":
            title = "What's New"
            items = self.store.whats_new()
        elif section == "top-rated":
            title = "Top Rated"
            items = self.store.top_rated()
        elif section == "recommended":
            title = "Recommended For You"
            items = self.store.recommended()
        else:
            title = "All Software"
            items = self.store.catalog
        if section != "top-rated":
            items = self._sort_packages(items)
        box.pack_start(
            self._section_panel(
                title,
                items,
                empty_text="Nothing here yet.",
                sortable=True,
            ),
            False, False, 0,
        )
        self._set_count(len(items))
        self.content_area.pack_start(self._scrolled(box), True, True, 0)
        self.content_area.show_all()

    def render_category(self, category: str):
        self._clear_content()
        box = self._view_box()
        items = self._sort_packages(self.store.in_category(category))
        box.pack_start(
            self._section_panel(
                category,
                items,
                empty_text=(
                    "No packages in this category are available from your "
                    "current sources."
                ),
                show_categories=False,
                sortable=True,
            ),
            False, False, 0,
        )
        self._set_count(len(items))
        self.content_area.pack_start(self._scrolled(box), True, True, 0)
        self.content_area.show_all()

    # ------------------------------------------------------------------
    # Rendering: search
    # ------------------------------------------------------------------

    def render_search(self, query: str):
        self._clear_content()
        box = self._view_box()
        local = self.store.search_local(query)
        cached = self._external_cache.get(query)
        pending = self._search_pending_query == query
        if cached is None and not pending and len(query.strip()) >= 2:
            self._start_external_search(query)
            pending = True
        merged: List[Package] = []
        seen = set()
        for pkg in local + (cached or []):
            if pkg.slug in seen:
                continue
            seen.add(pkg.slug)
            merged.append(pkg)
        header_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        title = Gtk.Label(label="Results for “{}”".format(query))
        title.set_xalign(0.0)
        title.get_style_context().add_class("results-title")
        header_row.pack_start(title, True, True, 0)
        if pending:
            spinner = Gtk.Spinner()
            spinner.start()
            spinner.set_valign(Gtk.Align.CENTER)
            header_row.pack_start(spinner, False, False, 0)
            searching = Gtk.Label(label="Searching package sources…")
            searching.get_style_context().add_class("searching-label")
            header_row.pack_start(searching, False, False, 0)
        box.pack_start(header_row, False, False, 0)
        errors = self._external_errors.get(query) or []
        if errors and not pending:
            failed = sorted(
                SOURCE_SHORT.get(src, src) for src, _msg in errors if src
            )
            if failed:
                warn_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
                warn_icon_name = pick_optional_icon_name(
                    "dialog-warning-symbolic", "dialog-warning"
                )
                if warn_icon_name:
                    warn_icon = Gtk.Image.new_from_icon_name(
                        warn_icon_name, Gtk.IconSize.MENU
                    )
                    warn_icon.get_style_context().add_class("search-warning")
                    warn_row.pack_start(warn_icon, False, False, 0)
                warn_label = Gtk.Label(
                    label="No answer from: {}".format(", ".join(failed))
                )
                warn_label.set_xalign(0.0)
                warn_label.get_style_context().add_class("searching-label")
                warn_row.pack_start(warn_label, False, False, 0)
                box.pack_start(warn_row, False, False, 0)
        if merged:
            box.pack_start(
                self._section_panel("Search results", merged),
                False, False, 0,
            )
        elif pending:
            note = Gtk.Label(label="Looking through your package sources…")
            note.get_style_context().add_class("empty-label")
            box.pack_start(note, False, False, 0)
        else:
            empty_panel = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
            empty_panel.get_style_context().add_class("section-panel")
            note = Gtk.Label(
                label=(
                    "No software matched “{}”.\nTry a shorter name or another "
                    "keyword.".format(query)
                )
            )
            note.set_line_wrap(True)
            note.set_max_width_chars(70)
            note.set_justify(Gtk.Justification.CENTER)
            note.set_margin_top(28)
            note.set_margin_bottom(28)
            note.get_style_context().add_class("empty-label")
            empty_panel.pack_start(note, True, True, 0)
            box.pack_start(empty_panel, False, False, 0)
        self._set_count(len(merged))
        self.content_area.pack_start(self._scrolled(box), True, True, 0)
        self.content_area.show_all()

    # ------------------------------------------------------------------
    # Rendering: installed and history
    # ------------------------------------------------------------------

    def render_installed(self):
        self._clear_content()
        view = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)

        header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        header.set_margin_start(12)
        header.set_margin_end(12)
        header.set_margin_top(8)
        header.set_margin_bottom(6)
        title = Gtk.Label(label="Installed Software")
        title.set_xalign(0.0)
        title.get_style_context().add_class("section-title")
        header.pack_start(title, False, False, 0)
        count_label = Gtk.Label(
            label="{} packages".format(self.store.installed_count())
        )
        count_label.get_style_context().add_class("meta-label")
        header.pack_start(count_label, False, False, 0)
        header.pack_start(
            Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL), True, True, 0
        )
        refresh = Gtk.Button(label="Refresh")
        refresh.set_relief(Gtk.ReliefStyle.NONE)
        refresh.get_style_context().add_class("link-button")
        refresh.connect("clicked", lambda *_args: self.refresh_all())
        header.pack_end(refresh, False, False, 0)
        view.pack_start(header, False, False, 0)

        panel = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        panel.get_style_context().add_class("section-panel")
        panel.set_margin_start(10)
        panel.set_margin_end(10)
        panel.set_margin_bottom(10)

        filter_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        filter_row.set_margin_start(10)
        filter_row.set_margin_end(10)
        filter_row.set_margin_bottom(6)
        filter_icon = pick_optional_icon_name(
            "edit-find-symbolic", "system-search-symbolic", "edit-find"
        )
        if filter_icon:
            image = Gtk.Image.new_from_icon_name(filter_icon, Gtk.IconSize.MENU)
            image.set_valign(Gtk.Align.CENTER)
            filter_row.pack_start(image, False, False, 0)
        self.installed_filter = Gtk.SearchEntry()
        self.installed_filter.set_placeholder_text("Filter installed packages")
        self.installed_filter.set_hexpand(True)
        self.installed_filter.connect("changed", self._on_installed_filter_changed)
        filter_row.pack_start(self.installed_filter, True, True, 0)
        view.pack_start(filter_row, False, False, 0)

        model = Gtk.ListStore(GdkPixbuf.Pixbuf, str, str, str, str, str)
        self._installed_rows = []
        rows: List[Tuple[str, GdkPixbuf.Pixbuf, str, str, str, str, Package]] = []
        for source in self.store.available_sources:
            for record in self.store.installed_records.get(source, []):
                pkg = self.store.find_catalog_package(
                    "", source, record.package_id
                )
                if pkg is None:
                    pkg = Package(
                        slug="installed:{}:{}".format(
                            source, record.package_id.lower()
                        ),
                        name=record.display_name(),
                        category="",
                        summary=record.summary or "Installed package",
                        description=record.summary
                        or "This package is installed on your system.",
                        glyph=(record.display_name()[:1] or "?").upper(),
                        sources={source: record.package_id},
                        external=True,
                    )
                display_name = self.store.display_name(pkg, source)
                summary = record.summary or self.store.display_comment(pkg, source)
                pixbuf = make_icon_pixbuf(
                    self.store.icon_names(pkg, source), 24
                )
                rows.append(
                    (
                        display_name.lower(),
                        pixbuf,
                        display_name,
                        record.version or pkg.version or "",
                        SOURCE_SHORT.get(source, source),
                        summary,
                        pkg,
                    )
                )
        rows.sort(key=lambda item: (item[0], item[4]))
        for _sort, pixbuf, name, version, source_label, summary, pkg in rows:
            model.append([pixbuf, name, version, source_label, summary or "", name])
            self._installed_rows.append(pkg)

        def visible(model_row, treeiter, _data):
            entry = getattr(self, "installed_filter", None)
            query = (entry.get_text() or "").strip().lower() if entry else ""
            if not query:
                return True
            parts = []
            for col in (1, 2, 3, 4):
                value = model_row.get_value(treeiter, col)
                parts.append(str(value or ""))
            text = " ".join(parts).lower()
            return all(term in text for term in query.split())

        filtered = model.filter_new()
        filtered.set_visible_func(visible)
        self._installed_filter_model = filtered
        self._installed_total = len(rows)

        tree = Gtk.TreeView(model=filtered)
        tree.set_headers_visible(True)
        tree.set_enable_search(True)
        tree.set_search_column(1)
        tree.get_style_context().add_class("installed-tree")
        tree.set_activate_on_single_click(False)

        icon_renderer = Gtk.CellRendererPixbuf()
        icon_column = Gtk.TreeViewColumn("", icon_renderer, pixbuf=0)
        icon_column.set_resizable(False)
        icon_column.set_min_width(28)
        tree.append_column(icon_column)

        def add_column(title, index, expand=False, width=-1):
            renderer = Gtk.CellRendererText()
            renderer.set_property("ellipsize", Pango.EllipsizeMode.END)
            column = Gtk.TreeViewColumn(title, renderer, text=index)
            column.set_resizable(True)
            if expand:
                column.set_expand(True)
            if width > 0:
                column.set_min_width(width)
            tree.append_column(column)

        add_column("Name", 1, expand=True, width=190)
        add_column("Version", 2, width=130)
        add_column("Source", 3, width=90)
        add_column("Summary", 4, expand=True, width=240)
        tree.connect("row-activated", self._on_installed_row_activated)

        scrolled = Gtk.ScrolledWindow()
        scrolled.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)
        scrolled.set_shadow_type(Gtk.ShadowType.NONE)
        scrolled.set_vexpand(True)
        scrolled.add(tree)
        panel.pack_start(scrolled, True, True, 0)

        if not rows:
            empty = Gtk.Label(
                label=(
                    "No installed packages were found from your available "
                    "sources."
                )
            )
            empty.set_margin_top(24)
            empty.set_margin_bottom(24)
            empty.get_style_context().add_class("empty-label")
            panel.pack_start(empty, False, False, 0)

        view.pack_start(panel, True, True, 0)
        self._set_count(self.store.installed_count())
        self.content_area.pack_start(view, True, True, 0)
        self.content_area.show_all()

    def _on_installed_filter_changed(self, _entry):
        filtered = getattr(self, "_installed_filter_model", None)
        if filtered is None:
            return
        filtered.refilter()
        total = getattr(self, "_installed_total", 0)
        try:
            shown = filtered.iter_n_children(None)
        except Exception:
            shown = total
        if shown == total:
            self._set_count(total)
        else:
            self.status_count.set_text(
                "{} of {} items".format(shown, total)
            )

    def _on_installed_row_activated(self, _tree, path, _column):
        filtered = getattr(self, "_installed_filter_model", None)
        if filtered is not None:
            try:
                child = filtered.convert_path_to_child_path(path)
                if child is not None:
                    path = child
            except Exception:
                pass
        indexes = path.get_indices()
        if not indexes:
            return
        index = indexes[0]
        if 0 <= index < len(self._installed_rows):
            self.show_details(self._installed_rows[index])

    def render_history(self):
        self._clear_content()
        view = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        header.set_margin_start(12)
        header.set_margin_end(12)
        header.set_margin_top(8)
        header.set_margin_bottom(6)
        title = Gtk.Label(label="History")
        title.set_xalign(0.0)
        title.get_style_context().add_class("section-title")
        header.pack_start(title, False, False, 0)
        entries = self.store.state.history()
        count = Gtk.Label(
            label="{} {}".format(
                len(entries), "entry" if len(entries) == 1 else "entries"
            )
        )
        count.get_style_context().add_class("meta-label")
        header.pack_start(count, False, False, 0)
        view.pack_start(header, False, False, 0)

        panel = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        panel.get_style_context().add_class("section-panel")
        panel.set_margin_start(10)
        panel.set_margin_end(10)
        panel.set_margin_bottom(10)

        model = Gtk.ListStore(str, str, str, str, str, str, str)
        action_labels = {
            "install": "Installed",
            "remove": "Removed",
            "install-file": "Installed file",
        }
        ok_icon = pick_optional_icon_name(
            "emblem-ok-symbolic", "object-select-symbolic", "dialog-apply"
        ) or ""
        error_icon = pick_optional_icon_name(
            "dialog-error-symbolic", "dialog-error"
        ) or ""
        for entry in entries:
            when = str(entry.get("time", "")).replace("T", " ")[:16]
            action = action_labels.get(entry.get("action", ""), entry.get("action", ""))
            ok = entry.get("status") == "ok"
            status = "OK" if ok else "Failed"
            source = SOURCE_SHORT.get(entry.get("source", ""), entry.get("source", ""))
            model.append(
                [
                    when,
                    action,
                    str(entry.get("name", "")),
                    source,
                    status,
                    str(entry.get("detail", "")),
                    ok_icon if ok else error_icon,
                ]
            )
        tree = Gtk.TreeView(model=model)
        tree.set_headers_visible(True)
        tree.set_activate_on_single_click(False)
        tree.get_style_context().add_class("installed-tree")

        def add_column(title, index, expand=False, width=-1):
            renderer = Gtk.CellRendererText()
            renderer.set_property("ellipsize", Pango.EllipsizeMode.END)
            column = Gtk.TreeViewColumn(title, renderer, text=index)
            column.set_resizable(True)
            if expand:
                column.set_expand(True)
            if width > 0:
                column.set_min_width(width)
            tree.append_column(column)

        add_column("When", 0, width=132)
        add_column("Action", 1, width=100)
        add_column("Package", 2, expand=True, width=170)
        add_column("Source", 3, width=80)
        status_icon_renderer = Gtk.CellRendererPixbuf()
        status_icon_column = Gtk.TreeViewColumn(
            "", status_icon_renderer, icon_name=6
        )
        status_icon_column.set_min_width(24)
        tree.append_column(status_icon_column)
        add_column("Status", 4, width=66)
        add_column("Details", 5, expand=True, width=180)

        scrolled = Gtk.ScrolledWindow()
        scrolled.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)
        scrolled.set_shadow_type(Gtk.ShadowType.NONE)
        scrolled.set_vexpand(True)
        scrolled.add(tree)
        panel.pack_start(scrolled, True, True, 0)
        if not entries:
            empty = Gtk.Label(label="No installs or removals yet.")
            empty.set_margin_top(24)
            empty.set_margin_bottom(24)
            empty.get_style_context().add_class("empty-label")
            panel.pack_start(empty, False, False, 0)
        view.pack_start(panel, True, True, 0)
        self._set_count(len(entries))
        self.content_area.pack_start(view, True, True, 0)
        self.content_area.show_all()

    # ------------------------------------------------------------------
    # Rendering: details
    # ------------------------------------------------------------------

    def show_details(self, pkg: Package, source: Optional[str] = None):
        chosen = source or self.store.preferred_source(pkg)
        self._detail_source[pkg.slug] = chosen
        self._detail_messages.pop(pkg.slug, None)
        self.navigate(("details", pkg), push=True)

    def render_details(self, pkg: Package):
        self._clear_content()
        box = self._view_box(spacing=8)

        back_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        back = Gtk.Button(label="Back")
        back.set_image(
            make_icon_image(
                "go-previous-symbolic", "go-previous", "pan-start-symbolic",
                size=Gtk.IconSize.BUTTON,
            )
        )
        back.set_always_show_image(True)
        back.set_relief(Gtk.ReliefStyle.NONE)
        back.get_style_context().add_class("link-button")
        back.set_sensitive(bool(self.back_stack))
        back.connect("clicked", lambda *_args: self.go_back())
        back_row.pack_start(back, False, False, 0)
        box.pack_start(back_row, False, False, 0)

        panel = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        panel.get_style_context().add_class("detail-panel")
        panel.set_margin_start(0)
        panel.set_margin_end(0)

        inner = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        inner.set_margin_start(16)
        inner.set_margin_end(16)
        inner.set_margin_top(14)
        inner.set_margin_bottom(16)
        panel.pack_start(inner, True, True, 0)

        selected = self._detail_source.get(pkg.slug)
        if selected not in pkg.sources:
            selected = self.store.preferred_source(pkg)
            self._detail_source[pkg.slug] = selected
        installed = self.store.installed_record(pkg, selected)
        display_name = self.store.display_name(pkg, selected)

        header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=16)
        icon = make_package_icon(pkg, 96, store=self.store, source=selected)
        icon.set_valign(Gtk.Align.START)
        header.pack_start(icon, False, False, 0)
        head_text = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
        title = Gtk.Label(label=display_name)
        title.set_xalign(0.0)
        title.set_line_wrap(True)
        title.set_max_width_chars(52)
        title.get_style_context().add_class("detail-title")
        head_text.pack_start(title, False, False, 0)
        summary_text = self.store.display_comment(pkg, selected) or pkg.summary
        if summary_text:
            summary = Gtk.Label(label=summary_text)
            summary.set_xalign(0.0)
            summary.set_line_wrap(True)
            summary.set_max_width_chars(70)
            summary.get_style_context().add_class("detail-summary")
            head_text.pack_start(summary, False, False, 0)
        head_text.pack_start(make_stars_row(pkg), False, False, 0)

        tag_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        if pkg.category:
            cat = Gtk.Label(label=pkg.category)
            cat.get_style_context().add_class("pkg-cat")
            tag_row.pack_start(cat, False, False, 0)
        source_badge = Gtk.Label(label=SOURCE_SHORT.get(selected, selected))
        source_badge.get_style_context().add_class("source-badge")
        tag_row.pack_start(source_badge, False, False, 0)
        if pkg.new:
            new_badge = Gtk.Label(label="New")
            new_badge.get_style_context().add_class("pkg-new")
            tag_row.pack_start(new_badge, False, False, 0)
        if installed is not None:
            installed_badge = Gtk.Label(
                label="Installed"
                + (" · " + installed.version if installed.version else "")
            )
            installed_badge.get_style_context().add_class("installed-badge")
            tag_row.pack_start(installed_badge, False, False, 0)
        head_text.pack_start(tag_row, False, False, 0)
        header.pack_start(head_text, True, True, 0)
        inner.pack_start(header, False, False, 0)

        description = pkg.description or pkg.summary or "No description is available."
        desc_label = Gtk.Label(label=description)
        desc_label.set_xalign(0.0)
        desc_label.set_line_wrap(True)
        desc_label.set_max_width_chars(95)
        desc_label.set_hexpand(True)
        desc_label.get_style_context().add_class("detail-body")
        inner.pack_start(desc_label, False, False, 0)

        source_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        source_title = Gtk.Label(label="Source:")
        source_title.get_style_context().add_class("meta-key")
        source_row.pack_start(source_title, False, False, 0)
        if len(pkg.sources) > 1:
            combo = Gtk.ComboBoxText()
            for src in pkg.sources:
                combo.append(
                    src,
                    "{} — {}".format(
                        SOURCE_LABELS.get(src, src), pkg.sources[src]
                    ),
                )
            self._setting_detail_source = True
            try:
                combo.set_active_id(selected)
            finally:
                self._setting_detail_source = False
            combo.connect("changed", self._on_detail_source_changed, pkg)
            source_row.pack_start(combo, False, False, 0)
        else:
            only = next(iter(pkg.sources)) if pkg.sources else ""
            only_label = Gtk.Label(
                label="{} — {}".format(
                    SOURCE_LABELS.get(only, only), pkg.sources.get(only, "")
                )
            )
            only_label.get_style_context().add_class("meta-value")
            source_row.pack_start(only_label, False, False, 0)
        inner.pack_start(source_row, False, False, 0)

        actions = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        busy = self._busy_slug == pkg.slug
        status_text = self._detail_progress if busy else ""
        if installed is not None:
            launch_argv = self.store.launch_argv(pkg, selected)
            open_btn = Gtk.Button(label="Open")
            open_btn.set_image(
                make_icon_image(
                    "media-playback-start-symbolic", "media-playback-start",
                    "system-run-symbolic", size=Gtk.IconSize.BUTTON,
                )
            )
            open_btn.set_always_show_image(True)
            open_btn.get_style_context().add_class("suggested-action")
            open_btn.get_style_context().add_class("action-button")
            open_btn.set_sensitive(not busy and bool(launch_argv))
            if not launch_argv:
                open_btn.set_tooltip_text("No launcher was found for this package.")
            open_btn.connect(
                "clicked", lambda *_args: self._open_package(pkg, selected)
            )
            actions.pack_start(open_btn, False, False, 0)
            remove_btn = Gtk.Button(label="Remove")
            remove_btn.set_image(
                make_icon_image(
                    "user-trash-symbolic", "edit-delete-symbolic", "edit-delete",
                    size=Gtk.IconSize.BUTTON,
                )
            )
            remove_btn.set_always_show_image(True)
            remove_btn.get_style_context().add_class("destructive-action")
            remove_btn.get_style_context().add_class("action-button")
            remove_btn.set_sensitive(not busy)
            remove_btn.connect(
                "clicked", lambda *_args: self._confirm_remove(pkg, selected)
            )
            actions.pack_start(remove_btn, False, False, 0)
        else:
            install_btn = Gtk.Button(label="Install")
            install_btn.set_image(
                make_icon_image(
                    "list-add-symbolic", "system-software-install-symbolic",
                    "system-software-install", "list-add",
                    size=Gtk.IconSize.BUTTON,
                )
            )
            install_btn.set_always_show_image(True)
            install_btn.get_style_context().add_class("suggested-action")
            install_btn.get_style_context().add_class("action-button")
            install_btn.set_sensitive(
                not busy and selected in self.store.backends
            )
            install_btn.connect(
                "clicked", lambda *_args: self._start_install(pkg, selected)
            )
            actions.pack_start(install_btn, False, False, 0)
            backend = self.store.backends.get(selected)
            if backend is not None and getattr(backend, "requires_root", False):
                hint = "Installing asks for administrator approval."
            else:
                hint = "Installs for your user account."
            hint_label = Gtk.Label(label=hint)
            hint_label.get_style_context().add_class("meta-label")
            actions.pack_start(hint_label, False, False, 0)
        if busy:
            spinner = Gtk.Spinner()
            spinner.start()
            spinner.set_valign(Gtk.Align.CENTER)
            actions.pack_start(spinner, False, False, 0)
            busy_label = Gtk.Label(label=status_text)
            busy_label.get_style_context().add_class("meta-label")
            actions.pack_start(busy_label, False, False, 0)
        inner.pack_start(actions, False, False, 0)

        message = self._detail_messages.get(pkg.slug)
        if message and not busy:
            text, kind = message
            msg_label = Gtk.Label(label=text)
            msg_label.set_xalign(0.0)
            msg_label.set_line_wrap(True)
            msg_label.set_max_width_chars(90)
            msg_label.set_selectable(True)
            msg_label.get_style_context().add_class("detail-status")
            msg_label.get_style_context().add_class(kind)
            inner.pack_start(msg_label, False, False, 0)

        meta = Gtk.Grid()
        meta.set_row_spacing(4)
        meta.set_column_spacing(12)

        def add_meta(row, key, value):
            key_label = Gtk.Label(label=key)
            key_label.set_xalign(0.0)
            key_label.set_valign(Gtk.Align.START)
            key_label.get_style_context().add_class("meta-key")
            value_label = Gtk.Label(label=value)
            value_label.set_xalign(0.0)
            value_label.set_line_wrap(True)
            value_label.set_max_width_chars(75)
            value_label.get_style_context().add_class("meta-value")
            meta.attach(key_label, 0, row, 1, 1)
            meta.attach(value_label, 1, row, 1, 1)

        add_meta(0, "Category", pkg.category or "Uncategorized")
        add_meta(
            1,
            "Package",
            "{} — {}".format(
                SOURCE_SHORT.get(selected, selected), pkg.sources.get(selected, "")
            ),
        )
        version_text = (
            installed.version
            if installed is not None and installed.version
            else pkg.version or "Latest from {}".format(
                SOURCE_SHORT.get(selected, selected)
            )
        )
        add_meta(2, "Version", version_text)
        other_sources = [
            SOURCE_SHORT.get(src, src)
            for src in pkg.sources
            if src != selected
        ]
        if other_sources:
            add_meta(3, "Also available from", ", ".join(other_sources))
        if pkg.size:
            add_meta(
                4,
                "Download size",
                pkg.size,
            )
        inner.pack_start(meta, False, False, 0)
        if pkg.homepage:
            link_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
            link_key = Gtk.Label(label="Homepage")
            link_key.set_xalign(0.0)
            link_key.set_valign(Gtk.Align.START)
            link_key.get_style_context().add_class("meta-key")
            link_row.pack_start(link_key, False, False, 0)
            try:
                link = Gtk.LinkButton(uri=pkg.homepage, label=pkg.homepage)
                link.set_relief(Gtk.ReliefStyle.NONE)
                link.set_halign(Gtk.Align.START)
                link.get_style_context().add_class("homepage-link")
                link_row.pack_start(link, False, False, 0)
            except Exception:
                value = Gtk.Label(label=pkg.homepage)
                value.set_xalign(0.0)
                value.get_style_context().add_class("meta-value")
                link_row.pack_start(value, False, False, 0)
            inner.pack_start(link_row, False, False, 0)

        box.pack_start(panel, False, False, 0)
        if pkg.category:
            related = [
                item
                for item in self.store.in_category(pkg.category)
                if item.slug != pkg.slug
            ][:8]
            if related:
                box.pack_start(
                    self._section_panel(
                        "More in " + pkg.category,
                        related,
                        more_view=("category", pkg.category),
                        show_categories=False,
                    ),
                    False, False, 0,
                )
        self._set_count(1)
        self.content_area.pack_start(self._scrolled(box), True, True, 0)
        self.content_area.show_all()

    def _on_detail_source_changed(self, combo, pkg):
        if self._setting_detail_source:
            return
        source = combo.get_active_id()
        if not source:
            return
        if self._detail_source.get(pkg.slug) != source:
            self._detail_source[pkg.slug] = source
            self._detail_messages.pop(pkg.slug, None)
            self.render_current()

    # ------------------------------------------------------------------
    # Actions: install, remove, open
    # ------------------------------------------------------------------

    def _run_async(self, work: Callable[[], Any], done: Callable[[Any, Optional[BaseException]], None]):
        def worker():
            result = None
            error = None
            try:
                result = work()
            except Exception as exc:  # keep the UI alive on any failure
                error = exc

            def finish():
                try:
                    done(result, error)
                except Exception:
                    pass
                return False

            GLib.idle_add(finish)

        thread = threading.Thread(target=worker, daemon=True)
        thread.start()

    def _start_install(self, pkg: Package, source: str):
        if self._busy_slug is not None:
            return
        self._busy_slug = pkg.slug
        self._detail_messages.pop(pkg.slug, None)
        self._detail_progress = "Installing {} from {}…".format(
            pkg.name, SOURCE_SHORT.get(source, source)
        )
        self.render_current()
        self._run_async(
            lambda: self.store.install(pkg, source),
            lambda result, error: self._finish_install(pkg, source, result, error),
        )

    def _finish_install(self, pkg, source, result, error):
        self._busy_slug = None
        if error is not None:
            message = str(error)
            kind = "error"
        elif result.ok:
            message = "{} was installed from {}.".format(
                pkg.name, SOURCE_SHORT.get(source, source)
            )
            kind = "ok"
        else:
            message = result.message()
            kind = "error"
        self._detail_messages[pkg.slug] = (message, kind)
        if self.view[0] == "details" and self.view[1].slug == pkg.slug:
            self.render_current()
        if kind == "error":
            self.show_message("Installation failed", message, Gtk.MessageType.ERROR)

    def _confirm_remove(self, pkg: Package, source: str):
        dialog = Gtk.MessageDialog(
            transient_for=self,
            modal=True,
            message_type=Gtk.MessageType.QUESTION,
            buttons=Gtk.ButtonsType.NONE,
            text="Remove {}?".format(pkg.name),
        )
        dialog.format_secondary_text(
            "This removes the package installed from {}.".format(
                SOURCE_SHORT.get(source, source)
            )
        )
        dialog.add_button("Cancel", Gtk.ResponseType.CANCEL)
        dialog.add_button("Remove", Gtk.ResponseType.ACCEPT)
        dialog.set_default_response(Gtk.ResponseType.CANCEL)

        def on_response(dlg, response_id):
            dlg.destroy()
            if response_id == Gtk.ResponseType.ACCEPT:
                self._start_remove(pkg, source)

        dialog.connect("response", on_response)
        dialog.show_all()

    def _start_remove(self, pkg: Package, source: str):
        if self._busy_slug is not None:
            return
        self._busy_slug = pkg.slug
        self._detail_messages.pop(pkg.slug, None)
        self._detail_progress = "Removing {}…".format(pkg.name)
        self.render_current()
        self._run_async(
            lambda: self.store.remove(pkg, source),
            lambda result, error: self._finish_remove(pkg, source, result, error),
        )

    def _finish_remove(self, pkg, source, result, error):
        self._busy_slug = None
        if error is not None:
            message = str(error)
            kind = "error"
        elif result.ok:
            message = "{} was removed.".format(pkg.name)
            kind = "ok"
        else:
            message = result.message()
            kind = "error"
        self._detail_messages[pkg.slug] = (message, kind)
        if self.view[0] == "details" and self.view[1].slug == pkg.slug:
            self.render_current()
        if kind == "error":
            self.show_message("Removal failed", message, Gtk.MessageType.ERROR)

    def _open_package(self, pkg: Package, source: str):
        result = self.store.launch(pkg, source)
        if not result.ok:
            self.show_message(
                "Could not open {}".format(pkg.name),
                result.message(),
                Gtk.MessageType.ERROR,
            )

    # ------------------------------------------------------------------
    # Actions: refresh, install file, about, dialogs
    # ------------------------------------------------------------------

    def start_initial_load(self):
        self._run_async(self.store.refresh_installed, lambda _res, _err: self._initial_refresh_done())

    def _initial_refresh_done(self):
        if self._busy_slug is not None:
            return
        self.status_sources.set_text(self.store.source_summary())
        self.render_current()

    def refresh_all(self):
        self.status_sources.set_text("Refreshing installed packages…")

        def done(_result, error):
            self.status_sources.set_text(self.store.source_summary())
            if error is not None:
                self.show_message("Refresh failed", str(error), Gtk.MessageType.ERROR)
                return
            if self._busy_slug is None:
                self.render_current()

        self._run_async(self.store.refresh_installed, done)

    def choose_install_file(self):
        dialog = Gtk.FileChooserDialog(
            title="Install Package File",
            transient_for=self,
            action=Gtk.FileChooserAction.OPEN,
        )
        dialog.add_buttons(
            "Cancel", Gtk.ResponseType.CANCEL,
            "Open", Gtk.ResponseType.ACCEPT,
        )
        package_filter = Gtk.FileFilter()
        package_filter.set_name("Package files")
        patterns = [
            "*.deb", "*.rpm", "*.pkg.tar.zst", "*.pkg.tar.xz", "*.pkg.tar.gz",
            "*.flatpakref", "*.flatpakrepo", "*.flatpak", "*.snap",
            "*.tbz2", "*.gpkg.tar",
        ]
        for pattern in patterns:
            package_filter.add_pattern(pattern)
        dialog.add_filter(package_filter)
        all_filter = Gtk.FileFilter()
        all_filter.set_name("All files")
        all_filter.add_pattern("*")
        dialog.add_filter(all_filter)

        def on_response(dlg, response_id):
            path = dlg.get_filename()
            dlg.destroy()
            if response_id == Gtk.ResponseType.ACCEPT and path:
                self.install_file_async(path)

        dialog.connect("response", on_response)
        dialog.show_all()

    def install_file_async(self, path: str, on_done: Optional[Callable[[], None]] = None):
        name = os.path.basename(path)
        if not os.path.isfile(path):
            self.show_message(
                "File not found",
                "{} does not exist.".format(path),
                Gtk.MessageType.ERROR,
            )
            if on_done:
                on_done()
            return

        def work():
            return self.store.install_file(path)

        def done(result, error):
            if error is not None:
                self.show_message("Installation failed", str(error), Gtk.MessageType.ERROR)
            else:
                command_result, source = result
                if command_result.ok:
                    self.show_message(
                        "Installation complete",
                        "{} was installed{}.".format(
                            name,
                            " from " + SOURCE_SHORT.get(source, source)
                            if source
                            else "",
                        ),
                        Gtk.MessageType.INFO,
                    )
                    self.render_current()
                else:
                    self.show_message(
                        "Installation failed",
                        command_result.message(),
                        Gtk.MessageType.ERROR,
                    )
            if on_done:
                on_done()

        self._progress_dialog(
            "Installing Package",
            "Installing {}…".format(name),
            work,
            done,
        )

    def queue_install_files(self, paths: List[str]):
        """Install package files passed on the command line or via a file manager."""
        self._file_queue = list(path for path in paths if path)
        self._next_file_install()

    def _next_file_install(self):
        queue = getattr(self, "_file_queue", [])
        if not queue:
            return
        path = queue.pop(0)
        self.install_file_async(path, on_done=self._next_file_install)

    def _progress_dialog(self, title, message, work, done):
        dialog = Gtk.Dialog(
            title=title,
            transient_for=self,
            modal=True,
            destroy_with_parent=True,
        )
        dialog.set_default_size(380, 100)
        dialog.set_deletable(False)
        area = dialog.get_content_area()
        area.set_spacing(10)
        area.set_margin_start(16)
        area.set_margin_end(16)
        area.set_margin_top(14)
        area.set_margin_bottom(14)
        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        spinner = Gtk.Spinner()
        spinner.start()
        spinner.set_valign(Gtk.Align.CENTER)
        row.pack_start(spinner, False, False, 0)
        label = Gtk.Label(label=message)
        label.set_line_wrap(True)
        label.set_xalign(0.0)
        label.set_max_width_chars(46)
        row.pack_start(label, True, True, 0)
        area.pack_start(row, True, True, 0)
        dialog.show_all()

        def finish(result, error):
            try:
                dialog.destroy()
            except Exception:
                pass
            done(result, error)

        self._run_async(work, finish)

    def show_message(self, title: str, body: str, message_type=Gtk.MessageType.INFO):
        dialog = Gtk.MessageDialog(
            transient_for=self,
            modal=True,
            message_type=message_type,
            buttons=Gtk.ButtonsType.OK,
            text=title,
        )
        if body:
            text = str(body)
            if len(text) > 1800:
                text = text[:1800] + "\n…"
            dialog.format_secondary_text(text)
        dialog.connect("response", lambda dlg, _resp: dlg.destroy())
        dialog.show_all()

    def show_about(self):
        about = Gtk.AboutDialog(transient_for=self, modal=True)
        about.set_program_name("Unity Store")
        about.set_version(__version__)
        about.set_comments(
            "A nostalgic Ubuntu Software Center style software store.\n\n"
            "Installs from Snap, Flatpak, APT, Pacman, DNF, Zypper and "
            "Portage, based on what your system provides.\n\n"
            "Uses GTK 3. Has global menu support for Unity7 and Lomiri, with "
            "a local menu button on other desktops."
        )
        logo = load_pixbuf("unity-store.png", 96)
        if logo is not None:
            about.set_logo(logo)
        about.connect("response", lambda dlg, _resp: dlg.destroy())
        about.show_all()


# ---------------------------------------------------------------------------
# Application
# ---------------------------------------------------------------------------


class UnityStoreApp(Gtk.Application):
    def __init__(
        self,
        store: Optional[Store] = None,
        force_menu_button: bool = False,
        open_files: Optional[List[str]] = None,
    ):
        super().__init__(
            application_id=APP_ID,
            flags=Gio.ApplicationFlags.FLAGS_NONE,
        )
        self.store = store or Store()
        self.force_menu_button = force_menu_button
        self.open_files = list(open_files or [])
        self.window: Optional[StoreWindow] = None

    def do_startup(self):
        Gtk.Application.do_startup(self)
        GLib.set_prgname(PROGRAM_NAME)
        GLib.set_application_name("Unity Store")
        install_icon_search_paths()
        self._load_css()
        self._install_actions()
        # Follow live GTK theme and icon theme changes from the desktop.
        try:
            settings = Gtk.Settings.get_default()
            if settings is not None:
                settings.connect("notify::gtk-theme-name", self._on_gtk_theme_changed)
                settings.connect(
                    "notify::gtk-icon-theme-name", self._on_gtk_theme_changed
                )
        except Exception:
            pass

    def _on_gtk_theme_changed(self, *_args):
        clear_icon_caches()
        if self.window is not None and self.window._busy_slug is None:
            self.window.render_current()

    def _load_css(self):
        provider = Gtk.CssProvider()
        css_path = asset_path("style.css")
        try:
            provider.load_from_path(css_path)
        except Exception:
            try:
                provider.load_from_data(DEFAULT_CSS.encode("utf-8"))
            except Exception:
                return
        screen = Gdk.Screen.get_default()
        if screen is not None:
            Gtk.StyleContext.add_provider_for_screen(
                screen, provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
            )

    def _install_actions(self):
        def add(name, callback):
            action = Gio.SimpleAction.new(name, None)
            action.connect("activate", lambda *_args: callback())
            self.add_action(action)

        add("quit", self._on_quit)
        add("refresh", self._with_window(lambda w: w.refresh_all()))
        add("find", self._with_window(lambda w: w.focus_search()))
        add("back", self._with_window(lambda w: w.go_back()))
        add("forward", self._with_window(lambda w: w.go_forward()))
        add("view-all", self._with_window(lambda w: w.navigate(("all", None))))
        add("view-installed", self._with_window(lambda w: w.navigate(("installed", None))))
        add("view-history", self._with_window(lambda w: w.navigate(("history", None))))
        add("toggle-sidebar", self._with_window(lambda w: w.toggle_sidebar()))
        add("install-package-file", self._with_window(lambda w: w.choose_install_file()))
        add("about", self._with_window(lambda w: w.show_about()))

        for action, accel in accels_from_spec(MENU_SPEC).items():
            try:
                self.set_accels_for_action(action, [accel])
            except Exception:
                pass

    def _on_quit(self):
        self.quit()

    def _with_window(self, callback):
        def handler():
            self.activate()
            if self.window is not None:
                callback(self.window)

        return handler

    def dispatch_global_action(self, action: str):
        name = action.rsplit(".", 1)[-1] if "." in action else action
        try:
            self.activate_action(name, None)
        except Exception:
            pass
        if self.window is not None:
            self.window.present()

    def do_activate(self):
        if self.window is None:
            # Attach the GMenu menubar before the window is shown so the
            # appmenu-gtk module can export it as soon as the window maps.
            if not self.force_menu_button and is_unity_desktop():
                set_app_menubar(self, MENU_SPEC)
            self.window = StoreWindow(self)
            self.window.connect("destroy", self._on_window_destroy)
            self.window.show_all()
            self.window.setup_global_menu()
            self.window.start_initial_load()
            if self.open_files:
                files = self.open_files
                self.open_files = []
                window = self.window
                GLib.idle_add(lambda: (window.queue_install_files(files), False)[1])
        self.window.present()

    def _on_window_destroy(self, *_args):
        self.window = None

    def do_shutdown(self):
        if self.window is not None and self.window.menu_handle is not None:
            self.window.menu_handle.unregister()
        Gtk.Application.do_shutdown(self)


DEFAULT_CSS = """
window { background-color: #dedbd6; }
"""


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


def build_parser():
    parser = argparse.ArgumentParser(
        prog=PROGRAM_NAME,
        description="Unity Store - a nostalgic Ubuntu Software Center style store.",
    )
    parser.add_argument(
        "--version", action="store_true", help="Show the version and exit."
    )
    parser.add_argument(
        "--list-sources",
        action="store_true",
        help="Detect and print the package sources available on this system.",
    )
    parser.add_argument(
        "--local-menu",
        action="store_true",
        help="Always use the in-window menu button, even on Unity/Lomiri.",
    )
    parser.add_argument(
        "--install-file",
        metavar="PATH",
        action="append",
        default=[],
        help="Open the window and install this package file.",
    )
    parser.add_argument(
        "files",
        nargs="*",
        metavar="FILE",
        help="Package files to install (.deb, .rpm, .pkg.tar.zst, .snap, .flatpakref).",
    )
    return parser


def main(argv: Optional[List[str]] = None):
    args, _unknown = build_parser().parse_known_args(argv)
    if args.version:
        print("Unity Store {}".format(__version__))
        return 0
    if args.list_sources:
        store = Store()
        print("Unity Store {}".format(__version__))
        print("OS family: {}".format(store.family_label()))
        print("Available sources: {}".format(", ".join(store.available_sources) or "none"))
        print("Catalog packages: {}".format(len(store.catalog)))
        return 0
    pending_files = list(args.install_file or []) + list(args.files or [])
    app = UnityStoreApp(
        force_menu_button=args.local_menu,
        open_files=pending_files,
    )
    return app.run([sys.argv[0]])


if __name__ == "__main__":
    sys.exit(main())
