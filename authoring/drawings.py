"""Architectural, interiors and field sheets for the development issues."""

import io
from itertools import pairwise
from math import atan2, ceil, degrees, dist, floor
from random import Random

import cv2
import numpy as np
import pypdfium2 as pdfium
from alternates import FIELD_COPY, OPTIONS
from issuance import DETAILS, FINISH
from PIL import Image
from plot import Plot
from reportlab.lib.utils import ImageReader
from shapely import Polygon
from shapely.ops import polylabel
from swiss import SOURCES

SIZE = (1584, 1116)
INDEX = {
    "A101": "Setting out / partitions",
    "I201": "Floor limits / detail keys",
    "A601": "Room register / tender",
    "D510": "Thresholds / wall types",
    "SI03": "Field changes / control",
}
WIDTHS = {120: 0.99, 200: 0.61, 300: 0.18}


def stations(job):
    xs, ys = [], []
    for x, y, u, v, _ in job.walls:
        xs.extend([x, u])
        ys.extend([y, v])
    for r in job.rooms:
        for x, y in r:
            xs.append(x)
            ys.append(y)
    return [
        list(range(floor(min(t) / 2000) * 2000, ceil(max(t) / 2000) * 2000 + 1, 2000))
        for t in (xs, ys)
    ]


def sheet(p, job, code):
    p.setPageSize(SIZE)
    p.box(25, 23, 1534, 1070, 1.2)
    p.box(30, 28, 1524, 1060, 0.4)
    p.box(1310, 28, 244, 1060, 1.3)
    p.box(1310, 985, 244, 103, 0, 0.11)
    p.txt(1329, 1046, "FIELD / 01", 18, bold=True, g=1)
    p.txt(1330, 1013, "DESIGN DEVELOPMENT    /    METRIC", 7.4, g=1)
    p.txt(1329, 942, job.name.replace("-", " "), 14, bold=True, limit=204)
    p.txt(1329, 919, "HOUSING SURVEY" if job.name in SOURCES else "INTERIOR FIT OUT", 8)
    p.table(
        1329, 878, [51, 154], [("INDEX", "SHEETS IN ISSUE"), *INDEX.items()], 24, 7.2, 2
    )
    p.txt(1329, 682, "GENERAL NOTES", 10, bold=True)
    lines = [
        "ALL DIMENSIONS IN MM.",
        "GRID 2000 IN BOTH DIRECTIONS.",
        "USE CONTROL ON SI03 FOR SET OUT.",
        "ELEVATIONS ARE NOT PLAN VIEWS.",
        "DO NOT SCALE DETAILS.",
        "REPORT CONFLICTS BEFORE WORK.",
    ]
    for i, txt in enumerate(lines):
        p.txt(1329, 653 - 20 * i, f"{i + 1}.", 7)
        p.txt(1349, 653 - 20 * i, txt, 7.4, limit=190)
    p.table(
        1329,
        479,
        [44, 112, 49],
        [
            ("REV", "RECORD", "DATE"),
            ("A", "TENDER", "03/08"),
            ("B", "COORDINATION", "22/08"),
            ("C", "SI03 ISSUED", "17/09"),
        ],
        23,
        7,
    )
    p.l(1310, 315, 1554, 315, 1)
    p.txt(1329, 275, "DRAWING TITLE", 7)
    p.txt(1329, 244, INDEX[code], 12, bold=True, limit=207)
    p.txt(
        1329,
        191,
        "LEVEL 01        /        " + ("TENDER A" if code == "A601" else "ISSUE C"),
        8,
    )
    p.l(1310, 158, 1554, 158, 1)
    p.txt(1328, 80, code, 44, bold=True)
    p.txt(
        1329,
        46,
        "GENERATED PLOT   /   "
        + ("SWISS DWELLINGS V3" if job.name in SOURCES else "ORIGINAL STUDY"),
        6.5,
    )


def chain(p, x, y, values, k, angle=0):
    with p.view(x, y, angle=angle):
        for j, v in enumerate(values):
            a = (v - values[0]) * k
            p.l(a, -6, a, 14, 0.38)
            p.l(a - 2, -2, a + 2, 2, 1.3)
            if j:
                d = v - values[j - 1]
                p.l(a - d * k, 0, a, 0, 0.45)
                p.txt(a - d * k / 2, 3, d, 6.2, "mid", limit=d * k - 3)


def opening(p, job, op, scale):
    x, y, u, v = op["span"]
    length = dist((x, y), (u, v)) * scale
    typ = op["kind"]
    with p.view(x * scale, y * scale, angle=degrees(atan2(v - y, u - x))):
        for t in [0, length]:
            p.l(t, -3, t, 3, 1.2)
        if typ == "window":
            for h in (-2.1, 0, 2.1):
                p.l(0, h, length, h, 0.62)
            p.l(length / 2, -2.1, length / 2, 2.1, 1)
        elif typ == "door":
            p.box(0, 0, 1.35, length, 0.62, 1)
            p.pen(0.48, 0.26)
            p.arc(-length, -length, length, length, 0, 90)
            p.dash(0, 0, length, 0, (2, 2), 0.38, 0.33)
        else:
            p.dash(0, 0, length, 0, (5, 2), 0.85, 0)
            key = (
                job.slider
                if typ == "sliding"
                else ("J1" if job.slider == "J2" else "J2")
            )
            p.tag(length / 2, 0, key, 7)


def plan(p, job, mode, box):
    x0, y0, w, h = box
    xs, ys = stations(job)
    dx, dy = xs[-1] - xs[0], ys[-1] - ys[0]
    k = min(w / dx, h / dy)
    ox, oy = x0 + (w - k * dx) / 2, y0 + (h - k * dy) / 2
    with p.view(ox, oy):
        for axis, values, span in [(0, xs, dy), (1, ys, dx)]:
            for i, value in enumerate(values):
                s = (value - values[0]) * k
                if axis:
                    p.dash(-19, s, span * k + 19, s, (10, 3, 1, 3), 0.42, 0.64)
                    cx, cy = -26, s
                else:
                    p.dash(s, -19, s, span * k + 19, (10, 3, 1, 3), 0.42, 0.64)
                    cx, cy = s, span * k + 26
                p.round(cx, cy, 7.5, 0.55, 1)
                p.txt(
                    cx, cy - 2.4, ("V" if axis else "H") + str(i), 5.4, "mid", limit=12
                )
        if mode in ("architecture", "interiors"):
            # Figured chain on external stations, plus the grid-to-grid controls.
            for i, values in enumerate([xs, ys]):
                raw = sorted({s[j] for s in job.walls for j in (i, i + 2)})
                if mode == "interiors" and job.name in OPTIONS:
                    raw = sorted({p[i] for ring in job.rooms for p in ring})
                dims = [values[0]]
                for n in raw:
                    if min(n - dims[-1], values[-1] - n) * k > 24:
                        dims.append(n)
                dims.append(values[-1])
                x, y = (dx * k + 34, 0) if i else (0, -34)
                chain(p, x, y, dims, k, 90 * i)
                chain(
                    p, x + 22 * i, y - 22 * (1 - i), [values[0], values[-1]], k, 90 * i
                )
    with p.view(ox - xs[0] * k, oy - ys[0] * k):
        if mode == "architecture":
            for kind, coords in job.fixtures:
                pts = [(x * k, y * k) for x, y in zip(coords[::2], coords[1::2])]
                p.poly(pts, 0.54, g=0.48)
                x, y = Polygon(pts).centroid.coords[0]
                if kind == "DESK":
                    p.box(x - 6, y - 5, 12, 8, 0.43, None, 0.42)
                    p.l(x - 4, y + 5, x + 4, y + 5, 0.6, 0.45)
                    p.round(x, y - 0.5 * k * 1000, 3.9, 0.52, None, 0.5)
                else:
                    p.round(x, y, 4.2, 0.5, None, 0.38)
                    for a, b in pairwise(pts):
                        if dist(a, b) > 20:
                            p.l(*a, x, y, 0.37, 0.55)
        # Common backgrounds must not identify the accepted jamb positions.
        runs = job.walls
        if mode != "architecture" and job.name in OPTIONS:
            runs = [[*a, *b, 0] for r in job.rooms for a, b in pairwise(r + r[:1])]
        for x, y, u, v, t in runs:
            if mode == "architecture":
                with p.view(k * x, k * y, angle=degrees(atan2(v - y, u - x))):
                    p.box(
                        0, -t * k / 2, k * dist((x, y), (u, v)), t * k, 0.77, WIDTHS[t]
                    )
            else:
                p.l(
                    k * x, k * y, k * u, k * v, 1.7 if mode == "underlay" else 2.5, 0.73
                )
        if mode == "architecture":
            for op in job.openings:
                opening(p, job, op, k)
        if mode == "interiors":
            for ring, mark, key in zip(job.rooms, job.marks, job.details, strict=True):
                pts = [(x * k, y * k) for x, y in ring]
                p.poly(pts + [pts[0]], 0.89)
                center = polylabel(Polygon(pts), tolerance=0.4)
                x, y = center.coords[0]
                size = min(1.18, center.distance(Polygon(pts).boundary) / 28)
                with p.view(x, y, size):
                    p.box(-21, 0, 42, 16, 0.9, 1)
                    p.txt(0, 4.5, mark, 8, "mid", bold=True)
                    p.round(0, -11, 11, 0.72, 1)
                    p.l(-11, -11, 11, -11, 0.65)
                    p.txt(0, -9, key, 6, "mid")
                    p.txt(0, -18, "D510", 5.2, "mid")
        if mode == "underlay":
            for ring in job.rooms:
                x, y = polylabel(Polygon(ring), tolerance=15).coords[0]
                p.box(x * k - 6, y * k - 6, 12, 12, 0.6, 1)
                p.l(x * k - 6, y * k - 6, x * k + 6, y * k + 6)
                p.l(x * k - 6, y * k + 6, x * k + 6, y * k - 6)


def register(p, job):
    rows = [("KEY", "ROOM NO.", "DESIGNATION", "FLOOR", "BASE HT.", "HEAD")]
    for mark, (number, use, code) in sorted(zip(job.marks, job.tender, strict=True)):
        rows.append((mark, number, use, code, "100", "2400"))
    p.txt(77, 996, "01   /   ROOM REGISTER", 20, bold=True)
    p.txt(77, 963, "TENDER RETURN   -   SUBJECT TO ARCHITECT CHANGES", 10)
    p.table(77, 920, [72, 90, 189, 80, 82, 72], rows, 29, 9, 4)
    p.txt(726, 996, "02   /   LIGHTING BACKGROUND", 14, bold=True)
    plan(p, job, "underlay", (768, 466, 463, 437))
    p.caption(747, 395, 2, "REFLECTED CEILING   /   TENDER", "NTS", 459)
    p.table(
        735,
        329,
        [85, 206, 91, 96],
        [
            ("TYPE", "LAMP", "MOUNT", "DRIVER"),
            ("P1", "RECESSED PANEL", "FLUSH", "REMOTE"),
            ("P2", "LINEAR", "SURFACE", "INTEGRAL"),
            ("L7", "EMERGENCY", "WALL", "BATTERY"),
        ],
        30,
        9,
    )
    p.txt(735, 149, "SEE I201 FOR FINISH EXTENTS AND THRESHOLD REFERENCES.", 8.5)
    p.txt(735, 122, "ROOM TAGS ARE FIXED. ROOM NUMBERS MAY CHANGE.", 8.5)


def details(p, job):
    for i, (key, (build, base, joint)) in enumerate(DETAILS.items()):
        x, y = 89 + (i % 3) * 402, 691 - (i // 3) * 310
        with p.view(x, y):
            p.box(21, 62, 38, 202, 1)
            p.hatch(21, 62, 38, 202, 8)
            p.box(10, 18, 314, 44, 1)
            p.hatch(10, 18, 314, 44, 11)
            p.box(59, 62, 128, 14, 0.76, 0.8)
            drop = {"FLUSH": 0, "REVEAL": 4, "REBATE": 10}[joint]
            p.box(199, 62, 125, 14 - drop, 0.9, 0.72)
            p.box(187, 62, 12, 14 - drop, 0.7, 0.18)
            p.box(59, 76, 9, 68, 0.7, 0.48)
            if base == "COVE":
                p.arc(68, 76, 110, 118, 180, 90)
            for j, (a, b, text) in enumerate(
                [
                    (63, 124, base + " BASE"),
                    (193, 72, joint + " JOINT"),
                    (252, 69, build + " / " + FINISH[build]),
                ]
            ):
                t = 241 - j * 42
                p.poly([(a, b), (a + 16, t), (320, t)], 0.65)
                p.round(a, b, 1.8, 0.45, 0)
                p.txt(316, t + 6, text, 9, "right")
            p.caption(0, -11, key, "EDGE   /   " + build, "NTS", 321)
    p.table(
        81,
        283,
        [84, 100, 95, 166],
        [
            ("WALL", "FILL", "WIDTH", "BUILD"),
            ("P1", "WHITE", "120", "METAL STUD"),
            ("P2", "GREY", "200", "BLOCK"),
            ("P3", "DARK", "300", "COMPOSITE"),
        ],
        32,
        9,
    )
    other = "J2" if job.slider == "J1" else "J1"
    p.table(
        597,
        283,
        [102, 165, 122, 189],
        [
            ("KEY", "TYPE", "LEAF", "SYMBOL"),
            ("D", "DOOR", "SWING", "ARC"),
            (job.slider, "SLIDING", "POCKET", "KEYED DASH"),
            (other, "CASED", "NONE", "KEYED DASH"),
            ("W", "WINDOW", "FIXED", "TRIPLE LINE"),
        ],
        32,
        9,
    )


def change(p, job):
    p.txt(79, 990, "FIELD INSTRUCTION    /    03", 23, bold=True)
    p.txt(
        79,
        948,
        "ISSUED FOR CONSTRUCTION    /    REPLACES CONFLICTING TENDER ITEMS ONLY",
        10,
    )
    p.l(79, 915, 1250, 915, 1.4)
    p.txt(79, 857, "01     FINISH AND SIGNAGE CHANGES", 13, bold=True)
    for j, text in enumerate(job.notices):
        p.txt(101, 803 - j * 35, text, 11, bold=j == 2, limit=526)
    p.txt(79, 599, "02     SURVEY CONTROL   /   BUILDING MM", 13, bold=True)
    xs, ys = stations(job)
    rows = [("GRID", "X", "Y")]
    for i, j in [
        (0, 0),
        (len(xs) - 1, 0),
        (0, len(ys) - 1),
        (len(xs) - 1, len(ys) - 1),
    ]:
        rows.append((f"H{i}/V{j}", *job.survey(xs[i], ys[j])))
    p.table(97, 550, [122, 130, 130], rows, 38, 11)
    plan(p, job, "underlay", (739, 398, 473, 433))
    p.caption(731, 344, 3, "GRID CORRESPONDENCE   /   KEY PLAN", "NTS", 491)
    p.txt(80, 262, "03     APPLICATION", 13, bold=True)
    notes = [
        "Apply changes by fixed R key. Do not transfer finishes with number changes.",
        "Detail references identify all instances, including opposite hands. Base and joint refer to D510.",
    ]
    if job.name in SOURCES:
        notes.append(
            "Net floor limits govern over nominal wall types. Exclude common areas and service shafts from the register."
        )
    else:
        notes.extend(
            [
                "Use the room inside the only exterior swing as entry for routes. Count each interior opening as one crossing.",
                "All door, sliding and cased spans are traversable in both directions unless locked. Windows are not passages.",
            ]
        )
    for j, t in enumerate(notes):
        p.txt(102, 221 - 24 * j, t, 9)


def plot_sheet(p, job, code):
    sheet(p, job, code)
    if code in ("A101", "I201"):
        arch = code == "A101"
        plan(p, job, "architecture" if arch else "interiors", (142, 203, 1050, 804))
        p.caption(93, 96, 1, INDEX[code], "SEE GRID", 458)
        note = (
            "WALL FILLS AND OPENINGS - SEE D510"
            if arch
            else "BLACK LINE - MEASURED ROOM LIMIT   /   CIRCLES - DETAIL OVER SHEET"
        )
        p.txt(620, 96, note, 8.4)
        if arch and job.name in OPTIONS:
            p.txt(620, 72, "ALTERNATE SET OUT   /   SELECT PER SI03", 9, bold=True)
    else:
        {"A601": register, "D510": details, "SI03": change}[code](p, job)


def scan(p, job, code):
    # Flatten the field copy before insertion so no clean text or vectors survive.
    data = io.BytesIO()
    q = Plot(data)
    plot_sheet(q, job, code)
    q.showPage()
    q.save()
    with pdfium.PdfDocument(data.getvalue()) as doc:
        img = doc[0].render(scale=1.7, grayscale=True).to_numpy().squeeze().copy()
    h, w = img.shape
    rng = np.random.default_rng(sum(map(ord, job.name)))
    haze = cv2.resize(rng.normal(0, 1, (9, 14)), (w, h), interpolation=cv2.INTER_CUBIC)
    pixels = 242 + 5 * haze - (255 - img) * np.clip(0.8 + 0.13 * haze, 0.51, 1)
    pixels += rng.normal(0, 3, img.shape)
    fold = round(w * 0.43)
    pixels[:, fold : fold + 12] *= np.linspace(0.8, 1, 12)
    pixels = cv2.warpAffine(
        pixels,
        cv2.getRotationMatrix2D((w / 2, h / 2), 0.76, 0.985),
        (w, h),
        borderValue=42,
    )
    jpeg = io.BytesIO()
    Image.fromarray(np.clip(pixels, 0, 255).astype("uint8")).save(
        jpeg, format="JPEG", quality=71
    )
    p.setPageSize(SIZE)
    p.drawImage(ImageReader(jpeg), 0, 0, *SIZE)


def draw(job, path, alternate=None):
    p = Plot(str(path))
    p.setTitle(job.name + " / design development")
    p.setAuthor(
        "PlanSetBench / Swiss Dwellings v3 adaptation"
        if job.name in SOURCES
        else "PlanSetBench / original study"
    )
    pages = [(code, job) for code in INDEX]
    if alternate:
        pages.append(("A101", alternate))
    rng = Random(job.name)
    rng.shuffle(pages)
    damaged = rng.choice(("A601", "D510"))
    # Either the clean or the flattened A101 can govern, independent of page order.
    field_copy = job if job.name in FIELD_COPY else alternate
    for code, design in pages:
        flatten = code == damaged or (code == "A101" and design is field_copy)
        (scan if flatten else plot_sheet)(p, design, code)
        p.showPage()
    p.save()
