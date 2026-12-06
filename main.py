#!/usr/bin/env python3
"""THE WORLD - Sunday 6 December 2026, in one image.

A Python 3.13 standard-library-only program. It draws a newspaper
front page summing up the world news of Sunday 6 December 2026 and
writes it to $MAKEFUN_OUTPUT_DIR/entry.png (or /output/entry.png).

Everything is drawn programmatically: a tiny PNG encoder (zlib and
struct only) and a small 5x7 bitmap font live in this file. The run
is fully deterministic: no network, no clock, no randomness, so two
runs write byte-identical files.

Stories were gathered on the morning of 6 December 2026 from the
day's editions (Japan Today / SimpleLife Dec 6, Dateline Wire,
Newspresso, The Daily Jagran Dec 6 headlines, Reuters, AP, CNN,
BBC, SCMP, FIFA, Chess.com) and cross-checked across sources; the
full list with outlets is in SOURCES.md.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (246, 241, 227)
INK = (17, 17, 17)
RED = (178, 34, 34)
DARKRED = (120, 20, 20)
BLUE = (28, 68, 128)
LIGHTBLUE = (214, 228, 240)
TAN = (222, 205, 165)
GREY = (90, 88, 80)
LIGHTGREY = (232, 228, 216)
GREEN = (34, 110, 60)
ORANGE = (196, 96, 20)
PURPLE = (96, 52, 130)
BROWN = (122, 74, 30)
TEAL = (16, 120, 110)
MAGENTA = (186, 58, 132)
CYAN = (0, 138, 158)
WHITE = (255, 255, 255)

# 5x7 bitmap font: each glyph is 7 rows of 5 bits, top row first.
FONT = {
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x08, 0x1F),
    "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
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
    " ": (0, 0, 0, 0, 0, 0, 0),
    ".": (0, 0, 0, 0, 0, 0x0C, 0x0C),
    ",": (0, 0, 0, 0, 0x0C, 0x04, 0x08),
    ":": (0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0),
    ";": (0, 0x0C, 0x0C, 0, 0x0C, 0x04, 0x08),
    "'": (0x04, 0x04, 0x08, 0, 0, 0, 0),
    "-": (0, 0, 0, 0x1F, 0, 0, 0),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "/": (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10),
    "%": (0x19, 0x19, 0x02, 0x04, 0x08, 0x13, 0x13),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x02, 0x04, 0, 0x04),
    "+": (0, 0x04, 0x04, 0x1F, 0x04, 0x04, 0),
    "=": (0, 0, 0x1F, 0, 0x1F, 0, 0),
    '"': (0x0A, 0x0A, 0x0A, 0, 0, 0, 0),
    "<": (0x02, 0x04, 0x08, 0x10, 0x08, 0x04, 0x02),
    ">": (0x08, 0x04, 0x02, 0x01, 0x02, 0x04, 0x08),
    "*": (0, 0x04, 0x15, 0x0E, 0x15, 0x04, 0),
    "#": (0x0A, 0x0A, 0x1F, 0x0A, 0x1F, 0x0A, 0x0A),
    "|": (0x04, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
}

REGION_COLORS = {
    "EU": BLUE,
    "ME": ORANGE,
    "AP": GREEN,
    "SA": MAGENTA,
    "NA": PURPLE,
    "AF": BROWN,
    "LA": TEAL,
    "OC": CYAN,
    "GL": GREY,
    "SP": RED,
}

REGION_NAMES = {
    "EU": "EUROPE",
    "ME": "MIDDLE EAST",
    "AP": "ASIA-PACIFIC",
    "SA": "SOUTH ASIA",
    "NA": "NORTH AMERICA",
    "AF": "AFRICA",
    "LA": "LATIN AMERICA",
    "OC": "OCEANIA",
    "GL": "GLOBAL",
    "SP": "SPORT",
}

# (region, headline, one-line summary) - 36 tiles plus the lead story.
STORIES = [
    ("EU", "MI6: 600,000 DEAD", "RUSSIAN TROOPS KILLED IN UKRAINE"),
    ("EU", "KYIV STRUCK AGAIN", "SATURDAY MISSILES HIT CAPITAL"),
    ("ME", "SAUDI STRIKES BACK", "COALITION HITS HOUTHIS AFTER THREATS"),
    ("ME", "HEZBOLLAH PROTESTS", "BEIRUT UNREST ENTERS 5TH DAY"),
    ("ME", "HORMUZ COULD REOPEN", "UN CHIEF: IF US RESPECTS IRAN RIGHTS"),
    ("ME", "F-16 FRIENDLY FIRE", "US PROBES JET LOSS NEAR HORMUZ"),
    ("ME", "TANKER CREW SAFE", "ALL 33 INDIANS SAFE AFTER FUJAIRAH HIT"),
    ("ME", "IRAN: US WAR FAILED", "ARAGHCHI URGES TALKS AT DOHA FORUM"),
    ("AP", "CHINA TUNNEL FIRE", "26 KILLED IN FUJIAN EXPRESSWAY BLAZE"),
    ("AP", "CHINA SPACE TEST", "SATELLITE TRIED MISSILE INTERCEPT"),
    ("AP", "CHINA WATER CANNON", "PHILIPPINE SHIP HIT IN SOUTH CHINA SEA"),
    ("AP", "TAIWAN BUDGET ROW", "PREMIER REFUSES SIGN-OFF 11TH TIME"),
    ("AP", "N. KOREA SUB READY", "SEOUL: FIRST NUCLEAR SUB ALMOST READY"),
    ("SA", "MODI MEETS TOP COPS", "DGP CONFERENCE OPENS IN TIRUPATI"),
    ("SA", "INDIA-ANGOLA PACT", "SEVEN MOUS SIGNED AFTER JOINT TALKS"),
    ("SA", "QUOTA BILL SESSIONS", "GOA AND SIKKIM TO MEET ON DEC 11"),
    ("SA", "INDIA SEES RISKS", "SITHARAMAN: BRENT NEAR $92 A BARREL"),
    ("NA", "HASAN EXECUTED", "FIRST US MILITARY EXECUTION SINCE 1961"),
    ("NA", "WALTZ IS PRESS SEC", "TRUMP NAMES HIM, STARTS JAN 1 2027"),
    ("NA", "300% TARIFF THREAT", "TRUMP WARNS FIRMS NOT BUILDING IN US"),
    ("NA", "NVIDIA FILING LATE", "10-Q DELAYED OVER CONTROL LAPSES"),
    ("NA", "ICE SHOOTING", "MAN CRITICAL AFTER SAN ANTONIO STOP"),
    ("NA", "MANGIONE APOLOGISES", "APOLOGISES TO VICTIM FAMILY IN LETTER"),
    ("NA", "FOREST FOR WAYNE", "TRUMP RENAMES SAN BERNARDINO FOREST"),
    ("NA", "EA SHUTS BIOWARE", "400 JOBS CUT; NEXT MASS EFFECT AXED"),
    ("AF", "RIVERS PROTESTS", "NIGERIA: ATTACK CLAIM AT GOVT HOUSE"),
    ("LA", "CUBA: LEAFLET PLANE", "HAVANA CONDEMNS AIRSPACE VIOLATION"),
    ("OC", "SIXERS WIN WBBL", "BEAT SCORCHERS BY 1 WICKET IN FINAL"),
    ("GL", "BITCOIN BELOW $41K", "HALVED IN A MONTH; FEAR AT RECORD LOW"),
    ("GL", "AI FINDS FLAWS", "OPENAI, ANTHROPIC WARN ON PASSWORDS"),
    ("GL", "FORTNITE 1ST PERSON", "INFINITE ADDS RUNS AND AVENGERS"),
    ("SP", "BRENTFORD HOLD CITY", "THIAGO 88TH-MINUTE LEVELLER; 1-1"),
    ("SP", "CHELSEA THRASH REDS", "3-0 AT STAMFORD BRIDGE; BARCOLA OFF"),
    ("SP", "HADJAR TAKES POLE", "MAIDEN F1 POLE AT ABU DHABI GP"),
    ("SP", "GHANA, SA ADVANCE", "NEAR 2027 WOMEN'S WORLD CUP SPOT"),
    ("SP", "CHESS GAME 10 TODAY", "GUKESH MUST WIN; TRAILS 3.5-5.5"),
]


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        for i in range(w * h):
            self.px[i * 3] = bg[0]
            self.px[i * 3 + 1] = bg[1]
            self.px[i * 3 + 2] = bg[2]

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = c[0]
            self.px[i + 1] = c[1]
            self.px[i + 2] = c[2]

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def hline(self, x, y, w, c, t=1):
        for yy in range(y, y + t):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def vline(self, x, y, h, c, t=1):
        for xx in range(x, x + t):
            for yy in range(y, y + h):
                self.set(xx, yy, c)

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    x = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
                    xs.append(x)
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                for x in range(int(xs[k]), int(xs[k + 1]) + 1):
                    self.set(x, y, c)

    def text(self, x, y, s, scale, c):
        s = s.upper()
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        for dy in range(scale):
                            for dx in range(scale):
                                self.set(cx + col * scale + dx,
                                         y + row * scale + dy, c)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale):
        return len(s) * 6 * scale - scale

    def text_center(self, y, s, scale, c, cx=512):
        w = self.text_w(s, scale)
        self.text(cx - w // 2, y, s, scale, c)

    def wrap(self, s, max_chars):
        words = s.split(" ")
        lines = []
        cur = ""
        for wd in words:
            if cur and len(cur) + 1 + len(wd) > max_chars:
                lines.append(cur)
                cur = wd
            elif cur:
                cur += " " + wd
            else:
                cur = wd
        if cur:
            lines.append(cur)
        return lines


def draw_masthead(cv):
    cv.rect(0, 0, W, 4, INK)
    cv.text_center(14, "THE WORLD", 7, INK)
    cv.hline(24, 78, W - 48, INK, 2)
    cv.text_center(86, "SUNDAY 6 DECEMBER 2026  |  ONE DAY, 37 STORIES, WORLD NEWS",
                   2, DARKRED)
    cv.hline(24, 108, W - 48, INK, 2)


def draw_lead(cv):
    y0 = 116
    cv.rect(16, y0, 992, 158, WHITE)
    cv.rect(16, y0, 992, 158, INK)
    cv.rect(17, y0 + 1, 990, 156, WHITE)
    cv.text(32, y0 + 10, "TOP STORY - PAKISTAN", 2, RED)
    cv.text(32, y0 + 34, "PAKISTAN MINE", 4, INK)
    cv.text(32, y0 + 66, "ATTACK", 4, RED)
    cv.text(32, y0 + 104, "8 HOSTAGES DEAD; ALL 7 GUNMEN KILLED", 2, INK)
    cv.text(32, y0 + 124, "REKO DIQ, BALOCHISTAN", 2, INK)
    cv.text(32, y0 + 142, "AUSSIE AND 2 S. AFRICANS AMONG DEAD", 2, GREY)
    # Three stat boxes on the right.
    boxes = [("8", "HOSTAGES", "DEAD", RED),
             ("7", "GUNMEN", "KILLED", INK),
             ("3", "FOREIGNERS", "DEAD", BLUE)]
    bx = 648
    for num, w1, w2, col in boxes:
        cv.rect(bx, y0 + 22, 100, 114, LIGHTGREY)
        cv.rect(bx, y0 + 22, 100, 3, col)
        cv.text_center(y0 + 34, num, 6, col, cx=bx + 50)
        cv.text_center(y0 + 84, w1, 1, INK, cx=bx + 50)
        cv.text_center(y0 + 96, w2, 1, INK, cx=bx + 50)
        bx += 112


def draw_map(cv):
    y0 = 282
    cv.rect(16, y0, 992, 116, LIGHTBLUE)
    cv.text(32, y0 + 8, "THE WORLD TODAY - WHERE THE NEWS HAPPENED", 2, INK)
    # Simplified continents (rough shapes, left two-thirds).
    cv.poly([(60, 322), (150, 308), (230, 314), (242, 340), (205, 362),
             (150, 368), (92, 358), (55, 342)], TAN)          # N. America
    cv.poly([(232, 356), (272, 350), (288, 372), (262, 392),
             (236, 382)], TAN)                                  # S. America
    cv.poly([(468, 312), (520, 305), (546, 318), (532, 340),
             (490, 338), (464, 326)], TAN)                      # Europe
    cv.poly([(468, 344), (530, 340), (556, 358), (542, 388),
             (500, 392), (474, 368)], TAN)                      # Africa
    cv.poly([(552, 308), (700, 298), (762, 312), (752, 344),
             (682, 354), (622, 348), (560, 334)], TAN)          # Asia
    cv.poly([(700, 372), (746, 370), (752, 386), (706, 390)], TAN)  # Australia
    # Region markers: number of tile stories per region.
    markers = [
        (150, 336, "NA", "8"), (256, 372, "LA", "1"),
        (505, 322, "EU", "2"), (510, 366, "AF", "1"),
        (580, 336, "ME", "6"), (648, 342, "SA", "4"),
        (688, 324, "AP", "5"), (724, 380, "OC", "1"),
    ]
    for mx, my, code, n in markers:
        col = REGION_COLORS[code]
        cv.disc(mx, my, 9, col)
        cv.text(mx - 3, my - 3, n, 1, WHITE)
    # Legend on the right.
    lx = 800
    cv.text(lx, y0 + 14, "STORIES BY REGION", 1, GREY)
    counts = [("EU", 2), ("ME", 6), ("AP", 5), ("SA", 4), ("NA", 8),
              ("AF", 1), ("LA", 1), ("OC", 1), ("GL", 3), ("SP", 5)]
    for i, (code, n) in enumerate(counts):
        yy = y0 + 28 + i * 8
        cv.rect(lx, yy, 8, 7, REGION_COLORS[code])
        cv.text(lx + 12, yy, "%s %d" % (REGION_NAMES[code], n), 1, INK)


def draw_tiles(cv):
    y0 = 406
    tile_w, tile_h = 246, 57
    gap = 2
    x0s = [16, 264, 512, 760]
    for idx, (region, head, summ) in enumerate(STORIES):
        col = idx % 4
        row = idx // 4
        x = x0s[col]
        y = y0 + row * (tile_h + gap)
        cv.rect(x, y, tile_w, tile_h, WHITE)
        cv.rect(x, y, 4, tile_h, REGION_COLORS[region])
        cv.rect(x, y + 8, 26, 9, REGION_COLORS[region])
        cv.text(x + 8, y + 9, region, 1, WHITE)
        cv.text(x + 38, y + 8, REGION_NAMES[region], 1, GREY)
        hl = cv.wrap(head, 19)
        for i, ln in enumerate(hl[:2]):
            cv.text(x + 8, y + 20 + i * 14, ln, 2, INK)
        sl = cv.wrap(summ, 39)
        cv.text(x + 8, y + 47, sl[0] if sl else "", 1, GREY)


def draw_timeline(cv):
    y0 = 940
    cv.hline(24, y0, W - 48, INK, 2)
    cv.text(24, y0 + 8, "THE DAY IN ORDER", 2, INK)
    items = [
        "PAKISTAN MINE ATTACK",
        "HASAN EXECUTED",
        "BITCOIN BELOW $41K",
        "MI6: 600,000 DEAD",
        "BRENTFORD HOLD CITY",
    ]
    x = 24
    for it in items:
        cv.disc(x + 4, y0 + 40, 4, RED)
        cv.text(x + 12, y0 + 36, it, 1, INK)
        x += 200
    cv.hline(24, y0 + 46, W - 48, GREY, 1)


def draw_footer(cv):
    cv.text_center(994,
                   "SOURCES: REUTERS, AP, AFP, BBC, CNN, SCMP, JAPAN TODAY, "
                   "FIFA, CHESS.COM", 1, GREY)
    cv.text_center(1006,
                   "37 STORIES - SUNDAY 6 DECEMBER 2026 - DRAWN FROM "
                   "REPORTS OF THE DAY", 1, GREY)
    cv.rect(0, 1020, W, 4, INK)


def build():
    cv = Canvas(W, H, PAPER)
    draw_masthead(cv)
    draw_lead(cv)
    draw_map(cv)
    draw_tiles(cv)
    draw_timeline(cv)
    draw_footer(cv)
    return cv


def png_bytes(cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(build())
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
