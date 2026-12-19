"""Offline saved answers. Keep this script and its outputs on the evaluator."""

import argparse
import csv
import json
from pathlib import Path

from plansetbench import VERSION
from plansetbench.scoring import load_gold


def make_controls(out, collection):
    root = Path(__file__).resolve().parents[1] / collection / "verifier"
    for gold in sorted(root.iterdir()):
        reference = load_gold(gold)
        if reference.archival:
            errors = ("swapped-labels", "grid-drift", "glazing-as-doors")
        else:
            error = {
                "coord": "false-doors",
                "space": "grid-drift",
                "swiss": "wrong-room",
                "option": "wrong-proposal",
            }[gold.name.split("-")[0]]
            errors = ("tender", error)
        for case in ("correct", *errors):
            cad = json.loads((gold / "cad.json").read_text())
            with (gold / "rooms.csv").open() as f:
                header, *rows = csv.reader(f)
            if case == "tender":
                with (gold / "tender.csv").open() as f:
                    prior = list(csv.reader(f))
                for row, old in zip(rows, prior, strict=True):
                    row[2:5] = old
            elif case == "wrong-proposal":
                cad["floors"] = [json.loads((gold / "alternate.json").read_text())]
            elif case == "wrong-room":
                rows[0][2], rows[1][2] = rows[1][2], rows[0][2]
            elif case == "swapped-labels":
                # On the unlabeled Custom House sheet only the areas can be swapped.
                field = next(i for i in (2, 3, 5) if rows[0][i] != rows[1][i])
                rows[0][field], rows[1][field] = rows[1][field], rows[0][field]
            elif case in ("false-doors", "glazing-as-doors"):
                kind = "window" if reference.archival else "cased"
                for floor in cad["floors"]:
                    for op in floor["openings"]:
                        if op["kind"] == kind:
                            op["kind"] = "door"
            elif case == "grid-drift":
                offset = 140 if reference.archival else 80
                for floor in cad["floors"]:
                    for segment in floor["walls"] + [
                        o["span"] for o in floor["openings"]
                    ]:
                        segment[0] += offset
                        segment[2] += offset
                    for room in floor["rooms"]:
                        for point in room["polygon"]:
                            point[0] += offset
            run = out / gold.name / case
            run.mkdir(parents=True)
            meta = {
                "version": VERSION,
                "task_id": gold.name,
                "input_sha256": reference.issue[reference.issue_file],
                "presentation": reference.issue_view,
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
    parser.add_argument(
        "--archive",
        action="store_true",
        help="use the archival scans instead of generated PDFs",
    )
    args = parser.parse_args()
    args.out.mkdir(parents=True)
    make_controls(args.out, "archive" if args.archive else "development")
