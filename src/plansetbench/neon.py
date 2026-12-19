"""Trusted Harbor host adapter. The provider sees only the brief and sheet views."""

import asyncio
import base64
import hashlib
import os
import time
from pathlib import Path
from tempfile import TemporaryDirectory

import httpx
from harbor.agents.base import BaseAgent
from harbor.models.agent.context import ModelUsage

from .allowance import claim_trial
from .sheets import fingerprint, render

MODEL = "gemini-4-neon"
URL = f"https://aiplatform.googleapis.com/v1/publishers/google/models/{MODEL}:generateContent"
CONFIG = {"thinkingConfig": {"thinkingLevel": "HIGH"}, "maxOutputTokens": 32768}
SEPARATOR = "\n---rooms.csv---\n"
FORMAT = (
    "The runner saves your two files. Return the literal contents of cad.json, "
    "then a line containing only ---rooms.csv---, then the literal contents of rooms.csv. "
    "Use no Markdown fences, file labels or commentary."
)


def request(instruction, sheets, evidence):
    parts = [{"text": instruction}]
    for sheet in sheets:
        parts.append({"text": sheet.name})
        parts.append(
            {
                "inlineData": {
                    "mimeType": "image/png",
                    "data": base64.b64encode(sheet.png).decode("ascii"),
                }
            }
        )
    if evidence:
        parts.append({"text": evidence})
    parts.append({"text": FORMAT})
    return {"contents": [{"role": "user", "parts": parts}], "generationConfig": CONFIG}


async def generate(body):
    async with httpx.AsyncClient(
        trust_env=False, follow_redirects=False, timeout=1200
    ) as client:
        response = await client.post(
            URL,
            headers={"x-goog-api-key": os.environ["VERTEX_API_KEY"].strip()},
            json=body,
        )
    if response.status_code != 200:
        raise RuntimeError(f"Vertex generation failed (HTTP {response.status_code})")
    return response.json()


def answer(response, context):
    usage = response["usageMetadata"]
    inputs = usage["promptTokenCount"]
    thoughts = usage.get("thoughtsTokenCount", 0)
    outputs = usage.get("candidatesTokenCount", 0) + thoughts
    cached = usage.get("cachedContentTokenCount", 0)
    context.model_usage[MODEL] = ModelUsage(
        n_input_tokens=inputs, n_output_tokens=outputs, n_cache_tokens=cached
    )
    context.metadata.update(
        thoughts=thoughts,
        model_version=response.get("modelVersion"),
        vertex_list_usd=(3 * inputs + 15 * outputs) / 1_000_000,
    )
    candidates = response.get("candidates") or []
    if not candidates and not response.get("promptFeedback", {}).get("blockReason"):
        raise RuntimeError("Missing Vertex candidate")
    candidate = candidates[0] if candidates else {}
    finish = candidate.get("finishReason", "BLOCKED")
    context.metadata["finish"] = finish
    if finish != "STOP":
        return {}
    text = "".join(
        p["text"] for p in candidate["content"]["parts"] if not p.get("thought")
    )
    # Never repair coordinates, re-serialize JSON, strip Markdown or fill missing rows.
    if text.count(SEPARATOR) != 1:
        return {}
    cad, csv = (part.encode() for part in text.split(SEPARATOR))
    if not cad or not csv or max(len(cad), len(csv)) > 1024**2:
        return {}
    return {"cad.json": cad, "rooms.csv": csv}


class Neon(BaseAgent):
    track = "vision"

    @staticmethod
    def name():
        return "neon-high"

    def version(self):
        return "1.0.0"

    async def setup(self, environment):
        if not os.getenv("VERTEX_API_KEY", "").strip() or not os.getenv(
            "PSB_ALLOWANCE"
        ):
            raise RuntimeError(
                "Live trials require VERTEX_API_KEY and PSB_ALLOWANCE on the host"
            )

    async def evidence(self, sheets, context):
        """None for direct vision, measurements for a pipeline, empty text to abstain."""
        return

    async def run(self, instruction, environment, context):
        start = time.monotonic()
        with TemporaryDirectory() as work:
            root = Path(work)
            await environment.download_dir("/app", root)
            files = sorted(root.iterdir())
            digest = fingerprint(instruction, files)
            claim_trial(digest, self.name())
            sheets = await asyncio.to_thread(render, files)
            context.metadata = {
                "track": self.track,
                "input_sha256": digest,
                "generation": CONFIG,
                "views": {p.name: hashlib.sha256(p.png).hexdigest() for p in sheets},
            }
            context.model_usage = {}
            try:
                evidence = await self.evidence(sheets, context)
                if evidence == "":
                    context.metadata.update(finish="NO_EVIDENCE", delivered=False)
                    return
                body = request(instruction, sheets, evidence)
                result = answer(await generate(body), context)
                context.metadata["delivered"] = bool(result)
                for name, data in result.items():
                    path = root / name
                    path.write_bytes(data)
                    await environment.upload_file(path, "/logs/artifacts/" + name)
            finally:
                if context.model_usage:
                    for key in ("n_input_tokens", "n_output_tokens", "n_cache_tokens"):
                        setattr(
                            context,
                            key,
                            sum(getattr(m, key) for m in context.model_usage.values()),
                        )
                context.metadata["seconds"] = round(time.monotonic() - start, 3)
