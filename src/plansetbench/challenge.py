"""Building-space metrics. No image, drawing index or reference IDs enter matching."""

from dataclasses import dataclass
from decimal import Decimal
from math import cos, dist, fsum, prod, radians
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .packet import Packet


@dataclass
class Building:
    walls: list  # (level, width, start, end)
    openings: list  # (level, kind, start, end)
    rooms: dict  # (level, local id) -> polygon
    rows: dict  # (level, local id) -> (number, name, finish, area)
    packet: "Packet | None" = None  # only set by the verifier
    issue: dict | None = (
        None  # trusted digests for single-presentation development tasks
    )

    @property
    def archival(self):
        return isinstance(self.issue, dict) and "sheet.png" in self.issue

    @property
    def issue_file(self):
        return "sheet.png" if self.archival else "issue.pdf"

    @property
    def issue_view(self):
        return "archive" if self.archival else "development"


def area(ring):
    twice_mm2 = sum(x * v - y * u for (x, y), (u, v) in zip(ring, ring[1:] + ring[:1]))
    return Decimal(abs(twice_mm2)) / 2_000_000


def _turn(p, q, r):
    return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])


def validate_ring(ring):
    if len(set(ring)) != len(ring) or not area(ring):
        raise ValueError(
            "expected an open list of distinct polygon vertices with positive area"
        )
    edges = list(zip(ring, ring[1:] + ring[:1]))
    for i, (a, b) in enumerate(edges):
        for c, d in edges[i + 1 :]:
            if b == c or a == d:
                continue
            if any(
                max(a[k], b[k]) < min(c[k], d[k]) or max(c[k], d[k]) < min(a[k], b[k])
                for k in (0, 1)
            ):
                continue
            if (
                _turn(a, b, c) * _turn(a, b, d) <= 0
                and _turn(c, d, a) * _turn(c, d, b) <= 0
            ):
                raise ValueError("room boundary intersects itself")


def _wall_overlap(axis, candidates, tolerance, match_width):
    level, width, a, b = axis
    length = dist(a, b)
    dx, dy = (b[0] - a[0]) / length, (b[1] - a[1]) / length
    intervals = []
    for floor, thickness, c, d in candidates:
        if floor != level or (match_width and width != thickness):
            continue
        # Transform to distance along and perpendicular to this reference axis.
        start = (c[0] - a[0]) * dx + (c[1] - a[1]) * dy
        end = (d[0] - a[0]) * dx + (d[1] - a[1]) * dy
        if end < start:
            start, end, c, d = end, start, d, c
        lo, hi = max(0.0, start), min(length, end)
        if lo >= hi or end - start < cos(radians(5)) * dist(c, d):
            continue
        offset = _turn(a, b, c) / length
        slope = (_turn(a, b, d) / length - offset) / (end - start)
        # Clip at the two tolerance boundaries so splitting a tilted run is neutral.
        if slope:
            left, right = sorted(
                start + (limit - offset) / slope for limit in (-tolerance, tolerance)
            )
            lo, hi = max(lo, left), min(hi, right)
        elif abs(offset) > tolerance:
            continue
        if lo < hi:
            intervals.append((lo, hi))
    # Union on the reference line: two traces of one face cannot earn credit twice.
    covered = last = 0.0
    for lo, hi in sorted(intervals):
        covered += max(0, hi - max(last, lo))
        last = max(last, hi)
    return covered


def _wall_score(expected, proposed, tolerance, match_width):
    total = fsum(dist(a, b) for _, _, a, b in expected + proposed)
    shared = min(
        fsum(_wall_overlap(w, other, tolerance, match_width) for w in walls)
        for walls, other in ((expected, proposed), (proposed, expected))
    )
    return 2 * shared / total if total else 1.0


def _opening_distance(a, b):
    return min(
        max(dist(a[2], c), dist(a[3], d)) for c, d in ((b[2], b[3]), (b[3], b[2]))
    )


def _edge_distance(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)
    t = min(1, max(0, t))
    return dist(p, (a[0] + t * dx, a[1] + t * dy))


def _boundary_distance(left, right):
    # Check both directions, including edge interiors across notches and chamfers.
    worst = 0.0
    for source, target in ((left, right), (right, left)):
        edges = list(zip(target, target[1:] + target[:1]))
        for a, b in zip(source, source[1:] + source[:1]):
            for p in (a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)):
                worst = max(worst, min(_edge_distance(p, c, d) for c, d in edges))
                if worst > 400:
                    return worst
    return worst


def _pair(candidates, limit):
    # Match by location before consulting either the opening type or the CSV.
    taken, used = set(), set()
    for error, ref, pred in sorted(c for c in candidates if c[0] <= limit):
        if ref not in taken and pred not in used:
            taken.add(ref)
            used.add(pred)
            yield error, ref, pred


def _f1(matches, expected, proposed):
    count = len(expected) + len(proposed)
    return 2 * matches / count if count else 1.0


def score_building(gold: Building, submitted: Building):
    openings = list(
        _pair(
            (
                (_opening_distance(a, b), i, j)
                for i, a in enumerate(gold.openings)
                for j, b in enumerate(submitted.openings)
                if a[0] == b[0]
            ),
            limit=250,
        )
    )
    rooms = list(
        _pair(
            (
                (_boundary_distance(a, b), i, j)
                for i, a in gold.rooms.items()
                for j, b in submitted.rooms.items()
                if i[0] == j[0]
            ),
            limit=400,
        )
    )
    bands = {}
    tolerances = (90, 200) if gold.archival else (35, 120)
    for mm in tolerances:
        bands[f"{mm}mm"] = {
            "walls": _wall_score(
                gold.walls, submitted.walls, mm, match_width=not gold.archival
            ),
            "spans": _f1(
                sum(e <= mm for e, _, _ in openings), gold.openings, submitted.openings
            ),
            "rooms": _f1(
                sum(e <= mm for e, _, _ in rooms), gold.rooms, submitted.rooms
            ),
        }
    geometry = prod(
        sum(b[k] for b in bands.values()) / len(bands)
        for k in ("walls", "spans", "rooms")
    ) ** (1 / 3)

    kinds = {}
    for kind in sorted({item[1] for item in gold.openings + submitted.openings}):
        correct = sum(
            gold.openings[i][1] == submitted.openings[j][1] == kind
            for _, i, j in openings
        )
        kinds[kind] = _f1(
            correct,
            [o for o in gold.openings if o[1] == kind],
            [o for o in submitted.openings if o[1] == kind],
        )
    typing = sum(kinds.values()) / len(kinds) if kinds else 1.0
    correct = 0
    # A scan has a single label convention. Omitted columns earn no credit.
    fields = {
        name: i
        for i, name in enumerate(("number", "name", "finish"))
        if not gold.archival or all(row[i] != "-" for row in gold.rows.values())
    }
    hits = dict.fromkeys((*fields, "area"), 0)
    reference_percent = 6 if gold.archival else 2
    for _, ref, pred in rooms:
        if pred not in submitted.rows:
            continue
        a, b = gold.rows[ref], submitted.rows[pred]
        drawn = area(submitted.rooms[pred])
        checks = {key: a[i] == b[i] for key, i in fields.items()}
        checks["area"] = (
            abs(b[3] - a[3]) * 100 <= a[3] * reference_percent
            and abs(b[3] - drawn) * 100 <= drawn * 2
        )
        correct += all(checks.values())
        for key, match in checks.items():
            hits[key] += match
    coordination = _f1(correct, gold.rows, submitted.rows)
    return {
        "score": round((geometry * typing * coordination) ** (1 / 3), 6),
        "geometry": round(geometry, 6),
        "by_tolerance": {
            key: {k: round(v, 6) for k, v in band.items()}
            for key, band in bands.items()
        },
        "opening_types": round(typing, 6),
        "by_kind": {k: round(v, 6) for k, v in kinds.items()},
        "coordination": round(coordination, 6),
        "by_field": {
            k: round(_f1(v, gold.rows, submitted.rows), 6) for k, v in hits.items()
        },
    }
