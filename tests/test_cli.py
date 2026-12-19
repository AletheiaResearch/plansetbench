import json
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

from plansetbench import VERSION

ROOT = Path(__file__).resolve().parents[1]
TASK = ROOT / "tasks/sheet-001"
GOLD = ROOT / "verifier/sheet-001"
FOLD = ROOT / "tasks/fold-01"
ISSUED = ROOT / "verifier/fold-01"
VIEWS = ("vector", "dxf", "dwg", "raster", "scan", "warped")


def cli(*args):
    return subprocess.run(
        [sys.executable, "-m", "plansetbench", *args],
        capture_output=True,
        text=True,
        check=True,
        cwd=ROOT,
    ).stdout


@pytest.fixture
def runs(tmp_path):
    out = tmp_path / "runs"
    subprocess.run(
        [sys.executable, ROOT / "examples/make_controls.py", out], check=True
    )
    return sorted(out.iterdir())


def test_controls_are_reproducible_and_diagnose_distinct_errors(runs):
    raw = cli("compare", "--gold", GOLD, *runs)
    assert raw == cli("compare", "--gold", GOLD, *reversed(runs))
    controls = json.loads(raw)["tracks"]["control"]
    assert controls["correct"]["score"] == 1
    door = controls["false-door"]
    assert door == json.loads(cli("score", "--gold", GOLD, runs[1]))
    assert door["score"] == 0.916667
    assert door["components"]["openings"] == 0.666667
    swap = controls["swapped-numbers"]
    assert swap["score"] == 0.833333
    assert swap["components"]["coordination"] == 0.333333


def test_compares_within_tracks_only(runs):
    for run, track in zip(runs, ("agent", "pipeline", "vision"), strict=True):
        meta = {
            "version": VERSION,
            "task_id": TASK.name,
            "track": track,
            "system": "fixture",
        }
        (run / "run.json").write_text(json.dumps(meta))
    result = json.loads(cli("compare", "--gold", GOLD, *runs))
    scores = {k: v["fixture"]["score"] for k, v in result["tracks"].items()}
    assert scores == {"agent": 1, "pipeline": 0.916667, "vision": 0.833333}
    assert result["ranking_projects"] == 0
    assert not any(group["fixture"]["ranking"] for group in result["tracks"].values())


def test_six_presentations_count_as_one_project(tmp_path):
    runs = []
    for view in VIEWS:
        run = shutil.copytree(ISSUED, tmp_path / view)
        meta = {
            "version": VERSION,
            "task_id": FOLD.name,
            "track": "agent",
            "system": "fixture",
            "presentation": view,
        }
        (run / "run.json").write_text(json.dumps(meta))
        runs.append(run)
    # Missing the submission for a declared trial is different from not running it.
    (runs[-1] / "rooms.csv").unlink()
    partial = json.loads(cli("compare", "--gold", ISSUED, *runs[:-1]))
    assert partial["tracks"]["agent"]["fixture"]["project_score"] is None
    complete = cli("compare", "--gold", ISSUED, *runs)
    assert complete == cli("compare", "--gold", ISSUED, *reversed(runs))
    report = json.loads(complete)
    assert report["ranking_projects"] == 1
    entry = report["tracks"]["agent"]["fixture"]
    assert entry["project_score"] == round(5 / 6, 6)
    assert entry["presentations"]["warped"]["score"] == 0
    with pytest.raises(subprocess.CalledProcessError):
        cli("compare", "--gold", ISSUED, *runs, runs[0])


@pytest.mark.parametrize("field", ["task_id", "version", "track"])
def test_rejects_incompatible_runs(runs, field):
    manifest = runs[0] / "run.json"
    meta = json.loads(manifest.read_text())
    meta[field] = "other"
    manifest.write_text(json.dumps(meta))
    with pytest.raises(subprocess.CalledProcessError) as error:
        cli("compare", "--gold", GOLD, *runs)
    assert error.value.returncode == 2


def test_harbor_export_keeps_answers_out_of_solver_context(tmp_path, runs):
    cli("harbor", TASK, "--gold", GOLD, "--out", tmp_path)
    root = tmp_path / TASK.name
    config = tomllib.loads((root / "task.toml").read_text())
    assert config["verifier"]["environment_mode"] == "separate"
    assert config["task"]["version"] == VERSION
    assert not (root / "solution").exists()
    assert (root / "instruction.md").read_bytes() == (
        TASK / "instruction.md"
    ).read_bytes()
    env = root / "environment"
    assert {p.name for p in env.iterdir()} == {
        "plan.png",
        "Dockerfile",
        "docker-compose.yaml",
    }
    assert (env / "plan.png").read_bytes() == (TASK / "plan.png").read_bytes()
    assert "network_mode: none" in (env / "docker-compose.yaml").read_text()
    assert (root / "tests/scoring.py").read_bytes() == (
        ROOT / "src/plansetbench/scoring.py"
    ).read_bytes()
    replay = tmp_path / "replay"
    cli("harbor", TASK, "--gold", GOLD, "--out", replay, "--replay", runs[1])
    for name in ("rooms.csv", "cad.json"):
        assert (root / "tests/gold" / name).read_bytes() == (GOLD / name).read_bytes()
        assert (replay / TASK.name / "solution" / name).read_bytes() == (
            runs[1] / name
        ).read_bytes()
    # Refusing a dirty destination also prevents stale solver files in an export.
    with pytest.raises(subprocess.CalledProcessError):
        cli("harbor", TASK, "--gold", GOLD, "--out", replay)


@pytest.mark.parametrize("view", VIEWS)
def test_harbor_includes_only_selected_sheets(tmp_path, view):
    cli("harbor", FOLD, "--gold", ISSUED, "--presentation", view, "--out", tmp_path)
    root = tmp_path / f"fold-01-{view}"
    config = tomllib.loads((root / "task.toml").read_text())
    assert config["metadata"] == {
        "project_id": "fold-01",
        "presentation": view,
        "ranking": True,
    }
    assert config["verifier"]["environment_mode"] == "separate"
    assert not (root / "solution").exists()
    env = root / "environment"
    sheets = {p.name: p.read_bytes() for p in (FOLD / view).iterdir()}
    assert {p.name for p in env.iterdir()} == set(sheets) | {
        "Dockerfile",
        "docker-compose.yaml",
    }
    for name, content in sheets.items():
        assert (env / name).read_bytes() == content
    for name in ("cad.json", "rooms.csv"):
        assert (root / "tests/gold" / name).read_bytes() == (ISSUED / name).read_bytes()


def test_harbor_refuses_unspecified_or_tampered_view(tmp_path):
    task = tmp_path / FOLD.name
    shutil.copytree(FOLD / "warped", task / "warped")
    for filename in ("inputs.json", "instruction.md"):
        shutil.copyfile(FOLD / filename, task / filename)
    args = ("harbor", task, "--gold", ISSUED, "--out", tmp_path / "output")
    with pytest.raises(subprocess.CalledProcessError) as error:
        cli(*args)
    assert "choose one" in error.value.stderr
    (task / "warped/A101.jpg").write_bytes((FOLD / "raster/A101.png").read_bytes())
    with pytest.raises(subprocess.CalledProcessError) as error:
        cli(*args, "--presentation", "warped")
    assert "unverified sheet" in error.value.stderr
    assert not (tmp_path / "output").exists()


def test_hugging_face_round_trip_is_offline_and_separate(tmp_path, monkeypatch):
    monkeypatch.setenv("HF_HUB_OFFLINE", "1")
    monkeypatch.setenv("HF_HUB_DISABLE_TELEMETRY", "1")
    from datasets import load_dataset

    out = tmp_path / "parquet"
    assert json.loads(cli("parquet", "--out", out))["ranking_projects"] == 1

    def load(name):
        path = out / name / "data/test.parquet"
        return load_dataset(
            "parquet",
            data_files={"test": str(path)},
            split="test",
            cache_dir=str(tmp_path / "cache" / name),
        )

    for view in (*VIEWS, "smoke"):
        task = TASK if view == "smoke" else FOLD
        paths = [TASK / "plan.png"] if task == TASK else sorted((task / view).iterdir())
        (row,) = load(f"tasks/{view}")
        assert row == {
            "task_id": task.name,
            "version": VERSION,
            "ranking": task == FOLD,
            "presentation": view,
            "instruction": (task / "instruction.md").read_text(),
            "files": [{"name": p.name, "content": p.read_bytes()} for p in paths],
        }
    # The evaluator has one answer per project, never one per presentation.
    gold = list(load("verifier"))
    assert len(gold) == 2
    for row, path in zip(gold, (ISSUED, GOLD), strict=True):
        assert row["task_id"] == path.name and row["version"] == VERSION
        reference = tmp_path / path.name
        reference.mkdir()
        (reference / "cad.json").write_text(row["cad_json"])
        (reference / "rooms.csv").write_text(row["rooms_csv"])
        result = json.loads(cli("score", "--gold", reference, path))
        assert result["score"] == 1 and result["ranking"] == row["ranking"]
