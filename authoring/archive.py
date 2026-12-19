"""Build the archive split from locally downloaded Library of Congress TIFFs."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

from PIL import Image
from shapely.geometry import Polygon

from plansetbench.challenge import area

ROOT = Path(__file__).resolve().parents[1] / "archive"

# Manual measurements on the downsampled sheets. Each level has a local pixel
# offset for reading the drawing at 1:1. Axes run right or down. Jamb pairs are
# positions along the dominant sheet axis, not distances from the first point.
D, W, C, S = "door", "window", "cased", "sliding"

GUNSTON = (
    (990, 600),
    [
        (
            (80, 78),
            (1550, 80),
            33,
            (W, 234, 311),
            (W, 425, 503),
            (W, 657, 708),
            (D, 743, 832),
            (W, 869, 919),
            (W, 1074, 1153),
            (W, 1285, 1364),
        ),
        (
            (80, 1044),
            (1550, 1045),
            33,
            (W, 232, 312),
            (W, 421, 501),
            (W, 655, 706),
            (D, 743, 835),
            (W, 875, 927),
            (W, 1076, 1156),
            (W, 1291, 1369),
        ),
        ((80, 78), (80, 1044), 32, (D, 525, 610)),
        ((1550, 80), (1550, 1045), 26),
        ((618, 79), (618, 1044), 28, (D, 105, 177), (D, 526, 606), (D, 772, 850)),
        ((962, 79), (962, 1045), 28, (D, 292, 368), (D, 746, 823)),
        ((80, 498), (618, 498), 26, (D, 266, 342)),
        ((80, 637), (618, 637), 14, (D, 266, 342)),
        ((962, 575), (1550, 575), 27, (D, 1177, 1252)),
    ],
    [
        ("Little Parlor", [(80, 78), (618, 79), (618, 498), (80, 498)]),
        ("Palladian Room", [(962, 79), (1550, 80), (1550, 575), (962, 575)]),
        ("Chamber", [(80, 637), (618, 637), (618, 1044), (80, 1044)]),
        ("Dining Room", [(962, 575), (1550, 575), (1550, 1045), (962, 1045)]),
        (
            "Central Passage",
            [
                (618, 79),
                (962, 79),
                (962, 575),
                (962, 1045),
                (618, 1044),
                (618, 637),
                (80, 637),
                (80, 498),
                (618, 498),
            ],
        ),
    ],
)

POTTS = (
    (675, 645),
    [
        (
            (255, 66),
            (1773, 59),
            46,
            (W, 565, 662),
            (D, 834, 950),
            (D, 1134, 1247),
            (W, 1375, 1474),
            (W, 1582, 1680),
        ),
        ((255, 66), (255, 535), 48, (D, 420, 511)),
        ((255, 535), (769, 534), 46, (W, 567, 666)),
        ((746, 64), (747, 534), 45, (D, 419, 511)),
        ((1021, 62), (1025, 966), 45, (D, 394, 522), (W, 676, 794)),
        ((1252, 61), (1256, 966), 10, (D, 380, 471), (D, 685, 776)),
        ((1254, 493), (1699, 499), 48),
        ((1773, 59), (1778, 964), 47, (D, 447, 578)),
        (
            (1025, 966),
            (1778, 964),
            46,
            (D, 1125, 1243),
            (W, 1356, 1478),
            (W, 1580, 1697),
        ),
    ],
    [
        ("101", [(255, 66), (746, 64), (747, 534), (255, 535)]),
        ("102", [(746, 64), (1021, 62), (1023, 557), (747, 557), (747, 534)]),
        (
            "103",
            [
                (1021, 62),
                (1252, 61),
                (1254, 493),
                (1256, 966),
                (1025, 966),
                (1023, 557),
            ],
        ),
        ("105", [(1252, 61), (1773, 59), (1775, 500), (1254, 493)]),
        ("107", [(1254, 493), (1775, 500), (1778, 964), (1256, 966)]),
    ],
)

MONTEREY_1 = (
    (780, 1820),
    [
        (
            (140, 111),
            (2667, 116),
            38,
            (D, 326, 395),
            (W, 934, 1014),
            (D, 1295, 1433),
            (W, 1659, 1742),
            (D, 2113, 2190),
            (D, 2464, 2531),
        ),
        (
            (140, 564),
            (2662, 574),
            38,
            (W, 315, 382),
            (W, 837, 920),
            (D, 1195, 1333),
            (W, 1603, 1684),
            (W, 2095, 2166),
            (W, 2445, 2515),
        ),
        ((140, 111), (140, 564), 40, (W, 321, 386)),
        ((568, 112), (565, 566), 36, (D, 296, 381)),
        ((1949, 115), (1949, 571), 38, (D, 168, 234)),
        ((2307, 116), (2305, 573), 38, (D, 360, 415)),
        ((2667, 116), (2662, 574), 41, (D, 347, 401)),
    ],
    [
        ("-", [(140, 111), (568, 112), (565, 566), (140, 564)]),
        ("-", [(568, 112), (1949, 115), (1949, 571), (565, 566)]),
        ("-", [(1949, 115), (2307, 116), (2305, 573), (1949, 571)]),
        ("-", [(2307, 116), (2667, 116), (2662, 574), (2305, 573)]),
    ],
)

MONTEREY_2 = (
    (780, 580),
    [
        ((139, 89), (583, 91), 38, (D, 361, 426)),
        ((139, 543), (581, 544), 36, (W, 327, 385)),
        ((139, 89), (139, 543), 41, (D, 296, 367)),
        ((583, 91), (581, 544), 40),
        ((2321, 98), (2670, 99), 38, (D, 2450, 2536)),
        ((2319, 551), (2669, 553), 38, (W, 2447, 2510)),
        ((2321, 98), (2319, 551), 39),
        ((2670, 99), (2669, 553), 40, (D, 282, 338)),
    ],
    [
        ("-", [(139, 89), (583, 91), (581, 544), (139, 543)]),
        ("-", [(2321, 98), (2670, 99), (2669, 553), (2319, 551)]),
    ],
)

COYNE_1 = (
    (870, 430),
    [
        ((76, 330), (708, 325), 18, (W, 352, 412), (W, 423, 482), (D, 608, 689)),
        ((76, 330), (91, 1596), 18, (W, 471, 565), (W, 827, 900), (W, 918, 990)),
        ((708, 325), (722, 1590), 18, (W, 883, 964), (W, 1278, 1360)),
        ((91, 1596), (722, 1590), 18, (D, 149, 236), (W, 360, 441), (W, 562, 642)),
        ((80, 696), (712, 691), 18, (D, 216, 300)),
        ((590, 450), (709, 449), 16, (D, 612, 689)),
        ((590, 450), (593, 692), 17),
        ((85, 1081), (716, 1076), 19, (D, 99, 175), (D, 187, 264), (C, 420, 569)),
        ((182, 1080), (184, 1247), 10),
        ((87, 1248), (184, 1247), 10),
        ((274, 1080), (279, 1594), 18, (D, 1365, 1447)),
    ],
    [
        (
            "Kitchen",
            [(76, 330), (708, 325), (709, 449), (590, 450), (593, 692), (80, 696)],
        ),
        (
            "Dining Room",
            [
                (80, 696),
                (593, 692),
                (712, 691),
                (716, 1076),
                (274, 1080),
                (182, 1080),
                (85, 1081),
            ],
        ),
        (
            "Entry",
            [
                (182, 1080),
                (274, 1080),
                (279, 1594),
                (91, 1596),
                (87, 1248),
                (184, 1247),
            ],
        ),
        ("Living Room", [(274, 1080), (716, 1076), (722, 1590), (279, 1594)]),
    ],
)

COYNE_2 = (
    (2500, 650),
    [
        ((79, 460), (710, 455), 18, (W, 483, 565)),
        ((79, 460), (90, 1359), 18, (W, 608, 690)),
        ((710, 455), (720, 1354), 18, (W, 659, 740), (W, 1044, 1127)),
        ((90, 1359), (720, 1354), 18, (W, 144, 227), (W, 358, 439), (W, 558, 640)),
        ((317, 458), (327, 1357), 18, (D, 745, 829), (D, 940, 1026)),
        ((82, 738), (320, 736), 17, (D, 212, 296)),
        ((86, 1103), (324, 1101), 16, (D, 220, 302)),
        ((321, 858), (715, 855), 18, (D, 457, 538)),
        ((322, 931), (716, 928), 16, (S, 378, 470), (S, 563, 655)),
    ],
    [
        ("Storage", [(79, 460), (317, 458), (320, 736), (82, 738)]),
        ("Bedroom", [(317, 458), (710, 455), (715, 855), (321, 858), (320, 736)]),
        (
            "Hallway",
            [(82, 738), (320, 736), (321, 858), (322, 931), (324, 1101), (86, 1103)],
        ),
        ("Closet", [(321, 858), (715, 855), (716, 928), (322, 931)]),
        ("Bath", [(86, 1103), (324, 1101), (327, 1357), (90, 1359)]),
        ("Bedroom", [(322, 931), (716, 928), (720, 1354), (327, 1357), (324, 1101)]),
    ],
)

PLANS = {
    "archive-gunston": [GUNSTON],
    "archive-potts": [POTTS],
    "archive-monterey": [MONTEREY_1, MONTEREY_2],
    "archive-coyne": [COYNE_1, COYNE_2],
}

SCOPE = {
    "archive-gunston": """Use the main first-floor drawing only, not the location key. Trace the rectangular envelope and internal room divisions. Use the thin outside wall strips behind the end-wall cupboards, continuing straight past the chimneys. Ignore corner trim, hearths, built-ins, cupboard leaves, stair enclosures and their doors. Include doors within the passage. Count each glazed sidelight separately from the adjacent entrance. Treat the entire named passage, including its branch and stairs, as one room. Transcribe the printed room names.""",
    "archive-potts": """Use the first-floor drawing. Trace the L-shaped enclosure and divisions between numbered spaces. Stop the left wing at the outside wall beside the bake oven. Exclude the oven, paving outside, hearth outlines, stair rails, cabinets, closets and their doors. Continue the right exterior wall behind the built-ins using the thin masonry at its corners. Count the paired outer entrance leaves once. Stop the tapered partition at the built-ins, extending its axis to the envelope for polygons only. Close the open brick-floored space at the edge of paving without adding a wall or opening there. Keep the whole stair hall together. Use only boxed room numbers, not note letters.""",
    "archive-monterey": """Use both levels. Trace only stippled masonry, including internal cross walls. Carry its usual thickness straight past fireplaces and ignore all thin subdividers, bath fittings, stairs, furniture, stone paving and the tile roof. Make one polygon per resulting masonry enclosure. At splayed openings project the narrow throat onto the axis. Glazed frames with parallel rails across the opening are windows, even with angled shutters. A diagonal leaf without glazing denotes a door. Detail callouts are not room labels. There are no room names or numbers to transcribe.""",
    "archive-coyne": """Use both levels of the house. Omit porches, the porch screen and overhead roof outlines. Include the openings through the main house walls facing the porches. Trace interior walls including the first-floor toilet enclosure and cellar stair enclosure. Ignore cabinets, railings, tub returns and chimney projections. Count each separately framed window, but count a storm door with its inner leaf once. Curved swings, including dashed swings, denote doors. Use cased for a dashed through-span without a leaf and sliding where the leaves run along a wall. Return polygons for named indoor spaces only. Include stairs open to circulation in that circulation space. Include the landing open to the kitchen in the kitchen, stopping at the stair door. Transcribe the printed room names, including repeated uses. Ignore the general material notes.""",
}


def brief(row):
    return f"""# {row["title"]} / archival reconstruction

Reconstruct `sheet.png` in the original sheet frame. {SCOPE[row["task_id"]]}

Use the **lower left corner of the full {row["width_px"]} × {row["height_px"]} pixel image** as (0,0), x right, y up. Multiply pixel distances by {row["mm_per_px"]} mm. Follow the scanned ink, including small skew. Do not rotate to north, crop away the margins for registration or stack levels over each other. Each plan stays in its own position on the sheet.

Return two UTF-8 files, at most 1 MiB each. In Harbor write both to `/logs/artifacts/`.

## cad.json

Use an object with `"units":"mm"` and `floors`, an array with one object per requested floor. Use exactly these fields:

- `level`: `"01"` for the first floor, `"02"` for the second where present.
- `walls`: straight `[x1,y1,x2,y2,width]` segments along wall axes. Join axes at intersections. Break at jambs. Estimate positive widths from the drawing. Widths are not scored.
- `openings`: objects with `kind` (`door`, `window`, `cased` or `sliding`) and `span` (`[x1,y1,x2,y2]` along the wall axis between jambs). Include exterior openings. Count a double door as one span.
- `rooms`: objects with unique local string `id` and `polygon` of 3 to 64 distinct `[x,y]` vertices in boundary order. Follow the **wall axes**, continuing across openings. Do not subtract the thickness of walls or repeat the first vertex.

Use nonzero segments, simple polygons and integer millimetres within ±10,000,000. Geometry tolerances are 90 and 200 mm. Opening types match within 250 mm and room records within 400 mm.

## rooms.csv

Use the literal header `level,room_id,number,name,finish,area_m2`. Join each polygon by level and local ID. Write `-` for absent names, absent numbers and all finishes. Those fields are unscored where absent. Compute area from your axis polygon in square metres to two decimals. Allow 2% against your polygon and 6% against the reference tracing.

Source: Library of Congress, Prints & Photographs Division, HABS {row["call_number"]} Historic American Buildings Survey, National Park Service, {row["survey"]} sheet {row["sheet"]}, {row["delineator"]}, {row["year"]}. Public domain. Full sheet reduced to grayscale PNG.
"""


def trace(level, plan, height, scale):
    (ox, oy), runs, regions = plan

    def point(x, y):
        return [round((ox + x) * scale), round((height - oy - y) * scale)]

    walls, openings, rooms, rows = [], [], [], []

    def trace_run(first, last, width, *jambs):
        x, y = first
        u, v = last
        horizontal = u - x > v - y
        lo, hi = (x, u) if horizontal else (y, v)

        def along(t):
            f = (t - lo) / (hi - lo)
            return point(x + f * (u - x), y + f * (v - y))

        start = lo
        for kind, a, b in jambs:
            assert start < a < b < hi
            walls.append(along(start) + along(a) + [round(width * scale)])
            openings.append({"kind": kind, "span": along(a) + along(b)})
            start = b
        walls.append(along(start) + along(hi) + [round(width * scale)])

    for run in runs:
        trace_run(*run)
    footprints = []
    for i, (label, ring) in enumerate(regions, 1):
        polygon = [point(*p) for p in ring]
        # Check after rounding: a missing shared T vertex can produce a sliver.
        shape = Polygon(polygon)
        if not shape.is_valid or any(shape.intersection(p).area for p in footprints):
            raise ValueError(f"invalid or overlapping region: {level}/{i}")
        footprints.append(shape)
        rooms.append({"id": str(i), "polygon": polygon})
        number, name = (label, "-") if label.isdigit() else ("-", label)
        rows.append([level, str(i), number, name, "-", f"{area(polygon):.2f}"])
    return {"level": level, "walls": walls, "openings": openings, "rooms": rooms}, rows


def build(row, masters):
    task_id = row["task_id"]
    task, gold = ROOT / "tasks" / task_id, ROOT / "verifier" / task_id
    source = Path(row["master_url"]).parts[-3]
    master = masters / f"{source}.tif"
    if hashlib.sha256(master.read_bytes()).hexdigest() != row["master_sha256"]:
        raise ValueError(f"unrecognized TIFF: {master}")
    task.mkdir(parents=True, exist_ok=True)
    gold.mkdir(parents=True, exist_ok=True)
    size = int(row["width_px"]), int(row["height_px"])
    with Image.open(master) as image:
        reduced = image.convert("L").resize(size, Image.Resampling.LANCZOS)
        reduced.info.clear()
        reduced.save(task / "sheet.png")
    (task / "instruction.md").write_text(brief(row))
    issue = {
        name: hashlib.sha256((task / name).read_bytes()).hexdigest()
        for name in ("sheet.png", "instruction.md")
    }
    (gold / "issue.json").write_text(json.dumps(issue, indent=2) + "\n")
    floors = []
    with (gold / "rooms.csv").open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["level", "room_id", "number", "name", "finish", "area_m2"])
        for n, plan in enumerate(PLANS[task_id], 1):
            floor, rows = trace(f"{n:02}", plan, size[1], float(row["mm_per_px"]))
            floors.append(floor)
            writer.writerows(rows)
    (gold / "cad.json").write_text(
        json.dumps({"units": "mm", "floors": floors}, separators=(",", ":")) + "\n"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("masters", type=Path)
    args = parser.parse_args()
    Image.MAX_IMAGE_PIXELS = 150_000_000  # The pinned VA master is 14442 × 9632.
    with (ROOT / "inventory.csv").open() as f:
        for item in csv.DictReader(f):
            build(item, args.masters)
