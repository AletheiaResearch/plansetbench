"""Read only the selected floors of Swiss Dwellings 3.0.0, geometries.csv."""

import csv
import hashlib
import io
import zipfile
from collections import defaultdict
from itertools import combinations
from math import dist

from shapely import LineString, from_wkt, get_parts, total_bounds, union_all
from shapely.affinity import translate

FIELDS = ("site_id", "building_id", "plan_id", "floor_id")
# Preserve the published pilot's wall segmentation and sheet bytes.
PILOT = {
    "oblique-pair": (210, 399, 1054, 1588),
    "three-loggias": (19, 249, 563, 970),
    "offset-blocks": (1067, 2190, 6096, 9992),
    "hinge": (1104, 2244, 6255, 10290),
    "splayed-end": (11271, 17092, 38994, 45254),
    "wet-cores": (11279, 17186, 39293, 45747),
    "stepped-pair": (208, 397, 1048, 1580),
    "elbow": (317, 647, 1797, 2743),
}
SOURCES = {
    **PILOT,
    "taper": (186, 374, 981, 1498),
    "knee": (3529, 5411, 15243, 23760),
    "crossbar": (10129, 14731, 33393, 39121),
    "raked-corner": (10579, 15266, 34551, 39764),
    "half-round": (200, 389, 1023, 1550),
    "bay-rhythm": (1797, 2894, 8209, 13256),
    "folded-entry": (3262, 4946, 14304, 22533),
    "sloping-gable": (3503, 5385, 15195, 23733),
    "diagonal-link": (149, 316, 9101, 14754),
    "twin-lobbies": (766, 1665, 4788, 7472),
    "wraparound": (676, 3127, 9529, 15360),
    "stair-well": (1156, 3281, 43091, 49859),
    "pinch": (1003, 2085, 5752, 9396),
    "cross-passage": (3845, 5913, 16247, 24870),
    "deep-balconies": (780, 1686, 4849, 7565),
    "bridge": (776, 1676, 6726, 11118),
    "double-notch": (295, 557, 1505, 2246),
    "saw-edge": (1038, 2130, 5885, 9625),
    "bow-court": (338, 709, 2004, 3009),
    "projecting-bays": (277, 507, 1343, 2013),
    "broad-ends": (2326, 3407, 9505, 15316),
    "paired-gables": (769, 1666, 4791, 7477),
    "drum": (2269, 3277, 8977, 14509),
    "flanked-gallery": (11892, 18566, 43791, 50780),
    "corner-turn": (725, 1557, 6682, 11035),
    "staggered-court": (11743, 18329, 42799, 49503),
    "long-hall": (255, 464, 1213, 47597),
    "alternating-bays": (690, 2361, 41020, 47152),
    "central-return": (301, 575, 1570, 2361),
    "service-spine": (924, 1956, 5353, 8568),
    "linear-stack": (888, 1897, 5268, 8397),
    "cross-wings": (1029, 2116, 5858, 9574),
}


def check_sites(exclusions):
    with exclusions.open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if len(rows) < 48:
        raise ValueError("incomplete pilot exclusions")
    for index, key in enumerate(FIELDS):
        selected = {ids[index] for ids in SOURCES.values()}
        prior = {int(r[key]) for r in rows}
        if len(selected) != len(SOURCES) or selected & prior:
            raise ValueError(f"repeated or excluded {key}")
        print(f"{key}: {len(selected)} selected, {len(prior)} excluded, 0 shared")


def read_floors(archive, exclusions):
    check_sites(exclusions)
    with archive.open("rb") as f:
        if (
            hashlib.file_digest(f, "md5").hexdigest()
            != "3b7915ecd5bf8e492a3e78c598b74123"
        ):
            raise ValueError("expected the Zenodo 7788422 v3.0.0 archive")
    floors = defaultdict(list)
    keys = {tuple(map(str, k)): name for name, k in SOURCES.items()}
    sites = {k[0] for k in keys}
    with (
        zipfile.ZipFile(archive) as z,
        z.open("swiss-dwellings-v3.0.0/geometries.csv") as data,
    ):
        for row in csv.DictReader(io.TextIOWrapper(data, encoding="utf-8")):
            if row["site_id"] in sites:
                name = keys.get(tuple(row[k] for k in FIELDS))
                if name:
                    floors[name].append(row)
    result = {}
    for name in SOURCES:
        walls, openings, rooms, fixtures = convert(floors[name])
        if name not in PILOT:
            walls = merge_party_walls(walls)
        result[name] = walls, openings, rooms, fixtures
    return result


def merge_party_walls(walls):
    """Two units can describe different lengths of the same solid wall."""
    merged = []
    for x, y, u, v, width in walls:
        a, b = (x, y), (u, v)
        for i in range(len(merged) - 1, -1, -1):
            r, s, t, z, other = merged[i]
            if other != width:
                continue
            points = (a, b, (r, s), (t, z))
            start, end = max(combinations(points, 2), key=lambda pair: dist(*pair))
            length = dist(start, end)
            if length >= dist(a, b) + dist((r, s), (t, z)):
                continue
            # Rounding both ends to whole mm can move their axes by up to √2 mm.
            dx, dy = end[0] - start[0], end[1] - start[1]
            if all(
                abs(dx * (q - start[1]) - dy * (p - start[0])) <= 1.5 * length
                for p, q in points
            ):
                merged.pop(i)
                a, b = start, end
        merged.append([*a, *b, width])
    return merged


def axis(polygon):
    corners = list(polygon.minimum_rotated_rectangle.exterior.coords)
    a, b, c, d = corners[:4]
    if dist(a, b) > dist(b, c):
        a, b, c, d = b, c, d, a
    ends = [((x + u) / 2, (y + v) / 2) for (x, y), (u, v) in [(a, b), (c, d)]]
    return LineString(ends), dist(a, b)


def mm(line):
    return [round(v * 1000) for point in line.coords for v in point]


def convert(rows):
    # Party walls and entry openings occur in several units on the same floor.
    rows = list({(r["entity_type"], r["geometry"]): r for r in rows}.values())
    polygons = from_wkt([r["geometry"] for r in rows])
    left, bottom, *_ = total_bounds(polygons)
    walls, openings, spaces, fixtures, cuts = [], [], [], [], []
    for r, raw in zip(rows, polygons, strict=True):
        p = translate(raw, -left, -bottom)
        category, label = r["entity_type"], r["entity_subtype"]
        if category == "opening":
            line, _ = axis(p)
            kind = "window" if label == "WINDOW" else "door"
            openings.append({"kind": kind, "span": mm(line)})
            cuts.append(p)
        elif label == "WALL":
            line, width = axis(p)
            if line.length >= 0.25 and line.length > width * 1.25:
                walls.append(
                    (line, min((120, 200, 300), key=lambda w: abs(w - width * 1000)))
                )
        elif category == "feature":
            fixtures.append((label, mm(p.exterior)))
        elif (
            category == "area" and r["unit_usage"] == "RESIDENTIAL" and label != "SHAFT"
        ):
            face = p.simplify(0.010)
            assert not face.interiors and face.is_valid
            ring = [
                [round(x * 1000), round(y * 1000)] for x, y in face.exterior.coords[:-1]
            ]
            spaces.append((label.replace("_", " "), ring))
    # Source walls continue through door/window polygons. Score the solid runs.
    voids = union_all(cuts)
    solids = []
    seen = set()
    for line, width in walls:
        for piece in get_parts(line.difference(voids)):
            if piece.length < 0.12:
                continue
            x, y, u, v = mm(piece)
            key = tuple(sorted(((x, y), (u, v))))
            if key not in seen:
                solids.append([x, y, u, v, width])
                seen.add(key)
    return solids, openings, spaces, fixtures
