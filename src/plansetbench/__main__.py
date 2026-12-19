import argparse
import csv
import json
from pathlib import Path

from . import VERSION
from .challenge import Building
from .export import PRESENTATIONS, export_harbor, export_parquet, export_ranked
from .scoring import load_gold, score


def compare(gold: Path, runs: list[Path]) -> dict:
    reference = load_gold(gold)
    building = isinstance(reference, Building)
    packet = reference.packet if building else None
    issue = reference.issue if building else None
    views = (
        ("packet",)
        if packet
        else (reference.issue_view,)
        if issue
        else tuple(PRESENTATIONS)
    )
    digest = packet.digest if packet else issue[reference.issue_file] if issue else None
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
        if not isinstance(system, str) or not system.strip():
            raise ValueError(f"{run}: missing system name")
        if not building:
            if system in group or meta.get("presentation", "smoke") != "smoke":
                raise ValueError(f"{run}: expected one smoke submission per system")
            group[system] = score(reference, run)
            continue
        view = meta.get("presentation")
        if digest and meta.get("input_sha256") != digest:
            raise ValueError("run does not match the verified input")
        entry = group.setdefault(system, {"presentations": {}, "project_score": None})
        results = entry["presentations"]
        if view not in views or view in results:
            raise ValueError(f"{run}: unknown or repeated presentation")
        results[view] = score(reference, run)
        if len(results) == len(views):
            entry["project_score"] = round(
                sum(results[k]["score"] for k in views) / len(views), 6
            )
    return {
        "version": VERSION,
        "task_id": gold.name,
        "ranking_projects": int(building),
        "tracks": tracks,
    }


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
    packet = commands.add_parser(
        "packet", help="verify a local PDF case and optionally stage solver inputs"
    )
    packet.add_argument("case", type=Path, help="verifier case directory")
    packet.add_argument("--out", type=Path, help="new solver directory")
    harbor = commands.add_parser(
        "harbor", help="export a Harbor task without running it"
    )
    harbor.add_argument("task", type=Path, help="solver task directory")
    harbor.add_argument(
        "--presentation", choices=PRESENTATIONS, help="one input format for this run"
    )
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
    ranked = commands.add_parser(
        "ranked",
        help="export Fold, development PDFs and archival scans as one Harbor dataset",
    )
    ranked.add_argument(
        "--suite",
        choices=("all", "pilot", "expansion"),
        default="all",
        help="all projects (default), original pilot, or projects outside the pilot",
    )
    for command in (harbor, parquet, ranked):
        command.add_argument(
            "--out", type=Path, required=True, help="export destination"
        )

    args = parser.parse_args()
    try:
        match args.command:
            case "score":
                result = score(load_gold(args.gold), args.submission)
            case "compare":
                result = compare(args.gold, args.runs)
            case "packet":
                reference = load_gold(args.case)
                if not isinstance(reference, Building) or not reference.packet:
                    raise ValueError("expected a case with packet.json")
                if args.out:
                    reference.packet.stage(args.out)
                result = {
                    "input_sha256": reference.packet.digest,
                    "staged": bool(args.out),
                }
            case "harbor":
                result = export_harbor(
                    args.task, args.gold, args.out, args.replay, args.presentation
                )
            case "parquet":
                result = export_parquet(args.tasks, args.verifier, args.out)
            case "ranked":
                result = export_ranked(args.out, args.suite)
    except (OSError, ValueError, csv.Error, ImportError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
