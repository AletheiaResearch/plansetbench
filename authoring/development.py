"""Build the development inputs and separate references from the frozen selection."""

import argparse
import csv
import hashlib
import json
from dataclasses import replace
from pathlib import Path

from alternates import OPTIONS, REVERSED
from drawings import draw
from fold import write_gold
from issuance import issue
from studies import COORD, SPACE, layout
from swiss import FIELDS, SOURCES, read_floors

ROOT = Path(__file__).resolve().parents[1] / "development"

BRIEF = """# {name} / level 01

Recover the issued construction layout and current room register from `issue.pdf`. Coordinate the tender register with the applicable details, floor limits and field instructions. Use building survey X and Y in millimetres, including negative coordinates. Calibrate the plan against the grid control. The sheet axes need not point in increasing survey directions.

Return two UTF-8 files, at most 1 MiB each. In Harbor write both to `/logs/artifacts/`.

## cad.json

Use an object with `"units":"mm"` and `floors`, an array of one object with these fields:

- `level`: the string `"01"`.
- `walls`: straight `[x1,y1,x2,y2,width]` segments. Trace all double-line partition and envelope runs in the setting-out plan once, on axis from end cap to end cap. Use the width for the indicated fill. Stop at opening jambs. Omit fixtures, furniture, grid, dimensions, room limit lines and overhead work.
- `openings`: objects with `kind` (`door`, `window`, `sliding` or `cased`) and `span` (`[x1,y1,x2,y2]` on axis between jamb ticks). Include exterior openings. Count each window assembly once, irrespective of mullions.
- `rooms`: one object per keyed floor region, with unique nonempty local string `id` and `polygon` of 3 to 64 distinct `[x,y]` vertices in boundary order. Follow the black floor-limit line, including across openings. {scope} Do not close the list by repeating a vertex.

Use no extra or duplicate fields. Use nonzero segments, positive widths, simple polygons and integer coordinates within ±10,000,000 mm. Geometry tolerances are 35 and 120 mm. Widths must match exactly.

## rooms.csv

Use the literal header `level,room_id,number,name,finish,area_m2`. Join each polygon by level and local ID. Preserve leading zeros. Return current room number (not the R key), use designation, final floor finish code and polygon area in square metres to two decimals. The area must agree with the submitted and issued boundaries within 2%.
"""

CREDIT = """
Generated adaptation of [Swiss Dwellings v3.0.0](https://doi.org/10.5281/zenodo.7788422), Matthias Standfest, Michael Franzen, Yvonne Schröder, Luis Gonzalez Medina, Yarilo Villanueva Hernandez, Jan Hendrik Buck, Yen-Ling Tan, Milena Niedzwiecka and Rachele Colmegna (Archilyse AG), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Translated, simplified geometry with normalized wall widths and schematic openings. The plots, identifiers, finishes and revisions are new. These are not original construction documents.
"""


def build(swiss):
    inventory = []
    for family, collection in [
        ("swiss", swiss),
        ("coord", COORD),
        ("space", SPACE),
        ("option", OPTIONS),
    ]:
        for name in collection:
            task_id = family + "-" + name
            job = issue(name, swiss.get(name))
            task, gold = ROOT / "tasks" / task_id, ROOT / "verifier" / task_id
            task.mkdir(parents=True, exist_ok=True)
            scope = "Use wall axes, excluding any unkeyed open court."
            if name in SOURCES:
                scope = "Use the measured net limits, including keyed outdoor spaces. Do not infer them from the standardized wall widths. Unkeyed circulation and shafts are not rooms."
            instruction = BRIEF.format(name=name.replace("-", " ").title(), scope=scope)
            alternate = None
            write_gold(gold, [job.answers()])
            if family == "option":
                instruction += "\n## Competing plans\n\nTwo A101 proposals share the same room limits. SI03 identifies the governing proposal by one connection. Use I201 and D510 to resolve it. Take all wall runs and openings from that proposal alone and apply the finish rule to its connections. Neither page order nor print quality establishes precedence.\n"
                walls, openings, *_ = layout(name, reverse=name not in REVERSED)
                alternate = replace(job, walls=walls, openings=openings)
                other, _ = alternate.answers()
                (gold / "alternate.json").write_text(
                    json.dumps(other, separators=(",", ":")) + "\n"
                )
            (task / "instruction.md").write_text(
                instruction + (CREDIT if name in SOURCES else "")
            )
            draw(job, task / "issue.pdf", alternate)
            checks = {
                n: hashlib.sha256((task / n).read_bytes()).hexdigest()
                for n in ("issue.pdf", "instruction.md")
            }
            (gold / "issue.json").write_text(json.dumps(checks, indent=2) + "\n")
            with (gold / "tender.csv").open("w", newline="") as out:
                csv.writer(out, lineterminator="\n").writerows(job.tender)
            inventory.append(
                [
                    task_id,
                    len(job.walls),
                    len(job.openings),
                    len(job.rooms),
                    job.notices[2],
                    *SOURCES.get(name, [""] * 4),
                ]
            )
    with (ROOT / "inventory.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            ["task_id", "walls", "openings", "rooms", "change_scope", *FIELDS]
        )
        writer.writerows(inventory)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("exclusions", type=Path)
    args = parser.parse_args()
    build(read_floors(args.archive, args.exclusions))
