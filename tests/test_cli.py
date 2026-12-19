import json
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

from plansetbench import VERSION

ROOT = Path(__file__).resolve().parents[1]
TASK = ROOT / "tasks/sheet-001"
GOLD = ROOT / "verifier/sheet-001"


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
    assert set(result) == {"version", "task_id", "tracks"}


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


def test_hugging_face_round_trip_is_offline_and_separate(tmp_path, monkeypatch):
    monkeypatch.setenv("HF_HUB_OFFLINE", "1")
    monkeypatch.setenv("HF_HUB_DISABLE_TELEMETRY", "1")
    from datasets import load_dataset

    out = tmp_path / "parquet"
    cli("parquet", "--out", out)
    identity = {"task_id": TASK.name, "version": VERSION}
    expected = {
        "tasks": {
            "instruction": (TASK / "instruction.md").read_text(),
            "plan_png": (TASK / "plan.png").read_bytes(),
        },
        "verifier": {
            "cad_json": (GOLD / "cad.json").read_text(),
            "rooms_csv": (GOLD / "rooms.csv").read_text(),
        },
    }
    for name, fields in expected.items():
        path = out / name / "data/test.parquet"
        dataset = load_dataset(
            "parquet",
            data_files={"test": str(path)},
            split="test",
            cache_dir=str(tmp_path / "cache"),
        )
        assert list(dataset) == [identity | fields]
