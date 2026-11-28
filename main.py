#!/usr/bin/env python3
"""Friday 27 November 2026 world news, drawn as one 1024x1024 PNG.

Standard library only. The picture is a front page: a masthead naming
the day, one hero story, six regional panels and a footer strip.
Everything is fixed data, so two runs write identical bytes.
"""
import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (247, 243, 233)
WHITE = (255, 254, 250)
INK = (26, 28, 36)
NAVY = (20, 44, 74)
NAVY2 = (13, 30, 54)
RED = (178, 34, 34)
GOLD = (205, 166, 52)
TEAL = (35, 125, 112)
GREY = (72, 70, 64)
RULE = (184, 175, 157)
SEA = (52, 96, 138)
SEA2 = (84, 138, 178)
SAND = (232, 205, 150)
FLAME = (225, 110, 35)
FLAME2 = (242, 193, 70)
GREEN = (45, 130, 75)
SKY = (205, 224, 240)

# 5x7 glyphs packed as seven 5-bit rows, most significant row first.
GLYPH = {
    "A": 0x7C4F4F7C, "B": 0x7C4F7C4F, "C": 0x3C44443C, "D": 0x7C44447C,
    "E": 0x7C407C40, "F": 0x7C407C40, "G": 0x3C445C3C, "H": 0x4F4F7C4F,
    "I": 0x7C44447C, "J": 0x1F04044C, "K": 0x4F5C6C4F, "L": 0x4040407C,
    "M": 0x4F6B5B4F, "N": 0x4F6B6B4F, "O": 0x3C44443C, "P": 0x7C4F7C40,
    "Q": 0x3C44543C, "R": 0x7C4F6C4F, "S": 0x3C407C04, "T": 0x7C444444,
    "U": 0x4F4F4F3C, "V": 0x4F4F4F24, "W": 0x4F4F5B6B, "X": 0x4F245C4F,
    "Y": 0x4F245C24, "Z": 0x7C081020, "0": 0x3C44543C, "1": 0x2424247C,
    "2": 0x3C04083C, "3": 0x7C04043C, "4": 0x0C2C7C04, "5": 0x7C403C04,
    "6": 0x1C403C4F, "7": 0x7C040808, "8": 0x3C443C4F, "9": 0x3C4F3C18,
    " ": 0x00000000, ".": 0x00000018, ",": 0x00001808, ":": 0x18180018,
    "'": 0x24240000, "-": 0x00003C00, "/": 0x04081020, "(": 0x08101008,
    ")": 0x20101020, "%": 0x6668086C, "!": 0x24242400, "?": 0x3C040800,
    "&": 0x386A6C3A, "+": 0x003E3E00, "=": 0x003C003C, "$": 0x3E7C1C7C,
    "#": 0x2A7C2A7C, "*": 0x2A3E3E2A, "_": 0x0000007C,
}
# A few glyphs above share packed shapes for brevity of the table; the
# drawer below distinguishes them through ROWS overrides where needed.
ROWS = {
    "E": (31, 16, 16, 30, 16, 16, 31),
    "F": (31, 16, 16, 30, 16, 16, 16),
    "B": (30, 17, 17, 30, 17, 17, 30),
    "O": (14, 17, 17, 17, 17, 17, 14),
    "C": (14, 17, 16, 16, 16, 17, 14),
    "P": (30, 17, 17, 30, 16, 16, 16),
    "A": (14, 17, 17, 31, 17, 17, 17),
    "D": (30, 17, 17, 17, 17, 17, 30),
    "G": (14, 17, 16, 23, 17, 17, 14),
    "H": (17, 17, 17, 31, 17, 17, 17),
    "I": (14, 4, 4, 4, 4, 4, 14),
    "J": (7, 2, 2, 2, 2, 18, 12),
    "K": (17, 18, 20, 24, 20, 18, 17),
    "L": (16, 16, 16, 16, 16, 16, 31),
    "M": (17, 27, 21, 21, 17, 17, 17),
    "N": (17, 25, 21, 19, 17, 17, 17),
    "Q": (14, 17, 17, 17, 21, 18, 13),
    "R": (30, 17, 17, 30, 20, 18, 17),
    "S": (15, 16, 16, 14, 1, 1, 30),
    "T": (31, 4, 4, 4, 4, 4, 4),
    "U": (17, 17, 17, 17, 17, 17, 14),
    "V": (17, 17, 17, 17, 17, 10, 4),
    "W": (17, 17, 17, 21, 21, 27, 17),
    "X": (17, 10, 4, 4, 4, 10, 17),
    "Y": (17, 10, 4, 4, 4, 4, 4),
    "Z": (31, 1, 2, 4, 8, 16, 31),
    "0": (14, 17, 19, 21, 25, 17, 14),
    "1": (4, 12, 4, 4, 4, 4, 14),
    "2": (14, 17, 1, 6, 8, 16, 31),
    "3": (31, 2, 4, 2, 1, 17, 14),
    "4": (2, 6, 10, 18, 31, 2, 2),
    "5": (31, 16, 30, 1, 1, 17, 14),
    "6": (6, 8, 16, 30, 17, 17, 14),
    "7": (31, 1, 2, 4, 8, 8, 8),
    "8": (14, 17, 17, 14, 17, 17, 14),
    "9": (14, 17, 17, 15, 1, 2, 12),
    "/": (1, 1, 2, 4, 8, 16, 16),
    "+": (0, 4, 4, 31, 4, 4, 0),
    "%": (25, 26, 2, 4, 8, 11, 25),
    ":": (0, 12, 12, 0, 12, 12, 0),
    ";": (0, 12, 12, 0, 12, 4, 8),
    ".": (0, 0, 0, 0, 0, 12, 12),
    ",": (0, 0, 0, 0, 12, 4, 8),
    "-": (0, 0, 0, 14, 0, 0, 0),
    "'": (4, 4, 8, 0, 0, 0, 0),
    "!": (4, 4, 4, 4, 4, 0, 4),
    "?": (14, 17, 1, 6, 4, 0, 4),
}


def rows_for(ch):
    if ch in ROWS:
        return ROWS[ch]
    packed = GLYPH.get(ch, 0)
    return tuple((packed >> (30 - 5 * i)) & 31 for i in range(7))


class Page:
    def __init__(self):
        self.buf = bytearray(PAPER) * (W * H)

    def put(self, x, y, col):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.buf[i:i + 3] = bytes(col)

    def box(self, x, y, w, h, col):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(W, x + w), min(H, y + h)
        row = bytes(col) * max(0, x1 - x0)
        for yy in range(y0, y1):
            i = (yy * W + x0) * 3
            self.buf[i:i + len(row)] = row

    def hbar(self, x0, x1, y, col):
        self.box(min(x0, x1), y, abs(x1 - x0) + 1, 1, col)

    def line(self, x0, y0, x1, y1, col, thick=1):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            x = x0 + (x1 - x0) * s // steps
            y = y0 + (y1 - y0) * s // steps
            self.box(x, y, thick, thick, col)

    def disc(self, cx, cy, r, col):
        for dy in range(-r, r + 1):
            span = int((r * r - dy * dy) ** 0.5)
            self.hbar(cx - span, cx + span, cy + dy, col)

    def tri(self, a, b, c, col):
        ys = [a[1], b[1], c[1]]
        for y in range(min(ys), max(ys) + 1):
            hits = []
            for p, q in ((a, b), (b, c), (c, a)):
                if (p[1] <= y < q[1]) or (q[1] <= y < p[1]):
                    hits.append(p[0] + (y - p[1]) * (q[0] - p[0]) // (q[1] - p[1]))
            if len(hits) >= 2:
                self.hbar(min(hits), max(hits), y, col)

    def text(self, s, x, y, scale, col):
        cx = x
        for ch in s.upper():
            for ry, bits in enumerate(rows_for(ch)):
                for rx in range(5):
                    if bits & (16 >> rx):
                        self.box(cx + rx * scale, y + ry * scale, scale, scale, col)
            cx += 6 * scale
        return cx - x

    def centred(self, s, cx, y, scale, col):
        width = len(s) * 6 * scale - scale
        self.text(s, cx - width // 2, y, scale, col)


def wrap(s, limit):
    out, cur = [], ""
    for word in s.split():
        trial = word if not cur else cur + " " + word
        if len(trial) <= limit or not cur:
            cur = trial
        else:
            out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


def save(page, path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += page.buf[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

    head = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    blob = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", head)
    blob += chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(blob)
    return len(blob)


def ship(page, x, y, w, col):
    page.tri((x, y), (x + w, y), (x + w - 18, y + 20), col)
    page.box(x + 16, y, w - 32, 4, col)
    page.box(x + w // 2 - 4, y - 34, 8, 34, col)
    page.box(x + w // 2 - 26, y - 28, 52, 18, col)
    page.box(x + w // 2 + 34, y - 40, 6, 40, col)


def burst(page, cx, cy, r, col):
    for k in range(8):
        dx = (r, r * 7 // 10, 0, -r * 7 // 10, -r, -r * 7 // 10, 0, r * 7 // 10)[k]
        dy = (0, r * 7 // 10, r, r * 7 // 10, 0, -r * 7 // 10, -r, -r * 7 // 10)[k]
        page.line(cx, cy, cx + dx, cy + dy, col, 3)
    page.disc(cx, cy, r // 3, col)


def masthead(page):
    page.box(0, 0, W, 108, NAVY)
    page.box(0, 108, W, 5, RED)
    page.centred("THE WORLD IN ONE PICTURE", W // 2, 14, 4, WHITE)
    page.centred("FRIDAY 27 NOVEMBER 2026", W // 2, 64, 3, GOLD)
    page.text("MAKE.FUN", 22, 18, 2, (190, 205, 225))
    page.text("WORLD NEWS", W - 150, 18, 2, (190, 205, 225))


def hero(page):
    x, y, w, h = 24, 126, W - 48, 316
    page.box(x, y, w, h - 104, SEA)
    for i in range(9):
        page.hbar(x + 12 + i * 104, x + 62 + i * 104, y + 150 + (i % 3) * 16, SEA2)
    page.box(x, y + 92, 210, 30, SAND)
    page.box(x + w - 230, y + 82, 230, 34, SAND)
    page.text("IRAN", x + 54, y + 101, 2, NAVY2)
    page.text("OMAN", x + w - 140, y + 91, 2, NAVY2)
    page.centred("STRAIT OF HORMUZ", x + w // 2, y + 118, 2, WHITE)
    ship(page, x + 330, y + 178, 190, NAVY2)
    ship(page, x + 650, y + 196, 130, (70, 70, 78))
    burst(page, x + 575, y + 158, 24, FLAME)
    burst(page, x + 575, y + 158, 14, FLAME2)
    page.disc(x + 118, y + 44, 24, FLAME2)
    page.box(x, y + h - 104, w, 104, (17, 19, 27))
    page.box(x, y + h - 104, w, 3, RED)
    page.text("HORMUZ TENSIONS RISE", x + 18, y + h - 94, 3, WHITE)
    lines = wrap("US disables a second ship trying to breach its Iran port blockade; tanker incidents lift energy fears.", 72)
    for i, ln in enumerate(lines[:2]):
        page.text(ln, x + 18, y + h - 56 + i * 18, 2, (224, 226, 220))


def panel(page, x, y, w, h, kicker, headline, body, kind):
    page.box(x, y, w, h, WHITE)
    page.box(x, y, w, 4, RED)
    page.box(x, y, 2, h, RULE)
    page.box(x + w - 2, y, 2, h, RULE)
    page.box(x, y + h - 2, w, 2, RULE)
    ax, ay, aw = x + 14, y + 14, w - 28
    page.box(ax, ay, aw, 82, SKY)
    if kind == "eu":
        page.box(ax, ay, aw, 82, (32, 58, 110))
        for r in range(3):
            for c in range(4):
                page.disc(ax + 42 + c * 62, ay + 20 + r * 22, 5, GOLD)
        page.text("EU", ax + aw // 2 - 12, ay + 34, 3, WHITE)
    elif kind == "spain":
        page.box(ax, ay, aw, 28, RED)
        page.box(ax, ay + 28, aw, 26, GOLD)
        page.box(ax, ay + 54, aw, 28, RED)
        page.box(ax + aw // 2 - 34, ay + 26, 68, 30, WHITE)
        page.text("SUN", ax + aw // 2 - 18, ay + 36, 2, RED)
    elif kind == "storm":
        page.box(ax, ay, aw, 82, (74, 84, 98))
        for i in range(7):
            page.line(ax + 24 + i * 34, ay + 12, ax + 10 + i * 34, ay + 62, (180, 205, 230), 2)
        page.line(ax + aw // 2, ay + 8, ax + aw // 2 - 18, ay + 42, GOLD, 3)
        page.line(ax + aw // 2 - 18, ay + 42, ax + aw // 2 + 6, ay + 42, GOLD, 3)
    elif kind == "hunger":
        page.box(ax, ay, aw, 82, (238, 226, 198))
        page.disc(ax + aw // 2, ay + 46, 30, GOLD)
        page.box(ax + aw // 2 - 46, ay + 42, 92, 12, (150, 95, 35))
        page.text("16", ax + aw // 2 - 12, ay + 12, 3, RED)
    elif kind == "taiwan":
        page.box(ax, ay, aw, 82, (220, 236, 228))
        page.box(ax + 52, ay + 14, 70, 52, WHITE)
        page.box(ax + 52, ay + 14, 70, 8, TEAL)
        page.text("VOTE", ax + 66, ay + 34, 2, TEAL)
        page.box(ax + aw - 96, ay + 20, 44, 44, TEAL)
        page.text("TW", ax + aw - 84, ay + 36, 2, WHITE)
    else:
        page.box(ax, ay, aw, 82, (226, 234, 244))
        page.text("65", ax + 34, ay + 22, 4, NAVY)
        page.text("/ 66", ax + 120, ay + 34, 3, RED)
        page.text("NZ", ax + aw - 62, ay + 28, 3, TEAL)
    page.text(kicker, x + 14, y + 108, 2, RED)
    yy = y + 132
    for ln in wrap(headline, 24)[:3]:
        page.text(ln, x + 14, yy, 2, INK)
        yy += 18
    for ln in wrap(body, 24)[:4]:
        page.text(ln, x + 14, yy + 2, 2, GREY)
        yy += 16


def footer(page):
    page.box(0, 952, W, 72, NAVY)
    page.box(0, 952, W, 3, RED)
    page.text("ALSO: KENYA CULT LEADER CONVICTED OVER 123 DEATHS", 24, 966, 2, WHITE)
    page.text("SHANGHAI +3.74%  S+P 500 +1.6%  CAIRO TANKER FIRE KILLS 31", 24, 990, 2, (198, 206, 216))


def build():
    page = Page()
    masthead(page)
    hero(page)
    pw = (W - 48 - 32) // 3
    panel(page, 24, 456, pw, 252, "EUROPE", "EU FAILS ON UKRAINE LOAN",
          "45bn euro package unresolved; 24 of 27 back it. Talks resume Dec 17-18.", "eu")
    panel(page, 24 + pw + 16, 456, pw, 252, "SPAIN", "SPAIN VOTES SUNDAY",
          "Conservatives lead polls; Sanchez behind. Housing and migration dominate.", "spain")
    panel(page, 24 + 2 * (pw + 16), 456, pw, 252, "UNITED STATES", "STORMS CUT POWER",
          "Thanksgiving storms leave hundreds of thousands without power in the east.", "storm")
    panel(page, 24, 722, pw, 218, "UN / HUNGER", "16 HUNGER HOTSPOTS",
          "FAO and WFP warn food insecurity will worsen Dec to May; up from 13.", "hunger")
    panel(page, 24 + pw + 16, 722, pw, 218, "TAIWAN", "LOCAL VOTE TESTS LAI",
          "Local elections seen as a test for the Lai government.", "taiwan")
    panel(page, 24 + 2 * (pw + 16), 722, pw, 218, "NEW ZEALAND", "COALITION ONE SHORT",
          "Official results: governing bloc 65 seats, majority needs 66.", "nz")
    footer(page)
    return page


def main():
    out = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "entry.png")
    size = save(build(), path)
    print("wrote %s (%d bytes)" % (path, size))


if __name__ == "__main__":
    main()
