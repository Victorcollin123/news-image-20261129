#!/usr/bin/env python3
"""news-image-20261129: sum up Sunday 29 November 2026 in one image.

Stdlib-only. Draws a one-page newspaper front page (1024x1024 PNG) with an
own 5x7 bitmap font and an own PNG encoder. Deterministic: no time, no
randomness, no network, no input files. Writes /output/entry.png
(or $MAKEFUN_OUTPUT_DIR/entry.png).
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
    ("SPAIN \u2022 ELECTION", "SPAIN VOTES AS FAR RIGHT EYES POWER",
     "38.6m elect 350 MPs. PP leads the polls but may need Vox to govern."),
    ("TAIWAN \u2022 VOTE", "TAIWAN VOTES TO BRING BACK NUCLEAR",
     "DPP holds 10 of 22 cities as voters back ending the nuclear-free policy."),
    ("MYANMAR \u2022 STRIKES", "MYANMAR STRIKES KILL 70 AT WEDDING",
     "Airstrikes hit a wedding and a school. The junta toll rises past 70."),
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
INDEX_A = [
    "AFGHAN SCHOOL BLAST KILLS 10, WOUNDS 110",
    "RUSSIA SAYS 1,246 UKRAINIAN DRONES DOWNED",
    "UKRAINE SINKS RUSSIAN WARSHIP OFF LIBYA",
    "NETANYAHU OFFERS EISENKOT ROTATION DEAL",
    "PAKISTAN SENDS TROOPS TO SAUDI ARABIA",
    "HOUTHIS FIRE MISSILE AT RIYADH; INTERCEPTED",
    "IRAN: TWO TANKERS HIT MINES IN HORMUZ",
    "IRAN SAYS US DRONE HIT FISHING BOAT",
    "GAZA: TWO MSF GUARDS KILLED, UN CONDEMNS",
    "EIGHT STATES URGE PALESTINE VOTE IN 2027",
    "DUTERTE ICC TRIAL OPENS IN THE HAGUE",
    "STOCKHOLM MARCHES FOR GAZA CEASEFIRE",
    "UGANDA TRIALS FIRST MRNA EBOLA VACCINE",
    "YEMEN ARMY: 87 HOUTHIS NEUTRALISED",
    "KAMCHATKA M6.2 QUAKE, NO TSUNAMI",
    "SOCAL M5.0 QUAKE; DELTA JET ABORTS LANDING",
    "PERU, ECUADOR RIVERS FLOOD IN EL NINO RAINS",
    "BANGLADESH HIT BY BOMBS AND BUS FIRES",
    "HASINA RETURNS TO BANGLADESH",
    "NEPAL: 213 STILL MISSING AFTER FLOODS",
    "KIM JONG UN CHINA VISIT WATCHED IN SEOUL",
    "SEA LION: TRIBUNAL REJECTS ARGENTINA BID",
    "WHO: LIFT SANCTIONS ON CUBA",
    "UK DWP CONFIRMS 340BN BENEFITS CYBERATTACK",
    "US AIR FORCE CLOUD HACKED, AP REPORTS",
    "UNITED FIDELITY BANK SEIZED IN US",
    "EU SUMMIT FAILS ON BUDGET; 45BN LOAN STUCK",
    "FRANCE SLIPS INTO TECHNICAL RECESSION",
    "US ECONOMY GREW 4.3% IN Q3",
    "BLACK FRIDAY ONLINE SALES HIT $13.1BN",
    "MACY'S PARADE DELAYED BY STORMS",
    "FCC CLEARS SPACEX STARMIND MEGA-NETWORK",
    "OPENAI COUNTERSUES APPLE",
    "DEEPMIND: AI LEAP IS SELF-IMPROVEMENT",
    "UN: AI OUTRUNS DIPLOMACY, GUTERRES WARNS",
    "EUROPE TO VOTE ON FIRST HUMAN SPACE PLAN",
    "TIRANA CLASHES AS PROTESTS TURN VIOLENT",
    "GARMENT ORDERS WORTH $254M LEAVE BANGLADESH",
    "LEWIS PUGH SWIMS HORMUZ FOR THE OCEAN",
    "DOHA HOSTS NEW CEASEFIRE TALKS",
    "KUSHNER FUND PUTS $31.8M INTO ARXIS",
    "MV MARSA VIRGO HIJACKED AT SEA",
    "CANARY BOAT TRAGEDY: 14 DEAD",
    "UN WARNS OF NEW HUNGER HOTSPOTS",
    "TAIWAN OPPOSITION HOLDS TAIPEI",
    "PAKISTAN MEASLES CASES RISE, WHO WARNS",
    "ICC FAULTED ON VETTING JUDGES, AP FINDS",
    "UKRAINE HIT 40 RUSSIAN SITES IN 50 DAYS",
]

INDEX_B = [
    "ARSENAL 2-0 BRENTFORD, FIVE CLEAR",
    "LIVERPOOL 1-1 SUNDERLAND",
    "LEEDS 3-1 CHELSEA",
    "BRIGHTON 3-4 ASTON VILLA",
    "MAN UTD 0-4 BRENTFORD, POCHETTINO HUMBLED",
    "LEEDS 3-0 COVENTRY",
    "FOREST 3-2 CHELSEA",
    "MERSEYSIDE DERBY: EVERTON HOST LIVERPOOL",
    "MIKE LOVE OF THE BEACH BOYS DIES AT 85",
    "PRINCESS KATE FILM ON CANCER RECOVERY",
    "GUKESH FACES SINDAROV IN CHESS SHOWDOWN",
    "LONDON MUSEUM REOPENS ITS DOORS",
]

STATS = [
    ("1,246", "DRONES DOWNED OVER RUSSIA OVERNIGHT"),
    ("38.6M", "SPANIARDS CALLED TO VOTE"),
    ("70", "KILLED IN MYANMAR AIRSTRIKES"),
    ("$13.1BN", "SPENT ONLINE ON BLACK FRIDAY"),
]

COL_X = [24, 272, 520, 768]
COL_W = 232
ROW_H = 26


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
    for (num, label), x in zip(STATS, COL_X):
        rect(x, y_top, COL_W, 100, LIGHT)
        draw_text(x + 10, y_top + 12, num, 4, RED)
        draw_para(x + 10, y_top + 52, label, 1, COL_W - 20, INK, leading=2)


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
    stats_band(y + 16)
    footer(y + 16 + 116)
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    size = write_png(path)
    print("wrote %s (%d bytes, %d stories)" % (path, size, total))


if __name__ == "__main__":
    main()
