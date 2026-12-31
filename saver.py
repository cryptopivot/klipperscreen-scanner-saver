# Our screen saver for KlipperScreen: the built-in black one, with Knight Rider drawn on it. A tap wakes the screen the way it always did.
# Built by Field Pivot with help from our AI crew. Dec 30, 2026.
import logging, signal, time
import cairo, gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gdk, GLib, Gtk
import ks_includes.widgets.screensaver as theirs
from knight import Knight

EVERY = 50      # milliseconds between two pictures


class Saver(theirs.ScreenSaver):
    area = knight = None

    def __init__(self, screen):
        super().__init__(screen)
        try: GLib.unix_signal_add(GLib.PRIORITY_DEFAULT, signal.SIGUSR1, self._now)     # show it right now: now.sh
        except Exception: logging.exception("our screen saver: no doorbell")

    def _now(self):
        if not self.is_showing: self.show()
        return True

    def show(self):
        was, r = self.is_showing, super().show()
        if self.is_showing and not was:
            try:
                area = Gtk.DrawingArea(hexpand=True, vexpand=True)
                area.connect("draw", self._draw)
                # The drawing lies above the button and would keep every tap for itself, so it passes them on
                area.add_events(Gdk.EventMask.BUTTON_PRESS_MASK | Gdk.EventMask.BUTTON_RELEASE_MASK | Gdk.EventMask.TOUCH_MASK)
                area.connect("button-release-event", self._tap); area.connect("touch-event", self._tap)
                self.blackbox.get_children()[0].add(area)
                self.area, self.t0, self.slow = area, time.monotonic(), 0
                self.blackbox.show_all()
                GLib.timeout_add(EVERY, self._tick, area)
            except Exception: logging.exception("our screen saver: only black this time")
        return r

    def _tap(self, area, event):
        if event.type in (Gdk.EventType.BUTTON_RELEASE, Gdk.EventType.TOUCH_END): self.close()
        return True

    def _tick(self, area):
        if not self.is_showing or area is not self.area: return False
        area.queue_draw(); return True

    def _facts(self):
        n = time.localtime(); d = dict(hour=n.tm_hour % 12 or 12, minute=n.tm_min, pm=n.tm_hour > 11, nozzle=None, bed=None, size="")
        if self.config.get_main_config().getboolean("24htime", True): d.update(hour=n.tm_hour, pm=None)
        p = self.screen.printer
        for k, name in (("nozzle", "extruder"), ("bed", "heater_bed")):
            try: d[k] = round(p.get_stat(name, "temperature"))
            except Exception: pass                      # no such heater, or not connected: three dashes
        try: d["size"] = "%g" % float(p.config["extruder"]["nozzle_diameter"])
        except Exception: pass
        return d

    def _draw(self, area, g):
        try:
            w, h = area.get_allocated_width(), area.get_allocated_height()
            if self.knight is None or (self.knight.w, self.knight.h) != (w, h): self.knight = Knight(cairo, w, h)
            self.knight.draw(g, time.monotonic() - self.t0, self._facts())
        except Exception:
            logging.exception("our screen saver: only black this time"); self.area = None
        return False


theirs.ScreenSaver = Saver
