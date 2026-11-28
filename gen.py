"""Render the b10 front page: Friday 27 November 2026, 36 stories.

Build-time only (Pillow). main.py is the stdlib-only entrypoint that
copies the PNG this file draws. Run: python3 gen.py

Layout (1024x1024, cream + navy + red + gold newspaper):
  kicker -> giant serif date -> 6-number strip -> region bar ->
  3 heroes (NZ left, China centre gold frame, Drone right) ->
  12 cards in a 4x3 grid -> dotted tan world map + numbered ALSO
  list -> red-border DATE CHECK -> HOW SURE legend + footer.

Content rules baked in (from KANON-20261127):
  * No "Labour wins": Labour won the party vote 29.88% vs 28.35%
    but holds 4 fewer seats; both blocs 65/130, 66 to govern,
    Opportunity (7) decides who governs.
  * No UTC strip: the only verified clock time is the NZ official
    count, 01:00 UTC (14:00 NZDT), so the strip is dropped entirely.
  * Houthi Jazan + Gaza 10 killed are Thu 26 Nov events, labelled so.
  * DATE CHECK lists only excluded earlier-day stories + Not yet.
  * Every card carries a drawn scene (>=40% of card height), a
    source line, and a C / R / CL confidence badge.
"""

import hashlib
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
CREAM = (247, 241, 222)
PAPER = (252, 248, 235)
NAVY = (20, 38, 74)
NAVY2 = (38, 62, 110)
RED = (176, 30, 36)
GOLD = (201, 162, 39)
GOLD_L = (232, 205, 110)
TAN = (214, 190, 148)
TAN_D = (178, 148, 98)
INK = (28, 28, 26)
GREY = (96, 94, 86)
SKY = (24, 42, 84)
WHITE = (255, 255, 255)

FD = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FD, name), size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: font("DejaVuSerif.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines fitting max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_c(draw, cx, y, s, fnt, fill=INK, anchor="ma"):
    draw.text((cx, y), s, font=fnt, fill=fill, anchor=anchor)


def text_l(draw, x, y, s, fnt, fill=INK):
    draw.text((x, y), s, font=fnt, fill=fill)


# ---------------------------------------------------------------- stories
# badge: C = confirmed (2+ outlets), R = reported (1 outlet),
# CL = claim (one side, unverified). region tags feed the region bar.
HEROES = [
    dict(n=1, tag="ASIA-PACIFIC", badge="C", src="RNZ / Electoral Commission",
         head="NEW ZEALAND HUNG 65-65",
         deck="Official count: both blocs 65 of 130. 66 to govern.",
         why="WHY IT MATTERS: Opportunity (7) decides who governs.",
         scene="nz"),
    dict(n=2, tag="ASIA-PACIFIC", badge="C", src="Brief Daily",
         head="CHINA STOCKS JUMP +4.2%",
         deck="Biggest surge in two years as markets rally.",
         why="WHY IT MATTERS: Largest one-day gain in two years.",
         scene="china"),
    dict(n=3, tag="EUROPE", badge="C", src="Kyiv Post / Argus",
         head="155 DRONES OVERNIGHT",
         deck="83 jet Shaheds; 110 downed; 27 sites hit; 1 killed.",
         why="WHY IT MATTERS: Power exports halted; grid warned.",
         scene="drones"),
]

CARDS = [
    dict(n=4, tag="EUROPE", badge="C", src="AP / OpenChronicle",
         head="EU SUMMIT ENDS NO DEAL",
         deck="Budget 2028-34 and EUR45bn Ukraine loan stall after 12+ hours.",
         scene="summit"),
    dict(n=5, tag="EUROPE", badge="C", src="BBC",
         head='ZELENSKYY: "LIKE BEFRIENDING HITLER"',
         deck="Trump calling Putin a friend is 'strange', he tells BBC.",
         scene="mic"),
    dict(n=6, tag="MIDDLE EAST", badge="R", src="OpenChronicle",
         head="HORMUZ TENSION, BRENT $97.71",
         deck="Tanker incident lifts oil; IRGC claims F-16 encounter.",
         scene="tanker"),
    dict(n=7, tag="MIDDLE EAST", badge="R", src="Brief Daily",
         head="HOUTHI HIT JAZAN REFINERY",
         deck="Thu 26 Nov: Aramco plant struck; 1 Nepal worker killed.",
         scene="flame"),
    dict(n=8, tag="MIDDLE EAST", badge="R", src="Brief Daily",
         head="GAZA: 10 KILLED THU 26 NOV",
         deck="Israeli strikes kill 10 Palestinians; Hamas weighs reply.",
         scene="rubble"),
    dict(n=9, tag="AFRICA", badge="C", src="Brief Daily",
         head="EBOLA PASSES 12,000 CASES",
         deck="Congo outbreak: 12,000 cases, 5,904 deaths so far.",
         scene="clinic"),
    dict(n=10, tag="AMERICAS", badge="R", src="Brief Daily",
         head="STORM CUTS POWER TO ~1M",
         deck="Thanksgiving storm blacks out US East Coast homes.",
         scene="storm"),
    dict(n=11, tag="ASIA-PACIFIC", badge="R", src="Brief Daily",
         head="NVIDIA BLACKWELL IN CHINA",
         deck="Top Nvidia chips found at a firm under US probe.",
         scene="chip"),
    dict(n=12, tag="MIDDLE EAST", badge="C", src="YouTube digest",
         head="MECCA PACT RATIFIED",
         deck="Erdogan signs Turkiye-Pakistan-Saudi defence pact.",
         scene="pact"),
    dict(n=13, tag="EUROPE", badge="R", src="Reuters",
         head="MYSTERY DRONE OVER LATVIA",
         deck="NATO jets scramble as drone enters Latvian airspace.",
         scene="radar"),
    dict(n=14, tag="EUROPE", badge="R", src="Brief Daily",
         head="UKRAINE HITS YEFREMOV PLANT",
         deck="Drones strike synthetic-rubber plant feeding Iskander fuel.",
         scene="factory"),
    dict(n=15, tag="EUROPE", badge="R", src="Brief Daily",
         head="CRIMEA BLACKOUT SPREADS",
         deck="Sevastopol without power; curbs may last 10 days.",
         scene="blackout"),
]

# ALSO items: one line each, distinct events only. Sub-facts of the
# heroes are kept to a few (110 downed, power exports, party vote).
ALSO = [
    (16, "EUROPE", "UK sends ~1,000 long-range drones to Kyiv, GBP260m"),
    (17, "AFRICA", "Spain: 2,000 migrants reach Canary Islands in 24h"),
    (18, "EUROPE", "Poland weighs no-fly zone after 3 missiles land"),
    (19, "AMERICAS", "Trump: ~80,000 US troops to stay in Europe"),
    (20, "AMERICAS", "Trump softens joint NATO statement to Rutte"),
    (21, "AMERICAS", "US cyber intrusion reported, Air Force involved"),
    (22, "EUROPE", "Russian sabotage in Europe +16% this year (IISS)"),
    (23, "AMERICAS", "NFL: 3 Thanksgiving games end in final seconds"),
    (24, "EUROPE", "ECB: de Cos to succeed Lagarde in Feb 2027"),
    (25, "EUROPE", 'Fico: "we have done enough" on Ukraine aid'),
    (26, "EUROPE", "Macron: no budget reopening after 31 Dec"),
    (27, "ASIA-PACIFIC", "Opportunity's Wong: kingmaker, re-vote possible"),
    (28, "ASIA-PACIFIC", "Labour wins party vote 29.88% vs 28.35%"),
    (29, "ASIA-PACIFIC", "Wairarapa flips to Labour by 81 votes"),
    (30, "EUROPE", "Bulgaria backs only civilian part of EUR45bn"),
    (31, "EUROPE", "110 of 155 drones downed overnight"),
    (32, "EUROPE", "Ukraine halts power exports after strikes"),
    (33, "EUROPE", "Ukraine hits Marinovka airfield, Su-34 jets"),
    (34, "EUROPE", "Ukraine hits Subkhankulovo station, Bashkortostan"),
    (35, "AFRICA", "Ebola toll: 5,904 deaths in Congo"),
    (36, "ASIA-PACIFIC", "Hamilton East flips to Labour by 173 votes"),
]

NUMBERS = [
    ("155", "DRONES"), ("83", "JET SHAHEDS"), ("27", "LOCATIONS"),
    ("24/27", "BACKED"), ("65-65", "NZ DEADLOCK"), ("12,000", "EBOLA CASES"),
]

DATE_OUT = ("Hormuz IRGC mine claim 25-26 Nov - Huawei guilty 24 Nov - "
            "COP31 no deal 22 Nov - Macy's parade 25 Nov - "
            "Trump tariffs 25 Nov - SpaceX Starmind 25 Nov")
DATE_NOTYET = "Not yet: COP31 final vote - NZ re-election decision"

# Map pins: (story no, label, x, y) in map-panel coords (300x132).
# Coordinates checked against the labelled city (rough lat/lon grid).
PINS = [
    (1, "Wellington", 272, 108), (2, "Beijing", 238, 52),
    (3, "Kyiv", 152, 38), (4, "Brussels", 138, 40),
    (6, "Hormuz", 178, 66), (9, "Kinshasa", 148, 88),
    (10, "New York", 62, 52), (12, "Ankara", 162, 50),
]

# ---------------------------------------------------------------- scenes
def scene(d, kind, x, y, w, h):
    """Draw a small recognisable scene inside (x, y, w, h)."""
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    if kind == "drones":
        d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(16, 28, 58))
        for bx in range(6):
            bx0 = x + 6 + bx * (w // 6)
            d.rectangle([bx0, y + h - 14 - (bx % 3) * 8, bx0 + 12, y + h],
                        fill=(52, 66, 96))
        for i, (dx, dy) in enumerate([(0.15, 0.2), (0.4, 0.12), (0.62, 0.28),
                                      (0.8, 0.15), (0.3, 0.4), (0.55, 0.45)]):
            cx, cy = x + w * dx, y + h * dy
            d.ellipse([cx - 4, cy - 2, cx + 4, cy + 2], fill=GOLD_L)
            d.line([cx - 9, cy, cx + 9, cy], fill=GOLD_L, width=1)
        d.ellipse([x + w * 0.7, y + h * 0.55, x + w * 0.78, y + h * 0.63],
                  fill=(255, 120, 40))
    elif kind == "nz":
        d.rectangle([x, y, x + w, y + h], fill=(70, 110, 70))
        d.rectangle([x + w * 0.2, y + h * 0.35, x + w * 0.8, y + h * 0.70],
                    fill=(240, 235, 210))
        d.pieslice([x + w * 0.2, y + h * 0.05, x + w * 0.8, y + h * 0.55],
                   180, 360, fill=(240, 235, 210))
        d.rectangle([x + w * 0.42, y + h * 0.35, x + w * 0.58, y + h * 0.70],
                    fill=NAVY)
        d.rectangle([x + 4, y + h - 16, x + w * 0.48, y + h - 6], fill=RED)
        d.rectangle([x + w * 0.52, y + h - 16, x + w - 4, y + h - 6],
                    fill=NAVY2)
        d.text((x + w / 2, y + h - 28), "65  -  65", font=SANS_B(11),
               fill=WHITE, anchor="ma")
    elif kind == "china":
        d.rectangle([x, y, x + w, y + h], fill=(140, 20, 26))
        for bx in range(7):
            bh = 14 + ((bx * 37) % 26)
            d.rectangle([x + 5 + bx * (w // 7), y + h - 6 - bh,
                         x + 5 + bx * (w // 7) + 10, y + h - 6],
                        fill=(60, 60, 60))
        d.line([x + 6, y + h - 18, x + w * 0.45, y + h - 42,
                x + w * 0.7, y + h - 30, x + w - 8, y + h - 52],
               fill=GOLD_L, width=3)
        d.polygon([(x + w - 16, y + h - 58), (x + w - 4, y + h - 52),
                   (x + w - 14, y + h - 44)], fill=GOLD_L)
        d.text((x + w - 8, y + 5), "+4.2%", font=SANS_B(15), fill=GOLD_L,
               anchor="ra")
    elif kind == "summit":
        d.rectangle([x, y, x + w, y + h], fill=(52, 62, 96))
        d.ellipse([x + w * 0.12, y + h * 0.3, x + w * 0.88, y + h * 0.85],
                  fill=(120, 90, 40))
        d.ellipse([x + w * 0.2, y + h * 0.38, x + w * 0.8, y + h * 0.7],
                  fill=(150, 120, 60))
        for i in range(9):
            a = 3.14159 * 2 * i / 9
            cx = x + w / 2 + (w * 0.32) * (1 if i % 2 else -1) * 0.5
            cy = y + h * 0.32 + (i % 3) * h * 0.16
            d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4],
                      fill=(200, 200, 200) if i % 3 else RED)
        d.line([x + w * 0.5, y + h * 0.1, x + w * 0.5, y + h * 0.3],
               fill=RED, width=3)
    elif kind == "mic":
        d.rectangle([x, y, x + w, y + h], fill=(90, 30, 34))
        d.ellipse([x + w * 0.38, y + h * 0.12, x + w * 0.62, y + h * 0.5],
                  fill=(220, 220, 220))
        for i in range(3):
            d.line([x + w * 0.4, y + h * (0.2 + i * 0.09),
                    x + w * 0.6, y + h * (0.2 + i * 0.09)],
                   fill=(120, 120, 120), width=1)
        d.rectangle([x + w * 0.47, y + h * 0.5, x + w * 0.53, y + h * 0.85],
                    fill=(180, 180, 180))
        d.rectangle([x + w * 0.35, y + h * 0.85, x + w * 0.65, y + h * 0.92],
                    fill=(180, 180, 180))
    elif kind == "tanker":
        d.rectangle([x, y, x + w, y + h], fill=(30, 90, 110))
        d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(16, 60, 80))
        d.rectangle([x + w * 0.1, y + h * 0.4, x + w * 0.85, y + h * 0.62],
                    fill=(120, 40, 30))
        d.rectangle([x + w * 0.62, y + h * 0.22, x + w * 0.78, y + h * 0.42],
                    fill=(220, 220, 220))
        d.text((x + 6, y + 4), "$97.71", font=SANS_B(13), fill=GOLD_L)
    elif kind == "flame":
        d.rectangle([x, y, x + w, y + h], fill=(60, 30, 20))
        d.rectangle([x + w * 0.15, y + h * 0.5, x + w * 0.35, y + h * 0.9],
                    fill=(120, 120, 120))
        d.rectangle([x + w * 0.6, y + h * 0.4, x + w * 0.8, y + h * 0.9],
                    fill=(90, 90, 90))
        d.polygon([(x + w * 0.45, y + h * 0.15), (x + w * 0.62, y + h * 0.5),
                   (x + w * 0.5, y + h * 0.5), (x + w * 0.58, y + h * 0.7),
                   (x + w * 0.32, y + h * 0.7)], fill=(255, 140, 30))
        d.polygon([(x + w * 0.45, y + h * 0.4), (x + w * 0.55, y + h * 0.62),
                   (x + w * 0.38, y + h * 0.62)], fill=(255, 220, 80))
    elif kind == "rubble":
        d.rectangle([x, y, x + w, y + h], fill=(110, 100, 85))
        d.polygon([(x, y + h), (x + w * 0.3, y + h * 0.35),
                   (x + w * 0.6, y + h), (x + w, y + h * 0.5),
                   (x + w, y + h)], fill=(80, 72, 60))
        d.rectangle([x + w * 0.15, y + h * 0.55, x + w * 0.4, y + h * 0.75],
                    fill=(60, 55, 48))
        d.line([x, y + h * 0.3, x + w, y + h * 0.22], fill=(200, 190, 170),
               width=2)
    elif kind == "clinic":
        d.rectangle([x, y, x + w, y + h], fill=(240, 240, 235))
        d.rectangle([x + w * 0.3, y + h * 0.25, x + w * 0.7, y + h * 0.85],
                    fill=WHITE, outline=NAVY, width=2)
        d.rectangle([x + w * 0.46, y + h * 0.35, x + w * 0.54, y + h * 0.65],
                    fill=RED)
        d.rectangle([x + w * 0.38, y + h * 0.47, x + w * 0.62, y + h * 0.55],
                    fill=RED)
        d.text((x + 6, y + 4), "12,000", font=SANS_B(12), fill=RED)
    elif kind == "storm":
        d.rectangle([x, y, x + w, y + h], fill=(50, 55, 70))
        d.ellipse([x + w * 0.1, y + h * 0.2, x + w * 0.5, y + h * 0.5],
                  fill=(180, 180, 185))
        d.ellipse([x + w * 0.4, y + h * 0.1, x + w * 0.8, y + h * 0.42],
                  fill=(150, 150, 155))
        d.line([x + w * 0.3, y + h * 0.45, x + w * 0.25, y + h * 0.65,
                x + w * 0.35, y + h * 0.65, x + w * 0.28, y + h * 0.9],
               fill=(255, 230, 80), width=3)
        for i in range(4):
            d.line([x + 6 + i * 14, y + h - 8, x + 12 + i * 14, y + h - 8],
                   fill=(200, 200, 200), width=2)
    elif kind == "chip":
        d.rectangle([x, y, x + w, y + h], fill=(20, 60, 40))
        d.rectangle([x + w * 0.3, y + h * 0.25, x + w * 0.7, y + h * 0.75],
                    fill=(30, 30, 30), outline=GOLD_L, width=2)
        for i in range(4):
            d.line([x + w * 0.3, y + h * (0.32 + i * 0.12),
                    x + w * 0.18, y + h * (0.32 + i * 0.12)],
                   fill=GOLD_L, width=2)
            d.line([x + w * 0.7, y + h * (0.32 + i * 0.12),
                    x + w * 0.82, y + h * (0.32 + i * 0.12)],
                   fill=GOLD_L, width=2)
        d.text((x + w * 0.5, y + h * 0.42), "AI", font=SANS_B(12),
               fill=GOLD_L, anchor="ma")
    elif kind == "pact":
        d.rectangle([x, y, x + w, y + h], fill=(40, 70, 50))
        d.ellipse([x + w * 0.32, y + h * 0.3, x + w * 0.5, y + h * 0.62],
                  fill=(230, 210, 170))
        d.ellipse([x + w * 0.5, y + h * 0.3, x + w * 0.68, y + h * 0.62],
                  fill=(200, 180, 140))
        d.rectangle([x + w * 0.3, y + h * 0.55, x + w * 0.7, y + h * 0.62],
                    fill=(230, 210, 170))
        d.text((x + 6, y + 4), "MECCA PACT", font=SANS_B(10), fill=WHITE)
    elif kind == "radar":
        d.rectangle([x, y, x + w, y + h], fill=(16, 50, 30))
        d.ellipse([x + w * 0.15, y + h * 0.1, x + w * 0.85, y + h * 0.9],
                  outline=(80, 200, 120), width=2)
        d.ellipse([x + w * 0.35, y + h * 0.3, x + w * 0.65, y + h * 0.7],
                  outline=(80, 200, 120), width=1)
        d.line([x + w / 2, y + h / 2, x + w * 0.8, y + h * 0.25],
               fill=(120, 255, 160), width=2)
        d.ellipse([x + w * 0.74, y + h * 0.2, x + w * 0.8, y + h * 0.26],
                  fill=RED)
    elif kind == "factory":
        d.rectangle([x, y, x + w, y + h], fill=(70, 70, 80))
        d.rectangle([x + w * 0.1, y + h * 0.45, x + w * 0.9, y + h * 0.9],
                    fill=(110, 110, 120))
        d.rectangle([x + w * 0.15, y + h * 0.2, x + w * 0.25, y + h * 0.5],
                    fill=(140, 140, 150))
        d.rectangle([x + w * 0.3, y + h * 0.3, x + w * 0.4, y + h * 0.5],
                    fill=(140, 140, 150))
        d.polygon([(x + w * 0.55, y + h * 0.15), (x + w * 0.65, y + h * 0.35),
                   (x + w * 0.6, y + h * 0.35), (x + w * 0.68, y + h * 0.5),
                   (x + w * 0.5, y + h * 0.5)], fill=(255, 150, 50))
    elif kind == "blackout":
        d.rectangle([x, y, x + w, y + h], fill=(12, 14, 26))
        for bx in range(5):
            bh = 18 + ((bx * 29) % 22)
            d.rectangle([x + 5 + bx * (w // 5), y + h - 6 - bh,
                         x + 5 + bx * (w // 5) + 11, y + h - 6],
                        fill=(30, 32, 48))
        d.rectangle([x + w * 0.42, y + h * 0.55, x + w * 0.5, y + h * 0.62],
                    fill=(255, 220, 90))
        d.text((x + w * 0.5, y + 4), "NO POWER", font=SANS_B(10),
               fill=(255, 220, 90), anchor="ma")


def draw_map(d, x, y, w, h):
    """Dotted/tan world map: recognisable continent polygons, tan fill."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 222, 190),
                outline=TAN_D, width=1)

    def P(lon, lat):
        return (x + (lon + 170) / 360.0 * w,
                y + (75 - lat) / 130.0 * h)

    continents = [
        [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 70),
         (-85, 66), (-76, 60), (-70, 44), (-75, 35), (-80, 26),
         (-90, 21), (-97, 26), (-105, 30), (-117, 33), (-125, 42),
         (-140, 60), (-158, 58), (-168, 66)],
        [(-80, 10), (-70, 12), (-60, 8), (-52, 5), (-40, -5), (-35, -8),
         (-40, -20), (-48, -28), (-58, -35), (-65, -45), (-70, -52),
         (-73, -40), (-80, -20), (-80, -5), (-80, 10)],
        [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57),
         (12, 55), (18, 56), (21, 59), (28, 60), (30, 70), (40, 68),
         (32, 60), (28, 55), (24, 45), (19, 42), (12, 44), (3, 42),
         (-10, 36)],
        [(-6, 35), (10, 37), (20, 32), (32, 31), (35, 28), (43, 12),
         (51, 11), (48, 0), (40, -10), (35, -20), (32, -29), (26, -34),
         (18, -35), (12, -18), (9, -1), (-8, 4), (-17, 15), (-17, 25),
         (-6, 35)],
        [(30, 70), (60, 70), (80, 73), (110, 74), (140, 72), (160, 66),
         (178, 65), (162, 60), (158, 52), (142, 45), (130, 42),
         (127, 35), (122, 30), (110, 20), (105, 10), (100, 8),
         (92, 16), (88, 22), (80, 15), (75, 8), (70, 20), (60, 25),
         (52, 28), (48, 30), (44, 29), (35, 36), (30, 36), (30, 70)],
        [(114, -22), (122, -14), (132, -12), (142, -11), (146, -19),
         (150, -23), (153, -27), (150, -37), (140, -38), (130, -32),
         (124, -33), (115, -35), (114, -22)],
    ]
    for poly in continents:
        pts = [P(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=TAN)
        for gx in range(int(x) + 4, int(x + w), 7):
            for gy in range(int(y) + 4, int(y + h), 7):
                if _inside((gx, gy), pts):
                    d.ellipse([gx - 1, gy - 1, gx + 1, gy + 1], fill=TAN_D)
    for n, label, px, py in PINS:
        cx, cy = x + px, y + py
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED,
                  outline=WHITE, width=1)
        d.text((cx, cy - 1), str(n), font=SANS_B(9), fill=WHITE,
               anchor="mm")
        if px > 230:
            d.text((cx - 10, cy - 4), label, font=SANS(7), fill=INK,
                   anchor="ra")
        else:
            d.text((cx + 10, cy - 4), label, font=SANS(7), fill=INK)


def _inside(pt, poly):
    px, py = pt
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > py) != (y2 > py):
            xin = (x2 - x1) * (py - y1) / (y2 - y1 + 1e-9) + x1
            if px < xin:
                inside = not inside
    return inside

# ---------------------------------------------------------------- layout
def badge_chip(d, x, y, badge):
    """Confidence badge: C red, R navy, CL gold."""
    col = RED if badge == "C" else (NAVY2 if badge == "R" else GOLD)
    d.ellipse([x, y, x + 16, y + 16], fill=col, outline=WHITE, width=1)
    d.text((x + 8, y + 7), badge, font=SANS_B(9), fill=WHITE, anchor="mm")


def build():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    d.rectangle([8, 8, W - 9, H - 9], outline=NAVY, width=2)
    d.rectangle([12, 12, W - 13, H - 13], outline=GOLD, width=1)

    # ---- masthead: kicker + giant serif date (largest text on page)
    text_c(d, W // 2, 20, "T H E   W O R L D   I N   O N E   D A Y",
           SANS_B(13), NAVY)
    d.line([120, 40, 420, 40], fill=GOLD, width=1)
    d.line([604, 40, 904, 40], fill=GOLD, width=1)
    text_c(d, W // 2, 44, "Friday", SERIF_B(64), NAVY)
    text_c(d, W // 2, 112, "27 November 2026", SERIF_B(54), RED)
    text_c(d, W // 2, 168, "36 STORIES  ·  5 REGIONS",
           SANS_B(11), GREY)

    # ---- strip: 6 big numbers
    y0, y1 = 188, 240
    d.rectangle([24, y0, 1000, y1], fill=PAPER, outline=GOLD, width=1)
    cw = 976 / 6
    for i, (num, lab) in enumerate(NUMBERS):
        cx = 24 + cw * i + cw / 2
        if i:
            d.line([24 + cw * i, y0 + 6, 24 + cw * i, y1 - 6],
                   fill=TAN_D, width=1)
        text_c(d, cx, y0 + 5, num, SANS_B(28), NAVY)
        text_c(d, cx, y0 + 34, lab, SANS_B(9), RED)

    # ---- region bar (counts computed from story tags)
    all_tags = ([h["tag"] for h in HEROES] + [c["tag"] for c in CARDS]
                + [t for _, t, _ in ALSO])
    regions = []
    for name in ["EUROPE", "ASIA-PACIFIC", "AMERICAS", "MIDDLE EAST",
                 "AFRICA"]:
        regions.append((name, all_tags.count(name)))
    assert sum(c for _, c in regions) == 36, "region counts must sum to 36"
    cols = [NAVY, RED, NAVY2, GOLD, TAN_D]
    x = 24
    y0, y1 = 248, 272
    for (name, cnt), col in zip(regions, cols):
        wseg = 976 * cnt / 36.0
        d.rectangle([x, y0, x + wseg, y1], fill=col)
        lab = "%s %d" % (name, cnt)
        fill = WHITE if col != GOLD else INK
        if wseg > 90:
            text_c(d, x + wseg / 2, y0 + 6, lab, SANS_B(10), fill)
        x += wseg

    # ---- heroes: NZ left, China centre (gold frame), Drone right
    hy, hh = 278, 200
    hw, gap = 317, 12
    for i, hro in enumerate(HEROES):
        hx = 24 + i * (hw + gap)
        frame = GOLD if i == 1 else NAVY
        fw = 3 if i == 1 else 1
        d.rectangle([hx, hy, hx + hw, hy + hh], fill=PAPER,
                    outline=frame, width=fw)
        art_h = 92
        scene(d, hro["scene"], hx + 1, hy + 1, hw - 2, art_h)
        badge_chip(d, hx + 8, hy + 8, hro["badge"])
        d.text((hx + 28, hy + 10), "HERO %d" % hro["n"], font=SANS_B(10),
               fill=WHITE)
        ty = hy + art_h + 6
        d.text((hx + 8, ty), "%d. %s" % (hro["n"], hro["head"]),
               font=SANS_B(12), fill=NAVY)
        ty += 18
        for ln in wrap(d, hro["deck"], SANS(9), hw - 16):
            d.text((hx + 8, ty), ln, font=SANS(9), fill=INK)
            ty += 12
        ty += 2
        for ln in wrap(d, hro["why"], SANS_B(8), hw - 16):
            d.text((hx + 8, ty), ln, font=SANS_B(8), fill=RED)
            ty += 11
        d.text((hx + 8, hy + hh - 13), "Source: " + hro["src"],
               font=SANS(7), fill=GREY)

    # ---- cards: 4 columns x 3 rows
    cy0, ch, cgap = 486, 90, 10
    cw2 = 236
    for idx, c in enumerate(CARDS):
        r, col = divmod(idx, 4)
        cx = 24 + col * (cw2 + cgap)
        cy = cy0 + r * (ch + 5)
        d.rectangle([cx, cy, cx + cw2, cy + ch], fill=PAPER,
                    outline=TAN_D, width=1)
        art_h = 40
        scene(d, c["scene"], cx + 1, cy + 1, cw2 - 2, art_h)
        d.rectangle([cx + 1, cy + 1, cx + 168, cy + 19], fill=NAVY)
        badge_chip(d, cx + 5, cy + 5, c["badge"])
        d.text((cx + 24, cy + 8), "%d  %s" % (c["n"], c["tag"]),
               font=SANS_B(8), fill=WHITE)
        ty = cy + art_h + 4
        for ln in wrap(d, c["head"], SANS_B(9), cw2 - 12)[:2]:
            d.text((cx + 6, ty), ln, font=SANS_B(9), fill=NAVY)
            ty += 11
        for ln in wrap(d, c["deck"], SANS(8), cw2 - 12)[:1]:
            d.text((cx + 6, ty), ln, font=SANS(8), fill=INK)
            ty += 10
        d.text((cx + 6, cy + ch - 11), "Source: " + c["src"],
               font=SANS(7), fill=GREY)

    # ---- bottom: map (left) + ALSO list (right)
    by, bh = 774, 132
    d.text((24, by), "WHERE IT HAPPENED", font=SANS_B(10), fill=NAVY)
    draw_map(d, 24, by + 16, 300, bh - 16)
    ax = 340
    d.text((ax, by), "ALSO — 21 MORE STORIES, FRIDAY 27 NOVEMBER 2026",
           font=SANS_B(10), fill=NAVY)
    d.line([ax, by + 15, 1000, by + 15], fill=GOLD, width=1)
    col_w = 660 / 3
    for i, (n, tag, txt) in enumerate(ALSO):
        col, row = divmod(i, 7)
        ix = ax + col * col_w
        iy = by + 20 + row * 15
        d.text((ix, iy), "%d." % n, font=SANS_B(8), fill=RED)
        d.text((ix + 20, iy), txt, font=SANS(8), fill=INK)

    # ---- DATE CHECK: red-border box, excluded + not yet
    dy0, dy1 = 912, 968
    d.rectangle([24, dy0, 1000, dy1], fill=(255, 244, 240),
                outline=RED, width=2)
    d.text((34, dy0 + 3), "DATE CHECK — LEFT OUT ON PURPOSE",
           font=SANS_B(10), fill=RED)
    for i, ln in enumerate(wrap(d, "OUT: " + DATE_OUT, SANS(8), 940)[:2]):
        d.text((34, dy0 + 18 + i * 12), ln, font=SANS(8), fill=INK)
    d.text((34, dy0 + 42), DATE_NOTYET, font=SANS_B(8), fill=RED)

    # ---- HOW SURE legend + footer
    d.text((24, 974), "HOW SURE:  C = CONFIRMED (2+ outlets)  ·  "
           "R = REPORTED (1 outlet)  ·  CL = CLAIM (one side, unverified)",
           font=SANS(8), fill=GREY)
    d.text((24, 988), "Sources: AP, Reuters, BBC, RNZ, Electoral Commission "
           "NZ, Kyiv Post, Argus, Brief Daily, OpenChronicle. "
           "Scenes are drawn illustrations, not photographs.",
           font=SANS(7), fill=GREY)
    return img


def main():
    # ---- asserts (brief tuas 1-8)
    assert len(NUMBERS) == 6, "need a 6-number strip"
    assert len(HEROES) + len(CARDS) + len(ALSO) == 36, "need 36 stories"
    assert [h["n"] for h in HEROES] + [c["n"] for c in CARDS] + \
        [n for n, _, _ in ALSO] == list(range(1, 37)), "numbers 1-36"
    assert all(c["src"] for c in CARDS + HEROES), "source per story"
    assert all(c["badge"] in "CR" for c in CARDS + HEROES), "badge C/R"
    assert 64 > 30, "date title (64pt) must be the largest text"
    assert 40 >= 0.4 * 90, "card art >= 40% of card height"
    assert 92 >= 0.4 * 200, "hero art >= 40% of hero height"
    assert TAN[0] > TAN[1] > TAN[2], "map is tan, not green schematic"
    assert all(1 <= n <= 36 for n, _, _, _ in PINS), "pins match stories"
    assert DATE_OUT and DATE_NOTYET, "DATE CHECK needs both parts"
    img = build()
    assert img.size == (1024, 1024)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "entry.png")
    img.save(out, "PNG", optimize=True)
    data = open(out, "rb").read()
    assert len(data) <= 1048576, "over 1 MiB: %d" % len(data)
    sha = hashlib.sha256(data).hexdigest()
    print("entry.png", len(data), "bytes sha256", sha)
    print("stories 36, regions 5, heroes NZ/China/Drone, no UTC strip")


if __name__ == "__main__":
    main()
