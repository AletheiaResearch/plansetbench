import json
from pathlib import Path

import pytest

from plansetbench.scoring import load_gold, score

FOLD = Path(__file__).resolve().parents[1] / "verifier/fold-01"
HEADER = "level,room_id,number,name,finish,area_m2\n"


@pytest.fixture
def triangle(tmp_path):
    # A 3-4-5 diagonal, a 6 m² footprint and one opening.
    floor = {
        "level": "01",
        "walls": [[0, 0, 3000, 4000, 150]],
        "openings": [{"kind": "sliding", "span": [1000, 0, 2200, 0]}],
        "rooms": [{"id": "a", "polygon": [[0, 0], [3000, 0], [3000, 4000]]}],
    }
    (tmp_path / "rooms.csv").write_text(HEADER + "01,a,007,Office,R2,6.00\n")
    cad = tmp_path / "cad.json"
    cad.write_text(json.dumps({"units": "mm", "floors": [floor]}))
    gold = load_gold(tmp_path)

    def evaluate():
        cad.write_text(json.dumps({"units": "mm", "floors": [floor]}))
        return score(gold, tmp_path)

    return floor, evaluate


def test_equivalent_drafting_and_local_ids(triangle, tmp_path):
    floor, evaluate = triangle
    floor["walls"] = [[3000, 4000, 600, 800, 150], [0, 0, 600, 800, 150]]
    floor["openings"][0]["span"] = [2200, 0, 1000, 0]
    floor["rooms"] = [
        {"id": "q", "polygon": [[3000, 0], [0, 0], [1500, 2000], [3000, 4000]]}
    ]
    (tmp_path / "rooms.csv").write_text(HEADER + "01,q,007,OFFICE,r2,6.00\n")
    assert evaluate()["score"] == 1
    floor["walls"].append(floor["walls"][1])
    assert evaluate()["by_tolerance"]["35mm"]["walls"] == round(10000 / 11000, 6)
    floor["walls"][0][-1] = 300
    assert evaluate()["by_tolerance"]["120mm"]["walls"] == round(2000 / 11000, 6)


def test_tilted_wall_gets_only_in_band_length_regardless_of_splits(triangle):
    floor, evaluate = triangle
    # 100 mm perpendicular offset at the far end, no longitudinal error.
    floor["walls"] = [[0, 0, 2920, 4060, 150]]
    bands = evaluate()["by_tolerance"]
    assert 0.349 < bands["35mm"]["walls"] < 0.351
    assert 0.999 < bands["120mm"]["walls"] < 1
    floor["walls"] = [[0, 0, 1460, 2030, 150], [1460, 2030, 2920, 4060, 150]]
    assert evaluate()["by_tolerance"] == bands
    floor["walls"] = [[0, 0, 4000, -3000, 150]]
    assert evaluate()["by_tolerance"]["120mm"]["walls"] == 0


@pytest.mark.parametrize("offset", [35, 36, 120, 121, 250, 251, 400, 401])
def test_geometry_type_and_coordination_have_separate_limits(triangle, offset):
    floor, evaluate = triangle
    floor["openings"][0]["span"][3] = offset
    for p in floor["rooms"][0]["polygon"]:
        p[0] += offset
    result = evaluate()
    for mm in (35, 120):
        band = result["by_tolerance"][f"{mm}mm"]
        assert band["spans"] == band["rooms"] == int(offset <= mm)
    assert result["opening_types"] == int(offset <= 250)
    assert result["coordination"] == int(offset <= 400)


def test_duplicate_predictions_cannot_replace_a_missing_span(triangle):
    floor, evaluate = triangle
    floor["openings"].append({"kind": "door", "span": [2200, 0, 1000, 0]})
    result = evaluate()
    assert result["by_tolerance"]["35mm"]["spans"] == 0.666667
    assert result["opening_types"] < 1
    floor["openings"].reverse()
    assert evaluate() == result


def test_area_must_agree_with_both_boundaries(triangle, tmp_path):
    floor, evaluate = triangle
    csv = tmp_path / "rooms.csv"
    csv.write_text(HEADER + "01,a,007,Office,R2,6.12\n")
    assert evaluate()["coordination"] == 1
    csv.write_text(HEADER + "01,a,007,Office,R2,6.13\n")
    assert evaluate()["coordination"] == 0
    csv.write_text(HEADER + "01,a,007,Office,R2,6.00\n")
    floor["rooms"][0]["polygon"][2][1] = 4100
    result = evaluate()
    assert result["by_tolerance"]["120mm"]["rooms"] == 1
    assert result["by_field"] == {"number": 1, "name": 1, "finish": 1, "area": 0}


def test_archive_masks_are_verifier_only_and_area_still_follows_the_drawing(
    triangle, tmp_path
):
    floor, evaluate_original = triangle
    (tmp_path / "issue.json").write_text(
        json.dumps({"sheet.png": "a" * 64, "instruction.md": "b" * 64})
    )
    matrix = tmp_path / "rooms.csv"
    header = HEADER + "01,a,007,-,-,"
    matrix.write_text(header + "6.00\n")
    scan = load_gold(tmp_path)
    floor["walls"][0][-1] = 240
    # Altering the width, filling absent columns and adding issue.json to the
    # submission must not switch an ordinary plan to archival scoring.
    matrix.write_text(HEADER + "01,a,007,Other,N1,6.00\n")
    assert evaluate_original()["score"] == 0
    assert score(scan, tmp_path)["score"] == 1
    matrix.write_text(header + "6.13\n")
    assert score(scan, tmp_path)["coordination"] == 0
    floor["rooms"][0]["polygon"][2][1] = 4180  # Now 6.27 m².
    (tmp_path / "cad.json").write_text(json.dumps({"units": "mm", "floors": [floor]}))
    matrix.write_text(header + "6.36\n")
    assert score(scan, tmp_path)["coordination"] == 1
    matrix.write_text(header + "6.37\n")
    assert score(scan, tmp_path)["coordination"] == 0


def test_latest_issue_and_spatial_join_on_repeated_floor_keys(tmp_path):
    gold = load_gold(FOLD)
    cad = json.loads((FOLD / "cad.json").read_text())
    lower, upper = cad["floors"]
    # A501 moves the slider and the upper stair wall. The base plans are stale.
    assert {"kind": "sliding", "span": [19650, 6200, 21250, 6200]} in lower["openings"]
    assert [4300, 8600, 4300, 14400, 150] in upper["walls"]
    assert [4000, 8600, 4000, 14400, 150] in lower["walls"]
    assert gold.rows["02", "zone-13"][:3] == ("210", "sample room", "E1")
    assert gold.rows["01", "zone-13"][:3] == ("109", "dry lab", "R2")
    a, b = lower["rooms"][:2]
    a["id"], b["id"] = b["id"], a["id"]
    (tmp_path / "cad.json").write_text(json.dumps(cad))
    (tmp_path / "rooms.csv").write_bytes((FOLD / "rooms.csv").read_bytes())
    result = score(gold, tmp_path)
    assert result["geometry"] == result["opening_types"] == 1
    assert result["coordination"] == result["by_field"]["number"] == round(26 / 28, 6)
    assert result["score"] == round((26 / 28) ** (1 / 3), 6)


def test_opening_typing_is_macro_averaged(tmp_path):
    cad = json.loads((FOLD / "cad.json").read_text())
    for floor in cad["floors"]:
        for opening in floor["openings"]:
            if opening["kind"] in ("sliding", "cased"):
                opening["kind"] = "door"
    (tmp_path / "cad.json").write_text(json.dumps(cad))
    (tmp_path / "rooms.csv").write_bytes((FOLD / "rooms.csv").read_bytes())
    result = score(load_gold(FOLD), tmp_path)
    assert result["geometry"] == result["coordination"] == 1
    assert result["by_kind"] == {
        "sliding": 0,
        "cased": 0,
        "door": round(34 / 47, 6),
        "window": 1,
    }
    assert result["opening_types"] == round((34 / 47 + 1) / 4, 6)


@pytest.mark.parametrize(
    "bad_field",
    [
        {"level": "1"},
        {"walls": [[0, 0, 100, 0, False]]},
        {"openings": [{"span": [0, 0, 0, 0], "kind": "door"}]},
        {"rooms": [{"id": "a", "polygon": [[0, 0], [2, 4], [4, 0], [0, 3]]}]},
        {"rooms": [{"id": "a", "polygon": [[0, 0], [2, 4], [4, 0], [0, 0]]}]},
    ],
)
def test_malformed_building_returns_diagnostic(triangle, bad_field):
    floor, evaluate = triangle
    floor.update(bad_field)
    result = evaluate()
    assert result["ranking"] and result["score"] == 0 and result["error"]


def test_packet_mask_clips_both_sides_but_keeps_shared_edges(triangle, tmp_path):
    floor, _ = triangle
    case = FOLD.parent / "bay-02"
    spec = json.loads((case / "packet.json").read_text())
    spec["source"] = str((case / spec["source"]).resolve())
    spec["unscored"] = [
        {"level": "01", "bounds_mm": [600, 0, 1800, 3000], "reason": "service area"}
    ]
    (tmp_path / "packet.json").write_text(json.dumps(spec))
    (tmp_path / "instruction.md").write_text("Return the coordinated plan.")
    gold = load_gold(tmp_path)
    # A 5 m diagonal crosses the box from (600,800) to (1800,2400).
    assert len(gold.walls) == 2 and len(gold.openings) == 1
    floor["walls"] = [
        [3000, 4000, 1800, 2400, 150],
        [600, 800, 0, 0, 150],
        [1234, 11, 1234, 2639, 100],
    ]
    floor["openings"].append({"kind": "cased", "span": [800, 1500, 1500, 1500]})
    floor["rooms"].append({"id": "b", "polygon": [[600, 0], [1700, 0], [700, 900]]})
    with (tmp_path / "rooms.csv").open("a") as rows:
        rows.write("01,b,003,Storage,F1,0.50\n")

    def evaluate():
        (tmp_path / "cad.json").write_text(
            json.dumps({"units": "mm", "floors": [floor]})
        )
        return score(gold, tmp_path)

    assert evaluate()["score"] == 1
    floor["walls"].append([600, 0, 600, 1000, 100])
    floor["openings"][1]["span"][2] = 2000
    floor["rooms"][1]["polygon"][2][1] = 3100
    result = evaluate()
    assert result["by_tolerance"]["35mm"] == {
        "walls": round(6000 / 7000, 6),
        "spans": 0.666667,
        "rooms": 0.666667,
    }
    assert result["coordination"] == 0.666667


def test_bay_issued_changes_and_location(tmp_path):
    case = FOLD.parent / "bay-02"
    gold = load_gold(case)
    assert len(gold.rooms) == 28 and len(gold.openings) == 84
    # West mirrored unit, entry 12 to 48 inches east of grid 1 on grid C.
    assert ("05", "door", (305, 1829), (1219, 1829)) in gold.openings
    assert ("05", 203, (0, 1829), (0, 10668)) in gold.walls
    assert {row[0] for row in gold.rows.values() if row[2] == "CPT-3"} == {
        "505",
        "506",
        "521",
        "522",
    }
    cad = json.loads((case / "cad.json").read_text())
    (tmp_path / "cad.json").write_text(json.dumps(cad))
    rows = (case / "rooms.csv").read_text()
    (tmp_path / "rooms.csv").write_text(rows.replace("CPT-3", "CPT-1"))
    stale = score(gold, tmp_path)
    assert stale["geometry"] == stale["opening_types"] == 1
    assert stale["coordination"] == round(24 / 28, 6)
    (tmp_path / "rooms.csv").write_text(rows)
    for op in cad["floors"][0]["openings"]:
        if op["kind"] == "sliding":
            op["kind"] = "door"
    (tmp_path / "cad.json").write_text(json.dumps(cad))
    swing = score(gold, tmp_path)
    assert swing["geometry"] == swing["coordination"] == 1
    assert swing["by_kind"] == {"door": round(108 / 110, 6), "window": 1, "sliding": 0}
