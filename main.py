# SPDX-License-Identifier: MIT
"""Draw one 1024x1024 newspaper front page summing up the news of
Friday 27 November 2026, using only the Python standard library.

The picture is drawn procedurally onto an RGB buffer, reduced to a
palette PNG (no gradients, no noise, so the file stays small), and
written to MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).
No network, no randomness, no clock, no external files: identical
bytes on every run.

Stories (all first reported overnight 26-27 November 2026, verified
against Reuters/BBC/CNN/AP/UN reporting before drawing):
  lead   Kuwait drone strike, 2 Italians killed, Iran denies role
  storm  US Thanksgiving storm, Macy parade postponed, outages
  gaza   9 killed overnight in Gaza, ceasefire under strain
  ebola  Congo Ebola passes 12,000 cases, 5,904 dead
  nepal  Nepal to declare ~4,000 flood-missing dead
  odesa  Two grain ships hit off Odesa, 100,000+ tonnes aboard
Ticker: World Chess Championship Game 3 draw (1.5-1.5);
  diesel tanker sinks off Ibiza, 1 dead.
"""

import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 243, 232)
INK = (18, 22, 30)
NAVY = (16, 32, 64)
NAVY2 = (24, 48, 92)
RED = (178, 28, 32)
RED2 = (214, 48, 49)
GOLD = (232, 178, 60)
CREAM = (255, 250, 235)
WHITE = (255, 255, 255)
GREY = (88, 96, 108)
LGREY = (205, 210, 216)
SKY = (52, 78, 120)
NIGHT = (10, 18, 38)
SEA = (22, 58, 92)
ORANGE = (240, 120, 30)
YELLOW = (250, 205, 70)
FLAME = (250, 88, 20)
DARK = (30, 34, 42)
GREEN = (46, 110, 72)
MGREEN = (110, 150, 110)
BROWN = (122, 84, 52)
SAND = (214, 186, 140)
TEAL = (28, 110, 118)
MAROON = (112, 26, 34)
PINK = (226, 140, 140)
BLUE = (52, 110, 180)
LBLUE = (150, 190, 225)

# ------------------------------------------------------------- bitmap font
# 5x7 glyphs, rows top to bottom, '#' = on. Uppercase + digits only:
# the whole image is set in capitals, newspaper style.
GLYPHS = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11100", "10010", "10001", "10001", "10001", "10010", "11100"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
}


class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill(PAPER)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill(self, c):
        for i in range(0, len(self.px), 3):
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def border(self, x, y, w, h, c, t=3):
        self.rect(x, y, w, t, c)
        self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c)
        self.rect(x + w - t, y, t, h, c)

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        half = t // 2
        while True:
            self.rect(x - half, y - half, t, t, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            dy = yy - cy
            dx = int((r * r - dy * dy) ** 0.5) if r * r - dy * dy >= 0 else 0
            self.rect(cx - dx, yy, 2 * dx + 1, 1, c)

    def ring(self, cx, cy, r, c, t=3):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if (r - t) ** 2 <= d2 <= r * r:
                    self.set(xx, yy, c)

    def poly(self, pts, c):
        # scanline fill, even-odd
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.rect(int(xs[i]), y, max(1, int(xs[i + 1]) - int(xs[i])), 1, c)

    def starburst(self, cx, cy, r1, r2, n, c, rot=0.0):
        import math
        pts = []
        for i in range(2 * n):
            r = r1 if i % 2 == 0 else r2
            a = rot + i * math.pi / n
            pts.append((int(cx + r * math.cos(a)), int(cy + r * math.sin(a))))
        self.poly(pts, c)


# ------------------------------------------------------------------- text
def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(cv, x, y, s, scale, c):
    for ci, ch in enumerate(s):
        g = GLYPHS.get(ch, GLYPHS[" "])
        ox = x + ci * 6 * scale
        for ry, row in enumerate(g):
            for rx, bit in enumerate(row):
                if bit == "1":
                    cv.rect(ox + rx * scale, y + ry * scale, scale, scale, c)
    return text_w(s, scale)


def draw_center(cv, cx, y, s, scale, c):
    draw_text(cv, cx - text_w(s, scale) // 2, y, s, scale, c)


def wrap_lines(s, scale, maxw):
    words = s.split(" ")
    lines, cur = [], ""
    for wd in words:
        trial = wd if not cur else cur + " " + wd
        if text_w(trial, scale) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def draw_block(cv, x, y, s, scale, c, maxw, lh=None):
    lh = lh if lh is not None else 9 * scale
    for i, ln in enumerate(wrap_lines(s, scale, maxw)):
        draw_text(cv, x, y + i * lh, ln, scale, c)
    return y + len(wrap_lines(s, scale, maxw)) * lh


# -------------------------------------------------------------- illustrations
def scene_kuwait(cv, x, y, w, h):
    cv.rect(x, y, w, h, NIGHT)
    # stars
    for sx, sy in [(30, 22), (90, 48), (170, 18), (250, 55), (330, 26),
                   (410, 44), (470, 16), (120, 78), (300, 84), (500, 66)]:
        cv.rect(x + sx, y + sy, 3, 3, WHITE)
    # moon
    cv.circle(x + w - 70, y + 44, 26, CREAM)
    cv.circle(x + w - 60, y + 36, 22, NIGHT)
    # sea
    cv.rect(x, y + h - 64, w, 64, SEA)
    for i in range(7):
        cv.hline(x + 20 + i * 72, y + h - 48 + (i % 3) * 14, 44, (46, 96, 140), 3)
    # radar station: mast + dish on the shore
    bx, by = x + 64, y + h - 64
    cv.rect(bx, by - 118, 10, 118, DARK)
    cv.rect(bx - 26, by - 6, 62, 6, DARK)
    cv.poly([(bx + 5, by - 118), (bx - 52, by - 168), (bx + 62, by - 158)], LGREY)
    cv.line(bx + 5, by - 118, bx - 52, by - 168, WHITE, 3)
    cv.rect(bx - 52, by - 118, 8, 118, GREY)
    # building block
    cv.rect(x + 150, y + h - 150, 120, 86, (44, 52, 68))
    for wy in range(3):
        for wx in range(4):
            cv.rect(x + 162 + wx * 28, y + h - 138 + wy * 26, 14, 12, YELLOW)
    # drones: pale quad silhouettes against the night sky, red lights
    for dx, dy in [(330, 56), (392, 92), (288, 112)]:
        cv.rect(x + dx, y + dy, 48, 8, LGREY)
        cv.rect(x + dx - 8, y + dy - 6, 12, 4, LGREY)
        cv.rect(x + dx + 44, y + dy - 6, 12, 4, LGREY)
        cv.circle(x + dx + 24, y + dy + 4, 7, LGREY)
        cv.rect(x + dx + 21, y + dy + 12, 6, 6, RED2)
    # explosion burst over the station
    ex, ey = x + 210, y + h - 168
    cv.starburst(ex, ey, 74, 34, 12, FLAME)
    cv.starburst(ex, ey, 48, 22, 12, ORANGE)
    cv.starburst(ex, ey, 26, 12, 10, YELLOW)
    cv.circle(ex, ey, 10, WHITE)
    # smoke
    cv.circle(ex - 52, ey - 58, 20, GREY)
    cv.circle(ex - 30, ey - 74, 26, (110, 118, 130))
    cv.circle(ex - 4, ey - 86, 18, GREY)


def scene_storm(cv, x, y, w, h):
    cv.rect(x, y, w, h, (96, 116, 140))
    cv.rect(x, y, w, 34, (70, 88, 112))
    for i in range(16):
        rx = x + 12 + i * 30
        cv.line(rx, y + 6, rx - 14, y + 44, LBLUE, 2)
    # lightning
    cv.poly([(x + 250, y + 4), (x + 266, y + 4), (x + 252, y + 34),
             (x + 268, y + 34), (x + 238, y + 72), (x + 247, y + 38),
             (x + 233, y + 38)], YELLOW)
    # grounded balloon, low and tethered
    cv.circle(x + 92, y + 72, 32, RED2)
    cv.circle(x + 80, y + 64, 9, (240, 120, 120))
    cv.rect(x + 82, y + 96, 22, 8, BROWN)
    cv.line(x + 86, y + 104, x + 70, y + h, INK, 2)
    cv.line(x + 98, y + 104, x + 114, y + h, INK, 2)
    # bent tree
    cv.line(x + 330, y + h, x + 350, y + 62, BROWN, 7)
    cv.circle(x + 358, y + 52, 26, GREEN)
    cv.circle(x + 340, y + 62, 20, GREEN)
    # house, dark, one lit window
    cv.rect(x + 398, y + 68, 66, 42, DARK)
    cv.poly([(x + 392, y + 68), (x + 431, y + 42), (x + 470, y + 68)], RED)
    cv.rect(x + 408, y + 80, 14, 14, YELLOW)
    cv.rect(x + 438, y + 80, 14, 14, (52, 58, 68))
    cv.rect(x, y + h - 12, w, 12, SEA)
    cv.hline(x + 160, y + h - 7, 52, WHITE, 2)


def scene_gaza(cv, x, y, w, h):
    cv.rect(x, y, w, h, (232, 178, 130))
    cv.rect(x, y, w, 40, (240, 150, 90))
    # damaged buildings
    cv.rect(x + 14, y + 44, 78, h - 44, (96, 88, 82))
    cv.poly([(x + 14, y + 44), (x + 44, y + 24), (x + 74, y + 44)], (96, 88, 82))
    cv.rect(x + 28, y + 60, 16, 18, INK)
    cv.rect(x + 56, y + 84, 16, 18, INK)
    cv.rect(x + 108, y + 58, 66, h - 58, (120, 110, 102))
    cv.rect(x + 120, y + 70, 15, 16, INK)
    cv.rect(x + 144, y + 88, 15, 16, INK)
    cv.rect(x + 190, y + 72, 54, h - 72, (140, 130, 120))
    # smoke plume
    cv.circle(x + 168, y + 44, 18, GREY)
    cv.circle(x + 188, y + 30, 24, (110, 112, 116))
    cv.circle(x + 214, y + 20, 16, GREY)
    # rubble
    for rx, rw in [(14, 40), (70, 52), (150, 44), (220, 34)]:
        cv.poly([(x + rx, y + h), (x + rx + rw // 2, y + h - 14),
                 (x + rx + rw, y + h)], (72, 66, 60))
    # candle of remembrance, standing on the third building
    cv.rect(x + 208, y + 44, 9, 28, GOLD)
    cv.poly([(x + 212, y + 32), (x + 218, y + 44), (x + 207, y + 44)], YELLOW)


def scene_ebola(cv, x, y, w, h):
    cv.rect(x, y, w, h, MAROON)
    # clinic tent
    cv.poly([(x + 14, y + h - 10), (x + 92, y + 16), (x + 170, y + h - 10)], CREAM)
    cv.poly([(x + 42, y + h - 10), (x + 92, y + 44), (x + 142, y + h - 10)], RED)
    cv.rect(x + 84, y + 52, 16, 16, RED)
    cv.rect(x + 78, y + 58, 28, 5, WHITE)
    # spiky virus shapes (abstract, no gore)
    for cx, cy, r in [(222, 32, 16), (252, 62, 11), (208, 66, 10)]:
        cv.circle(x + cx, y + cy, r, (200, 60, 70))
        for ang in range(0, 360, 45):
            import math
            a = math.radians(ang)
            cv.line(x + cx, y + cy, int(x + cx + (r + 8) * math.cos(a)),
                    int(y + cy + (r + 8) * math.sin(a)), (200, 60, 70), 2)
            cv.circle(int(x + cx + (r + 8) * math.cos(a)),
                      int(y + cy + (r + 8) * math.sin(a)), 3, (200, 60, 70))
    # PPE figure: hooded silhouette
    cv.circle(x + 236, y + 88, 12, YELLOW)
    cv.rect(x + 224, y + 96, 24, 14, YELLOW)
    cv.rect(x + 231, y + 84, 10, 7, (60, 120, 180))


def scene_nepal(cv, x, y, w, h):
    cv.rect(x, y, w, h, LBLUE)
    # mountains
    cv.poly([(x + 4, y + h - 28), (x + 80, y + 10), (x + 156, y + h - 28)], (96, 110, 130))
    cv.poly([(x + 60, y + 34), (x + 80, y + 10), (x + 100, y + 34),
             (x + 90, y + 40), (x + 80, y + 34), (x + 70, y + 40)], WHITE)
    cv.poly([(x + 116, y + h - 28), (x + 188, y + 22), (x + 260, y + h - 28)], (120, 132, 150))
    cv.poly([(x + 172, y + 42), (x + 188, y + 22), (x + 204, y + 42),
             (x + 196, y + 47), (x + 188, y + 42), (x + 180, y + 47)], WHITE)
    # valley river + debris slope
    cv.rect(x, y + h - 30, w, 30, (70, 110, 150))
    cv.poly([(x + 30, y + h - 30), (x + 130, y + h - 54), (x + 230, y + h - 30)], BROWN)
    for rx, ry in [(52, 84), (104, 94), (164, 88), (212, 96)]:
        cv.rect(x + rx, y + ry, 20, 9, (90, 74, 58))
    # small house on the slope
    cv.rect(x + 18, y + 66, 26, 18, RED)
    cv.poly([(x + 14, y + 66), (x + 31, y + 52), (x + 48, y + 66)], INK)
    # candles row
    for i in range(4):
        cv.rect(x + 236 + i * 16, y + h - 52, 5, 14, WHITE)
        cv.circle(x + 238 + i * 16, y + h - 55, 3, YELLOW)


def scene_odesa(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    cv.rect(x, y + h - 44, w, 44, SEA)
    # two cargo ships
    for sx in (18, 150):
        cv.rect(x + sx, y + 62, 116, 24, (52, 58, 68))
        cv.rect(x + sx + 76, y + 44, 26, 20, WHITE)
        cv.rect(x + sx + 18, y + 52, 36, 12, BROWN)
        cv.rect(x + sx + 6, y + 82, 104, 5, RED2)
        cv.circle(x + sx + 26, y + 40, 12, DARK)
        cv.circle(x + sx + 38, y + 28, 15, GREY)
        cv.circle(x + sx + 52, y + 16, 10, GREY)
        cv.poly([(x + sx + 18, y + 52), (x + sx + 28, y + 32),
                 (x + sx + 38, y + 52)], ORANGE)
    # wheat stalks in the foreground corner
    for i in range(3):
        wx = x + w - 38 - i * 11
        cv.line(wx, y + h - 4, wx, y + h - 34, GOLD, 3)
        for k in range(3):
            cv.circle(wx, y + h - 30 + k * 7, 4, GOLD)
    for i in range(4):
        cv.hline(x + 12 + i * 70, y + h - 26 + (i % 2) * 10, 40, WHITE, 3)


# ------------------------------------------------------------------ compose
def panel(cv, x, y, w, h, kicker, head, body, scene=None,
          head_scale=3, body_scale=2, ill_h=110):
    cv.rect(x, y, w, h, CREAM)
    if scene is not None:
        scene(cv, x + 6, y + 6, w - 12, ill_h)
        ty = y + 6 + ill_h + 6
    else:
        ty = y + 10
    cv.rect(x + 10, ty + 2, 30, 5, RED)
    draw_text(cv, x + 48, ty - 2, kicker, 2, RED)
    ty += 20
    for ln in wrap_lines(head, head_scale, w - 20):
        draw_text(cv, x + 10, ty, ln, head_scale, INK)
        ty += 9 * head_scale + 2
    ty += 1
    for ln in wrap_lines(body, body_scale, w - 20):
        draw_text(cv, x + 10, ty, ln, body_scale, (52, 56, 64))
        ty += 9 * body_scale + 1
    cv.border(x, y, w, h, INK, 3)
    return ty


def main():
    cv = Canvas(W, H)
    cv.rect(0, 0, W, H, PAPER)
    cv.border(6, 6, W - 12, H - 12, INK, 4)

    # masthead
    cv.rect(16, 16, 992, 104, NAVY)
    cv.rect(16, 16, 992, 6, GOLD)
    draw_center(cv, 512, 28, "THE WORLD IN ONE DAY", 3, GOLD)
    draw_center(cv, 512, 60, "FRIDAY 27 NOVEMBER 2026", 5, WHITE)
    cv.hline(216, 108, 592, GOLD, 2)

    # red strip
    cv.rect(16, 126, 992, 30, RED)
    draw_center(cv, 512, 133, "OVERNIGHT INTO FRIDAY: SIX STORIES, FIVE REGIONS", 2, WHITE)

    # lead story
    lx, ly, lw, lh = 16, 162, 992, 340
    cv.rect(lx, ly, lw, lh, CREAM)
    scene_kuwait(cv, lx + 6, ly + 6, 540, lh - 12)
    cv.vline(lx + 552, ly + 6, lh - 12, INK, 3)
    tx = lx + 566
    cv.rect(tx, ly + 22, 40, 6, RED)
    draw_text(cv, tx + 50, ly + 18, "LEAD STORY: MIDDLE EAST", 2, RED)
    draw_text(cv, tx, ly + 52, "KUWAIT", 6, INK)
    draw_text(cv, tx, ly + 52 + 54, "DRONE STRIKE", 6, INK)
    draw_text(cv, tx, ly + 52 + 108, "KILLS 2", 6, RED)
    y = ly + 212
    for ln in ("2 ITALIANS KILLED AT",
               "AN AIR-DEFENCE SITE.",
               "KUWAIT BLAMES IRAN.",
               "IRAN DENIES ANY ROLE."):
        draw_text(cv, tx, y, ln, 3, (40, 44, 52))
        y += 30
    cv.border(lx, ly, lw, lh, INK, 4)

    # middle row
    panel(cv, 16, 514, 490, 218, "USA",
          "STORM HITS THANKSGIVING",
          "MACY PARADE PUT OFF, 1ST TIME IN 100 YEARS. 800,000+ WITHOUT POWER.",
          scene=scene_storm, head_scale=3, body_scale=2)
    panel(cv, 518, 514, 490, 218, "GAZA",
          "9 KILLED OVERNIGHT IN GAZA",
          "CEASEFIRE UNDER STRAIN. HAMAS OFFICIAL AMONG DEAD.",
          scene=scene_gaza, head_scale=3, body_scale=2)

    # bottom row
    panel(cv, 16, 744, 322, 196, "AFRICA", "EBOLA: 12,000 CASES",
          "5,904 DEAD IN CONGO.",
          scene=scene_ebola, head_scale=3, body_scale=2, ill_h=84)
    panel(cv, 351, 744, 322, 196, "ASIA", "NEPAL: 4,000 MISSING",
          "TO BE DECLARED DEAD.",
          scene=scene_nepal, head_scale=3, body_scale=2, ill_h=84)
    panel(cv, 686, 744, 322, 196, "EUROPE", "GRAIN SHIPS HIT",
          "2 SHIPS, 100,000 TONNES.",
          scene=scene_odesa, head_scale=3, body_scale=2, ill_h=84)

    # ticker
    cv.rect(16, 948, 992, 44, INK)
    draw_text(cv, 30, 962, "ALSO:", 2, GOLD)
    draw_text(cv, 96, 962,
              "CHESS: GUKESH-SINDAROV DRAW, 1.5-1.5  *  IBIZA: TANKER SINKS, 1 DEAD",
              2, WHITE)

    # ---- palette PNG encode (deterministic: first-seen palette order)
    palette = []
    index_of = {}
    for i in range(0, len(cv.px), 3):
        c = (cv.px[i], cv.px[i + 1], cv.px[i + 2])
        if c not in index_of:
            index_of[c] = len(palette)
            palette.append(c)
    assert len(palette) <= 256, len(palette)
    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        for xx in range(W):
            i = (yy * W + xx) * 3
            raw.append(index_of[(cv.px[i], cv.px[i + 1], cv.px[i + 2])])

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 3, 0, 0, 0))
    png += chunk(b"PLTE", b"".join(bytes(c) for c in palette))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "entry.png")
        with open(path, "wb") as f:
            f.write(png)
    except OSError:
        os.makedirs("out", exist_ok=True)
        with open(os.path.join("out", "entry.png"), "wb") as f:
            f.write(png)


if __name__ == "__main__":
    main()
