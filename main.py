#!/usr/bin/env python3
"""THE WORLD IN ONE PAGE -- news-image-20261203.
Draws one 1024x1024 news poster for Thursday 3 December 2026.
Stdlib only: binascii, math, os, struct, zlib. No PIL, no network, no fonts.
Bitmap font (4x7) lives inside this file; PNG encoder written by hand.
Deterministic: two runs produce byte-identical output.
"""
import binascii
import math
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font 4x7
# Each glyph: 7 rows of 4 bits ('1' = ink). Advance = 5 cells.
FONT = {
    'A': ("0110", "1001", "1001", "1111", "1001", "1001", "1001"),
    'B': ("1110", "1001", "1001", "1110", "1001", "1001", "1110"),
    'C': ("0110", "1001", "1000", "1000", "1000", "1001", "0110"),
    'D': ("1110", "1001", "1001", "1001", "1001", "1001", "1110"),
    'E': ("1111", "1000", "1000", "1110", "1000", "1000", "1111"),
    'F': ("1111", "1000", "1000", "1110", "1000", "1000", "1000"),
    'G': ("0110", "1001", "1000", "1011", "1001", "1001", "0111"),
    'H': ("1001", "1001", "1001", "1111", "1001", "1001", "1001"),
    'I': ("0110", "0010", "0010", "0010", "0010", "0010", "0110"),
    'J': ("0011", "0001", "0001", "0001", "0001", "1001", "0110"),
    'K': ("1001", "1001", "1010", "1100", "1010", "1001", "1001"),
    'L': ("1000", "1000", "1000", "1000", "1000", "1000", "1111"),
    'M': ("1001", "1111", "1011", "1001", "1001", "1001", "1001"),
    'N': ("1001", "1101", "1011", "1001", "1001", "1001", "1001"),
    'O': ("0110", "1001", "1001", "1001", "1001", "1001", "0110"),
    'P': ("1110", "1001", "1001", "1110", "1000", "1000", "1000"),
    'Q': ("0110", "1001", "1001", "1001", "1011", "1001", "0111"),
    'R': ("1110", "1001", "1001", "1110", "1010", "1001", "1001"),
    'S': ("0111", "1000", "1000", "0110", "0001", "0001", "1110"),
    'T': ("1111", "0100", "0100", "0100", "0100", "0100", "0100"),
    'U': ("1001", "1001", "1001", "1001", "1001", "1001", "0110"),
    'V': ("1001", "1001", "1001", "1001", "0101", "0101", "0010"),
    'W': ("1001", "1001", "1001", "1011", "1111", "1111", "1001"),
    'X': ("1001", "1001", "0101", "0010", "0101", "1001", "1001"),
    'Y': ("1001", "1001", "0101", "0010", "0010", "0010", "0010"),
    'Z': ("1111", "0001", "0010", "0100", "1000", "1000", "1111"),
    '0': ("0110", "1001", "1011", "1101", "1001", "1001", "0110"),
    '1': ("0100", "0110", "0100", "0100", "0100", "0100", "0111"),
    '2': ("0110", "1001", "0001", "0010", "0100", "1000", "1111"),
    '3': ("1110", "0001", "0001", "0110", "0001", "0001", "1110"),
    '4': ("0001", "0011", "0101", "1001", "1111", "0001", "0001"),
    '5': ("1111", "1000", "1110", "0001", "0001", "1001", "0110"),
    '6': ("0110", "1000", "1000", "1110", "1001", "1001", "0110"),
    '7': ("1111", "0001", "0010", "0010", "0100", "0100", "0100"),
    '8': ("0110", "1001", "1001", "0110", "1001", "1001", "0110"),
    '9': ("0110", "1001", "1001", "0111", "0001", "0001", "0110"),
    ' ': ("0000", "0000", "0000", "0000", "0000", "0000", "0000"),
    '.': ("0000", "0000", "0000", "0000", "0000", "0110", "0110"),
    ',': ("0000", "0000", "0000", "0000", "0110", "0010", "0100"),
    ';': ("0000", "0110", "0000", "0000", "0110", "0010", "0100"),
    ':': ("0000", "0110", "0110", "0000", "0110", "0110", "0000"),
    '-': ("0000", "0000", "0000", "0111", "0000", "0000", "0000"),
    '\u2014': ("0000", "0000", "0000", "1111", "0000", "0000", "0000"),
    '\u2013': ("0000", "0000", "0000", "0111", "0000", "0000", "0000"),
    "'": ("0010", "0010", "0100", "0000", "0000", "0000", "0000"),
    '\u2019': ("0010", "0010", "0100", "0000", "0000", "0000", "0000"),
    '(': ("0001", "0010", "0100", "0100", "0100", "0010", "0001"),
    ')': ("1000", "0100", "0010", "0010", "0010", "0100", "1000"),
    '%': ("1100", "1101", "0001", "0010", "0100", "1011", "1011"),
    '$': ("0010", "0111", "1010", "0110", "0010", "1111", "0010"),
    '&': ("0110", "1001", "1010", "0100", "1011", "1001", "0111"),
    '/': ("0001", "0001", "0010", "0010", "0100", "1000", "1000"),
    '+': ("0000", "0100", "0100", "1111", "0100", "0100", "0000"),
    '~': ("0000", "0000", "0101", "1010", "0000", "0000", "0000"),
    '!': ("0100", "0100", "0100", "0100", "0100", "0000", "0100"),
    '?': ("0110", "1001", "0001", "0010", "0100", "0000", "0100"),
    '"': ("1010", "1010", "0000", "0000", "0000", "0000", "0000"),
    '\u2022': ("0000", "0000", "0110", "0110", "0000", "0000", "0000"),
    '\u00b7': ("0000", "0000", "0000", "0110", "0110", "0000", "0000"),
    '\u00d7': ("0000", "1001", "0101", "0010", "0101", "1001", "0000"),
    '=': ("0000", "0000", "1111", "0000", "1111", "0000", "0000"),
    '>': ("1000", "0100", "0010", "0001", "0010", "0100", "1000"),
    '<': ("0001", "0010", "0100", "1000", "0100", "0010", "0001"),
}


def text_w(s, scale):
    return len(s) * 5 * scale


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def border(self, x, y, w, h, c, t=1):
        self.hline(x, y, w, c, t)
        self.hline(x, y + h - t, w, c, t)
        self.vline(x, y, h, c, t)
        self.vline(x + w - t, y, h, c, t)

    def disc(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            self.rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)

    def ring(self, cx, cy, r, c):
        for a in range(360):
            rad = math.radians(a)
            self.set(cx + int(r * math.cos(rad)), cy + int(r * math.sin(rad)), c)

    def poly(self, pts, c):
        # scanline fill of a simple polygon
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.rect(int(xs[k]), y, max(1, int(xs[k + 1]) - int(xs[k])), 1, c)

    def text(self, x, y, s, scale, c):
        s = s.upper()
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT[' '])
            for r, row in enumerate(g):
                for cc, bit in enumerate(row):
                    if bit == '1':
                        self.rect(cx + cc * scale, y + r * scale, scale, scale, c)
            cx += 5 * scale
        return cx

    def text_center(self, cx, y, s, scale, c):
        self.text(cx - text_w(s, scale) // 2, y, s, scale, c)

    def wrap(self, s, scale, max_w):
        """Greedy word wrap; returns list of lines, each <= max_w px."""
        words = s.upper().split(' ')
        lines, cur = [], ''
        for wd in words:
            trial = (cur + ' ' + wd).strip()
            if text_w(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines


# ---------------------------------------------------------------- png
def chunk(typ, data):
    out = struct.pack('>I', len(data)) + typ + data
    out += struct.pack('>I', binascii.crc32(typ + data) & 0xffffffff)
    return out


def save_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(bytes(raw), 9))
    png += chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)

# ---------------------------------------------------------------- palette
PAPER = (253, 251, 244)
INK = (17, 24, 39)
GREY = (100, 100, 96)
LINE = (178, 172, 158)
CARD = (255, 255, 255)
RED = (185, 28, 28)
NAVY = (30, 58, 95)
NAVY_D = (18, 38, 66)
AMBER_BG = (254, 243, 199)
LAND = (206, 201, 186)
LAND_L = (150, 148, 138)

REGION = {  # name -> (color, count) -- counts recounted from the 50 list
    'AMERICAS': ((29, 78, 216), 13),
    'EUROPE': ((109, 40, 217), 9),
    'MIDDLE EAST': ((180, 83, 9), 7),
    'ASIA': ((220, 38, 38), 6),
    'AFRICA': ((4, 120, 87), 7),
    'OCEANIA': ((14, 116, 144), 2),
    'SPACE': ((51, 65, 85), 3),
    'GLOBAL': ((190, 24, 93), 3),
}
REGION_OF = {}  # story number -> region name
for n in (1, 5, 6, 7, 8, 26, 28, 30, 32, 34, 37, 38, 50):
    REGION_OF[n] = 'AMERICAS'
for n in (4, 13, 14, 18, 19, 27, 29, 47, 48):
    REGION_OF[n] = 'EUROPE'
for n in (3, 11, 12, 15, 16, 17, 21):
    REGION_OF[n] = 'MIDDLE EAST'
for n in (9, 23, 35, 36, 41, 49):
    REGION_OF[n] = 'ASIA'
for n in (10, 20, 22, 39, 42, 43, 45):
    REGION_OF[n] = 'AFRICA'
for n in (24, 44):
    REGION_OF[n] = 'OCEANIA'
for n in (2, 25, 40):
    REGION_OF[n] = 'SPACE'
for n in (31, 33, 46):
    REGION_OF[n] = 'GLOBAL'

# ---------------------------------------------------------------- data
HEROES = [
    ("BUFFETT DIES AT 96", "AMERICAS",
     "$157BN FORTUNE, MOST TO CHARITY.",
     "OBAMA, CLINTON LEAD TRIBUTES.",
     "ONETURN", 1),
    ("CLIPPER SWINGS BY EARTH", "SPACE",
     "FINAL GRAVITY ASSIST 20:14 UTC,",
     "3,140 KM UP. ON TO JUPITER 2030.",
     "NASA", 2),
    ("TANKER HITS MINE IN HORMUZ", "MIDDLE EAST",
     "IRGC: BLAST AND FIRE AFTER MINE",
     "ON 'UNAUTHORISED' SOUTHERN ROUTE.",
     "REUTERS", 3),
    ("RUSSIAN STRIKES KILL", "EUROPE",
     "25 DEAD ACROSS UKRAINE; KYIV MALL HIT,",
     "4 DEAD. EMBASSY, OPERA HOUSE DAMAGED.",
     "BBC", 4),
]

# 12 small cards: stories 5-16, two lines each (scale 1)
SMALL = [
    (5, "BITCOIN PLUNGES 10% TO $52,900", "TWO-YEAR LOW AFTER NSA WARNING", "COINDESK"),
    (6, "EPSTEIN FILES ACT PASSES", "SENATE UNANIMOUS; HOUSE 419-4", "BBC"),
    (7, "HUANG FACES SENATE HEARING", "ON CHIPS REACHING CHINA", "AL JAZEERA"),
    (8, "EIGHT TECH GIANTS BACK", "POST-QUANTUM ENCRYPTION", "CNBC"),
    (9, "NEPAL: 3,915 MISSING DEAD", "FLOOD TOLL NOW 5,366", "AL JAZEERA"),
    (10, "BOAT SINKS OFF MAURITANIA", "100+ FEARED DEAD", "ONETURN"),
    (11, "HOUTHI DEBRIS HURTS 4 IN RIYADH", "DRONE KILLS 4 KIDS IN YEMEN", "AL JAZEERA"),
    (12, "EISENKOT POISED TO UNSEAT", "NETANYAHU AS ALLIES SPLIT", "REUTERS"),
    (13, "DENMARK, FRANCE SIGN", "NUCLEAR DETERRENCE PACT", "REUTERS"),
    (14, "NOBEL PEACE CHAIR REMOVED", "FRYDNES OUSTED BY LABOUR", "JUST SECURITY"),
    (15, "DRONE EVADED RADAR IN ATTACK", "THAT KILLED 6 US SOLDIERS", "AP"),
    (16, "NVIDIA CHIPS TRAINED", "IRAN-LINKED SATELLITE AI", "CNBC"),
]

# The 50 briefs: (title, source). Rendered "NN TITLE SRC" (source in red).
BRIEFS = [
    ("BUFFETT DIES AT 96; $157BN CHARITY", "ONETURN"),
    ("CLIPPER FLYBY 20:14 UTC, TO JUPITER", "NASA"),
    ("TANKER HITS MINE IN HORMUZ STRAIT", "REUTERS"),
    ("RUSSIAN STRIKES KILL 25 IN UKRAINE", "BBC"),
    ("BITCOIN -10% TO $52,900, 2-YEAR LOW", "COINDESK"),
    ("EPSTEIN FILES ACT PASSES SENATE, HOUSE", "BBC"),
    ("HUANG FACES SENATE OVER CHINA CHIPS", "AL JAZEERA"),
    ("8 TECH GIANTS BACK POST-QUANTUM CRYPTO", "CNBC"),
    ("NEPAL: 3,915 MISSING DECLARED DEAD", "AL JAZEERA"),
    ("BOAT SINKS OFF MAURITANIA, 100+ DEAD", "ONETURN"),
    ("HOUTHI DEBRIS INJURES 4 IN RIYADH", "AL JAZEERA"),
    ("EISENKOT POISED TO UNSEAT NETANYAHU", "REUTERS"),
    ("DENMARK, FRANCE SIGN NUCLEAR PACT", "REUTERS"),
    ("NOBEL PEACE CHAIR REMOVED", "JUST SECURITY"),
    ("DRONE EVADED RADAR, KILLED 6 US TROOPS", "AP"),
    ("NVIDIA CHIPS TRAINED IRAN-LINKED SAT AI", "CNBC"),
    ("US CUTS OFF UBL UAE BRANCHES OVER IRAN", "REUTERS"),
    ("RUSSIA STRIKES 2 ARMS SHIPS NEAR ODESA", "REUTERS"),
    ("RUBIO WARNS UKRAINE WAR COULD SPREAD", "REUTERS"),
    ("UAE QUITS SUDAN PEACE QUAD", "REUTERS"),
    ("IRAN VOWS TO BREAK US BLOCKADE", "10THINGS"),
    ("UN WARNS FAMINE RISK ACROSS AFRICA", "10THINGS"),
    ("CHINA AIR PATROLS AMID JAPAN TENSIONS", "10THINGS"),
    ("PNG REJECTS BOUGAINVILLE BID, 81-25", "ONETURN"),
    ("PENTAGON: CHINA TESTED SPACE WEAPON", "10THINGS"),
    ("US DEFINES ULTRA-PROCESSED FOODS", "10THINGS"),
    ("RUSSIAN PETROL OUTPUT FALLS 24%", "10THINGS"),
    ("AI ATTACK DOWNS CANADA EXPORT SYSTEM", "ONETURN"),
    ("UK PROBES AI PENSIONS ATTACK", "MORNING BRIEFING"),
    ("CISA: PATCH FILE-SERVER FLAW", "MORNING BRIEFING"),
    ("GOOGLE LAUNCHES GEMINI 4 LIVE", "MORNING BRIEFING"),
    ("SALESFORCE -9% DESPITE BEAT", "INVESTOPEDIA"),
    ("BAD BUNNY TOPS SPOTIFY AGAIN", "MORNING BRIEFING"),
    ("COURT DIVIDED ON WEAPONS BANS", "MORNING BRIEFING"),
    ("INDIA OKAYS BILL TO EXPAND PARLIAMENT", "ONETURN"),
    ("VIETNAM SWAPS DEATH TERMS FOR LIFE", "EURONEWS"),
    ("LARGEST WILDLIFE CROSSING OPENS IN LA", "ONETURN"),
    ("RECORD STORM FLOODS S. CALIFORNIA", "ONETURN"),
    ("KENYA PUMPS FIRST COMMERCIAL CRUDE", "ONETURN"),
    ("GAIA RELEASES NEW STAR MAP DATA", "ONETURN"),
    ("KIM ENDS FIRST STATE VISIT TO CHINA", "ONETURN"),
    ("SOUTH SUDAN PARTIES THREATEN VOTE BOYCOTT", "NNN"),
    ("RWANDA ROLLS OUT TWICE-YEARLY HIV SHOT", "NNN"),
    ("AUSTRALIA OKAYS BIGGEST NSW COALMINE PLAN", "NNN"),
    ("UGANDAN SINGER JOSE CHAMELEONE DIES AT 47", "NNN"),
    ("UNESCO LISTS CUISINE, BREAD, TAEKWONDO", "ONETURN"),
    ("LIVERPOOL, CHELSEA BOTH WIN 2-1", "PREMIER LEAGUE"),
    ("BARCA BEAT ATLETICO 2-1; REAL WIN 4-0", "FOOTBALL"),
    ("RAMAYANA CROSSES $200M WORLDWIDE", "DEADLINE"),
    ("ST. LOUIS CITY OUST LAFC 1-0 IN PLAYOFFS", "MLS"),
]

TIMELINE = [
    ("00:00", "KYIV OVERNIGHT", "STRIKES"),
    ("03:00", "NEPAL TOLL", "NOW 5,366"),
    ("06:00", "SENATE EPSTEIN", "FILES VOTE"),
    ("14:00", "BITCOIN PLUNGE", "TO $52,900"),
    ("15:00", "HUANG SENATE", "HEARING"),
    ("20:14", "CLIPPER FLYBY", "CLOSEST APPROACH"),
]

DATE_CHECK = [
    "MOTIONAL ROBOTAXIS ON UBER IN LAS VEGAS - DEC 2",
    "THIRTY-METER TELESCOPE TO FINAL DESIGN - DEC 2",
    "NASA TRACKS BIGGEST EL NINO IN 30 YRS - DEC 2",
    "MICHAEL CAINE DIES AT 93 - DEC 2",
    "GTA VI TAKES $3.8BN IN A DAY - NOV 30",
]

# Rough continents in map-grid coords (0-100 x, 0-50 y), mapped into map rect.
CONTINENTS = [
    [(5, 8), (22, 6), (30, 10), (28, 16), (20, 18), (14, 22), (8, 18), (4, 12)],  # N America
    [(24, 26), (30, 26), (33, 32), (30, 42), (26, 38), (23, 30)],  # S America
    [(46, 8), (54, 7), (56, 12), (50, 14), (46, 12)],  # Europe
    [(46, 20), (54, 20), (58, 26), (54, 34), (49, 36), (46, 28)],  # Africa
    [(56, 6), (80, 5), (88, 10), (84, 18), (76, 22), (70, 20), (64, 16), (58, 14), (56, 10)],  # Asia
    [(80, 32), (88, 32), (88, 38), (80, 38)],  # Australia
]
# Numbered dots on the map: (story no, grid x, grid y) -- grid is 100x30
MAP_DOTS = [
    (1, 14, 7), (2, 34, 11), (3, 60, 11), (4, 50, 6),
    (5, 21, 12), (9, 70, 10), (10, 45, 15), (24, 88, 20),
    (39, 53, 18), (44, 82, 21),
]

# ---------------------------------------------------------------- helpers
def draw_line(cv, x1, y1, x2, y2, c):
    dx, dy = abs(x2 - x1), abs(y2 - y1)
    sx = 1 if x1 < x2 else -1
    sy = 1 if y1 < y2 else -1
    err = dx - dy
    while True:
        cv.set(x1, y1, c)
        if x1 == x2 and y1 == y2:
            return
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x1 += sx
        if e2 < dx:
            err += dx
            y1 += sy


def draw():
    cv = Canvas(W, H, PAPER)
    mx = 12  # left margin; content width 1000

    # ---- masthead
    cv.rect(0, 0, W, 6, RED)
    cv.text_center(W // 2, 12, "THE WORLD IN ONE PAGE", 6, INK)
    cv.text_center(W // 2, 60, "THURSDAY 3 DECEMBER 2026  \u00b7  50 STORIES  \u00b7  ONE PAGE", 2, INK)
    # region count bar
    items = []
    for name, (col, cnt) in REGION.items():
        items.append((name, col, "%s %d" % (name, cnt)))
    widths = [8 + 4 + text_w(t, 1) for _, _, t in items]
    gap = (1000 - sum(widths)) / 7.0
    x = float(mx)
    for (name, col, t), w in zip(items, widths):
        cv.disc(int(x) + 4, 83, 4, col)
        cv.text(int(x) + 12, 80, t, 1, INK)
        x += w + gap
    cv.hline(mx, 92, 1000, LINE, 1)

    # ---- 4 hero cards
    hy, hh, cw, cg = 98, 112, 244, 8
    for i, (head, reg, d1, d2, src, num) in enumerate(HEROES):
        x = mx + i * (cw + cg)
        col = REGION[reg][0]
        cv.rect(x, hy, cw, hh, CARD)
        cv.border(x, hy, cw, hh, LINE, 1)
        cv.rect(x, hy, cw, 6, col)
        cv.text(x + 8, hy + 12, "%02d \u00b7 %s" % (num, reg), 1, col)
        lines = cv.wrap(head, 2, cw - 16)
        yy = hy + 24
        for ln in lines[:2]:
            cv.text(x + 8, yy, ln, 2, INK)
            yy += 16
        cv.text(x + 8, hy + 62, d1, 1, INK)
        cv.text(x + 8, hy + 71, d2, 1, INK)
        cv.text(x + 8, hy + 94, "SOURCE: " + src, 1, RED)
        cv.text(x + cw - 8 - text_w("HERO", 1), hy + 94, "HERO", 1, GREY)

    # ---- 12 small cards (stories 5-16)
    sy, sh, sr_gap = 216, 30, 3
    for i, (num, l1, l2, src) in enumerate(SMALL):
        r, cidx = divmod(i, 4)
        x = mx + cidx * (cw + cg)
        y = sy + r * (sh + sr_gap)
        reg = REGION_OF[num]
        col = REGION[reg][0]
        cv.rect(x, y, cw, sh, CARD)
        cv.border(x, y, cw, sh, LINE, 1)
        cv.rect(x, y, 4, sh, col)
        cv.text(x + 8, y + 8, "%02d" % num, 2, RED)
        cv.text(x + 32, y + 5, l1, 1, INK)
        cv.text(x + 32, y + 15, l2 + " - " + src, 1, GREY)

    # ---- brief list header
    cv.text(mx, 316, "THE 50 BRIEFS", 2, INK)
    cv.text(mx + 1000 - text_w("EVERY STORY, NUMBERED 1-50", 1), 319, "EVERY STORY, NUMBERED 1-50", 1, GREY)
    cv.hline(mx, 334, 1000, INK, 2)

    # ---- brief list: two columns of 25
    col_w, row_h = 492, 16
    warns = []
    for idx, (title, src) in enumerate(BRIEFS):
        n = idx + 1
        col_idx, row = divmod(idx, 25)
        x = mx + col_idx * (col_w + 16)
        y = 338 + row * row_h
        if row % 2 == 0:
            cv.rect(x, y, col_w, row_h, (247, 244, 236))
        total = 3 + len(title) + 1 + len(src)
        if total * 10 > col_w:
            warns.append("brief %d too long: %d chars" % (n, total))
        cv.text(x + 2, y + 1, "%02d" % n, 2, RED)
        tx = cv.text(x + 32, y + 1, title, 2, INK)
        cv.text(tx + 10, y + 1, src, 2, RED)
    cv.vline(mx + col_w + 8, 338, 25 * row_h, LINE, 1)

    # ---- timeline band (UTC)
    ty = 742
    cv.rect(mx, ty, 1000, 56, NAVY)
    cv.text(mx + 10, ty + 5, "TIMELINE - THURSDAY 3 DECEMBER (UTC)", 1, (200, 210, 225))
    slot_w = 1000 // 6
    for i, (t, l1, l2) in enumerate(TIMELINE):
        x = mx + i * slot_w
        if i:
            cv.vline(x, ty + 18, 34, (70, 95, 130), 1)
        cv.text(x + 10, ty + 17, t, 2, (255, 255, 255))
        cv.text(x + 10, ty + 34, l1, 1, (200, 210, 225))
        cv.text(x + 10, ty + 43, l2, 1, (200, 210, 225))

    # ---- map + legend
    cv.text(mx, 804, "THE WORLD, NUMBERED", 2, INK)
    cv.text(524, 804, "REGIONS - 50 STORIES", 2, INK)
    map_x, map_y, map_w, map_h = mx, 822, 500, 126
    cv.rect(map_x, map_y, map_w, map_h, (238, 240, 235))
    cv.border(map_x, map_y, map_w, map_h, LINE, 1)
    gx = lambda v: map_x + int(v * map_w / 100.0)
    gy = lambda v: map_y + int(v * map_h / 30.0)
    for cont in CONTINENTS:
        pts = [(gx(a), gy(b)) for a, b in cont]
        cv.poly(pts, LAND)
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            draw_line(cv, x1, y1, x2, y2, LAND_L)
    for num, a, b in MAP_DOTS:
        cx, cy = gx(a), gy(b)
        col = REGION[REGION_OF[num]][0]
        cv.disc(cx, cy, 9, col)
        cv.ring(cx, cy, 9, (255, 255, 255))
        cv.text_center(cx, cy - 3, str(num), 1, (255, 255, 255))
    # legend: two columns x 4 rows
    leg_names = list(REGION.keys())
    for i, name in enumerate(leg_names):
        col, cnt = REGION[name]
        lx = 524 + (i // 4) * 244
        ly = 824 + (i % 4) * 16
        cv.disc(lx + 5, ly + 3, 5, col)
        cv.text(lx + 14, ly, "%s %d" % (name, cnt), 1, INK)
    cv.text(524, 892, "NUMBERED ON MAP:", 1, RED)
    note = "1 BUFFETT  \u00b7  2 CLIPPER  \u00b7  3 HORMUZ  \u00b7  4 KYIV  \u00b7  5 BITCOIN  \u00b7  9 NEPAL  \u00b7  10 MAURITANIA  \u00b7  24 PNG  \u00b7  39 KENYA  \u00b7  44 AUSTRALIA"
    yy = 904
    for ln in cv.wrap(note, 1, 488):
        cv.text(524, yy, ln, 1, INK)
        yy += 10

    # ---- footer: date check (broke earlier -- NOT Dec 3 news)
    fy = 952
    cv.rect(mx, fy, 1000, 56, AMBER_BG)
    cv.border(mx, fy, 1000, 56, (180, 130, 30), 1)
    cv.text(mx + 10, fy + 6, "DATE CHECK - BROKE EARLIER, NOT DEC 3 NEWS:", 2, RED)
    yy = fy + 24
    for ln in cv.wrap("  \u2022  ".join(DATE_CHECK), 1, 980):
        cv.text(mx + 10, yy, ln, 1, INK)
        yy += 10
    cv.text_center(W // 2, 1012, "THE WORLD IN ONE PAGE  \u00b7  ALL 50 STORIES SOURCED  \u00b7  COMPILED 3 DEC 2026", 1, GREY)
    return cv, warns


def main():
    # sanity: counts must total exactly 50, every story assigned once
    assert len(BRIEFS) == 50, len(BRIEFS)
    assert sorted(REGION_OF) == list(range(1, 51)), "region assignment incomplete"
    assert sum(c for _, c in REGION.values()) == 50, sum(c for _, c in REGION.values())
    for name, (col, cnt) in REGION.items():
        got = sum(1 for n, r in REGION_OF.items() if r == name)
        assert got == cnt, (name, got, cnt)

    outdir = "/output"
    os.makedirs(outdir, exist_ok=True)
    # clean ONLY the contents of /output, never the folder itself
    for fn in os.listdir(outdir):
        p = os.path.join(outdir, fn)
        if os.path.isfile(p):
            os.remove(p)

    cv, warns = draw()
    for w in warns:
        print("WARN:", w)
    size = save_png(cv, os.path.join(outdir, "entry.png"))
    print("wrote /output/entry.png: %dx%d, %d bytes" % (W, H, size))
    print("stories: %d, regions total: %d" % (len(BRIEFS), sum(c for _, c in REGION.values())))


if __name__ == "__main__":
    main()
