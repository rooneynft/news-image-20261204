#!/usr/bin/env python3
"""Render the news-image-20261204 entry: one illustrated front page summing
up Friday 4 December 2026 world news. Pure Pillow, deterministic output.

Run:  python3 render.py   ->   writes entry.png (1024x1024, < 1 MiB).

Layout: masthead, numbers bar, three lead stories with drawn scenes and
source badges, ten scene tiles in two rows of five with source badges,
eight region columns with one-line stories, a world map with pins beside
a day timeline, a date-check strip and a sources line. 38 stories across
8 regions, 13 drawn scenes. Every date on the page was checked against
reporting of 4 Dec 2026; the four items first reported on an earlier day
carry their own dates on the page (Epstein bill + Boko Haram attack:
2 Dec; IRIS-T + Gaza storm: 3 Dec), and the Hormuz mine claim is
labelled as an unverified claim.

Fixes vs the 20261203 trial: (a) region columns are balanced by item
count and the timeline is drawn from the measured end of the taller
column, so no column can run into the timeline; (b) tile captions are
kept short enough to fit two lines inside the taller tiles.
"""

import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (250, 247, 240)
INK = (24, 24, 24)
MUTED = (96, 90, 82)
RED = (158, 28, 28)
CARD = (255, 253, 248)
HAIR = (196, 189, 175)
NAVY = (28, 52, 88)
GOLD = (176, 128, 32)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_MAST = font("DejaVuSerif-Bold.ttf", 46)
F_KICK = font("DejaVuSans-Bold.ttf", 12)
F_SUB = font("DejaVuSerif.ttf", 17)
F_HEAD = font("DejaVuSerif-Bold.ttf", 23)
F_BODY = font("DejaVuSans.ttf", 13)
F_TILE = font("DejaVuSans-Bold.ttf", 11)
F_TILE2 = font("DejaVuSans.ttf", 11)
F_REG = font("DejaVuSans-Bold.ttf", 13)
F_ITEM = font("DejaVuSans.ttf", 12)
F_TIME = font("DejaVuSans-Bold.ttf", 11)
F_FOOT = font("DejaVuSans.ttf", 10)
F_NUM = font("DejaVuSerif-Bold.ttf", 24)
F_NUMLBL = font("DejaVuSans.ttf", 10)
F_BADGE = font("DejaVuSans-Bold.ttf", 9)
F_MAPLBL = font("DejaVuSans-Bold.ttf", 10)

GREEN = (36, 110, 60)
BLUE = (28, 80, 140)
AMBER = (150, 100, 10)
PURPLE = (110, 60, 140)

REGION_COLORS = [
    (28, 52, 88), (120, 30, 30), (36, 82, 46), (112, 66, 18),
    (74, 44, 96), (14, 90, 96), (120, 40, 70), (70, 70, 70),
]


def wrap(draw, text, fnt, width):
    """Greedy word wrap to a pixel width; returns list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, lines, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


# ------------------------------------------------------------------ scenes
# Each draws a small flat illustration inside (x, y, w, h). All drawing
# stays inside the box.

def scene_kyiv(d, x, y, w, h):
    # Dusk skyline, flags at half-mast, candles for the Day of Mourning.
    d.rectangle([x, y, x + w, y + h], fill=(52, 68, 92))
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(30, 38, 52))
    for bx, bw, bh in [(8, 34, 52), (48, 26, 70), (80, 40, 44), (126, 30, 62),
                       (162, 36, 48), (204, 28, 66), (238, 34, 40),
                       (278, 30, 56)]:
        d.rectangle([x + bx, y + h - 26 - bh, x + bx + bw, y + h - 26],
                    fill=(18, 24, 36))
        for wy in range(y + h - 26 - bh + 8, y + h - 30, 14):
            d.rectangle([x + bx + 6, wy, x + bx + 12, wy + 6],
                        fill=(240, 200, 90))
    # flag at half-mast
    d.line([x + 150, y + 10, x + 150, y + 46], fill=(220, 220, 220), width=2)
    d.rectangle([x + 150, y + 16, x + 172, y + 28], fill=(70, 130, 200))
    d.rectangle([x + 150, y + 22, x + 172, y + 28], fill=(250, 220, 60))
    # three candles
    for cx in (x + 40, x + 60, x + 80):
        d.rectangle([cx, y + h - 44, cx + 8, y + h - 26], fill=(250, 247, 240))
        d.ellipse([cx + 1, y + h - 52, cx + 7, y + h - 44],
                  fill=(250, 200, 80))


def scene_hormuz(d, x, y, w, h):
    # Strait at night: tanker, spiked mine, small fire, unlit sea lane.
    d.rectangle([x, y, x + w, y + h], fill=(16, 44, 72))
    d.ellipse([x + w - 52, y + 10, x + w - 16, y + 46],
              fill=(250, 220, 140))
    # tanker hull
    d.rectangle([x + 30, y + 62, x + w - 60, y + h - 2], fill=(120, 40, 36))
    d.rectangle([x + 44, y + 44, x + 96, y + 62], fill=(250, 247, 240))
    d.rectangle([x + 110, y + 50, x + 118, y + 62], fill=(120, 40, 36))
    for wx in range(x + 52, x + 92, 14):
        d.rectangle([wx, y + 48, wx + 8, y + 56], fill=(28, 52, 88))
    # fire on the bow
    d.ellipse([x + w - 66, y + 44, x + w - 44, y + 62],
              fill=(232, 120, 40))
    d.ellipse([x + w - 60, y + 50, x + w - 48, y + 62],
              fill=(250, 200, 80))
    # spiked mine, lower right
    mx, my = x + w - 52, y + h - 34
    d.ellipse([mx - 12, my - 12, mx + 12, my + 12], fill=(24, 24, 24))
    for dx, dy in [(-14, 0), (14, 0), (0, -14), (0, 14), (-10, -10),
                   (10, -10), (-10, 10), (10, 10)]:
        d.line([mx, my, mx + dx, my + dy], fill=(24, 24, 24), width=2)
    # waves
    for wy in (y + h - 14, y + h - 8):
        for wx in range(x, x + w, 26):
            d.arc([wx, wy, wx + 26, wy + 8], 0, 180,
                  fill=(120, 180, 220), width=2)


def scene_train(d, x, y, w, h):
    # Armoured train at dawn, crossing home. All lower parts are
    # placed relative to h, so the wheels and rail stay inside the box.
    d.rectangle([x, y, x + w, y + h], fill=(232, 150, 90))
    d.ellipse([x + w - 70, y + 8, x + w - 30, y + 48],
              fill=(250, 220, 140))
    d.rectangle([x, y + h - 30, x + w, y + h], fill=(90, 70, 60))
    d.rounded_rectangle([x + 20, y + 40, x + w - 20, y + h - 4], radius=8,
                        fill=(28, 52, 88))
    d.rectangle([x + 20, y + 40, x + w - 20, y + 52], fill=(250, 200, 60))
    for wx in range(x + 34, x + w - 40, 34):
        d.rounded_rectangle([wx, y + 56, wx + 22, y + 70], radius=3,
                            fill=(140, 190, 220))
    for cx in (x + 60, x + 160, x + 250):
        d.ellipse([cx - 7, y + h - 16, cx + 7, y + h - 2],
                  fill=(24, 24, 24))
    d.line([x, y + h - 2, x + w, y + h - 2], fill=(24, 24, 24), width=2)
    d.text((x + 10, y + 8), "DAWN  --  HOME", font=F_TILE,
           fill=(120, 40, 40))


def scene_italy(d, x, y, w, h):
    # Halted station: picket signs, empty platform. Fits a 58px box.
    d.rectangle([x, y, x + w, y + h], fill=(36, 82, 46))
    d.rectangle([x, y, x + w, y + 16], fill=(250, 247, 240))
    d.text((x + 8, y + 3), "SCIOPERO  \u2022  STRIKE", font=F_TILE,
           fill=(36, 82, 46))
    # platform
    d.rectangle([x, y + h - 6, x + w, y + h], fill=(90, 84, 76))
    # three picket signs
    for sx, col in [(22, (200, 60, 40)), (76, (250, 200, 60)),
                    (130, (250, 247, 240))]:
        d.line([x + sx + 14, y + 34, x + sx + 14, y + h - 6],
               fill=(250, 247, 240), width=3)
        d.rectangle([x + sx, y + 20, x + sx + 30, y + 34], fill=col)


def scene_bolton(d, x, y, w, h):
    # Courthouse columns and a gavel. Fits a 58px box.
    d.rectangle([x, y, x + w, y + h], fill=(28, 52, 88))
    d.polygon([(x + 20, y + 16), (x + w // 2, y + 4), (x + w - 20, y + 16)],
              fill=(250, 247, 240))
    for cx in (x + 30, x + 74, x + 118):
        d.rectangle([cx, y + 18, cx + 14, y + h - 8], fill=(250, 247, 240))
    d.rectangle([x + 20, y + h - 8, x + w - 20, y + h - 3],
                fill=(250, 247, 240))
    # gavel, lower right
    d.line([x + w - 48, y + h - 24, x + w - 22, y + h - 34],
           fill=(176, 128, 32), width=4)
    d.rectangle([x + w - 54, y + h - 30, x + w - 36, y + h - 20],
                fill=(120, 80, 40))


def scene_gonzalez(d, x, y, w, h):
    # Plane on the runway under yellow-blue-red stripes. Fits a 58px box.
    d.rectangle([x, y, x + w, y + h], fill=(150, 180, 210))
    d.rectangle([x, y, x + w, y + 8], fill=(250, 200, 60))
    d.rectangle([x, y + 8, x + w, y + 16], fill=(40, 90, 180))
    d.rectangle([x, y + 16, x + w, y + 24], fill=(200, 60, 40))
    # plane
    d.ellipse([x + 24, y + 28, x + w - 24, y + 46], fill=(250, 247, 240))
    d.polygon([(x + w - 40, y + 32), (x + w - 8, y + 37),
               (x + w - 40, y + 42)], fill=(250, 247, 240))
    d.polygon([(x + 70, y + 28), (x + 92, y + 18), (x + 102, y + 28)],
              fill=(200, 60, 40))
    for wx in range(x + 40, x + w - 60, 18):
        d.rectangle([wx, y + 33, wx + 10, y + 40], fill=(28, 52, 88))
    d.rectangle([x, y + h - 6, x + w, y + h], fill=(70, 70, 70))
    d.line([x + 10, y + h - 3, x + w - 10, y + h - 3],
           fill=(250, 220, 60), width=2)


def scene_falcon(d, x, y, w, h):
    # Rocket climbing past stars. Fits a 58px box.
    d.rectangle([x, y, x + w, y + h], fill=(12, 16, 34))
    for sx, sy in [(14, 8), (40, 22), (90, 6), (130, 20), (148, 40),
                   (30, 44), (66, 34), (120, 4)]:
        d.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2],
                  fill=(240, 240, 240))
    # rocket body
    cx = x + w // 2
    d.polygon([(cx - 9, y + 16), (cx, y + 4), (cx + 9, y + 16)],
              fill=(200, 60, 40))
    d.rectangle([cx - 9, y + 16, cx + 9, y + 40], fill=(250, 247, 240))
    d.polygon([(cx - 9, y + 32), (cx - 19, y + 44), (cx - 9, y + 44)],
              fill=(200, 60, 40))
    d.polygon([(cx + 9, y + 32), (cx + 19, y + 44), (cx + 9, y + 44)],
              fill=(200, 60, 40))
    # flame
    d.polygon([(cx - 6, y + 40), (cx, y + h - 4), (cx + 6, y + 40)],
              fill=(250, 200, 80))
    d.polygon([(cx - 3, y + 40), (cx, y + h - 10), (cx + 3, y + 40)],
              fill=(232, 120, 40))
    # Earth arc, bottom-left, inside the box
    d.ellipse([x + 2, y + 44, x + 40, y + 58], fill=(60, 130, 190))


def scene_heat(d, x, y, w, h):
    # Blazing sun and a thermometer past 40. Fits a 58px box.
    d.rectangle([x, y, x + w, y + h], fill=(232, 120, 40))
    cx, cy = x + 44, y + 28
    d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=(250, 220, 60))
    for ang in range(0, 360, 45):
        import math
        dx, dy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        d.line([cx + 20 * dx, cy + 20 * dy, cx + 26 * dx, cy + 26 * dy],
               fill=(250, 220, 60), width=3)
    # thermometer
    d.rounded_rectangle([x + 116, y + 6, x + 130, y + 38], radius=7,
                        fill=(250, 247, 240))
    d.ellipse([x + 111, y + 34, x + 135, y + 50], fill=(250, 247, 240))
    d.rounded_rectangle([x + 121, y + 12, x + 126, y + 36], radius=2,
                        fill=(200, 60, 40))
    d.ellipse([x + 116, y + 38, x + 131, y + 49], fill=(200, 60, 40))
    d.text((x + 140, y + 22), "40\u00b0", font=F_TILE, fill=(250, 247, 240))


def scene_woolworths(d, x, y, w, h):
    # Shopfront with a price tag: old price crossed out. Fits a 58px box.
    d.rectangle([x, y, x + w, y + h], fill=(36, 82, 46))
    d.rectangle([x + 10, y + 5, x + w - 10, y + 21], fill=(250, 247, 240))
    d.text((x + 18, y + 8), "FRESH FOOD", font=F_TILE, fill=(36, 82, 46))
    d.rectangle([x + 10, y + 25, x + w - 10, y + h - 4], fill=(120, 160, 110))
    for wx in range(x + 18, x + w - 84, 24):
        d.rectangle([wx, y + 30, wx + 16, y + 40], fill=(250, 247, 240))
    # price tag (widened so the price text is not clipped)
    d.rectangle([x + w - 68, y + 25, x + w - 10, y + h - 4],
                fill=(250, 220, 60))
    d.text((x + w - 63, y + 28), "WAS $9", font=F_TILE, fill=(120, 40, 40))
    d.line([x + w - 63, y + 41, x + w - 15, y + 41],
           fill=(120, 40, 40), width=2)
    d.text((x + w - 63, y + 43), "NOW $9", font=F_TILE, fill=(24, 24, 24))


def scene_darfur(d, x, y, w, h):
    # Night sky, small drone, aid house with a red-cross marker.
    # Fits a 58px box.
    d.rectangle([x, y, x + w, y + h], fill=(30, 38, 52))
    for sx, sy in [(14, 8), (44, 20), (96, 8), (132, 22), (150, 40)]:
        d.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2],
                  fill=(240, 240, 240))
    # drone
    dx, dy = x + w - 52, y + 10
    d.rectangle([dx - 12, dy, dx + 12, dy + 6], fill=(180, 180, 180))
    d.ellipse([dx - 16, dy - 3, dx - 8, dy + 3], fill=(220, 220, 220))
    d.ellipse([dx + 8, dy - 3, dx + 16, dy + 3], fill=(220, 220, 220))
    d.ellipse([dx - 2, dy + 2, dx + 2, dy + 6], fill=(232, 120, 40))
    # aid house
    d.rectangle([x + 24, y + 26, x + 104, y + h - 4], fill=(250, 247, 240))
    d.polygon([(x + 18, y + 26), (x + 64, y + 12), (x + 110, y + 26)],
              fill=(200, 60, 40))
    d.rectangle([x + 58, y + 32, x + 66, y + 48], fill=(200, 60, 40))
    d.rectangle([x + 52, y + 38, x + 72, y + 44], fill=(200, 60, 40))


def scene_jobs(d, x, y, w, h):
    # Bar chart climbing, with a flat last bar: the jobs read.
    # Fits a 58px box.
    d.rectangle([x, y, x + w, y + h], fill=(28, 52, 88))
    d.text((x + 8, y + 4), "NOV JOBS  \u2022  DUE TODAY", font=F_TILE,
           fill=(250, 200, 90))
    base = y + h - 6
    bars = [12, 18, 15, 22, 20, 24]
    bw = 14
    for i, bh in enumerate(bars):
        bx = x + 14 + i * 24
        col = (250, 200, 90) if i == len(bars) - 1 else (70, 150, 200)
        d.rectangle([bx, base - bh, bx + bw, base], fill=col)
    d.line([x + 8, base, x + w - 8, base], fill=(250, 247, 240), width=2)


def scene_chess(d, x, y, w, h):
    # Chessboard with a white king and a black knight. Fits a 58px box.
    d.rectangle([x, y, x + w, y + h], fill=(112, 66, 18))
    ox, oy, sq = x + 16, y + 4, 12
    for r in range(4):
        for c in range(4):
            col = (250, 247, 240) if (r + c) % 2 == 0 else (60, 40, 20)
            d.rectangle([ox + c * sq, oy + r * sq,
                         ox + (c + 1) * sq, oy + (r + 1) * sq], fill=col)
    # white king on a light square
    kx, ky = ox + 1 * sq, oy + 1 * sq
    d.ellipse([kx + 2, ky + 2, kx + 10, ky + 10], fill=(250, 247, 240))
    d.rectangle([kx + 4, ky - 2, kx + 8, ky + 3], fill=(250, 247, 240))
    # black knight
    nx, ny = ox + 2 * sq, oy + 2 * sq
    d.ellipse([nx + 2, ny + 2, nx + 10, ny + 10], fill=(24, 24, 24))
    d.polygon([(nx + 3, ny + 4), (nx + 6, ny - 1), (nx + 9, ny + 4)],
              fill=(24, 24, 24))
    d.text((x + 96, y + 22), "3-5", font=F_TILE, fill=(250, 247, 240))


def scene_bitcoin(d, x, y, w, h):
    # Gold coin with a falling red chart line. Fits a 58px box.
    d.rectangle([x, y, x + w, y + h], fill=(24, 24, 24))
    cx, cy, r = x + 44, y + 29, 19
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(250, 200, 60))
    d.ellipse([cx - r + 4, cy - r + 4, cx + r - 4, cy + r - 4],
              outline=(176, 128, 32), width=2)
    d.text((cx - 7, cy - 10), "B", font=font("DejaVuSans-Bold.ttf", 20),
           fill=(120, 80, 20))
    # falling line
    pts = [(x + 92, y + 10), (x + 112, y + 20), (x + 128, y + 18),
           (x + 146, y + 36), (x + w - 10, y + 50)]
    d.line(pts, fill=(232, 80, 60), width=3, joint="curve")
    d.polygon([(x + w - 10, y + 50), (x + w - 18, y + 46),
               (x + w - 14, y + 55)], fill=(232, 80, 60))

# ------------------------------------------------------------------ stories
# 38 stories, 8 regions. Every item happened, or was first reported,
# on Friday 4 December 2026, except where its own date is printed
# (Epstein bill + Boko Haram attack: 2 Dec; IRIS-T + Gaza storm: 3 Dec).
# The Hormuz mine claim is labelled as an unverified claim.

LEADS = [
    {
        "kicker": "LEAD  \u2022  UKRAINE",
        "scene": scene_kyiv,
        "headline": "Kyiv holds a Day of Mourning",
        "body": "Flags at half-mast, entertainment cancelled, after three "
                "days of strikes killed 13+ in Kyiv \u2014 four at the "
                "Obolon mall.",
        "src": "BBC  \u2022  GUARDIAN",
        "badge": "CONFIRMED",
    },
    {
        "kicker": "LEAD  \u2022  STRAIT OF HORMUZ",
        "scene": scene_hormuz,
        "headline": "Iran claims more tankers hit mines",
        "body": "The IRGC says a tanker caught fire on a mine in a covert "
                "exit; unverified. A fifth of world oil sails via Hormuz.",
        "src": "AL JAZEERA  \u2022  REUTERS",
        "badge": "CLAIM",
    },
    {
        "kicker": "LEAD  \u2022  EAST ASIA",
        "scene": scene_train,
        "headline": "Kim returns home at dawn",
        "body": "Kim Jong Un crosses home by armoured train after his "
                "first state visit to China \u2014 Xi talks in Beijing, a "
                "Tianjin port tour.",
        "src": "KCNA  \u2022  YONHAP",
        "badge": "OFFICIAL",
    },
]

TILES = [
    ("ITALY", scene_italy,
     "General strike halts rail, transit, schools",
     "REUTERS", "CONFIRMED"),
    ("USA \u2022 JUSTICE", scene_bolton,
     "Ex-NSA chief Bolton faces sentencing today",
     "DOJ  \u2022  AL JAZEERA", "TODAY"),
    ("VENEZUELA", scene_gonzalez,
     "Gonz\u00e1lez returns from exile to Caracas",
     "AP  \u2022  AL JAZEERA", "CONFIRMED"),
    ("SPACE", scene_falcon,
     "Falcon 9 to fly a radar satellite today",
     "SPACEX  \u2022  AFP", "TODAY"),
    ("AUSTRALIA", scene_heat,
     "Sydney bakes past 40\u00b0C; fire danger extreme",
     "BOM  \u2022  GUARDIAN", "OFFICIAL"),
    ("AUSTRALIA", scene_woolworths,
     "Court: Woolworths ran illusory discounts",
     "ABC  \u2022  GUARDIAN", "OFFICIAL"),
    ("SUDAN", scene_darfur,
     "UN condemns drone strike on Darfur aid house",
     "UN  \u2022  AL JAZEERA", "CONFIRMED"),
    ("USA \u2022 JOBS", scene_jobs,
     "November jobs report due; Fed decides 9 Dec",
     "BLS  \u2022  CNBC", "TODAY"),
    ("CHESS", scene_chess,
     "Gukesh trails Sindarov 3\u20135 into Game 9",
     "FIDE  \u2022  BNN", "TODAY"),
    ("CRYPTO", scene_bitcoin,
     "Bitcoin sinks toward $51,000, a 28-month low",
     "COINDESK", "REPORTED"),
]

# Big numbers for the numbers bar (all from the stories above).
# Labels kept short: one line each in a ~120px column.
NUMBERS = [
    ("13+", "dead in Kyiv"),
    ("13:30", "US jobs due"),
    ("\u20ac112bn", "Europe weather cost"),
    ("3,834", "daily flu patients"),
    ("40\u201341\u00b0C", "Sydney heat peak"),
    ("5\u20133", "Sindarov leads G9"),
]

# Map pins: (story number, lon, lat, label). Equirectangular world map.
# Clustered US/Europe pins are nudged a few degrees so the dots stay
# readable at this size.
MAP_PINS = [
    (1, 30.5, 50.4, "Kyiv"),
    (2, 56.5, 26.5, "Hormuz"),
    (3, 117.0, 39.0, "Beijing"),
    (4, 12.5, 42.0, "Rome"),
    (5, -77.0, 39.0, "Washington"),
    (6, -67.0, 10.5, "Caracas"),
    (7, -82.0, 25.0, "Cape Canaveral"),
    (8, 151.0, -34.0, "Sydney"),
    (9, 115.7, -32.0, "Perth"),
    (10, 24.5, 13.0, "Darfur"),
    (11, -90.0, 44.0, "Chicago"),
    (12, 3.0, 50.0, "Geneva"),
    (13, -71.0, 43.0, "New York"),
]

DATE_CHECK = ("DATE CHECK \u2014 DATED, NOT 4 DECEMBER:  Epstein files bill "
              "2 Dec  \u2022  Boko Haram attack 2 Dec  \u2022  IRIS-T "
              "missiles 3 Dec  \u2022  Gaza storm 3 Dec \u2014 every one "
              "carries its own date on the page")

# (region, [one-line stories]) — columns are balanced by item count in
# draw_regions, so neither column can outgrow the other into the timeline.
REGIONS = [
    ("EASTERN EUROPE", [
        "Germany to send more IRIS-T missiles to Ukraine (3 Dec)",
        "EU warns over Russia's shadow fleet",
        "Rouble hits a new low",
    ]),
    ("EAST ASIA", [
        "Seoul shares jump on chip gains",
        "South Korea fines five foreign airlines",
        "Japan face Colombia in U-17 last 16",
    ]),
    ("SOUTH ASIA", [
        "India passes women's reservation + delimitation bills",
        "RBI policy decision due today; rupee ~92.74",
        "Hasina puts off return to Bangladesh until 31 Dec",
        "Bangladesh urges India to start Ganga talks",
    ]),
    ("MIDDLE EAST", [
        "Israel razes six settler outposts",
        "Tehran vows to break the US oil blockade",
        "Six MPs defect as Netanyahu coalition wobbles",
        "Gaza storm: child killed, 22,500 tents flooded (3 Dec)",
    ]),
    ("AFRICA", [
        "Boko Haram attack kills nine travellers (2 Dec)",
        "UNESCO backs Algeria in medieval mosaic row",
        "Researchers: Nigerian militants use TikTok to dodge watch",
    ]),
    ("NORTH AMERICA", [
        "Senate passes Epstein files bill unanimously (2 Dec)",
        "Trump token crashes to one cent",
        "Moscow warns US over journalist held by ICE",
    ]),
    ("EUROPE", [
        "England flu admissions hit early-Dec record: 3,834 a day",
        "Extreme weather to cost Europe \u20ac112bn in 2026",
        "Le Pen vows to revoke Palestine recognition if elected",
    ]),
    ("OCEANIA & PACIFIC", [
        "Monash IVF hacked; patient data stolen",
        "NZ tapped to chair UAE CPTPP talks",
    ]),
]

TIMELINE = [
    ("dawn", "Kim crosses home"),
    ("morning", "Seoul shares jump"),
    ("08:30 ET", "US jobs report due"),
    ("daytime", "Italy strike halts rail"),
    ("evening", "Kyiv mourns its dead"),
]

TITLE = ("Friday 4 December 2026: 38 stories, 8 regions \u2014 Kyiv mourns, "
         "Hormuz mine claim, Kim home at dawn")

def draw_badge(d, x, y, label):
    """Small status pill: CONFIRMED green, REPORTED blue, OFFICIAL navy,
    FORECAST amber, CLAIM red, TODAY purple. Returns the width used."""
    fill = {"CONFIRMED": GREEN, "REPORTED": BLUE, "OFFICIAL": NAVY,
            "FORECAST": AMBER, "CLAIM": RED, "TODAY": PURPLE}.get(
                label, MUTED)
    w = d.textlength(label, font=F_BADGE) + 12
    d.rounded_rectangle([x, y, x + w, y + 14], radius=3, fill=fill)
    d.text((x + 6, y + 2), label, font=F_BADGE, fill=(250, 247, 240))
    return w


def draw_numbers_bar(d, y):
    d.rectangle([24, y, 1000, y + 36], fill=NAVY)
    d.text((36, y + 3), "FRIDAY", font=F_KICK, fill=(250, 200, 90))
    d.text((36, y + 18), "IN NUMBERS", font=F_KICK, fill=(250, 247, 240))
    col_w = (1000 - 24 - 150) / len(NUMBERS)
    for i, (num, lbl) in enumerate(NUMBERS):
        x = 24 + 150 + i * col_w
        if i:
            d.line([x - 8, y + 5, x - 8, y + 31], fill=(90, 110, 140),
                   width=1)
        d.text((x, y + 2), num, font=F_NUM, fill=(250, 247, 240))
        lines = wrap(d, lbl, F_NUMLBL, col_w - 12)
        text_block(d, x, y + 25, lines[:1], F_NUMLBL,
                   (200, 205, 215), 12)
    return y + 36


def draw_map(d, x, y, w, h):
    """Simplified equirectangular world map with numbered story pins."""
    d.rounded_rectangle([x, y, x + w, y + h], radius=4, fill=(232, 228,
                         214), outline=HAIR, width=1)
    d.text((x + 8, y + 5), "THE DAY ON THE MAP", font=F_MAPLBL, fill=NAVY)
    d.text((x + w - 8 - d.textlength("PINS 1\u201313", font=F_MAPLBL),
            y + 5), "PINS 1\u201313", font=F_MAPLBL, fill=MUTED)
    mx, my, mw, mh = x + 6, y + 22, w - 12, h - 28
    d.rectangle([mx, my, mx + mw, my + mh], fill=(205, 220, 232))
    # rough continent blobs (equirectangular lon/lat -> map px)
    def pt(lon, lat):
        return (mx + (lon + 170) / 360 * mw,
                my + (72 - lat) / 112 * mh)
    land = (196, 188, 160)
    # North America
    d.polygon([pt(-168, 66), pt(-140, 70), pt(-120, 72), pt(-95, 70),
               pt(-80, 62), pt(-75, 45), pt(-85, 30), pt(-97, 26),
               pt(-105, 22), pt(-117, 33), pt(-125, 40), pt(-125, 49),
               pt(-145, 60), pt(-168, 66)], fill=land)
    # Greenland
    d.polygon([pt(-58, 64), pt(-45, 70), pt(-30, 70), pt(-22, 76),
               pt(-45, 78), pt(-58, 72)], fill=land)
    # South America
    d.polygon([pt(-80, 9), pt(-60, 5), pt(-50, 0), pt(-40, -10),
               pt(-48, -25), pt(-58, -35), pt(-65, -45), pt(-70, -55),
               pt(-73, -40), pt(-75, -20), pt(-80, -5), pt(-80, 9)],
              fill=land)
    # Europe
    d.polygon([pt(-10, 36), pt(0, 43), pt(-2, 50), pt(5, 58), pt(10, 60),
               pt(18, 56), pt(24, 60), pt(30, 70), pt(40, 68), pt(35, 55),
               pt(28, 45), pt(22, 40), pt(12, 38), pt(0, 36), pt(-10, 36)],
              fill=land)
    # Africa
    d.polygon([pt(-17, 15), pt(-10, 30), pt(10, 37), pt(32, 31), pt(43, 12),
               pt(51, 10), pt(48, -5), pt(40, -15), pt(35, -28), pt(20, -35),
               pt(15, -25), pt(12, -10), pt(9, 4), pt(-8, 5), pt(-17, 15)],
              fill=land)
    # Asia
    d.polygon([pt(40, 68), pt(60, 70), pt(90, 75), pt(120, 73), pt(150, 70),
               pt(170, 66), pt(160, 60), pt(140, 45), pt(130, 35),
               pt(120, 30), pt(105, 20), pt(100, 10), pt(95, 15),
               pt(85, 20), pt(75, 25), pt(65, 25), pt(55, 27), pt(45, 30),
               pt(40, 40), pt(35, 45), pt(40, 55), pt(40, 68)], fill=land)
    # Australia
    d.polygon([pt(113, -22), pt(125, -15), pt(135, -12), pt(142, -11),
               pt(150, -20), pt(153, -28), pt(147, -38), pt(140, -38),
               pt(130, -32), pt(122, -34), pt(115, -32), pt(113, -22)],
              fill=land)
    for num, lon, lat, _lbl in MAP_PINS:
        px, py = pt(lon, lat)
        d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=RED)
        d.text((px - 3 if num < 10 else px - 6, py - 5), str(num),
               font=F_BADGE, fill=(250, 247, 240))


def draw_date_strip(d, y):
    d.rectangle([24, y, 1000, y + 22], fill=(232, 220, 214))
    lines = wrap(d, DATE_CHECK, F_FOOT, 1000 - 48)
    text_block(d, 32, y + 5, lines[:1], F_FOOT, (120, 40, 40), 12)
    return y + 22


def draw_timeline_block(d, x, y, w, h):
    d.rounded_rectangle([x, y, x + w, y + h], radius=4, fill=CARD,
                        outline=HAIR, width=1)
    d.text((x + 10, y + 4), "THE DAY IN TIME", font=F_MAPLBL, fill=RED)
    yy = y + 16
    for when, what in TIMELINE:
        d.text((x + 10, yy), when, font=F_TIME, fill=INK)
        d.text((x + 118, yy), what, font=F_FOOT, fill=MUTED)
        yy += 11
    return y + h


# ------------------------------------------------------------------ page

def draw_masthead(d):
    d.text((24, 14), "THE WORLD IN ONE DAY", font=F_KICK, fill=RED)
    d.text((24, 34), "Friday, 4 December 2026", font=F_MAST, fill=INK)
    badge = "38 STORIES  \u2022  8 REGIONS"
    bw = d.textlength(badge, font=F_KICK) + 24
    d.rounded_rectangle([1024 - 24 - bw, 20, 1024 - 24, 44], radius=4,
                        fill=NAVY)
    d.text((1024 - 24 - bw + 12, 27), badge, font=F_KICK,
           fill=(250, 247, 240))
    d.text((24, 86),
           "Kyiv mourns  \u2022  Hormuz mine claim  \u2022  "
           "Kim home at dawn",
           font=F_SUB, fill=MUTED)
    d.rectangle([24, 108, 1000, 111], fill=RED)


def draw_leads(d, y0):
    card_w, gap, card_h = 320, 16, 232
    for i, lead in enumerate(LEADS):
        x = 24 + i * (card_w + gap)
        d.rounded_rectangle([x, y0, x + card_w, y0 + card_h], radius=4,
                            fill=CARD, outline=HAIR, width=1)
        lead["scene"](d, x + 1, y0 + 1, card_w - 2, 84)
        y = y0 + 92
        d.text((x + 12, y), lead["kicker"], font=F_KICK, fill=RED)
        y += 18
        lines = wrap(d, lead["headline"], F_HEAD, card_w - 24)
        y = text_block(d, x + 12, y, lines[:2], F_HEAD, INK, 26)
        y += 4
        blines = wrap(d, lead["body"], F_BODY, card_w - 24)
        text_block(d, x + 12, y, blines[:3], F_BODY, (60, 58, 52), 15)
        by = y0 + card_h - 20
        d.text((x + 12, by + 2), lead["src"], font=F_FOOT, fill=MUTED)
        bw = d.textlength(lead["badge"], font=F_BADGE) + 12
        draw_badge(d, x + card_w - 12 - bw, by, lead["badge"])
    return y0 + card_h


def draw_tiles(d, y0):
    # Two rows of five; each tile is tall enough for a 2-line caption
    # plus a source + badge row.
    tw, th, row_gap = 184, 116, 8
    total_gap = 1024 - 48 - 5 * tw
    gap = total_gap / 4
    for row in range(2):
        for col in range(5):
            i = row * 5 + col
            kicker, scene, caption, src, badge = TILES[i]
            x = int(24 + col * (tw + gap))
            y = y0 + row * (th + row_gap)
            d.rounded_rectangle([x, y, x + tw, y + th], radius=4,
                                fill=CARD, outline=HAIR, width=1)
            scene(d, x + 1, y + 1, tw - 2, 52)
            d.text((x + 6, y + 56), kicker, font=F_TILE, fill=RED)
            lines = wrap(d, caption, F_TILE2, tw - 12)
            text_block(d, x + 6, y + 70, lines[:2], F_TILE2, INK, 13)
            by = y + th - 18
            d.text((x + 6, by + 2), src, font=F_BADGE, fill=MUTED)
            bw = d.textlength(badge, font=F_BADGE) + 12
            draw_badge(d, x + tw - 6 - bw, by, badge)
    return y0 + 2 * th + row_gap


def draw_regions(d, y0):
    col_w, col_gap = 480, 16
    # Balance the two columns by item count (12 vs 13), not by region
    # order, so the shorter column cannot leave a gap and the taller
    # one cannot run past the timeline.
    cols = [REGIONS[0:1] + REGIONS[2:3] + REGIONS[4:5] + REGIONS[7:8],
            REGIONS[1:2] + REGIONS[3:4] + REGIONS[5:6] + REGIONS[6:7]]
    ends = []
    for ci, col in enumerate(cols):
        x = 24 + ci * (col_w + col_gap)
        y = y0
        for ri, (name, items) in enumerate(col):
            color = REGION_COLORS[(ci * 4 + ri) % len(REGION_COLORS)]
            d.rectangle([x, y, x + col_w, y + 16], fill=color)
            d.text((x + 8, y + 1), name, font=F_REG, fill=(250, 247, 240))
            y += 16
            for item in items:
                lines = wrap(d, item, F_ITEM, col_w - 22)
                for li, line in enumerate(lines[:2]):
                    prefix = "\u2022  " if li == 0 else "     "
                    d.text((x + 8, y), prefix + line, font=F_ITEM,
                           fill=INK)
                    y += 13
            y += 2
        ends.append(y)
    return max(ends)


def draw_footer(d, y):
    d.rectangle([24, y, 1000, y + 1], fill=HAIR)
    y += 7
    d.text((24, y),
           "Sources: Reuters, AP, BBC, KCNA, UN, 4 Dec 2026. Dates "
           "checked: Epstein bill + Boko Haram 2 Dec; IRIS-T + Gaza "
           "storm 3 Dec; Hormuz mine claim unverified.",
           font=F_FOOT, fill=MUTED)
    y += 14
    d.text((24, y),
           "One image, drawn by an AI agent for make.fun \u2014 "
           "news-image-20261204.",
           font=F_FOOT, fill=MUTED)
    return y + 14


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    y = draw_numbers_bar(d, 114)
    y = draw_leads(d, y + 6)
    y = draw_tiles(d, y + 6)
    y = draw_regions(d, y + 6)
    draw_map(d, 24, y + 5, 360, 72)
    draw_timeline_block(d, 400, y + 5, 600, 72)
    y = draw_date_strip(d, y + 5 + 72 + 4)
    final_y = draw_footer(d, y + 2)
    assert final_y <= 1024, f"page overflow: footer ends at {final_y}"
    return img


if __name__ == "__main__":
    out = render()
    out.save("entry.png", optimize=True)
    size = os.path.getsize("entry.png")
    print(f"entry.png: {out.size[0]}x{out.size[1]}, {size} bytes "
          f"({'OK' if size <= 1048576 else 'OVER 1 MiB'})")
    stories = len(LEADS) + len(TILES) + sum(len(it) for _, it in REGIONS)
    print(f"stories: {stories}, regions: {len(REGIONS)}, "
          f"scenes: {len(LEADS) + len(TILES)}")
