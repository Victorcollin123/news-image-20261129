#!/usr/bin/env python3
"""news-image-20261129 v2: sum up Sunday 29 November 2026 in one image.

Stdlib-only. Draws a one-page newspaper front page (1024x1024 PNG) with an
own 5x7 bitmap font and an own PNG encoder. Deterministic: no time, no
randomness, no network, no input files. Writes /output/entry.png
(or $MAKEFUN_OUTPUT_DIR/entry.png).

v2: 79 stories (3 leads, 60 briefs, 16 sport and culture), 6 numbers.
Every brief headline is trimmed to one line, so the index columns read
clean with no ragged second lines.
"""
import os
import struct
import zlib

W, H = 1024, 1024
PAPER = (247, 243, 232)
INK = (18, 18, 18)
RED = (178, 34, 34)
BLUE = (28, 68, 128)
GREY = (110, 105, 95)
LIGHT = (232, 226, 210)

# ---------------------------------------------------------------- font: 5x7
# Each glyph: 7 rows of 5 bits ("1" = ink). Uppercase only; text is uppercased.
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
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "\u2022": ("00000", "00000", "01100", "01100", "01100", "00000", "00000"),
}

# ---------------------------------------------------------------- canvas
fb = bytearray(W * H * 3)


def fill(color):
    r, g, b = color
    fb[0::3] = bytes([r]) * (W * H)
    fb[1::3] = bytes([g]) * (W * H)
    fb[2::3] = bytes([b]) * (W * H)


def rect(x, y, w, h, color):
    r, g, b = color
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        n = x1 - x0
        fb[base:base + n * 3:3] = bytes([r]) * n
        fb[base + 1:base + n * 3 + 1:3] = bytes([g]) * n
        fb[base + 2:base + n * 3 + 2:3] = bytes([b]) * n


def hline(x, y, w, color, thick=1):
    rect(x, y, w, thick, color)


def vline(x, y, h, color, thick=1):
    rect(x, y, thick, h, color)


def disc(cx, cy, rad, color):
    for dy in range(-rad, rad + 1):
        for dx in range(-rad, rad + 1):
            if dx * dx + dy * dy <= rad * rad:
                xx, yy = cx + dx, cy + dy
                if 0 <= xx < W and 0 <= yy < H:
                    i = (yy * W + xx) * 3
                    fb[i], fb[i + 1], fb[i + 2] = color


def draw_char(x, y, ch, scale, color):
    glyph = FONT.get(ch, FONT[" "])
    for row in range(7):
        bits = glyph[row]
        for col in range(5):
            if bits[col] == "1":
                rect(x + col * scale, y + row * scale, scale, scale, color)


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, scale, color):
    s = s.upper()
    cx = x
    for ch in s:
        draw_char(cx, y, ch, scale, color)
        cx += 6 * scale
    return cx


def draw_text_centered(cx, y, s, scale, color):
    draw_text(cx - text_w(s, scale) // 2, y, s, scale, color)


def wrap(s, scale, max_w):
    """Greedy word wrap; returns list of lines fitting max_w pixels."""
    words = s.upper().split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_para(x, y, s, scale, max_w, color, leading=2):
    lines = wrap(s, scale, max_w)
    yy = y
    for ln in lines:
        draw_text(x, yy, ln, scale, color)
        yy += 7 * scale + leading
    return yy


# ---------------------------------------------------------------- PNG encoder
def chunk(ctype, data):
    out = struct.pack(">I", len(data)) + ctype + data
    out += struct.pack(">I", zlib.crc32(ctype + data) & 0xFFFFFFFF)
    return out


def write_png(path):
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        raw += fb[yy * W * 3:(yy + 1) * W * 3]
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------- masthead
def masthead():
    # red sun disc left, title, date line, double rule
    disc(64, 52, 26, RED)
    draw_text(100, 18, "THE WORLD", 11, INK)
    draw_text_centered(W // 2, 100, "SUNDAY, 29 NOVEMBER 2026", 2, INK)
    draw_text(24, 100, "NO. 29", 1, GREY)
    draw_text(W - 24 - text_w("ONE DAY, ONE PAGE", 1), 100, "ONE DAY, ONE PAGE", 1, GREY)
    hline(24, 122, W - 48, INK, 3)
    hline(24, 127, W - 48, INK, 1)


# ---------------------------------------------------------------- lead stories
LEADS = [
    ("SPAIN \u2022 ELECTION", "RIGHT WINS AS SANCHEZ CONCEDES",
     "PP 133, Vox 52, PSOE 115. The right bloc takes a majority in the 350-seat house."),
    ("TAIWAN \u2022 VOTE", "TAIWAN VOTES TO BRING BACK NUCLEAR",
     "DPP holds 10 of 22 cities as voters back ending the nuclear-free policy."),
    ("MYANMAR \u2022 STRIKES", "MYANMAR STRIKES KILL 60 IN 3 DAYS",
     "A wedding in Moe Bye is hit; 21 die, 5 of them children. The toll rises past 60."),
]


def leads(y_top=140):
    col_w = 312
    xs = [24, 356, 688]
    for (kicker, head, deck), x in zip(LEADS, xs):
        draw_text(x, y_top, kicker, 1, RED)
        yy = draw_para(x, y_top + 16, head, 3, col_w, INK, leading=3)
        draw_para(x, yy + 6, deck, 2, col_w, INK, leading=3)
    hline(24, 306, W - 48, INK, 2)


# ---------------------------------------------------------------- story index
# Every headline is 34 chars or fewer, so each brief fits on one line in its
# 220px column: no ragged second lines anywhere in the index.
INDEX_A = [
    "AFGHAN SCHOOL BLAST KILLS 10",
    "RUSSIA: 1,246 DRONES DOWNED",
    "UKRAINE SINKS SHIP OFF LIBYA",
    "NETANYAHU OFFERS ROTATION DEAL",
    "PAKISTAN TROOPS TO SAUDI ARABIA",
    "HOUTHIS FIRE ON RIYADH; STOPPED",
    "TWO TANKERS HIT MINES IN HORMUZ",
    "IRAN: US DRONE HIT FISHING BOAT",
    "GAZA: TWO MSF GUARDS KILLED",
    "8 STATES URGE PALESTINE VOTE 2027",
    "DUTERTE ICC TRIAL OPENS",
    "STOCKHOLM MARCHES FOR GAZA",
    "UGANDA TRIALS MRNA EBOLA VACCINE",
    "YEMEN: 87 HOUTHIS NEUTRALISED",
    "KAMCHATKA M6.2, NO TSUNAMI",
    "SOCAL M5.0; DELTA JET ABORTS",
    "EL NINO FLOODS HIT PERU, ECUADOR",
    "BANGLADESH BOMBS AND BUS FIRES",
    "HASINA RETURNS TO BANGLADESH",
    "NEPAL: 213 STILL MISSING",
    "KIM JONG UN CHINA VISIT WATCHED",
    "TRIBUNAL REJECTS ARGENTINA BID",
    "WHO: LIFT SANCTIONS ON CUBA",
    "UK: 340BN BENEFITS CYBERATTACK",
    "US AIR FORCE CLOUD HACKED",
    "UNITED FIDELITY BANK SEIZED",
    "EU SUMMIT FAILS ON BUDGET",
    "FRANCE IN TECHNICAL RECESSION",
    "US ECONOMY GREW 4.3% IN Q3",
    "BLACK FRIDAY SALES HIT $13.1BN",
    "MACY'S PARADE DELAYED BY STORMS",
    "FCC CLEARS SPACEX STARMIND",
    "OPENAI COUNTERSUES APPLE",
    "DEEPMIND: AI SELF-IMPROVES",
    "UN: AI OUTRUNS DIPLOMACY",
    "EUROPE VOTES ON SPACE PLAN",
    "TIRANA CLASHES TURN VIOLENT",
    "GARMENT ORDERS LEAVE BANGLADESH",
    "LEWIS PUGH SWIMS HORMUZ",
    "DOHA HOSTS CEASEFIRE TALKS",
    "KUSHNER FUND PUTS $31.8M IN ARXIS",
    "MV MARSA VIRGO HIJACKED AT SEA",
    "CANARY BOAT TRAGEDY: 14 DEAD",
    "UN WARNS OF NEW HUNGER HOTSPOTS",
    "TAIWAN OPPOSITION HOLDS TAIPEI",
    "PAKISTAN MEASLES CASES RISE",
    "ICC FAULTED ON VETTING JUDGES",
    "UKRAINE HIT 40 SITES IN 50 DAYS",
    "SPAIN RIGHT WINS: PP 133, VOX 52",
    "ALBANESE LANDS IN MEXICO",
    "SAUDIS DOWN 3 HOUTHI MISSILES",
    "PERU HELICOPTER CRASH KILLS 8",
    "ALASKA M7.5, TSUNAMI WARNING",
    "SWISS VOTE ON ARMS EXPORTS",
    "ISRAEL OKAYS GAZA FORCE",
    "NETANYAHU TALKS END NO DEAL",
    "SPACEX: STARLINK CLAIM FALSE",
    "ACLU SUES OVER SECRET SUBPOENAS",
    "KENYA CULT GUILTY OVER 123 DEATHS",
    "OPEC+ FREEZES OUTPUT TO 2027",
]

INDEX_B = [
    "ARSENAL 2-0 BRENTFORD, FIVE CLEAR",
    "LIVERPOOL 1-1 SUNDERLAND",
    "LEEDS 3-1 CHELSEA",
    "BRIGHTON 3-4 ASTON VILLA",
    "MAN UTD 0-4 BRENTFORD",
    "LEEDS 3-0 COVENTRY",
    "FOREST 3-2 CHELSEA",
    "EVERTON HOST LIVERPOOL IN DERBY",
    "MIKE LOVE OF BEACH BOYS DIES, 85",
    "PRINCESS KATE FILM ON RECOVERY",
    "GUKESH FACES SINDAROV IN CHESS",
    "LONDON MUSEUM REOPENS",
    "REAL MADRID 1-2 ALAVES AT HOME",
    "RUSSELL ON POLE AT QATAR GP",
    "VIENNA MARCHES ON ABUSE",
    "MUSK: GOOGLE EYES SPACEX POWER",
]

STATS = [
    ("PP 133", "SEATS AS SPAIN'S RIGHT WINS"),
    ("1,246", "DRONES DOWNED OVER RUSSIA"),
    ("60", "KILLED IN MYANMAR IN 3 DAYS"),
    ("$13.1BN", "SPENT ONLINE ON BLACK FRIDAY"),
    ("7.5", "ALASKA QUAKE, TSUNAMI WARNING"),
    ("38.6M", "SPANIARDS CALLED TO VOTE"),
]

COL_X = [24, 272, 520, 768]
COL_W = 232
STAT_X = [24, 186, 348, 510, 672, 834]
STAT_W = 154
ROW_H = 24


def section_bar(y, title, right):
    rect(24, y, W - 48, 26, INK)
    draw_text(34, y + 6, title, 2, PAPER)
    draw_text(W - 34 - text_w(right, 1), y + 9, right, 1, PAPER)


def index_grid(items, y_top):
    rows = (len(items) + 3) // 4
    for i, item in enumerate(items):
        col = i % 4
        row = i // 4
        x = COL_X[col]
        y = y_top + row * ROW_H
        draw_text(x, y + 1, "\u2022", 1, RED)
        lines = wrap(item, 1, COL_W - 12)
        yy = y
        for ln in lines[:2]:
            draw_text(x + 12, yy, ln, 1, INK)
            yy += 9
    return y_top + rows * ROW_H


def stats_band(y_top):
    for (num, label), x in zip(STATS, STAT_X):
        rect(x, y_top, STAT_W, 72, LIGHT)
        draw_text(x + 10, y_top + 10, num, 3, RED)
        draw_para(x + 10, y_top + 40, label, 1, STAT_W - 20, INK, leading=2)


def footer(y_top):
    hline(24, y_top, W - 48, INK, 2)
    draw_text_centered(W // 2, y_top + 16,
                       "ALL STORIES FIRST REPORTED ON SUNDAY 29 NOVEMBER 2026",
                       1, INK)
    draw_text_centered(W // 2, y_top + 34, "THE WORLD IN ONE PAGE", 1, GREY)
    hline(24, y_top + 58, W - 48, INK, 1)


def main():
    fill(PAPER)
    masthead()
    leads()
    total = len(LEADS) + len(INDEX_A) + len(INDEX_B)
    section_bar(318, "THE DAY IN BRIEF", "%d STORIES" % total)
    y = index_grid(INDEX_A, 352)
    section_bar(y + 12, "SPORT AND CULTURE", "%d STORIES" % len(INDEX_B))
    y = index_grid(INDEX_B, y + 12 + 34)
    sy = y + 16
    stats_band(sy)
    footer(sy + 72 + 12)
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    size = write_png(path)
    print("wrote %s (%d bytes, %d stories)" % (path, size, total))


if __name__ == "__main__":
    main()
