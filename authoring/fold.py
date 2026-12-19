"""Private design source for Fold 01. Never copy this module to a solver."""

import csv
import json
from decimal import ROUND_HALF_UP, Decimal
from math import dist

from shapely import LineString, Point, unary_union
from shapely.ops import polygonize

# Local plan keys recur across storeys. A dash in the upper schedule inherits
# the lower floor's original entry, before applying later field notices.
SCHEDULE = {
    "A": ("115", "Prep", "R2", "215", "Edit", "C1"),
    "B": ("116", "Store", "E1", "216", "-", "-"),
    "C": ("114", "Intake", "R2", "214", "Study", "C1"),
    "D": ("101", "Vestibule", "S3", "201", "Breakout", "R2"),
    "E": ("102", "Briefing", "C1", "202", "Studio", "-"),
    "F": ("103", "Studio", "R2", "203", "-", "-"),
    "G": ("100", "Gallery", "S3", "200", "-", "-"),
    "H": ("104", "Bay", "S3", "204", "-", "C1"),
    "J": ("113", "Stair", "S3", "213", "-", "-"),
    "K": ("112", "Wash", "E1", "212", "-", "-"),
    "L": ("111", "Service", "E1", "211", "-", "-"),
    "M": ("110", "Wet lab", "E1", "210", "Dry lab", "R2"),
    "N": ("109", "Dry lab", "R2", "209", "-", "-"),
    "P": ("108", "Workshop", "R2", "208", "Library", "C1"),
}

# Field notices printed on the later detail sheet, independent of the takeoff.
NOTICES = [
    "01 / C + A    Exchange numbers only. Keep uses.",
    "01 / M        Change finish to R2. No change above.",
    "02 / M + N    Exchange numbers only. Keep uses.",
    "02 / N        Rename Sample room. Lay E1.",
    "02 / H        Extend Gallery finish from 02 / G.",
    "Both / B      Fit out as Archive. Keep finishes.",
    "02 / D        Use the lower Gallery finish.",
    "01 / P        Use E1 at new wet benches.",
]

DETAIL = {"T1": "cased", "T2": "sliding", "T3": "cased", "T4": "sliding"}


def floor(level, *, issued):
    upper = level == "02"
    west = 4800 if upper else 3800
    north = 12400 if upper else 11800
    jog = 17400 if upper else 16400
    # SI 18 changes geometry after the C plans were printed.
    core = 4300 if issued and upper else 4000
    slider = 19650 if issued and not upper else 20100
    walls, openings, axes, keys = [], [], [], []

    def wall(a, b, *cuts, width=150):
        axes.append(LineString([a, b]))
        length = dist(a, b)

        def at(s):
            return [round(x + (y - x) * s / length) for x, y in zip(a, b)]

        cursor = 0
        for start, end, symbol in cuts:
            assert cursor < start < end < length
            walls.append([*at(cursor), *at(start), width])
            openings.append(
                {"kind": DETAIL.get(symbol, symbol), "span": at(start) + at(end)}
            )
            keys.append(symbol)
            cursor = end
        walls.append([*at(cursor), *b, width])

    win = "window"
    wall((0, 0), (8000, 0), (900, 2700, win), (5200, 7000, win), width=300)
    wall((8000, 0), (8000, 1200), width=300)
    wall((8000, 1200), (11600, 1200), (900, 2700, win if upper else "door"), width=300)
    wall((11600, 0), (11600, 1200), width=300)
    wall((11600, 0), (21600, 0), (1000, 3100, win), (6600, 9000, win), width=300)
    wall((21600, 0), (24000, 3200), (800, 3200, win), width=300)
    wall(
        (24000, 3200),
        (24000, 12000),
        (700, 2300, win),
        (3400, 5000, win),
        (6300, 7900, win),
        width=300,
    )
    wall((24000, 12000), (20400, 15600), (1131, 3677, win), width=300)
    wall(
        (7200, 15600),
        (20400, 15600),
        (800, 3200, win),
        (6100, 8300, win),
        (10900, 12500, win),
        width=300,
    )
    wall((7200, 14400), (7200, 15600), width=300)
    wall((0, 14400), (7200, 14400), (1200, 2600, win), width=300)
    wall(
        (0, 0),
        (0, 14400),
        (4000, 5500, win),
        (6800, 8000, win if upper else "door"),
        width=300,
    )

    wall(
        (0, 6200),
        (24000, 6200),
        (1900, 2800, "door"),
        (5300, 6500, "T2" if upper else "T1"),
        (8900, 10700, "T3"),
        (13200, 14200, "door"),
        (slider, slider + 1600, "T4"),
    )
    wall(
        (0, 8600),
        (24000, 8600),
        (2200, 3200, "door"),
        (4600, 5500, "door"),
        (8500, 9700, "T1" if upper else "door"),
        (13500, 14400, "door"),
        (20700, 22300, "T3"),
    )
    wall((18000, 6200), (19800, 8600), (700, 2300, "T4" if upper else "T3"))
    wall((west, 0), (west, 6200))
    wall((0, 3200), (west, 3200), (1000, 1900, "door"))
    wall((7600, 0), (7600, 6200))
    wall((12000, 0), (12000, 6200))
    if upper:
        wall((15200, 0), (16850, 6200))
    else:
        wall((17400, 0), (17400, 4000))
        wall((17400, 4000), (15800, 6200))
    wall((core, 8600), (core, 14400))
    wall((core, 11200), (7200, 11200))
    wall((7200, 8600), (7200, 14400), (3800, 4700, "door"))
    wall((north, 8600), (north, 15600), (2100, 3300, "T2"))
    wall((jog, 8600), (jog, 11200))
    wall((jog - 1100, 11200), (jog, 11200))
    wall((jog - 1100, 11200), (jog - 1100, 15600))

    labels = {
        "A": (west // 2, 4650),
        "B": (west // 2 + 350, 1650),
        "C": ((west + 7600) // 2, 3500),
        "D": (9800, 3600),
        "E": (14100, 3600),
        "F": (20100, 3300),
        "G": (11100, 7400),
        "H": (21900, 7400),
        "J": (2000, 10200),
        "K": (5600, 9950),
        "L": (5550, 12900),
        "M": (9450, 12800),
        "N": (14400 if upper else 13500, 12800),
        "P": (19400, 11900),
    }
    faces = list(polygonize(unary_union(axes)))
    assert len(faces) == len(labels)
    rooms, rows = [], []
    for mark, point in labels.items():
        (face,) = [p for p in faces if p.contains(Point(point))]
        faces.remove(face)
        ring = [[int(x), int(y)] for x, y in face.simplify(0).exterior.coords[:-1]]
        room_id = f"zone-{len(rooms) + 1:02}"
        rooms.append({"id": room_id, "polygon": ring})
        base = SCHEDULE[mark]
        number, name, finish = [
            b if upper and b != "-" else a for a, b in zip(base[:3], base[3:])
        ]
        swaps = {"M": "N", "N": "M"} if upper else {"A": "C", "C": "A"}
        if mark in swaps:
            number = SCHEDULE[swaps[mark]][3 if upper else 0]
        if mark == "B":
            name = "Archive"
        if upper and mark == "N":
            name = "Sample room"
        finishes = (
            {"N": "E1", "D": "S3", "H": "S3"} if upper else {"M": "R2", "P": "E1"}
        )
        finish = finishes.get(mark, finish)
        area = (Decimal(face.area) / 1000000).quantize(Decimal("0.01"), ROUND_HALF_UP)
        rows.append([level, room_id, number, name, finish, str(area)])
    return (
        {"level": level, "walls": walls, "openings": openings, "rooms": rooms},
        rows,
        keys,
        labels,
    )


def write_gold(path, plans):
    path.mkdir(parents=True, exist_ok=True)
    cad = {"units": "mm", "floors": [plan[0] for plan in plans]}
    (path / "cad.json").write_text(json.dumps(cad, separators=(",", ":")) + "\n")
    with (path / "rooms.csv").open("w", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["level", "room_id", "number", "name", "finish", "area_m2"])
        for _, rows, _, _ in plans:
            writer.writerows(rows)
