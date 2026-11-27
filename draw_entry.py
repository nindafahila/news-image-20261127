#!/usr/bin/env python3
"""Draw the 27 November 2026 news-image entry: a one-page newspaper,
"THE WORLD TODAY", rendered at 1024x1024 with Pillow + stdlib only.

Deterministic: no network, no clock, no randomness. Every coordinate and
every string is fixed in this file, so two runs produce identical bytes.
The program writes entry.png into $MAKEFUN_OUTPUT_DIR (default: ".").
"""
import os

from PIL import Image, ImageDraw, ImageFont

FONT_DIR = "/usr/share/fonts/truetype/dejavu"

W, H = 1024, 1024
PAPER = (246, 241, 229)
INK = (26, 26, 26)
RED = (168, 50, 38)
NAVY = (31, 46, 66)
SKY_TOP = (58, 78, 98)
SKY_BOT = (112, 130, 148)
CREAM = (250, 244, 224)
GOLD = (212, 172, 66)

MARGIN = 36


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_MAST = font("DejaVuSerif-Bold.ttf", 58)
F_DATE = font("DejaVuSans-Bold.ttf", 17)
F_KICK = font("DejaVuSans-Bold.ttf", 20)
F_HEAD = font("DejaVuSerif-Bold.ttf", 48)
F_DECK = font("DejaVuSerif.ttf", 20)
F_CAP = font("DejaVuSerif.ttf", 16)
F_CKICK = font("DejaVuSans-Bold.ttf", 15)
F_CHEAD = font("DejaVuSerif-Bold.ttf", 19)
F_CBODY = font("DejaVuSans.ttf", 14)
F_TICK = font("DejaVuSans-Bold.ttf", 16)
F_FOOT = font("DejaVuSans.ttf", 13)


def wrap(text, fnt, max_w):
    """Greedy word wrap returning a list of lines fitting max_w pixels."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for word in words[1:]:
            trial = cur + " " + word
            if fnt.getlength(trial) <= max_w:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
    return lines


def draw_wrapped(d, text, fnt, x, y, max_w, fill, spacing=4):
    """Draw wrapped text, return the y just below the last line."""
    for line in wrap(text, fnt, max_w):
        d.text((x, y), line, font=fnt, fill=fill)
        y += fnt.size + spacing
    return y


def centre(d, text, fnt, cx, y, fill):
    d.text((cx - fnt.getlength(text) / 2, y), text, font=fnt, fill=fill)
    return y + fnt.size


def rule(d, x0, x1, y, fill=INK, width=2):
    d.line([(x0, y), (x1, y)], fill=fill, width=width)


def draw_balloon():
    """A parade balloon: cream envelope, red vertical stripes, tilted,
    with ropes to handlers below. Returns an RGBA image."""
    bw, bh = 200, 140
    layer = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    mask = Image.new("L", (bw, bh), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([6, 6, bw - 6, bh - 6], fill=255)
    stripes = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stripes)
    sd.rectangle([0, 0, bw, bh], fill=CREAM + (255,))
    for i, x0 in enumerate(range(0, bw, 34)):
        if i % 2 == 0:
            sd.rectangle([x0, 0, x0 + 17, bh], fill=(178, 58, 44, 255))
    stripes.putalpha(mask)
    layer.alpha_composite(stripes)
    # basket lines under the balloon
    ld.line([(46, bh - 4), (40, bh + 18)], fill=INK + (255,), width=3)
    ld.line([(bw - 46, bh - 4), (bw - 40, bh + 18)], fill=INK + (255,), width=3)
    ld.line([(bw // 2, bh - 3), (bw // 2, bh + 18)], fill=INK + (255,), width=3)
    return layer.rotate(-14, expand=True, resample=Image.BICUBIC)


def draw_storm(img, d, x, y, w, h):
    """Thanksgiving nor'easter over a Manhattan-style skyline."""
    # sky gradient bands
    bands = 20
    for i in range(bands):
        t = i / max(bands - 1, 1)
        col = tuple(int(SKY_TOP[c] + (SKY_BOT[c] - SKY_TOP[c]) * t) for c in range(3))
        y0 = y + int(h * 0.55 * i / bands)
        y1 = y + int(h * 0.55 * (i + 1) / bands)
        d.rectangle([x, y0, x + w, y1], fill=col)
    # scattered storm clouds (small, separate, lighter than the sky top)
    for cx, cy, rx, ry in [
        (x + 120, y + 16, 90, 22), (x + 330, y + 10, 110, 24),
        (x + 560, y + 18, 95, 22), (x + 780, y + 12, 100, 24),
        (x + 220, y + 44, 90, 20), (x + 660, y + 46, 95, 20),
    ]:
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(52, 68, 86))
    # rain streaks (fixed pattern, no randomness)
    for i in range(56):
        rx = x + (i * 149) % w
        ry = y + (i * 47) % int(h * 0.55)
        d.line([(rx, ry), (rx - 6, ry + 14)], fill=(178, 194, 210), width=2)
    # skyline silhouette
    base_y = y + int(h * 0.86)
    towers = [
        (0, 150, 92), (70, 120, 130), (150, 190, 70), (230, 150, 110),
        (320, 200, 78), (410, 140, 120), (500, 185, 84), (600, 155, 104),
        (690, 205, 72), (780, 145, 116), (870, 190, 80), (940, 130, 60),
    ]
    for tx, tw, th in towers:
        d.rectangle([x + tx, base_y - th, x + tx + tw, base_y], fill=(24, 36, 50))
        for wy in range(base_y - th + 12, base_y - 8, 22):
            for wx in range(x + tx + 10, x + tx + tw - 8, 20):
                if (wx + wy) % 3 == 0:
                    d.rectangle([wx, wy, wx + 6, wy + 8], fill=GOLD)
    # bent tree on the left, leaning in the wind
    tx = x + 36
    d.line([(tx, base_y), (tx + 22, base_y - 62)], fill=(24, 46, 26), width=7)
    d.line([(tx + 22, base_y - 62), (tx + 44, base_y - 86)], fill=(24, 46, 26), width=5)
    d.ellipse([tx + 8, base_y - 118, tx + 88, base_y - 66], fill=(44, 88, 50))
    d.ellipse([tx + 40, base_y - 104, tx + 112, base_y - 58], fill=(36, 76, 42))
    # power pole on the left with a sagging wire and a spark
    px = x + 150
    d.line([(px, base_y - 104), (px, base_y)], fill=(52, 44, 36), width=6)
    d.line([(px - 30, base_y - 94), (px + 30, base_y - 94)], fill=(52, 44, 36), width=5)
    d.line([(px - 30, base_y - 94), (px - 110, base_y - 68)], fill=(96, 96, 96), width=2)
    d.line([(px + 30, base_y - 94), (px + 110, base_y - 70)], fill=(96, 96, 96), width=2)
    sx, sy = px + 30, base_y - 94
    for dx, dy in [(0, -9), (0, 9), (-9, 0), (9, 0), (-6, -6), (6, 6), (-6, 6), (6, -6)]:
        d.line([(sx, sy), (sx + dx, sy + dy)], fill=(255, 214, 90), width=3)
    # flood water at the bottom
    d.rectangle([x, base_y, x + w, y + h], fill=(36, 58, 78))
    for i in range(9):
        wx = x + 40 + i * 100
        d.line([(wx, y + h - 12 - (i % 3) * 7), (wx + 52, y + h - 12 - (i % 3) * 7)],
               fill=(140, 168, 190), width=2)
    # the balloon, top right, ropes held by tiny handlers
    balloon = draw_balloon()
    bx, by = x + w - 250, y + 2
    img.paste(balloon, (bx, by), balloon)
    for hx in (bx + 40, bx + 105, bx + 170):
        d.ellipse([hx - 6, base_y - 34, hx + 6, base_y - 22], fill=INK)
        d.line([(hx, base_y - 22), (hx, base_y)], fill=INK, width=5)
        d.line([(hx, base_y - 22), (hx - 2, by + 140)], fill=INK, width=1)


CARDS = [
    ("GAZA", "Strikes kill nine despite truce",
     "Israeli strikes killed nine people in Gaza, including a Hamas deputy "
     "minister, as the year-old ceasefire strained. A drone strike also "
     "killed three in Gaza City."),
    ("HONG KONG", "Tai Po fire, one year on",
     "Hong Kong marked a year since the Tai Po tower fire that killed 168 "
     "people, after a renovation turned into an inferno. Families gathered "
     "to remember the dead."),
    ("CAIRO", "Tanker fire kills 31",
     "A fuel tanker overturned and burst into flames on a crowded Cairo "
     "highway, killing at least 31 people. Prosecutors arrested a man "
     "accused of causing the blaze."),
    ("PYONGYANG", "Kim halts aid to Moscow",
     "North Korea has suspended military aid shipments to Russia, Ukrainian "
     "intelligence said, as Kim Jong Un toured nuclear sites and urged more "
     "tactical weapons."),
    ("WASHINGTON", "Trump tells Putin: pull back",
     "President Trump said he asked Vladimir Putin to pull back military "
     "pressure across Europe, as Russian drones killed three people in "
     "Ukraine."),
    ("LONDON", "Bomb scare at navy base",
     "Police responded to a suspected bomb threat at the Royal Navy station "
     "in Portsmouth, while EU leaders pushed for a budget deal before the "
     "year's end."),
]

TICKER = ("POPE LEO VOTES BY MAIL  \u2022  SPACEX CLEARED FOR 1M SATELLITES  "
          "\u2022  NZ: LABOUR 29.88%")


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # --- masthead ---
    y = 24
    y = centre(d, "THE WORLD TODAY", F_MAST, W // 2, y, INK)
    y += 8
    rule(d, MARGIN, W - MARGIN, y, width=3)
    y += 6
    d.text((MARGIN, y), "FRIDAY, 27 NOVEMBER 2026", font=F_DATE, fill=INK)
    right = "ONE IMAGE  \u2022  ALL THE NEWS"
    d.text((W - MARGIN - F_DATE.getlength(right), y), right, font=F_DATE, fill=INK)
    y += F_DATE.size + 6
    rule(d, MARGIN, W - MARGIN, y, width=1)
    rule(d, MARGIN, W - MARGIN, y + 4, width=1)

    # --- lead story ---
    y += 12
    d.text((MARGIN, y), "THANKSGIVING STORM  \u2014  U.S. EAST COAST", font=F_KICK, fill=RED)
    y += F_KICK.size + 6
    y = draw_wrapped(d, "STORM STOPS\nTHE PARADE", F_HEAD, MARGIN, y,
                     W - 2 * MARGIN, INK, spacing=2)
    y += 4
    y = draw_wrapped(
        d,
        "A powerful nor'easter battered the U.S. East Coast on Thanksgiving, "
        "knocking out power to nearly a million homes and cancelling more "
        "than 400 flights \u2014 and forcing New York to postpone the 100th "
        "Macy's parade for the first time ever.",
        F_DECK, MARGIN, y, W - 2 * MARGIN, (58, 58, 58), spacing=3)
    y += 6
    ill_h = 210
    d.rectangle([MARGIN - 2, y - 2, W - MARGIN + 2, y + ill_h + 2],
                outline=INK, width=2)
    draw_storm(img, d, MARGIN, y, W - 2 * MARGIN, ill_h)
    y += ill_h + 8
    y = draw_wrapped(
        d,
        "A parade balloon strains against the wind above a rain-soaked "
        "Manhattan skyline on Thanksgiving Day, as floodwater covers the "
        "streets below.",
        F_CAP, MARGIN, y, W - 2 * MARGIN, (74, 74, 74), spacing=2)
    y += 6
    rule(d, MARGIN, W - MARGIN, y, width=2)

    # --- six story cards, 3 columns x 2 rows ---
    y += 10
    col_w = (W - 2 * MARGIN - 2 * 18) // 3
    row_h = 145
    for idx, (kick, head, body) in enumerate(CARDS):
        col = idx % 3
        row = idx // 3
        cx = MARGIN + col * (col_w + 18)
        cy = y + row * (row_h + 10)
        d.text((cx, cy), kick, font=F_CKICK, fill=RED)
        cy += F_CKICK.size + 5
        cy = draw_wrapped(d, head, F_CHEAD, cx, cy, col_w, INK, spacing=1)
        cy += 3
        draw_wrapped(d, body, F_CBODY, cx, cy, col_w, (52, 52, 52), spacing=2)
        if col < 2:
            d.line([(cx + col_w + 9, y + row * (row_h + 10)),
                    (cx + col_w + 9, y + row * (row_h + 10) + row_h - 6)],
                   fill=(190, 182, 164), width=1)
    y += 2 * row_h + 10

    # --- ticker band ---
    band_h = 42
    d.rectangle([MARGIN, y, W - MARGIN, y + band_h], fill=NAVY)
    tick_w = F_TICK.getlength(TICKER)
    d.text((W // 2 - tick_w / 2, y + (band_h - F_TICK.size) // 2 - 2),
           TICKER, font=F_TICK, fill=(240, 236, 224))
    y += band_h + 8

    # --- footer ---
    rule(d, MARGIN, W - MARGIN, y, fill=(150, 142, 126), width=1)
    y += 6
    centre(d, "THE WORLD TODAY  \u2014  FRIDAY 27 NOVEMBER 2026  \u2014  ALL THE NEWS IN ONE IMAGE",
           F_FOOT, W // 2, y, (110, 104, 90))

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", ".")
    os.makedirs(out_dir, exist_ok=True)
    img.save(os.path.join(out_dir, "entry.png"))
    print("wrote entry.png (1024x1024)")


if __name__ == "__main__":
    main()
