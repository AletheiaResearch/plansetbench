"""Sheet-space drafting. All formats use the same visible ink, never model objects."""

import itertools
from math import atan2, cos, degrees, dist, radians, sin

from fold import NOTICES, SCHEDULE
from reportlab.pdfbase.pdfmetrics import stringWidth

SIZE = (1600, 1100)
# ink, stroke in points, AutoCAD indexed colour
PENS = [
    ("#142d38", 2.1, 7),
    ("#213c47", 1.0, 7),
    ("#316e79", 0.8, 134),
    ("#839698", 0.7, 8),
    ("#b04929", 1.2, 22),
    ("#a0afb2", 0.55, 9),
]


class Sheet:
    def __init__(self, code, title, issue):
        self.code = code
        self.ink = []
        self.box(24, 24, 1552, 1052, 0)
        self.line(24, 99, 1576, 99, 0)
        self.line(1265, 24, 1265, 1076, 0)
        self.text(48, 60, title, 25, 0)
        self.text(
            48,
            39,
            "ALTERATIONS   /   FIELD COORDINATION SET     +     DIMENSIONS IN mm",
            11,
            2,
        )
        self.text(910, 62, "ISSUE   /   " + issue, 17, 4)
        self.text(910, 40, "CHECK ALL OPENINGS AGAINST DETAILS", 11)
        self.text(1288, 50, code, 34, 0)
        self.text(1442, 51, "REV  " + issue, 17, 4)
        self.text(1288, 1030, "FOLD   /   01", 25, 0)
        self.text(1288, 1005, "SYNTHETIC    +    STUDY SET", 12, 2)
        self.line(1265, 980, 1576, 980)
        self.notes(
            205,
            "DOCUMENT INDEX",
            [
                "A101    Lower plan",
                "A102    Upper plan",
                "A501    Heads / field notices",
                "A601    Room schedule",
            ],
        )

    def line(self, x, y, u, v, pen=1):
        self.ink.append(("LINE", pen, x, y, u, v))

    def dash(self, x, y, u, v, pen=3, step=10):
        count = max(1, round(dist((x, y), (u, v)) / step))
        for i in range(count):
            a, b = i / count, (i + 0.6) / count
            self.line(
                x + (u - x) * a, y + (v - y) * a, x + (u - x) * b, y + (v - y) * b, pen
            )

    def box(self, x, y, w, h, pen=1):
        self.line(x, y, x + w, y, pen)
        self.line(x, y + h, x + w, y + h, pen)
        self.line(x, y, x, y + h, pen)
        self.line(x + w, y, x + w, y + h, pen)

    def circle(self, x, y, r, pen=1):
        self.ink.append(("CIRCLE", pen, x, y, r))

    def text(self, x, y, value, size=12, pen=1, *, center=False, angle=0):
        if center:
            half = (
                stringWidth(value, "Helvetica-Bold" if pen == 0 else "Helvetica", size)
                / 2
            )
            x -= half * cos(radians(angle))
            y -= half * sin(radians(angle))
        self.ink.append(("TEXT", pen, x, y, size, angle, value))

    def notes(self, y, title, rows):
        self.text(1288, y, title, 14, 0)
        for i, row in enumerate(rows):
            self.text(1288, y - 22 * (i + 1), row, 13)


def xy(x, y):
    return 146 + x / 23, 240 + y / 23


def grids(s):
    for i, pos in enumerate([-1200, 6000, 13200, 20400, 25200]):
        x, _ = xy(pos, 0)
        s.dash(x, 172, x, 1018, 5, 17)
        s.circle(x, 1032, 14, 2)
        s.text(x, 1027, "ABCDE"[i], 14, 2, center=True)
    for i, pos in enumerate([-1200, 4800, 9600, 16800]):
        _, y = xy(0, pos)
        s.dash(76, y, 1250, y, 5, 17)
        s.circle(62, y, 14, 2)
        s.text(62, y - 5, str(i + 1), 14, 2, center=True)
        for easting in [-1200, 6000, 13200, 20400, 25200]:
            x, _ = xy(easting, 0)
            s.line(x - 6, y, x + 6, y, 0)
            s.line(x, y - 6, x, y + 6, 0)
            s.circle(x, y, 8, 2)
    s.notes(
        942,
        "CONTROL  /  EAST",
        ["A     -1200", "B      6000", "C    13200", "D    20400", "E    25200"],
    )
    s.notes(
        786,
        "CONTROL  /  NORTH",
        ["1     -1200", "2      4800", "3      9600", "4    16800"],
    )
    s.notes(
        655,
        "SETTING OUT",
        [
            "Crosses at grid intersections.",
            "Shared datum on both levels.",
            "Dimensions to wall axes.",
            "W1 exterior. W2 inside.",
            "Jambs to rough opening.",
        ],
    )
    s.notes(
        498,
        "SURVEY OVERLAY",
        [
            "Ghost partitions: strip out.",
            "OH = overhead, retain below.",
            "T marks: see head register.",
            "Check field notices on A501.",
        ],
    )
    s.line(1335, 288, 1335, 362, 0)
    s.line(1322, 329, 1335, 362, 0)
    s.line(1348, 329, 1335, 362, 0)
    s.text(1328, 372, "N", 17, 0)
    for i in range(3):
        s.box(1380 + 1000 / 23 * i, 298, 1000 / 23, 6, 2)
    for i, mark in enumerate(("0", "1", "2", "3 m")):
        s.text(1380 + 1000 / 23 * i, 280, mark, 11, 2, center=True)


def dimensions(s, upper):
    for y, points in [
        (
            147,
            [
                0,
                4800 if upper else 3800,
                7600,
                12000,
                15200 if upper else 17400,
                21600,
                24000,
            ],
        ),
        (
            991,
            [
                0,
                4000,
                7200,
                12400 if upper else 11800,
                16300 if upper else 15300,
                20400,
                24000,
            ],
        ),
        (
            211,
            [0, 900, 2700, 5200, 7000, 8000, 11600, 12600, 14700, 18200, 20600, 21600],
        ),
    ]:
        for a, b in itertools.pairwise(points):
            x, u = xy(a, 0)[0], xy(b, 0)[0]
            s.line(x, y, u, y, 2)
            s.text((x + u) / 2, y + 5, str(b - a), 11, 2, center=True)
        for p in points:
            x = xy(p, 0)[0]
            s.line(x - 4, y - 4, x + 4, y + 4, 1)
            s.line(x, y - 7, x, y + 19, 3)
    for x, points in [
        (117, [0, 3200, 6200, 8600, 11200, 14400, 15600]),
        (1227, [0, 3200, 5500, 6200, 8600, 12000, 15600]),
    ]:
        for a, b in itertools.pairwise(points):
            y, v = xy(0, a)[1], xy(0, b)[1]
            s.line(x, y, x, v, 2)
            s.text(x - 5, (y + v) / 2, str(b - a), 11, 2, center=True, angle=90)
        for p in points:
            y = xy(0, p)[1]
            s.line(x - 4, y - 4, x + 4, y + 4, 1)
            s.line(x - 6, y, x + 15, y, 3)


def survey(s, upper):
    # Survey ink: casework, chairs, loose tables, stairs and service risers.
    for x, y, n in [
        (300, 340, 2),
        (5250, 400, 2),
        (8100, 14200, 4),
        (12600, 14100, 3),
        (17800, 14100, 3),
        (18300, 800, 4),
        (12600, 1100, 3),
        (350, 3750, 2),
    ]:
        x, y = xy(x, y)
        for i in range(n):
            s.box(x + i * 35, y, 35, 24, 3)
            s.line(x + i * 35, y, x + (i + 1) * 35, y + 24, 5)
            s.line(x + (i + 1) * 35, y, x + i * 35, y + 24, 5)
    for x, y in [
        (18400, 9000),
        (21600, 10900),
        (19500, 4550),
        (8450, 9700),
        (13400, 4100),
        (5300, 1750),
    ]:
        x, y = xy(x, y)
        s.box(x, y, 58, 28, 3)
        for dx in (12, 43):
            for dy in (-11, 39):
                s.circle(x + dx, y + dy, 8, 3)
                s.line(x + dx - 7, y + dy, x + dx + 7, y + dy, 5)
    x, y = xy(450, 11000)
    s.box(x, y, 132, 128, 1)
    for i in range(1, 10):
        s.line(x, y + 10 * i, x + 132, y + 10 * i, 3)
    s.box(x + 62, y, 8, 94, 1)
    s.line(x + 30, y - 5, x + 30, y + 100)
    s.text(x + 18, y + 110, "DN" if upper else "UP", 10)
    for x, y in [(6450, 10400), (4400, 13400), (10200, 13200), (8900, 2000)]:
        x, y = xy(x, y)
        s.box(x, y, 17, 27, 3)
        s.circle(x + 8.5, y + 12, 6, 3)
    for p in [500, 3800, 8200, 12600, 16900, 20000]:
        x, y = xy(p, 7700)
        s.box(x, y, 13, 13, 3)
        s.line(x, y, x + 13, y + 13, 3)
        s.line(x, y + 13, x + 13, y, 3)
    # Similar dash cadence is intentional: lintels, bulkheads and demolition.
    for a, b in [
        ((150, 7240), (23500, 7240)),
        ((150, 7540), (23500, 7540)),
        ((15700, 6940), (15700, 10500)),
        ((17000, 13500), (21800, 13500)),
        ((8250, 1600), (8250, 6100)),
        ((4500, 1800), (7100, 1800)),
    ]:
        s.dash(*xy(*a), *xy(*b), 2, 9)
    s.text(*xy(2800, 7700), "OH 450 x 300    /    TO RISER", 11, 2)
    s.text(*xy(18000, 13630), "OH   +2700", 10, 2)
    for x in (3900 if upper else 4750, 14800 if upper else 15300):
        for offset in (0, 150):
            s.dash(*xy(x + offset, 150), *xy(x + offset, 6000), 3, 8)
        s.text(*xy(x - 120, 2100), "REMOVE", 10, 3, angle=90)
    for i, x in enumerate((3450, 11100, 18000, 22900)):
        a, b = xy(x, 5900)
        s.circle(a, b, 9, 3)
        s.line(a, b + 9, a, b + 34, 3)
        s.text(a, b - 3, str(7 + i), 9, 3, center=True)


def plan_sheet(plan):
    floor, _, keys, labels = plan
    upper = floor["level"] == "02"
    s = Sheet(
        "A1" + floor["level"], "PARTITION PLAN    /    LEVEL " + floor["level"], "C"
    )
    grids(s)
    dimensions(s, upper)
    survey(s, upper)
    for x, y, u, v, width in floor["walls"]:
        x, y = xy(x, y)
        u, v = xy(u, v)
        angle = atan2(v - y, u - x)
        dx, dy = -sin(angle) * width / 46, cos(angle) * width / 46
        # The two faces are broken independently at drafting seams.
        for k in (-1, 1):
            t = 0.31 if k < 0 else 0.63
            p, q = x + t * (u - x) + k * dx, y + t * (v - y) + k * dy
            s.line(x + k * dx, y + k * dy, p, q, 0)
            s.line(p, q, u + k * dx, v + k * dy, 0)
        for a, b in [(x, y), (u, v)]:
            s.line(a - dx, b - dy, a + dx, b + dy, 1)
        length = dist((x, y), (u, v))
        for i in range(4, int(length - 3), 7):
            a, b = x + i * cos(angle), y + i * sin(angle)
            s.line(
                a - dx - 3 * cos(angle),
                b - dy - 3 * sin(angle),
                a + dx + 3 * cos(angle),
                b + dy + 3 * sin(angle),
                3,
            )
    for opening, key in zip(floor["openings"], keys, strict=True):
        a, b, c, d = opening["span"]
        x, y = xy(a, b)
        u, v = xy(c, d)
        angle = atan2(v - y, u - x)
        dx, dy = -sin(angle), cos(angle)
        length = dist((x, y), (u, v))
        if key == "window":
            for k in (-3, 0, 3):
                s.line(x + k * dx, y + k * dy, u + k * dx, v + k * dy, 1)
            for k in (0.33, 0.67):
                p, q = x + k * (u - x), y + k * (v - y)
                s.line(p - dx * 5, q - dy * 5, p + dx * 5, q + dy * 5)
        elif key == "door":
            side = -1 if b in (6200, 3200) or a == 0 else 1
            if length > 70:
                length /= 2
                s.line(u, v, u, v + length, 0)
                s.ink.append(("ARC", 1, u, v, length, 90, 180))
            s.line(x, y, x + side * length * dx, y + side * length * dy, 0)
            start = degrees(angle) - (90 if side < 0 else 0)
            s.ink.append(("ARC", 1, x, y, length, start, start + 90))
        else:
            s.dash(x, y, u, v, 1, 9)
            p, q = (x + u) / 2, (y + v) / 2
            side = -1 if b == 6200 else 1
            tx, ty = p + dx * side * 28, q + dy * side * 28
            s.line(p, q, tx, ty - side * 10, 4)
            s.box(tx - 14, ty - 10, 28, 20, 4)
            s.text(tx, ty - 4, key, 12, 4, center=True)
    for key, (a, b) in labels.items():
        x, y = xy(a, b)
        s.circle(x, y, 16, 0)
        s.text(x, y - 6, key, 17, 0, center=True)
    # Survey correction mark, a superseded leader and a section cut.
    x, y = xy(21200, 2800)
    s.line(x, y, x + 35, y - 46, 4)
    s.text(x - 15, y - 60, "VERIFY SILL", 11, 4)
    s.line(x - 16, y - 62, x + 55, y - 48, 4)
    s.dash(705, 198, 705, 954, 3, 31)
    s.circle(705, 937, 14, 1)
    s.text(705, 933, "5", 12, 1, center=True)
    return s


def details():
    s = Sheet("A501", "OPENING DETAILS    /    FIELD NOTICES", "D")
    s.text(66, 1015, "01    /    Head register", 25, 0)
    s.text(
        66,
        981,
        "IDENTICAL DASHED PLAN SYMBOLS    +    CHECK PANEL AND TRACK IN SECTION",
        14,
        2,
    )
    for i, (ref, title, kind) in enumerate(
        [
            ("T1", "Painted reveal", "CASED"),
            ("T2", "Pocket track", "SLIDING"),
            ("T3", "Flush header", "CASED"),
            ("T4", "Face rail", "SLIDING"),
        ]
    ):
        x = 75 + i * 295
        s.text(x, 927, ref, 20, 4)
        s.text(x + 50, 927, title, 17, 0)
        s.box(x, 793, 74, 48, 0)
        s.box(x + 160, 793, 74, 48, 0)
        for u in (x, x + 160):
            for j in range(5):
                s.line(u + 10 * j, 793, u + 10 * j + 30, 841, 3)
        s.dash(x + 74, 817, x + 160, 817, 1, 9)
        s.box(x + 65, 742, 104, 15, 1)
        s.line(x + 73, 757, x + 73, 779, 2)
        s.line(x + 161, 757, x + 161, 779, 2)
        if kind == "SLIDING":
            shift = 14 if i == 1 else 53
            s.box(x + 65 + shift, 632, 16, 99, 0)
            s.circle(x + 73 + shift, 736, 5)
            s.line(x + 81 + shift, 650, x + 154 + shift, 650, 2)
        else:
            s.dash(x + 73, 632, x + 73, 742, 2)
            s.dash(x + 161, 632, x + 161, 742, 2)
        s.text(x, 590, kind, 15, 0)
        s.text(
            x,
            564,
            "Head only / no leaf" if kind == "CASED" else "Leaf stowed / track above",
            14,
        )
    s.line(24, 525, 1265, 525, 0)
    s.text(66, 474, "02    /    Site instruction 17", 25, 0)
    s.text(66, 440, "REV D     +     REPLACES LISTED SCHEDULE CELLS ONLY", 14, 4)
    for i, text in enumerate(NOTICES):
        y = 398 - 37 * i
        s.text(66, y, f"17.{i + 1}", 14, 2)
        s.text(133, y, text, 16)
        s.line(66, y - 9, 700, y - 9, 5)
    s.box(760, 134, 458, 320)
    s.text(790, 414, "03    /    Graphic key", 19, 0)
    for i, text in enumerate(
        [
            "Window   /   mullions",
            "Door   /   single or paired",
            "OH duct   /   no opening",
            "Removed wall   /   omit",
        ]
    ):
        y = 358 - i * 60
        s.text(942, y - 4, text, 15)
        if i == 0:
            for k in (-4, 0, 4):
                s.line(799, y + k, 906, y + k)
            s.line(853, y - 8, 853, y + 8)
        elif i == 1:
            s.line(832, y - 18, 832, y + 20, 0)
            s.ink.append(("ARC", 1, 832, y - 18, 38, 0, 90))
        else:
            for k in (-4, 4):
                s.dash(799, y + k, 906, y + k, i)
    s.notes(
        930,
        "WALL BUILD-UPS",
        [
            "W1    Envelope 300 mm",
            "W2    Partition 150 mm",
            "Width includes linings.",
            "Heavy hatched pair = wall.",
        ],
    )
    s.notes(
        775,
        "OPENING LIMITS",
        [
            "Measure full gap on axis.",
            "One span per framed unit.",
            "Ignore individual mullions.",
            "Leaf swing not scheduled.",
        ],
    )
    s.notes(
        590,
        "FIELD ORDER",
        [
            "D supersedes B and C.",
            "Keep local plan marks.",
            "Apply SI 17 after expanding",
            "the base schedule on A601.",
        ],
    )
    s.box(1277, 253, 287, 212, 4)
    s.notes(
        436,
        "SI 18   /   PLAN CHANGES",
        [
            "02: Move J's east wall 300 mm",
            "east. Trim the K/L return.",
            "Keep jambs fixed. Recalculate",
            "areas on this level only.",
            "01: Move T4 at F 450 mm west.",
            "Retain the full clear width.",
            "Make good vacated wall.",
        ],
    )
    return s


def schedule():
    s = Sheet("A601", "ROOM AND FINISH SCHEDULE", "B")
    s.text(66, 1005, "01    /    Base register", 25, 0)
    s.text(
        66,
        969,
        "REV B     +     SUPERSEDED IN PART    /    REFER TO A501 BEFORE ISSUE",
        14,
        4,
    )
    xs = [64, 184, 322, 582, 706, 844, 1104, 1228]
    for x in xs:
        s.line(x, 226, x, 914, 0 if x in (64, 706, 1228) else 3)
    for i in range(17):
        s.line(64, 914 - 43 * i, 1228, 914 - 43 * i, 0 if i in (0, 2, 16) else 3)
    for x, text in [(198, "LEVEL   /   01"), (720, "LEVEL   /   02")]:
        s.text(x, 885, text, 15, 0)
    for i, row in enumerate(
        [
            ("KEY", "NUMBER", "USE", "FIN.", "NUMBER", "USE", "FIN."),
            *[(key, *values) for key, values in SCHEDULE.items()],
        ]
    ):
        for x, text in zip(xs, row):
            s.text(x + 14, 842 - i * 43, text, 16, 2 if i == 0 else 0 if x == 64 else 1)
    s.text(
        66,
        180,
        "-    Carry the same column from Level 01 at this mark, before applying any field changes.",
        17,
    )
    s.text(
        66,
        140,
        "Do not propagate later edits between storeys. Area takeoff by recipient. Use gross room axes.",
        15,
        2,
    )
    s.notes(
        930,
        "FINISH LEGEND",
        [
            "C1    Loop carpet",
            "E1    Resin screed",
            "R2    Rubber tile",
            "S3    Honed stone",
        ],
    )
    s.notes(
        779,
        "SCOPE",
        [
            "Include circulation and stair.",
            "Count stair on both levels.",
            "Round areas to 0.01 m2.",
            "Ignore furniture footprints.",
        ],
    )
    s.notes(
        619,
        "REVISIONS",
        [
            "A     Coordination draft",
            "B     Transfer upper uses",
            "C     Partition plans only",
            "D     SI 17 / see A501",
        ],
    )
    return s
