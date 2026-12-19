"""Offline saved answers. Keep this script and its outputs on the evaluator."""

import argparse
import csv
import json
from pathlib import Path

from plansetbench import VERSION


def make_controls(out):
    root = Path(__file__).resolve().parents[1] / "development/verifier"
    for gold in sorted(root.iterdir()):
        digest = json.loads((gold / "issue.json").read_text())["issue.pdf"]
        with (gold / "tender.csv").open() as f:
            prior = list(csv.reader(f))
        error = {"coord": "false-doors", "space": "grid-drift", "swiss": "wrong-room"}[
            gold.name.split("-")[0]
        ]
        for case in ("correct", "tender", error):
            cad = json.loads((gold / "cad.json").read_text())
            (floor,) = cad["floors"]
            with (gold / "rooms.csv").open() as f:
                header, *rows = csv.reader(f)
            if case == "tender":
                for row, old in zip(rows, prior, strict=True):
                    row[2:5] = old
            elif case == "wrong-room":
                rows[0][2], rows[1][2] = rows[1][2], rows[0][2]
            elif case == "false-doors":
                for op in floor["openings"]:
                    if op["kind"] == "cased":
                        op["kind"] = "door"
            elif case == "grid-drift":
                for segment in floor["walls"] + [o["span"] for o in floor["openings"]]:
                    segment[0] += 80
                    segment[2] += 80
                for room in floor["rooms"]:
                    for point in room["polygon"]:
                        point[0] += 80
            run = out / gold.name / case
            run.mkdir(parents=True)
            meta = {
                "version": VERSION,
                "task_id": gold.name,
                "input_sha256": digest,
                "presentation": "development",
                "system": case,
                "track": "control",
            }
            (run / "run.json").write_text(json.dumps(meta, indent=2) + "\n")
            (run / "cad.json").write_text(json.dumps(cad) + "\n")
            with (run / "rooms.csv").open("w", newline="") as f:
                csv.writer(f, lineterminator="\n").writerows([header, *rows])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True)
    make_controls(args.out)
