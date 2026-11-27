#!/usr/bin/env python3
"""Draw the Nor'easter entry: one 1024x1024 newspaper front page.

Sums up the world's news of Friday 27 November 2026 in a single image:
a Thanksgiving nor'easter battering the US East Coast leads; six more
stories sit below it as cards, and a ticker runs along the foot of the page.

Pure Pillow + stdlib. No network, no randomness, no clock reads, so two
runs over the same code produce byte-identical PNGs.
"""

import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

PAPER = (247, 242, 231)
INK = (24, 24, 24)
NAVY = (19, 38, 77)
NAVY_DARK = (12, 26, 54)
GOLD = (201, 162, 39)
GOLD_LIGHT = (232, 196, 90)
RED = (163, 22, 33)
CREAM = (248, 244, 233)
GREY_LINE = (185, 178, 160)
CARD_BG = (255, 255, 255)
SKY_TOP = (26, 34, 52)
SKY_BOT = (74, 92, 116)
STORM_DARK = (38, 46, 64)
STORM_MID = (88, 102, 122)
RAIN = (150, 170, 195)
CITY = (18, 24, 36)
CITY_LIT = (255, 205, 92)
STREET = (14, 16, 24)
BALLOON_RED = (178, 24, 32)
BALLOON_WHITE = (240, 238, 232)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    """Load a DejaVu font, falling back to Pillow's default bitmap font."""
    path = os.path.join(FONT_DIR, name)
    try:
        return ImageFont.truetype(path, size)
    except (OSError, IOError):
        return ImageFont.load_default()


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)  # noqa: E731
SERIF = lambda s: font("DejaVuSerif.ttf", s)  # noqa: E731
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)  # noqa: E731
SANS = lambda s: font("DejaVuSans.ttf", s)  # noqa: E731


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def centre(draw, y, text, fnt, fill, x0=0, x1=W):
    """Draw text centred between x0 and x1 at height y."""
    tw = draw.textlength(text, font=fnt)
    draw.text(((x0 + x1 - tw) / 2, y), text, font=fnt, fill=fill)


def balloon(img, cx, cy, rx, ry):
    """A big striped parade balloon, tilted by the wind.

    Stripes and sheen are drawn on a small layer, then the layer is
    pasted through an ellipse mask so nothing spills outside the
    balloon's outline.
    """
    layer = Image.new("RGB", (rx * 2, ry * 2), BALLOON_RED)
    ld = ImageDraw.Draw(layer)
    for i in range(5):
        x0 = int(rx * 2 * (0.12 + i * 0.19))
        ld.rectangle([x0, 0, x0 + 14, ry * 2], fill=BALLOON_WHITE)
    # Sheen on the balloon's upper-left.
    ld.ellipse([int(rx * 0.35), int(ry * 0.18), int(rx * 0.95),
                int(ry * 0.75)], fill=(198, 48, 56))
    mask = Image.new("L", (rx * 2, ry * 2), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([0, 0, rx * 2 - 1, ry * 2 - 1], fill=255)
    img.paste(layer, (cx - rx, cy - ry), mask)
    d = ImageDraw.Draw(img)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry],
              outline=(90, 10, 16), width=3)


def draw_icon(draw, kind, cx, cy, r, colour):
    """A small white pictogram inside a coloured circle."""
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=colour)
    w = (255, 255, 255)
    if kind == "drone":
        draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=w)
        for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            ex, ey = cx + dx * r * 0.62, cy + dy * r * 0.62
            draw.line([cx, cy, ex, ey], fill=w, width=3)
            draw.ellipse([ex - 5, ey - 5, ex + 5, ey + 5], outline=w, width=2)
    elif kind == "home":
        draw.polygon([(cx - r * 0.62, cy + 2), (cx, cy - r * 0.62),
                      (cx + r * 0.62, cy + 2)], fill=w)
        draw.rectangle([cx - r * 0.42, cy, cx + r * 0.42, cy + r * 0.55],
                       fill=w)
        draw.rectangle([cx - 4, cy + r * 0.12, cx + 4, cy + r * 0.55],
                       fill=colour)
    elif kind == "scales":
        draw.line([cx, cy - r * 0.6, cx, cy + r * 0.55], fill=w, width=3)
        draw.line([cx - r * 0.6, cy - r * 0.42, cx + r * 0.6, cy - r * 0.42],
                  fill=w, width=3)
        for s in (-1, 1):
            px = cx + s * r * 0.6
            draw.line([px, cy - r * 0.42, px, cy - r * 0.05], fill=w, width=2)
            draw.polygon([(px - 9, cy - r * 0.05), (px + 9, cy - r * 0.05),
                          (px, cy + r * 0.28)], outline=w, width=2)
        draw.rectangle([cx - r * 0.55, cy + r * 0.55, cx + r * 0.55,
                        cy + r * 0.68], fill=w)
    elif kind == "star":
        pts = []
        for i in range(10):
            ang = -math.pi / 2 + i * math.pi / 5
            rr = r * 0.62 if i % 2 == 0 else r * 0.26
            pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
        draw.polygon(pts, fill=w)
    elif kind == "bolt":
        draw.polygon([(cx + 4, cy - r * 0.62), (cx - r * 0.42, cy + 2),
                      (cx - 2, cy + 2), (cx - 6, cy + r * 0.62),
                      (cx + r * 0.42, cy - 2), (cx + 2, cy - 2)],
                     fill=w)
    elif kind == "chart":
        draw.line([cx - r * 0.55, cy + r * 0.5, cx - r * 0.55, cy - r * 0.55],
                  fill=w, width=3)
        draw.line([cx - r * 0.55, cy + r * 0.5, cx + r * 0.6, cy + r * 0.5],
                  fill=w, width=3)
        draw.line([cx - r * 0.45, cy - r * 0.3, cx - r * 0.05, cy - r * 0.05,
                   cx + r * 0.25, cy - r * 0.2, cx + r * 0.55, cy + r * 0.35],
                  fill=w, width=3)
        draw.polygon([(cx + r * 0.55, cy + r * 0.35),
                      (cx + r * 0.28, cy + r * 0.28),
                      (cx + r * 0.52, cy + r * 0.08)], fill=w)
    elif kind == "shield":
        draw.polygon([(cx, cy - r * 0.62), (cx + r * 0.58, cy - r * 0.34),
                      (cx + r * 0.58, cy + r * 0.1), (cx, cy + r * 0.62),
                      (cx - r * 0.58, cy + r * 0.1),
                      (cx - r * 0.58, cy - r * 0.34)], fill=w)
        draw.line([cx - r * 0.28, cy, cx - r * 0.05, cy + r * 0.22,
                   cx + r * 0.32, cy - r * 0.26], fill=colour, width=3)


def draw_page():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- Masthead -------------------------------------------------------
    d.rectangle([0, 0, W, 104], fill=NAVY)
    d.rectangle([0, 100, W, 104], fill=GOLD)
    centre(d, 10, "THE WORLD TODAY", SERIF_B(52), CREAM)
    centre(d, 70, "FRIDAY  ·  27 NOVEMBER 2026", SANS_B(19), GOLD_LIGHT)

    # ---- Breaking strip --------------------------------------------------
    d.rectangle([0, 104, W, 134], fill=RED)
    centre(d, 110, "NOR'EASTER BATTERS US EAST COAST — ~1M WITHOUT POWER, "
                   "PARADE POSTPONED",
           SANS_B(19), (255, 255, 255))

    # ---- Lead illustration: nor'easter over a city street ---------------
    px0, py0, px1, py1 = 24, 142, 1000, 452
    for i in range(py1 - py0):
        t = i / (py1 - py0)
        r = int(SKY_TOP[0] + (SKY_BOT[0] - SKY_TOP[0]) * t)
        g = int(SKY_TOP[1] + (SKY_BOT[1] - SKY_TOP[1]) * t)
        b = int(SKY_TOP[2] + (SKY_BOT[2] - SKY_TOP[2]) * t)
        d.line([px0, py0 + i, px1, py0 + i], fill=(r, g, b))
    # Storm clouds.
    for cx, cy, rx, ry, col in (
            (180, 190, 150, 34, STORM_DARK), (480, 172, 180, 30, STORM_DARK),
            (800, 196, 150, 32, STORM_DARK), (330, 210, 120, 26, STORM_MID),
            (640, 216, 130, 26, STORM_MID)):
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=col)
    # Driving rain: short diagonal streaks, all kept inside the panel.
    for i in range(90):
        sx = px0 + 20 + (i * 137) % (px1 - px0 - 40)
        sy = py0 + 6 + (i * 61) % 240
        d.line([sx, sy, sx - 14, sy + 34], fill=RAIN, width=2)
    # City skyline silhouettes with a few lit windows.
    buildings = [(24, 330, 90, 410), (114, 300, 70, 410), (184, 340, 96, 410),
                 (280, 310, 64, 410), (344, 352, 110, 410), (454, 296, 76, 410),
                 (530, 344, 92, 410), (622, 308, 66, 410), (688, 348, 84, 410),
                 (772, 318, 70, 410), (842, 350, 80, 410), (922, 322, 78, 410)]
    for bx, by, bw, bb in buildings:
        d.rectangle([bx, by, bx + bw, bb], fill=CITY)
        for k in range(6):
            wx = bx + 8 + (k * 29) % (bw - 16)
            wy = by + 12 + (k * 37) % 60
            if (k * 7 + bx) % 3 == 0:
                d.rectangle([wx, wy, wx + 7, wy + 9], fill=CITY_LIT)
    # Wind-bent tree on the left.
    d.line([70, 410, 78, 372, 92, 344, 112, 322], fill=(30, 44, 30), width=7)
    d.ellipse([96, 296, 168, 332], fill=(34, 52, 36))
    d.ellipse([122, 282, 186, 316], fill=(42, 62, 42))
    # Power pole with a sagging wire and a spark.
    d.line([560, 300, 560, 410], fill=(24, 26, 32), width=6)
    d.line([530, 312, 590, 312], fill=(24, 26, 32), width=5)
    for i in range(9):
        t = i / 8
        x = 530 + t * 60
        y = 312 + 26 * 4 * t * (1 - t)
        d.line([x, y, x + 8, y + 3], fill=(24, 26, 32), width=2)
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        d.line([560, 330, 560 + 14 * math.cos(a), 330 + 14 * math.sin(a)],
               fill=(255, 220, 80), width=3)
    d.ellipse([554, 324, 566, 336], fill=(255, 240, 150))
    # The parade balloon, blown sideways, ropes down to its handlers.
    balloon(img, 800, 252, 108, 82)
    for rx in (-60, 0, 60):
        d.line([800 + rx, 330, 800 + rx * 0.7, 396], fill=(220, 220, 220),
               width=2)
    # Street and puddles.
    d.rectangle([px0, 410, px1, py1], fill=STREET)
    for cx, cy, rx in ((180, 428, 70), (420, 436, 90), (700, 430, 80),
                       (920, 438, 60)):
        d.ellipse([cx - rx, cy - 6, cx + rx, cy + 6], fill=(52, 66, 88))
    # Three handlers holding the ropes.
    for hx in (758, 800, 842):
        d.ellipse([hx - 6, 384, hx + 6, 396], fill=(10, 10, 14))
        d.polygon([(hx - 8, 396), (hx + 8, 396), (hx + 5, 412),
                   (hx - 5, 412)], fill=(10, 10, 14))
    # Caption bar on the picture.
    d.rectangle([px0, py1 - 26, px1, py1], fill=(0, 0, 0))
    d.text((px0 + 12, py1 - 22),
           "New York — wind and rain lash the city as the Macy's parade "
           "is put off to Saturday.",
           font=SANS(14), fill=(235, 235, 235))

    # ---- Lead headline + standfirst --------------------------------------
    d.text((24, 464), "Storm steals Thanksgiving:",
           font=SERIF_B(31), fill=INK)
    d.text((24, 500), "1m in the dark; parade put off",
           font=SERIF_B(31), fill=INK)
    lead = ("A Thanksgiving nor'easter lashed the US East Coast with gusts "
            "to 70mph, cutting power to about a million homes. The Macy's "
            "parade — in its 100th year — was postponed to Saturday, the "
            "first delay in its history. Over 400 flights were cancelled.")
    y = 544
    for line in wrap(d, lead, SANS(16), 976):
        d.text((24, y), line, font=SANS(16), fill=(40, 40, 40))
        y += 22
    d.line([24, 614, 1000, 614], fill=GREY_LINE, width=2)

    # ---- Six news cards ---------------------------------------------------
    cards = [
        ("GAZA", "Israeli strikes kill 9 in Gaza",
         "Overnight strikes kill nine, including a Hamas deputy minister, "
         "despite the year-old ceasefire.",
         "star", (140, 30, 30)),
        ("HONG KONG", "Tai Po mourns 168, one year on",
         "Flowers and prayers mark a year since the fire; no official "
         "ceremony as new aid is announced.",
         "home", (24, 60, 110)),
        ("EGYPT", "Cairo tanker blast: 31 dead",
         "A fuel tanker overturned on the Ring Road; 31 killed, 21 hurt. "
         "The driver is held.",
         "bolt", (176, 90, 10)),
        ("NORTH KOREA", "Pyongyang halts arms to Moscow",
         "Kim suspends missile and shell shipments to Russia after a spat "
         "over Seoul, Kyiv intel says.",
         "drone", (60, 60, 70)),
        ("TRUMP", "Trump tells Putin: pull back",
         "Trump says he pressed Putin in China to end military aggression "
         "across Europe, seeking a quick deal.",
         "scales", (24, 90, 140)),
        ("UK", "UK writes to 100,000 reservists",
         "Ex-soldiers asked to prepare for a possible call-up, the first "
         "such letters since the Cold War.",
         "shield", (20, 100, 60)),
    ]
    cw, ch, gx, gy = 476, 100, 24, 10
    for i, (kicker, head, body, icon, colour) in enumerate(cards):
        cx = 24 + (i % 2) * (cw + gx)
        cy = 626 + (i // 2) * (ch + gy)
        d.rectangle([cx, cy, cx + cw, cy + ch], fill=CARD_BG,
                    outline=GREY_LINE, width=1)
        d.rectangle([cx, cy, cx + 6, cy + ch], fill=colour)
        draw_icon(d, icon, cx + 40, cy + 26, 21, colour)
        d.text((cx + 70, cy + 9), kicker, font=SANS_B(12), fill=colour)
        hy = cy + 27
        for line in wrap(d, head, SANS_B(17), cw - 84)[:1]:
            d.text((cx + 70, hy), line, font=SANS_B(17), fill=INK)
            hy += 21
        by = cy + 50
        for line in wrap(d, body, SANS(13), cw - 84)[:2]:
            d.text((cx + 70, by), line, font=SANS(13), fill=(60, 60, 60))
            by += 17

    # ---- Ticker -----------------------------------------------------------
    d.rectangle([0, 944, W, H], fill=NAVY_DARK)
    d.rectangle([0, 944, W, 948], fill=GOLD)
    centre(d, 962, "Pope Leo votes by mail  ·  $622m F-16 sale to Ukraine  ·  "
                   "NZ election final",
           SANS_B(19), (255, 255, 255))

    return img


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    img = draw_page()
    parent = os.path.dirname(os.path.abspath(out))
    if parent:
        os.makedirs(parent, exist_ok=True)
    img.save(out, format="PNG")
    print(f"wrote {out} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
