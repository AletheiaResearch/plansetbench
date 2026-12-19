"""Finish packages, change orders and circulation rules for the development set."""

from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from random import Random

from alternates import OPTIONS, ORDER, REVERSED
from shapely import Polygon
from studies import COORD, SPACE, layout

from plansetbench.challenge import area

PROGRAMS = {
    "clinic": "Supply Exam Exam Intake WC Clean Gallery Lab Consult Scan Exam Pharmacy Staff",
    "archives": "Intake Stacks Stacks Sorting Spine Passage Study Reading Records Repair",
    "atelier": "Foyer Print Edit Casting Gallery Prep Kiln Studio Studio Framing Store",
    "canteen": "Dry Cold Dining Dining Wash Prep Servery Kitchen Staff Bakery Delivery",
    "radio": "Foyer Greenroom Booth Live Gallery Control Mix Record Edit News Booth",
    "nursery": "Play Reception Play Sleep Pantry Hall Kitchen Staff Play Sleep Quiet",
    "workshop": "Tools Receiving Assembly Fabrication Store Aisle Packing Dispatch Repair Paint Cutting",
    "library": "Lobby Periodicals Reading Store Desk Reference Files Gallery Carrels Study Study Stacks",
}

# Detail / build-up / skirting / joint profile. The map points to details, not SKUs.
DETAILS = {
    11: ("B1", "COVE", "FLUSH"),
    14: ("B2", "TIMBER", "FLUSH"),
    22: ("B3", "COVE", "REVEAL"),
    25: ("B1", "METAL", "REVEAL"),
    32: ("B4", "TIMBER", "REBATE"),
    36: ("B2", "METAL", "REBATE"),
}
FINISH = {"B1": "CT2", "B2": "WD1", "B3": "RS3", "B4": "CP7"}


def distances(start, links, locked=False):
    graph = defaultdict(list)
    for kind, pair in links:
        if len(pair) == 2 and not (locked and kind == "sliding"):
            a, b = pair
            graph[a].append(b)
            graph[b].append(a)
    depth = {start: 0}
    queue = deque([start])
    while queue:
        a = queue.popleft()
        for b in graph[a]:
            if b not in depth:
                depth[b] = depth[a] + 1
                queue.append(b)
    return depth


def zones(name, links, spans, rings, marks):
    entry = next(pair[0] for kind, pair in links if kind == "door" and len(pair) == 1)
    windows = [
        (pair[0], op["span"])
        for (kind, pair), op in zip(links, spans, strict=True)
        if kind == "window"
    ]
    match name:
        case "fan":
            return "Four or more interior crossings from entry by shortest route", {
                i for i, n in distances(entry, links).items() if n >= 4
            }
        case "courtyard":
            return "Any window onto the enclosed open court", {
                i
                for i, (x, y, u, v) in windows
                if 0 < x + u < 48000 and 0 < y + v < 40000
            }
        case "sawtooth":
            return "Any window oblique to both survey axes", {
                i for i, (x, y, u, v) in windows if x != u and y != v
            }
        case "dogleg":
            counts = Counter(i for _, pair in links if len(pair) == 2 for i in pair)
            return "Direct passages into at least three different rooms", {
                i for i, n in counts.items() if n >= 3
            }
        case "lantern":
            return "Unreachable from entry with all sliding leaves locked", set(
                range(len(rings))
            ) - distances(entry, links, locked=True).keys()
        case "terraces":
            return "Two or more separate glazed window assemblies", {
                i for i, n in Counter(i for i, _ in windows).items() if n >= 2
            }
        case "trapezoid":
            return "Axis area above 32 square metres", {
                i for i, r in enumerate(rings) if area(r) > 32
            }
        case "switchback":
            depth = distances(entry, links)
            target = max(depth, key=depth.get)
            back = distances(target, links)
            return f"Shortest route from entry to {marks[target]} inclusive", {
                i for i, n in depth.items() if n + back[i] == depth[target]
            }


@dataclass
class Issue:
    name: str
    walls: list
    openings: list
    rooms: list
    fixtures: list
    marks: list
    details: list
    tender: list
    current: list
    notices: list
    # Map paper coordinates to building survey coordinates, including reflections.
    basis: tuple
    slider: str

    def survey(self, x, y):
        (a, b), (c, d), (u, v) = self.basis
        return [a * x + c * y + u, b * x + d * y + v]

    def answers(self):
        def run(s):
            return self.survey(*s[:2]) + self.survey(*s[2:4]) + s[4:]

        cad = {
            "level": "01",
            "walls": [run(s) for s in self.walls],
            "openings": [dict(op, span=run(op["span"])) for op in self.openings],
            "rooms": [
                {"id": mark, "polygon": [self.survey(*p) for p in ring]}
                for mark, ring in zip(self.marks, self.rooms, strict=True)
            ],
        }
        rows = [
            ["01", mark, *labels, f"{area(ring):.2f}"]
            for mark, labels, ring in zip(
                self.marks, self.current, self.rooms, strict=True
            )
        ]
        return cad, rows


def option_scope(links, marks, rng):
    incident = defaultdict(set)
    for kind, pair in links:
        incident[kind].update(pair)
    cased, sliding = incident["cased"], incident["sliding"]
    entry = next(p[0] for k, p in links if k == "door" and len(p) == 1)
    routes = distances(entry, links, locked=True)
    rules = [
        ("Rooms with a cased opening but no sliding leaf", cased - sliding),
        ("Rooms with a sliding leaf but no cased opening", sliding - cased),
        ("Rooms with both a window and a cased opening", cased & incident["window"]),
        ("Rooms without a sliding leaf", set(range(len(marks))) - sliding),
        (
            "Unreachable from entry with sliding leaves locked",
            set(range(len(marks))) - routes.keys(),
        ),
        (
            "Exactly two crossings from entry by shortest route with sliders locked",
            {i for i, n in routes.items() if n == 2},
        ),
    ]
    return rng.choice(
        [(text, scope) for text, scope in rules if 2 <= len(scope) <= len(marks) - 2]
    )


def issue(name, source=None):
    rng = Random(name)
    if source:
        walls, openings, spaces, fixtures = source
        names, rooms = zip(*spaces)
    else:
        walls, openings, rooms, fixtures, links = layout(name, reverse=name in REVERSED)
        names = (
            PROGRAMS[name].split()
            if name in COORD
            else ["Gallery" if Polygon(r).area > 36e6 else "Studio" for r in rooms]
        )
    count = len(rooms)
    marks = [f"R{m}" for m in rng.sample(range(10, 99), count)]
    details = (list(DETAILS) * 5)[:count]
    rng.shuffle(details)
    tender = [
        [f"01{n}", use, FINISH[DETAILS[detail][0]]]
        for n, use, detail in zip(
            rng.sample(range(10, 99), count), names, details, strict=True
        )
    ]
    current = [row.copy() for row in tender]
    basis = ((1, 0), (0, 1), (0, 0))
    if name in SPACE or name in OPTIONS:
        if name in OPTIONS:
            rule, selected = option_scope(links, marks, rng)
            index = ORDER.index(name) % 8
        else:
            rule, selected = zones(name, links, openings, rooms, marks)
            index = list(SPACE).index(name)
        x, y = [(0, 1), (-1, 0), (0, -1), (1, 0)][index % 4]
        basis = (
            (x, y),
            (-y, x) if index < 4 else (y, -x),
            (5500 + index * 350, -3150 - index * 500),
        )
    elif source:
        rule = "Baths and exterior rooms including loggias and balconies"
        selected = {
            i for i, use in enumerate(names) if use in ("BATHROOM", "LOGGIA", "BALCONY")
        }
    else:
        rules = {
            "clinic": ("All details using a coved base", lambda d: d[1] == "COVE"),
            "archives": (
                "Every B1 build-up except metal skirting",
                lambda d: d[0] == "B1" and d[1] != "METAL",
            ),
            "atelier": (
                "Any reveal joint or metal base",
                lambda d: d[2] == "REVEAL" or d[1] == "METAL",
            ),
            "canteen": (
                "All flush joints except timber base",
                lambda d: d[2] == "FLUSH" and d[1] != "TIMBER",
            ),
            "radio": (
                "Replace both rebated threshold assemblies",
                lambda d: d[2] == "REBATE",
            ),
            "nursery": (
                "All timber bases plus build-up B3",
                lambda d: d[1] == "TIMBER" or d[0] == "B3",
            ),
            "workshop": (
                "Metal skirting where the joint is not rebated",
                lambda d: d[1] == "METAL" and d[2] != "REBATE",
            ),
            "library": ("All B2 build-ups regardless of joint", lambda d: d[0] == "B2"),
        }
        rule, applies = rules[name]
        selected = {i for i, k in enumerate(details) if applies(DETAILS[k])}
    assert 0 < len(selected) < count, name
    new = rng.choice(["RF4", "ES6", "TX9", "RB8"])
    for i in selected:
        current[i][2] = new
    a, b = rng.sample(range(count), 2)
    current[a][0], current[b][0] = current[b][0], current[a][0]
    notices = [
        f"Exchange room numbers only - {marks[a]} and {marks[b]}",
        f"Substitute floor {new} in this scope only:",
        rule,
    ]
    if name in COORD:
        n = rng.randrange(count)
        current[n][1] = "Records room" if name != "archives" else "Map vault"
        notices.append(f"At {marks[n]} revise use to {current[n][1]}")
    if name in OPTIONS:
        kind, (a, b) = rng.choice(
            [(k, p) for k, p in links if k in ("sliding", "cased")]
        )
        notices.append(
            f"Use only the A101 with a {kind} opening between {marks[a]} and {marks[b]}."
        )
    return Issue(
        name,
        walls,
        openings,
        rooms,
        fixtures,
        marks,
        details,
        tender,
        current,
        notices,
        basis,
        rng.choice(("J1", "J2")),
    )
