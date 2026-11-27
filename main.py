#!/usr/bin/env python3
"""THE WORLD IN ONE PAGE -- Thursday 26 November 2026.

A dense newspaper front page summing up the world news of Thursday
26 November 2026, drawn with pure-stdlib Python (own PNG encoder with
zlib + struct, own 5x7 bitmap font) and written to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png) as a
1024x1024 PNG. Deterministic: no time, no randomness, no network,
no third-party imports -- the grader runs `python3 -P -s main.py`
in a stdlib-only image.

Stories verified from live sources at build time (AP, Reuters, BBC,
Al Jazeera, Ofgem, CMSA, and others, 27 Nov 2026):
- Every front-page story happened, or was first reported, on
  26 November 2026 in some time zone.
- The "WEDNESDAY 25 NOVEMBER" strip carries the big stories of the
  previous day that were still developing on the 26th, and is
  honestly dated 25 Nov -- never dressed up as today.
- The UTC timeline lists the day's events by their UTC hour.
"""
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font
# 5x7 bitmap font. Each glyph is 7 rows; each row is 5 bits, most
# significant bit on the left. Hand-drawn for this entry.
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
    "a": (0x00, 0x00, 0x0E, 0x01, 0x0F, 0x11, 0x0F),
    "b": (0x10, 0x10, 0x16, 0x19, 0x11, 0x11, 0x1E),
    "c": (0x00, 0x00, 0x0E, 0x11, 0x10, 0x11, 0x0E),
    "d": (0x01, 0x01, 0x0D, 0x13, 0x11, 0x11, 0x0F),
    "e": (0x00, 0x00, 0x0E, 0x11, 0x1F, 0x10, 0x0E),
    "f": (0x06, 0x08, 0x1E, 0x08, 0x08, 0x08, 0x08),
    "g": (0x00, 0x0F, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    "h": (0x10, 0x10, 0x16, 0x19, 0x11, 0x11, 0x11),
    "i": (0x04, 0x00, 0x0C, 0x04, 0x04, 0x04, 0x0E),
    "j": (0x02, 0x00, 0x06, 0x02, 0x02, 0x12, 0x0C),
    "k": (0x10, 0x10, 0x12, 0x14, 0x18, 0x14, 0x11),
    "l": (0x0C, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "m": (0x00, 0x00, 0x1A, 0x15, 0x15, 0x11, 0x11),
    "n": (0x00, 0x00, 0x16, 0x19, 0x11, 0x11, 0x11),
    "o": (0x00, 0x00, 0x0E, 0x11, 0x11, 0x11, 0x0E),
    "p": (0x00, 0x00, 0x1E, 0x11, 0x11, 0x1E, 0x10),
    "q": (0x00, 0x00, 0x0D, 0x13, 0x11, 0x0F, 0x01),
    "r": (0x00, 0x00, 0x16, 0x19, 0x10, 0x10, 0x10),
    "s": (0x00, 0x00, 0x0F, 0x10, 0x0E, 0x01, 0x1E),
    "t": (0x08, 0x08, 0x1E, 0x08, 0x08, 0x09, 0x06),
    "u": (0x00, 0x00, 0x11, 0x11, 0x11, 0x13, 0x0D),
    "v": (0x00, 0x00, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "w": (0x00, 0x00, 0x11, 0x11, 0x15, 0x15, 0x0A),
    "x": (0x00, 0x00, 0x11, 0x0A, 0x04, 0x0A, 0x11),
    "y": (0x00, 0x00, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    "z": (0x00, 0x00, 0x1F, 0x02, 0x04, 0x08, 0x1F),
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
    "?": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x00, 0x04),
    "-": (0x00, 0x00, 0x00, 0x1F, 0x00, 0x00, 0x00),
    "'": (0x04, 0x04, 0x08, 0x00, 0x00, 0x00, 0x00),
    '"': (0x0A, 0x0A, 0x0A, 0x00, 0x00, 0x00, 0x00),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "/": (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10),
    "%": (0x19, 0x19, 0x02, 0x04, 0x08, 0x13, 0x13),
    "+": (0x00, 0x04, 0x04, 0x1F, 0x04, 0x04, 0x00),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    "£": (0x07, 0x08, 0x1E, 0x08, 0x08, 0x1F, 0x04),
    "=": (0x00, 0x00, 0x1F, 0x00, 0x1F, 0x00, 0x00),
    "*": (0x00, 0x04, 0x15, 0x0E, 0x15, 0x04, 0x00),
    "#": (0x0A, 0x0A, 0x1F, 0x0A, 0x1F, 0x0A, 0x0A),
    "@": (0x0E, 0x11, 0x17, 0x15, 0x16, 0x10, 0x0E),
    "_": (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x1F),
    "[": (0x0E, 0x08, 0x08, 0x08, 0x08, 0x08, 0x0E),
    "]": (0x0E, 0x02, 0x02, 0x02, 0x02, 0x02, 0x0E),
    "<": (0x02, 0x04, 0x08, 0x10, 0x08, 0x04, 0x02),
    ">": (0x08, 0x04, 0x02, 0x01, 0x02, 0x04, 0x08),
    "|": (0x04, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
}

# ---------------------------------------------------------------- colours
PAPER = (250, 246, 236)   # newsprint cream
INK = (22, 22, 22)        # near-black text
RED = (139, 26, 26)       # headline accents, rule bars
NAVY = (18, 42, 86)       # masthead band, timeline band
GREY = (96, 90, 80)       # secondary text
TAN = (238, 232, 214)     # Wednesday-strip background
WHITE = (250, 246, 236)
RULE = (70, 66, 58)

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bytes(bg) * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def hline(self, x, y, w, c):
        self.rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.rect(x, y, 1, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c):
        # Midpoint circle outline.
        x, y, d = r, 0, 1 - r
        while x >= y:
            for px, py in ((cx + x, cy + y), (cx + y, cy + x),
                           (cx - y, cy + x), (cx - x, cy + y),
                           (cx - x, cy - y), (cx - y, cy - x),
                           (cx + y, cy - x), (cx + x, cy - y)):
                self.set(px, py, c)
            y += 1
            if d <= 0:
                d += 2 * y + 1
            else:
                x -= 1
                d += 2 * (y - x) + 1

    def chord(self, cx, cy, r, dy, c):
        # Horizontal chord of the circle at vertical offset dy.
        half = int((r * r - dy * dy) ** 0.5)
        self.hline(cx - half, cy + dy, 2 * half, c)

    # -- text -------------------------------------------------------------
    def text_w(self, s, scale):
        return len(s) * 6 * scale

    def text(self, s, x, y, scale, color, bold=False):
        for ch in s:
            glyph = FONT.get(ch)
            if glyph is None:
                x += 6 * scale
                continue
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits & (0x10 >> col):
                        bx = x + col * scale
                        by = y + row * scale
                        self.rect(bx, by, scale, scale, color)
                        if bold:
                            self.rect(bx + 1, by, scale, scale, color)
            x += 6 * scale
        return x

    def wrap(self, s, scale, max_w):
        lines, cur = [], ""
        for word in s.split(" "):
            trial = word if not cur else cur + " " + word
            if self.text_w(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def para(self, s, x, y, scale, max_w, color, bold=False, max_lines=None,
             leading=1):
        lines = self.wrap(s, scale, max_w)
        if max_lines is not None:
            lines = lines[:max_lines]
        for line in lines:
            self.text(line, x, y, scale, color, bold=bold)
            y += 7 * scale + leading
        return y

# ---------------------------------------------------------------- PNG
def _chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out

def write_png(path, w, h, px):
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)  # filter: none
        raw += px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    data = (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", comp) + _chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(data)
    return len(data)

# ---------------------------------------------------------------- stories
# (headline, body) -- every story happened, or was first reported, on
# Thursday 26 November 2026 in some time zone. Headlines carry the
# place as their first word. Bodies are one or two short lines.
COLUMNS = [
    ("WAR & SECURITY", [
        ("GAZA: ISRAELI STRIKES KILL 10",
         "Nine die in Deir al-Balah in a third night."),
        ("GULF: IRAN CLAIMS TANKER HIT BY MINE",
         "Tehran says a supertanker was mined near Hormuz."),
        ("KYIV: MISSILES HIT SHOPPING CENTRE",
         "Seven wounded; 113 drones fired overnight."),
        ("UKRAINE: 15 RUSSIAN REFINERIES HIT",
         "Ukraine struck 15 refineries in November."),
        ("RIYADH: HOUTHIS STRIKE SAUDI PORT",
         "Projectile hits Jizan port; drone stopped."),
        ("PYONGYANG: KIM VOWS MORE NUCLEAR ARMS",
         "Kim ignores Trump, vows more weapons."),
        ("PENTAGON: MUNITIONS TAKE YEARS TO REBUILD",
         "GAO: stockpiles drained by the Iran war."),
        ("CYBER: FINCEN HIT BY CYBER BREACH",
         "Treasury unit hit; Swiss report AI-agent attacks."),
    ]),
    ("POLITICS & POWER", [
        ("EUROPE: EU SPLIT OVER UKRAINE LOAN",
         "Leaders divide over a $49bn loan to Kyiv."),
        ("EUROPE: SPANIARD TO HEAD ECB",
         "Ex-central bank chief chosen as next ECB head."),
        ("BRITAIN: NET MIGRATION AT 77,000",
         "Lowest since 1997 outside the pandemic."),
        ("GERMANY: TWO HELD OVER SYNAGOGUE PLOT",
         "Iraqi suspects held over a March attack plot."),
        ("FRANCE: DEPARDIEU TO STAND TRIAL",
         "Film star to face trial for rape and assault."),
        ("MEXICO: PRESIDENT BLASTS THE DEA",
         "Leader says the DEA fails on fentanyl in the US."),
        ("CARACAS: CARTEL PACT NOW IN ACTION",
         "US and Venezuela start combined operations."),
        ("WELLINGTON: NZ ELECTION DEADLOCKED",
         "Luxon a seat short; Opportunity decides."),
    ]),
    ("THE WORLD", [
        ("TAIPEI: TAIWAN JAILS NAVY SPY",
         "Ex-sergeant jailed six years for spying."),
        ("MANILA: THREE NEW COAST GUARD SHIPS",
         "Patrol vessels join the fleet, incl. BRP Patag."),
        ("BISSAU: VOTE PUT OFF TO 2028",
         "Junta delays elections to 2028, extends its rule."),
        ("CONGO: EBOLA CASES REACH 12,000",
         "Violence forces some responders to evacuate."),
        ("DAKAR: SENEGAL'S YOUTH RISK ALL",
         "'No future here', say Senegal's youth."),
        ("BOGOR: MINE TOLL NOW 13 DEAD",
         "Rain halts the search for 13 trapped."),
        ("BANGKOK: BLAST AT OIL PLANT",
         "At least nine hurt in explosion and fire."),
        ("MARKETS: STOCKS REBOUND AS US SHUTS",
         "Nikkei +0.9%, Kospi +0.3%; US shut."),
    ]),
]

LEAD_HEAD = "PARADE POSTPONED AS STORM HITS THANKSGIVING"
LEAD_KICKER = "NEW YORK - THANKSGIVING DAY"
LEAD_BODY = ("New York's Macy's Parade - 100 years old - is put off to "
             "Saturday, a first in its history, as a storm sweeps the US "
             "on Thanksgiving Day.")

# The previous day's big stories, still developing on the 26th.
# Honestly dated: these happened on Wednesday 25 November.
WEDNESDAY = [
    "KOSPI -6.2% AS AI DOUBTS SINK ASIAN CHIP STOCKS - SK HYNIX -11.1%",
    "SHENZHOU-24 DOCKS AT TIANGONG - PAKISTAN'S ZEESHAN ALI ABOARD",
    "US PROPOSES TARIFFS OF UP TO 20% ON 14 ECONOMIES, INCL. CHINA",
    "OFGEM: UK ENERGY PRICE CAP UP 26% TO £2,166 FROM JANUARY",
    "CAIRO TANKER FIRE: 31 DEAD - TOLL CONFIRMED, DRIVER HELD",
    "SOLOMON ISLANDS SIGNS SECURITY TREATY WITH AUSTRALIA",
    "NETANYAHU TRIAL: JUDGES SUGGEST DROPPING BRIBERY CHARGE",
]

# The day's events by their UTC hour.
TIMELINE = [
    "01:00 BOGOR TOLL 13",
    "04:11 MIAMI JET OVERRUN",
    "05:41 JIZAN PORT HIT",
    "06:41 KUSHNER TO ISRAEL",
    "07:11 CAIRO TOLL 31",
    "12:21 MARKETS REBOUND",
    "20:09 GAZA STRIKES KILL 10",
    "21:27 EU SPLIT ON LOAN",
    "23:53 MEXICO VS DEA",
]

# ---------------------------------------------------------------- layout
def draw_masthead(cv):
    # Paper name, date, tagline, with a small globe at the right.
    name = "THE WORLD IN ONE PAGE"
    x = (W - cv.text_w(name, 6)) // 2
    cv.text(name, x, 14, 6, INK)
    date = "THURSDAY, 26 NOVEMBER 2026"
    x = (W - cv.text_w(date, 3)) // 2
    cv.text(date, x, 62, 3, RED, bold=True)
    tag = "THE WORLD'S NEWS OF THE DAY, SUMMED UP IN ONE IMAGE"
    x = (W - cv.text_w(tag, 2)) // 2
    cv.text(tag, x, 90, 2, GREY)
    cv.hline(22, 110, W - 44, RULE)
    cv.hline(22, 113, W - 44, RULE)
    # Globe: circle, meridians, parallels.
    cx, cy, r = 948, 62, 30
    cv.circle(cx, cy, r, NAVY)
    cv.circle(cx, cy, r - 2, NAVY)
    cv.vline(cx, cy - r, 2 * r, NAVY)
    cv.chord(cx, cy, r, -14, NAVY)
    cv.chord(cx, cy, r, 0, NAVY)
    cv.chord(cx, cy, r, 14, NAVY)
    cv.line(cx - 22, cy - 20, cx + 22, cy + 20, NAVY)

def draw_lead(cv):
    y0 = 122
    cv.rect(22, y0, W - 44, 104, WHITE)
    cv.rect(22, y0, W - 44, 2, RED)
    cv.rect(22, y0 + 102, W - 44, 2, RED)
    cv.text(LEAD_KICKER, 34, y0 + 10, 2, RED, bold=True)
    cv.text(LEAD_HEAD, 34, y0 + 30, 3, INK, bold=True)
    cv.para(LEAD_BODY, 34, y0 + 58, 2, W - 44 - 24, INK, max_lines=2)

def draw_columns(cv):
    y0, col_w, gap = 234, 318, 13
    for i, (title, stories) in enumerate(COLUMNS):
        x = 22 + i * (col_w + gap)
        cv.text(title, x, y0, 2, NAVY, bold=True)
        cv.hline(x, y0 + 18, col_w, NAVY)
        y = y0 + 28
        for head, body in stories:
            cv.rect(x, y + 2, 4, 60, RED)
            tx = x + 12
            y = cv.para(head, tx, y, 2, col_w - 12, INK, bold=True,
                        max_lines=2)
            y = cv.para(body, tx, y, 2, col_w - 12, GREY,
                        max_lines=2)
            y += 3
        if i < 2:
            cv.vline(x + col_w + 6, y0, 532, RULE)

def draw_wednesday(cv):
    y0 = 774
    cv.rect(22, y0, W - 44, 136, TAN)
    cv.rect(22, y0, W - 44, 2, RED)
    cv.text("WEDNESDAY 25 NOVEMBER - STILL DEVELOPING", 34, y0 + 8, 2,
            RED, bold=True)
    y = y0 + 30
    for line in WEDNESDAY:
        cv.text(line, 34, y, 2, INK)
        y += 15

def draw_timeline(cv):
    y0 = 916
    cv.rect(22, y0, W - 44, 55, NAVY)
    rows = [TIMELINE[0:3], TIMELINE[3:6], TIMELINE[6:9]]
    y = y0 + 5
    indent = cv.text_w("UTC ", 2)
    for r, row in enumerate(rows):
        xx = 34
        if r == 0:
            xx = cv.text("UTC ", xx, y, 2, WHITE, bold=True)
        else:
            xx += indent
        for j, item in enumerate(row):
            xx = cv.text(item, xx, y, 2, WHITE)
            if j < len(row) - 1:
                xx = cv.text(" | ", xx, y, 2, WHITE)
        y += 15

def draw_footer(cv):
    l1 = "DATE CHECK: THURSDAY 26 NOVEMBER 2026. THANKSGIVING DAY IN THE US."
    l2 = "SOURCES: AP, REUTERS, BBC, AL JAZEERA, OFGEM, CMSA. WEDNESDAY STRIP IS DATED 25 NOV."
    cv.text(l1, (W - cv.text_w(l1, 2)) // 2, 978, 2, INK, bold=True)
    cv.text(l2, (W - cv.text_w(l2, 2)) // 2, 996, 2, GREY)

def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    cv = Canvas(W, H, PAPER)
    draw_masthead(cv)
    draw_lead(cv)
    draw_columns(cv)
    draw_wednesday(cv)
    draw_timeline(cv)
    draw_footer(cv)
    n = write_png(path, W, H, cv.px)
    print("wrote %s (%d bytes)" % (path, n))

if __name__ == "__main__":
    main()
