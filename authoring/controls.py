"""Evaluator-side counterfactuals, not solver measurements."""

import argparse
import json
from copy import deepcopy
from math import dist
from pathlib import Path

import ezdxf
from fold import SCHEDULE, floor, write_gold

from plansetbench import VERSION


def trace_faces(level):
    # Grant exact sheet calibration. Mistake every heavy stroke for a wall axis.
    path = Path(__file__).resolve().parents[1] / f"tasks/fold-01/dxf/A1{level}.dxf"
    for line in ezdxf.readfile(path).modelspace().query("LINE[lineweight==50]"):
        a, b = line.dxf.start, line.dxf.end
        if dist(a, b) < 10:
            continue
        x, y = round((a.x - 146) * 23), round((a.y - 240) * 23)
        u, v = round((b.x - 146) * 23), round((b.y - 240) * 23)
        if -200 <= x <= 24200 and -200 <= y <= 15800:
            width = 300 if min(x, y, 24000 - x, 15600 - y) <= 200 else 150
            yield [x, y, u, v, width]


def make_controls(out):
    for case in (
        "correct",
        "trace-faces",
        "base-schedule",
        "swapped-numbers",
        "ignore-si18",
        "dash-is-door",
        "repeat-floor",
        "drift-80",
        "only-lower",
    ):
        plans = [floor(level, issued=case != "ignore-si18") for level in ("01", "02")]
        if case == "only-lower":
            plans.pop()
        for cad, rows, _, _ in plans:
            if case == "trace-faces":
                cad["walls"] = list(trace_faces(cad["level"]))
            elif case == "base-schedule":
                for row, base in zip(rows, SCHEDULE.values(), strict=True):
                    row[2:5] = [
                        a if row[0] == "01" or b == "-" else b
                        for a, b in zip(base[:3], base[3:])
                    ]
            elif case == "swapped-numbers" and cad["level"] == "01":
                rows[0][2], rows[1][2] = rows[1][2], rows[0][2]
            elif case == "dash-is-door":
                for op in cad["openings"]:
                    if op["kind"] in ("cased", "sliding"):
                        op["kind"] = "door"
            elif case == "repeat-floor" and cad["level"] == "02":
                cad.update(deepcopy(plans[0][0]), level="02")
            elif case == "drift-80":
                for span in cad["walls"] + [o["span"] for o in cad["openings"]]:
                    span[0] += 80
                    span[2] += 80
                for room in cad["rooms"]:
                    for point in room["polygon"]:
                        point[0] += 80
        run = out / case
        write_gold(run, plans)
        meta = {
            "version": VERSION,
            "task_id": "fold-01",
            "presentation": "dxf",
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
