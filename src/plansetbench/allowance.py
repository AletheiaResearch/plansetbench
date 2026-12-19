"""Create a fresh, local call allowance for an explicitly approved Harbor export."""

import argparse
import os
import sqlite3
import tomllib
from contextlib import closing
from pathlib import Path

from .export import HARBOR_TASK_PREFIX
from .sheets import fingerprint


def trial_hash(task):
    config = tomllib.loads((task / "task.toml").read_text())
    # Saved jobs before Harbor Hub publication pin the original local task names.
    if (
        not config["task"]["name"].startswith((HARBOR_TASK_PREFIX, "plansetbench/"))
        or config["verifier"]["environment_mode"] != "separate"
        or (task / "solution").exists()
    ):
        raise ValueError("Use a fresh PlanSetBench export without replay answers")
    files = [
        path
        for path in (task / "environment").iterdir()
        if path.name not in {"Dockerfile", "docker-compose.yaml"}
    ]
    return fingerprint((task / "instruction.md").read_text(), files)


def create(path, tasks, agents, extra_calls):
    hashes = [trial_hash(task) for task in tasks]
    if not hashes or extra_calls < 0 or not agents:
        raise ValueError("Expected tasks, agents and a nonnegative extra-call limit")
    path.touch(exist_ok=False, mode=0o600)
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE slots (digest, agent, PRIMARY KEY (digest, agent))")
        db.executemany(
            "INSERT INTO slots VALUES (?, ?)", [(h, a) for h in hashes for a in agents]
        )
        db.execute("CREATE TABLE budget (remaining INTEGER)")
        db.execute("INSERT INTO budget VALUES (?)", (extra_calls,))


def _reserve(sql, params=()):
    path = os.environ.get("PSB_ALLOWANCE")
    if not path or not Path(path).is_file():
        raise RuntimeError("No PSB_ALLOWANCE. Live calls are disabled.")
    with closing(sqlite3.connect(path)) as db, db:
        if db.execute(sql, params).rowcount != 1:
            raise RuntimeError("Unapproved trial or exhausted call allowance")


def claim_trial(digest, agent):
    # Reserve before contacting any provider. A lost response can still be billed.
    _reserve("DELETE FROM slots WHERE digest = ? AND agent = ?", (digest, agent))


def claim_extra_call():
    _reserve("UPDATE budget SET remaining = remaining - 1 WHERE remaining > 0")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--agent", action="append", required=True)
    parser.add_argument("--extra-calls", type=int, default=0)
    args = parser.parse_args()
    tasks = sorted(p.parent for p in args.dataset.glob("*/task.toml"))
    create(args.out, tasks, args.agent, args.extra_calls)
    print(
        f"At most {len(tasks) * len(args.agent)} generations and {args.extra_calls} extra calls"
    )
