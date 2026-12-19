import csv
import struct
from pathlib import Path

import pytest

from plansetbench.scoring import load_gold, score

ARCHIVE = Path(__file__).resolve().parents[1] / "archive"
with (ARCHIVE / "inventory.csv").open() as f:
    SHEETS = list(csv.DictReader(f))


def test_scan_inventory_matches_issued_sheets():
    tasks = ARCHIVE / "tasks"
    assert {r["task_id"] for r in SHEETS} == {p.name for p in tasks.iterdir()}
    for field in ("task_id", "survey", "master_url", "master_sha256"):
        assert len({r[field] for r in SHEETS}) == len(SHEETS)
    for r in SHEETS:
        task = tasks / r["task_id"]
        with (task / "sheet.png").open("rb") as image:
            width, height, depth, color = struct.unpack_from(
                ">IIBB", image.read(26), 16
            )
        assert (width, height) == (int(r["width_px"]), int(r["height_px"]))
        assert (depth, color) == (8, 0)  # grayscale without alpha
        brief = (task / "instruction.md").read_text()
        assert f"{width} × {height}" in brief
        assert f"{r['mm_per_px']} mm" in brief
        assert (
            f"{r['survey']} sheet {r['sheet']}, {r['delineator']}, {r['year']}" in brief
        )


# Spot measurements in full PNG pixels from the top left. Comparing a tracing
# to itself cannot catch a flipped axis, stacked levels or a wrong reduction.
@pytest.mark.parametrize(
    "site,level,kind,jambs",
    [
        ("dodgeville", "01", "door", (1184, 1928, 1276, 1929)),
        ("dodgeville", "02", "window", (3051, 1938, 3100, 1938)),
        ("williamsburg", "01", "window", (1046, 990, 1046, 1091)),
        ("gallipolis", "01", "cased", (1872, 1252, 1872, 1360)),
        ("vermilion", "01", "door", (1862, 1447, 1863, 1547)),
        ("matheson", "01", "window", (1941, 1975, 1980, 1975)),
        ("iolani", "01", "cased", (1555, 1463, 1555, 1655)),
        ("hearne", "01", "door", (2267, 788, 2416, 861)),
        ("hearne", "01", "sliding", (1114, 1024, 1286, 1024)),
        ("moulton", "01", "cased", (1173, 1807, 1243, 1807)),
        ("moulton", "02", "door", (3006, 1808, 3114, 1807)),
    ],
)
def test_scan_jamb_registration(site, level, kind, jambs):
    task = f"archive-{site}"
    row = next(r for r in SHEETS if r["task_id"] == task)
    height, scale = int(row["height_px"]), float(row["mm_per_px"])
    gold = load_gold(ARCHIVE / "verifier" / task)
    assert any(
        (x / scale, height - y / scale, u / scale, height - v / scale)
        == pytest.approx(jambs, abs=3)
        for floor, opening, a, b in gold.openings
        if (floor, opening) == (level, kind)
        for (x, y), (u, v) in ((a, b), (b, a))
    )


def test_circled_room_letters_are_numbers():
    path = ARCHIVE / "verifier/archive-gallipolis"
    gold = load_gold(path)
    assert sorted(row[0] for row in gold.rows.values()) == list("ABCDE")
    assert score(gold, path)["by_field"] == {"number": 1, "area": 1}
