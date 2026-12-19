"""Offline scorer. Harbor runs this same file with only the standard library."""

import csv
import io
import json
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

from .challenge import Building, score_building, validate_ring


@dataclass
class Plan:
    walls: list[tuple[str, int, int, int]]
    openings: Counter
    rooms: Counter
    matrix: Counter


def _read(path: Path) -> str:
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"missing regular file: {path.name}")
    if path.stat().st_size > 1024 * 1024:
        raise ValueError(f"{path.name} exceeds 1 MiB")
    return path.read_text(encoding="utf-8-sig")


def _unique_object(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate JSON field")
    return obj


def _fields(obj, *keys):
    if not isinstance(obj, dict) or obj.keys() != set(keys):
        raise ValueError(f"expected object with fields: {', '.join(keys)}")


def _coordinates(values):
    if (
        not isinstance(values, list)
        or len(values) != 4
        or any(type(v) is not int for v in values)
    ):
        raise ValueError("expected four integer coordinates")
    return tuple(values)


def _segment(values):
    x, y, u, v = _coordinates(values)
    if y == v and x != u:
        return ("h", y, min(x, u), max(x, u))
    if x == u and y != v:
        return ("v", x, min(y, v), max(y, v))
    raise ValueError("expected a nonzero horizontal or vertical segment")


def _numbers(values, count):
    if (
        not isinstance(values, list)
        or len(values) != count
        or any(type(v) is not int or abs(v) > 10_000_000 for v in values)
    ):
        raise ValueError(f"expected {count} bounded integers")
    return tuple(values)


def _building(cad, rows):
    _fields(cad, "units", "floors")
    if cad["units"] != "mm" or not isinstance(cad["floors"], list):
        raise ValueError("expected mm and a list of floors")
    levels = set()
    plan = Building([], [], {}, {})
    for floor in cad["floors"]:
        _fields(floor, "level", "walls", "openings", "rooms")
        level = floor["level"]
        if (
            not isinstance(level, str)
            or not re.fullmatch(r"[0-9]{2}", level)
            or level in levels
        ):
            raise ValueError("expected unique two-digit floor labels")
        levels.add(level)
        if not all(isinstance(floor[k], list) for k in ("walls", "openings", "rooms")):
            raise ValueError("expected lists of walls, openings and rooms")
        for wall in floor["walls"]:
            x, y, u, v, width = _numbers(wall, 5)
            if (x, y) == (u, v) or width <= 0:
                raise ValueError("wall must have positive length and width")
            plan.walls.append((level, width, (x, y), (u, v)))
        for opening in floor["openings"]:
            _fields(opening, "kind", "span")
            x, y, u, v = _numbers(opening["span"], 4)
            if (x, y) == (u, v) or opening["kind"] not in (
                "door",
                "cased",
                "sliding",
                "window",
            ):
                raise ValueError("expected a typed nonzero opening")
            start, end = sorted(((x, y), (u, v)))
            plan.openings.append((level, opening["kind"], start, end))
        for room in floor["rooms"]:
            _fields(room, "id", "polygon")
            key = room["id"]
            if (
                not isinstance(key, str)
                or not key.strip()
                or (level, key) in plan.rooms
            ):
                raise ValueError("room IDs must be unique within a floor")
            ring = room["polygon"]
            if not isinstance(ring, list) or not 3 <= len(ring) <= 64:
                raise ValueError("expected 3 to 64 vertices")
            ring = [_numbers(p, 2) for p in ring]
            validate_ring(ring)
            plan.rooms[level, key] = ring
    # Resolve equal-distance span ties independently of JSON order and direction.
    plan.openings.sort(key=lambda o: (o[0], o[2], o[3], o[1]))
    if next(rows, None) != ["level", "room_id", "number", "name", "finish", "area_m2"]:
        raise ValueError("invalid building schedule header")
    for row in rows:
        if len(row) != 6 or not all(cell.strip() for cell in row):
            raise ValueError("expected six nonempty cells per room")
        level, key, number, name, finish, area = row
        if (level, key) in plan.rows or not re.fullmatch(
            r"[0-9]{1,9}(?:\.[0-9]+)?", area
        ):
            raise ValueError("expected one row per room with decimal area")
        plan.rows[level, key] = (
            number.strip(),
            name.strip().casefold(),
            finish.strip().upper(),
            Decimal(area),
        )
    return plan


def load_plan(directory: Path) -> Plan | Building:
    cad = json.loads(_read(directory / "cad.json"), object_pairs_hook=_unique_object)
    rows = csv.reader(io.StringIO(_read(directory / "rooms.csv")), strict=True)
    if isinstance(cad, dict) and "floors" in cad:
        return _building(cad, rows)
    _fields(cad, "units", "walls", "openings", "rooms")
    if cad["units"] != "mm":
        raise ValueError("expected mm units")
    if not all(isinstance(cad[k], list) for k in ("walls", "openings", "rooms")):
        raise ValueError("expected lists of walls, openings and rooms")

    walls = [_segment(wall) for wall in cad["walls"]]
    openings = Counter()
    for opening in cad["openings"]:
        _fields(opening, "kind", "span")
        if opening["kind"] not in ("door", "cased"):
            raise ValueError("expected opening kind door or cased")
        openings[opening["kind"], _segment(opening["span"])] += 1

    rooms = {}
    for room in cad["rooms"]:
        _fields(room, "id", "bounds")
        key = room["id"]
        if not isinstance(key, str) or not key.strip() or key in rooms:
            raise ValueError("expected unique nonempty room IDs")
        bounds = _coordinates(room["bounds"])
        if bounds[0] >= bounds[2] or bounds[1] >= bounds[3]:
            raise ValueError("expected [xmin,ymin,xmax,ymax] with positive area")
        rooms[key] = bounds

    if next(rows, None) != ["room_id", "number", "name", "area_m2"]:
        raise ValueError("invalid rooms.csv header")
    matrix = Counter()
    for row in rows:
        if len(row) != 4 or not all(cell.strip() for cell in row):
            raise ValueError("expected four nonempty cells per room")
        key, number, name, area = row
        if not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", area):
            raise ValueError("expected decimal area_m2")
        # IDs are local to a submission. An orphan row cannot match any footprint.
        matrix[
            rooms.get(key), number.strip(), name.strip().casefold(), Decimal(area)
        ] += 1
    return Plan(walls, openings, Counter(rooms.values()), matrix)


def _wall_f1(expected, submitted):
    # Sweep each centerline. Credit shared length once, charge all drawn length.
    events = defaultdict(list)
    total = 0
    for side, walls in enumerate((expected, submitted)):
        for axis, offset, start, end in walls:
            events[axis, offset].extend([(start, side, 1), (end, side, -1)])
            total += end - start
    shared = 0
    for line in events.values():
        active = [0, 0]
        previous = 0
        for position, side, delta in sorted(line):
            if all(active):
                shared += position - previous
            active[side] += delta
            previous = position
    return 2 * shared / total if total else 1.0


def _f1(expected: Counter, submitted: Counter):
    total = expected.total() + submitted.total()
    return 2 * (expected & submitted).total() / total if total else 1.0


def load_gold(directory: Path) -> Plan | Building:
    gold = load_plan(directory)
    if (directory / "packet.json").exists():
        from .packet import read_packet

        if not isinstance(gold, Building):
            raise ValueError("packets require the building contract")
        packet = read_packet(directory, {key[0] for key in gold.rooms})
        gold = packet.scored(gold)
        gold.packet = packet
    elif (directory / "issue.json").exists():
        if not isinstance(gold, Building):
            raise ValueError("development issues require the building contract")
        gold.issue = json.loads(_read(directory / "issue.json"))
        _fields(gold.issue, "instruction.md", gold.issue_file)
        if not all(
            isinstance(v, str) and re.fullmatch("[0-9a-f]{64}", v)
            for v in gold.issue.values()
        ):
            raise ValueError("invalid development issue digest")
    if isinstance(gold, Building) and (
        not gold.rooms or gold.rooms.keys() != gold.rows.keys()
    ):
        raise ValueError("incomplete reference room matrix")
    if isinstance(gold, Building) and gold.archival:
        masks = {tuple(cell != "-" for cell in row[:3]) for row in gold.rows.values()}
        if len(masks) != 1:
            raise ValueError("expected consistent visible fields across the scan")
    return gold


def score(gold: Plan | Building, submission: Path) -> dict:
    try:
        plan = load_plan(submission)
        if type(plan) is not type(gold):
            raise ValueError("wrong output contract")
    except (ValueError, OSError, csv.Error, RecursionError) as exc:
        return {"score": 0.0, "ranking": isinstance(gold, Building), "error": str(exc)}

    if isinstance(gold, Building):
        if gold.packet:
            plan = gold.packet.scored(plan)
        return {"ranking": True, **score_building(gold, plan)}
    components = {
        "walls": _wall_f1(gold.walls, plan.walls),
        "openings": _f1(gold.openings, plan.openings),
        "rooms": _f1(gold.rooms, plan.rooms),
        "coordination": _f1(gold.matrix, plan.matrix),
    }
    return {
        "ranking": False,
        "score": round(sum(components.values()) / len(components), 6),
        "components": {k: round(v, 6) for k, v in components.items()},
    }


if __name__ == "__main__":
    result = score(load_gold(Path("/tests/gold")), Path("/logs/artifacts"))
    logs = Path("/logs/verifier")
    (logs / "score.json").write_text(json.dumps(result) + "\n")
    (logs / "reward.txt").write_text(f"{result['score']}\n")
