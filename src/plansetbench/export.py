"""Local exports. Only allow-listed files cross the solver boundary."""

import csv
import hashlib
import json
import re
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

from . import VERSION, challenge, scoring

HARBOR_TASK_PREFIX = "aletheia/plansetbench-"
PRESENTATIONS = {
    "vector": "pdf",
    "dxf": "dxf",
    "dwg": "dwg",
    "raster": "png",
    "scan": "pdf",
    "warped": "jpg",
}


def category(project):
    if project == "original-renovation":
        return "renovation"
    if project.startswith(("original-", "survey-")):
        return "hotel-pdf"
    if project.startswith("lodging-"):
        return "hotel-scan"
    return project.partition("-")[0]


def _reject_packets(*directories):
    for path in directories:
        if path and ((path / "packet.json").exists() or (path / "packet.pdf").exists()):
            raise ValueError("PDF packets are local only and cannot be exported")


def _inputs(task, presentation, reference):
    if presentation in ("development", "archive"):
        for name, digest in reference.issue.items():
            path = task / name
            if (
                path.is_symlink()
                or hashlib.sha256(path.read_bytes()).hexdigest() != digest
            ):
                raise ValueError(f"unverified development input: {path}")
        return [task / reference.issue_file]
    if presentation == "smoke":
        return [task / "plan.png"]
    inventory = json.loads((task / "inputs.json").read_text())
    if not inventory.get(presentation):
        raise ValueError(f"missing presentation: {presentation}")
    paths = []
    for name, digest in sorted(inventory[presentation].items()):
        if not re.fullmatch(r"[a-zA-Z0-9_-]+\." + PRESENTATIONS[presentation], name):
            raise ValueError("unexpected sheet filename")
        path = task / presentation / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"unverified sheet: {path}")
        paths.append(path)
    return paths


def export_harbor(
    task: Path,
    gold: Path,
    out: Path,
    replay: Path | None = None,
    presentation: str | None = None,
):
    _reject_packets(task, gold, replay)
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", task.name) or task.name != gold.name:
        raise ValueError(
            "expected matching task and verifier IDs (lowercase letters, digits, hyphens)"
        )
    reference = scoring.load_gold(gold)
    ranking = isinstance(reference, challenge.Building)
    issue = ranking and reference.issue
    if ranking and not issue and presentation not in PRESENTATIONS:
        raise ValueError("choose one challenge --presentation")
    if (not ranking or issue) and presentation is not None:
        raise ValueError("this task has no alternate presentations")
    presentation = presentation or (reference.issue_view if issue else "smoke")
    files = _inputs(task, presentation, reference)
    root = out / (
        f"{task.name}-{presentation}" if presentation in PRESENTATIONS else task.name
    )
    root.mkdir(parents=True)
    (root / "task.toml").write_text(f'''schema_version = "1.4"

[task]
name = "{HARBOR_TASK_PREFIX}{root.name}"
version = "{VERSION}"

[metadata]
project_id = "{task.name}"
presentation = "{presentation}"
category = "{category(task.name)}"
ranking = {str(ranking).lower()}

[verifier]
environment_mode = "separate"
timeout_sec = 60

[agent]
timeout_sec = 3600
''')
    shutil.copyfile(task / "instruction.md", root / "instruction.md")
    env = root / "environment"
    env.mkdir()
    for path in files:
        shutil.copyfile(path, env / path.name)
    (env / "Dockerfile").write_text(
        "FROM python:3.13-slim-bookworm@sha256:e7eb637a371cde6969075753238611dfda78dc9eeea4b5790708ebf4f1addee7\n"
        "WORKDIR /app\n" + "".join(f"COPY {p.name} .\n" for p in files)
    )
    (env / "docker-compose.yaml").write_text(
        "services:\n  main:\n    network_mode: none\n"
    )

    tests = root / "tests"
    (tests / "gold").mkdir(parents=True)
    (tests / "__init__.py").touch()
    shutil.copyfile(challenge.__file__, tests / "challenge.py")
    shutil.copyfile(scoring.__file__, tests / "scoring.py")
    if issue:
        shutil.copyfile(gold / "issue.json", tests / "gold/issue.json")
    for name in ("cad.json", "rooms.csv"):
        shutil.copyfile(gold / name, tests / "gold" / name)
    (tests / "test.sh").write_text(
        "#!/bin/sh\nset -eu\ncd /\nexec python -Es -m tests.scoring\n"
    )
    (tests / "test.sh").chmod(0o755)

    if replay is not None:
        solution = root / "solution"
        solution.mkdir()
        for name in ("cad.json", "rooms.csv"):
            shutil.copyfile(replay / name, solution / name)
        (solution / "solve.sh").write_text(
            "#!/bin/sh\nset -eu\ntest ! -e /tests/gold\n"
            + "".join(f"test -s /app/{p.name}\n" for p in files)
            + f'test "$(ls -A /app | wc -l)" -eq {len(files)}\n'
            + "cp /solution/cad.json /solution/rooms.csv /logs/artifacts/\n"
        )
        (solution / "solve.sh").chmod(0o755)
    return {"exported": str(root), "oracle_replay": replay is not None}


def export_ranked(out: Path, suite="all"):
    # Only explicit project IDs. Never discover inputs by walking the verifier tree.
    projects = {}
    for base, pattern in (
        (Path("development"), r"(swiss|coord|space|option)-[a-z0-9-]+"),
        (Path("archive"), r"archive-[a-z0-9-]+"),
        (Path("lodging"), r"(original|survey|lodging)-[a-z0-9-]+"),
    ):
        with (base / "inventory.csv").open() as f:
            ids = [row["task_id"] for row in csv.DictReader(f)]
        if (
            not ids
            or len(set(ids)) != len(ids)
            or any(not re.fullmatch(pattern, name) for name in ids)
        ):
            raise ValueError(f"invalid {base} inventory")
        projects.update(dict.fromkeys(ids, base))
    views = PRESENTATIONS
    if suite != "all":
        pilot = set(Path("development/pilot.txt").read_text().splitlines())
        if (
            len(pilot) != 29
            or "fold-01" not in pilot
            or pilot - {"fold-01"} - projects.keys()
        ):
            raise ValueError("invalid pilot inventory")
        projects = {
            name: base
            for name, base in projects.items()
            if (name in pilot) == (suite == "pilot")
        }
        if suite == "expansion":
            views = ()
    if out.exists():
        raise ValueError("choose a new Harbor dataset directory")
    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out.parent) as stage:
        for view in views:
            export_harbor(
                Path("tasks/fold-01"),
                Path("verifier/fold-01"),
                Path(stage),
                presentation=view,
            )
        for name, base in projects.items():
            gold = base / "verifier" / name
            if not (gold / "issue.json").is_file():
                raise ValueError(f"missing development issue for {name}")
            export_harbor(base / "tasks" / name, gold, Path(stage))
        Path(stage).rename(out)
    return {
        "exported": str(out),
        "ranking_projects": bool(views) + len(projects),
        "trials": len(views) + len(projects),
    }


def export_parquet(tasks: Path, verifier: Path, out: Path):
    try:
        import pyarrow as pa
        import pyarrow.parquet as pq
    except ImportError as exc:
        raise ImportError("Parquet export requires plansetbench[data]") from exc

    inputs, answers = {}, []
    for instruction in sorted(tasks.glob("*/instruction.md")):
        task = instruction.parent
        gold = verifier / task.name
        _reject_packets(task, gold)
        reference = scoring.load_gold(gold)
        ranking = isinstance(reference, challenge.Building)
        issue = ranking and reference.issue
        identity = {"task_id": task.name, "version": VERSION, "ranking": ranking}
        views = (
            [reference.issue_view] if issue else PRESENTATIONS if ranking else ["smoke"]
        )
        for presentation in views:
            paths = _inputs(task, presentation, reference)
            # The lodging shard contains both PDF and scan scoring contracts.
            shard = (
                "lodging" if issue and tasks.parent.name == "lodging" else presentation
            )
            inputs.setdefault(f"tasks/{shard}", []).append(
                {
                    **identity,
                    "presentation": presentation,
                    "instruction": instruction.read_text(encoding="utf-8"),
                    "files": [
                        {"name": p.name, "content": p.read_bytes()} for p in paths
                    ],
                }
            )
        answers.append(
            {
                **identity,
                "cad_json": (gold / "cad.json").read_text(encoding="utf-8"),
                "rooms_csv": (gold / "rooms.csv").read_text(encoding="utf-8"),
            }
        )
        if issue:
            answers[-1]["issue_json"] = (gold / "issue.json").read_text()
    if not inputs:
        raise ValueError(f"no tasks found in {tasks}")
    development = inputs.keys() & {
        "tasks/development",
        "tasks/archive",
        "tasks/lodging",
    }
    if development and len(inputs) != 1:
        raise ValueError(
            "export development, archive, lodging and release tasks separately"
        )
    out.mkdir(parents=True)
    split = "dev" if development else "test"
    for name, rows in {**inputs, "verifier": answers}.items():
        data = out / name / "data"
        data.mkdir(parents=True)
        pq.write_table(pa.Table.from_pylist(rows), data / f"{split}.parquet")
    return {
        "exported": str(out),
        "version": VERSION,
        "ranking_projects": sum(a["ranking"] for a in answers),
    }
