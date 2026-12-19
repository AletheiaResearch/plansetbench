import argparse
import csv
import json
from pathlib import Path

from . import VERSION
from .export import export_harbor, export_parquet
from .scoring import load_plan, score


def compare(gold: Path, runs: list[Path]) -> dict:
    reference = load_plan(gold)
    tracks = {}
    for run in runs:
        meta = json.loads((run / "run.json").read_text(encoding="utf-8"))
        if (
            not isinstance(meta, dict)
            or meta.get("task_id") != gold.name
            or meta.get("version") != VERSION
        ):
            raise ValueError(f"{run}: expected {gold.name} v{VERSION}")
        track, system = meta.get("track"), meta.get("system")
        if track not in ("vision", "agent", "pipeline", "control"):
            raise ValueError(f"{run}: unknown track")
        group = tracks.setdefault(track, {})
        if not isinstance(system, str) or not system.strip() or system in group:
            raise ValueError(f"{run}: expected a unique system name within {track}")
        group[system] = score(reference, run)
    return {"version": VERSION, "task_id": gold.name, "tracks": tracks}


def main():
    parser = argparse.ArgumentParser(prog="plansetbench")
    parser.add_argument("--version", action="version", version=VERSION)
    commands = parser.add_subparsers(dest="command", required=True)

    single = commands.add_parser(
        "score", help="score one directory with cad.json and rooms.csv"
    )
    single.add_argument("submission", type=Path)
    comparison = commands.add_parser(
        "compare", help="score saved runs grouped by track"
    )
    comparison.add_argument("runs", type=Path, nargs="+")
    harbor = commands.add_parser(
        "harbor", help="export a Harbor task without running it"
    )
    harbor.add_argument("task", type=Path, help="solver task directory")
    harbor.add_argument(
        "--replay", type=Path, help="include a saved submission for oracle replay only"
    )
    for command in (single, comparison, harbor):
        command.add_argument(
            "--gold", required=True, type=Path, help="verifier directory for this task"
        )

    parquet = commands.add_parser(
        "parquet", help="export separate task and verifier datasets"
    )
    parquet.add_argument("--tasks", type=Path, default=Path("tasks"))
    parquet.add_argument("--verifier", type=Path, default=Path("verifier"))
    for command in (harbor, parquet):
        command.add_argument(
            "--out", type=Path, required=True, help="export destination"
        )

    args = parser.parse_args()
    try:
        match args.command:
            case "score":
                result = score(load_plan(args.gold), args.submission)
            case "compare":
                result = compare(args.gold, args.runs)
            case "harbor":
                result = export_harbor(args.task, args.gold, args.out, args.replay)
            case "parquet":
                result = export_parquet(args.tasks, args.verifier, args.out)
    except (OSError, ValueError, csv.Error, ImportError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
