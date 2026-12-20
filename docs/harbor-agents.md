# Run the Neon baseline in Harbor

[neon.yaml](../examples/neon.yaml) configures **one direct vision trial per assigned presentation**. To compare a private system, add its installed `import_path` as a second agent in a private copy of `neon.yaml`. Keep that system's source, model weights and credentials out of this repository and the Docker context. The separate [pair.yaml](../examples/pair.yaml) uses two no-op agents for discovery only.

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
harbor run -c examples/pair.yaml -n 2 --dry-run
```

The [ranked export](development.md#export-one-harbor-dataset) needs a fresh destination. Skip that step if you already generated `build/ranked` from this checkout. Expect one trial per exported task for Neon and two for the stand-ins. Add `--suite pilot` to `plansetbench ranked` to reproduce the initial 34 tasks or `--suite expansion` to exclude them. **Neither dry run executes a trial**, checks credentials or calls a model. To exercise Docker and the verifier without inference, [replay saved answers](development.md#check-scores-without-inference).

For a pilot, export one task to a fresh directory instead and point the YAML and allowance at that directory. Never use a replay dataset, a user upload, or a private packet. Use only audited, redistributable benchmark inputs. This is a trusted host adapter, not a sandbox for untrusted agent code or arbitrary CAD parsers. Docker networking stays off and Harbor runs the verifier separately. The adapter downloads only `/app`, receives the brief and uploads the two deliverables. No tool call or verifier feedback goes back to the model.

## What reaches the model

The runner rasterizes each assigned PDF page at a 4096 px long edge with PDFium. For PNG/JPEG it applies EXIF orientation and caps the long edge at 4096. For the self-contained model-space sheets it converts the assigned DWG with LibreDWG, then plots DXF via ezdxf and Cairo. It never reads a sibling presentation. Missing converters are infrastructure errors. This measures a **rendered CAD view**, not direct CAD entity access. The adapter does not resolve external references, attachments or paper-space layouts.

The global Vertex `gemini-4-neon` model receives the brief, ordered sheet names and PNGs in one `generateContent` request. Thinking is HIGH, output capped at 32,768 tokens including thought. The wrapper splits the two literal UTF-8 files at a single `---rooms.csv---` line. It never edits model JSON or CSV. Blocked or truncated completions and missing or oversized files earn zero. Transport errors and exhausted budgets are failed trials, not model scores. Record adapter commit, fonts, converter versions and provider model version with the job.

## Live calls require a separate allowance

After approval, inject `VERTEX_API_KEY` into the trusted **host process**. Keep it out of YAML, CLI arguments, logs, and container environment. The adapter uses the `x-goog-api-key` header on a fixed Google endpoint without redirects. Use a fresh job and local SQLite file, shared across concurrent trials. This command authorizes at most one Vertex generation per exported task for this named agent. Do not run it as a dry run.

For Aletheia Research runs, set `HARBOR_API_KEY` on the host too. The last line records each completed trial privately under `aletheia`, including job configuration, logs and artifacts. Check that these are safe to upload before starting. For independent local runs omit `--upload --org aletheia --private`.

```sh
export PSB_ALLOWANCE="$PWD/build/neon-01.sqlite"
python -m plansetbench.allowance build/ranked --out "$PSB_ALLOWANCE" --agent neon-high
harbor run -c examples/neon.yaml --jobs-dir build/jobs --job-name neon-01 -n 2 --no-stream \
  --upload --org aletheia --private
```

Open the job link Harbor prints and check the owner, visibility and trial count. If recording was interrupted, run `harbor upload build/jobs/neon-01 --org aletheia --private` on the saved job instead of repeating inference. Use the same upload flags for paired runs.

Each single-use slot binds a solver name to a hash of the brief, filenames and bytes. A claimed slot stays spent on failure. Reusing the file cannot retry a trial. `--extra-calls` defaults to zero and caps additional requests by cooperating pipeline adapters. These limits count calls, **not dollars**. The metadata estimate for Vertex uses $3/M input and $15/M output including thinking at global list price, before caching, other provider costs or discounts. Check actual billing separately.

For two agents, repeat `--agent` for the other solver when creating the allowance, then run the private pair config with a fresh job name such as `pair-01`.

## Compare a completed pair

Use the original, unchanged export and the agents' `name()` values. The report reads saved results offline.

```sh
python -m plansetbench.paired build/ranked build/jobs/pair-01 neon-high SECOND_AGENT > build/paired.json
```

Both systems must record matching hashes for the rendered views. The report also checks each scored trial against the brief and assigned files, the separate verifier mode and Harbor's full task checksum. **Changing the scorer or gold invalidates the comparison**, even if the drawings are unchanged. Mixed settings within a system, duplicate attempts and controls also invalidate it.

`overall.means` requires the complete [frozen manifest](../src/plansetbench/ranked.csv). Each of 114 projects counts once after averaging the six Fold views. A missing or failed trial withholds the overall result and affected diagnostics. `groups` breaks out development (including Fold), archive and lodging. `categories` splits those into the nine [input categories](development.md). A subset gives diagnostics for that selection only. Label it explicitly. Harbor's raw trial mean gives Fold six votes.
