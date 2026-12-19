"""Create saved-output controls on the verifier machine. No solver is invoked."""

import argparse
import csv
import json
from pathlib import Path

from plansetbench import VERSION


def make_controls(out: Path):
    gold = Path(__file__).resolve().parents[1] / "verifier/sheet-001"
    for system in ("correct", "false-door", "swapped-numbers"):
        run = out / system
        run.mkdir(parents=True)
        meta = {
            "version": VERSION,
            "task_id": gold.name,
            "track": "control",
            "system": system,
        }
        cad = json.loads((gold / "cad.json").read_text())
        with (gold / "rooms.csv").open(newline="") as f:
            rows = list(csv.reader(f))
        if system == "false-door":
            opening = next(o for o in cad["openings"] if o["kind"] == "cased")
            opening["kind"] = "door"
        if system == "swapped-numbers":
            rows[2][1], rows[3][1] = rows[3][1], rows[2][1]
        (run / "run.json").write_text(json.dumps(meta, indent=2) + "\n")
        (run / "cad.json").write_text(json.dumps(cad, indent=2) + "\n")
        with (run / "rooms.csv").open("w", newline="") as f:
            csv.writer(f).writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    make_controls(parser.parse_args().out)
