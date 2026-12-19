"""Read only the selected floors of Swiss Dwellings 3.0.0, geometries.csv."""

import csv
import hashlib
import io
import zipfile
from collections import defaultdict
from math import dist

from shapely import LineString, from_wkt, get_parts, total_bounds, union_all
from shapely.affinity import translate

FIELDS = ("site_id", "building_id", "plan_id", "floor_id")
# Freeze the selection even when the exclusion manifest grows. Fail on new overlap.
SOURCES = {
    "oblique-pair": (210, 399, 1054, 1588),
    "three-loggias": (19, 249, 563, 970),
    "offset-blocks": (1067, 2190, 6096, 9992),
    "hinge": (1104, 2244, 6255, 10290),
    "splayed-end": (11271, 17092, 38994, 45254),
    "wet-cores": (11279, 17186, 39293, 45747),
    "stepped-pair": (208, 397, 1048, 1580),
    "elbow": (317, 647, 1797, 2743),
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
    return {name: convert(floors[name]) for name in SOURCES}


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
