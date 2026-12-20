import csv
from pathlib import Path

from pypdf import PdfReader

from plansetbench.scoring import load_gold, score

ROOT = Path(__file__).resolve().parents[1] / "lodging"


def test_sources_and_geometry_match_the_issued_scope():
    with (ROOT / "sources/pdf-masters.csv").open() as f:
        pdfs = {r["task_id"] for r in csv.DictReader(f)}
    with (ROOT / "sources/scan-masters.csv").open() as f:
        scans = {r["project_id"] for r in csv.DictReader(f)}
    with (ROOT / "inventory.csv").open() as f:
        inventory = {r["task_id"]: r for r in csv.DictReader(f)}
    assert len(pdfs) == 10 and len(scans) == 3
    assert inventory.keys() == pdfs | scans
    for project, row in inventory.items():
        task = ROOT / "tasks" / project
        ref = ROOT / "verifier" / project
        gold = load_gold(ref)
        assert gold.archival == (project in scans)
        sheets = 1 if gold.archival else len(PdfReader(task / "issue.pdf").pages)
        assert sheets == int(row["sheets"])
        assert len({level for level, _ in gold.rooms}) == int(row["levels"])
        for key in ("walls", "openings", "rooms"):
            assert len(getattr(gold, key)) == int(row[key])
        if not gold.archival:
            assert {width for _, width, _, _ in gold.walls} == {120}
        result = score(gold, ref)
        assert result["score"] == 1
        assert set(result["by_tolerance"]) == (
            {"90mm", "200mm"} if gold.archival else {"35mm", "120mm"}
        )
