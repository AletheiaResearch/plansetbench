"""Paper-space geometry for the Bay set. Dimensions in points unless scaled by a view."""

import itertools
from contextlib import contextmanager
from math import cos, pi, sin

from reportlab.pdfgen.canvas import Canvas

SIZE = (3024, 2160)  # ARCH E1, 42 x 30 in

# Original single-line lettering. Each pair is one pen position on a 6 x 9 grid.
# Separate strokes reproduce plotted CAD text without a hidden text layer.
LETTERS = {
    "A": "003960 1353",
    "B": "00095968665504 055564615000",
    "C": "6859190801105061",
    "D": "000939586761502000",
    "E": "69090060 0454",
    "F": "000969 0454",
    "G": "68591908011050616434",
    "H": "0009 0464 6960",
    "I": "1959 3930 1050",
    "J": "296961502001",
    "K": "0009 0269 2460",
    "L": "090060",
    "M": "0009346960",
    "N": "00096069",
    "O": "105061685919080110",
    "P": "00095968655404",
    "Q": "105061685919080110 3260",
    "R": "00095968655404 3460",
    "S": "685919080615546361501001",
    "T": "0969 3930",
    "U": "090110506169",
    "V": "093069",
    "W": "0910345069",
    "X": "0960 0069",
    "Y": "093469 3430",
    "Z": "09690060",
    "0": "105061685919080110 0168",
    "1": "173930 1050",
    "2": "070819596866010060",
    "3": "096934546361501001",
    "4": "50590363",
    "5": "690905556461501001",
    "6": "685929070110506163541403",
    "7": "096920",
    "8": "1050616354140508195968655414030110",
    "9": "011040626859190806155566",
    ".": "2030",
    ",": "3120",
    "'": "3927",
    '"': "1917 4947",
    "-": "1454",
    "+": "0464 3137",
    "/": "0069",
    "(": "59272150",
    ")": "19474110",
    ":": "2726 2221",
    "=": "0666 0363",
    "#": "0464 0666 2900 6940",
    "&": "601608193938026051",
    "^": "063966",
    " ": "",
    "%": "0069 0819281708 5261504152",
    "@": "6367591908011050 5345252321334355",
}


def feet(inches):
    return f"{inches // 12}'-{inches % 12}\""


class Plot(Canvas):
    def __init__(self, path):
        super().__init__(path, pagesize=SIZE, invariant=True, pageCompression=1)
        self.setTitle("Lodging / Architectural issue set")
        self.setAuthor("PlanSetBench - original synthetic drawings")

    @contextmanager
    def view(self, x, y, sx=1, sy=None, angle=0):
        self.saveState()
        self.translate(x, y)
        self.rotate(angle)
        self.scale(sx, sx if sy is None else sy)
        yield
        self.restoreState()

    def pen(self, w, g=0):
        self.setLineWidth(w)
        self.setStrokeGray(g)

    def l(self, x, y, u, v, w=0.45, g=0):
        self.pen(w, g)
        self.line(x, y, u, v)

    def dash(self, x, y, u, v, pattern=(13, 3, 2, 3), w=0.42, g=0.25):
        self.setDash(pattern)
        self.l(x, y, u, v, w, g)
        self.setDash()

    def box(self, x, y, w, h, pen=0.5, fill=None, g=0):
        self.pen(pen, g)
        if fill is not None:
            self.setFillGray(fill)
        self.rect(x, y, w, h, stroke=bool(pen), fill=fill is not None)

    def round(self, x, y, r, pen=0.55, fill=None, g=0):
        self.pen(pen, g)
        if fill is not None:
            self.setFillGray(fill)
        self.circle(x, y, r, stroke=bool(pen), fill=fill is not None)

    def poly(self, pts, w=0.5, fill=None, g=0):
        p = self.beginPath()
        p.moveTo(*pts[0])
        for pt in pts[1:]:
            p.lineTo(*pt)
        self.pen(w, g)
        if fill is not None:
            self.setFillGray(fill)
            p.close()
        self.drawPath(p, stroke=1, fill=fill is not None)

    def txt(self, x, y, text, h=6, align="left", angle=0, bold=False, g=0, limit=None):
        text = str(text).upper()
        width = max(1, 8 * len(text) - 2)
        dx = min(h * 0.088, limit / width) if limit else h * 0.088
        with self.view(x, y, angle=angle):
            self.setLineCap(1)
            self.setLineJoin(1)
            self.pen(h * (0.135 if bold else 0.088), g)
            offset = {"left": 0, "mid": -0.5, "right": -1}[align] * width * dx
            for char in text:
                if char != " ":
                    p = self.beginPath()
                    for stroke in LETTERS[char].split():
                        for i in range(0, len(stroke), 2):
                            cmd = p.lineTo if i else p.moveTo
                            cmd(
                                offset + int(stroke[i]) * dx, int(stroke[i + 1]) * h / 9
                            )
                    self.drawPath(p)
                offset += 8 * dx

    def hatch(self, x, y, w, h, step=4, pen=0.34, g=0.22):
        for a in range(step, int(w + h), step):
            self.l(
                x + max(0, a - h),
                y + min(h, a),
                x + min(w, a),
                y + max(0, a - w),
                pen,
                g,
            )

    def tag(self, x, y, label, r=8, n=6):
        pts = [
            (x + r * cos(2 * pi * i / n), y + r * sin(2 * pi * i / n)) for i in range(n)
        ]
        self.poly(pts, 0.72, 1)
        self.txt(x, y - r * 0.29, label, r * 0.58, "mid", limit=r * 1.42)

    def section(self, x, y, a, b, angle=0):
        with self.view(x, y, angle=angle):
            self.poly([(-11, 5), (0, 22), (11, 5)], 0.8, 0)
            self.l(0, -12, 0, -39, 1.8)
        self.round(x, y, 12, 1, 1)
        self.l(x - 12, y, x + 12, y, 0.8)
        self.txt(x, y + 2, a, 6.8, "mid", bold=True)
        self.txt(x, y - 8, b, 5.25, "mid")

    def dim(self, x, y, stations, scale=0.75, angle=0, tails=12, h=6.2):
        with self.view(x, y, angle=angle):
            self.l(stations[0] * scale - 6, 0, stations[-1] * scale + 6, 0, 0.35)
            for s in stations:
                u = s * scale
                self.l(u, -tails, u, 5 if tails > 0 else -5, 0.33)
                self.l(u - 2.3, -2.3, u + 2.3, 2.3, 1.15)
            for a, b in itertools.pairwise(stations):
                self.txt(
                    (a + b) * scale / 2,
                    2.5,
                    feet(b - a),
                    h,
                    "mid",
                    limit=(b - a) * scale - 3,
                )

    def caption(self, x, y, num, title, scale, width):
        self.l(x, y, x + width, y, 1.2)
        self.l(x, y - 2, x + width, y - 2, 0.35)
        self.round(x, y, 14, 1.4, 1)
        self.txt(x, y - 5, num, 10, "mid", bold=True)
        self.txt(x + 21, y + 5, title, 11, bold=True, limit=width - 22)
        self.txt(x + 21, y - 12, "SCALE: " + scale, 6.4)

    def table(self, x, y, widths, rows, step=16, h=6, heavy=1):
        width = sum(widths)
        for j, row in enumerate(rows):
            v = y - (j + 1) * step
            self.l(x, v, x + width, v, 1 if j % heavy == 0 else 0.32)
            u = x
            for value, col in zip(row, widths, strict=True):
                self.txt(
                    u + 4, v + (step - h) / 2, value, h, bold=j == 0, limit=col - 8
                )
                u += col
        u = x
        for col in widths[:-1]:
            u += col
            self.l(u, y, u, v, 0.48)
        self.box(x, v, width, y - v, 1.2)
