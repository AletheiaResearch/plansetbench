"""Original dimensioned layouts. Each string is a polyline in decimetres.

The first string closes on itself. Remaining runs split the envelope into rooms.
"""

from collections import defaultdict
from itertools import pairwise
from math import dist

from alternates import OPTIONS
from shapely import LineString, Polygon, union_all
from shapely.ops import polygonize, polylabel

COORD = {
    "clinic": (
        "0,0 224,0 224,146 160,146 160,178 64,178 64,146 0,146",
        "0,60 224,60",
        "0,86 224,86",
        "48,0 48,60",
        "94,0 94,60",
        "160,0 160,60",
        "160,32 224,32",
        "190,32 190,60",
        "40,86 40,146",
        "84,86 84,178",
        "130,86 130,178",
        "180,86 180,146",
        "84,128 130,128",
    ),
    "archives": (
        "0,0 186,0 186,66 252,66 252,156 0,156",
        "64,0 64,156",
        "94,0 94,100 252,100",
        "0,46 64,46",
        "0,105 64,105",
        "94,66 186,66",
        "141,0 141,66",
        "94,100 94,156",
        "150,100 150,156",
        "207,100 207,156",
    ),
    "atelier": (
        "0,0 176,0 212,36 212,154 0,154",
        "0,48 188,48 212,72",
        "0,78 158,78 212,132",
        "57,0 57,48",
        "100,0 100,48",
        "146,0 146,48",
        "45,78 45,154",
        "45,117 94,117",
        "94,78 94,154",
        "158,78 158,154",
        "158,78 188,48",
    ),
    "canteen": (
        "0,0 242,0 242,130 182,130 182,168 0,168",
        "0,84 242,84",
        "0,112 182,112 182,84",
        "80,0 80,84",
        "148,0 148,84",
        "148,44 242,44",
        "189,44 189,84",
        "211,0 211,44",
        "48,112 48,168",
        "91,112 91,168",
        "140,112 140,168",
    ),
    "radio": (
        "0,40 54,40 54,0 154,0 154,40 208,40 208,160 0,160",
        "54,40 54,160",
        "154,40 154,160",
        "0,100 208,100",
        "54,66 154,66",
        "104,0 104,66",
        "104,100 104,160",
        "0,68 54,68",
        "154,128 208,128",
    ),
    "nursery": (
        "0,0 86,0 86,40 148,40 148,0 234,0 234,184 148,184 148,150 86,150 86,184 0,184",
        "0,78 234,78",
        "0,108 234,108",
        "86,40 86,78",
        "148,40 148,78",
        "86,108 86,150",
        "148,108 148,150",
        "42,0 42,78",
        "191,0 191,78",
        "42,108 42,184",
        "191,108 191,184",
    ),
    "workshop": (
        "0,0 276,0 276,120 205,120 205,162 0,162",
        "0,80 276,80",
        "58,0 58,80",
        "139,0 139,80",
        "204,0 204,80",
        "0,112 205,112 205,80",
        "49,112 49,162",
        "92,112 92,162",
        "156,112 156,162",
        "234,80 234,120",
        "0,46 58,46",
    ),
    "library": (
        "0,0 192,0 192,172 0,172",
        "52,0 52,172",
        "134,0 134,172",
        "0,65 52,65",
        "0,115 52,115",
        "134,48 192,48",
        "134,128 192,128",
        "52,48 134,48",
        "52,128 134,128",
        "96,128 96,172",
        "52,84 88,84 88,48",
        "88,84 88,99 52,99",
    ),
}

SPACE = {
    "fan": (
        "0,0 48,20 98,30 150,30 200,20 248,0 296,112 226,142 162,156 86,156 22,142 -48,112",
        "-24,56 35,81 92,93 156,93 213,81 272,56",
        "48,20 22,142",
        "98,30 86,156",
        "150,30 162,156",
        "200,20 226,142",
        "124,93 124,156",
        "124,30 124,93",
    ),
    "courtyard": (
        "0,0 240,0 240,200 0,200",
        "0,58 240,58",
        "0,142 240,142",
        "68,58 68,142",
        "172,58 172,142",
        "0,96 68,96",
        "172,112 240,112",
        "50,0 50,58",
        "122,0 122,58",
        "190,0 190,58",
        "64,142 64,200",
        "150,142 150,200",
        "196,142 196,200",
    ),
    "sawtooth": (
        "0,0 260,0 260,150 208,126 208,150 156,126 156,150 104,126 104,150 52,126 52,150 0,126",
        "0,58 260,58",
        "0,88 260,88",
        "52,88 52,126",
        "104,88 104,126",
        "156,88 156,126",
        "208,88 208,126",
        "48,0 48,58",
        "110,0 110,58",
        "166,0 166,58",
        "230,0 230,58",
        "110,58 110,88",
    ),
    "dogleg": (
        "0,0 124,0 124,68 162,106 270,106 270,226 130,226 0,96",
        "0,48 76,48 182,154 270,154",
        "0,76 60,76 166,182 270,182",
        "40,0 40,48",
        "76,48 124,0",
        "114,86 128,72",
        "152,124 170,106",
        "226,106 226,154",
        "210,182 210,226",
        "166,182 122,218",
        "106,122 66,162",
        "60,76 20,116",
    ),
    "lantern": (
        "0,54 54,0 170,0 224,54 224,166 170,220 54,220 0,166",
        "60,86 86,60 138,60 164,86 164,134 138,160 86,160 60,134 60,86",
        "0,54 60,86",
        "54,0 86,60",
        "170,0 138,60",
        "224,54 164,86",
        "224,166 164,134",
        "170,220 138,160",
        "54,220 86,160",
        "0,166 60,134",
        "0,110 60,110",
        "164,110 224,110",
        "112,0 112,60",
        "112,160 112,220",
    ),
    "terraces": (
        "0,0 142,0 142,30 206,30 206,60 260,60 260,186 146,186 146,156 80,156 80,126 0,126",
        "0,48 90,48 90,78 158,78 158,108 260,108",
        "0,78 60,78 60,108 128,108 128,138 260,138",
        "48,0 48,48",
        "90,0 90,48",
        "142,30 142,78",
        "206,60 206,108",
        "80,108 80,126",
        "128,138 128,156",
        "180,138 180,186",
        "222,138 222,186",
    ),
    "trapezoid": (
        "0,0 254,0 212,180 42,180",
        "14,60 240,60",
        "21,90 233,90",
        "42,0 56,60",
        "96,0 103,60",
        "158,0 151,60",
        "212,0 198,60",
        "70,90 91,180",
        "127,90 127,180",
        "184,90 163,180",
        "127,130 184,90",
        "70,90 127,130",
    ),
    "switchback": (
        "0,0 276,0 276,208 0,208 0,146 160,146 160,68 0,68",
        "0,34 216,34 216,174 0,174",
        "56,0 56,34",
        "108,0 108,34",
        "178,0 178,34",
        "160,68 216,68",
        "216,64 276,64",
        "216,128 276,128",
        "216,174 276,174",
        "160,146 216,146",
        "70,174 70,208",
        "130,174 130,208",
        "182,174 182,208",
        "86,34 86,68",
        "98,146 98,174",
    ),
}


def layout(name, *, reverse=False):
    paths = []
    for run in (COORD | SPACE | OPTIONS)[name]:
        coords = [tuple(int(n) * 100 for n in pair.split(",")) for pair in run.split()]
        paths.append(LineString(coords if paths else coords + coords[:1]))
    faces = sorted(
        polygonize(union_all(paths)), key=lambda f: (f.centroid.y, f.centroid.x)
    )
    if name == "courtyard":
        faces.remove(max(faces, key=lambda p: p.area))  # open to sky
    boundary = defaultdict(list)
    for i, face in enumerate(faces):
        assert not face.interiors and face.area >= 5e6, (name, face.wkt)
        for a, b in pairwise(face.exterior.coords):
            boundary[tuple(sorted((a, b)))].append(i)
    assert abs(sum(dist(*edge) for edge in boundary) - union_all(paths).length) < 1, (
        name
    )
    edges = sorted(boundary, key=lambda e: (-dist(*e), e))
    outside = [e for e in edges if len(boundary[e]) == 1 and dist(*e) >= 2400]
    entry = min(outside, key=lambda e: (sum(p[1] for p in e), -dist(*e)))
    openings = {e: "door" if e == entry else "window" for e in outside}
    # Connect rooms along long common walls, with some secondary links.
    reached = set(boundary[entry])
    pairs = set()
    while len(reached) < len(faces):
        edge = next(
            e
            for e in edges
            if len(boundary[e]) == 2 and len(reached.intersection(boundary[e])) == 1
        )
        assert dist(*edge) >= 1550
        reached.update(boundary[edge])
        pairs.add(tuple(boundary[edge]))
        openings[edge] = ("door", "sliding", "door", "cased")[len(pairs) % 4]
    for edge in edges:
        link = tuple(boundary[edge])
        if len(link) == 2 and link not in pairs and dist(*edge) >= 3950:
            openings[edge] = "door"
            pairs.add(link)

    walls, spans, rooms, fixtures, links = [], [], [], [], []
    for i, (a, b) in enumerate(edges):
        edge = a, b
        width = 300 if len(boundary[edge]) == 1 else 120 if i % 3 else 200
        start, end = list(map(round, a)), list(map(round, b))
        if edge in openings:
            kind = openings[edge]
            if reverse:
                kind = {"sliding": "cased", "cased": "sliding"}.get(kind, kind)
            length = dist(a, b)
            opening = min(
                length - 600,
                {"door": 950, "window": 2100, "sliding": 1450, "cased": 1600}[kind],
            )
            offset = (length - opening) * (
                0.5 if kind == "window" else (0.35, 0.6)[i % 2]
            )
            if reverse and len(boundary[edge]) == 2:
                offset = length - opening - offset
            left, right = [
                [round(x + (u - x) * d / length) for x, u in zip(a, b)]
                for d in (offset, offset + opening)
            ]
            walls.append(start + left + [width])
            spans.append({"kind": kind, "span": left + right})
            links.append((kind, boundary[edge]))
            start = right
        walls.append(start + end + [width])
    for face in faces:
        ring = [[round(x), round(y)] for x, y in face.simplify(0).exterior.coords[:-1]]
        rooms.append(ring)
        x, y = polylabel(face, tolerance=20).coords[0]
        for dx, dy in [(0, 1450), (0, -1450), (1650, 0), (-1650, 0)]:
            a, b = round(x + dx), round(y + dy)
            box = [
                (a - 600, b - 310),
                (a + 600, b - 310),
                (a + 600, b + 310),
                (a - 600, b + 310),
            ]
            if face.buffer(-200).contains(Polygon(box)):
                fixtures.append(("DESK", [v for pt in box + [box[0]] for v in pt]))
    return walls, spans, rooms, fixtures, links
