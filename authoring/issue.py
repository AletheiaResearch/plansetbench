"""Companion sheets to the guest wing plans, plotted at full paper size."""

from bays import TYPES, Unit, bath, units, wall
from wing import INDEX, KEYS, NOTES, enlarged, frame, keyplan, notes


def cover(p):
    frame(p, "G001")
    p.txt(183, 1893, "LODGING ALTERATIONS", 53, bold=True)
    p.l(175, 1857, 2680, 1857, 2.5)
    p.txt(185, 1803, "EAST GUEST WING    /    PRICING PACKAGE 03", 24)
    p.txt(2680, 1803, "ADDENDUM   02      04.18.26", 18, "right")
    keyplan(p, 325, 1002, 3.8)
    p.caption(286, 753, 1, "AREA OF ALTERATION   -   LEVELS 04 AND 05", "NTS", 990)
    p.txt(1660, 1514, "SHEET INDEX", 15, bold=True)
    p.table(
        1660,
        1490,
        [91, 320, 96, 96, 96],
        [("SHEET", "DESCRIPTION", "02/27", "03/11", "04/18")]
        + [
            (
                code,
                title,
                "-" if code in ("SK09", "EX4") else "X",
                "-" if code == "SK09" else "X",
                "X" if code in ("A205", "G001", "SK09") else "-",
            )
            for code, title in INDEX.items()
        ],
        26,
        9,
        5,
    )
    notes(
        p,
        1660,
        1100,
        "COORDINATION AND SEQUENCE",
        [
            "ISSUE DATES IN INDEX INDICATE CHANGED SHEETS. RETAIN PRIOR SHEETS WHERE NO CHANGE IS SHOWN.",
            "DRAWINGS FORM A SINGLE SET. REFER TO LATEST SKETCHES FOR CHANGES TO BASE WORK.",
            "MECHANICAL BACKGROUNDS AND RECORD PRINTS FOR REFERENCE ONLY. SEE ARCHITECTURAL FOR LAYOUT.",
            "WORK IN OCCUPIED AREAS REQUIRES PRIOR APPROVAL. SUBMIT PHASING PLAN BEFORE MOBILIZATION.",
            "DO NOT SCALE REDUCED PRINTS. FIGURED DIMENSIONS TAKE PRECEDENCE.",
            "SEE DOOR SET LIST FOR HARDWARE. ALLOW FOR ADJUSTMENTS TO EXISTING DOOR CLOSERS.",
        ],
        699,
    )
    notes(p, 178, 532, "GENERAL NOTES", NOTES, 493)
    notes(p, 797, 532, "ARCHITECTURAL KEYNOTES", KEYS, 453)
    p.table(
        1660,
        532,
        [80, 190, 80, 190],
        [
            ("ABBR.", "DESCRIPTION", "ABBR.", "DESCRIPTION"),
            ("ACT", "ACOUSTIC CEILING TILE", "HM", "HOLLOW METAL"),
            ("AFF", "ABOVE FINISHED FLOOR", "NTS", "NOT TO SCALE"),
            ("CL", "CENTERLINE", "OC", "ON CENTER"),
            ("CPT", "CARPET", "OPP", "OPPOSITE HAND"),
            ("CT", "CERAMIC TILE", "PT", "PAINT"),
            ("ELEV", "ELEVATOR", "RO", "ROUGH OPENING"),
            ("GWB", "GYPSUM WALL BOARD", "SC", "SOLID CORE"),
            ("HDW", "HARDWARE", "TYP", "TYPICAL"),
        ],
        21,
        8,
        3,
    )


def details(p):
    frame(p, "A405")
    for i, bay in enumerate((0, 2, 6)):
        enlarged(p, Unit(5, bay, 1), 229 + 696 * i, 935, i + 1, 3)
    for i, accessible in enumerate((False, True)):
        x = 244 + 963 * i
        with p.view(x, 209, 4.5):
            bath(p, accessible)
            for seg in list(Unit(5, 6 if accessible else 0, 1).linework())[2:6]:
                wall(p, *seg)
            wall(p, 0, 0, 108, True, 8)
            wall(p, 0, 0, 111, False, 8)
        p.dim(x - 51, 209, [0, 68, 108], 4.5, 90, tails=29)
        p.dim(x, 733, [0, 14, 100 if accessible else 92], 4.5, tails=28)
        p.dim(
            x + 524,
            209,
            [0, 10, 46, 108] if accessible else [0, 24, 56, 108],
            4.5,
            90,
            tails=-64,
        )
        p.tag(x + 332, 376, "B2" if accessible else "B1", 15, 6)
        for j, (u, v, title) in enumerate(
            [
                (8, 46, "P3 / SHAFT LINER"),
                (49, 65, "BACKING AS REQD."),
                (18, 91, "CT-2 SHOWER" if accessible else "TUB - SEE PLUMBING"),
            ]
        ):
            y = 394 + j * 101
            p.poly([(x + u * 4.5, 209 + v * 4.5), (x + 580, y), (x + 620, y)], 0.6)
            p.txt(x + 628, y - 4, title, 8)
        title = "ROLL-IN / TYPE KA" if accessible else "TYPICAL BATH / K1 AND Q2"
        p.caption(x - 45, 131, i + 4, title, '3/4" = 1\'-0"', 786)
    notes(p, 2301, 1998, "UNIT PLAN NOTES", NOTES, 404)
    notes(p, 2301, 1619, "BATH AND CASEWORK", KEYS, 404)
    p.table(
        2301,
        1291,
        [94, 121, 91, 98],
        [
            ("ROOM TYPE", "BATH DOOR", "SHOWER", "LINEN"),
            ("Q2", "B1", "TUB", "FIXED"),
            ("K1", "B1", "TUB", "FIXED"),
            ("KA", "B2", "ROLL-IN", "REMOVABLE"),
        ],
        20,
        7,
    )


def assemblies(p):
    frame(p, "A611")
    p.txt(219, 1982, "OPENING SCHEDULE   /   GUESTROOM SERIES", 15, bold=True)
    p.table(
        219,
        1958,
        [110, 182, 112, 114, 115, 124, 107, 378],
        [
            ("MARK", "LOCATION", "WIDTH", "HEIGHT", "FRAME", "PANEL", "HDW", "REMARKS"),
            (
                "UNIT NO.",
                "GUEST ENTRY",
                "3'-0\"",
                "7'-0\"",
                "HM-1",
                "SC-1",
                "01",
                "SELF-CLOSING. SEE FLOOR PLAN FOR SWING.",
            ),
            (
                "B1",
                "BATH",
                "2'-8\"",
                "7'-0\"",
                "HM-2",
                "SC-2",
                "02",
                "SINGLE SWING / PRIVACY SET",
            ),
            (
                "B2",
                "BATH - KA",
                "3'-0\"",
                "7'-0\"",
                "HD-1",
                "SC-2",
                "07",
                "SURFACE SLIDING / SOFT CLOSE",
            ),
            (
                "W3",
                "GUEST WINDOW",
                "7'-0\"",
                "5'-6\"",
                "AL-3",
                "IGU",
                "-",
                "FIXED CENTER LIGHT / SILL AT 2 FT. 6 IN.",
            ),
        ],
        25,
        9,
        5,
    )
    for i, (mark, w, h) in enumerate(
        [("ENTRY", 36, 84), ("B1", 32, 84), ("B2", 36, 84), ("W3", 84, 66)]
    ):
        x = 234 + i * 475
        with p.view(x, 1177, 4.5):
            p.l(-10, 0, w + 10, 0, 0.8)
            sill = 30 if i == 3 else 0
            p.box(-2, sill, w + 4, h + 2, 0.4)
            p.box(0, sill, w, h, 0.36)
            if i == 3:
                for u in (20, 64):
                    p.box(u - 1, sill, 2, h, 0.28)
                for u in (5, 36, 69):
                    for j in range(3):
                        p.l(u + j, 56, u + 9 + j, 69, 0.15)
            elif i == 2:
                p.box(-4, 86, 77, 3, 0.32)
                p.dash(36, 0, 72, 0, (2, 1))
                p.dash(72, 0, 72, 86, (2, 1))
                p.poly([(15, 44), (56, 44), (51, 46)], 0.23)
                p.box(2, 33, 1, 10, 0.42)
            else:
                p.setDash([2, 1])
                p.poly([(w, h), (0, h / 2), (w, 0)], 0.21)
                p.setDash()
                p.round(w - 3, 38, 1, 0.28)
                p.l(w - 3, 38, w - 8, 38, 0.7)
        p.dim(x - 32, 1177, [0, 30, 96] if i == 3 else [0, h], 4.5, 90, tails=22)
        p.dim(x, 1643, [0, w], 4.5, tails=28)
        p.caption(x, 1091, i + 1, "ELEVATION   /   " + mark, '3/4" = 1\'-0"', 363)
    p.txt(212, 878, "PARTITION / WALL SCHEDULE", 15, bold=True)
    types = [
        ("E1", "EXTERIOR AT WINDOW", 12, "EXISTING MASONRY / FURRED"),
        ("P1", "DEMISING AND END WALLS", 8, "DOUBLE GWB / ACOUSTIC"),
        ("P2", "GUEST CORRIDOR", 8, "RATED GWB ASSEMBLY"),
        ("P3", "BATH AND RISER RETURNS", 5, "MOISTURE RESISTANT BOARD"),
    ]
    p.table(
        212,
        859,
        [95, 245, 92, 302],
        [("REF.", "LOCATION", "TOTAL", "CONSTRUCTION")]
        + [(a, b, f'{w}"', c) for a, b, w, c in types],
        25,
        9,
        5,
    )
    for i, (mark, _, w, _) in enumerate(types):
        x = 240 + i * 488
        y = 356 - 9 * w
        p.box(x, y, 324, 18 * w, 1.4)
        for v in (y, y + 18 * w - 22):
            p.box(x, v, 324, 22, 1)
            p.hatch(x, v, 324, 22, 7)
            p.l(x, v + 11, x + 324, v + 11, 0.85)
        for u in (x + 11, x + 299):
            p.box(u, y + 22, 14, 18 * w - 44, 1)
        for j in range(12):
            p.ellipse(x + 25 + 22 * j, y + 23, x + 47 + 22 * j, y + 18 * w - 23)
        p.dim(x - 34, 356 - 9 * w, [0, w], 18, 90, tails=29)
        p.caption(x, 160, i + 5, "PLAN SECTION   /   " + mark, '3" = 1\'-0"', 359)
    notes(
        p,
        2199,
        1984,
        "FRAME NOTES",
        [
            "COORDINATE ALL ROUGH OPENINGS WITH FRAME MANUFACTURER.",
            "USE SCHEDULED WIDTH BETWEEN ROUGH JAMBS. CENTER FRAMES IN WALL.",
            "MATCH HAND SHOWN ON PLAN. PROVIDE CLEARANCE AT ADJACENT RETURNS.",
            "REFER TO SPECIFICATIONS FOR FINISH AND LOCK FUNCTION.",
            "PROVIDE CONCEALED BLOCKING AT TRACK AND STOPS FOR B2.",
        ],
    )


def finishes(p):
    frame(p, "A701")
    for i, level in enumerate([4, 5]):
        x = 189 + i * 1256
        rows = [
            (
                "ROOM",
                "TYPE",
                "USE",
                "FLOOR",
                "BASE",
                "WALL",
                "CEILING",
                "BATH FL.",
                "BATH WALL",
                "REMARKS",
            )
        ]
        for u in units(level):
            name, finish = TYPES[u.kind]
            acc = u.kind == "KA"
            rows.append(
                (
                    u.number,
                    u.kind,
                    name,
                    finish,
                    "WB-2",
                    "PT-3",
                    "PT-1",
                    "CT-2" if acc else "CT-1",
                    "CT-3",
                    "ROLL-IN / SEE 5-A405" if acc else "TYP.",
                )
            )
        p.txt(
            x,
            1963,
            "GUEST ROOM FINISHES   /   LEVEL 0" + str(level) + "    -    03.11.26",
            14,
            bold=True,
        )
        p.table(x, 1938, [81, 73, 170, 81, 81, 89, 96, 90, 101, 216], rows, 26, 9, 5)
        p.caption(x, 1124, i + 1, "FINISH LIST    /    BASE PRICING", "NTS", 1078)
    p.table(
        190,
        872,
        [98, 258, 362, 126],
        [
            ("MARK", "MATERIAL", "REMARKS", "SAMPLE"),
            ("CPT-1", "BROADLOOM", "GUEST BEDROOM / STANDARD", "C-101"),
            ("CPT-2", "PATTERNED CARPET", "GUEST BEDROOM / DOUBLE", "C-102"),
            ("CPT-3", "LOW PILE CARPET", "ALTERNATE - SEE SKETCHES", "C-103"),
            ("CT-1", "CERAMIC MOSAIC", "GUEST BATH", "T-07"),
            ("CT-2", "SLIP RESISTANT TILE", "ROLL-IN SHOWER", "T-08"),
            ("CT-3", "PORCELAIN", "FULL HEIGHT AT WET WALL", "T-09"),
            ("WB-2", "WOOD BASE", "PAINTED / RETURN BOTH ENDS", "W-05"),
            ("PT-3", "PAINT", "EGGSHELL", "P-03"),
            ("PT-1", "PAINT", "FLAT WHITE", "P-01"),
        ],
        23,
        8,
        3,
    )
    notes(
        p,
        1445,
        872,
        "FINISH NOTES",
        [
            "SEE INTERIOR REVISIONS FOR CHANGES AFTER BASE ISSUE.",
            "CONFIRM DIRECTION OF CARPET PATTERN ON SITE.",
            "FLOOR COLUMN INDICATES PRIMARY SLEEPING AREA MATERIAL.",
            "ALIGN TILE JOINTS AT WALL AND FLOOR WITHIN EACH BATH.",
            "PROVIDE SAMPLES FOR REVIEW BEFORE ORDERING.",
        ],
    )


def revision(p):
    frame(p, "SK09")
    p.txt(211, 1943, "FIELD SKETCH   /   09     INTERIOR REVISIONS", 23, bold=True)
    p.l(211, 1916, 2558, 1916, 2)
    p.txt(211, 1876, "04.18.26     /     ADDENDUM 02    /    LEVEL 05", 14)
    p.txt(
        211,
        1630,
        "01.   REVISE SLEEPING AREA FLOOR MATERIAL AS FOLLOWS.    SUPERSEDES BASE SCHEDULE.",
        11,
    )
    p.table(
        252,
        1584,
        [173, 173, 204, 174, 216],
        [
            ("BAY", "NORTH UNIT", "SOUTH UNIT", "FLOOR", "LIMITS"),
            ("3 FROM WEST", "505", "506", "CPT-3", "ENTRY TO WINDOW"),
            ("4 FROM EAST", "521", "522", "CPT-3", "ENTRY TO WINDOW"),
        ],
        31,
        11,
    )
    p.txt(
        211,
        1412,
        "02.   RETAIN BATH TILE AND BASE THROUGHOUT. NO CHANGE TO UNIT NUMBERS.",
        11,
    )
    p.txt(
        211,
        1349,
        "03.   PROVIDE CONTINUOUS TRANSITION AT BATH THRESHOLD. SEE BELOW.",
        11,
    )
    for i, label in enumerate(["CPT-3", "CT-1"]):
        x = 393 + i * 388
        p.box(x, 558, 383, 24, 1.2)
        p.hatch(x, 558, 383, 24, 11)
        p.poly([(x + 112, 580), (x + 146, 665), (x + 214, 665)], 0.8)
        p.txt(x + 152, 674, label, 12)
    p.box(393, 512, 771, 46, 1)
    p.hatch(393, 512, 771, 46, 16)
    p.box(759, 581, 40, 4, 0.94, 1)
    p.poly([(779, 584), (847, 768), (932, 768)], 1)
    p.txt(856, 779, "REDUCER STRIP", 10)
    p.caption(296, 391, 1, "THRESHOLD SECTION   /   TYPICAL", "NTS", 940)
    keyplan(p, 1930, 1124, 2)
    p.caption(1910, 988, 2, "LOCATION PLAN", "NTS", 536)
