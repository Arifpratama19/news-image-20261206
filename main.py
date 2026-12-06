#!/usr/bin/env python3
"""THE WORLD TODAY -- 6 December 2026.

A one-page newspaper front page, drawn entirely in code with the Python
standard library only.  The program renders a 1024x1024 PNG with a pure
Python PNG encoder (struct + zlib) and a hand-designed 5x7 bitmap font,
then writes it to <MAKEFUN_OUTPUT_DIR>/entry.png.

Layout: masthead, one lead story with a drawn scene, then 47 more dated
stories in four columns, with three further code-drawn scenes topping
three of the columns.  48 stories, 30+ regions, all dated 6 December 2026.

Deterministic: no clock, no unseeded randomness.  Four runs produce
byte-identical output.
"""

import os
import struct
import sys
import zlib

WIDTH = 1024
HEIGHT = 1024
MARGIN = 24
COLS = 4
GAP = 10
COL_W = (WIDTH - 2 * MARGIN - (COLS - 1) * GAP) // COLS  # 236

INK = (20, 20, 20)          # near-black text
PAPER = (250, 248, 240)     # newsprint off-white
RULE = (40, 40, 40)
ACCENT = (150, 20, 20)      # deep red for kickers / rules
MUTED = (90, 88, 82)

# ---------------------------------------------------------------------------
# 5x7 bitmap font, designed for this page.  Each glyph is 7 rows of 5 bits,
# stored as 7 integers (bit 4 = leftmost column).  Only capitals, digits and
# common punctuation are defined; text is upper-cased before drawing.
# ---------------------------------------------------------------------------

FONT = {
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    " ": (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00),
    ".": (0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x0C),
    ",": (0x00, 0x00, 0x00, 0x00, 0x0C, 0x04, 0x08),
    ":": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x0C, 0x00),
    ";": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x04, 0x08),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x06, 0x04, 0x00, 0x04),
    "-": (0x00, 0x00, 0x00, 0x0E, 0x00, 0x00, 0x00),
    "'": (0x04, 0x04, 0x08, 0x00, 0x00, 0x00, 0x00),
    '"': (0x0A, 0x0A, 0x00, 0x00, 0x00, 0x00, 0x00),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "/": (0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "%": (0x19, 0x1A, 0x02, 0x04, 0x08, 0x0B, 0x13),
    "+": (0x00, 0x04, 0x04, 0x0E, 0x04, 0x04, 0x00),
    "=": (0x00, 0x00, 0x1F, 0x00, 0x1F, 0x00, 0x00),
    "*": (0x00, 0x15, 0x0E, 0x1F, 0x0E, 0x15, 0x00),
    "#": (0x0A, 0x0A, 0x1F, 0x0A, 0x1F, 0x0A, 0x0A),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    "@": (0x0E, 0x11, 0x17, 0x15, 0x16, 0x10, 0x0E),
    "°": (0x06, 0x09, 0x09, 0x06, 0x00, 0x00, 0x00),
    "·": (0x00, 0x00, 0x00, 0x0C, 0x0C, 0x00, 0x00),
}

# Characters that must be folded to plain ASCII before drawing.
FOLD = {
    "É": "E", "È": "E", "Ê": "E", "Ë": "E", "Á": "A", "À": "A", "Â": "A",
    "Ä": "A", "Ã": "A", "Å": "A", "Í": "I", "Ì": "I", "Î": "I", "Ï": "I",
    "Ó": "O", "Ò": "O", "Ô": "O", "Ö": "O", "Õ": "O", "Ú": "U", "Ù": "U",
    "Û": "U", "Ü": "U", "Ý": "Y", "Ñ": "N", "Ç": "C", "Š": "S", "Ž": "Z",
    "‘": "'", "’": "'", "“": '"', "”": '"', "–": "-", "—": "-", "…": "...",
    "×": "X", "£": "GBP", "€": "EUR",
}


def clean(text):
    """Upper-case and fold to the glyphs the font can draw."""
    out = []
    for ch in text.upper():
        if ch in FOLD:
            out.append(FOLD[ch])
        elif ch in FONT:
            out.append(ch)
        elif ch == " ":
            out.append(ch)
        # unknown characters are dropped silently
    return "".join(out)


def wrap(text, max_chars):
    """Greedy word wrap; returns a list of lines, each <= max_chars."""
    words = text.split()
    lines = []
    cur = ""
    for w in words:
        if not cur:
            cur = w
        elif len(cur) + 1 + len(w) <= max_chars:
            cur += " " + w
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_width(text, scale):
    """Pixel width of text at the given scale (6 px per char cell)."""
    return len(text) * 6 * scale


# ---------------------------------------------------------------------------
# Canvas: an RGB pixel buffer with drawing primitives.
# ---------------------------------------------------------------------------

class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        r, g, b = bg
        for i in range(0, len(self.px), 3):
            self.px[i] = r
            self.px[i + 1] = g
            self.px[i + 2] = b

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        r, g, b = color
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i] = r
                self.px[i + 1] = g
                self.px[i + 2] = b

    def hline(self, x, y, w, color):
        self.rect(x, y, w, 1, color)

    def vline(self, x, y, h, color):
        self.rect(x, y, 1, h, color)

    def line(self, x0, y0, x1, y1, color):
        """Bresenham line."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color):
        """Filled circle (midpoint scan)."""
        for dy in range(-r, r + 1):
            half = int((r * r - dy * dy) ** 0.5)
            self.rect(cx - half, cy + dy, 2 * half + 1, 1, color)

    def triangle(self, x0, y0, x1, y1, x2, y2, color):
        """Filled triangle by horizontal scanlines."""
        pts = sorted(((x0, y0), (x1, y1), (x2, y2)), key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = pts
        if ay == cy:
            return
        for y in range(ay, cy + 1):
            if y < by:
                t1 = (y - ay) / (by - ay) if by != ay else 0.0
                xa = ax + (bx - ax) * t1
            else:
                t1 = (y - by) / (cy - by) if cy != by else 0.0
                xa = bx + (cx - bx) * t1
            t2 = (y - ay) / (cy - ay)
            xb = ax + (cx - ax) * t2
            lo, hi = (xa, xb) if xa < xb else (xb, xa)
            self.rect(int(lo), y, int(hi) - int(lo) + 1, 1, color)

    def frame(self, x, y, w, h, color, t=1):
        self.rect(x, y, w, t, color)
        self.rect(x, y + h - t, w, t, color)
        self.rect(x, y, t, h, color)
        self.rect(x + w - t, y, t, h, color)

    # -- text -------------------------------------------------------------
    def glyph(self, x, y, ch, scale, color):
        rows = FONT.get(ch)
        if rows is None:
            return
        for r in range(7):
            bits = rows[r]
            for c in range(5):
                if bits & (1 << (4 - c)):
                    self.rect(x + c * scale, y + r * scale, scale, scale, color)

    def text(self, x, y, s, scale, color, bold=False):
        s = clean(s)
        cx = x
        for ch in s:
            self.glyph(cx, y, ch, scale, color)
            if bold:
                self.glyph(cx + 1, y, ch, scale, color)
            cx += 6 * scale
        return cx

    def text_center(self, y, s, scale, color, bold=False):
        s = clean(s)
        x = (self.w - text_width(s, scale)) // 2
        return self.text(x, y, s, scale, color, bold)

    def para(self, x, y, s, scale, color, max_w, leading, bold=False,
             max_lines=None):
        """Wrapped paragraph; returns the y just below the last line."""
        s = clean(s)
        max_chars = max(1, max_w // (6 * scale))
        lines = wrap(s, max_chars)
        if max_lines is not None:
            lines = lines[:max_lines]
        for ln in lines:
            self.text(x, y, ln, scale, color, bold)
            y += 7 * scale + leading
        return y


# ---------------------------------------------------------------------------
# Code-drawn scenes.  Each takes the canvas and a bounding box (x, y, w, h)
# and draws a small illustration inside it, with a thin frame.
# ---------------------------------------------------------------------------

SKY = (176, 208, 232)
SKY_DUSK = (232, 190, 140)
SEA = (38, 96, 140)
SEA_DARK = (24, 70, 108)
GRASS = (96, 138, 72)
DIRT = (178, 148, 108)
GREY = (120, 122, 126)
DARK = (52, 52, 56)
FLAME = (238, 120, 20)
FLAME_Y = (250, 200, 60)
SMOKE = (96, 96, 100)
TENT = (214, 196, 160)
TENT_D = (178, 158, 120)


def scene_flag(cv, x, y, w, h):
    """Scene 1 (lead): flag at half-mast over a US Army post at dawn."""
    cv.rect(x, y, w, h, SKY_DUSK)
    # sun low on the horizon, left side so it never touches the flag
    cv.circle(x + 44, y + 36, 22, (250, 214, 120))
    cv.circle(x + 44, y + 36, 15, (252, 228, 150))
    # distant hills
    cv.triangle(x, y + h, x + w // 3, y + h - 34, x + 2 * w // 3, y + h,
                (120, 128, 96))
    cv.triangle(x + w // 3, y + h, x + 2 * w // 3, y + h - 26,
                x + w, y + h, (104, 116, 86))
    # parade ground
    cv.rect(x, y + h - 30, w, 30, GRASS)
    cv.rect(x, y + h - 30, w, 3, (80, 118, 60))
    # post building with a gate
    cv.rect(x + 16, y + h - 78, 120, 48, (196, 178, 148))
    cv.rect(x + 16, y + h - 78, 120, 6, (140, 60, 50))
    cv.rect(x + 58, y + h - 56, 36, 26, DARK)
    for wx in (28, 52, 96, 112):
        cv.rect(x + wx, y + h - 68, 10, 12, (70, 90, 120))
    cv.text(x + 22, y + h - 26, "FORT HOOD", 1, (255, 255, 255))
    # flagpole, flag at half-mast (dark pole so it reads against the sky)
    px = x + w - 92
    cv.vline(px, y + 14, h - 44, DARK)
    cv.rect(px - 1, y + 14, 3, h - 44, DARK)
    cv.circle(px, y + 12, 4, (200, 170, 60))
    fw, fh = 74, 40
    fx, fy = px + 2, y + 46
    for i in range(7):
        cv.rect(fx, fy + i * (fh // 7), fw, fh // 7,
                (178, 34, 52) if i % 2 == 0 else (245, 245, 245))
    cv.rect(fx, fy, 30, 21, (40, 60, 120))
    for r in range(3):
        for c in range(4):
            cv.set(fx + 4 + c * 7, fy + 4 + r * 6, (255, 255, 255))
    cv.frame(x, y, w, h, INK, 2)


def scene_tunnel(cv, x, y, w, h):
    """Scene 2: expressway tunnel fire in Fujian, China."""
    cv.rect(x, y, w, h, (58, 62, 70))
    # mountains
    cv.triangle(x, y + h, x + w // 4, y + 18, x + w // 2, y + h, (74, 86, 66))
    cv.triangle(x + w // 2, y + h, x + 3 * w // 4, y + 26, x + w, y + h,
                (66, 76, 60))
    # tunnel mouth
    tw, th = w // 2, h - 34
    tx, ty = x + (w - tw) // 2, y + 18
    cv.rect(tx - 8, ty - 6, tw + 16, th + 6, (150, 150, 152))
    cv.rect(tx, ty, tw, th, (18, 16, 16))
    # flames inside the tunnel
    for fx, fh, col in ((tx + 14, 46, FLAME), (tx + 34, 62, FLAME_Y),
                        (tx + 56, 40, FLAME), (tx + 76, 54, FLAME_Y),
                        (tx + 96, 38, FLAME)):
        cv.triangle(fx, ty + th, fx + 12, ty + th - fh,
                    fx + 24, ty + th, col)
    cv.circle(tx + tw // 2, ty + th - 12, 10, FLAME_Y)
    # smoke pouring out (kept inside the frame)
    cv.circle(tx + 12, ty + 2, 10, SMOKE)
    cv.circle(tx + 34, ty - 2, 12, (120, 120, 124))
    cv.circle(tx + 62, ty + 4, 9, SMOKE)
    cv.circle(tx + tw - 18, ty + 0, 11, (120, 120, 124))
    # road and a stopped truck
    cv.rect(x, y + h - 22, w, 22, (44, 44, 46))
    for dx in range(6, w, 26):
        cv.rect(x + dx, y + h - 12, 14, 3, (240, 220, 60))
    cv.rect(x + 12, y + h - 52, 44, 22, (180, 60, 40))
    cv.rect(x + 56, y + h - 48, 18, 18, (90, 120, 150))
    cv.circle(x + 24, y + h - 28, 5, DARK)
    cv.circle(x + 46, y + h - 28, 5, DARK)
    cv.circle(x + 66, y + h - 28, 5, DARK)
    cv.frame(x, y, w, h, INK, 2)


def scene_sea(cv, x, y, w, h):
    """Scene 3: an F-16 down in the Strait of Hormuz; rescue boat below."""
    cv.rect(x, y, w, h, SKY)
    cv.circle(x + w - 36, y + 26, 18, (250, 226, 140))
    # clouds
    for cx, cy, r in ((x + 60, y + 22, 12), (x + 76, y + 26, 15),
                      (x + 92, y + 22, 11), (x + 150, y + 30, 13)):
        cv.circle(cx, cy, r, (245, 245, 248))
    # sea
    cv.rect(x, y + h - 62, w, 62, SEA)
    cv.rect(x, y + h - 62, w, 3, SEA_DARK)
    for wy in (y + h - 48, y + h - 34, y + h - 18):
        for wx in range(x + 8, x + w - 20, 34):
            cv.line(wx, wy, wx + 12, wy - 4, (190, 220, 240))
            cv.line(wx + 12, wy - 4, wx + 24, wy, (190, 220, 240))
    # F-16 silhouette banking away: long nose, swept delta wing, tail fin
    jx, jy = x + w // 2 - 30, y + 30
    cv.triangle(jx, jy + 6, jx + 84, jy + 12, jx + 4, jy + 14, (70, 76, 84))
    cv.triangle(jx + 34, jy + 8, jx + 52, jy - 10, jx + 56, jy + 10,
                (70, 76, 84))
    cv.triangle(jx + 10, jy + 6, jx + 18, jy - 8, jx + 24, jy + 8,
                (70, 76, 84))
    cv.circle(jx + 86, jy + 12, 3, FLAME_Y)
    # parachute and pilot, left side below the clouds
    px, py = x + 46, y + 58
    cv.triangle(px - 26, py, px, py - 22, px + 26, py, (230, 90, 60))
    cv.line(px - 26, py, px, py + 18, INK)
    cv.line(px + 26, py, px, py + 18, INK)
    cv.line(px, py - 22, px, py + 18, INK)
    cv.circle(px, py + 22, 4, DARK)
    # orange rescue boat
    bx, by = x + w - 128, y + h - 46
    cv.rect(bx, by, 92, 12, (232, 110, 30))
    cv.triangle(bx, by, bx + 92, by, bx + 84, by + 12, (210, 90, 24))
    cv.rect(bx + 30, by - 14, 30, 14, (245, 245, 245))
    cv.rect(bx + 36, by - 10, 8, 6, (40, 90, 140))
    cv.rect(bx + 48, by - 10, 8, 6, (40, 90, 140))
    cv.frame(x, y, w, h, INK, 2)


def scene_tents(cv, x, y, w, h):
    """Scene 4: storm floods a tent camp in Gaza."""
    cv.rect(x, y, w, h, (148, 158, 172))
    # storm clouds (kept inside the frame)
    for cx, cy, r in ((x + 30, y + 24, 15), (x + 58, y + 20, 17),
                      (x + 92, y + 26, 13), (x + w - 50, y + 22, 16),
                      (x + w - 84, y + 26, 12)):
        cv.circle(cx, cy, r, (96, 102, 114))
    # rain streaks
    for rx in range(x + 6, x + w - 6, 18):
        cv.line(rx, y + 34, rx - 5, y + 52, (210, 222, 238))
        cv.line(rx + 8, y + 56, rx + 3, y + 72, (210, 222, 238))
    # ground, flooded
    cv.rect(x, y + h - 30, w, 30, (120, 108, 88))
    cv.rect(x, y + h - 30, w, 6, (110, 140, 170))
    cv.rect(x + 20, y + h - 22, 70, 4, (150, 178, 205))
    cv.rect(x + w - 110, y + h - 20, 84, 4, (150, 178, 205))
    # tents
    for tx in (x + 14, x + 84, x + 154):
        cv.triangle(tx, y + h - 30, tx + 30, y + h - 76, tx + 60, y + h - 30,
                    TENT)
        cv.triangle(tx + 22, y + h - 30, tx + 30, y + h - 52,
                    tx + 38, y + h - 30, TENT_D)
        cv.line(tx, y + h - 30, tx + 30, y + h - 76, (120, 102, 78))
        cv.line(tx + 60, y + h - 30, tx + 30, y + h - 76, (120, 102, 78))
    cv.frame(x, y, w, h, INK, 2)


# ---------------------------------------------------------------------------
# Stories.  All dated Sunday 6 December 2026: events that happened, or were
# first widely reported, on that day (researched from live news feeds).
# Lead: (region, headline, deck).  Grid: (region, headline, deck).
# ---------------------------------------------------------------------------

LEAD = (
    "UNITED STATES - FORT HOOD, TEXAS",
    "US ARMY EXECUTES FORT HOOD GUNMAN BY FIRING SQUAD",
    "Nidal Hasan, the Army major who killed 13 people at the Texas base "
    "in 2009, dies in the first US military execution by firing squad "
    "since 1945. The Supreme Court and lower courts rejected last-minute "
    "appeals. Crowds gather outside the gates as the sentence is carried "
    "out at dawn.",
)

GRID = [
    ("CHINA", "TUNNEL FIRE KILLS 26 IN CHINA",
     "Blaze in a Fujian expressway tunnel traps vehicles."),
    ("PAKISTAN", "8 KILLED IN PAKISTAN MINE ATTACK",
     "Militants storm Reko Diq camp; Australians dead."),
    ("IRAN", "F-16 DOWN NEAR HORMUZ; PILOT SAVED",
     "US jet crashes by the strait; drone boat rescues pilot."),
    ("SAUDI ARABIA", "SAUDIS ANSWER HOUTHI THREAT",
     "Coalition strikes after rebels threaten Riyadh."),
    ("YEMEN", "HOUTHI MISSILE HITS SAUDI PORT",
     "Ballistic missile strikes the pier at Farasan."),
    ("UNITED STATES", "DEMOCRATS PRESS IRAN WAR LEVERAGE",
     "Shutdown talks turn on war powers as strikes go on."),
    ("UNITED KINGDOM", "UK: 600,000 RUSSIANS KILLED",
     "Spy chief puts Russian war dead above 600,000."),
    ("CHINA", "CHINA TESTED SPACE MISSILE SHIELD",
     "Reuters: Beijing tested satellite interception."),
    ("UNITED NATIONS", "UN: HORMUZ CAN REOPEN",
     "Chief: strait can reopen if US respects Iran rights."),
    ("UNITED STATES", "TSMC BREAKS GROUND ON 5TH FAB",
     "Trump attends Arizona ceremony for new chip plant."),
    ("GAZA", "STORMS FLOOD GAZA TENT CAMPS",
     "Rain swamps camps; 220,000 displaced hit."),
    ("UNITED STATES", "NVIDIA DEFERS QUARTERLY REPORT",
     "Chip giant cites flaws in financial controls."),
    ("UNITED STATES", "HUANG: 'I DO NOT RECALL' 250 TIMES",
     "Nvidia chief repeats phrase in closed testimony."),
    ("UNITED STATES", "WALTZ NAMED PRESS SECRETARY",
     "Trump picks UN envoy Mike Waltz as spokesman."),
    ("UNITED STATES", "BOLTON GETS SIX MONTHS",
     "Ex-security adviser sentenced in records case."),
    ("VENEZUELA", "GONZALEZ RETURNS TO VENEZUELA",
     "Opposition leader back after 27 months in exile."),
    ("GAMBIA", "GAMBIANS VOTE WITH MARBLES",
     "Barrow seeks third term; results due tonight."),
    ("SWEDEN", "SWEDEN PARTIES AGREE BUDGET",
     "Four governing parties strike deal; vote 9 Dec."),
    ("ENGLAND", "UNITED FANS DELAY TEAM BUS",
     "Protest blocks Carrington exit; United win 3-1."),
    ("UNITED STATES", "FORTNITE INFINITE SEASON 1 OUT",
     "Epic ends Chapters system with a new map."),
    ("JAPAN", "FUJIFILM UNVEILS X-T6 CAMERA",
     "40.2MP sensor, white-pixel autofocus lead launch."),
    ("UNITED STATES", "AI MODELS FIND CRYPTO WEAKNESS",
     "OpenAI, Anthropic say models exposed encryption flaws."),
    ("QATAR", "QATAR: HORMUZ COST BILLIONS",
     "LNG expansion delayed as strait crisis bites."),
    ("RUSSIA", "LAVROV: NO UKRAINE IN NATO",
     "Moscow will never accept Kyiv in alliance."),
    ("ARGENTINA", "ARGENTINA SANCTIONS ISRAEL FUNDS",
     "Three funds hit over Falklands oil stakes."),
    ("GREECE", "GREEK TAX SITE HIT BY CYBERATTACK",
     "Portal taken offline temporarily after attack."),
    ("CUBA", "CUBA CONDEMNS LEAFLET PLANE",
     "Havana calls airspace violation after drop."),
    ("INDIA", "MODI VISITS MADURAI TEMPLE",
     "PM's 6 Dec visit falls on Babri anniversary."),
    ("LEBANON", "HEZBOLLAH LAUNCHES NEW MOVEMENT",
     "Group turns to politics as protests hit day five."),
    ("AUSTRALIA", "HEATWAVE TOPS 40C IN AUSTRALIA",
     "Fire warnings across the east as heat rolls on."),
    ("AUSTRALIA", "TSZYU FACES VALENZUELA IN US",
     "Aussie boxer makes his American debut."),
    ("AUSTRALIA", "SIXERS CLAIM WBBL TITLE",
     "Sydney win dramatic final to take Big Bash."),
    ("THAILAND", "THAI PM PREPS FOR DEBATE",
     "Anutin tells ministers to ready no-confidence answers."),
    ("INDONESIA", "26 VICTIMS NAMED IN FACTORY FIRE",
     "Banten police identify dead from Cikande blaze."),
    ("INDONESIA", "PRABOWO URGES PAPUA RESTRAINT",
     "President calls for calm after deadly unrest."),
    ("INDONESIA", "BALI STORMS: 27C, RAIN ALL DAY",
     "Thunderstorms due Sunday; 12mm of rain expected."),
    ("UNITED STATES", "NFL WEEK 13 KICKS OFF SUNDAY",
     "Bills visit Patriots; Texans face Steelers at night."),
    ("UNITED STATES", "TRUMP DEFENDS IRAN WAR",
     "President tells defence forum Tehran held world hostage."),
    ("IRAQ", "CROWDS FILL BAGHDAD SQUARE",
     "Tens of thousands rally after cleric Sadr's call."),
    ("ISRAEL", "FLYDUBAI RESUMES ISRAEL FLIGHTS",
     "First flight lands in Tel Aviv since September."),
    ("FRANCE", "FRANCE TO HALVE RUSSIAN VISAS",
     "Tourist visas cut between 2025 and 2027."),
    ("FRANCE", "FRANCE DEPORTS CLIMATE SCHOLAR",
     "Swedish academic Malm held overnight, expelled."),
    ("SOMALIA", "SOMALIA REJECTS SOMALILAND MOVE",
     "Deputy PM reaffirms disapproval of Israel step."),
    ("UNITED STATES", "PRINCETON SCHOLAR FREED BY JUDGE",
     "Chinese researcher released from ICE detention."),
    ("UNITED KINGDOM", "MI6 CHIEF WARNS OF AI RISKS",
     "Spy boss urges West-China cooperation on AI."),
    ("EUROPEAN UNION", "EU WEIGHS CARBON CAPTURE RULE",
     "Big oil may have to capture carbon to sell fuel."),
    ("TURKEY", "TURKEY CALLS FOR DEFENCE BLOC",
     "Foreign minister urges regional pact at Doha."),
]


# ---------------------------------------------------------------------------
# Pure-Python PNG encoder (RGB, 8-bit, filter 0 per row).
# ---------------------------------------------------------------------------

import hashlib


def _chunk(tag, data):
    out = struct.pack(">I", len(data)) + tag + data
    out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    return out


def encode_png(cv):
    raw = bytearray()
    w, h = cv.w, cv.h
    for y in range(h):
        raw.append(0)  # filter: none
        start = y * w * 3
        raw += cv.px[start:start + w * 3]
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    return png


# ---------------------------------------------------------------------------
# Page layout.
# ---------------------------------------------------------------------------

# Column stacks: (scene or None, number of stories).  14 + 11 + 11 + 11 = 47.
COL_PLAN = [
    (None, 14),
    (scene_tunnel, 11),
    (scene_sea, 11),
    (scene_tents, 11),
]

SCENE_H = 118
STORY_H = 47


def col_x(i):
    return MARGIN + i * (COL_W + GAP)


def draw_story(cv, x, y, region, headline, deck):
    """One grid brief, exactly STORY_H tall (kicker 8 + headline 30 + deck 7)."""
    cv.text(x, y, region + "  -  6 DEC", 1, ACCENT, bold=True)
    y += 8
    cv.para(x, y, headline, 2, INK, COL_W, 1, bold=True, max_lines=2)
    y += 30
    cv.para(x, y, deck, 1, MUTED, COL_W, 0, max_lines=1)
    return y + 8


def render():
    cv = Canvas(WIDTH, HEIGHT, PAPER)

    # ---- masthead ------------------------------------------------------
    cv.hline(MARGIN, 14, WIDTH - 2 * MARGIN, INK)
    cv.text_center(24, "THE WORLD TODAY", 6, INK, bold=True)
    cv.text_center(72, "SUNDAY 6 DECEMBER 2026  |  VOL. XII - NO. 340  |  PRICE $2.00",
                   1, MUTED)
    cv.rect(MARGIN, 88, WIDTH - 2 * MARGIN, 3, INK)
    cv.hline(MARGIN, 94, WIDTH - 2 * MARGIN, INK)

    # ---- lead story ----------------------------------------------------
    lx = MARGIN
    lw = 596
    cv.text(lx, 106, LEAD[0], 1, ACCENT, bold=True)
    cv.para(lx, 118, LEAD[1], 3, INK, lw, 2, bold=True, max_lines=3)
    cv.para(lx, 196, LEAD[2], 1, INK, lw, 1, max_lines=5)
    cv.hline(lx, 252, lw, RULE)
    cv.text(lx, 260, "BY THE NUMBERS: 13 KILLED IN 2009 - 26 KILLED IN TUNNEL "
                     "FIRE - 600,000+ WAR DEAD", 1, MUTED)
    cv.text(lx, 272, "220,000 DISPLACED BY GAZA STORMS - 8 KILLED AT REKO DIQ "
                     "MINE - 40C HEAT IN AUSTRALIA", 1, MUTED)

    # lead scene, right
    sx = 636
    sw = WIDTH - MARGIN - sx
    scene_flag(cv, sx, 106, sw, 168)
    cv.text(sx, 280, "FLAG AT HALF-MAST AT FORT HOOD, TEXAS.", 1, MUTED)

    # ---- section header ------------------------------------------------
    cv.rect(MARGIN, 300, WIDTH - 2 * MARGIN, 2, INK)
    cv.text(MARGIN, 308, "THE WORLD IN BRIEF  -  47 MORE STORIES, DATED 6 DECEMBER 2026",
            1, INK, bold=True)
    cv.hline(MARGIN, 322, WIDTH - 2 * MARGIN, RULE)

    # ---- grid ----------------------------------------------------------
    idx = 0
    for ci, (scene, n) in enumerate(COL_PLAN):
        x = col_x(ci)
        y = 330
        if scene is not None:
            scene(cv, x, y, COL_W, SCENE_H)
            captions = {
                scene_tunnel: "FIRE IN A FUJIAN TUNNEL, CHINA.",
                scene_sea: "RESCUE IN THE STRAIT OF HORMUZ.",
                scene_tents: "STORM FLOODS A TENT CAMP, GAZA.",
            }
            cv.text(x, y + SCENE_H + 4, captions[scene], 1, MUTED)
            y += SCENE_H + 15
        for _ in range(n):
            region, headline, deck = GRID[idx]
            idx += 1
            draw_story(cv, x, y, region, headline, deck)
            y += STORY_H

    # ---- footer --------------------------------------------------------
    cv.hline(MARGIN, 994, WIDTH - 2 * MARGIN, RULE)
    cv.text_center(1000, "WEATHER: BALI 27/22 THUNDERSTORMS - SYDNEY 41C HEATWAVE - "
                         "LONDON 9/5 RAIN - NEW YORK 4/-1 CLEAR", 1, MUTED)
    cv.text_center(1012, "PRINTED IN JAKARTA - ALL STORIES DATED SUNDAY 6 DECEMBER 2026",
                   1, MUTED)
    return cv


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "out"
    os.makedirs(outdir, exist_ok=True)
    cv = render()
    data = encode_png(cv)
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    regions = {clean(r) for r, _, _ in GRID} | {clean(LEAD[0].split(" - ")[0])}
    digest = hashlib.sha256(data).hexdigest()
    print("wrote %s (%d bytes, sha256 %s)" % (path, len(data), digest))
    print("stories: %d (1 lead + %d grid), regions: %d"
          % (1 + len(GRID), len(GRID), len(regions)))
    print("regions: %s" % ", ".join(sorted(regions)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
