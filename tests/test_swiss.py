"""Check the issued residential floors without needing the source archive."""

import csv
import json
from itertools import combinations
from math import sqrt
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DEV = ROOT / "development"


def test_swiss_floors_are_distinct_and_disjoint():
    shapely = pytest.importorskip("shapely")
    layouts = {}
    for case in sorted((DEV / "verifier").glob("swiss-*")):
        (floor,) = json.loads((case / "cad.json").read_text())["floors"]
        rooms = {r["id"]: shapely.Polygon(r["polygon"]) for r in floor["rooms"]}
        with (case / "rooms.csv").open() as f:
            for row in csv.DictReader(f):
                polygon = rooms[row["room_id"]]
                assert polygon.is_valid
                assert polygon.area / 1e6 == pytest.approx(
                    float(row["area_m2"]), abs=0.005
                )
        pairs = list(combinations(rooms.values(), 2))
        assert all(a.intersection(b).area == 0 for a, b in pairs), case.name

        # A rotated, reflected or rescaled floor is still the same building.
        total = sum(p.area for p in rooms.values())
        shares = sorted(p.area / total for p in rooms.values())
        distances = sorted(
            a.centroid.distance(b.centroid) / sqrt(total) for a, b in pairs
        )
        for name, signature in layouts.items():
            assert shares + distances != pytest.approx(signature, abs=0.001), (
                case.name,
                name,
            )
        layouts[case.name] = shares + distances


def test_party_walls_merge_only_the_common_solid_axis(monkeypatch):
    pytest.importorskip("shapely")
    monkeypatch.syspath_prepend(str(ROOT / "authoring"))
    from swiss import merge_party_walls

    walls = [
        [0, 0, 3000, 4000, 200],
        [6000, 8000, 1501, 2000, 200],
        [4500, 6000, 3000, 4000, 200],
        [6600, 8800, 7200, 9600, 200],  # beyond a doorway
        [0, 200, 3000, 4200, 200],  # parallel
        [3000, 4000, 7000, 1000, 200],  # transverse
        [3000, 4000, 4500, 6000, 120],  # different width
    ]
    merged = merge_party_walls(walls)
    assert len(merged) == 5
    assert sorted((merged[0][:2], merged[0][2:4])) == [[0, 0], [6000, 8000]]
    assert merged[0][4] == 200
    assert merged[1:] == walls[3:]
