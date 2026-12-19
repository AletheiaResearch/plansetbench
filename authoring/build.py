"""Render the six Fold 01 presentations locally; fail on any CAD read-back drift."""

import argparse
import csv
import hashlib
import io
import json
import random
import subprocess
from collections import Counter
from math import degrees
from pathlib import Path

import cv2
import ezdxf
import numpy as np
import pypdfium2 as pdfium
from fold import floor, write_gold
from PIL import Image
from pypdf import PdfReader
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas
from sheets import PENS, SIZE, details, plan_sheet, schedule

from plansetbench.export import PRESENTATIONS

ROOT = Path(__file__).resolve().parents[1]
TASK = ROOT / "tasks/fold-01"
GOLD = ROOT / "verifier/fold-01"
LINEWEIGHTS = (50, 25, 18, 15, 30, 13)


def vector_pdf(sheets):
    data = io.BytesIO()
    pdf = Canvas(data, pagesize=SIZE, invariant=True)
    for sheet in sheets:
        for kind, pen, x, y, *args in sheet.ink:
            color, width, _ = PENS[pen]
            pdf.setStrokeColor(HexColor(color))
            pdf.setLineWidth(width)
            if kind == "TEXT":
                size, angle, value = args
                pdf.saveState()
                pdf.setFillColor(HexColor(color))
                pdf.translate(x, y)
                pdf.rotate(angle)
                pdf.setFont("Helvetica-Bold" if pen == 0 else "Helvetica", size)
                pdf.drawString(0, 0, value)
                pdf.restoreState()
            elif kind == "LINE":
                pdf.line(x, y, *args)
            elif kind == "CIRCLE":
                pdf.circle(x, y, args[0])
            else:
                r, start, end = args
                pdf.arc(x - r, y - r, x + r, y + r, start, end - start)
        pdf.showPage()
    pdf.save()
    return data.getvalue()


def cad(sheet, dxf, dwg):
    ezdxf.options.write_fixed_meta_data_for_testing = True
    doc = ezdxf.new("R2000")
    doc.header["$DIMSTYLE"] = "Standard"
    doc.set_modelspace_vport(1120, (800, 550))
    m = doc.modelspace()
    ink = sheet.ink.copy()
    random.Random(sheet.code).shuffle(ink)
    for kind, pen, x, y, *args in ink:
        attr = {"color": PENS[pen][2], "lineweight": LINEWEIGHTS[pen]}
        if kind == "TEXT":
            size, angle, value = args
            m.add_text(
                value, height=size * 0.72, rotation=angle, dxfattribs=attr
            ).set_placement((x, y))
        elif kind == "LINE":
            m.add_line((x, y), args, dxfattribs=attr)
        elif kind == "CIRCLE":
            m.add_circle((x, y), args[0], dxfattribs=attr)
        else:
            m.add_arc((x, y), *args, dxfattribs=attr)
    doc.saveas(dxf)
    subprocess.run(["dxf2dwg", "-y", "--as", "r2000", "-o", dwg, dxf], check=True)


def entity(kind, *values):
    return (kind, *(round(v, 4) if isinstance(v, float) else v for v in values))


def check_cad(sheet, dxf, dwg):
    expected = Counter()
    for kind, pen, x, y, *args in sheet.ink:
        if kind == "TEXT":
            args[0] *= 0.72
        expected[PENS[pen][2], LINEWEIGHTS[pen], entity(kind, x, y, *args)] += 1
    doc = ezdxf.readfile(dxf)
    assert {layer.dxf.name for layer in doc.layers} == {"0", "Defpoints"}
    assert not doc.audit().has_errors
    read = Counter()
    for item in doc.modelspace():
        k, e = item.dxftype(), item.dxf
        assert e.layer == "0" and not item.xdata and not e.invisible
        if k == "LINE":
            obj = entity(k, *e.start.vec2, *e.end.vec2)
        elif k == "TEXT":
            obj = entity(k, *e.insert.vec2, e.height, e.rotation, e.text)
        else:
            angles = [e.start_angle, e.end_angle] if k == "ARC" else []
            obj = entity(k, *e.center.vec2, e.radius, *angles)
        read[e.color, e.lineweight, obj] += 1
    assert read == expected, (read - expected).most_common(1)

    assert dwg.read_bytes().startswith(b"AC1015")
    raw = subprocess.check_output(["dwgread", "-O", "JSON", dwg])
    decoded = json.loads(raw)["OBJECTS"]
    layers = {e["handle"][-1]: e["name"] for e in decoded if e.get("object") == "LAYER"}
    assert set(layers.values()) == {"0", "Defpoints"}
    read = Counter()
    for e in decoded:
        k = e.get("entity")
        if k in (None, "BLOCK", "ENDBLK"):
            continue
        assert (
            layers[e["layer"][-1]] == "0"
            and not e.get("invisible")
            and not e.get("eed")
        )
        if k == "LINE":
            obj = entity(k, *e["start"][:2], *e["end"][:2])
        elif k == "TEXT":
            obj = entity(
                k,
                *e["ins_pt"],
                e["height"],
                degrees(e.get("rotation", 0)),
                e["text_value"],
            )
        else:
            angles = (
                [degrees(e["start_angle"]), degrees(e["end_angle"])]
                if k == "ARC"
                else []
            )
            obj = entity(k, *e["center"][:2], e["radius"], *angles)
        weight = ezdxf.lldxf.const.VALID_DXF_LINEWEIGHTS[e["linewt"]]
        read[e["color"], weight, obj] += 1
    assert read == expected, (
        (read - expected).most_common(2),
        (expected - read).most_common(2),
    )
    for token in (
        b"zone-",
        b"rooms.csv",
        b"cad.json",
        b"verifier/",
        b"area_m2",
        b"/home/",
    ):
        assert token not in raw and token not in dxf.read_bytes()
    print(sheet.code, "DXF + DWG", Counter(p[0] for p in sheet.ink))


def damaged(image, page, warp):
    """Skewed copier pass or a keystoned, curled and creased field capture."""
    rng = np.random.default_rng(811 + page + 50 * warp)
    gray = np.array(image.convert("L"))
    h, w = gray.shape
    y, x = np.indices(gray.shape, dtype=np.float32)
    if warp:
        corners = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
        target = corners + np.float32([[130, 30], [-50, 123], [-157, -28], [42, -97]])
        target += rng.uniform(-20, 20, (4, 2)).astype(np.float32)
        gray = cv2.warpPerspective(
            gray, cv2.getPerspectiveTransform(corners, target), (w, h), borderValue=88
        )
        u = x + 12 * np.sin(y / 290 + page) + 5 * np.sin(x / 198)
        v = y + 17 * np.sin(x / 430 + page) + 6 * np.sin((x + y) / 240)
        gray = cv2.remap(gray, u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        fold = x - w * (0.39 + 0.04 * page) + y * 0.035
        shade = (
            0.92 - 0.23 * np.exp(-abs(fold) / 26) + 0.12 * np.exp(-abs(fold - 7) / 5)
        )
        shade -= 0.19 * ((x / w - 0.38) ** 2 + (y / h - 0.4) ** 2)
    else:
        rotation = cv2.getRotationMatrix2D((w / 2, h / 2), (-1) ** page * 0.75, 0.975)
        gray = cv2.warpAffine(gray, rotation, (w, h), borderValue=248)
        shade = 0.97 - 0.17 * np.exp(-x / 38) - 0.08 * np.exp(-abs(x - w * 0.7) / 3)
    paper = cv2.GaussianBlur(gray, (5, 5), 1.2 if warp else 0.8) * shade
    paper += rng.normal(0, 6 if warp else 4, gray.shape)
    for _ in range(650):
        cv2.circle(paper, (int(rng.integers(w)), int(rng.integers(h))), 1, 95, -1)
    return Image.fromarray(np.clip(paper, 0, 255).astype(np.uint8))


def copier_image(image, page):
    data = io.BytesIO()
    damaged(image, page, False).save(data, format="JPEG", quality=76)
    data.seek(0)
    return data


def build(verify):
    levels = ("01", "02")
    plans = [floor(level, issued=True) for level in levels]
    sheets = [plan_sheet(floor(level, issued=False)) for level in levels] + [
        details(),
        schedule(),
    ]
    if not verify:
        write_gold(GOLD, plans)
        for name in PRESENTATIONS:
            (TASK / name).mkdir(exist_ok=True, parents=True)
    assert json.loads((GOLD / "cad.json").read_text()) == {
        "units": "mm",
        "floors": [p[0] for p in plans],
    }
    with (GOLD / "rooms.csv").open(newline="") as source:
        assert list(csv.reader(source))[1:] == [row for p in plans for row in p[1]]
    vector = TASK / "vector/set.pdf"
    scan = TASK / "scan/set.pdf"
    if not verify:
        vector.write_bytes(vector_pdf(sheets))
        copier = Canvas(str(scan), pagesize=SIZE, invariant=True)
    assert vector.read_bytes() == vector_pdf(sheets)
    pdf = pdfium.PdfDocument(vector)
    native = PdfReader(vector)
    for i, sheet in enumerate(sheets):
        code = sheet.code
        dxf, dwg = TASK / f"dxf/{code}.dxf", TASK / f"dwg/{code}.dwg"
        if not verify:
            cad(sheet, dxf, dwg)
        check_cad(sheet, dxf, dwg)
        page = native.pages[i]
        assert not page.images and code in page.extract_text()
        assert sum(op == b"l" for _, op in page.get_contents().operations) == sum(
            e[0] == "LINE" for e in sheet.ink
        )
        image = pdf[i].render(scale=1.5).to_pil().convert("RGB")
        png, jpg = TASK / f"raster/{code}.png", TASK / f"warped/{code}.jpg"
        if not verify:
            image.save(png)
            damaged(image, i, True).save(jpg, quality=60)
            copier.drawImage(ImageReader(copier_image(image, i)), 0, 0, *SIZE)
            copier.showPage()
        assert Image.open(png).tobytes() == image.tobytes()
        assert not Image.open(png).info and not Image.open(jpg).getexif()
        expected = io.BytesIO()
        damaged(image, i, True).save(expected, format="JPEG", quality=60)
        assert jpg.read_bytes() == expected.getvalue()
    if not verify:
        copier.save()
    scanned = PdfReader(scan)
    for doc in (native, scanned):
        assert len(doc.pages) == len(sheets) and not doc.attachments
        assert not any(p.get("/Annots") for p in doc.pages)
    for i, page in enumerate(scanned.pages):
        assert not page.extract_text() and len(page.images) == 1
        original = pdf[i].render(scale=1.5).to_pil().convert("RGB")
        assert (
            page.images[0].image.tobytes()
            == Image.open(copier_image(original, i)).tobytes()
        )
    manifest = {}
    for name, ext in PRESENTATIONS.items():
        names = ["set.pdf"] if ext == "pdf" else [f"{s.code}.{ext}" for s in sheets]
        assert {p.name for p in (TASK / name).iterdir()} == set(names)
        manifest[name] = {
            f: hashlib.sha256((TASK / name / f).read_bytes()).hexdigest() for f in names
        }
    inventory = TASK / "inputs.json"
    if not verify:
        inventory.write_text(json.dumps(manifest, indent=2) + "\n")
    assert manifest == json.loads(inventory.read_text())
    print(
        "Four vector sheets, four image-only scans, four PNGs and four warped JPEGs verified"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--verify",
        action="store_true",
        help="audit existing files without overwriting them",
    )
    build(parser.parse_args().verify)
