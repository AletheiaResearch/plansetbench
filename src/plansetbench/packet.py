"""Evaluator-only PDF intake. A view is evidence for a label, never a solver crop."""

import hashlib
import io
import json
from dataclasses import dataclass, field
from pathlib import Path

from .challenge import Building
from .scoring import _fields, _numbers, _read, _unique_object


def _outside_git(path):
    if any((p / ".git").exists() for p in path.resolve().parents):
        raise ValueError("keep private packets outside Git worktrees")


def _pdf_pages(data):
    try:
        from pypdf import PdfReader
        from pypdf.errors import PdfReadError
    except ImportError as exc:
        raise ImportError("PDF intake requires plansetbench[packet]") from exc

    try:
        pdf = PdfReader(io.BytesIO(data))
        if pdf.is_encrypted:
            raise ValueError("encrypted packets are unsupported")
        if pdf.attachments or "/AF" in pdf.root_object:
            raise ValueError("packet contains attachments")
        for page in pdf.pages:
            if "/AF" in page or any(
                a.get_object().get("/Subtype") == "/FileAttachment"
                for a in page.annotations or []
            ):
                raise ValueError("packet contains attachments")
        return len(pdf.pages)
    except PdfReadError as exc:
        raise ValueError("invalid PDF packet") from exc


def _outside(a, b, bounds):
    """Subtract the open rectangle from a wall. Keep shared boundary axes."""
    start, end = 0, 1
    for i in range(2):
        delta = b[i] - a[i]
        lo, hi = bounds[i], bounds[i + 2]
        if not delta:
            if not lo < a[i] < hi:
                return [(a, b)]
            continue
        first, last = sorted(((lo - a[i]) / delta, (hi - a[i]) / delta))
        start, end = max(start, first), min(end, last)
    if start >= end:
        return [(a, b)]

    def at(t):
        return tuple(x + t * (y - x) for x, y in zip(a, b))

    pieces = []
    if start > 0:
        pieces.append((a, at(start)))
    if end < 1:
        pieces.append((at(end), b))
    return pieces


@dataclass
class Packet:
    data: bytes = field(repr=False)
    digest: str
    instruction: str
    private: bool
    masks: list

    def stage(self, out: Path):
        if self.private:
            _outside_git(out)
        out.mkdir(mode=0o700, parents=True)
        (out / "packet.pdf").write_bytes(self.data)
        (out / "instruction.md").write_text(self.instruction, encoding="utf-8")

    def scored(self, plan: Building):
        walls, openings = plan.walls, plan.openings
        rooms, rows = plan.rooms.copy(), plan.rows.copy()
        for level, bounds in self.masks:
            exterior = []
            for floor, width, a, b in walls:
                if floor == level:
                    exterior.extend(
                        (floor, width, c, d) for c, d in _outside(a, b, bounds)
                    )
                else:
                    exterior.append((floor, width, a, b))
            walls = exterior
            openings = [
                o for o in openings if o[0] != level or _outside(o[2], o[3], bounds)
            ]
            left, bottom, right, top = bounds
            for key, ring in list(rooms.items()):
                if key[0] == level and all(
                    left <= x <= right and bottom <= y <= top for x, y in ring
                ):
                    del rooms[key]
                    rows.pop(key, None)
        return Building(walls, openings, rooms, rows)


def read_packet(directory: Path, levels: set[str]) -> Packet:
    spec = json.loads(
        _read(directory / "packet.json"), object_pairs_hook=_unique_object
    )
    _fields(spec, "source", "sha256", "rights", "views", "unscored")
    if spec["rights"] not in ("cleared-local", "original-synthetic"):
        raise ValueError("confirm rights for local use before intake")
    private = spec["rights"] == "cleared-local"
    if not isinstance(spec["source"], str) or not spec["source"].lower().endswith(
        ".pdf"
    ):
        raise ValueError("expected a local PDF path")
    path = (directory / spec["source"]).resolve()
    if private:
        _outside_git(directory / "packet.json")
        _outside_git(path)
    if not path.is_file():
        raise ValueError("missing original PDF")
    data = path.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != spec["sha256"]:
        raise ValueError("PDF checksum mismatch")
    pages = _pdf_pages(data)
    if not spec["views"] or not all(
        isinstance(spec[k], list) for k in ("views", "unscored")
    ):
        raise ValueError("expected verifier views and an explicit unscored list")
    for view in spec["views"]:
        _fields(view, "page", "box", "label")
        page, box, label = view["page"], view["box"], view["label"]
        if type(page) is not int or not 1 <= page <= pages:
            raise ValueError("view page outside packet")
        if (
            not isinstance(box, list)
            or len(box) != 4
            or not all(type(v) in (int, float) and 0 <= v <= 1 for v in box)
            or box[0] >= box[2]
            or box[1] >= box[3]
        ):
            raise ValueError("expected positive normalized view box")
        if not isinstance(label, str) or not label.strip():
            raise ValueError("missing verifier view label")
    masks = []
    for zone in spec["unscored"]:
        _fields(zone, "level", "bounds_mm", "reason")
        bounds = _numbers(zone["bounds_mm"], 4)
        level, reason = zone["level"], zone["reason"]
        if (
            not isinstance(level, str)
            or level not in levels
            or bounds[0] >= bounds[2]
            or bounds[1] >= bounds[3]
            or not isinstance(reason, str)
            or not reason.strip()
        ):
            raise ValueError("invalid unscored area")
        masks.append((level, bounds))
    instruction = _read(directory / "instruction.md")
    if not instruction.strip():
        raise ValueError("missing solver instructions")
    return Packet(data, digest, instruction, private, masks)
