# The red scanner with a clock and the temperatures. Only drawing in here (cairo), so a preview on a computer and the screen show the same.
# Built by Field Pivot with help from our AI crew. Dec 30, 2026.
import math, random

RED, AMBER = (1.0, .13, .06), (1.0, .62, .10)
SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg", "-": "g", " ": ""}
N = 20                          # lamps in the scanner


class Knight:
    def __init__(self, cairo, w=800, h=480):
        self.c, self.w, self.h, self.k = cairo, w, h, min(w / 800, h / 480)
        self.key = self.face = None
        self.level, self.goal, self.next = [0., 0., 0.], [0., 0., 0.], 0.
        self.glow = self._glow(110)

    def _sheet(self, w, h):
        s = self.c.ImageSurface(self.c.FORMAT_ARGB32, int(w), int(h))
        return s, self.c.Context(s)

    def _glow(self, r):
        s, g = self._sheet(2 * r, 2 * r)
        p = self.c.RadialGradient(r, r, 3, r, r, r)
        p.add_color_stop_rgba(0, 1, .10, .03, .42); p.add_color_stop_rgba(.45, 1, .04, .01, .12); p.add_color_stop_rgba(1, 1, 0, 0, 0)
        g.set_source(p); g.paint(); return s

    def _round(self, g, x, y, w, h, r):
        g.new_sub_path()
        for cx, cy, a in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)): g.arc(cx, cy, r, math.radians(a), math.radians(a + 90))
        g.close_path()

    def _digit(self, g, ch, x, y, h, only_ghost):
        # seven lamps, leaning a little like the ones in the car
        w, t = h * .52, h * .115
        pts = {"a": ((0, 0), (w, 0)), "b": ((w, 0), (w, h / 2)), "c": ((w, h / 2), (w, h)), "d": ((0, h), (w, h)), "e": ((0, h / 2), (0, h)), "f": ((0, 0), (0, h / 2)), "g": ((0, h / 2), (w, h / 2))}
        g.save(); g.translate(x, y); g.transform(self.c.Matrix(1, 0, -.10, 1, h * .10, 0)); g.set_line_cap(self.c.LINE_CAP_BUTT)
        for n, ((ax, ay), (bx, by)) in pts.items():
            on = n in SEG.get(ch, ""); L = math.hypot(bx - ax, by - ay); ux, uy = (bx - ax) / L, (by - ay) / L; gap = t * .62; ax, ay, bx, by = ax + ux * gap, ay + uy * gap, bx - ux * gap, by - uy * gap; e = t / 2
            def path():
                g.move_to(ax, ay)
                for px, py in ((ax + ux * e - uy * e, ay + uy * e + ux * e), (bx - ux * e - uy * e, by - uy * e + ux * e), (bx, by), (bx - ux * e + uy * e, by - uy * e - ux * e), (ax + ux * e + uy * e, ay + uy * e - ux * e)): g.line_to(px, py)
                g.close_path()
            if only_ghost: path(); g.set_source_rgba(1, .10, .05, .07); g.fill()
            elif on:
                for lw, a in ((t * 1.9, .05), (t * 1.15, .08), (t * .5, .13)): path(); g.set_line_join(self.c.LINE_JOIN_ROUND); g.set_line_width(lw); g.set_source_rgba(1, .06, .02, a); g.stroke()
                path(); g.set_source_rgb(*RED); g.fill()
        g.restore()
        return w

    def _number(self, g, text, x, y, h, step):
        for i, ch in enumerate(text): self._digit(g, "8", x + i * step, y, h, True)
        for i, ch in enumerate(text): self._digit(g, ch, x + i * step, y, h, False)

    def _lamp(self, g, text, cx, y, color, on=True, w=None, size=17):
        g.select_font_face("Sans", self.c.FONT_SLANT_NORMAL, self.c.FONT_WEIGHT_BOLD); g.set_font_size(size); e = g.text_extents(text); w = w or e[2] + 26; h = size + 13
        self._round(g, cx - w / 2, y, w, h, 4); g.set_source_rgba(*color, .95 if on else .10); g.fill()
        g.set_source_rgba(0, 0, 0, .92) if on else g.set_source_rgba(*color, .35); g.move_to(cx - e[2] / 2 - e[0], y + h / 2 + size * .36); g.show_text(text)

    def _face(self, d):
        # everything that only changes with the minute or a degree
        s, g = self._sheet(800, 480); g.set_source_rgb(0, 0, 0); g.paint()
        hh, mm = d["hour"], d["minute"]; H, step = 142, 104; x = 400 - (4 * step + 40 - 30) / 2; text = f"{hh:>2}" if d["pm"] is not None else f"{hh:02d}"
        self._number(g, text, x, 168, H, step); self._number(g, f"{mm:02d}", x + 2 * step + 40, 168, H, step)
        for yy in (.30, .70):
            cx, cy = x + 2 * step + 6 + H * .10 * (1 - yy), 168 + H * yy
            for r, a in ((17, .06), (13, .12), (8.5, 1)): g.arc(cx, cy, r, 0, 2 * math.pi); g.set_source_rgba(*(RED if a == 1 else (1, .06, .02)), a); g.fill()
        if d["pm"] is not None: self._lamp(g, "AM", 706, 172, AMBER, not d["pm"], 54); self._lamp(g, "PM", 706, 212, AMBER, d["pm"], 54)
        for label, v, cx in (("NOZZLE " + d["size"] if d.get("size") else "NOZZLE", d["nozzle"], 150), ("BED", d["bed"], 650)):
            self._lamp(g, label, cx, 352, AMBER); t = "---" if v is None else f"{min(999, max(0, round(v))):>3}"; self._number(g, t, cx - 82, 398, 60, 46)
            g.set_line_width(3.4); g.set_source_rgb(*RED); g.arc(cx + 66, 403, 6, 0, 2 * math.pi); g.stroke()
        return s

    def draw(self, g, t, d):
        key = tuple(d.items())
        if key != self.key: self.key, self.face = key, self._face(d)
        g.save(); g.set_source_rgb(0, 0, 0); g.paint(); g.translate((self.w - 800 * self.k) / 2, (self.h - 480 * self.k) / 2); g.scale(self.k, self.k); g.set_source_surface(self.face, 0, 0); g.paint()
        # the scanner
        T = 2.8; p = (t % T) / T; tri = p * 2 if p < .5 else 2 - p * 2; pos = (.5 - .5 * math.cos(math.pi * tri)) * (N - 1); way = 1 if p < .5 else -1; w, gap, x0, y, h = 32, 6, 23, 50, 44
        for i in range(N):
            b = (pos - i) * way; v = max(math.exp(-b / 2.7) if b >= 0 else math.exp(b * 2.4), .045); x = x0 + i * (w + gap)
            if v > .1:
                g.save(); g.translate(x + w / 2, y + h / 2); g.set_operator(self.c.OPERATOR_ADD); g.set_source_surface(self.glow, -110, -110); g.paint_with_alpha(v * .8); g.restore()
            self._round(g, x, y, w, h, 5); g.set_source_rgb(min(1, v * 1.1), .17 * v * v, .07 * v * v); g.fill()
        # the voice box: three columns of lamps that whisper to themselves
        if t >= self.next: self.next = t + random.uniform(.09, .22); m = random.random(); q = .22 if math.sin(t * .55) < .35 else 1.; self.goal = [q * m * random.uniform(.45, .85), q * m, q * m * random.uniform(.45, .85)]
        for c in range(3):
            self.level[c] += (self.goal[c] - self.level[c]) * .34; n = 6 if c == 1 else 5
            for r in range(-n, n + 1):
                on = abs(r) <= .4 + self.level[c] * n; self._round(g, 336 + c * 46, 400 + r * 11 - 4, 36, 8, 2); g.set_source_rgba(*RED, .95 if on else .08); g.fill()
        g.restore()
