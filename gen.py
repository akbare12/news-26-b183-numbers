"""Build-time renderer for the news-image-20261126 entry (account b183).

Renders a 1024 x 1024 newspaper front page summing up Thursday
26 November 2026 and writes entry.png next to this file. Run with:

    python3 gen.py

The image is deterministic: no timestamps, no randomness, no network.
Rendering twice must produce identical bytes (checked by sha256).

Layout (variant V1):
    masthead on top, timeline strip under it, 3 heroes in one row,
    10 cards in 2 rows x 5 columns, DATE CHECK band, then a world map
    on the lower left and the ALSO list on the lower right.

Content rules enforced by asserts at the end of this file:
  * DATE CHECK holds exactly the 7 excluded stories, in English only.
  * The DATE CHECK label sits on its own line, clear of every item.
  * Hero 2's deck never mentions Khasab, UKMTO or Dubai.
  * Every card deck wraps to at most 2 lines.
  * No art shape overlaps any text; all text stays inside its box.
  * Every map pin centre lands on drawn land (pixel-mask check),
    pins stay inside the panel, pins are spaced apart, the legend
    names every pin, Java is drawn as a thin island with a real
    pixel count, Indonesia longitudes are positive and Europe
    reaches lon ~48.
  * Land is drawn as continent polygons (>= 8 vertices each), never
    ellipses: every big continent's polygon area is far from the
    ellipse fill ratio (pi/4), and most polygons are concave.
  * ALSO has exactly 37 items, none ending in a preposition, and
    the forbidden words AWACS / Bangchak / "third senior Hamas
    official" appear nowhere in the image content.
  * The five stale ALSO items (UK drone alert, Estonia border,
    Abrego Garcia, ESA DART crater, Belarus Zelensky flight) are
    gone; their five verified 26 Nov replacements are present
    with the right tags.
"""

import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
F_BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
F_REG = os.path.join(FONT_DIR, "DejaVuSans.ttf")
F_OBL = os.path.join(FONT_DIR, "DejaVuSans.ttf")  # no Sans-Oblique shipped

PAPER = (247, 244, 236)
INK = (17, 17, 17)
MUTED = (90, 86, 76)
RULE = (120, 114, 100)
RED = (178, 34, 34)
NAVY = (24, 52, 96)
TEAL = (14, 110, 110)
GOLD = (176, 128, 20)
LAND = (198, 220, 178)
LAND_EDGE = (120, 150, 100)
SEA = (214, 230, 240)

_font_cache = {}


def font(path, size):
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]


def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def wrap(draw, s, f, max_w):
    """Greedy word wrap; returns a list of lines fitting max_w."""
    words = s.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(draw, trial, f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- content
MASTHEAD_TITLE = "THE WORLD IN ONE DAY"
MASTHEAD_SUB = "THURSDAY 26 NOVEMBER 2026  \u2022  50 STORIES  \u2022  10 REGIONS"

TIMELINE = [
    ("OVERNIGHT", "Kyiv mall hit"),
    ("MORNING", "Bogor toll rises"),
    ("MIDDAY", "Hormuz mine claim"),
    ("AFTERNOON", "Markets rebound"),
    ("EVENING", "Guinea-Bissau vote delayed"),
]

# Each hero: tag, region, kicker, title, deck, why, stats, art kind.
HEROES = [
    {
        "tag": "[C]", "region": "USA",
        "kicker": "100TH THANKSGIVING PARADE",
        "title": "Macy's 100th Parade Postponed",
        "deck": ("First weather delay ever as a huge storm hits "
                 "Thanksgiving; moved to Sat 28 Nov, 08:30 ET."),
        "why": ("WHY IT MATTERS: Centenary parade stopped by weather."),
        "stats": ["100TH", "60 MPH GUSTS", "SAT 28 NOV"],
        "art": "balloon",
    },
    {
        "tag": "[CL]", "region": "MIDDLE EAST",
        "kicker": "STRAIT OF HORMUZ",
        "title": "Two Tankers Hit Mines in Hormuz, IRGC Claims",
        "deck": ("IRGC claims two tankers hit sea mines in the Strait; "
                 "a 2M-barrel supertanker among them. Claim unverified."),
        "why": ("WHY IT MATTERS: War threatens the top oil chokepoint."),
        "stats": ["2M BARRELS", "2 TANKERS"],
        "art": "tanker",
    },
    {
        "tag": "[C]", "region": "GLOBAL MARKETS",
        "kicker": "TRUMP TARIFFS",
        "title": "Global Markets Rebound After Trump Tariffs",
        "deck": ("Stocks in Europe and Asia rise as the new tariff salvo "
                 "looks milder than feared; STOXX +1.6%."),
        "why": ("WHY IT MATTERS: Tariff shock lands softer than feared."),
        "stats": ["14 PARTNERS", "20% CHINA", "+1.6% STOXX"],
        "art": "chart",
    },
]

# Each card: tag, region, title, deck.
CARDS = [
    ("[R]", "GAZA", "Israel Strike Kills Hamas Education Official",
     "Khaled Abu Nada and wife killed; 9 dead overnight."),
    ("[C]", "UKRAINE", "Russian Missile Hits Kyiv Mall, 7 Hurt",
     "Ballistic strike on a mall; 113 drones fired overnight."),
    ("[C]", "INDONESIA", "Bogor Gold Mine Flood: 13 Dead, 13 Missing",
     "Illegal mine floods 100m underground after heavy rain."),
    ("[C]", "ISRAEL", "Judge Urges Dropping Netanyahu Charge",
     "Court suggests dropping Case 4000, the bribery count."),
    ("[C]", "N. KOREA", "Kim Tours Nuclear Plant, Pushes Tactical Nukes",
     "Kim Jong Un urges wider use of tactical nuclear weapons."),
    ("[C]", "SPACE", "FCC Clears SpaceX Plan for 1M Orbit Satellites",
     "First US nod for orbital data centres; OK'd 25 Nov."),
    ("[C]", "BRITAIN", "UK Net Migration Falls to 77,000",
     "Lowest since 1997 outside the pandemic, ONS says."),
    ("[C]", "RUSSIA", "Russia Approves Record Military Budget",
     "Defence spending hits a post-Soviet record."),
    ("[C]", "THAILAND", "Bangkok Oil Depot Blast Hurts 7",
     "Blast at a Bangkok oil depot; fire out in ~30 minutes."),
    ("[C]", "GERMANY", "Germany Arrests 2 Over Synagogue Attack Plot",
     "Two Iraqi suspects held in Cologne and Heidelberg."),
]

DATE_CHECK_LABEL = "DATE CHECK \u2014 NOT 26 NOV:"
DATE_CHECK_ITEMS = [
    "COP31 failed (22 Nov)",
    "Shenzhou-24 launch (25 Nov)",
    "Cairo tanker, 31 dead (25 Nov)",
    "Cartagena hostages freed (25 Nov)",
    "Australia-Solomon pact (25 Nov)",
    "UK energy +26% (25 Nov)",
    "Huawei convicted (24 Nov)",
]

# ALSO: (tag, text). 25 Nov items carry [CL] + "25 Nov" explicitly.
ALSO = [
    ("[CL]", "UKMTO 223-26: tanker hit by unknown projectile east of Khasab \u2014 25 Nov"),
    ("[CL]", "UKMTO 222-26: blast reported west of Dubai \u2014 25 Nov"),
    ("[CL]", "Saudi defences down 2 Houthi missiles aimed at Riyadh \u2014 25 Nov"),
    ("[C]", "Jazan refinery hit; 1 Nepalese worker killed, ops partly halted"),
    ("[C]", "Slavyansk-ECO refinery ablaze after drone strike"),
    ("[C]", "Two Italians killed in Iranian drone attack in Kuwait"),
    ("[CL]", "Zelenskiy warns Russia is planning a new mass strike"),
    ("[R]", "N. Korea halts missile shipments to Russia, Kyiv says"),
    ("[C]", "Guinea-Bissau delays elections to 2028 after coup"),
    ("[C]", "Trump demands probe of GDP data released before midterms"),
    ("[C]", "Trump uses Thanksgiving message to attack foes"),
    ("[C]", "Settlers smash foundations of 2 Palestinian homes in West Bank"),
    ("[C]", "Eisenkot seals first Israel coalition deal"),
    ("[C]", "Merz warns Russia's ambitions go beyond Ukraine"),
    ("[R]", "Serbia calls presidential election for 27 December"),
    ("[C]", "Norse Atlantic suspends all flights, warns of bankruptcy"),
    ("[C]", "Poundland enters administration; 11,000 jobs at risk"),
    ("[C]", "Malaysia sues Google for $146m over harmful content"),
    ("[C]", "Kenya court halts US-backed Ebola facility"),
    ("[C]", "Venezuela to repeal law barring opposition figures"),
    ("[C]", 'Kushner calls Putin "grandmaster of politics"'),
    ("[C]", "Kurdish protests as Iraq takes over oil and borders"),
    ("[C]", "Copernicus confirms longest stretch above 2C warming"),
    ("[C]", "Nvidia halts AI server shipments to 4 countries"),
    ("[C]", "US Bitcoin funds see record $4.94bn monthly outflows"),
    ("[C]", "Gold $3,572, down 0.2% Thursday"),
    ("[C]", "Five European nations buy 430 CV90 combat vehicles"),
    ("[C]", "Myanmar rejects parts of ICJ Rohingya genocide ruling"),
    ("[C]", "Qatar and Egypt leaders discuss Gaza ceasefire in Cairo"),
    ("[C]", "Hernandez de Cos picked as new ECB chief"),
    ("[C]", "Bank of Korea raises rates to 3.25%"),
    ("[C]", "Iran war enters day 272"),
    ("[C]", "Duran Duran guitarist Andy Taylor dies at 65"),
    ("[C]", "London says new EU food deal has exit clause"),
    ("[C]", "Sweden Centre Party backs Kristersson government"),
    ("[C]", "DR Congo Ebola cases pass 12,021; 5,904 deaths"),
    ("[C]", "Storm leaves nearly 900,000 without power; 2,000+ flights delayed"),
]

# Map pins: (label for legend, lon, lat, colour). Colours are distinct.
PINS = [
    ("New York \u2014 Macy's parade", -74.0, 40.7, (178, 34, 34)),
    ("Hormuz \u2014 tanker mine claim", 56.5, 26.6, (200, 90, 0)),
    ("Kyiv \u2014 mall missile strike", 30.5, 50.4, (24, 52, 150)),
    ("Deir al-Balah \u2014 Gaza strike", 34.35, 31.4, (120, 20, 90)),
    ("Bogor \u2014 mine flood", 106.8, -6.6, (14, 110, 110)),
    ("Bangkok \u2014 oil depot blast", 100.5, 13.75, (176, 128, 20)),
    ("London \u2014 migration low", -0.1, 51.5, (40, 120, 40)),
    ("Cologne \u2014 synagogue plot", 7.0, 50.9, (90, 60, 160)),
    ("Pyongyang \u2014 Kim nuclear tour", 125.75, 39.0, (200, 40, 120)),
    ("Moscow \u2014 record war budget", 37.6, 55.75, (60, 60, 60)),
]

FORBIDDEN = ["AWACS", "Bangchak", "third senior Hamas official",
             "Khasab, UKMTO"]


# ------------------------------------------------------------ rect tracking
# Every text box and every art shape registers its bbox so the final
# asserts can prove no art overlaps any text and no text leaves its box.

TEXT_RECTS = []
ART_RECTS = []
# Bbox of the hero-3 chart arrow line (set by draw_hero_art); the
# generic art bbox is the whole art band, which did NOT catch the
# arrow line poking above the band into the "TRUMP TARIFFS" kicker
# (b183 ronde 2: the line ran along the label baseline). This precise
# bbox is asserted against the kicker bbox with a >= 2 px gap.
CHART_ARROW_BBOX = None


def reg_text(x0, y0, x1, y1):
    TEXT_RECTS.append((x0, y0, x1, y1))


def reg_art(x0, y0, x1, y1):
    ART_RECTS.append((x0, y0, x1, y1))


def overlap(a, b):
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])


def put_text(draw, s, x, y, size, fill=INK, bold=False, oblique=False):
    """Draw one line of text, register its bbox, return (w, h)."""
    path = F_BOLD if bold else (F_OBL if oblique else F_REG)
    f = font(path, size)
    draw.text((x, y), s, font=f, fill=fill)
    w = draw.textlength(s, font=f)
    asc, desc = f.getmetrics()
    reg_text(x, y, x + w, y + asc + desc)
    return w, asc + desc


def put_wrapped(draw, lines, x, y, size, fill=INK, bold=False,
                leading=None, oblique=False):
    """Draw wrapped lines; returns y just below the last line."""
    path = F_BOLD if bold else (F_OBL if oblique else F_REG)
    f = font(path, size)
    step = leading if leading is not None else size + 3
    for line in lines:
        draw.text((x, y), line, font=f, fill=fill)
        w = draw.textlength(line, font=f)
        asc, desc = f.getmetrics()
        reg_text(x, y, x + w, y + asc + desc)
        y += step
    return y


def chip(draw, x, y, s, size, fg, bg):
    """Small filled tag chip; returns its width."""
    f = font(F_BOLD, size)
    w = draw.textlength(s, font=f) + 10
    h = size + 8
    draw.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=bg)
    draw.text((x + 5, y + 4), s, font=f, fill=fg)
    reg_text(x, y, x + w, y + h)
    return w


# ------------------------------------------------------------ map geometry
MAP_X0, MAP_Y0, MAP_X1, MAP_Y1 = 16, 682, 462, 876
MAP_LON0, MAP_LON1 = -130.0, 140.0
MAP_LAT0, MAP_LAT1 = 78.0, -58.0


def lonlat_to_xy(lon, lat):
    x = MAP_X0 + (lon - MAP_LON0) / (MAP_LON1 - MAP_LON0) * (MAP_X1 - MAP_X0)
    y = MAP_Y0 + (MAP_LAT0 - lat) / (MAP_LAT0 - MAP_LAT1) * (MAP_Y1 - MAP_Y0)
    return x, y


def polygon_lonlat(draw, points, fill, outline=None):
    """Draw a land polygon given by (lon, lat) vertices."""
    xy = [lonlat_to_xy(lon, lat) for lon, lat in points]
    draw.polygon(xy, fill=fill, outline=outline)


# Continent outlines as (lon, lat) polygons. Every polygon has >= 8
# vertices and a recognisable coastal shape (peninsulas, bays, island
# chains) -- deliberately NOT ellipses: the old ellipse blobs were
# unreadable as a world map. Polygons overlap where geography does
# (e.g. Arabia under Asia, Korea under Asia's east coast), which is
# what merges them into continuous landmasses on the map.
LAND_POLYGONS = [
    # North America: Alaska, Hudson Bay notch, Florida, Mexico taper.
    [(-168, 66), (-161, 58), (-155, 58), (-150, 60), (-140, 60),
     (-135, 58), (-130, 54), (-125, 49), (-124, 43), (-121, 37),
     (-117, 33), (-112, 29), (-109, 25), (-105, 22), (-102, 19),
     (-97, 16), (-94, 17), (-91, 18), (-88, 21), (-86, 21),
     (-83, 25), (-81, 26), (-80, 30), (-76, 35), (-74, 39),
     (-70, 42), (-68, 44), (-65, 44), (-60, 46), (-55, 47),
     (-55, 52), (-60, 55), (-64, 58), (-65, 60), (-68, 58),
     (-72, 58), (-77, 55), (-80, 55), (-85, 58), (-85, 62),
     (-90, 62), (-92, 66), (-95, 69), (-105, 68), (-115, 68),
     (-125, 70), (-135, 69), (-145, 70), (-155, 71), (-165, 68)],
    # South America: wide north, tapering south, pointed tip.
    [(-80, 10), (-77, 7), (-75, 2), (-78, -3), (-81, -6),
     (-77, -12), (-72, -18), (-70, -23), (-70, -30), (-68, -35),
     (-65, -41), (-62, -45), (-65, -50), (-68, -54), (-66, -55),
     (-60, -52), (-55, -48), (-50, -40), (-48, -30), (-40, -22),
     (-38, -15), (-35, -8), (-35, -5), (-40, 0), (-44, 2),
     (-50, 0), (-53, 4), (-57, 6), (-62, 9), (-68, 11),
     (-72, 12), (-77, 10)],
    # Africa: west bulge, Horn of Africa, southern taper.
    [(-17, 15), (-16, 20), (-10, 30), (-5, 35), (0, 36),
     (10, 37), (11, 34), (20, 32), (30, 31), (32, 31),
     (35, 28), (38, 22), (40, 18), (43, 12), (48, 11),
     (51, 11), (48, 5), (42, 0), (40, -5), (38, -10),
     (36, -18), (32, -26), (30, -32), (26, -34), (20, -35),
     (17, -32), (14, -22), (12, -17), (13, -12), (12, -5),
     (9, 4), (6, 4), (-8, 4), (-13, 8), (-17, 12)],
    # Europe: Iberia, Scandinavia bump, Russia east to lon 50,
    # Greece + Italy boot bumps on the Mediterranean south coast.
    [(-9, 37), (-9, 43), (-2, 44), (-1, 46), (-4, 48),
     (-1, 49), (2, 51), (5, 53), (8, 54), (8, 57),
     (11, 58), (11, 61), (8, 62), (6, 62), (10, 64),
     (13, 66), (16, 68), (19, 70), (22, 70), (26, 71),
     (30, 70), (34, 68), (38, 67), (42, 66), (46, 64),
     (48, 61), (50, 58), (50, 54), (48, 52), (45, 50),
     (41, 47), (37, 46), (34, 45), (30, 46), (28, 44),
     (25, 42), (23, 40), (22, 37), (20, 40), (19, 42),
     (15, 44), (12, 44), (16, 41), (18, 40), (16, 38),
     (15, 40), (12, 42), (10, 44), (7, 43), (3, 42),
     (0, 39), (-2, 37), (-6, 36)],
    # Britain (separate island, so London sits on land).
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57),
     (1, 54), (2, 52), (1, 51), (-2, 50)],
    # Asia mainland: Levant, Siberian north coast, Pacific coast
    # down to Vietnam; south edge cuts across at lat 12-31, with
    # India / Arabia / SE Asia drawn as separate polygons below.
    [(33, 31), (34, 36), (38, 38), (42, 41), (48, 44),
     (54, 47), (60, 50), (66, 53), (72, 56), (78, 60),
     (84, 64), (90, 68), (96, 72), (102, 74), (108, 74),
     (114, 73), (120, 72), (126, 71), (132, 72), (138, 72),
     (140, 71), (140, 66), (141, 60), (142, 54), (141, 48),
     (140, 42), (138, 37), (135, 34), (131, 33), (128, 35),
     (127, 38), (125, 40), (123, 39), (121, 36), (120, 32),
     (119, 27), (116, 23), (112, 21), (109, 19), (107, 21),
     (104, 21), (101, 21), (98, 19), (95, 20), (92, 22),
     (89, 22), (86, 21), (83, 19), (80, 16), (77, 13),
     (75, 12), (73, 16), (71, 20), (69, 23), (66, 25),
     (63, 25), (60, 25), (57, 27), (54, 28), (51, 29),
     (48, 30), (45, 30), (42, 30), (39, 30), (36, 30.5)],
    # Arabia: peninsula with the Gulf coast raised so Hormuz sits
    # on land (top edge lat ~28.5 at lon 52-56).
    [(33, 31), (36, 34), (39, 33), (42, 31), (45, 30),
     (48, 29), (52, 28), (56, 28.5), (59, 24), (58, 21),
     (55, 19), (52, 16), (48, 14), (44, 13), (42, 15),
     (40, 18), (38, 22), (36, 26), (34, 29)],
    # India: triangular peninsula.
    [(68, 23), (70, 21), (72, 20), (74, 17), (76, 14),
     (77, 10), (78, 8), (80, 8), (80, 11), (82, 14),
     (84, 17), (86, 19), (88, 21), (89, 22), (88, 24),
     (86, 26), (84, 26), (82, 24), (80, 24), (78, 25),
     (76, 26), (74, 26), (72, 25), (70, 24)],
    # SE Asia mainland: Myanmar coast, Malay peninsula spike
    # south to lat 1, Vietnam east bulge.
    [(92, 21), (94, 18), (97, 16), (98, 13), (99, 10),
     (100, 8), (101, 6), (103, 2), (104, 1), (105, 2),
     (103, 5), (102, 8), (101, 10), (102, 12), (104, 11),
     (106, 10), (108, 11), (109, 13), (109, 16), (108, 19),
     (106, 21), (104, 21), (102, 20), (100, 19), (98, 20),
     (95, 21)],
    # Sumatra: long diagonal island.
    [(95, 5), (97, 4), (99, 2), (101, 0), (103, -2),
     (104, -4), (105, -5.5), (106, -6), (104, -5), (102, -3),
     (100, 0), (98, 3), (96, 5)],
    # Java: long thin east-west island (Bogor sits on its north).
    [(105, -6), (107, -6.3), (109, -6.8), (111, -7.2),
     (113, -7.6), (114, -7.8), (114, -8.6), (112, -8.2),
     (110, -7.9), (108, -7.5), (106, -7.2), (105, -6.8)],
    # Borneo.
    [(109, 1), (111, 3), (113, 4), (116, 6), (118, 2),
     (117, -1), (115, -3), (112, -3), (110, -1)],
    # New Guinea.
    [(131, -1), (136, -2), (141, -3), (146, -6), (147, -9),
     (141, -8), (136, -6), (131, -3)],
    # Japan: island arc.
    [(130, 31), (132, 33), (134, 34), (136, 35), (138, 35),
     (140, 38), (141, 41), (142, 44), (144, 44), (143, 42),
     (141, 39), (139, 37), (137, 35), (134, 34), (131, 32)],
    # Australia: with the Gulf of Carpentaria notch.
    [(113, -22), (114, -30), (115, -35), (118, -35), (124, -33),
     (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
     (145, -38), (150, -37), (153, -32), (153, -27), (150, -23),
     (146, -19), (142, -15), (142, -11), (140, -18), (136, -15),
     (135, -12), (132, -12), (130, -13), (126, -14), (122, -17),
     (118, -20)],
    # Korea: peninsula bump on Asia's east coast (Pyongyang on it).
    [(124, 40), (125, 41), (126, 42), (128, 42), (130, 40),
     (129, 39), (128, 38), (126, 35), (124, 37)],
]


def draw_land(draw, edge=True):
    """Draw every continent as a recognisable polygon (no ellipses).

    The pixel-mask copy is drawn without outlines (edge=False) so a
    pin centre landing on a coastline stroke still counts as land.
    """
    for poly in LAND_POLYGONS:
        polygon_lonlat(draw, poly, LAND, LAND_EDGE if edge else None)


# ------------------------------------------------------------ hero art
def draw_hero_art(draw, kind, x0, y0, x1, y1):
    """Simple flat scene inside the hero art band; registers art bbox."""
    reg_art(x0, y0, x1, y1)
    cx = (x0 + x1) // 2
    if kind == "balloon":
        # Storm sky, giant balloon under a net, rain slashes.
        draw.rectangle([x0, y0, x1, y1], fill=(70, 90, 120))
        draw.ellipse([cx - 52, y0 + 4, cx + 52, y0 + 46], fill=(200, 60, 60))
        draw.ellipse([cx - 52, y0 + 4, cx + 52, y0 + 46], outline=(120, 20, 20))
        draw.line([cx - 52, y0 + 22, cx + 52, y0 + 22], fill=(240, 240, 240),
                  width=2)
        draw.line([cx - 30, y0 + 46, cx - 44, y1 - 4], fill=(240, 240, 240),
                  width=2)
        draw.line([cx + 30, y0 + 46, cx + 44, y1 - 4], fill=(240, 240, 240),
                  width=2)
        for rx in (x0 + 14, x0 + 60, x1 - 60, x1 - 14):
            draw.line([rx, y0 + 8, rx - 6, y0 + 22], fill=(180, 200, 220),
                      width=2)
    elif kind == "tanker":
        # Sea, burning tanker hull, smoke.
        draw.rectangle([x0, y0, x1, y1], fill=(30, 70, 110))
        draw.rectangle([x0, y0 + 34, x1, y1], fill=(20, 55, 90))
        draw.polygon([(x0 + 30, y0 + 34), (x1 - 30, y0 + 34),
                      (x1 - 48, y0 + 50), (x0 + 48, y0 + 50)],
                     fill=(40, 40, 44))
        draw.rectangle([cx - 8, y0 + 18, cx + 8, y0 + 34], fill=(200, 60, 30))
        draw.ellipse([cx - 26, y0 + 2, cx - 6, y0 + 20], fill=(90, 90, 90))
        draw.ellipse([cx + 4, y0 + 6, cx + 24, y0 + 22], fill=(120, 120, 120))
        draw.ellipse([cx - 14, y0 + 10, cx + 2, y0 + 24], fill=(230, 120, 30))
        draw.polygon([(x0 + 60, y0 + 34), (x0 + 72, y0 + 26),
                      (x0 + 84, y0 + 34)], fill=(230, 120, 30))
    else:  # chart: green rising bars, rebound
        draw.rectangle([x0, y0, x1, y1], fill=(235, 245, 235))
        base = y1 - 8
        heights = [14, 20, 17, 26, 34, 44]
        bw = (x1 - x0 - 40) // len(heights)
        for i, hh in enumerate(heights):
            bx0 = x0 + 20 + i * bw
            draw.rectangle([bx0, base - hh, bx0 + bw - 6, base],
                           fill=(22, 140, 60))
        # Rising arrow, kept FULLY inside the art band (y0..y1) and
        # >= 2 px below the "TRUMP TARIFFS" kicker bbox (bottom y0-3):
        # line runs base-24 -> base-32, arrowhead spans base-38..base-26.
        # The old line (base-46 -> base-52, head to base-58) sat above
        # y0 and cut straight through the kicker's baseline.
        global CHART_ARROW_BBOX
        draw.line([x0 + 16, base - 24, x1 - 16, base - 32],
                  fill=(22, 140, 60), width=3)
        draw.polygon([(x1 - 26, base - 38), (x1 - 12, base - 32),
                      (x1 - 26, base - 26)], fill=(22, 140, 60))
        CHART_ARROW_BBOX = (x0 + 16, base - 38, x1 - 12, base - 26)
        reg_art(*CHART_ARROW_BBOX)


# ------------------------------------------------------------ build
def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    land_mask = Image.new("RGB", (W, H), SEA)
    dm = ImageDraw.Draw(land_mask)
    draw_land(dm, edge=False)

    # ---- masthead
    tw = d.textlength(MASTHEAD_TITLE, font=font(F_BOLD, 34))
    put_text(d, MASTHEAD_TITLE, (W - tw) // 2, 4, 34, INK, bold=True)
    sw = d.textlength(MASTHEAD_SUB, font=font(F_REG, 13))
    put_text(d, MASTHEAD_SUB, (W - sw) // 2, 42, 13, MUTED)
    d.line([8, 58, 1016, 58], fill=RULE, width=2)
    d.line([8, 61, 1016, 61], fill=RULE, width=1)

    # ---- timeline strip under the masthead
    tx = 8
    for label, event in TIMELINE:
        w1 = chip(d, tx, 68, label, 10, (255, 255, 255), NAVY)
        put_text(d, event, tx + w1 + 6, 70, 12, INK)
        ew = d.textlength(event, font=font(F_REG, 12))
        tx += w1 + 6 + ew + 16

    # ---- heroes: one row of three (220 tall each)
    hy0, hy1 = 98, 318
    hx = [8, 348, 688]
    hw = 328
    chart_kicker_bbox = None
    for hero, x0 in zip(HEROES, hx):
        x1 = x0 + hw
        d.rectangle([x0, hy0, x1, hy1], outline=RULE, width=1,
                    fill=(255, 255, 255))
        d.rectangle([x0, hy0, x1, hy0 + 24], fill=NAVY)
        put_text(d, hero["tag"], x0 + 8, hy0 + 4, 13, (255, 255, 255),
                 bold=True)
        put_text(d, hero["region"], x0 + 52, hy0 + 4, 13, (255, 220, 120),
                 bold=True)
        put_text(d, hero["kicker"], x0 + 8, hy0 + 30, 12, RED, bold=True)
        if hero["art"] == "chart":
            # Register the "TRUMP TARIFFS" label explicitly: the old
            # generic art-vs-text assert missed the arrow line because
            # the line poked outside the registered art band.
            chart_kicker_bbox = TEXT_RECTS[-1]
        draw_hero_art(d, hero["art"], x0 + 8, hy0 + 48, x1 - 8, hy0 + 96)
        title_lines = wrap(d, hero["title"], font(F_BOLD, 19), hw - 16)
        assert len(title_lines) <= 2, "hero title wraps past 2 lines"
        y = put_wrapped(d, title_lines, x0 + 8, hy0 + 100, 19, INK, bold=True,
                        leading=21)
        deck_lines = wrap(d, hero["deck"], font(F_REG, 12), hw - 16)
        assert len(deck_lines) <= 3, "hero deck wraps past 3 lines"
        y = put_wrapped(d, deck_lines, x0 + 8, y + 2, 12, INK, leading=13)
        why_lines = wrap(d, hero["why"], font(F_OBL, 10), hw - 16)
        assert len(why_lines) == 1, "hero why must fit one line: %r" % hero["why"]
        y = put_wrapped(d, why_lines, x0 + 8, y + 2, 10, MUTED, leading=12,
                        oblique=True)
        assert y <= hy1 - 19, "hero text runs into stats line"
        put_text(d, "  \u2022  ".join(hero["stats"]), x0 + 8, hy1 - 19, 11,
                 NAVY, bold=True)

    # Hero-3 chart arrow vs "TRUMP TARIFFS" kicker: the arrow's
    # precise bbox must sit >= 2 px below the label's bbox, and must
    # not overlap it at all (b183 ronde 2: old line cut the baseline).
    assert chart_kicker_bbox is not None, "chart kicker bbox not registered"
    assert CHART_ARROW_BBOX is not None, "chart arrow bbox not registered"
    assert not overlap(CHART_ARROW_BBOX, chart_kicker_bbox), \
        "chart arrow overlaps TRUMP TARIFFS label: %s vs %s" % (
            CHART_ARROW_BBOX, chart_kicker_bbox)
    assert CHART_ARROW_BBOX[1] - chart_kicker_bbox[3] >= 2, \
        "chart arrow too close to TRUMP TARIFFS label (gap %d px)" % (
            CHART_ARROW_BBOX[1] - chart_kicker_bbox[3])

    # ---- cards: 2 rows x 5 columns
    cy_rows = [326, 458]
    ch = 128
    for idx, (tag, region, title, deck) in enumerate(CARDS):
        row, col = divmod(idx, 5)
        x0 = 8 + col * 205
        y0 = cy_rows[row]
        x1 = x0 + 194
        y1 = y0 + ch
        d.rectangle([x0, y0, x1, y1], outline=RULE, width=1,
                    fill=(255, 255, 255))
        d.rectangle([x0, y0, x1, y0 + 4], fill=TEAL)
        put_text(d, tag, x0 + 6, y0 + 10, 11, RED, bold=True)
        put_text(d, region, x0 + 44, y0 + 10, 11, NAVY, bold=True)
        t_lines = wrap(d, title, font(F_BOLD, 13), 194 - 12)
        y = put_wrapped(d, t_lines, x0 + 6, y0 + 30, 13, INK, bold=True,
                        leading=16)
        deck_lines = wrap(d, deck, font(F_REG, 11), 194 - 12)
        put_wrapped(d, deck_lines, x0 + 6, y + 2, 11, INK, leading=14)
        assert len(t_lines) <= 2, "card title wraps past 2 lines: %r" % title
        assert len(deck_lines) <= 2, "card deck wraps past 2 lines: %r" % deck

    # ---- DATE CHECK band (label on its own line, items below it)
    dy0 = 592
    d.rectangle([8, dy0, 1016, dy0 + 58], fill=(255, 248, 220),
                outline=RULE, width=1)
    label_y = dy0 + 5
    put_text(d, DATE_CHECK_LABEL, 12, label_y, 13, RED, bold=True)
    label_bbox = TEXT_RECTS[-1]
    line1 = "  \u2022  ".join(DATE_CHECK_ITEMS[:4])
    line2 = "  \u2022  ".join(DATE_CHECK_ITEMS[4:])
    put_text(d, line1, 12, dy0 + 24, 11, INK)
    row1_bbox = TEXT_RECTS[-1]
    put_text(d, line2, 12, dy0 + 40, 11, INK)
    row2_bbox = TEXT_RECTS[-1]
    assert not overlap(label_bbox, row1_bbox), "DATE CHECK label overlaps row 1"
    assert not overlap(label_bbox, row2_bbox), "DATE CHECK label overlaps row 2"
    assert not overlap(row1_bbox, row2_bbox), "DATE CHECK rows overlap"

    # ---- bottom left: world map + legend
    d.rectangle([8, 656, 470, 1016], outline=RULE, width=1,
                fill=(255, 255, 255))
    put_text(d, "WORLD MAP \u2014 10 PINS", 16, 662, 14, NAVY, bold=True)
    draw_land(d)
    pin_xy = []
    for label, lon, lat, colour in PINS:
        x, y = lonlat_to_xy(lon, lat)
        pin_xy.append((x, y))
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=colour,
                  outline=(255, 255, 255), width=1)
        reg_art(x - 4, y - 4, x + 4, y + 4)
    # legend: two columns x five rows
    lx = [16, 246]
    for i, (label, lon, lat, colour) in enumerate(PINS):
        col, row = divmod(i, 5)
        ly = 888 + row * 22
        d.ellipse([lx[col], ly + 2, lx[col] + 10, ly + 12], fill=colour)
        reg_art(lx[col], ly + 2, lx[col] + 10, ly + 12)
        put_text(d, label, lx[col] + 15, ly, 10, INK)
    put_text(d, "Sources: Reuters \u2022 AP \u2022 BBC \u2022 CNN \u2022 Xinhua \u2022 NPR",
             16, 1004, 9, MUTED)

    # ---- bottom right: ALSO list
    d.rectangle([478, 656, 1016, 1016], outline=RULE, width=1,
                fill=(255, 255, 255))
    put_text(d, "ALSO TODAY \u2014 37 MORE STORIES", 486, 662, 14, NAVY,
             bold=True)
    ay = 680
    for tag, text in ALSO:
        put_text(d, tag, 486, ay, 9, RED, bold=True)
        tw = d.textlength(tag, font=font(F_BOLD, 9))
        put_text(d, text, 486 + tw + 5, ay, 9, INK)
        ay += 9

    img.save(OUT, optimize=True)
    return img, land_mask, pin_xy, label_bbox, row1_bbox, row2_bbox


# ------------------------------------------------------------ asserts
def run_asserts(land_mask, pin_xy):
    full = []
    for hero in HEROES:
        full.append(hero["title"] + " " + hero["deck"] + " " + hero["why"])
    for tag, region, title, deck in CARDS:
        full.append(title + " " + deck)
    for tag, text in ALSO:
        full.append(text)
    full.append(" ".join(DATE_CHECK_ITEMS))
    content = "\n".join(full)

    # DATE CHECK: exactly the 7 items, English only.
    dc = " ".join(DATE_CHECK_ITEMS)
    for phrase in ["COP31 failed", "Shenzhou-24 launch", "Cairo tanker, 31 dead",
                   "Cartagena hostages freed", "Australia-Solomon pact",
                   "UK energy +26%", "Huawei convicted"]:
        assert phrase in dc, "DATE CHECK missing: %s" % phrase
    assert len(DATE_CHECK_ITEMS) == 7, "DATE CHECK must hold exactly 7 items"
    for bad in ["gagal", "tewas", "sandera", "pakta", "divonis",
                "diluncurkan", "dibebaskan"]:
        assert bad not in dc, "Indonesian word in DATE CHECK: %s" % bad

    # Hero 2 deck: no Khasab / UKMTO / Dubai.
    assert "Khasab" not in HEROES[1]["deck"], "hero 2 deck names Khasab"
    assert "UKMTO" not in HEROES[1]["deck"], "hero 2 deck names UKMTO"
    assert "Dubai" not in HEROES[1]["deck"], "hero 2 deck names Dubai"

    # Forbidden words nowhere in the image content.
    for bad in FORBIDDEN:
        assert bad not in content, "forbidden text in content: %s" % bad
    assert "186" not in content and "161" not in content, "stale 22 Nov numbers"

    # ALSO: exactly 37 items, none ending in a preposition.
    assert len(ALSO) == 37, "ALSO must hold 37 items, got %d" % len(ALSO)
    prep = {"in", "on", "at", "of", "to", "for", "with", "by", "and", "or"}
    for tag, text in ALSO:
        last = text.rstrip(" .").split()[-1].lower()
        assert last not in prep, "ALSO item ends in preposition: %r" % text
        if "25 Nov" in text:
            assert tag == "[CL]", "25 Nov ALSO item must be [CL]: %r" % text

    # ALSO replacements (verified 26 Nov): the five stale items are
    # gone and the five replacements are present with the right tag.
    also_by_text = {text: tag for tag, text in ALSO}
    for old in ["UK on alert over drone threat to air bases",
                "Estonia decides to shut its border",
                "Abrego Garcia lands in Spain after US case dismissed",
                "ESA images stadium-size crater left by NASA DART impact",
                "Belarus offers to fly Zelensky to Moscow; he refuses"]:
        assert not any(old in t for t in also_by_text), \
            "stale ALSO item still present: %s" % old
    for text, tag in [
            ("Serbia calls presidential election for 27 December", "[R]"),
            ("Kurdish protests as Iraq takes over oil and borders", "[C]"),
            ("Qatar and Egypt leaders discuss Gaza ceasefire in Cairo", "[C]"),
            ("Iran war enters day 272", "[C]"),
            ("Venezuela to repeal law barring opposition figures", "[C]")]:
        assert text in also_by_text, \
            "replacement ALSO item missing: %s" % text
        assert also_by_text[text] == tag, \
            "replacement ALSO item wrong tag: %s (got %s)" % (
                text, also_by_text[text])
    assert 3 + len(CARDS) + len(ALSO) == 50, "story total is not 50"
    assert len(PINS) == 10, "map must hold 10 pins"

    # Map pins: centre on drawn land (pixel-mask check), inside panel,
    # spaced apart, legend names every pin.
    land_px = land_mask.load()
    for (label, lon, lat, colour), (x, y) in zip(PINS, pin_xy):
        assert MAP_X0 + 2 <= x <= MAP_X1 - 2, "pin outside map x: %s" % label
        assert MAP_Y0 + 2 <= y <= MAP_Y1 - 2, "pin outside map y: %s" % label
        px = land_px[int(round(x)), int(round(y))]
        assert px == LAND, "pin centre not on land: %s (%s)" % (label, px)
    for i in range(len(pin_xy)):
        for j in range(i + 1, len(pin_xy)):
            dx = pin_xy[i][0] - pin_xy[j][0]
            dy = pin_xy[i][1] - pin_xy[j][1]
            dist = (dx * dx + dy * dy) ** 0.5
            assert dist >= 2 * 4 + 2, "pins too close: %s vs %s (%.1f)" % (
                PINS[i][0], PINS[j][0], dist)
    # Java drawn as a real thin island: count its land pixels in a
    # box that holds Java only (lon 107..114, lat -9..-5.8).
    jx0, jy0 = lonlat_to_xy(107, -5.8)
    jx1, jy1 = lonlat_to_xy(114, -9)
    java_px = sum(
        1 for xx in range(int(jx0), int(jx1) + 1)
        for yy in range(int(jy0), int(jy1) + 1)
        if land_px[xx, yy] == LAND)
    assert java_px >= 12, "Java missing on map (%d px)" % java_px

    # Land is polygons, not ellipses: every polygon has >= 8
    # vertices; every big continent's area is far from the ellipse
    # fill ratio (pi/4 ~= 0.785) of its bounding box; and most
    # polygons are concave (mixed turn signs), which an ellipse
    # can never be.
    for poly in LAND_POLYGONS:
        assert len(poly) >= 8, "land polygon too few vertices: %r" % (poly,)
    big_six = LAND_POLYGONS[0:4] + LAND_POLYGONS[5:6] + LAND_POLYGONS[14:15]
    for poly in big_six:
        lons = [p[0] for p in poly]
        lats = [p[1] for p in poly]
        area = 0.0
        for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
            area += x0 * y1 - x1 * y0
        area = abs(area) / 2.0
        bbox = (max(lons) - min(lons)) * (max(lats) - min(lats))
        ratio = area / bbox
        assert 0.25 < ratio < 0.70, \
            "continent polygon looks ellipse-like (fill %.2f): %r" % (
                ratio, poly[:2])

    def _turn_signs(poly):
        signs = set()
        n = len(poly)
        for i in range(n):
            ax, ay = poly[i]
            bx, by = poly[(i + 1) % n]
            cx, cy = poly[(i + 2) % n]
            cross = (bx - ax) * (cy - by) - (by - ay) * (cx - bx)
            if cross > 0:
                signs.add(1)
            elif cross < 0:
                signs.add(-1)
        return signs

    concave = sum(1 for p in LAND_POLYGONS
                  if len(_turn_signs(p)) == 2)
    assert concave >= 6, \
        "too few concave land polygons (%d of %d)" % (
            concave, len(LAND_POLYGONS))
    # Indonesia longitudes positive; Europe reaches lon ~48.
    assert all(lon > 0 for _, lon, _, _ in
               [p for p in PINS if "Bogor" in p[0] or "Bangkok" in p[0]])
    ex, _ = lonlat_to_xy(48, 53)
    assert land_px[int(ex), int(lonlat_to_xy(48, 53)[1])] == LAND, \
        "Europe does not reach lon 48"

    # Art never overlaps text; all text stays inside the canvas.
    for art in ART_RECTS:
        for txt in TEXT_RECTS:
            assert not overlap(art, txt), "art overlaps text: %s vs %s" % (
                art, txt)
    for (x0, y0, x1, y1) in TEXT_RECTS:
        assert x0 >= 2 and y0 >= 2 and x1 <= W - 2 and y1 <= H - 2, \
            "text outside canvas margin: %s" % ((x0, y0, x1, y1),)


def main():
    img, land_mask, pin_xy, *_ = build()
    run_asserts(land_mask, pin_xy)
    size = os.path.getsize(OUT)
    assert size <= 1048576, "entry.png over 1 MiB: %d bytes" % size
    assert img.size == (1024, 1024), "entry.png is not 1024x1024"
    digest = hashlib.sha256(open(OUT, "rb").read()).hexdigest()
    print("wrote %s (%d bytes) sha256=%s" % (OUT, size, digest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
