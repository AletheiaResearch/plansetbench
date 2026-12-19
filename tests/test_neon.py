"""Offline host contract. No provider, network, Docker or reference answers."""

import asyncio
import base64
import json
import shutil
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from pathlib import Path

import pytest

pytest.importorskip("harbor")
import pypdfium2 as pdfium
from harbor.models.agent.context import AgentContext
from PIL import Image

from plansetbench import allowance, neon, sheets


def response(text, finish="STOP"):
    return {
        "usageMetadata": {
            "promptTokenCount": 120,
            "thoughtsTokenCount": 11,
            "candidatesTokenCount": 50,
        },
        "candidates": [
            {
                "finishReason": finish,
                "content": {
                    "parts": [
                        {"text": "hidden", "thought": True},
                        {"text": text},
                    ]
                },
            }
        ],
    }


@pytest.fixture
def task(tmp_path, monkeypatch):
    root = tmp_path / "drawing"
    env = root / "environment"
    env.mkdir(parents=True)
    (root / "instruction.md").write_text("Draw this.\n")
    (root / "task.toml").write_text(
        'task.name="aletheia/plansetbench-drawing"\nverifier.environment_mode="separate"'
    )
    Image.new("RGB", (83, 21), "blue").save(env / "sheet.png")
    path = tmp_path / "allowance.db"
    allowance.create(path, [root], [neon.Neon.name()], 2)
    monkeypatch.setenv("PSB_ALLOWANCE", str(path))
    monkeypatch.setenv("VERTEX_API_KEY", "offline-fixture")
    return root


def test_harbor_transfer_verbatim_and_single_use(task, monkeypatch):
    class Container:
        def __init__(self):
            self.outputs = {}

        async def download_dir(self, source, target):
            assert source == "/app"
            shutil.copytree(task / "environment", target, dirs_exist_ok=True)

        async def upload_file(self, source, dest):
            self.outputs[dest] = source.read_bytes()

    cad, csv = '{ "bad": true, "bad": 2 }', '001,"A,B"\r\n'

    async def fixture(body):
        assert "offline-fixture" not in json.dumps(body)
        parts = body["contents"][0]["parts"]
        assert [p.get("text") for p in parts] == [
            "Draw this.",
            "sheet.png",
            None,
            neon.FORMAT,
        ]
        data = base64.b64decode(parts[2]["inlineData"]["data"])
        assert Image.open(BytesIO(data)).size == (83, 21)
        return response(cad + neon.SEPARATOR + csv)

    monkeypatch.setattr(neon, "generate", fixture)
    ctx, env = AgentContext(), Container()
    agent = neon.Neon(logs_dir=task)
    asyncio.run(agent.setup(env))
    with pytest.raises(RuntimeError, match="Unapproved"):
        asyncio.run(agent.run("Draw differently", env, ctx))
    asyncio.run(agent.run("Draw this.", env, ctx))
    with pytest.raises(RuntimeError, match="Unapproved"):
        asyncio.run(agent.run("Draw this.", env, ctx))
    assert env.outputs == {
        "/logs/artifacts/cad.json": cad.encode(),
        "/logs/artifacts/rooms.csv": csv.encode(),
    }
    assert ctx.n_output_tokens == 61
    assert ctx.metadata["input_sha256"] == allowance.trial_hash(task)


def test_concurrent_calls_never_exceed_allowance(task):
    with ThreadPoolExecutor(8) as pool:
        jobs = [pool.submit(allowance.claim_extra_call) for _ in range(10)]
    assert sum(job.exception() is None for job in jobs) == 2
    assert all(
        isinstance(job.exception(), RuntimeError) for job in jobs if job.exception()
    )


def test_no_credential_or_replay(task, monkeypatch):
    monkeypatch.delenv("VERTEX_API_KEY")
    with pytest.raises(RuntimeError, match="VERTEX_API_KEY"):
        asyncio.run(neon.Neon(logs_dir=task).setup(None))
    (task / "solution").mkdir()
    with pytest.raises(ValueError, match="replay"):
        allowance.trial_hash(task)
    with pytest.raises(ValueError, match="assigned"):
        sheets.fingerprint("", [task / "instruction.md"])


@pytest.mark.parametrize(
    "text,reason",
    [
        ("{}", "STOP"),
        ("a\n---rooms.csv---\nb\n---rooms.csv---\nc", "STOP"),
        ("{}\n---rooms.csv---\nhead", "MAX_TOKENS"),
        ("{}\n---rooms.csv---\nhead", "SAFETY"),
    ],
)
def test_truncation_and_invalid_envelopes_submit_nothing(text, reason):
    ctx = AgentContext(metadata={}, model_usage={})
    assert neon.answer(response(text, reason), ctx) == {}
    assert ctx.metadata["finish"] == reason


def test_only_the_assigned_pdf_and_corresponding_separated_pages(monkeypatch):
    monkeypatch.setattr(sheets, "EDGE", 400)
    path = Path(__file__).parents[1] / "tasks/fold-01/vector/set.pdf"
    rendered = sheets.render([path])
    assert len(rendered) == 4
    for i, sheet in enumerate(rendered):
        assert sheet.name == f"set.pdf p{i + 1}"
        with pdfium.PdfDocument(sheet.pdf) as single:
            assert len(single) == 1
            page = single[0]
            assert (
                page.render(scale=0.25).to_pil().tobytes()
                == Image.open(BytesIO(sheet.png)).tobytes()
            )
