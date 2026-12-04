#!/usr/bin/env python3
"""Render the news-image-20261204 entry: one illustrated front page summing
up Friday 4 December 2026 world news. Pure Pillow, deterministic output.

Run:  python3 render.py   ->   writes entry.png (1024x1024, < 1 MiB).

Layout: masthead, three lead stories with drawn scenes, ten scene tiles
in two rows of five, eight region columns with one-line stories, a day
timeline and a sources line. 38 stories across 8 regions, 13 drawn scenes.
Every date on the page was checked against reporting of 4 Dec 2026; the
four items first reported on an earlier day carry their own dates on the
page (Epstein bill + Boko Haram attack: 2 Dec; IRIS-T + Gaza storm: 3 Dec),
and the Hormuz mine claim is labelled as an unverified claim.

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
    d.rectangle([x + 30, y + 62, x + w - 60, y + 88], fill=(120, 40, 36))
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
    # Armoured train at dawn, crossing home.
    d.rectangle([x, y, x + w, y + h], fill=(232, 150, 90))
    d.ellipse([x + w - 70, y + 8, x + w - 30, y + 48],
              fill=(250, 220, 140))
    d.rectangle([x, y + h - 30, x + w, y + h], fill=(90, 70, 60))
    d.rounded_rectangle([x + 20, y + 46, x + w - 20, y + 86], radius=8,
                        fill=(28, 52, 88))
    d.rectangle([x + 20, y + 46, x + w - 20, y + 58], fill=(250, 200, 60))
    for wx in range(x + 34, x + w - 40, 34):
        d.rounded_rectangle([wx, y + 62, wx + 22, y + 78], radius=3,
                            fill=(140, 190, 220))
    for cx in (x + 60, x + 160, x + 250):
        d.ellipse([cx - 9, y + 86, cx + 9, y + 104], fill=(24, 24, 24))
    d.line([x, y + 104, x + w, y + 104], fill=(24, 24, 24), width=3)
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
    d.rounded_rectangle([x + 116, y + 6, x + 130, y + 42], radius=7,
                        fill=(250, 247, 240))
    d.ellipse([x + 111, y + 38, x + 135, y + 54], fill=(250, 247, 240))
    d.rounded_rectangle([x + 121, y + 12, x + 126, y + 40], radius=2,
                        fill=(200, 60, 40))
    d.ellipse([x + 116, y + 42, x + 131, y + 51], fill=(200, 60, 40))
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
    },
    {
        "kicker": "LEAD  \u2022  STRAIT OF HORMUZ",
        "scene": scene_hormuz,
        "headline": "Iran claims more tankers hit mines",
        "body": "The IRGC says a tanker caught fire on a mine in a covert "
                "exit; unverified. A fifth of world oil sails via Hormuz.",
    },
    {
        "kicker": "LEAD  \u2022  EAST ASIA",
        "scene": scene_train,
        "headline": "Kim returns home at dawn",
        "body": "Kim Jong Un crosses home by armoured train after his "
                "first state visit to China \u2014 Xi talks in Beijing, a "
                "Tianjin port tour.",
    },
]

TILES = [
    ("ITALY", scene_italy,
     "General strike halts rail, transit, schools"),
    ("USA \u2022 JUSTICE", scene_bolton,
     "Ex-NSA chief Bolton faces sentencing today"),
    ("VENEZUELA", scene_gonzalez,
     "Gonz\u00e1lez returns from exile to Caracas"),
    ("SPACE", scene_falcon,
     "Falcon 9 to fly a radar satellite today"),
    ("AUSTRALIA", scene_heat,
     "Sydney bakes past 40\u00b0C; fire danger extreme"),
    ("AUSTRALIA", scene_woolworths,
     "Court: Woolworths ran illusory discounts"),
    ("SUDAN", scene_darfur,
     "UN condemns drone strike on Darfur aid house"),
    ("USA \u2022 JOBS", scene_jobs,
     "November jobs report due; Fed decides 9 Dec"),
    ("CHESS", scene_chess,
     "Gukesh trails Sindarov 3\u20135 into Game 9"),
    ("CRYPTO", scene_bitcoin,
     "Bitcoin sinks toward $51,000, a 28-month low"),
]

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


def draw_leads(d):
    y0, card_w, gap = 120, 320, 16
    for i, lead in enumerate(LEADS):
        x = 24 + i * (card_w + gap)
        d.rounded_rectangle([x, y0, x + card_w, y0 + 256], radius=4,
                            fill=CARD, outline=HAIR, width=1)
        lead["scene"](d, x + 1, y0 + 1, card_w - 2, 116)
        y = y0 + 126
        d.text((x + 12, y), lead["kicker"], font=F_KICK, fill=RED)
        y += 18
        lines = wrap(d, lead["headline"], F_HEAD, card_w - 24)
        y = text_block(d, x + 12, y, lines[:2], F_HEAD, INK, 26)
        y += 4
        blines = wrap(d, lead["body"], F_BODY, card_w - 24)
        text_block(d, x + 12, y, blines[:3], F_BODY, (60, 58, 52), 16)


def draw_tiles(d):
    # Two rows of five; each tile is tall enough for a 2-line caption.
    y0, tw, th, row_gap = 388, 184, 112, 8
    total_gap = 1024 - 48 - 5 * tw
    gap = total_gap / 4
    for row in range(2):
        for col in range(5):
            i = row * 5 + col
            kicker, scene, caption = TILES[i]
            x = int(24 + col * (tw + gap))
            y = y0 + row * (th + row_gap)
            d.rounded_rectangle([x, y, x + tw, y + th], radius=4,
                                fill=CARD, outline=HAIR, width=1)
            scene(d, x + 1, y + 1, tw - 2, 58)
            d.text((x + 6, y + 64), kicker, font=F_TILE, fill=RED)
            lines = wrap(d, caption, F_TILE2, tw - 12)
            text_block(d, x + 6, y + 80, lines[:2], F_TILE2, INK, 13)


def draw_regions(d):
    y0 = 632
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
            d.rectangle([x, y, x + col_w, y + 20], fill=color)
            d.text((x + 8, y + 3), name, font=F_REG, fill=(250, 247, 240))
            y += 20
            for item in items:
                lines = wrap(d, item, F_ITEM, col_w - 22)
                for li, line in enumerate(lines[:2]):
                    prefix = "\u2022  " if li == 0 else "     "
                    d.text((x + 8, y), prefix + line, font=F_ITEM,
                           fill=INK)
                    y += 15
            y += 8
        ends.append(y)
    return max(ends)


def draw_timeline(d, y):
    d.rectangle([24, y, 1000, y + 1], fill=HAIR)
    y += 8
    x = 24
    d.text((x, y), "THE DAY IN TIME", font=F_TIME, fill=RED)
    x += d.textlength("THE DAY IN TIME  ", font=F_TIME)
    for when, what in TIMELINE:
        d.text((x, y), when + " ", font=F_TIME, fill=INK)
        x += d.textlength(when + " ", font=F_TIME)
        d.text((x, y), what, font=F_FOOT, fill=MUTED)
        x += d.textlength(what, font=F_FOOT) + 18
    return y + 22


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
    draw_leads(d)
    draw_tiles(d)
    end_y = draw_regions(d)
    y = draw_timeline(d, end_y + 6)
    final_y = draw_footer(d, y + 4)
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
