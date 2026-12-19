"""Guest wing in drawing inches. The cut plan and takeoff share wall locations."""

from dataclasses import dataclass
from decimal import Decimal

PITCH, DEPTH, HALL = 162, 348, 72
RUN = 16 * PITCH
CORE = (7 * PITCH, 9 * PITCH)
TYPES = {
    "K1": ("King", "CPT-1"),
    "Q2": ("Double queen", "CPT-2"),
    "KA": ("Accessible king", "CPT-1"),
}


def mm(inches):
    return round(inches * 25.4)


@dataclass(frozen=True)
class Unit:
    level: int
    bay: int
    side: int

    @property
    def hand(self):
        return -1 if self.bay % 2 == 0 else 1

    @property
    def number(self):
        index = self.bay - (2 if self.bay > 8 else 0)
        return str(self.level * 100 + index * 2 + (1 if self.side == 1 else 2))

    @property
    def kind(self):
        if self.number in ("513", "516", "409", "420"):
            return "KA"
        return "Q2" if (self.bay + (self.side < 0) + self.level) % 5 in (0, 1) else "K1"

    def point(self, x, y):
        return (self.bay + (self.hand < 0)) * PITCH + self.hand * x, (
            HALL if self.side > 0 else 0
        ) + self.side * y

    def linework(self):
        # x, y, length, vertical, width, (near jamb, far jamb, symbol)
        acc = self.kind == "KA"
        width = 100 if acc else 92
        entry = 112 if acc else 114
        yield 0, 0, PITCH, False, 8, (entry, entry + 36, "door")
        yield 0, DEPTH, PITCH, False, 12, (39, 123, "window")
        yield width, 0, 108, True, 5, ((10, 46, "sliding") if acc else (24, 56, "door"))
        yield 0, 108, width, False, 5, None
        yield 14, 0, 68, True, 5, None
        yield 0, 68, 14, False, 5, None
        # Party walls are shared. Count each once, including both core returns.
        for x in (0, PITCH):
            east = self.point(x, 0)[0]
            if east == self.bay * PITCH or east in (CORE[0], RUN):
                yield x, 0, DEPTH, True, 8, None


def units(level):
    return [Unit(level, i, s) for i in range(16) if i not in (7, 8) for s in (1, -1)]


def takeoff(level=5, revised=True):
    floor = {"level": f"{level:02}", "walls": [], "rooms": [], "openings": []}
    rows = []
    for i, unit in enumerate(units(level)):
        for x, y, length, vertical, width, cut in unit.linework():
            points = {}
            for d in (0, length, *cut[:2]) if cut else (0, length):
                point = unit.point(x, y + d) if vertical else unit.point(x + d, y)
                points[d] = list(map(mm, point))
            if cut:
                a, b, kind = cut
                floor["openings"].append({"kind": kind, "span": points[a] + points[b]})
                runs = [(0, a), (b, length)]
            else:
                runs = [(0, length)]
            for a, b in runs:
                floor["walls"].append(points[a] + points[b] + [mm(width)])
        ring = [
            list(map(mm, unit.point(x, y)))
            for x, y in [(0, 0), (PITCH, 0), (PITCH, DEPTH), (0, DEPTH)]
        ]
        key = f"suite-{i + 1}"
        floor["rooms"].append({"id": key, "polygon": ring})
        name, finish = TYPES[unit.kind]
        if revised and unit.number in ("505", "506", "521", "522"):
            finish = "CPT-3"
        area = Decimal(PITCH * DEPTH) * Decimal("0.00064516")
        rows.append([floor["level"], key, unit.number, name, finish, f"{area:.2f}"])
    return floor, rows


def wall(p, x, y, length, vertical, width, cut=None):
    with p.view(x, y, angle=90 if vertical else 0):
        r = width / 2
        for a, b in [(0, cut[0]), (cut[1], length)] if cut else [(0, length)]:
            p.box(a, -r, b - a, width, 0.78, 0.89 if width > 5 else 1)
            for s in (-1, 1):
                p.l(a, s * (r - 1.25), b, s * (r - 1.25), 0.33)
                p.l(a, s * r, b, s * r, 1.05 if width > 5 else 0.7)
            if width >= 8:
                p.hatch(a, -r, b - a, width, 7, 0.35, 0.23)
        if not cut:
            return
        a, b, kind = cut
        for u, s in [(a, -1), (b, 1)]:
            p.box(u - 1, -r - 0.7, 2, width + 1.4, 0.65, 1)
            p.box(u - 1 + 2 * s, -r - 1.4, 2, width + 2.8, 0.5)
            p.l(u, -r, u, r, 1.2)
        if kind == "window":
            for k in (-4, -2.5, -1, 2, 4, 7):
                p.l(a, k, b, k, 0.58 if k != 7 else 0.98)
            for mullion in (a + 20, b - 20):
                p.box(mullion - 1, -4, 2, 8, 0.8, 1)
            p.box(a - 3, -9, b - a + 6, 2, 0.53)
            p.dash(a - 7, -13, b + 7, -13, (5, 2))
        elif kind == "cased":
            p.dash(a, 0, b, 0, (5, 2))
        elif kind == "sliding":
            p.dash(a, 0, b, 0, (5, 2))
            p.box(b - 5, -3, b - a, 1.7, 0.72)
            p.poly([(a + 7, -3), (b - 6, -3), (b - 11, -1)], 0.54)
        else:
            leaf = b - a - 2
            p.box(b - 2.7, 0, 1.7, leaf, 0.75)
            p.l(a + 1, 0, b - 1, 0, 0.32)
            p.pen(0.51)
            p.arc(b - 1 - leaf, -leaf, b - 1 + leaf, leaf, 90, 90)
            p.round(b - 1, 0, 0.8, 0.6, 0)
            p.l(b - 5, leaf - 3, b, leaf - 3, 0.75)


def bath(p, accessible):
    # Plumbing chase, waste stack, lavatory, WC and tub or roll-in shower.
    p.l(4, 5, 12, 65, 0.5)
    p.l(12, 5, 4, 65, 0.5)
    for y in (12, 21, 56):
        p.round(8, y, 2.6)
    p.box(17, 4, 59, 21, 0.85)
    p.box(19, 6, 55, 17, 0.33)
    p.ellipse(36, 8, 54, 19)
    p.round(45, 13, 1)
    p.round(45, 6, 1.3)
    p.l(39, 6, 51, 6, 0.8)
    p.box(17, 37, 7, 17, 0.68)
    p.pen(0.58)
    p.roundRect(24, 38, 20, 15, 7)
    p.ellipse(27, 40, 42, 51)
    p.l(20, 35, 20, 57, 0.38)
    p.l(28, 65, 61, 65, 0.92)
    p.box(4, 71, 62, 34, 0.76)
    if accessible:
        for x in (4, 66):
            for y in (71, 105):
                p.l(x, y, 22, 88, 0.4)
        p.round(22, 88, 2.5)
        p.dash(5, 69, 65, 69, (3, 2))
        p.pen(0.4, 0.36)
        p.setDash([6, 2])
        p.circle(68, 54, 30)
        p.setDash()
    else:
        p.roundRect(7, 74, 56, 28, 6)
        p.roundRect(9, 76, 52, 24, 5)
        p.round(15, 88, 1.8)
    p.l(6, 88, 11, 88, 1.5)
    p.round(8, 82, 1.2)
    p.round(8, 94, 1.2)
    p.box(70, 82, 17, 22, 0.45)
    p.l(70, 82, 87, 104, 0.36)
    p.l(70, 104, 87, 82, 0.36)


def furniture(p, twin):
    for y in [134, 219] if twin else [157]:
        h = 60 if twin else 76
        p.pen(0.48, 0.32)
        p.roundRect(7, y, 81, h, 3)
        p.roundRect(9, y + 2, 77, h - 4, 2)
        p.rect(5, y - 3, 2, h + 6)
        for j in (0, 1):
            p.roundRect(11, y + 5 + j * h / 2, 15, h / 2 - 10, 3)
        p.line(30, y + 2, 30, y + h - 2)
        p.line(33, y + 2, 33, y + h - 2)
        p.line(33, y + h - 12, 46, y + h - 2)
    for v in [197] if twin else [133, 237]:
        p.box(6, v, 17, 19, 0.5, None, 0.28)
        p.round(15, v + 10, 5, 0.44, None, 0.3)
        p.l(15, v + 5, 15, v + 15, 0.35, 0.3)
    p.box(136, 141, 21, 111, 0.51, None, 0.25)
    for v in [142, 178, 181, 216, 219, 250]:
        p.l(136, v, 157, v, 0.36, 0.3)
    p.box(149, 182, 4, 33, 0.48, None, 0.23)
    p.box(137, 49, 21, 57, 0.55)
    for y in range(53, 95, 9):
        p.l(140, y, 155, y + 5, 0.34, 0.42)
    p.l(147, 49, 147, 106, 0.48)
    p.dash(133, 48, 133, 106, (4, 2), 0.46)
    p.box(121, 290, 36, 47, 0.52, None, 0.3)
    p.pen(0.5, 0.3)
    p.roundRect(99, 302, 20, 22, 4)
    p.line(102, 305, 102, 321)
    p.roundRect(9, 297, 31, 32, 6)
    p.roundRect(12, 303, 25, 22, 3)
    p.circle(58, 314, 12)
    p.rect(44, 330, 76, 5)
    for x in range(46, 118, 3):
        p.line(x, 330, x, 335)


def guest(p, u, ceiling=False):
    with p.view(*u.point(0, 0), u.hand, u.side):
        if not ceiling:
            furniture(p, u.kind == "Q2")
            bath(p, u.kind == "KA")
        else:
            for y in range(12, 348, 24):
                p.l(0, y, PITCH, y, 0.4, 0.4)
            for x in range(9, 162, 24):
                p.l(x, 0, x, DEPTH, 0.4, 0.4)
            for x, y in [(39, 41), (118, 58), (76, 211), (39, 285), (128, 285)]:
                p.round(x, y, 5, 0.85, 1)
                p.l(x - 4, y - 4, x + 4, y + 4, 0.65)
                p.l(x - 4, y + 4, x + 4, y - 4, 0.65)
                p.dash(x, y, 118, 12, (4, 3), 0.38)
            p.box(57, 134, 24, 24, 0.7)
            p.l(57, 134, 81, 158, 0.72)
            p.l(81, 134, 57, 158, 0.72)
        for seg in u.linework():
            wall(p, *seg)
    x, y = u.point(109, 228)
    p.box(x - 22, y - 10, 44, 20, 0, 1)
    p.txt(x, y + 2, "GUEST " + u.kind, 6.8, "mid", limit=43)
    p.box(x - 14, y - 11, 28, 11, 0.75, 1)
    p.txt(x, y - 9, u.number, 7.1, "mid", bold=True)
    p.tag(*u.point(132, -12), u.number, 10, 6)
    p.tag(*u.point(76, 40), "B2" if u.kind == "KA" else "B1", 8, 6)
    p.tag(*u.point(80, 360), "W3", 9, 4)
    p.tag(*u.point(14, 121), "P3", 8, 4)
    p.l(*u.point(14, 113), *u.point(14, 108), 0.62)
    if u.kind == "KA":
        p.tag(*u.point(109, 192), "A", 10, 8)
