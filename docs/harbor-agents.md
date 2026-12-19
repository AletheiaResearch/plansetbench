# Run the Neon baseline in Harbor

`examples/neon.yaml` runs **one direct vision trial per assigned presentation**. It replaces the no-op reader in `examples/pair.yaml`. To compare a private system, add its installed `import_path` as a second agent in a private copy of the YAML. Keep that system's source, model weights and credentials out of this repository and the Docker context.

## Check locally before spending

Use Python 3.12, Docker with Compose and Buildx, system Cairo, and GNU LibreDWG 0.15 (`dwg2dxf` on PATH). Run from the checkout root. `uv sync` removes separately installed packages, so install the optional host tools last.

```sh
uv sync --locked --python 3.12
. .venv/bin/activate
uv pip install -r examples/harbor-requirements.txt
export HARBOR_TELEMETRY=0 LITELLM_LOCAL_MODEL_COST_MAP=True
pytest -q tests/test_neon.py tests/test_paired.py
plansetbench ranked --out build/ranked
harbor run -c examples/neon.yaml -n 2 --dry-run
```

Dry run checks discovery, not credentials or generation. For a pilot, export one task to a fresh directory instead and point the YAML and allowance at that directory. Never use a replay dataset, a user upload, or a private packet. Use only audited, redistributable benchmark inputs. This is a trusted host adapter, not a sandbox for untrusted agent code or arbitrary CAD parsers. Docker networking stays off and Harbor runs the verifier separately. The host only downloads `/app`, receives the brief and uploads the two deliverables. No tool call or verifier feedback goes back to the model.

## What reaches the model

The runner rasterizes each assigned PDF page at a 4096 px long edge with PDFium. For PNG/JPEG it applies EXIF orientation and caps the long edge at 4096. For the self-contained model-space sheets it converts the assigned DWG with LibreDWG, then plots DXF via ezdxf and Cairo. It never reads a sibling presentation. Missing converters are infrastructure errors. This measures a **rendered CAD view**, not direct CAD entity access. The adapter does not resolve external references, attachments or paper-space layouts.

The global Vertex `gemini-4-neon` model receives the brief, ordered sheet names and PNGs in one `generateContent` request. Thinking is HIGH, output capped at 32,768 tokens including thought. The wrapper splits the two literal UTF-8 files at a single `---rooms.csv---` line. It never edits model JSON or CSV. Blocked or truncated completions and missing or oversized files earn zero. Transport errors and exhausted budgets are failed trials, not model scores. Record adapter commit, fonts, converter versions and provider model version with the job.

## Live calls require a separate allowance

After approval, inject `VERTEX_API_KEY` into the trusted **host process**. Keep it out of YAML, CLI arguments, logs, and container environment. The adapter uses the `x-goog-api-key` header on a fixed Google endpoint without redirects. Use a fresh job and local SQLite file, shared across concurrent trials. This command authorizes at most one Vertex generation per exported task for this named agent. Do not run it as a dry run.

```sh
export PSB_ALLOWANCE="$PWD/build/neon-01.sqlite"
python -m plansetbench.allowance build/ranked --out "$PSB_ALLOWANCE" --agent neon-high
harbor run -c examples/neon.yaml --jobs-dir build/jobs --job-name neon-01 -n 2 --no-stream
```

Each single-use slot binds a solver name to a hash of the brief, filenames and bytes. A claimed slot stays spent on failure. Reusing the file cannot retry a trial. `--extra-calls` defaults to zero and caps additional requests by cooperating pipeline adapters. These limits count calls, **not dollars**. The metadata estimate for Vertex uses $3/M input and $15/M output including thinking at global list price, before caching, other provider costs or discounts. Check actual billing separately.

For two agents, repeat `--agent` for the other solver when creating the allowance, then run the private pair config. For a completed paired job:

```sh
python -m plansetbench.paired build/ranked build/jobs/pair-01 neon-high SECOND_AGENT > build/paired.json
```

Use the agents' `name()` values. The comparison refuses mismatched renders, mixed agent settings, duplicate attempts and controls. It keeps individual verifier metrics, groups the six Fold views into one project, separates archival cases, and withholds group means when a trial is missing or failed. The denominator is the supplied dataset. A pilot is not the full benchmark. Never quote Harbor's raw per-trial mean as building-level accuracy.
