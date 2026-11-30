"""THE WORLD - Sunday, 29 November 2026.
A one-page newspaper front page drawn as a 1024x1024 PNG.
Stdlib only. Deterministic: no time, no random, no network, no input files.
Own 5x7 bitmap font, own PNG encoder (zlib).
Run: mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
Writes entry.png into $MAKEFUN_OUTPUT_DIR (default /output).
"""

import binascii
import os
import struct
import zlib

W = 1024
H = 1024
MARGIN = 28
CW = W - 2 * MARGIN  # 968 content width

PAPER = (255, 255, 255)
INK = (0, 0, 0)
RED = (176, 32, 32)
GREY = (90, 90, 90)

# ---------------------------------------------------------------- font
# 5x7 bitmap glyphs, one string per row, '1' = ink. Authored for this page.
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
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "*": ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
}


def adv(scale):
    return 5 * scale + 1


def text_w(s, scale):
    if not s:
        return 0
    return len(s) * adv(scale) - 1


# ---------------------------------------------------------------- canvas
class Page:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def put(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = color[0]
            self.px[i + 1] = color[1]
            self.px[i + 2] = color[2]

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.put(xx, yy, color)

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.rect(x, y, thick, h, color)

    def glyph(self, x, y, ch, scale, color):
        rows = FONT.get(ch)
        if rows is None:
            return
        for r in range(7):
            row = rows[r]
            for c in range(5):
                if row[c] == "1":
                    self.rect(x + c * scale, y + r * scale, scale, scale, color)

    def text(self, x, y, s, scale, color=INK):
        s = s.upper()
        cx = x
        for ch in s:
            self.glyph(cx, y, ch, scale, color)
            cx += adv(scale)
        return cx

    def text_c(self, cx, y, s, scale, color=INK):
        self.text(cx - text_w(s, scale) // 2, y, s, scale, color)

    def text_r(self, rx, y, s, scale, color=INK):
        self.text(rx - text_w(s, scale), y, s, scale, color)


def wrap(s, max_w, scale):
    """Word-wrap s to lines fitting max_w pixels at scale."""
    words = s.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(trial, scale) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- content
LEAD1 = (
    "SPAIN DECIDES",
    "RIGHT WINS SPAIN, SANCHEZ CONCEDES",
    "PP takes 133 seats as Vox surges to 52; together the right holds 185 of 350. "
    "Sanchez concedes after eight years in power.",
)
LEAD2 = (
    "TAIWAN VOTES",
    "TAIWAN VOTES NUCLEAR BACK",
    "Voters back scrapping the nuclear-free policy, 62% to 38%.",
)
LEAD3 = (
    "MYANMAR",
    "WEDDING HIT, TOLL HITS 60",
    "About 60 die in three days of strikes; 21 at a wedding in Moe Bye.",
)

BRIEFS = [
    "SPAIN TURNOUT A RECORD 79.6%",
    "FEIJOO SET TO BE NEXT PM",
    "VOX SET TO ENTER GOVERNMENT",
    "PSOE FALLS TO 115 SEATS",
    "TAIWAN YES VOTE TOPS 7.4M",
    "TAIWAN KMT WINS BIG LOCALLY",
    "CHINA: REUNION IS INEVITABLE",
    "MOE BYE WEDDING HIT KILLS 21",
    "MRAUK-U MARKET BLAST KILLS 9",
    "MYANMAR TOLL REACHES 60",
    "M7.5 QUAKE HITS ALASKA COAST",
    "TSUNAMI ADVISORY IS LIFTED",
    "HOUTHI MISSILES AT RIYADH",
    "SAUDIS DOWN RIYADH MISSILE",
    "HOUTHI LAUNCHER DESTROYED",
    "PAKISTAN TROOPS GO TO SAUDI",
    "ALBANESE LANDS IN MEXICO",
    "COSTA RICA COURT ASKS WHY",
    "PERU CHOPPER CRASH KILLS 8",
    "SWISS BACK ARMS EXPORT EASE",
    "SWISS BAN LOUD FIREWORKS",
    "SWISS VOTERS REJECT VAT HIKE",
    "OPEC+ OUTPUT FREEZE TO MARCH",
    "BRENT HOLDS NEAR $95 A BBL",
    "IRAQ WARNS IT MAY QUIT OPEC+",
    "KENYA CULT CHIEF GUILTY",
    "MACKENZIE JAILED 200 YEARS",
    "TANKERS HIT MINES IN HORMUZ",
    "US DISABLES SHIP OFF OMAN",
    "ISRAEL OKS GAZA FORCE PILOT",
    "MSF STAFF KILLED IN GAZA",
    "RUSSIA: 1,246 DRONES DOWNED",
    "UKRAINE DRONES HIT CRIMEA",
    "HAMAS URGES REAL CEASEFIRE",
    "BOARD OF PEACE MAY QUIT GAZA",
    "AFGHAN SCHOOL BLAST KILLS 10",
    "PERU FLOODS HIT PIURA REGION",
    "CALIFORNIA QUAKE RATTLES LA",
    "INDIA BUS CRASH KILLS 26",
    "BANGLADESH UNREST KILLS 2",
    "ALBANIA PROTESTS TURN UGLY",
    "ESTONIA SHUTS RUSSIA BORDER",
    "UKRAINE CLAIMS LASER KILL",
    "WLFI TOKEN SLUMPS OVER 50%",
    "NETANYAHU COURTS EISENKOT",
    "NEW CORTES CONVENE ON DEC 23",
    "TAIWAN ATOM IDLE SINCE 2025",
    "VOX UP 19 SEATS SINCE 2023",
    "FRENTE AMPLIO WINS JUST 10",
    "PODEMOS LOSES ALL ITS SEATS",
    "SWISS ARMS SALES ROSE 43%",
    "GERMANY TOP SWISS ARMS BUYER",
    "MYANMAR WAR DEAD TOP 100,000",
    "ICJ FINDS MYANMAR GENOCIDE",
    "HOUTHI DRONE DOWNED FRIDAY",
    "SAUDI ALERTS SOUND IN RIYADH",
    "TAIWAN TURNOUT HITS 62.79%",
    "KMT: RESTART NUCLEAR FAST",
    "ALBANESE TO STAY 5 DAYS",
    "PERU PROBES CHOPPER CRASH",
]

SPORT = [
    "ARSENAL 2-2 CITY: TIMBER LEVELS LATE",
    "BRENTFORD ROUT MAN UTD 4-0 AWAY",
    "MADRID 1-2 ALAVES: BELLINGHAM OFF",
    "RUSSELL TAKES QATAR GP POLE IN 1:21.695",
    "ANTONELLI WINS QATAR GP IN LUSAIL",
    "SINDAROV BEATS GUKESH, LEADS WORLDS 3-2",
    "BEACH BOYS' MIKE LOVE DIES AT 85",
    "LIVERPOOL HELD IN MERSEY DERBY DRAW",
    "HULL HIT THREE PAST CRYSTAL PALACE",
    "MADDISON DOUBLE SINKS SUNDERLAND",
    "NEWCASTLE EDGE BRIGHTON IN NARROW WIN",
    "BOURNEMOUTH MAKE IT 11 WINS IN A ROW",
    "CREW DUMP INTER MIAMI OUT OF MLS",
    "ROMA 2-2 PSG ENDS HOLDERS' PERFECT RUN",
    "HAALAND EQUALS CLUB RECORD: 177 GOALS",
    "NORRIS THIRD ON QATAR GP GRID",
]

NUMBERS = [
    ("185", "PP + VOX SEATS"),
    ("133", "PP SEATS"),
    ("7.5", "ALASKA QUAKE"),
    ("60", "MYANMAR DEAD IN 3 DAYS"),
    ("7.4M", "TAIWAN YES VOTES"),
    ("79.6%", "SPAIN TURNOUT"),
]


# ---------------------------------------------------------------- drawing
def draw():
    p = Page(W, H, PAPER)
    x0 = MARGIN
    x1 = W - MARGIN

    # Masthead
    p.text_c(W // 2, 12, "THE WORLD", 9, INK)
    p.hline(x0, 84, CW, INK, 3)
    p.hline(x0, 89, CW, RED, 2)
    # Dateline row
    p.text(x0, 98, "SUNDAY, 29 NOVEMBER 2026", 2, INK)
    p.text_c(W // 2, 98, "NO. 29", 2, INK)
    p.text_r(x1, 98, "ONE DAY, ONE PAGE", 2, INK)
    p.hline(x0, 116, CW, INK, 2)

    # Lead 1, full width
    p.text(x0, 126, LEAD1[0], 2, RED)
    p.text(x0, 146, LEAD1[1], 4, INK)
    deck = wrap(LEAD1[2], CW, 2)
    yy = 180
    for line in deck:
        p.text(x0, yy, line, 2, INK)
        yy += 17
    p.hline(x0, 218, CW, INK, 2)

    # Leads 2 and 3, side by side
    col_w = (CW - 16) // 2
    p.vline(x0 + col_w + 8, 226, 86, GREY, 1)
    for i, lead in enumerate((LEAD2, LEAD3)):
        cx = x0 + i * (col_w + 16)
        p.text(cx, 228, lead[0], 2, RED)
        p.text(cx, 248, lead[1], 3, INK)
        deck = wrap(lead[2], col_w, 2)
        yy = 274
        for line in deck:
            p.text(cx, yy, line, 2, INK)
            yy += 17
    p.hline(x0, 314, CW, INK, 2)

    # The day in brief: 3 columns x 20 rows, one line each
    p.text_c(W // 2, 324, "THE DAY IN BRIEF", 3, INK)
    p.hline(x0, 350, CW, INK, 1)
    brief_w = (CW - 32) // 3
    for idx, item in enumerate(BRIEFS):
        col = idx // 20
        row = idx % 20
        cx = x0 + col * (brief_w + 16)
        cy = 358 + row * 15
        p.text(cx, cy, item, 2, INK)
    p.hline(x0, 660, CW, INK, 2)

    # Sport and culture: 2 columns x 8 rows
    p.text_c(W // 2, 670, "SPORT AND CULTURE", 3, INK)
    p.hline(x0, 696, CW, INK, 1)
    sport_w = (CW - 16) // 2
    for idx, item in enumerate(SPORT):
        col = idx // 8
        row = idx % 8
        cx = x0 + col * (sport_w + 16)
        cy = 704 + row * 16
        p.text(cx, cy, item, 2, INK)
    p.hline(x0, 838, CW, INK, 2)

    # By the numbers: 6 boxes
    p.text_c(W // 2, 846, "BY THE NUMBERS", 2, RED)
    box_w = 153
    gap = 10
    for i, (num, label) in enumerate(NUMBERS):
        bx = x0 + i * (box_w + gap)
        p.rect(bx, 866, box_w, 62, (245, 245, 245))
        p.hline(bx, 866, box_w, INK, 1)
        p.hline(bx, 927, box_w, INK, 1)
        p.text_c(bx + box_w // 2, 872, num, 4, INK)
        lab = wrap(label, box_w - 8, 1)
        ly = 904
        for line in lab:
            p.text_c(bx + box_w // 2, ly, line, 1, GREY)
            ly += 9
    p.hline(x0, 938, CW, INK, 2)

    # Footer
    p.text_c(W // 2, 950, "ALL STORIES CHECKED AGAINST WIRE REPORTS OF 29 NOVEMBER 2026.", 2, INK)
    p.text_c(W // 2, 972, "PRICE: FREE. PRINTED IN ONE IMAGE.", 2, GREY)
    return p


# ---------------------------------------------------------------- png
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(page):
    raw = bytearray()
    for y in range(page.h):
        raw.append(0)
        raw += page.px[y * page.w * 3:(y + 1) * page.w * 3]
    ihdr = struct.pack(">IIBBBBB", page.w, page.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


def main():
    # Layout guards: every brief fits its column on one line, sport too.
    brief_w = (CW - 32) // 3
    for item in BRIEFS:
        assert text_w(item, 2) <= brief_w, "brief too long: " + item
    sport_w = (CW - 16) // 2
    for item in SPORT:
        assert text_w(item, 2) <= sport_w, "sport too long: " + item
    assert len(BRIEFS) == 60, len(BRIEFS)
    assert len(SPORT) == 16, len(SPORT)

    page = draw()
    png = encode_png(page)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png)
    total = 3 + len(BRIEFS) + len(SPORT)
    print("wrote", path, len(png), "bytes", "stories:", total)


if __name__ == "__main__":
    main()
