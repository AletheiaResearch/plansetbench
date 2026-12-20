"""Render the assigned presentation, without looking up sibling formats."""

import hashlib
import json
import re
import shutil
import subprocess
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Lock

EDGE = 4096
_pdf_lock = Lock()  # PDFium is not thread-safe across concurrent Harbor trials.


@dataclass(frozen=True)
class Sheet:
    name: str
    png: bytes
    pdf: bytes | None = None


def fingerprint(instruction, files):
    if not files or any(
        not re.fullmatch(r"[a-zA-Z0-9_-]+\.(pdf|png|jpg|dwg|dxf)", p.name)
        or p.name == "packet.pdf"
        or p.is_symlink()
        or not p.is_file()
        for p in files
    ):
        raise ValueError("Expected only assigned drawing files")
    hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    data = json.dumps([instruction.strip(), hashes], sort_keys=True).encode()
    return hashlib.sha256(data).hexdigest()


def _png(image):
    from PIL import Image, ImageOps

    image = ImageOps.exif_transpose(image)
    image.thumbnail((EDGE, EDGE), Image.Resampling.LANCZOS)
    rgba = image.convert("RGBA")
    paper = Image.new("RGB", rgba.size, "white")
    paper.paste(rgba, mask=rgba.getchannel("A"))
    buf = BytesIO()
    paper.save(buf, "PNG", compress_level=2)
    return buf.getvalue()


def _pdf(path):
    import pypdfium2 as pdfium

    with _pdf_lock, pdfium.PdfDocument(path) as doc:
        sheets = []
        for i in range(len(doc)):
            page = doc[i]
            bitmap = page.render(scale=EDGE / max(page.get_size()))
            png = _png(bitmap.to_pil())
            bitmap.close()
            page.close()
            with pdfium.PdfDocument.new() as single:
                single.import_pages(doc, pages=[i])
                buf = BytesIO()
                single.save(buf)
            sheets.append(Sheet(f"{path.name} p{i + 1}", png, buf.getvalue()))
        return sheets


def _cad(path):
    import cairosvg
    import ezdxf
    from ezdxf.addons.drawing import Frontend, RenderContext, config, layout, svg

    with TemporaryDirectory() as work:
        if path.suffix == ".dwg":
            binary = shutil.which("dwg2dxf")
            if not binary:
                raise RuntimeError("DWG rendering requires GNU LibreDWG dwg2dxf")
            converted = Path(work) / "sheet.dxf"
            subprocess.run(
                [binary, "-o", converted, path.resolve()],
                check=True,
                timeout=60,
                cwd=work,
                env={},
                capture_output=True,
            )
            path = converted
        doc = ezdxf.readfile(path)
    backend = svg.SVGBackend()
    options = config.Configuration(
        background_policy=config.BackgroundPolicy.WHITE,
        image_policy=config.ImagePolicy.IGNORE,
    )
    Frontend(RenderContext(doc), backend, config=options).draw_layout(doc.modelspace())
    # Fit the model-space ink to a plot, preserving aspect and physical pen weights.
    page = layout.Page(
        0, 0, max_width=560, max_height=560, margins=layout.Margins.all(5)
    )
    drawing = backend.get_string(page)
    size = backend.player().bbox().size
    edge = "output_width" if size.x >= size.y else "output_height"
    return cairosvg.svg2png(bytestring=drawing.encode(), **{edge: EDGE})


def render(files):
    from PIL import Image

    result = []
    for path in sorted(files):
        if path.suffix == ".pdf":
            result.extend(_pdf(path))
        elif path.suffix in {".dwg", ".dxf"}:
            result.append(Sheet(path.name, _cad(path)))
        else:
            with Image.open(path, formats=("PNG", "JPEG")) as image:
                result.append(Sheet(path.name, _png(image)))
    if not result:
        raise ValueError("No pages rendered")
    return result
