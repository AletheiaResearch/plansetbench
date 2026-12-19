"""Build the original Bay 02 issue. No external PDF, CAD, fonts or scans."""

import hashlib
import io
import json
from pathlib import Path

import cv2
import numpy as np
import pypdfium2 as pdfium
from bays import CORE, HALL, RUN, mm, takeoff, units
from fold import write_gold
from issue import assemblies, cover, details, finishes, revision
from PIL import Image
from plot import SIZE, Plot
from reportlab.lib.utils import ImageReader
from wing import EIGHTH, INDEX, frame, notes, overall, plan_sheet

ROOT = Path(__file__).resolve().parents[1]


def background(level):
    data = io.BytesIO()
    p = Plot(data)
    overall(p, level)
    p.showPage()
    p.save()
    with pdfium.PdfDocument(data.getvalue()) as doc:
        return (
            doc[0]
            .render(scale=2, grayscale=True, crop=(72, 200, 384, 900))
            .to_pil()
            .copy()
        )


def mechanical(p):
    frame(p, "M205")
    # Half-tone consultant underlay: a mosaic of independent image objects.
    base = background(5).point(lambda v: 107 + v * 0.58)
    w, h = base.width // 8, base.height // 6
    for j in range(6):
        for i in range(8):
            tile = base.crop((i * w, j * h, (i + 1) * w, (j + 1) * h))
            p.drawImage(
                ImageReader(tile), 72 + i * w / 2, 200 + (5 - j) * h / 2, w / 2, h / 2
            )
    p.l(311, 731, 2373, 731, 1.38)
    p.dash(311, 737, 2373, 737, (9, 3), 1, 0)
    for u in units(5):
        x, y = u.point(8, 56)
        a, b = 372 + 0.75 * x, 705 + 0.75 * y
        p.l(a, 731, a, b, 1.32)
        p.l(a, b, a + u.hand * 36, b, 1.32)
        p.round(a, 731, 2, 1, 0)
        p.round(a, b, 4, 1, 1)
        p.l(a - 3, b - 3, a + 3, b + 3, 0.88)
        p.l(a - 3, b + 3, a + 3, b - 3, 0.88)
        p.poly(
            [
                (a, b),
                (a + u.hand * 31, b + 59 * u.side),
                (a + u.hand * 54, b + 59 * u.side),
            ],
            0.73,
        )
        p.tag(a + u.hand * 60, b + 59 * u.side, "R" + str(u.bay + 1), 9)
        p.poly(
            [
                (a - 3, b - 6 * u.side),
                (a + 3, b - 6 * u.side),
                (a - 3, b - 15 * u.side),
                (a + 3, b - 15 * u.side),
                (a - 3, b - 6 * u.side),
            ],
            0.8,
        )
    p.caption(242, 137, 1, "PIPING LAYOUT   /   GUEST RISERS", EIGHTH, 739)
    notes(
        p,
        2097,
        1981,
        "PIPING PLAN NOTES",
        [
            "FIELD VERIFY ALL BRANCH TIE-IN LOCATIONS.",
            "PROVIDE ACCESSIBLE SHUTOFF AT EACH RISER.",
            "INSULATE DOMESTIC LINES AND PROTECT AGAINST CONDENSATION.",
            "COORDINATE WITH STRUCTURAL BEFORE CORING.",
            "OFFSET BELOW BEAMS AS REQUIRED. MATCH GUEST UNIT HAND.",
        ],
    )
    p.table(
        2097,
        1779,
        [89, 116, 118, 91],
        [
            ("SERVICE", "MAIN", "BRANCH", "VALVE"),
            ("COLD", "2 IN.", "3/4 IN.", "BV-1"),
            ("HOT", "1 1/2 IN.", "3/4 IN.", "BV-1"),
            ("RETURN", "1 IN.", "1/2 IN.", "BV-2"),
        ],
        19,
        7,
    )
    for i in range(4):
        x = 344 + i * 338
        p.l(x, 1450, x, 1910, 1.6)
        p.dash(x + 26, 1450, x + 26, 1910, (7, 3), 1, 0)
        for j in range(5):
            y = 1492 + j * 93
            p.l(x - 78, y, x + 197, y, 0.6)
            p.l(x, y + 22, x + 119, y + 22, 1.2)
            p.l(x + 26, y + 16, x + 119, y + 16, 0.8)
            p.round(x + 85, y + 22, 4, 0.85, 1)
            p.txt(x - 71, y + 5, "LEVEL 0" + str(j + 1), 7)
            p.txt(x + 97, y + 33, '3/4" CW', 6)
        p.caption(
            x - 46, 1407, i + 2, "STACK R" + str(i + 1) + "   /   TYP.", "NTS", 237
        )


def record_print(p):
    data = io.BytesIO()
    drawing = Plot(data)
    drawing.box(61, 54, 2895, 2021, 1.2)
    drawing.box(2745, 54, 211, 2021, 1.5)
    drawing.txt(2775, 127, "EX4", 46)
    drawing.txt(2780, 229, "RECORD PLAN", 13)
    drawing.txt(2780, 257, "LEVEL 04", 10)
    drawing.txt(2863, 915, "EAST WING     /     FIELD SURVEY", 14, angle=90)
    for v in (199, 289, 343, 467, 799, 1410, 1490, 1674, 1865):
        drawing.l(2745, v, 2956, v, 1)
    drawing.drawImage(ImageReader(background(4)), 211, 453, 1610, 667)
    drawing.caption(205, 387, 1, "FOURTH FLOOR   /   EXISTING", "NTS", 547)
    drawing.showPage()
    drawing.save()
    with pdfium.PdfDocument(data.getvalue()) as doc:
        pixel = doc[0].render(grayscale=True).to_numpy().squeeze().copy()
    # Uneven exposure, lost ink, skew and dark film outside the paper edge.
    rng = np.random.default_rng(24)
    y, x = np.indices(pixel.shape, dtype=np.float32)
    edge = np.minimum.reduce((x, y, SIZE[0] - x, SIZE[1] - y))
    haze = cv2.resize(rng.normal(0, 1, (13, 20)), SIZE, interpolation=cv2.INTER_CUBIC)
    gray = 241 + 4 * haze - 91 * np.exp(-edge / 29)
    gray -= (
        (255 - pixel)
        * np.clip(0.62 + 0.24 * haze, 0.26, 0.95)
        * rng.uniform(0.55, 1.3, pixel.shape)
    )
    gray = cv2.warpAffine(
        gray, cv2.getRotationMatrix2D((1512, 1080), -0.91, 0.953), SIZE, borderValue=8
    )
    gray += rng.normal(0, 5, pixel.shape)
    image = Image.fromarray(np.clip(gray, 0, 255).astype("uint8"))
    jpeg = io.BytesIO()
    image.save(jpeg, format="JPEG", quality=72)
    p.drawImage(ImageReader(jpeg), 0, 0, *SIZE)


def plot_packet():
    data = io.BytesIO()
    p = Plot(data)
    sheets = {
        "G001": cover,
        "A204": lambda p: plan_sheet(p, 4),
        "A405": details,
        "A305": lambda p: plan_sheet(p, 5, True),
        "A611": assemblies,
        "M205": mechanical,
        "A205": lambda p: plan_sheet(p, 5),
        "A701": finishes,
        "SK09": revision,
        "EX4": record_print,
    }
    for code in INDEX:
        rotated = code == "A205"
        p.setPageRotation(90 if rotated else 0)
        with p.view(SIZE[1] if rotated else 0, 0, angle=90 if rotated else 0):
            sheets[code](p)
        p.showPage()
    p.save()
    return data.getvalue()


def build():
    pdf = ROOT / "examples/bay-02/packet.pdf"
    gold = ROOT / "verifier/bay-02"
    packet = plot_packet()
    pdf.parent.mkdir(parents=True, exist_ok=True)
    pdf.write_bytes(packet)
    write_gold(gold, [takeoff()])
    masks = [
        ("service core", [mm(CORE[0]), -9100, mm(CORE[1]), 11000]),
        ("west stair", [-4700, -500, 0, 6500]),
        ("east stair", [mm(RUN), -500, 71000, 6500]),
        ("circulation", [0, 0, mm(RUN), mm(HALL)]),
    ]
    spec = {
        "source": "../../examples/bay-02/packet.pdf",
        "sha256": hashlib.sha256(packet).hexdigest(),
        "rights": "original-synthetic",
        "views": [
            {"page": list(INDEX).index(code) + 1, "label": label, "box": box}
            for code, label, box in [
                ("A205", "guest floor 05", [0.06, 0.43, 0.86, 0.89]),
                ("A405", "bath details", [0.04, 0.64, 0.69, 0.97]),
                ("A611", "walls and openings", [0.05, 0.04, 0.9, 0.96]),
                ("A701", "base finishes", [0.46, 0.07, 0.85, 0.48]),
                ("SK09", "revision", [0.06, 0.18, 0.53, 0.39]),
            ]
        ],
        "unscored": [
            {"level": "05", "bounds_mm": bounds, "reason": reason}
            for reason, bounds in masks
        ],
    }
    (gold / "packet.json").write_text(json.dumps(spec, indent=2) + "\n")


if __name__ == "__main__":
    build()
