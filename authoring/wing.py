"""Sheet composition for the architectural issue and its consultant backgrounds."""

from bays import CORE, HALL, PITCH, RUN, Unit, guest, units, wall

INDEX = {
    "G001": "INDEX AND PROJECT NOTES",
    "A204": "FOURTH FLOOR PLAN",
    "A405": "ENLARGED UNIT PLANS",
    "A305": "LEVEL 5 CEILING PLAN",
    "A611": "FRAME AND WALL TYPES",
    "M205": "LEVEL 5 PIPING OVERLAY",
    "A205": "FIFTH FLOOR PLAN",
    "A701": "ROOM FINISH SCHEDULE",
    "SK09": "INTERIOR REVISIONS",
    "EX4": "RECORD PRINT - LEVEL 4",
}
EIGHTH = '1/8" = 1\'-0"'
QUARTER = '1/4" = 1\'-0"'
NOTES = [
    "REFER TO G001 FOR GENERAL REQUIREMENTS AND ABBREVIATIONS.",
    "FIELD VERIFY EXISTING COLUMN AND SLAB EDGE LOCATIONS PRIOR TO LAYOUT.",
    "HOLD CORRIDOR WIDTH. NOTIFY DESIGNER WHERE EXISTING WORK CONFLICTS.",
    "REFER TO WALL TYPES FOR PARTITION BUILD-UP AND REQUIRED RATINGS.",
    "MAINTAIN CONTINUITY OF SOUND BATTS AT DEVICES AND ACCESS PANELS.",
    "FRAME HEADS TO DECK. PROVIDE SLIP CONNECTIONS AT METAL TRACK.",
    "ALIGN FACE OF NEW FINISH AT RETURNS TO EXISTING WINDOW MULLIONS.",
    "GUEST UNIT PLANS ARE OPPOSITE HAND WHERE INDICATED ON OVERALL PLAN.",
    "PROVIDE BLOCKING AT CURTAIN POCKET AND FULL HEIGHT CASEWORK.",
    "SEAL PIPE PENETRATIONS AT FLOOR AND BOTH FACES OF DEMISING WALLS.",
    "SET OUT SHOWER DRAINS WITH PLUMBING PRIOR TO FLOOR PLACEMENT.",
    "DOOR MARK TO MATCH UNIT SERVED UNLESS SPECIFICALLY NOTED OTHERWISE.",
    "PARTITION AND OPENING DIMENSIONS ARE TO AXIS AND ROUGH JAMB RESP.",
    "FURNISHINGS SHOWN FOR CLEARANCE ONLY. REFER TO INTERIOR PACKAGE.",
    "PROTECT EXISTING CORES AND EGRESS PATHS THROUGHOUT ALTERATION.",
    "FLOOR FINISH TRANSITIONS AT CENTER OF CLOSED LEAF. SEE FINISH LIST.",
]
KEYS = [
    "RECESSED EXTINGUISHER CABINET. KEEP RATED BACK.",
    "SERVICE RISER. COORDINATE CLEAR INSIDE DIMENSIONS.",
    "RETAIN CONCRETE PIER. FUR OUT FLUSH BOTH SIDES.",
    "CONTINUOUS HANDRAIL WITH RETURN AT LANDING.",
    "WALL MOUNTED GLASS AND STONE SPLASH AT LAVATORY.",
    'WINDOW STOOL TO RETURN 2" EACH SIDE OF FRAME.',
    "NEW LINEN SHELVES ON ADJUSTABLE STANDARDS.",
    "BACKING FOR FUTURE GRAB BARS AT TUB END WALL.",
    "MAINTAIN CLEAR TURNING CIRCLE AT ROLL-IN SHOWER.",
    "WALL STOP ON BACKING. ALIGN WITH LEVER.",
    "OFFSET SHAFT LINER AT HEAD OF SERVICE DOOR.",
    "COORDINATE WALL BOX FOR ACCESS CONTROL READER.",
]


def frame(p, code):
    p.box(52, 43, 2930, 2074, 1.7)
    p.box(57, 48, 2920, 2064, 0.38)
    for i in range(12):
        x = 52 + 244 * i
        for y, dy in [(43, 1), (2117, -1)]:
            p.l(x, y, x, y + dy * 14, 0.75)
            p.txt(x + 122, y + (-14 if dy > 0 else 7), 12 - i, 6, "mid")
    for i, c in enumerate("ABCDEFGH"):
        y = 43 + i * 259
        p.txt(39, y + 119, c, 7, "mid")
        p.l(52, y, 68, y)
    for u, v in [(30, 31), (2995, 31), (30, 2129), (2995, 2129)]:
        p.l(u - 11, v, u + 11, v)
        p.l(u, v - 11, u, v + 11)
        p.round(u, v, 6)
    p.txt(
        75,
        25,
        "PLOT  04/18/26   16:28     /    ARCH E1   42 X 30     /    2418    /    "
        + code
        + "    /    MONO CTB    /    FULL SIZE   1:1",
        5.5,
    )
    p.txt(2996, 194, "VERIFY ORIGINAL SCALE   -   ONE INCH AT FULL SIZE", 6, angle=90)
    p.l(2997, 98, 2997, 170, 1.6)
    for v in range(98, 171, 9):
        p.l(2991, v, 3002, v)
    with p.view(2778, 48):
        p.box(0, 0, 199, 2064, 1.6)
        p.l(4, 0, 4, 2064, 0.43)
        for y in (92, 160, 237, 360, 783, 1164, 1356, 1530, 1801, 1960):
            p.l(0, y, 199, y, 1.32)
            p.l(4, y + 3, 199, y + 3, 0.33)
        p.txt(13, 63, "SHEET NO.", 6)
        p.txt(95, 19, code, 32, "mid", bold=True, limit=140)
        p.tag(179, 24, 2, 12, 3)
        p.txt(13, 142, "SHEET TITLE", 6)
        p.txt(13, 113, INDEX[code], 10, bold=True, limit=173)
        for j, (k, v) in enumerate(
            [
                ("JOB NO.", "24-18"),
                ("DATE", "04.18.26"),
                ("SCALE", "AS NOTED"),
                ("DRAWN / CHK", "TR / JD"),
            ]
        ):
            y = 218 - j * 16
            p.txt(12, y, k, 6.2)
            p.txt(110, y, v, 7)
            p.l(4, y - 4, 199, y - 4, 0.34)
        p.l(101, 160, 101, 237, 0.5)
        p.txt(12, 340, "ISSUED FOR", 6)
        p.txt(13, 310, "PRICING SET", 13, bold=True)
        p.txt(13, 284, "ADDENDUM NO. 2", 10)
        p.txt(13, 252, "NOT FOR CONSTRUCTION", 8)
        with p.view(14, 370, angle=90):
            p.table(
                0,
                0,
                [38, 76, 236, 54],
                [
                    ("NO.", "DATE", "REVISION / ISSUE", "BY"),
                    ("02", "04.18.26", "INTERIOR COORDINATION - SK09", "JD"),
                    ("01", "03.11.26", "PRICING COMMENTS", "TR"),
                    ("00", "02.27.26", "ISSUE FOR REVIEW", "TR"),
                ]
                + [("", "", "", "")] * 7,
                16,
                6.4,
                3,
            )
        p.txt(48, 803, "LODGING ALTERATIONS", 17, angle=90, bold=True)
        p.txt(80, 803, "EAST GUEST WING", 12, angle=90)
        p.txt(161, 803, "ARCHITECTURAL   /   PACKAGE 03", 8, angle=90)
        p.txt(13, 1338, "SEAL", 6)
        p.round(100, 1253, 62, 0.42, None, 0.45)
        p.round(100, 1253, 58, 0.36, None, 0.45)
        p.txt(100, 1250, "PRELIMINARY", 8, "mid", angle=24, g=0.32)
        p.txt(13, 1511, "KEY PLAN    /    NTS", 6.5)
        keyplan(p, 17, 1412, 0.62)
        for i, label in enumerate(
            ["INTERIORS", "MECHANICAL / ELECTRICAL", "STRUCTURAL"]
        ):
            y = 1768 - 84 * i
            p.txt(14, y + 11, label, 6)
            p.l(8, y + 5, 195, y + 5, 0.47)
            p.txt(15, y - 16, "COORDINATION SET   " + str(i + 1), 7, bold=True)
            p.txt(15, y - 31, "REFER TO DISCIPLINE INDEX", 6)
            p.txt(15, y - 44, "FOR SCOPE OF WORK", 6)
        p.txt(16, 1932, "DESIGN AND DOCUMENTATION", 7)
        p.txt(16, 1886, "STUDY   02", 16, bold=True)
        p.txt(16, 1856, "GUEST FLOOR PROTOTYPE", 7.4)
        p.txt(16, 1839, "SYNTHETIC ISSUE SET", 7.4)
        for j in range(5):
            p.poly(
                [
                    (18 + j * 8, 1979),
                    (18 + j * 8, 2013),
                    (54 + j * 8, 2043),
                    (54 + j * 8, 2011),
                ],
                1.7,
            )
        p.txt(100, 2018, "PLAN", 14, bold=True)
        p.txt(100, 1995, "STUDIES", 14, bold=True)


def keyplan(p, x, y, s):
    with p.view(x, y, s):
        p.poly(
            [
                (0, 6),
                (54, 6),
                (54, -34),
                (90, -34),
                (90, 0),
                (233, 0),
                (233, 9),
                (250, 9),
                (250, 31),
                (233, 31),
                (233, 40),
                (90, 40),
                (90, 93),
                (35, 93),
                (35, 62),
                (54, 62),
                (54, 37),
                (0, 37),
                (0, 6),
            ],
            1.35,
        )
        p.box(90, 0, 143, 40, 1.2)
        p.hatch(90, 0, 143, 40, 5, 0.84, 0)
        p.l(35, 79, 70, 79)
        p.l(70, 79, 70, -34)
        p.l(219, 40, 219, 80)
        p.txt(226, 72, "N", 9)
        p.poly([(213, 59), (219, 84), (219, 64)], 0.82, 0)
        p.l(219, 84, 225, 59)


def notes(p, x, y, title, rows, width=414):
    p.l(x, y, x + width, y, 1.4)
    p.txt(x + 5, y - 18, title, 10, bold=True)
    p.l(x, y - 25, x + width, y - 25, 0.6)
    for j, text in enumerate(rows):
        v = y - 41 - 16 * j
        p.txt(x + 4, v, f"{j + 1:02}.", 6.5)
        p.txt(x + 28, v, text, 6.35, limit=width - 33)
    p.l(x, v - 10, x + width, v - 10, 0.85)


def stair(p):
    wall(p, 0, 0, 168, False, 10)
    wall(p, 0, 240, 168, False, 10)
    wall(p, 0, 0, 240, True, 10)
    wall(p, 168, 0, 240, True, 8, (12, 48, "door"))
    for x in (17, 89):
        p.box(x, 55, 62, 130, 1)
        for i in range(1, 12):
            p.l(x, 55 + i * 11, x + 62, 55 + i * 11, 0.73)
        for off in (4, 58):
            p.l(x + off, 43, x + off, 201, 1.35)
    p.l(48, 58, 48, 205, 0.78)
    p.l(48, 205, 120, 205, 0.78)
    p.l(120, 205, 120, 76, 0.78)
    p.poly([(116, 88), (120, 72), (124, 88)], 0.6, 0)
    p.poly([(10, 107), (44, 120), (49, 113), (52, 123), (82, 134)], 1.2)


def lift_bank(p):
    for i in range(3):
        x = i * 108
        wall(p, x, 168, 108, True, 10)
        wall(p, x, 168, 108, False, 10, (31, 77, "sliding"))
        wall(p, x, 276, 108, False, 10)
        p.box(x + 11, 183, 86, 78, 0.98)
        p.box(x + 13, 185, 82, 74, 0.54)
        p.l(x + 14, 186, x + 94, 258, 0.47)
        p.l(x + 14, 258, x + 94, 186, 0.47)
        for offset in (7, 101):
            p.box(x + offset - 3, 212, 6, 15, 0.73, 0)
        p.box(x + 31, 172, 46, 11, 0.73)
        p.box(x + 27, 214, 54, 17, 0.46, 1)
        p.txt(x + 54, 219, "ELEV. " + str(i + 1), 7, "mid")
    wall(p, 324, 168, 108, True, 10)


def core(p):
    for x, s, i in [(-168, 1, 1), (RUN + 168, -1, 2)]:
        with p.view(x, 0, s, 1):
            stair(p)
            p.box(11, 8, 30, 39, 0.8)
            p.round(26, 27, 9, 0.75)
            p.round(26, 27, 6, 0.75)
        p.txt(x + 84 * s, 26, "EXIT STAIR " + str(i), 8, "mid")
        p.txt(x + 48 * s, 65, "UP", 7, "mid")
        p.txt(x + 120 * s, 65, "DN", 7, "mid")
    with p.view(CORE[0], 0):
        lift_bank(p)
        wall(p, 0, 420, 324, False, 12, (76, 248, "window"))
        wall(p, 0, 72, 324, False, 8, (42, 282, "cased"))
        for x in (0, 293):
            p.box(x, 78, 31, 84, 0.77)
            p.hatch(x, 78, 31, 84, 8)
            p.box(x + 7, 96, 17, 42, 0.48, 1)
            p.txt(x + 19, 117, "MECH.", 7, "mid", angle=90)
        wall(p, 0, -348, 324, False, 12)
        wall(p, 0, 0, 174, False, 8, (62, 100, "door"))
        wall(p, 174, 0, 150, False, 8, (56, 92, "door"))
        wall(p, 174, -348, 348, True, 8)
        wall(p, 0, -162, 174, False, 8, (95, 131, "door"))
        wall(p, 174, -212, 150, False, 8, (11, 47, "door"))
        for i in range(6):
            p.box(11, -335 + i * 28, 25, 28, 0.65)
            p.box(136, -335 + i * 28, 28, 28, 0.65)
        for i in range(4):
            p.box(274, -199 + i * 45, 39, 43, 0.6)
            p.round(295, -177 + i * 45, 12, 0.5)
        for x, y, text in [
            (161, 119, "ELEV. LOBBY"),
            (158, 336, "LOW ROOF BELOW"),
            (87, -92, "HOUSEKEEPING"),
            (95, -245, "LINEN"),
            (231, -105, "ICE / VEND"),
            (253, -291, "ELEC."),
        ]:
            p.txt(x, y, text, 8, "mid")
    for x in (318, 820, 1730, 2227):
        p.txt(x, 32, "GUEST CORRIDOR", 7.8, "mid")
        p.l(x - 48, 27, x + 48, 27, 0.48)


def overall(p, level, ceiling=False):
    x, y = 372, 705
    grids = list(range(0, RUN + 1, 324))
    for j, d in enumerate(grids):
        u = x + 0.75 * d
        p.dash(u, 240, u, 1215)
        for v in (227, 1228):
            p.round(u, v, 13, 0.95)
            p.txt(u, v - 4, j + 1, 9, "mid")
    for k, d in zip("ABCD", (-348, 0, 72, 420)):
        v = y + 0.75 * d
        p.dash(120, v, 2570, v)
        for u in (107, 2583):
            p.round(u, v, 13, 0.95)
            p.txt(u, v - 4, k, 9, "mid")
    with p.view(x, y, 0.75):
        for unit in units(level):
            guest(p, unit, ceiling)
        core(p)
        for u in grids[1:-1]:
            for v in (-336, 408):
                p.box(u - 7, v - 7, 14, 14, 1, 0)
    for s, v in [(-1, 444), (1, 1020)]:
        windows = []
        for i in range(16):
            a = i * PITCH
            if i == 7:
                windows.extend([a, a + 76, a + 248] if s > 0 else [a])
            elif i != 8:
                windows.extend([a, a + 39, a + 123])
        p.dim(x, v + s * 37, windows + [RUN], tails=28 * s, h=5.9)
        p.dim(x, v + s * 62, range(0, RUN + 1, PITCH), tails=23 * s)
        p.dim(x, v + s * 87, grids, tails=23 * s)
        p.dim(x, v + s * 114, [0, RUN], tails=28 * s)
        for a in (548, 1411, 2159):
            p.section(a, v + s * 156, 3, "A312", 0 if s > 0 else 180)
            p.dash(a, v + s * 119, a, v - s * 73, (15, 4, 3, 4), 0.67)
        for a in (427, 968, 1675, 2253):
            p.poly([(a, v), (a + 18, v + 21 * s), (a + 48, v + 21 * s)], 0.42)
            p.tag(a + 55, v + 21 * s, "06", 8, 4)
    for u in (187, 2497):
        p.dim(u, 444, [0, 240, 348, 420, 528, 768], angle=90, tails=24)
        p.dim(u - 22, 444, [0, 348, 420, 768], angle=90, tails=22)
        p.dim(u - 44, 444, [0, 768], angle=90, tails=22)
    for u in (x + 486, x + 1458):
        p.section(u + 34, 732, "2", "A311", 90)
        p.dash(u + 72, 732, u + 251, 732, (23, 4, 3, 4), 0.78)
    p.dash(1100, 686, 1100, 1049, (27, 4, 2, 4), 1)
    p.dash(1100, 1049, 1226, 1049, (27, 4, 2, 4), 1)
    p.section(1100, 1049, 4, "A405", 90)
    for a, b, ref in [
        (386, 801, "02"),
        (787, 650, "11"),
        (1141, 846, "09"),
        (1548, 607, "09"),
        (2108, 813, "05"),
        (2322, 714, "04"),
    ]:
        p.poly([(a, b), (a - 14, b + 24), (a - 28, b + 24)], 0.48)
        p.round(a, b, 1, 0.4, 0)
        p.tag(a - 37, b + 24, ref, 9, 4)
    # Revision clouds around the changed finish extents, not the whole unit.
    if level == 5 and not ceiling:
        for i in (2, 12):
            for v in (472, 865):
                with p.view(x + i * 121.5, v):
                    p.pen(0.72)
                    for u in range(0, 121, 11):
                        p.arc(u, -6, u + 11, 6, 180, 180)
                        p.arc(u, 126, u + 11, 138, 0, 180)
                    for h in range(0, 132, 11):
                        p.arc(-6, h, 6, h + 11, 90, 180)
                        p.arc(115, h, 127, h + 11, -90, 180)
                    p.tag(-16, 113, "2", 11, 3)
    title = INDEX[("A3" if ceiling else "A2") + f"{level:02}"]
    p.caption(236, 137, 1, title + "   -   EAST WING", EIGHTH, 864)
    p.txt(1713, 149, "PLAN", 7)
    p.txt(1697, 138, "NORTH", 7)
    p.round(1660, 148, 22, 1)
    p.poly([(1649, 128), (1660, 185), (1660, 138)], 0.69, 0)
    p.poly([(1660, 185), (1671, 128), (1660, 138)], 0.85)
    for i in range(8):
        p.box(1892 + i * 36, 141, 36, 6, 0.8, i % 2)
    for i in (0, 1, 2, 4, 8):
        p.txt(1892 + i * 36, 128, str(i * 4) + "'", 6.5, "mid")
    p.txt(1892, 156, "GRAPHIC SCALE", 6.5)


def enlarged(p, unit, x, y, n, size=1.5):
    w = PITCH * size
    with p.view(x - unit.bay * w, y - HALL * size, size):
        guest(p, unit)
        if unit.bay not in (6, 15):
            wall(p, (unit.bay + 1) * PITCH, 72, 348, True, 8)
    p.dim(x, y + 370 * size, [0, 39, 123, 162], size, tails=12 * size)
    p.dim(x, y + 370 * size + 19, [0, 162], size, tails=17)
    p.dim(x - 27, y, [0, 68, 108, 348], size, 90, tails=25)
    p.dim(x - 45, y, [0, 348], size, 90, tails=18)
    acc = unit.kind == "KA"
    stations = [
        0,
        14,
        100 if acc else 92,
        112 if acc else 114,
        148 if acc else 150,
        162,
    ]
    if unit.hand < 0:
        stations = [162 - i for i in reversed(stations)]
    p.dim(x, y - 26 * size, stations, size, tails=-18 * size, h=5.7)
    for k, (v, label) in enumerate([(34, "10"), (112, "08"), (301, "06")]):
        u = x + w + 20 + (k % 2) * 20
        p.poly(
            [
                (x + w * 0.87, y + v * size),
                (u, y + v * size + 26),
                (u + 22, y + v * size + 26),
            ],
            0.55,
        )
        p.tag(u + 30, y + v * size + 26, label, 8, 4)
    p.caption(
        x - 12,
        y - 26 * size - 49,
        n,
        "TYPE " + unit.kind + "   /   GUEST UNIT",
        QUARTER if size == 1.5 else '1/2" = 1\'-0"',
        w + 82,
    )


def plan_sheet(p, level, ceiling=False):
    code = ("A3" if ceiling else "A2") + f"{level:02}"
    frame(p, code)
    overall(p, level, ceiling)
    if ceiling:
        notes(
            p,
            180,
            1990,
            "REFLECTED CEILING NOTES",
            [
                "MEASURE ALL HEIGHTS FROM FINISHED FLOOR.",
                "ALIGN FIXTURES WITH TILE CENTERLINES.",
                "COORDINATE RETURN GRILLES WITH SPRINKLER COVERAGE.",
                "GUEST ENTRY BULKHEAD AT 8 FT.-0 IN.",
                "REFER TO ELECTRICAL SERIES FOR SWITCHING AND CIRCUITS.",
            ],
        )
        for i in range(3):
            x = 951 + i * 374
            with p.view(x - i * 243, 1420 - HALL * 1.5, 1.5):
                guest(p, Unit(level, i, 1), True)
                wall(p, (i + 1) * 162, 72, 348, True, 8)
            p.caption(
                x, 1338, i + 2, "GUEST CEILING - TYPE " + str(i + 1), QUARTER, 257
            )
    else:
        for i, bay in enumerate((0, 2, 6 if level == 5 else 4)):
            enlarged(p, Unit(level, bay, 1), 199 + i * 409, 1425, i + 2)
        with p.view(1490, 1391, 1.5):
            lift_bank(p)
            p.txt(161, 133, "ELEVATOR LOBBY", 7, "mid")
            p.dash(-45, 168, 373, 168)
        p.dim(1490, 1854, [0, 108, 216, 324], 1.5, tails=41)
        p.dim(1490, 1874, [0, 324], 1.5, tails=20)
        p.dim(1456, 1643, [0, 108], 1.5, 90, tails=38)
        p.section(1733, 1899, 8, "A501")
        p.caption(1484, 1512, 5, "ELEVATOR CORE   /   PARTIAL PLAN", QUARTER, 510)
        p.txt(
            1490,
            1446,
            "NOTE: VERIFY HOISTWAY OPENINGS WITH APPROVED SHOP DRAWINGS.",
            6.5,
        )
        p.txt(1490, 1432, "SEE S300 SERIES FOR SHAFT WALL AND SLAB REINFORCING.", 6.5)
    notes(p, 2270, 2023, "PLAN NOTES", NOTES, 445)
    p.table(
        2270,
        1688,
        [43, 402],
        [("REF.", "KEYED NOTES   -   THIS SHEET")]
        + [(f"{i + 1:02}", s) for i, s in enumerate(KEYS)],
        18,
        6.5,
        4,
    )
    p.txt(2270, 1400, "UNIT TYPE SUMMARY", 8, bold=True)
    p.table(
        2270,
        1387,
        [49, 110, 63, 93, 130],
        [("TYPE", "DESCRIPTION", "QTY.", "HAND", "REFERENCE")]
        + [
            (k, name, sum(u.kind == k for u in units(level)), "AS SHOWN", "A405 / A701")
            for k, name in [
                ("K1", "KING"),
                ("Q2", "DOUBLE QUEEN"),
                ("KA", "ACCESSIBLE KING"),
            ]
        ],
        16,
        6.2,
        4,
    )
    keyplan(p, 2410, 184, 0.96)
    p.caption(2386, 106, 6, "AREA OF WORK", "NTS", 295)
