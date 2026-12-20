#!/usr/bin/env python3
"""JinnOS app drawer: Android-style full-screen app grid with search, over a blurred desktop.

Resident: started hidden at login (`--background`), then shown/hidden on each toggle, so the
Python/GTK start-up (~0.8 s) and icon rasterising (~2 s for ~70 SVG icons) are paid once,
not on every open. The `jinn-drawer` wrapper toggles a running instance over D-Bus in ~20 ms
and only falls back to starting this script when none is running.

Run again (or press Esc / click empty space) to close.
Type to search; Enter opens the first match; arrows move through the grid.
"""
import os
import sys
import time
import gi
gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gtk, Gdk, Gio, GLib
import cairo

GLib.set_prgname("jinn-drawer")   # WM_CLASS jinn-drawer / Jinn-drawer (picom rule matches it)

FADE = 0.14          # seconds, open/close fade
BLUR_DIV = 20        # blur strength: screenshot is shrunk by this factor, then smoothed back up
TINT = 0.55          # darkness over the blurred desktop
DEBUG = bool(os.environ.get("JINN_DRAWER_DEBUG"))   # log open timings to stderr
ICON_SIZES = (48, 64, 96)   # standard theme sizes: PNGs can be used directly, SVGs render once

# No text-shadow / box-shadow glow and no `transition: all` on the tiles: GTK3 draws blurred
# shadows on the CPU, and ~70 of them made every scroll frame expensive.
CSS = b"""
@define-color gold #dcac52;
@define-color gold_hi #f2c96e;
@define-color cream #f3e2b8;
#drawer { background: transparent; }
#search {
  background: rgba(10,7,3,0.55); color: @cream; caret-color: @gold_hi;
  border: 1px solid alpha(@gold,0.55); border-radius: 999px;
  padding: 10px 22px; box-shadow: none; font-size: 1.15em;
}
#search:focus { border-color: @gold_hi; box-shadow: 0 0 14px alpha(@gold,0.35); }
#search image { color: @gold; }
#grid { background: transparent; }
#grid flowboxchild { border-radius: 18px; padding: 10px 4px; border: 1px solid transparent;
  transition: background-color 120ms ease-out, border-color 120ms ease-out; outline: none; }
#grid flowboxchild:hover, #grid flowboxchild:focus {
  background: alpha(@gold,0.13); border-color: alpha(@gold,0.40); }
#grid label { color: @cream; }
#empty { color: alpha(@cream,0.6); font-size: 1.1em; }
scrollbar slider { background: alpha(@gold,0.45); min-width: 4px; }
"""


def _scaled(root, src, sw, sh, dw, dh, ox=0, oy=0):
    """Scale src (or the root window from ox,oy when src is None) into an X-side dw x dh surface."""
    dst = root.create_similar_surface(cairo.CONTENT_COLOR, dw, dh)
    cr = cairo.Context(dst)
    cr.scale(dw / sw, dh / sh)
    if src is None:
        Gdk.cairo_set_source_window(cr, root, -ox, -oy)
    else:
        cr.set_source_surface(src, 0, 0)
    cr.get_source().set_filter(cairo.FILTER_GOOD)
    cr.paint()
    return dst


def blurred_desktop(geo):
    """Grab the monitor and return a quarter-size, heavily smoothed X-side surface.

    The X server does the scaling, so the 3.4 MP screen never crosses into this process
    (~60 ms; the old GdkPixbuf grab + shrink took 100-200 ms on every open)."""
    root = Gdk.get_default_root_window()
    w, h = max(1, geo.width // BLUR_DIV), max(1, geo.height // BLUR_DIV)
    try:
        tiny = _scaled(root, None, geo.width, geo.height, w, h, geo.x, geo.y)
        # upscale to 1/4 so the final 4x stretch is smooth (no blocky pixels)
        return _scaled(root, tiny, w, h, geo.width // 4, geo.height // 4)
    except Exception:
        return None


def pointer_monitor():
    disp = Gdk.Display.get_default()
    _, px, py = disp.get_default_seat().get_pointer().get_position()
    return disp, disp.get_monitor_at_point(px, py)


def icon_size_for(geo):
    want = max(40, min(96, geo.height // 22))
    return max([s for s in ICON_SIZES if s <= want] or [ICON_SIZES[0]])


class IconCache:
    """Rasterise each app icon once; tiles get ready pixbufs, so scrolling never decodes SVGs."""

    def __init__(self):
        self.theme = Gtk.IconTheme.get_default()
        self.px = {}
        self.theme.connect("changed", lambda *_: self.px.clear())

    def get(self, gicon, size):
        key = (gicon.to_string() if gicon else "", size)
        pb = self.px.get(key)
        if pb is None:
            pb = self._load(gicon, size) or self._load(
                Gio.ThemedIcon.new("application-x-executable"), size)
            self.px[key] = pb
        return pb

    def _load(self, gicon, size):
        if gicon is None:
            return None
        try:
            info = self.theme.lookup_by_gicon(gicon, size, Gtk.IconLookupFlags.FORCE_SIZE)
            return info.load_icon() if info else None
        except GLib.Error:
            return None


def list_apps():
    seen, apps = set(), []
    for a in Gio.AppInfo.get_all():
        if not a.should_show() or a.get_id() in seen or a.get_id() == "jinn-drawer.desktop":
            continue
        seen.add(a.get_id())
        apps.append(a)
    apps.sort(key=lambda a: a.get_display_name().casefold())
    return apps


class Drawer(Gtk.ApplicationWindow):
    def __init__(self, app, icons, disp, mon):
        # POPUP = override-redirect: the window manager never sees it, so opening costs no
        # fullscreen/stacking round trips (~150 ms with xfwm4); we grab the keyboard ourselves.
        super().__init__(application=app, name="drawer", title="Apps", type=Gtk.WindowType.POPUP)
        self.icons = icons
        self.closing = False
        self.bg = None
        self.small = None
        self.grabbed = False
        self.apps_dirty = True
        self.geo = geo = mon.get_geometry()

        # responsive sizing from the monitor height, snapped to a standard icon size
        self.icon_px = icon_size_for(geo)
        cell_w = int(self.icon_px * 2.0)

        self.set_app_paintable(True)
        screen = self.get_screen()
        if screen.get_rgba_visual() and screen.is_composited():
            self.set_visual(screen.get_rgba_visual())
        self.move(geo.x, geo.y)
        self.set_default_size(geo.width, geo.height)
        self.resize(geo.width, geo.height)

        # layout: search on top, grid below, content column capped at a readable width
        pad = max(16, geo.height // 30)
        col_w = min(geo.width - 2 * pad, cell_w * 9)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=pad, halign=Gtk.Align.CENTER)
        box.set_size_request(col_w, -1)
        box.set_margin_top(pad * 2)
        box.set_margin_bottom(pad)

        self.search = Gtk.SearchEntry(name="search", placeholder_text="Search apps",
                                      halign=Gtk.Align.CENTER)
        self.search.set_size_request(min(col_w, max(320, geo.width // 3)), -1)
        self.search.connect("search-changed", self.on_search)
        self.search.connect("activate", self.launch_first)
        self.search.connect("key-press-event", self.on_search_key)
        box.pack_start(self.search, False, False, 0)

        self.grid = Gtk.FlowBox(name="grid", homogeneous=True, valign=Gtk.Align.START,
                                selection_mode=Gtk.SelectionMode.NONE,
                                activate_on_single_click=True,
                                min_children_per_line=3, max_children_per_line=12,
                                row_spacing=pad // 2, column_spacing=pad // 3)
        self.grid.connect("child-activated", lambda _f, c: self.launch(c.app))
        self.grid.set_filter_func(self.filter_fn)
        self.grid.set_sort_func(self.sort_fn)

        self.empty = Gtk.Label(name="empty", label="No apps found", no_show_all=True)
        inner = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        inner.pack_start(self.grid, False, False, 0)
        inner.pack_start(self.empty, False, False, pad)

        self.sw = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER, overlay_scrolling=True)
        self.sw.set_kinetic_scrolling(True)
        self.sw.add(inner)
        box.pack_start(self.sw, True, True, 0)
        self.add(box)
        box.show_all()

        self.cell_w = cell_w
        self.query = ""
        self.connect("draw", self.on_draw)
        self.connect("realize", lambda *_: self.render_bg())
        self.connect("key-press-event", self.on_key)
        self.connect("button-press-event", self.on_click)
        self.connect("grab-broken-event", lambda *_: self.close_drawer(fast=True) or False)
        self.connect("delete-event", lambda *_: self.close_drawer(fast=True) or True)
        self.add_events(Gdk.EventMask.BUTTON_PRESS_MASK)

        self.populate()
        self.realize()                     # X window + backing surface exist before first show

    # ---------- show / hide ----------
    def open(self):
        self.t_open = time.perf_counter()
        self.closing = False
        self.small = blurred_desktop(self.geo)     # we are hidden, so this is the desktop
        self.render_bg()
        if DEBUG:
            print(f"jinn-drawer: backdrop {1000 * (time.perf_counter() - self.t_open):.0f} ms",
                  file=sys.stderr, flush=True)
        if self.apps_dirty:
            self.populate()
        if self.search.get_text():
            self.search.set_text("")               # also resets the filter
        self.sw.get_vadjustment().set_value(0)
        Gtk.Widget.set_opacity(self, 0)
        self.show()
        self.grab_input()
        self.search.grab_focus()
        self.animate(0, 1)

    def grab_input(self, tries=0):
        """Take keyboard + pointer (an override-redirect window never gets WM focus)."""
        if not self.get_visible() or self.closing:
            return False
        seat = Gdk.Display.get_default().get_default_seat()
        st = seat.grab(self.get_window(), Gdk.SeatCapabilities.ALL, True, None, None, None, None)
        if st == Gdk.GrabStatus.SUCCESS:
            self.grabbed = True
            ev = Gdk.Event.new(Gdk.EventType.FOCUS_CHANGE)   # tell GTK the window has focus,
            ev.focus_change.in_ = 1                          # so the search entry shows its
            ev.focus_change.window = self.get_window()       # caret and takes typing
            self.event(ev)
        elif tries < 20:                       # e.g. a panel menu still holds a grab: retry
            GLib.timeout_add(25, lambda: self.grab_input(tries + 1))
        else:
            self.close_drawer(fast=True)       # never leave a visible drawer without input
        if DEBUG:
            print(f"jinn-drawer: grab {st.value_nick} (try {tries})", file=sys.stderr, flush=True)
        return False

    def release_input(self):
        if self.grabbed:
            Gdk.Display.get_default().get_default_seat().ungrab()
            self.grabbed = False

    def close_drawer(self, fast=False):
        if self.closing or not self.get_visible():
            return
        self.closing = True
        self.release_input()
        if fast:
            self.hide()
        else:
            self.animate(Gtk.Widget.get_opacity(self), 0, self.hide)

    # ---------- background ----------
    def render_bg(self):
        """Render the blurred, tinted backdrop once into an X-side surface; draw = one blit."""
        win = self.get_window()
        if win is None:
            return
        g = self.geo
        if self.bg is None:
            self.bg = win.create_similar_surface(cairo.CONTENT_COLOR, g.width, g.height)
        cr = cairo.Context(self.bg)
        cr.set_source_rgb(0.02, 0.015, 0.005)
        cr.paint()
        if self.small is not None:
            cr.save()
            cr.scale(g.width / (g.width // 4), g.height / (g.height // 4))
            cr.set_source_surface(self.small, 0, 0)
            cr.get_source().set_filter(cairo.FILTER_GOOD)
            cr.paint()
            cr.restore()
        grad = cairo.LinearGradient(0, 0, 0, g.height)
        grad.add_color_stop_rgba(0, 0.02, 0.015, 0.005, TINT + 0.1)
        grad.add_color_stop_rgba(1, 0.02, 0.015, 0.005, TINT - 0.05)
        cr.set_source(grad)
        cr.paint()
        self.bg.flush()
        self.small = None                               # free the intermediate surface

    def on_draw(self, _w, cr):
        if DEBUG and getattr(self, "t_open", None):
            print(f"jinn-drawer: first frame {1000 * (time.perf_counter() - self.t_open):.0f} ms "
                  "after activate", file=sys.stderr, flush=True)
            self.t_open = None
        if self.bg is not None:
            cr.save()
            cr.set_source_surface(self.bg, 0, 0)
            cr.set_operator(cairo.OPERATOR_SOURCE)
            cr.paint()
            cr.restore()                                # children must draw with OVER
        return False

    # ---------- apps ----------
    def populate(self):
        for c in self.grid.get_children():
            self.grid.remove(c)
        for i, a in enumerate(list_apps()):
            self.grid.add(self.make_tile(a, i))
        self.grid.show_all()
        self.apps_dirty = False

    def make_tile(self, app, order):
        v = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        img = Gtk.Image.new_from_pixbuf(self.icons.get(app.get_icon(), self.icon_px))
        name = app.get_display_name()
        lbl = Gtk.Label(label=name, justify=Gtk.Justification.CENTER, lines=2,
                        ellipsize=3, wrap=True, max_width_chars=12)  # 3 = Pango END
        lbl.set_line_wrap_mode(2)                                     # WORD_CHAR
        v.pack_start(img, False, False, 0)
        v.pack_start(lbl, False, False, 0)
        child = Gtk.FlowBoxChild()
        child.set_size_request(self.cell_w, -1)
        child.add(v)
        child.set_tooltip_text(app.get_description() or name)
        child.app = app
        child.order = order
        child.name_l = name.casefold()
        extra = [app.get_executable() or ""]
        if hasattr(app, "get_keywords"):              # desktop-file apps
            extra += [app.get_generic_name() or ""] + list(app.get_keywords() or [])
        child.hay = " ".join([child.name_l] + extra).casefold()
        return child

    def score(self, c):
        q = self.query
        if c.name_l.startswith(q):
            return 0
        if (" " + q) in c.name_l or ("-" + q) in c.name_l:
            return 1
        return 2 if q in c.name_l else 3

    def filter_fn(self, c):
        return not self.query or self.query in c.hay

    def sort_fn(self, a, b):
        if self.query:
            d = self.score(a) - self.score(b)
            if d:
                return d
        return a.order - b.order

    def on_search(self, entry):
        self.query = entry.get_text().strip().casefold()
        self.grid.invalidate_filter()
        self.grid.invalidate_sort()
        any_ = any(self.filter_fn(c) for c in self.grid.get_children())
        self.empty.set_visible(not any_)

    def first_visible(self):
        best = None
        for c in self.grid.get_children():
            if self.filter_fn(c) and (best is None or self.sort_fn(c, best) < 0):
                best = c
        return best

    def launch_first(self, _e):
        c = self.first_visible()
        if c:
            self.launch(c.app)

    def launch(self, app):
        ctx = Gdk.Display.get_default().get_app_launch_context()
        ctx.set_timestamp(Gtk.get_current_event_time())
        try:
            app.launch([], ctx)
        except GLib.Error as e:
            print("launch failed:", e.message)
        self.close_drawer(fast=True)

    # ---------- input ----------
    def on_search_key(self, _w, ev):
        if ev.keyval == Gdk.KEY_Down:
            c = self.first_visible()
            if c:
                c.grab_focus()
            return True
        return False

    def on_key(self, _w, ev):
        if ev.keyval == Gdk.KEY_Escape:
            if self.search.get_text():
                self.search.set_text("")
                self.search.grab_focus()
            else:
                self.close_drawer()
            return True
        # typing while the grid has focus goes to the search box
        if not self.search.has_focus() and ev.string and ev.string.isprintable() \
                and ev.keyval not in (Gdk.KEY_space, Gdk.KEY_Return):
            self.search.grab_focus_without_selecting()
            return self.search.event(ev)
        return False

    def on_click(self, _w, ev):
        # click on empty backdrop (not on a tile / search) closes, like tapping outside
        if ev.button in (1, 3) and ev.window == self.get_window():
            self.close_drawer()
        return False

    # ---------- fade ----------
    def animate(self, a, b, done=None):
        start = [None]

        def tick(_w, clock):
            t = clock.get_frame_time() / 1e6
            if start[0] is None:
                start[0] = t
            k = min(1.0, (t - start[0]) / FADE)
            k = 1 - (1 - k) ** 3
            Gtk.Widget.set_opacity(self, a + (b - a) * k)
            if k >= 1:
                if done:
                    done()
                return GLib.SOURCE_REMOVE
            return GLib.SOURCE_CONTINUE
        self.add_tick_callback(tick)


class App(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="org.jinnos.Drawer",
                         flags=Gio.ApplicationFlags.HANDLES_COMMAND_LINE)
        self.win = None
        self.icons = None

    def do_startup(self):
        Gtk.Application.do_startup(self)
        self.hold()                                     # stay resident while hidden
        prov = Gtk.CssProvider()
        prov.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), prov,
                                                 Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        self.icons = IconCache()
        self.mon = Gio.AppInfoMonitor.get()
        self.mon.connect("changed", self.on_apps_changed)

    def on_apps_changed(self, *_):
        if self.win:
            self.win.apps_dirty = True
            if not self.win.get_visible():
                GLib.idle_add(lambda: self.win.populate() if self.win.apps_dirty else None)

    def window_for_pointer(self):
        """Reuse the window unless the pointer is on a monitor of a different geometry."""
        disp, mon = pointer_monitor()
        g = mon.get_geometry()
        w = self.win
        if w is None or (w.geo.x, w.geo.y, w.geo.width, w.geo.height) != (g.x, g.y, g.width, g.height):
            if w is not None:
                w.destroy()
            self.win = Drawer(self, self.icons, disp, mon)
        return self.win

    def do_command_line(self, cmdline):
        if "--background" in cmdline.get_arguments()[1:]:
            self.window_for_pointer()                   # build + rasterise icons, stay hidden
        else:
            self.activate()
        return 0

    def do_activate(self):
        if self.win and self.win.get_visible() and not self.win.closing:
            self.win.close_drawer()                     # launched again -> toggle closed
            return
        self.window_for_pointer().open()


if __name__ == "__main__":
    sys.exit(App().run(sys.argv))
