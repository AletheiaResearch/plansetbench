import csv
import hashlib
import json
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest
from pypdf import PdfReader, PdfWriter

from plansetbench import VERSION

ROOT = Path(__file__).resolve().parents[1]
TASK = ROOT / "tasks/sheet-001"
GOLD = ROOT / "verifier/sheet-001"
FOLD = ROOT / "tasks/fold-01"
ISSUED = ROOT / "verifier/fold-01"
BAY = ROOT / "verifier/bay-02"
PDF = ROOT / "examples/bay-02/packet.pdf"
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
        "category": "fold",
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


@pytest.fixture
def private_case(tmp_path):
    case = shutil.copytree(BAY, tmp_path / "cases" / "local-01")
    source = shutil.copyfile(PDF, tmp_path / "original.pdf")
    manifest = case / "packet.json"
    spec = json.loads(manifest.read_text())
    spec.update(source="../../original.pdf", rights="cleared-local")
    spec["views"][0]["label"] = "verifier only"
    manifest.write_text(json.dumps(spec))
    return case, source, spec


def test_private_intake_gives_only_reviewed_instruction_and_original_bytes(
    private_case, tmp_path
):
    case, source, spec = private_case
    (case / "extra.dwg").write_bytes(b"not for solvers")
    out = tmp_path / "blind"
    report = json.loads(cli("packet", case, "--out", out))
    assert report == {"input_sha256": spec["sha256"], "staged": True}
    assert {p.name for p in out.iterdir()} == {"packet.pdf", "instruction.md"}
    assert (out / "packet.pdf").read_bytes() == source.read_bytes() == PDF.read_bytes()
    assert (out / "instruction.md").read_bytes() == (
        BAY / "instruction.md"
    ).read_bytes()
    assert not any(
        s in (out / "instruction.md").read_text()
        for s in ("verifier only", "A205", "page 7", "SK09")
    )
    assert json.loads(cli("score", "--gold", case, BAY))["score"] == 1
    with pytest.raises(subprocess.CalledProcessError):
        cli("packet", case, "--out", out)
    source.write_bytes(source.read_bytes() + b" ")
    with pytest.raises(subprocess.CalledProcessError) as error:
        cli("score", "--gold", case, BAY)
    assert "checksum" in error.value.stderr


@pytest.mark.parametrize(
    ("field", "bad"),
    [
        ("rights", "pending"),
        ("views", []),
        ("page", 0),
        ("page", 11),
        ("page", True),
        ("box", [0, 0.4, 0.5, 0.3]),
        ("box", [0, 0, 1.1, 1]),
        ("reason", " "),
        ("level", "04"),
        ("bounds_mm", [100, 0, 100, 100]),
        ("unscored", None),
        ("sha256", "unverified"),
    ],
)
def test_bad_packet_never_stages(private_case, tmp_path, field, bad):
    case, _, spec = private_case
    target = (
        spec
        if field in spec
        else spec["views"][0]
        if field in ("page", "box")
        else spec["unscored"][0]
    )
    target[field] = bad
    (case / "packet.json").write_text(json.dumps(spec))
    out = tmp_path / "solver"
    with pytest.raises(subprocess.CalledProcessError) as error:
        cli("packet", case, "--out", out)
    assert error.value.returncode == 2 and not out.exists()


def test_auxiliary_attachment_blocks_intake(private_case):
    case, source, spec = private_case
    writer = PdfWriter()
    for _ in range(10):
        writer.add_blank_page(width=72, height=72)
    writer.add_attachment("extra.dwg", b"auxiliary")
    writer.write(source)
    spec["sha256"] = hashlib.sha256(source.read_bytes()).hexdigest()
    (case / "packet.json").write_text(json.dumps(spec))
    with pytest.raises(subprocess.CalledProcessError) as error:
        cli("packet", case)
    assert "attachments" in error.value.stderr


def test_private_paths_and_exports_fail_closed(private_case, tmp_path):
    case, _, spec = private_case
    out = tmp_path / "blocked"
    for command in [
        ("harbor", case, "--gold", case),
        ("parquet", "--tasks", case.parent, "--verifier", case.parent),
    ]:
        with pytest.raises(subprocess.CalledProcessError) as error:
            cli(*command, "--out", out)
        assert "local only" in error.value.stderr and not out.exists()
    checkout = tmp_path / "checkout"
    (checkout / ".git").mkdir(parents=True)
    with pytest.raises(subprocess.CalledProcessError) as error:
        cli("packet", case, "--out", checkout / "solver")
    assert "outside Git" in error.value.stderr
    spec["source"] = str(shutil.copyfile(PDF, checkout / "source.pdf"))
    (case / "packet.json").write_text(json.dumps(spec))
    with pytest.raises(subprocess.CalledProcessError) as error:
        cli("packet", case)
    assert "outside Git" in error.value.stderr


def test_original_packet_has_distinct_plot_overlay_and_scan():
    pdf = PdfReader(PDF)
    assert len(pdf.pages) == 10
    overlay, plot, scan = pdf.pages[5], pdf.pages[6], pdf.pages[9]
    assert plot.rotation == 90 and tuple(plot.mediabox) == (0, 0, 2160, 3024)
    assert len(plot.images) == 0 and not plot.extract_text().strip()

    def paths(page):
        return sum(
            op in (b"S", b"B*", b"f*") for _, op in page.get_contents().operations
        )

    assert paths(plot) > 10000
    assert len(overlay.images) == 48 and paths(overlay) > 0
    assert len(scan.images) == 1 and paths(scan) == 0


def test_packet_run_matches_only_its_verified_input(tmp_path):
    run = tmp_path / "run"
    run.mkdir()
    for name in ("cad.json", "rooms.csv"):
        shutil.copyfile(BAY / name, run / name)
    meta = {
        "task_id": BAY.name,
        "version": VERSION,
        "track": "agent",
        "system": "fixture",
        "presentation": "packet",
        "input_sha256": hashlib.sha256(PDF.read_bytes()).hexdigest(),
    }
    (run / "run.json").write_text(json.dumps(meta))
    args = ("compare", "--gold", BAY, run)
    result = json.loads(cli(*args))
    assert result["ranking_projects"] == 1
    assert result["tracks"]["agent"]["fixture"]["project_score"] == 1
    for bad in ({"presentation": "vector"}, {"input_sha256": "0" * 64}):
        (run / "run.json").write_text(json.dumps(meta | bad))
        with pytest.raises(subprocess.CalledProcessError):
            cli(*args)


DEV = ROOT / "development"
ARCHIVE = ROOT / "archive"
LODGING = ROOT / "lodging"


def test_pilot_and_expansion_are_disjoint_by_project(tmp_path):
    suites = {}
    for suite in ("pilot", "expansion"):
        out = tmp_path / suite
        report = json.loads(cli("ranked", "--suite", suite, "--out", out))
        if suite == "pilot":
            assert (report["ranking_projects"], report["trials"]) == (29, 34)
        else:
            assert report["ranking_projects"] == report["trials"] == 85
        suites[suite] = {
            tomllib.loads(p.read_text())["metadata"]["project_id"]
            for p in out.glob("*/task.toml")
        }
    assert {"fold-01", "swiss-hinge", "archive-coyne"} <= suites["pilot"]
    assert {"option-pavilion", "swiss-taper", "archive-hearne"} <= suites["expansion"]
    assert suites["pilot"].isdisjoint(suites["expansion"])
    assert suites["pilot"] | suites["expansion"] == {"fold-01"} | {
        p.name for base in (DEV, ARCHIVE, LODGING) for p in (base / "tasks").iterdir()
    }


def test_ranked_dataset_has_direct_children_and_no_solver_answers(tmp_path):
    out = tmp_path / "ranked"
    report = json.loads(cli("ranked", "--out", out))
    expected = {
        p.name: base
        for base in (DEV, ARCHIVE, LODGING)
        for p in (base / "tasks").iterdir()
    }
    assert report["ranking_projects"] == len(expected) + 1
    assert report["trials"] == len(expected) + len(VIEWS)
    assert {p.name for p in out.iterdir()} == expected.keys() | {
        f"fold-01-{v}" for v in VIEWS
    }
    manifest = subprocess.check_output(
        [sys.executable, ROOT / "authoring/manifest.py", out]
    )
    assert manifest == (ROOT / "src/plansetbench/ranked.csv").read_bytes()
    for path in out.iterdir():
        config = tomllib.loads((path / "task.toml").read_text())
        assert config["task"]["name"] == f"aletheia/plansetbench-{path.name}"
        assert config["metadata"]["ranking"]
        assert config["verifier"]["environment_mode"] == "separate"
        assert not (path / "solution").exists()
        if path.name in expected:
            base = expected[path.name]
            archive = path.name.startswith(("archive-", "lodging-"))
            sheet = "sheet.png" if archive else "issue.pdf"
            assert config["metadata"]["presentation"] == (
                "archive" if archive else "development"
            )
            env = path / "environment"
            assert {p.name for p in env.iterdir()} == {
                sheet,
                "Dockerfile",
                "docker-compose.yaml",
            }
            task = base / "tasks" / path.name
            assert (env / sheet).read_bytes() == (task / sheet).read_bytes()
            assert (path / "instruction.md").read_bytes() == (
                task / "instruction.md"
            ).read_bytes()
            assert {p.name for p in (path / "tests/gold").iterdir()} == {
                "issue.json",
                "rooms.csv",
                "cad.json",
            }
    with pytest.raises(subprocess.CalledProcessError):
        cli("ranked", "--out", out)


@pytest.mark.parametrize("base,count", [(DEV, 88), (ARCHIVE, 12), (LODGING, 13)])
def test_development_parquet_round_trip(tmp_path, base, count):
    from datasets import load_dataset

    out = tmp_path / "export"
    cli(
        "parquet",
        "--tasks",
        base / "tasks",
        "--verifier",
        base / "verifier",
        "--out",
        out,
    )

    def rows(path):
        data = load_dataset(
            "parquet",
            data_files={"dev": str(out / path / "data/dev.parquet")},
            split="dev",
            cache_dir=str(tmp_path / "cache"),
        )
        assert len(data) == count
        return {row["task_id"]: row for row in data}

    inputs, answers = rows(f"tasks/{base.name}"), rows("verifier")
    assert (
        inputs.keys() == answers.keys() == {t.name for t in (base / "tasks").iterdir()}
    )
    for name, row in inputs.items():
        task = base / "tasks" / name
        assert set(row) == {
            "version",
            "ranking",
            "task_id",
            "presentation",
            "instruction",
            "files",
        }
        sheet = (
            "sheet.png" if name.startswith(("archive-", "lodging-")) else "issue.pdf"
        )
        assert row["presentation"] == (
            "archive" if sheet == "sheet.png" else "development"
        )
        assert row["files"] == [{"name": sheet, "content": (task / sheet).read_bytes()}]
        assert row["instruction"] == (task / "instruction.md").read_text()
        if base == DEV:
            pdf = PdfReader(task / sheet)
            scans = 2 if name.startswith("option-") else 1
            assert not pdf.attachments and len(pdf.pages) == 4 + scans
            assert (
                sorted(len(page.images) for page in pdf.pages) == [0] * 4 + [1] * scans
            )
        elif sheet == "issue.pdf":
            pdf = PdfReader(task / sheet)
            assert not pdf.attachments and 2 <= len(pdf.pages) <= 5
        else:
            data = row["files"][0]["content"]
            assert data.startswith(b"\x89PNG\r\n\x1a\n")
            i = 8
            while i < len(data):
                assert data[i + 4 : i + 8] in (b"IHDR", b"IDAT", b"IEND")
                i += int.from_bytes(data[i : i + 4], "big") + 12
            assert i == len(data)
        for field in ("cad_json", "rooms_csv", "issue_json"):
            assert (
                answers[name][field]
                == (base / "verifier" / name / field.replace("_", ".")).read_text()
            )


@pytest.mark.parametrize(
    "base,name,sheet",
    [(DEV, "coord-clinic", "issue.pdf"), (ARCHIVE, "archive-coyne", "sheet.png")],
)
@pytest.mark.parametrize("file", ["instruction.md", None, "packet.json", "packet.pdf"])
def test_development_export_rejects_changed_or_private_inputs(
    tmp_path, base, name, sheet, file
):
    task = shutil.copytree(base / "tasks" / name, tmp_path / "tasks" / name)
    file = file or sheet
    (task / file).write_bytes(b"unreviewed")
    for args in [
        ("harbor", task, "--gold", base / "verifier" / name),
        ("parquet", "--tasks", task.parent, "--verifier", base / "verifier"),
    ]:
        with pytest.raises(subprocess.CalledProcessError) as error:
            cli(*args, "--out", tmp_path / "out")
        assert error.value.returncode == 2 and not (tmp_path / "out").exists()


def test_archive_controls_score_only_visible_fields_and_require_registration(tmp_path):
    runs = tmp_path / "scans"
    subprocess.run(
        [sys.executable, ROOT / "authoring/dev_controls.py", "--archive", runs],
        check=True,
    )
    for name, field, count in [
        ("archive-coyne", "name", 10),
        ("archive-potts", "number", 5),
        ("archive-gunston", "name", 5),
        ("archive-monterey", "area", 6),
    ]:
        gold = ARCHIVE / "verifier" / name
        result = json.loads(cli("compare", "--gold", gold, *(runs / name).iterdir()))
        controls = result["tracks"]["control"]
        assert controls["correct"]["project_score"] == 1
        swapped = controls["swapped-labels"]["presentations"]["archive"]
        assert swapped["geometry"] == swapped["opening_types"] == 1
        assert set(swapped["by_field"]) == {field, "area"}
        assert (
            swapped["by_field"][field]
            == swapped["coordination"]
            == round(1 - 2 / count, 6)
        )
        doors = controls["glazing-as-doors"]["presentations"]["archive"]
        assert doors["geometry"] == doors["coordination"] == 1
        assert doors["by_kind"]["window"] == 0
        bands = controls["grid-drift"]["presentations"]["archive"]["by_tolerance"]
        for key in ("spans", "rooms"):
            assert bands["90mm"][key] == 0 and bands["200mm"][key] == 1
        for case in ("grid-drift", "swapped-labels", "glazing-as-doors"):
            assert 0 < controls[case]["project_score"] < 1

    run = runs / "archive-potts/correct"
    manifest = run / "run.json"
    meta = json.loads(manifest.read_text())
    for bad in ({"presentation": "scan"}, {"input_sha256": "0" * 64}):
        manifest.write_text(json.dumps(meta | bad))
        with pytest.raises(subprocess.CalledProcessError):
            cli("compare", "--gold", ARCHIVE / "verifier/archive-potts", run)


def test_development_cases_score_independently(tmp_path):
    runs = tmp_path / "runs"
    subprocess.run(
        [sys.executable, ROOT / "authoring/dev_controls.py", runs], check=True
    )
    with (DEV / "inventory.csv").open() as f:
        inventory = list(csv.DictReader(f))
    assert sum(r["task_id"].startswith("option-") for r in inventory) == 32
    swiss = [r for r in inventory if r["task_id"].startswith("swiss-")]
    for field in ("site_id", "building_id", "plan_id", "floor_id"):
        assert len({int(row[field]) for row in swiss}) == len(swiss) == 40
    shapes = set()
    for row in inventory:
        name = row["task_id"]
        gold = DEV / "verifier" / name
        (floor,) = json.loads((gold / "cad.json").read_text())["floors"]
        shapes.add(tuple(sorted(tuple(w) for w in floor["walls"])))
        for key in ("rooms", "walls", "openings"):
            assert len(floor[key]) == int(row[key])
        result = json.loads(cli("compare", "--gold", gold, *(runs / name).iterdir()))
        controls = result["tracks"]["control"]
        assert controls.pop("correct")["project_score"] == 1
        assert len(controls) == 2
        for case, entry in controls.items():
            assert 0 < entry["project_score"] < 1
            detail = entry["presentations"]["development"]
            if case == "tender":
                assert detail["by_field"]["finish"] < 1 and detail["geometry"] == 1
            elif case == "false-doors":
                assert detail["by_kind"]["cased"] == 0 and detail["coordination"] == 1
            elif case == "wrong-proposal":
                assert detail["coordination"] == 1
                assert detail["by_tolerance"]["120mm"]["spans"] < 1
                assert detail["by_kind"]["cased"] == detail["by_kind"]["sliding"] == 0
            elif case == "wrong-room":
                assert detail["by_field"]["number"] == round(
                    1 - 2 / int(row["rooms"]), 6
                )
            else:
                assert detail["by_tolerance"]["35mm"]["rooms"] == 0
                assert detail["by_tolerance"]["120mm"]["rooms"] == 1
    assert len(shapes) == len(inventory)
    run = runs / "swiss-hinge/correct"
    (run / "run.json").write_text(
        json.dumps(
            json.loads((run / "run.json").read_text()) | {"input_sha256": "0" * 64}
        )
    )
    with pytest.raises(subprocess.CalledProcessError):
        cli("compare", "--gold", DEV / "verifier/swiss-hinge", run)
