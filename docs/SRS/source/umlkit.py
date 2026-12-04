"""Small UML / DFD drawing kit on top of Pillow, used for every PartnerLink SRS figure.

Everything is laid out in logical pixels, drawn at SCALE x for smooth edges, then
downsampled to OUT x (a 1300 px wide diagram becomes a crisp 2600 px PNG).
"""
from __future__ import annotations

import math
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFont

SCALE = 4
OUT = 2

INK = (34, 43, 60)
MUTED = (96, 104, 120)
FILL = (236, 242, 251)
FILL_ALT = (255, 247, 222)
FILL_SYS = (247, 249, 253)
FILL_DARK = (214, 226, 245)
FILL_GREEN = (226, 244, 234)
ACCENT = (31, 99, 200)
WHITE = (255, 255, 255)

FONT_DIR = "C:/Windows/Fonts/"


@lru_cache(maxsize=None)
def _font(size: float, bold: bool = False, italic: bool = False, mono: bool = False):
    if mono:
        name = "consolab.ttf" if bold else "consola.ttf"
    elif bold and italic:
        name = "arialbi.ttf"
    elif bold:
        name = "arialbd.ttf"
    elif italic:
        name = "ariali.ttf"
    else:
        name = "arial.ttf"
    return ImageFont.truetype(FONT_DIR + name, int(round(size * SCALE)))


class Diagram:
    def __init__(self, w: int, h: int):
        self.w, self.h = w, h
        self.img = Image.new("RGB", (w * SCALE, h * SCALE), WHITE)
        self.d = ImageDraw.Draw(self.img)

    def _pts(self, pts):
        return [(x * SCALE, y * SCALE) for x, y in pts]

    # ---- text ------------------------------------------------------------------------
    def text_size(self, txt, size=13, bold=False, italic=False, mono=False):
        f = _font(size, bold, italic, mono)
        lines = str(txt).split("\n")
        widths = [f.getlength(l) / SCALE for l in lines]
        return (max(widths) if widths else 0), size * 1.25 * len(lines)

    def text(self, x, y, txt, size=13, bold=False, italic=False, color=INK, align="center", valign="middle",
             mono=False, underline=False):
        f = _font(size, bold, italic, mono)
        lines = str(txt).split("\n")
        lh = size * 1.25
        total = lh * len(lines)
        top = y - total / 2 if valign == "middle" else (y if valign == "top" else y - total)
        for i, line in enumerate(lines):
            lw = f.getlength(line) / SCALE
            lx = x - lw / 2 if align == "center" else (x if align == "left" else x - lw)
            ly = top + i * lh + (lh - size) / 2 - size * 0.12
            self.d.text((lx * SCALE, ly * SCALE), line, font=f, fill=color)
            if underline:
                uy = ly + size * 1.12
                self.d.line([(lx * SCALE, uy * SCALE), ((lx + lw) * SCALE, uy * SCALE)], fill=color, width=SCALE)

    def label(self, x, y, txt, size=11.5, bg=WHITE, italic=False, bold=False, color=INK, pad=3):
        w, h = self.text_size(txt, size, bold, italic)
        if bg:
            self.d.rectangle(self._pts([(x - w / 2 - pad, y - h / 2 - pad / 2), (x + w / 2 + pad, y + h / 2 + pad / 2)]),
                             fill=bg)
        self.text(x, y, txt, size, bold=bold, italic=italic, color=color)

    # ---- primitives ------------------------------------------------------------------
    def line(self, pts, width=1.4, color=INK, dash=None):
        if dash:
            for a, b in zip(pts, pts[1:]):
                self._dashed(a, b, width, color, dash)
        else:
            self.d.line(self._pts(pts), fill=color, width=int(width * SCALE), joint="curve")

    def _dashed(self, a, b, width, color, dash):
        on, off = dash
        (x1, y1), (x2, y2) = a, b
        length = math.hypot(x2 - x1, y2 - y1)
        if length == 0:
            return
        ux, uy = (x2 - x1) / length, (y2 - y1) / length
        t = 0.0
        while t < length:
            e = min(t + on, length)
            self.d.line(self._pts([(x1 + ux * t, y1 + uy * t), (x1 + ux * e, y1 + uy * e)]), fill=color,
                        width=int(width * SCALE))
            t += on + off

    def rect(self, x, y, w, h, fill=FILL, outline=INK, width=1.4, radius=0, dash=None):
        if dash:
            if fill:
                self.d.rectangle(self._pts([(x, y), (x + w, y + h)]), fill=fill)
            self.line([(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)], width, outline, dash)
            return
        if radius:
            self.d.rounded_rectangle(self._pts([(x, y), (x + w, y + h)]), radius=radius * SCALE, fill=fill,
                                     outline=outline, width=int(width * SCALE))
        else:
            self.d.rectangle(self._pts([(x, y), (x + w, y + h)]), fill=fill, outline=outline, width=int(width * SCALE))

    def ellipse(self, cx, cy, rx, ry, fill=FILL, outline=INK, width=1.4):
        self.d.ellipse(self._pts([(cx - rx, cy - ry), (cx + rx, cy + ry)]), fill=fill, outline=outline,
                       width=int(width * SCALE))

    def polygon(self, pts, fill=FILL, outline=INK, width=1.4):
        self.d.polygon(self._pts(pts), fill=fill)
        if outline:
            self.d.line(self._pts(pts + [pts[0]]), fill=outline, width=int(width * SCALE), joint="curve")

    # ---- arrows ----------------------------------------------------------------------
    def head(self, tip, frm, kind, color=INK, width=1.4):
        ang = math.atan2(tip[1] - frm[1], tip[0] - frm[0])
        c, s = math.cos(ang), math.sin(ang)
        if kind in ("open", "filled"):
            L, W = 12, 6.5
            p1 = (tip[0] - L * c + W * s, tip[1] - L * s - W * c)
            p2 = (tip[0] - L * c - W * s, tip[1] - L * s + W * c)
            if kind == "open":
                self.line([p1, tip, p2], width, color)
            else:
                self.polygon([tip, p1, p2], fill=color, outline=color, width=1)
        elif kind == "hollow":
            L, W = 15, 9
            p1 = (tip[0] - L * c + W * s, tip[1] - L * s - W * c)
            p2 = (tip[0] - L * c - W * s, tip[1] - L * s + W * c)
            self.polygon([tip, p1, p2], fill=WHITE, outline=color, width=width)
        elif kind in ("diamond", "diamond_filled"):
            L, W = 11, 6
            mid = (tip[0] - L * c, tip[1] - L * s)
            back = (tip[0] - 2 * L * c, tip[1] - 2 * L * s)
            p1 = (mid[0] + W * s, mid[1] - W * c)
            p2 = (mid[0] - W * s, mid[1] + W * c)
            self.polygon([tip, p1, back, p2], fill=color if kind == "diamond_filled" else WHITE, outline=color,
                         width=width)

    def arrow(self, pts, head="filled", tail=None, dash=None, color=INK, width=1.4, label=None, label_at=0.5,
              label_size=11.5, label_dx=0, label_dy=0, label_bg=WHITE, label_italic=False):
        self.line(pts, width, color, dash)
        if head and head != "none":
            self.head(pts[-1], pts[-2], head, color, width)
        if tail:
            self.head(pts[0], pts[1], tail, color, width)
        if label:
            x, y = self.point_along(pts, label_at)
            self.label(x + label_dx, y + label_dy, label, label_size, bg=label_bg, italic=label_italic)

    @staticmethod
    def point_along(pts, frac):
        segs = list(zip(pts, pts[1:]))
        lens = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in segs]
        target = sum(lens) * frac
        for (a, b), L in zip(segs, lens):
            if target <= L and L > 0:
                t = target / L
                return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            target -= L
        return pts[-1]

    # ---- UML shapes ------------------------------------------------------------------
    def box(self, x, y, w, h, txt="", size=13, bold=False, fill=FILL, radius=6, stereo=None, sub=None):
        self.rect(x, y, w, h, fill=fill, radius=radius)
        if stereo:
            self.text(x + w / 2, y + 15, f"\u00ab{stereo}\u00bb", 10.5, italic=True, color=MUTED)
            self.text(x + w / 2, y + h / 2 + 7, txt, size, bold=bold)
        elif sub:
            self.text(x + w / 2, y + h / 2 - 9, txt, size, bold=bold)
            self.text(x + w / 2, y + h / 2 + 11, sub, 10.5, color=MUTED)
        elif txt:
            self.text(x + w / 2, y + h / 2, txt, size, bold=bold)

    def actor(self, cx, top, name, size=12.5):
        r = 11
        self.ellipse(cx, top + r, r, r, fill=WHITE)
        self.line([(cx, top + 2 * r), (cx, top + 2 * r + 30)])
        self.line([(cx - 20, top + 2 * r + 11), (cx + 20, top + 2 * r + 11)])
        self.line([(cx - 16, top + 2 * r + 56), (cx, top + 2 * r + 30), (cx + 16, top + 2 * r + 56)])
        self.text(cx, top + 2 * r + 70, name, size, bold=True)

    def cylinder(self, x, y, w, h, txt, size=12.5, fill=FILL_DARK, sub=None):
        e = 11
        self.d.rectangle(self._pts([(x, y + e), (x + w, y + h - e)]), fill=fill)
        self.ellipse(x + w / 2, y + h - e, w / 2, e, fill=fill)
        self.d.rectangle(self._pts([(x + 1, y + e), (x + w - 1, y + h - e)]), fill=fill)
        self.line([(x, y + e), (x, y + h - e)])
        self.line([(x + w, y + e), (x + w, y + h - e)])
        self.d.arc(self._pts([(x, y + h - 2 * e), (x + w, y + h)]), 0, 180, fill=INK, width=int(1.4 * SCALE))
        self.ellipse(x + w / 2, y + e, w / 2, e, fill=FILL)
        if sub:
            self.text(x + w / 2, y + h / 2 + 2, txt, size, bold=True)
            self.text(x + w / 2, y + h / 2 + 20, sub, 10.5, color=MUTED)
        else:
            self.text(x + w / 2, y + h / 2 + 5, txt, size, bold=True)

    def note(self, x, y, w, h, txt, size=11):
        c = 12
        self.polygon([(x, y), (x + w - c, y), (x + w, y + c), (x + w, y + h), (x, y + h)], fill=FILL_ALT, width=1.1)
        self.line([(x + w - c, y), (x + w - c, y + c), (x + w, y + c)], 1.1)
        self.text(x + 10, y + h / 2, txt, size, align="left")

    def uml_class(self, x, y, w, name, attrs=(), ops=(), stereo=None, size=12, row=17, fill=FILL):
        head = 30 + (14 if stereo else 0)
        ah = max(len(attrs), 1) * row + 8 if attrs is not None else 0
        oh = (len(ops) * row + 8) if ops else 0
        h = head + ah + oh
        self.rect(x, y, w, h, fill=WHITE)
        self.d.rectangle(self._pts([(x, y), (x + w, y + head)]), fill=fill)
        self.rect(x, y, w, h, fill=None)
        if stereo:
            self.text(x + w / 2, y + 12, f"\u00ab{stereo}\u00bb", 10, italic=True, color=MUTED)
            self.text(x + w / 2, y + 30, name, size + 1, bold=True)
        else:
            self.text(x + w / 2, y + head / 2, name, size + 1, bold=True)
        self.line([(x, y + head), (x + w, y + head)], 1.2)
        for i, a in enumerate(attrs or ()):
            self.text(x + 8, y + head + 4 + row * i + row / 2, a, 11, align="left")
        if ops:
            oy = y + head + ah
            self.line([(x, oy), (x + w, oy)], 1.2)
            for i, o in enumerate(ops):
                self.text(x + 8, oy + 4 + row * i + row / 2, o, 11, align="left")
        return (x, y, w, h)

    # ---- sequence / communication ---------------------------------------------------
    def lifeline(self, cx, top, bottom, name, kind="box", w=None, stereo=None):
        if kind == "actor":
            self.actor(cx, top, name)
            start = top + 96
        else:
            w = w or self.text_size(name, 12.5, bold=True)[0] + 26
            h = 44 if stereo else 36
            self.rect(cx - w / 2, top, w, h, fill=FILL, radius=3)
            if stereo:
                self.text(cx, top + 13, f"\u00ab{stereo}\u00bb", 10, italic=True, color=MUTED)
                self.text(cx, top + 29, name, 12.5, bold=True)
            else:
                self.text(cx, top + h / 2, name, 12.5, bold=True)
            start = top + h
        self.line([(cx, start), (cx, bottom)], 1.1, MUTED, dash=(6, 5))
        return start

    def activation(self, cx, y1, y2, w=12):
        self.rect(cx - w / 2, y1, w, y2 - y1, fill=WHITE, width=1.2)

    def msg(self, x1, x2, y, txt, reply=False, size=11.5, num=None):
        label = f"{num}: {txt}" if num else txt
        if x1 == x2:
            pts = [(x1 + 6, y), (x1 + 46, y), (x1 + 46, y + 22), (x1 + 6, y + 22)]
            self.arrow(pts, head="filled", width=1.3)
            w, h = self.text_size(label, size)
            self.d.rectangle(self._pts([(x1 + 51, y + 11 - h / 2 - 1), (x1 + 57 + w, y + 11 + h / 2 + 1)]), fill=WHITE)
            self.text(x1 + 54, y + 11, label, size, align="left")
            return
        self.arrow([(x1, y), (x2, y)], head="open" if reply else "filled", dash=(7, 5) if reply else None, width=1.3)
        self.label((x1 + x2) / 2, y - 11, label, size, italic=reply, pad=2)

    def fragment(self, x, y, w, h, op, guards=()):
        self.rect(x, y, w, h, fill=None, width=1.2)
        tw = self.text_size(op, 11.5, bold=True)[0] + 18
        self.polygon([(x, y), (x + tw, y), (x + tw, y + 14), (x + tw - 8, y + 22), (x, y + 22)], fill=WHITE, width=1.1)
        self.text(x + 8, y + 11, op, 11.5, bold=True, align="left")
        for gy, gtxt in guards:
            gw, gh = self.text_size(gtxt, 11, italic=True)
            if gy is not None:
                self.line([(x, gy), (x + w, gy)], 1.1, dash=(7, 5))
                gx, gyy = x + 10, gy + 12
            else:
                gx, gyy = x + tw + 8, y + 12
            self.d.rectangle(self._pts([(gx - 2, gyy - gh / 2), (gx + gw + 2, gyy + gh / 2)]), fill=WHITE)
            self.text(gx, gyy, gtxt, 11, italic=True, align="left")

    def comm_link(self, a, b, msgs, side=1, size=11):
        """Communication diagram link with numbered messages and a small direction arrow."""
        self.line([a, b], 1.3)
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        nx, ny = -math.sin(ang) * 18 * side, math.cos(ang) * 18 * side
        ax0, ay0 = mx + nx - math.cos(ang) * 16, my + ny - math.sin(ang) * 16
        ax1, ay1 = mx + nx + math.cos(ang) * 16, my + ny + math.sin(ang) * 16
        self.arrow([(ax0, ay0), (ax1, ay1)], head="filled", width=1.3)
        txt = "\n".join(msgs)
        if abs(math.cos(ang)) < 0.95:
            # mostly vertical link: put the text beside the arrow, aligned away from the line
            w, h = self.text_size(txt, size)
            ax = mx + nx + (12 if nx >= 0 else -12)
            x0 = ax if nx >= 0 else ax - w
            self.d.rectangle(self._pts([(x0 - 3, my + ny - h / 2 - 2), (x0 + w + 3, my + ny + h / 2 + 2)]), fill=WHITE)
            self.text(x0, my + ny, txt, size, align="left")
        else:
            self.label(mx + nx * 2.2, my + ny * 2.2, txt, size, bg=WHITE)

    # ---- activity / state ------------------------------------------------------------
    def start(self, cx, cy, r=10):
        self.ellipse(cx, cy, r, r, fill=INK)

    def end(self, cx, cy, r=12):
        self.ellipse(cx, cy, r, r, fill=WHITE)
        self.ellipse(cx, cy, r - 5, r - 5, fill=INK, outline=INK)

    def diamond(self, cx, cy, w=34, h=34):
        self.polygon([(cx, cy - h / 2), (cx + w / 2, cy), (cx, cy + h / 2), (cx - w / 2, cy)], fill=FILL_ALT)

    def action(self, cx, cy, txt, w=None, h=40, size=12, fill=FILL):
        tw, th = self.text_size(txt, size)
        w = w or tw + 30
        h = max(h, th + 16)
        self.rect(cx - w / 2, cy - h / 2, w, h, fill=fill, radius=14)
        self.text(cx, cy, txt, size)
        return w, h

    # ---- data flow diagrams (Gane-Sarson notation) -----------------------------------
    def dfd_process(self, cx, cy, num, name, w=190, h=92, size=12):
        x, y = cx - w / 2, cy - h / 2
        self.rect(x, y, w, h, fill=FILL, radius=12)
        self.line([(x, y + 26), (x + w, y + 26)], 1.2)
        self.text(cx, y + 13, num, 11.5, bold=True, color=MUTED)
        self.text(cx, y + 26 + (h - 26) / 2, name, size)
        return x, y, w, h

    def dfd_store(self, x, y, w, sid, name, h=36, size=11.5):
        self.d.rectangle(self._pts([(x, y), (x + w, y + h)]), fill=FILL_ALT)
        self.line([(x + w, y), (x, y), (x, y + h), (x + w, y + h)], 1.3)
        self.line([(x + 44, y), (x + 44, y + h)], 1.2)
        self.text(x + 22, y + h / 2, sid, 11.5, bold=True)
        self.text(x + 54, y + h / 2, name, size, align="left")
        return x, y, w, h

    def dfd_entity(self, x, y, w, h, name, sub=None):
        self.rect(x + 5, y + 5, w, h, fill=FILL_DARK, outline=INK, width=1.2)
        self.rect(x, y, w, h, fill=WHITE, width=1.5)
        if sub:
            self.text(x + w / 2, y + h / 2 - 8, name, 13, bold=True)
            self.text(x + w / 2, y + h / 2 + 11, sub, 10.5, color=MUTED)
        else:
            self.text(x + w / 2, y + h / 2, name, 13, bold=True)

    def flow(self, pts, label=None, label_at=0.5, dx=0, dy=0, size=10.5, both=False):
        self.arrow(pts, head="filled", tail="filled" if both else None, width=1.3, label=label, label_at=label_at,
                   label_dx=dx, label_dy=dy, label_size=size)

    def save(self, path):
        self.img.resize((self.w * OUT, self.h * OUT), Image.LANCZOS).save(path, dpi=(300, 300))
        return path
