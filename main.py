#!/usr/bin/env python3
"""The Sunday Ledger - Today's News in One Image, Sunday 6 December 2026.

Pure-stdlib newspaper front page. Writes one PNG to $MAKEFUN_OUTPUT_DIR/entry.png
(default /output). No network, no Pillow.
"""
import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (245, 240, 220)
INK = (20, 20, 24)
NAVY = (27, 42, 74)
RED = (178, 34, 34)
GREY = (90, 88, 80)
LIGHT = (255, 255, 255)
SKY = (168, 205, 230)
SUN = (240, 190, 60)
DARK = (40, 48, 66)
ORANGE = (230, 110, 30)
GREEN = (46, 125, 70)

# 5x7 bitmap font, uppercase + digits + punctuation. Each glyph: 7 rows of 5 bits.
FONT = {
    'A': (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'B': (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    'C': (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    'D': (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    'E': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    'F': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    'G': (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    'H': (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'I': (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    'J': (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    'K': (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    'L': (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    'M': (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    'N': (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    'O': (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'P': (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    'Q': (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    'R': (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    'S': (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    'T': (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    'U': (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'V': (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    'W': (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    'X': (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    'Y': (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    'Z': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    '0': (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    '1': (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    '2': (0x0E, 0x11, 0x01, 0x02, 0x04, 0x08, 0x1F),
    '3': (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    '4': (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    '5': (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    '6': (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    '7': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    '8': (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    '9': (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    ' ': (0, 0, 0, 0, 0, 0, 0),
    '.': (0, 0, 0, 0, 0, 0x0C, 0x0C),
    ',': (0, 0, 0, 0, 0x0C, 0x04, 0x08),
    ':': (0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0),
    ';': (0, 0x0C, 0x0C, 0, 0x0C, 0x04, 0x08),
    "'": (0x04, 0x04, 0x08, 0, 0, 0, 0),
    '-': (0, 0, 0, 0x1F, 0, 0, 0),
    '/': (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10),
    '(': (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ')': (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    '&': (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    '%': (0x19, 0x19, 0x02, 0x04, 0x08, 0x13, 0x13),
    '$': (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    '?': (0x0E, 0x11, 0x01, 0x02, 0x04, 0, 0x04),
    '!': (0x04, 0x04, 0x04, 0x04, 0x04, 0, 0x04),
    '"': (0x0A, 0x0A, 0x0A, 0, 0, 0, 0),
    '+': (0, 0x04, 0x04, 0x1F, 0x04, 0x04, 0),
    '=': (0, 0, 0x1F, 0, 0x1F, 0, 0),
    '*': (0, 0x04, 0x15, 0x0E, 0x15, 0x04, 0),
    '#': (0x0A, 0x0A, 0x1F, 0x0A, 0x1F, 0x0A, 0x0A),
    '<': (0x02, 0x04, 0x08, 0x10, 0x08, 0x04, 0x02),
    '>': (0x08, 0x04, 0x02, 0x01, 0x02, 0x04, 0x08),
}


def canvas():
    return bytearray(PAPER[0] for _ in range(W * H * 3)) if False else \
        bytearray([c for _ in range(W * H) for c in PAPER])


def rect(px, x, y, w, h, color):
    for yy in range(max(0, y), min(H, y + h)):
        base = (yy * W + max(0, x)) * 3
        for xx in range(max(0, x), min(W, x + w)):
            i = (yy * W + xx) * 3
            px[i], px[i + 1], px[i + 2] = color


def circle(px, cx, cy, r, color):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if 0 <= xx < W and 0 <= yy < H and (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                i = (yy * W + xx) * 3
                px[i], px[i + 1], px[i + 2] = color


def line(px, x0, y0, x1, y1, color, thick=1):
    dx = x1 - x0
    dy = y1 - y0
    steps = max(abs(dx), abs(dy), 1)
    for s in range(steps + 1):
        x = x0 + dx * s // steps
        y = y0 + dy * s // steps
        for ty in range(thick):
            for tx in range(thick):
                xx, yy = x + tx, y + ty
                if 0 <= xx < W and 0 <= yy < H:
                    i = (yy * W + xx) * 3
                    px[i], px[i + 1], px[i + 2] = color


def draw_char(px, x, y, ch, scale, color):
    glyph = FONT.get(ch.upper(), FONT[' '])
    for row in range(7):
        bits = glyph[row]
        for col in range(5):
            if bits >> (4 - col) & 1:
                rect(px, x + col * scale, y + row * scale, scale, scale, color)


def text_w(text, scale):
    return len(text) * 6 * scale - scale


def draw_text(px, x, y, text, scale, color):
    cx = x
    for ch in text:
        draw_char(px, cx, y, ch, scale, color)
        cx += 6 * scale
    return cx


def draw_centered(px, cx, y, text, scale, color):
    draw_text(px, cx - text_w(text, scale) // 2, y, text, scale, color)


def wrap(text, width_chars):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) <= width_chars:
            cur = (cur + " " + w) if cur else w
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_para(px, x, y, text, scale, width_chars, color, leading=None):
    lh = leading or (7 * scale + 6)
    yy = y
    for ln in wrap(text, width_chars):
        draw_text(px, x, yy, ln, scale, color)
        yy += lh
    return yy


def draw_card(px, x, y, w, h, tag, tag_color, headline_lines, body, source):
    rect(px, x, y, w, h, LIGHT)
    rect(px, x, y, w, 4, tag_color)
    rect(px, x, y + h - 1, w, 2, INK)
    draw_text(px, x + 16, y + 14, tag, 2, tag_color)
    yy = y + 44
    for hl in headline_lines:
        draw_text(px, x + 16, yy, hl, 3, INK)
        yy += 7 * 3 + 8
    yy += 4
    yy = draw_para(px, x + 16, yy, body, 2, (w - 32) // 12, INK)
    draw_text(px, x + 16, yy + 12, source, 2, GREY)


def lead_scene(px, x, y, w, h):
    # Sky, sun, Texas base silhouette at dusk.
    rect(px, x, y, w, h, SKY)
    circle(px, x + w - 90, y + 55, 34, SUN)
    rect(px, x, y + h - 70, w, 70, (120, 110, 90))
    # buildings
    rect(px, x + 30, y + h - 150, 70, 80, DARK)
    rect(px, x + 120, y + h - 130, 55, 60, DARK)
    rect(px, x + 195, y + h - 170, 80, 100, DARK)
    rect(px, x + 300, y + h - 120, 60, 50, DARK)
    rect(px, x + 380, y + h - 155, 90, 85, DARK)
    rect(px, x + 490, y + h - 125, 60, 55, DARK)
    # flag pole + flag
    line(px, x + 545, y + 20, x + 545, y + h - 70, INK, 3)
    rect(px, x + 545, y + 22, 52, 30, RED)
    rect(px, x + 545, y + 22, 52, 10, LIGHT)
    rect(px, x + 545, y + 42, 52, 10, LIGHT)
    # windows
    for bx, bw in ((30, 70), (120, 55), (195, 80), (300, 60), (380, 90), (490, 60)):
        for wy in range(y + h - 140, y + h - 80, 18):
            for wx in range(x + bx + 8, x + bx + bw - 8, 16):
                rect(px, wx, wy, 6, 8, (255, 220, 120))


def main():
    px = canvas()
    # outer frame
    rect(px, 0, 0, W, 6, INK)
    rect(px, 0, H - 6, W, 6, INK)
    rect(px, 0, 0, 6, H, INK)
    rect(px, W - 6, 0, 6, H, INK)

    # masthead
    rect(px, 0, 6, W, 118, NAVY)
    draw_centered(px, W // 2, 24, "THE SUNDAY LEDGER", 7, LIGHT)
    draw_centered(px, W // 2, 92, "THE WORLD TODAY  -  SUNDAY 6 DECEMBER 2026", 2, (200, 210, 230))

    # ---- lead story, left column ----
    lx, lw = 40, 580
    draw_text(px, lx, 146, "LEAD STORY  -  FORT HOOD, TEXAS", 2, RED)
    yy = 176
    for hl in ("FIRING SQUAD", "EXECUTES FORT", "HOOD SHOOTER"):
        draw_text(px, lx, yy, hl, 5, INK)
        yy += 7 * 5 + 10
    lead_scene(px, lx, yy + 6, lw, 250)
    yy = yy + 6 + 250 + 22
    yy = draw_para(
        px, lx, yy,
        "Nidal Hasan, the former Army major who killed 13 people at Fort Hood "
        "in 2009, was executed by a military firing squad on Sunday. The US "
        "Army said it was the first military execution since 1961. Hasan, 56, "
        "was pronounced dead at 1:17 p.m. local time after the Supreme Court "
        "turned down his final plea.",
        2, 48, INK)
    yy += 10
    yy = draw_para(
        px, lx, yy,
        "Hasan opened fire on fellow soldiers at the Texas base in November "
        "2009, killing 13 and wounding more than 30. He called the attack "
        "retaliation for US wars in the Muslim world.",
        2, 48, INK)
    draw_text(px, lx, yy + 14, "SOURCE: REUTERS / AP  -  6 DECEMBER 2026", 2, GREY)

    # ---- right column: three cards ----
    rx, rw = 652, 332
    draw_card(
        px, rx, 140, rw, 264, "PAKISTAN  -  6 DEC 2026", RED,
        ("GUNMEN STORM", "PAKISTAN MINE", "HOSTAGES TAKEN"),
        "Militants attacked Barrick's Reko Diq mine in Balochistan. At least "
        "five killed, dozens taken hostage.",
        "SOURCE: REUTERS")
    draw_card(
        px, rx, 412, rw, 264, "CHINA  -  SATURDAY UPDATE", ORANGE,
        ("FUJIAN TUNNEL", "FIRE TOLL", "REACHES 26"),
        "The death toll in the Jikeng tunnel truck fire rose to 26, state "
        "media said. Inquiry now under state control.",
        "SOURCE: CCTV - 5 DEC 2026")
    draw_card(
        px, rx, 684, rw, 264, "SPACE  -  SATURDAY", NAVY,
        ("US ADMIRAL WARNS", "ON CHINA SPACE", "WEAPON TEST"),
        "Adm. Samuel Paparo said China's orbital weapon test lifts the veil "
        "on space warfare.",
        "REUTERS - 5 DEC 2026")

    # footer
    draw_centered(px, W // 2, 962,
                  "SOURCES: REUTERS, ASSOCIATED PRESS, CCTV  -  EVERY STORY DATED ON THE PAGE",
                  2, GREY)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png_bytes(px))
    os.chmod(path, 0o644)


def png_bytes(px):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += px[y * W * 3:(y + 1) * W * 3]
    comp = zlib.compress(bytes(raw), 6)

    def chunk(typ, data):
        c = struct.pack(">I", len(data)) + typ + data
        return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


if __name__ == "__main__":
    main()
