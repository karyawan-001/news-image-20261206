"""Draw one 1024x1024 newspaper front page summing up the world news of
Sunday 6 December 2026. Python 3.13, standard library only, no network,
no clock, no randomness: two runs write byte-identical PNGs."""

import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (244, 238, 226)
INK = (28, 28, 28)
RED = (176, 32, 32)
SEA = (196, 220, 234)
LAND = (98, 128, 96)
LAND_DARK = (74, 100, 74)
TILE_BG = (252, 250, 244)
TILE_LINE = (205, 194, 172)
STAT_BG = (28, 28, 28)
WHITE = (250, 248, 242)
GREY = (110, 104, 90)

# A small 5x7 bitmap font, drawn from scratch for this page. Each glyph is
# seven rows of five bits, "#" set and "." clear.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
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
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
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
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
}


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def wrap_text(text, max_width, scale):
    """Split text into lines that fit max_width, on word boundaries."""
    words = text.split(" ")
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if text_width(trial, scale) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        for i in range(w * h):
            self.px[i * 3] = bg[0]
            self.px[i * 3 + 1] = bg[1]
            self.px[i * 3 + 2] = bg[2]

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = color[0]
            self.px[i + 1] = color[1]
            self.px[i + 2] = color[2]

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.rect(x, y, thick, h, color)

    def text(self, x, y, s, scale, color):
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(cx + col * scale, y + row * scale,
                                 scale, scale, color)
            cx += 6 * scale
        return cx

    def text_centred(self, cx, y, s, scale, color):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, color)

    def poly(self, points, color):
        """Fill a simple polygon with a scanline fill."""
        ys = [p[1] for p in points]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(points)
            for i in range(n):
                x1, y1 = points[i]
                x2, y2 = points[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    t = (y - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.rect(int(xs[i]), y, max(1, int(xs[i + 1]) - int(xs[i])),
                         1, color)

    def dot(self, x, y, r, color):
        for yy in range(y - r, y + r + 1):
            for xx in range(x - r, x + r + 1):
                if (xx - x) ** 2 + (yy - y) ** 2 <= r * r:
                    self.set(xx, yy, color)


def png_chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(path, canvas):
    raw = bytearray()
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.px[y * canvas.w * 3:(y + 1) * canvas.w * 3]
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    blob = b"\x89PNG\r\n\x1a\n"
    blob += png_chunk(b"IHDR", ihdr)
    blob += png_chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    blob += png_chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(blob)


# The day's stories: (region tag, short headline). The lead story is drawn
# large above the tiles; the other 39 fill the tile grid.
LEAD_HEAD = "GUNMEN KILL EIGHT HOSTAGES AT PAKISTAN MINE"
LEAD_SUMMARY = (
    "Militants stormed Barrick's Reko Diq mine and seized about 30 workers. "
    "Eight hostages were killed - one Australian, two South Africans, five "
    "Pakistanis - before troops killed all seven gunmen."
)
LEAD_STATS = [("8", "HOSTAGES DEAD"), ("7", "GUNMEN KILLED"), ("950", "RESCUED")]

TILES = [
    ("SOUTH ASIA", "MODI OPENS POLICE CHIEFS' MEET"),
    ("SOUTH ASIA", "TOP COURT TO HEAR VOTE LAW PLEAS"),
    ("SOUTH ASIA", "FOUR TROOPS DIE IN BANGLADESH AMBUSH"),
    ("SOUTH ASIA", "NEPAL COUNTS MORE AUGUST FLOOD DEAD"),
    ("SOUTH ASIA", "HENNA JOINS UNESCO LIST FOR INDIA"),
    ("MIDDLE EAST", "SAUDI FORCE HITS BACK AT HOUTHIS"),
    ("MIDDLE EAST", "SYRIAN OFFICERS DIE IN HOUTHI ATTACK"),
    ("MIDDLE EAST", "ISRAEL, HEZBOLLAH MAY FACE TRIALS"),
    ("MIDDLE EAST", "ISRAEL CLEARS GAZA PEACEKEEPERS"),
    ("MIDDLE EAST", "EISENKOT ASKED TO FORM GOVERNMENT"),
    ("MIDDLE EAST", "UN CHIEF: HORMUZ CAN REOPEN"),
    ("EUROPE", "MI6: 600,000 TROOPS KILLED"),
    ("EUROPE", "KYIV MALL, OPERA HOUSE HIT IN RAIDS"),
    ("EUROPE", "SAROV NUCLEAR FIRE KILLS 5"),
    ("EUROPE", "ESTONIA SHUTS BORDER WITH RUSSIA"),
    ("EUROPE", "TRUMP: PUTIN UNLIKELY AT G20"),
    ("EUROPE", "UKRAINE UNLIKELY TO GET G20 INVITE"),
    ("NORTH AMERICA", "U.S. EXECUTES FIRST SOLDIER SINCE 1961"),
    ("NORTH AMERICA", "TRUMP NAMES WALTZ PRESS SECRETARY"),
    ("NORTH AMERICA", "DEMS USE IRAN WAR AS LEVERAGE"),
    ("NORTH AMERICA", "HOUSE VOTES TO SUE OVER EPSTEIN FILES"),
    ("NORTH AMERICA", "SCHUMER RE-ELECTED SENATE LEADER"),
    ("NORTH AMERICA", "HOUSE DEMS TAKE 258 SEATS"),
    ("NORTH AMERICA", "BOLTON JAILED 6 MONTHS OVER FILES"),
    ("NORTH AMERICA", "U.S. SHEDS 6,000 JOBS IN NOVEMBER"),
    ("ASIA-PACIFIC", "TRUCK FIRE IN CHINA TUNNEL KILLS 26"),
    ("ASIA-PACIFIC", "CHINA WATER-CANNONS PHILIPPINE SHIP"),
    ("ASIA-PACIFIC", "CHINA TESTED MISSILE INTERCEPT"),
    ("ASIA-PACIFIC", "KIM IN CHINA FOR STATE VISIT"),
    ("ASIA-PACIFIC", "INDONESIA PITCHES $194BN PIPELINE"),
    ("ASIA-PACIFIC", "ABBY CHOI VERDICT: FAMILY GUILTY"),
    ("LATIN AMERICA", "EXILED LEADER BACK IN VENEZUELA"),
    ("LATIN AMERICA", "PARAGUAY EX-FIRST LADY CHARGED"),
    ("LATIN AMERICA", "PARAGUAY PRESIDENT HELD IN BANK CASE"),
    ("LATIN AMERICA", "CHILE FINES RUNNERS OVER ANCIENT SITE"),
    ("GLOBAL", "BITCOIN BELOW $41,000, 3-YEAR LOW"),
    ("GLOBAL", "PIONEER: AI NEEDS URGENT OVERSIGHT"),
    ("GLOBAL", "BRENTFORD 1-1 MAN CITY: LATE LEVELLER"),
    ("GLOBAL", "VATICAN: CLERGY ABUSED NUNS, FRIARS"),
]

TIMELINE = [
    ("OVERNIGHT", "BITCOIN SLIPS BELOW $41,000"),
    ("SAT MORNING", "ALL 7 GUNMEN KILLED"),
    ("SATURDAY", "26 DIE IN CHINA TUNNEL FIRE"),
    ("1:14 PM CT", "HASAN EXECUTED AT FORT HOOD"),
    ("SATURDAY", "CHINA CANNONS PHILIPPINE SHIP"),
    ("88TH MIN", "THIAGO LEVELS BRENTFORD 1-1"),
]

# Stylised continents for the map strip, in page coordinates.
CONTINENTS = [
    [(60, 330), (150, 312), (230, 318), (250, 340), (220, 372),
     (150, 385), (90, 372), (55, 350)],
    [(270, 312), (300, 308), (310, 322), (285, 330)],
    [(250, 392), (300, 388), (315, 412), (295, 440), (265, 432), (245, 410)],
    [(470, 318), (540, 312), (560, 330), (535, 352), (495, 350), (465, 335)],
    [(480, 360), (555, 355), (575, 385), (555, 425), (515, 440),
     (490, 415), (472, 385)],
    [(565, 312), (760, 306), (830, 318), (840, 345), (790, 372),
     (700, 380), (620, 368), (570, 340)],
    [(700, 392), (730, 388), (735, 400), (705, 404)],
    [(745, 398), (770, 396), (772, 408), (748, 410)],
    [(770, 412), (845, 408), (855, 428), (800, 442), (765, 432)],
]

# Red dots marking where the day's news happened, in page coordinates.
DOTS = [(140, 345), (280, 415), (515, 332), (595, 360),
        (665, 375), (745, 340), (800, 425), (180, 360)]

MAP_LEGEND = ("NORTH AMERICA 8  -  SOUTH AMERICA 4  -  EUROPE 6  -  "
              "MIDDLE EAST 6  -  SOUTH ASIA 6  -  ASIA-PACIFIC 6  -  GLOBAL 4")

def draw_masthead(c):
    c.text_centred(512, 18, "THE WORLD", 7, INK)
    c.hline(14, 76, 996, INK, 2)
    c.text_centred(512, 84, "SUNDAY 6 DECEMBER 2026 - 40 STORIES", 2, INK)
    c.hline(14, 102, 996, INK, 1)


def draw_lead(c):
    c.text(14, 112, "LEAD STORY - SOUTH ASIA", 1, RED)
    y = 128
    for line in wrap_text(LEAD_HEAD, 640, 4):
        c.text(14, y, line, 4, INK)
        y += 32
    y = 196
    for line in wrap_text(LEAD_SUMMARY.upper(), 640, 2):
        c.text(14, y, line, 2, INK)
        y += 16
    bx = 14
    for num, label in LEAD_STATS:
        c.rect(bx, 262, 205, 32, STAT_BG)
        nw = text_width(num, 3)
        c.text(bx + 10, 268, num, 3, WHITE)
        c.text(bx + 10 + nw + 10, 274, label, 1, WHITE)
        bx += 217
    # Right-hand panel: the siege in numbers.
    c.rect(668, 108, 342, 188, TILE_BG)
    c.hline(668, 108, 342, INK, 2)
    c.hline(668, 294, 342, INK, 2)
    c.vline(668, 108, 188, INK, 2)
    c.vline(1008, 108, 188, INK, 2)
    c.text(680, 118, "THE SIEGE IN NUMBERS", 2, RED)
    c.text(680, 146, "ABOUT 30 WORKERS SEIZED", 2, INK)
    c.text(680, 172, "14 PEOPLE WOUNDED", 2, INK)
    c.text(680, 198, "1,251 EVACUATED BY TROOPS", 2, INK)
    c.hline(680, 224, 318, TILE_LINE, 1)
    c.text(680, 236, "BALOCHISTAN LIBERATION", 2, INK)
    c.text(680, 258, "FRONT CLAIMED THE ATTACK", 2, INK)
    c.text(680, 280, "MINE OPERATIONS SUSPENDED", 1, GREY)


def draw_map(c):
    c.rect(14, 304, 996, 158, SEA)
    for poly in CONTINENTS:
        c.poly(poly, LAND)
    for (x, y) in DOTS:
        c.dot(x, y, 7, WHITE)
        c.dot(x, y, 5, RED)
    c.text_centred(
        512, 444,
        "N. AMERICA 8 - S. AMERICA 4 - EUROPE 6 - MIDDLE EAST 6 "
        "- S. ASIA 6 - ASIA-PAC 6",
        2, INK)


def draw_tiles(c):
    cols = [14, 264, 514, 764]
    for i, (tag, head) in enumerate(TILES):
        col = i % 4
        row = i // 4
        x = cols[col]
        y = 470 + row * 45
        c.rect(x, y, 244, 42, TILE_BG)
        c.hline(x, y, 244, TILE_LINE, 1)
        c.hline(x, y + 41, 244, TILE_LINE, 1)
        c.vline(x, y, 42, TILE_LINE, 1)
        c.vline(x + 243, y, 42, TILE_LINE, 1)
        c.text(x + 8, y + 3, tag, 1, RED)
        lines = wrap_text(head, 228, 2)
        c.text(x + 8, y + 11, lines[0], 2, INK)
        if len(lines) > 1:
            c.text(x + 8, y + 27, lines[1], 2, INK)
    # Spare slot at the end of the grid: a small colophon box.
    x = cols[3]
    y = 470 + 9 * 45
    c.rect(x, y, 244, 42, STAT_BG)
    c.text_centred(x + 122, y + 6, "40 STORIES", 2, WHITE)
    c.text_centred(x + 122, y + 24, "7 REGIONS - 1 DAY", 2, WHITE)


def draw_timeline(c):
    c.text(14, 932, "THE DAY IN ORDER", 1, RED)
    for i, (when, what) in enumerate(TIMELINE):
        col = i % 2
        row = i // 2
        x = 14 + col * 500
        y = 944 + row * 18
        c.text(x, y, when + " - " + what, 2, INK)


def draw_footer(c):
    c.text_centred(
        512, 1000,
        "SOURCES: CNN - AP - REUTERS - BBC - SCMP - AL JAZEERA - THE TIMES "
        "- SIMPLELIFE - WH NEWS - INSHORTS",
        1, GREY)


def main():
    assert len(TILES) == 39, "the grid needs 39 tiles plus the lead"
    assert len(TIMELINE) == 6
    c = Canvas(W, H, PAPER)
    draw_masthead(c)
    draw_lead(c)
    draw_map(c)
    draw_tiles(c)
    draw_timeline(c)
    draw_footer(c)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "output")
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"), c)


if __name__ == "__main__":
    main()
