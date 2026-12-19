"""Local exports. Only allow-listed files cross the solver boundary."""

import re
import shutil
from pathlib import Path

from . import VERSION, scoring


def export_harbor(task: Path, gold: Path, out: Path, replay: Path | None = None):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", task.name) or task.name != gold.name:
        raise ValueError(
            "expected matching task and verifier IDs (lowercase letters, digits, hyphens)"
        )
    scoring.load_plan(gold)
    root = out / task.name
    root.mkdir(parents=True)
    (root / "task.toml").write_text(f'''schema_version = "1.4"

[task]
name = "plansetbench/{task.name}"
version = "{VERSION}"

[verifier]
environment_mode = "separate"
timeout_sec = 60

[agent]
timeout_sec = 600
''')
    shutil.copyfile(task / "instruction.md", root / "instruction.md")
    env = root / "environment"
    env.mkdir()
    shutil.copyfile(task / "plan.png", env / "plan.png")
    (env / "Dockerfile").write_text(
        "FROM python:3.13-slim-bookworm@sha256:e7eb637a371cde6969075753238611dfda78dc9eeea4b5790708ebf4f1addee7\n"
        "WORKDIR /app\nCOPY plan.png .\n"
    )
    (env / "docker-compose.yaml").write_text(
        "services:\n  main:\n    network_mode: none\n"
    )

    tests = root / "tests"
    (tests / "gold").mkdir(parents=True)
    shutil.copyfile(scoring.__file__, tests / "scoring.py")
    for name in ("cad.json", "rooms.csv"):
        shutil.copyfile(gold / name, tests / "gold" / name)
    (tests / "test.sh").write_text(
        "#!/bin/sh\nset -eu\nexec python -I /tests/scoring.py\n"
    )
    (tests / "test.sh").chmod(0o755)

    if replay is not None:
        solution = root / "solution"
        solution.mkdir()
        for name in ("cad.json", "rooms.csv"):
            shutil.copyfile(replay / name, solution / name)
        (solution / "solve.sh").write_text(
            "#!/bin/sh\nset -eu\n"
            "test -s /app/plan.png\ntest ! -e /tests/gold\n"
            "cp /solution/cad.json /solution/rooms.csv /logs/artifacts/\n"
        )
        (solution / "solve.sh").chmod(0o755)
    return {"exported": str(root), "oracle_replay": replay is not None}


def export_parquet(tasks: Path, verifier: Path, out: Path):
    try:
        import pyarrow as pa
        import pyarrow.parquet as pq
    except ImportError as exc:
        raise ImportError("Parquet export requires plansetbench[data]") from exc

    inputs, answers = [], []
    for instruction in sorted(tasks.glob("*/instruction.md")):
        task = instruction.parent
        gold = verifier / task.name
        scoring.load_plan(gold)
        identity = {"task_id": task.name, "version": VERSION}
        inputs.append(
            {
                **identity,
                "instruction": instruction.read_text(encoding="utf-8"),
                "plan_png": (task / "plan.png").read_bytes(),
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
    for name, rows in (("tasks", inputs), ("verifier", answers)):
        data = out / name / "data"
        data.mkdir(parents=True)
        pq.write_table(pa.Table.from_pylist(rows), data / "test.parquet")
    return {"exported": str(out), "version": VERSION, "tasks": len(inputs)}
