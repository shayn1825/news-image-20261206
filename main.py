#!/usr/bin/env python3
"""news-image-20261206 — one image summing up Sunday 6 December 2026.

Deterministic Python 3.13 stdlib renderer: draws a midnight-navy front page
with a fresh 5x7 bitmap font written in this session. No network, no files
read. Two runs write identical bytes.
Run: mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
Layout variants (dev only): MAKEFUN_LAYOUT=A|B|C, default A.
"""
import os
import struct
import zlib

W = H = 1024

NAVY = (13, 27, 46)
PANEL = (18, 38, 63)
PANEL2 = (25, 50, 79)
WHITE = (245, 241, 232)
GOLD = (242, 183, 5)
RED = (230, 57, 70)
MUTED = (159, 179, 200)
TEAL = (43, 183, 165)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 cells, '#' = ink. Written fresh in this session.
FONT = {
    'A': ("..#..", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    '0': (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".....", "..#.."),
    ',': (".....", ".....", ".....", ".....", ".....", "..#..", ".#..."),
    ':': (".....", "..#..", ".....", ".....", ".....", "..#..", "....."),
    ';': (".....", "..#..", ".....", ".....", ".....", "..#..", ".#..."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    '-': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    '/': ("....#", "...#.", "...#.", "..#..", ".#...", "#....", "#...."),
    '(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    '%': ("#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"),
    '$': ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    '&': (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    '+': (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    '=': (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '\u2022': (".....", ".....", ".###.", ".###.", ".###.", ".....", "....."),
    '\u00d7': (".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "....."),
    '\u2192': (".....", "....#", "...#.", "#####", "...#.", "....#", "....."),
}

# ------------------------------------------------------------ image buffer
class Img:
    def __init__(self):
        self.px = bytearray(W * H * 3)
        self.rect(0, 0, W, H, NAVY)

    def set(self, x, y, c):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            base = (yy * W + x) * 3
            for xx in range(w):
                i = base + xx * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def border(self, x, y, w, h, c, t=2):
        self.rect(x, y, w, t, c)
        self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c)
        self.rect(x + w - t, y, t, h, c)

    def text_w(self, s, sc):
        s = s.upper()
        return len(s) * 6 * sc - sc if s else 0

    def text(self, x, y, s, sc, c):
        s = s.upper()
        cx = x
        for ch in s:
            g = FONT[ch]
            for r in range(7):
                row = g[r]
                for col in range(5):
                    if row[col] == '#':
                        self.rect(cx + col * sc, y + r * sc, sc, sc, c)
            cx += 6 * sc
        return cx

    def text_c(self, y, s, sc, c, x0=0, x1=W):
        self.text(x0 + (x1 - x0 - self.text_w(s, sc)) // 2, y, s, sc, c)

    def wrap(self, s, width, sc):
        """Greedy word wrap; every returned line fits width. Raises if a
        single word is too wide."""
        lines, cur = [], ""
        for word in s.split(" "):
            trial = word if not cur else cur + " " + word
            if self.text_w(trial, sc) <= width:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                if self.text_w(word, sc) > width:
                    raise ValueError("word too wide: %r" % word)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def png(self):
        raw = bytearray()
        stride = W * 3
        for y in range(H):
            raw.append(0)
            raw += self.px[y * stride:(y + 1) * stride]

        def chunk(typ, data):
            return (struct.pack(">I", len(data)) + typ + data +
                    struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF))

        ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
                chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
                chunk(b"IEND", b""))


# ------------------------------------------------------------------- content
DATE = "SUNDAY 6 DECEMBER 2026"

LEAD = {
    "kicker": "FORT HOOD, TEXAS - FIRST IN 65 YEARS",
    "head": ["HASAN EXECUTED", "BY FIRING SQUAD"],
    "deck": ("FORT HOOD GUNMAN NIDAL HASAN, WHO KILLED 13 IN 2009, WAS SHOT "
             "BY A FIRING SQUAD ON SATURDAY - THE FIRST US MILITARY "
             "EXECUTION SINCE 1961."),
    "foot": "13 KILLED IN 2009  \u2022  1 PM CT SATURDAY  \u2022  FIRST SINCE 1961",
}

STORIES = [
    {"tag": "MARKETS", "head": "BITCOIN UNDER $41,000",
     "deck": "Lowest since Jan 2024, halved in a month as the NSA warns AI "
             "could crack encryption."},
    {"tag": "PAKISTAN", "head": "8 KILLED AT GOLD MINE",
     "deck": "Militants storm Barrick's Reko Diq camp and seize hostages; "
             "three foreigners among the dead."},
    {"tag": "THE GULF", "head": "F-16 DOWN OFF IRAN",
     "deck": "US jet crashes near the Strait of Hormuz; the pilot is rescued "
             "by a drone boat as friendly fire is probed."},
    {"tag": "CHINA", "head": "26 DIE IN TUNNEL FIRE",
     "deck": "A truck blaze traps a bus in a Fujian expressway tunnel; most "
             "victims die of smoke."},
    {"tag": "SPACE", "head": "CHINA'S SATELLITE SHOT",
     "deck": "Reuters: Beijing used an orbiting satellite to try to "
             "intercept a missile in an October test."},
    {"tag": "UKRAINE", "head": "600,000 RUSSIANS DEAD",
     "deck": "The UK spy chief puts Russia's toll in Ukraine past 600,000 "
             "and warns of AI disinformation."},
    {"tag": "WASHINGTON", "head": "PENTAGON WANTS $1.5 TRILLION",
     "deck": "Hegseth presses Congress for a $1.5 trillion 2027 defence budget."},
]

STRIP = ("ALSO TODAY:  NVIDIA DELAYS FILING  \u2022  WALTZ NAMED PRESS "
         "SECRETARY  \u2022  BOLSONARO OUT OF HOSPITAL  \u2022  BONDI BEACH: "
         "ONE YEAR ON  \u2022  GAZA STORMS FLOOD TENTS  \u2022  MAN UTD 3-1 "
         "COVENTRY  \u2022  US STOCKS GO 23-HOUR")


def check_vocab(img):
    """Every character used must exist in the font."""
    all_text = [DATE, LEAD["kicker"], LEAD["foot"]] + LEAD["head"] + \
        [LEAD["deck"]] + [s["tag"] + s["head"] + s["deck"] for s in STORIES] + \
        [STRIP, "THE WORLD IN ONE PAGE"]
    missing = sorted(set("".join(all_text).upper()) - set(FONT))
    assert not missing, "missing glyphs: %r" % missing


# ------------------------------------------------------------------ layouts
def masthead(img, y=26, date_sc=5):
    img.text_c(y, "THE WORLD IN ONE PAGE", 2, GOLD)
    img.text_c(y + 26, DATE, date_sc, WHITE)
    img.hline(28, y + 26 + 7 * date_sc + 12, W - 56, RED, 4)


def lead_block(img, x, y, w, head_sc=6):
    img.text_c(y, LEAD["kicker"], 2, RED, x, x + w)
    hy = y + 28
    for line in LEAD["head"]:
        img.text_c(hy, line, head_sc, WHITE, x, x + w)
        hy += 7 * head_sc + 6
    lines = img.wrap(LEAD["deck"], w - 40, 2)
    dy = hy + 8
    for line in lines:
        img.text_c(dy, line, 2, WHITE, x, x + w)
        dy += 18
    img.text_c(dy + 8, LEAD["foot"], 2, MUTED, x, x + w)
    return dy + 8 + 14


def story_cell(img, x, y, w, h, st, head_sc=3):
    img.rect(x, y, w, h, PANEL)
    img.rect(x, y, 6, h, RED)
    pad = 18
    img.text(x + pad, y + 14, st["tag"], 2, GOLD)
    lines = img.wrap(st["head"], w - 2 * pad, head_sc)
    assert len(lines) <= 2, "headline wraps to 3 lines: %r" % st["head"]
    hy = y + 40
    for line in lines:
        img.text(x + pad, hy, line, head_sc, WHITE)
        hy += 7 * head_sc + 4
    dlines = img.wrap(st["deck"], w - 2 * pad, 2)
    dy = hy + 6
    for line in dlines:
        img.text(x + pad, dy, line, 2, MUTED)
        dy += 17
    assert dy <= y + h - 8, "cell overflow: %s" % st["tag"]


def strip_block(img, y, h):
    img.rect(28, y, W - 56, h, PANEL2)
    lines = img.wrap(STRIP, W - 56 - 32, 2)
    assert len(lines) <= 3, "strip too long: %d lines" % len(lines)
    dy = y + (h - len(lines) * 17) // 2
    for line in lines:
        img.text(44, dy, line, 2, WHITE)
        dy += 17


def layout_a(img):
    """Broadsheet: masthead, full-width lead, 2x3 grid, wide 7th, strip."""
    img.border(10, 10, W - 20, H - 20, GOLD, 3)
    masthead(img, 26)
    y = 26 + 26 + 35 + 12 + 4  # masthead bottom
    y = lead_block(img, 28, y + 8, W - 56)
    img.hline(28, y + 6, W - 56, GOLD, 2)
    gy = y + 18
    col_w, gap, row_h = 470, 26, 158
    for i in range(6):
        cx = 28 + (i % 2) * (col_w + gap)
        cy = gy + (i // 2) * (row_h + 12)
        story_cell(img, cx, cy, col_w, row_h, STORIES[i])
    wy = gy + 3 * row_h + 2 * 12 + 12
    img.rect(28, wy, W - 56, 66, PANEL)
    img.rect(28, wy, 6, 66, GOLD)
    img.text(46, wy + 12,
             STORIES[6]["tag"] + "  -  " + STORIES[6]["head"], 3, WHITE)
    img.text(46, wy + 40, STORIES[6]["deck"], 2, MUTED)
    strip_block(img, wy + 66 + 12, 88)
    assert wy + 66 + 12 + 88 <= H - 22


def layout_b(img):
    """Poster: masthead, giant lead, numbered list of 7 stories, strip."""
    img.border(10, 10, W - 20, H - 20, GOLD, 3)
    masthead(img, 26, date_sc=4)
    y = 26 + 26 + 28 + 12 + 4
    y = lead_block(img, 28, y + 6, W - 56, head_sc=5)
    img.hline(28, y + 4, W - 56, GOLD, 2)
    ly = y + 14
    row_h = 88
    for i, st in enumerate(STORIES):
        ry = ly + i * row_h
        img.text(40, ry + 8, "%d" % (i + 1), 4, GOLD)
        hx = 100
        img.text(hx, ry + 2, st["tag"] + "  -  " + st["head"], 2, WHITE)
        dlines = img.wrap(st["deck"], W - 56 - (hx - 28) - 16, 2)
        img.text(hx, ry + 26, dlines[0], 2, MUTED)
        if len(dlines) > 1:
            img.text(hx, ry + 44, dlines[1], 2, MUTED)
        img.hline(28, ry + row_h - 8, W - 56, PANEL2, 1)
    strip_block(img, ly + 7 * row_h + 6, 76)
    assert ly + 7 * row_h + 6 + 76 <= H - 22


def layout_c(img):
    """Compact lead + tall grid: masthead, lead band, 2x3 grid, wide 7th."""
    img.border(10, 10, W - 20, H - 20, GOLD, 3)
    masthead(img, 22, date_sc=4)
    y = 22 + 26 + 28 + 12 + 4
    y = lead_block(img, 28, y + 4, W - 56, head_sc=6)
    img.hline(28, y + 4, W - 56, GOLD, 2)
    gy = y + 14
    col_w, gap, row_h = 470, 26, 155
    for i in range(6):
        cx = 28 + (i % 2) * (col_w + gap)
        cy = gy + (i // 2) * (row_h + 12)
        story_cell(img, cx, cy, col_w, row_h, STORIES[i])
    wy = gy + 3 * row_h + 2 * 12 + 12
    img.rect(28, wy, W - 56, 66, PANEL)
    img.rect(28, wy, 6, 66, GOLD)
    img.text(46, wy + 12,
             STORIES[6]["tag"] + "  -  " + STORIES[6]["head"], 3, WHITE)
    img.text(46, wy + 40, STORIES[6]["deck"], 2, MUTED)
    strip_block(img, wy + 66 + 12, 78)
    assert wy + 66 + 12 + 78 <= H - 22


def main():
    img = Img()
    check_vocab(img)
    layout = os.environ.get("MAKEFUN_LAYOUT", "A").upper()
    {"A": layout_a, "B": layout_b, "C": layout_c}[layout](img)
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, "entry.png"), "wb") as f:
        f.write(img.png())


if __name__ == "__main__":
    main()
