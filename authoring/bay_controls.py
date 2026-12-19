"""Saved answers for PDF selection, opening type and issue coordination checks."""

import argparse
import json
from pathlib import Path

from bays import takeoff
from fold import write_gold

from plansetbench import VERSION


def make_controls(out):
    spec = Path(__file__).resolve().parents[1] / "verifier/bay-02/packet.json"
    digest = json.loads(spec.read_text())["sha256"]
    for case in ("correct", "base-schedule", "swing-only", "wrong-floor"):
        cad, rows = takeoff(
            4 if case == "wrong-floor" else 5, revised=case != "base-schedule"
        )
        if case == "swing-only":
            for opening in cad["openings"]:
                if opening["kind"] == "sliding":
                    opening["kind"] = "door"
        run = out / case
        write_gold(run, [(cad, rows)])
        meta = {
            "version": VERSION,
            "task_id": "bay-02",
            "input_sha256": digest,
            "presentation": "packet",
            "track": "control",
            "system": case,
        }
        (run / "run.json").write_text(json.dumps(meta, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True)
    make_controls(args.out)
