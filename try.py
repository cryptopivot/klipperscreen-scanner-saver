# On the Pi, in a window nobody sees (broadwayd :7 & GDK_BACKEND=broadway BROADWAY_DISPLAY=:7 python try.py; with any word behind it: 24 hour clock): does the saver come up over a real GTK screen, does it draw, does a tap end it, what does it cost
import os, sys, time, resource, types
sys.path[0:1] = [os.path.expanduser("~/KlipperScreen"), os.path.dirname(os.path.abspath(__file__))]
import saver, cairo; from gi.repository import Gdk, GLib, Gtk; import ks_includes.widgets.screensaver as t
win = Gtk.Window(); win.set_default_size(800, 480); ov = Gtk.Overlay(); ov.add_overlay(Gtk.Label(label="the normal screen")); win.add(ov); win.show_all()
class M:                                            # KlipperScreen, as far as the saver touches it
    printer = types.SimpleNamespace(state="ready", config={"extruder": {"nozzle_diameter": "0.6"}}, get_stat=lambda n, k: {"extruder": 27.4, "heater_bed": 26.2}[n]); dialogs = []; overlay = ov; width, height = 800, 480; blanking_time = 1; use_dpms = False; show_cursor = False
    _config = types.SimpleNamespace(get_main_config=lambda: types.SimpleNamespace(getint=lambda k, d=None: 1, get=lambda k, d=None: {"screen_blanking": "1"}.get(k, d), getboolean=lambda k, d=None: len(sys.argv) > 1))
    gtk = types.SimpleNamespace(set_cursor=lambda *a, **k: None); lock_screen = types.SimpleNamespace(relock=lambda: None)
    def __getattr__(s, n): return lambda *a, **k: None
    def get_window(s): return win.get_window()
s = t.ScreenSaver(M()); print("the saver in KlipperScreen's place:", type(s).__name__); s.reset_timeout(); T = {}
def look():
    T["up"] = s.is_showing; a = s.area; w, h = a.get_allocated_width(), a.get_allocated_height(); p = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); a.draw(cairo.Context(p)); p.write_to_png("/tmp/saver-try.png"); T["size"] = (w, h); T["cpu0"] = sum(resource.getrusage(resource.RUSAGE_SELF)[:2]); T["t0"] = time.time(); return False
def tap(): s.screen.__class__.blanking_time = 600; T["cpu"] = (sum(resource.getrusage(resource.RUSAGE_SELF)[:2]) - T["cpu0"]) / (time.time() - T["t0"]); e = Gdk.Event.new(Gdk.EventType.BUTTON_RELEASE); e.window = s.area.get_window(); s.area.event(e); return False      # on the drawing, where a finger lands, not on the button below it
GLib.timeout_add(2500, look); GLib.timeout_add(8500, tap); GLib.timeout_add(11000, lambda: (T.__setitem__("over", not s.is_showing), Gtk.main_quit())[1]); Gtk.main(); print("came up:", T["up"], "| size", T["size"], "| of one processor core: %.0f percent" % (100 * T["cpu"]), "| a tap ends it:", T["over"])
