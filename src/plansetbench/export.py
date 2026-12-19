"""Local exports. Only allow-listed files cross the solver boundary."""

import hashlib
import json
import re
import shutil
from pathlib import Path

from . import VERSION, challenge, scoring

PRESENTATIONS = {
    "vector": "pdf",
    "dxf": "dxf",
    "dwg": "dwg",
    "raster": "png",
    "scan": "pdf",
    "warped": "jpg",
}


def _reject_packets(*directories):
    for path in directories:
        if path and ((path / "packet.json").exists() or (path / "packet.pdf").exists()):
            raise ValueError("PDF packets are local only and cannot be exported")


def _inputs(task, presentation):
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
    ranking = isinstance(scoring.load_gold(gold), challenge.Building)
    if ranking and presentation not in PRESENTATIONS:
        raise ValueError("choose one challenge --presentation")
    if not ranking and presentation is not None:
        raise ValueError("the smoke test has no alternate presentations")
    files = _inputs(task, presentation or "smoke")
    root = out / (f"{task.name}-{presentation}" if ranking else task.name)
    root.mkdir(parents=True)
    (root / "task.toml").write_text(f'''schema_version = "1.4"

[task]
name = "plansetbench/{root.name}"
version = "{VERSION}"

[metadata]
project_id = "{task.name}"
presentation = "{presentation or "smoke"}"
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
        ranking = isinstance(scoring.load_gold(gold), challenge.Building)
        identity = {"task_id": task.name, "version": VERSION, "ranking": ranking}
        for presentation in PRESENTATIONS if ranking else ["smoke"]:
            paths = _inputs(task, presentation)
            inputs.setdefault(f"tasks/{presentation}", []).append(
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
    if not inputs:
        raise ValueError(f"no tasks found in {tasks}")
    out.mkdir(parents=True)
    for name, rows in {**inputs, "verifier": answers}.items():
        data = out / name / "data"
        data.mkdir(parents=True)
        pq.write_table(pa.Table.from_pylist(rows), data / "test.parquet")
    return {
        "exported": str(out),
        "version": VERSION,
        "ranking_projects": sum(a["ranking"] for a in answers),
    }
