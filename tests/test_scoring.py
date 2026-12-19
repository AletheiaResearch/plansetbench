import json
from pathlib import Path

import pytest

from plansetbench.scoring import load_plan, score

GOLD = load_plan(Path(__file__).resolve().parents[1] / "verifier/sheet-001")


@pytest.fixture
def submission(tmp_path):
    # Independent reconstruction: split at T junctions, reverse spans and use
    # local room IDs, different row order, capitalization and decimal padding.
    cad = {
        "units": "mm",
        "walls": [
            [0, 0, 1000, 0],
            [2000, 0, 9000, 0],
            [0, 0, 0, 6000],
            [0, 6000, 9000, 6000],
            [9000, 0, 9000, 2600],
            [9000, 2600, 9000, 6000],
            [5000, 6000, 5000, 5100],
            [5000, 3500, 5000, 2600],
            [5000, 2600, 5000, 1700],
            [5000, 800, 5000, 0],
            [9000, 2600, 5000, 2600],
        ],
        "openings": [
            {"kind": "door", "span": [2000, 0, 1000, 0]},
            {"kind": "cased", "span": [5000, 5100, 5000, 3500]},
            {"kind": "door", "span": [5000, 1700, 5000, 800]},
        ],
        "rooms": [
            {"id": "1", "bounds": [5000, 0, 9000, 2600]},
            {"id": "2", "bounds": [0, 0, 5000, 6000]},
            {"id": "3", "bounds": [5000, 2600, 9000, 6000]},
        ],
    }
    (tmp_path / "rooms.csv").write_text(
        "room_id,number,name,area_m2\n"
        "3,202,Seminar,13.6\n1,203,Archive,10.40\n2,201,READING,30\n"
    )
    return cad


def evaluate(path, cad):
    (path / "cad.json").write_text(json.dumps(cad))
    return score(GOLD, path)


def test_equivalent_drafting_scores_full_credit(tmp_path, submission):
    assert evaluate(tmp_path, submission)["score"] == 1


def test_wrong_join_preserves_room_geometry_but_loses_two_rows(tmp_path, submission):
    rooms = submission["rooms"]
    rooms[0]["id"], rooms[2]["id"] = rooms[2]["id"], rooms[0]["id"]
    result = evaluate(tmp_path, submission)
    assert result["components"]["rooms"] == 1
    assert result["components"]["coordination"] == 0.333333
    assert result["score"] == 0.833333


def test_overlaps_and_false_extensions_cannot_replace_missing_wall(
    tmp_path, submission
):
    # 36,500 mm of wall. Remove 500, duplicate 200, fill 300 of the entry.
    submission["walls"][0] = [500, 0, 1300, 0]
    submission["walls"].append([500, 0, 700, 0])
    result = evaluate(tmp_path, submission)
    assert result["components"]["walls"] == round(36000 / 36500, 6)


def test_duplicate_and_omitted_openings_use_one_to_one_credit(tmp_path, submission):
    openings = submission["openings"]
    openings[0] = openings[2]
    assert evaluate(tmp_path, submission)["components"]["openings"] == 0.666667
    openings.pop()
    assert evaluate(tmp_path, submission)["components"]["openings"] == 0.8


@pytest.mark.parametrize(
    "bad_segment", [[0, 0, 1, 1], [0, 0, 0, 0], [False, 0, 1, 0], [1.0, 0, 2, 0]]
)
def test_invalid_segments_score_zero(tmp_path, submission, bad_segment):
    submission["walls"] = [bad_segment]
    result = evaluate(tmp_path, submission)
    assert result["score"] == 0 and result["error"]


def test_missing_or_invalid_files_do_not_crash_verification(tmp_path, submission):
    assert score(GOLD, tmp_path)["score"] == 0
    (tmp_path / "cad.json").write_text('{"units":"cm","units":"mm"}')
    assert "duplicate" in score(GOLD, tmp_path)["error"]
    (tmp_path / "rooms.csv").write_text(
        "room_id,number,name,area_m2\n1,203,Archive,NaN\n"
    )
    assert evaluate(tmp_path, submission)["score"] == 0
    (tmp_path / "rooms.csv").unlink()
    assert score(GOLD, tmp_path)["score"] == 0
