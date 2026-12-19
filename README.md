# PlanSetBench v0.1.0

PlanSetBench scores architectural drawing reconstruction and coordination from saved files. Every solver gets the [same raster plan](tasks/sheet-001/plan.png) and [output contract](tasks/sheet-001/instruction.md). It returns **`cad.json`** (neutral wall centerlines, typed openings and rectangular rooms in millimetres) and **`rooms.csv`** (room ID, number, name and area). A correct list of room numbers earns less credit if the numbers refer to the wrong footprints.

This private first slice has one original, fully dimensioned synthetic sheet. It uses no client drawings, proprietary code, model APIs or online judge. It tests the evaluation path. One sheet cannot establish which system performs best.

## Run the controls offline

From the repository root, use Python 3.11+ and [uv](https://docs.astral.sh/uv/). `uv sync --locked` installs the CLI, data dependencies and tests. After that initial download, the following commands work offline. Use fresh output directories to avoid mixing runs.

```sh
uv sync --locked
. .venv/bin/activate
python examples/make_controls.py build/runs
plansetbench score --gold verifier/sheet-001 build/runs/false-door
plansetbench compare --gold verifier/sheet-001 build/runs/*
pytest -q
```

The control generator copies the reference on the verifier machine and changes one property at a time. These are **saved-output controls**, not model measurements.

| Control | Walls | Openings | Rooms | Coordination | Score |
| --- | ---: | ---: | ---: | ---: | ---: |
| Correct reconstruction | 1 | 1 | 1 | 1 | 1.000000 |
| Dashed cased opening drawn as a door | 1 | 2/3 | 1 | 1 | 0.916667 |
| Seminar and Archive numbers swapped | 1 | 1 | 1 | 1/3 | 0.833333 |

## Compare saved runs within tracks

Give the solver **only** the PNG and instruction in `tasks/sheet-001/`. Keep the checkout, verifier files, tests, other runs and Harbor job directories on the evaluator side. Do not let a solver read the reference or use its score to revise a submission. Each system must produce the same two files without human correction. The CLI evaluates files and never invokes a solver.

| Track | Allowed method |
| --- | --- |
| `vision` | General-purpose vision model, direct response, no external tools. Save the two outputs verbatim. |
| `agent` | Agent that chooses tools, inspects their results and iterates. |
| `pipeline` | End-to-end processing system, such as Spark, including its own conversion to the contract. |

The evaluator adds `run.json` next to each pair of outputs. Use a unique system label within the track, including the model or pipeline revision. Record tool access, time and call budgets with each experiment and keep them fixed within a comparison. Track declarations come from the evaluator; the scorer cannot infer them from the files.

```json
{"version":"0.1.0","task_id":"sheet-001","track":"vision","system":"reader@1"}
```

```sh
plansetbench compare --gold verifier/sheet-001 runs/reader runs/agent runs/pipeline > comparison.json
```

`compare` checks the task ID against the gold directory name and the version against the installed scorer. It rejects unknown tracks and duplicate names within a track. The JSON groups scores by track and system, with no pooled ranking. Reserve `control` for fixtures. `score` needs no manifest, so you can also point it directly at a Harbor trial's `artifacts/logs/artifacts/` directory.

## What counts as a match

The [scorer](src/plansetbench/scoring.py) gives each component 25% weight. It computes F1 as twice the matched amount divided by the total expected plus submitted amount, with 1 for two empty sets. It averages the unrounded components and reports six decimal places of precision.

* Walls: count overlapping millimetres on each exact centerline once. Splitting or reversing a wall costs nothing. Duplicate length, filled gaps and missing pieces cost credit.
* Openings: match both kind and jamb-to-jamb span, ignoring direction.
* Rooms: match the exact rectangular bounds, ignoring local IDs.
* Coordination: join each CSV row to its CAD bounds by ID, then match bounds, number, name and area together. Names ignore case, numbers retain leading zeros and areas compare as decimals. An unlinked row cannot match.

Items match one-to-one. Extra items count against precision. The printed dimensions make exact integer coordinates feasible here. This version does not score line thickness, swing handedness or native CAD formats. A missing or malformed output, symlink or file over 1 MiB scores zero with a diagnostic. An unreadable reference or incompatible run manifest stops the CLI with a nonzero exit status.

## Load local Parquet with Hugging Face Datasets

```sh
plansetbench parquet --out build/parquet
HF_HUB_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1 python - <<'PY'
from datasets import load_dataset

tasks = load_dataset("parquet", data_files={"test": "build/parquet/tasks/data/test.parquet"}, split="test")
row = tasks[0]
print(row["task_id"], row["version"], len(row["plan_png"]))
print(row["instruction"])
PY
```

The task row contains the full PNG bytes and instruction, with no paths back to the checkout. The separate `build/parquet/verifier/data/test.parquet` has `cad_json` and `rooms_csv` strings. Join on **both** `task_id` and `version` in a trusted evaluator. Write the strings to `cad.json` and `rooms.csv` under a directory named after the task to use `--gold`. Never give a solver the parent export directory or a cache that has loaded gold.

For a future release, publish **only the contents of `build/parquet/tasks/`** as `AletheiaResearch/plansetbench`, tagged `v0.1.0`. Consumers could then use `load_dataset("AletheiaResearch/plansetbench", revision="v0.1.0", split="test")`. Keep the matching verifier export in a separate access-controlled store with the same tag, never another split of the task repository. Pin both revisions and the scorer for each run. These are proposed locations; the exporter writes locally and does not upload. This checkout and its history contain answers, including test fixtures. Do not make them public for a blind evaluation.

## Export and run a Harbor task

**Export only** (no Docker or Harbor required):

```sh
plansetbench harbor tasks/sheet-001 --gold verifier/sheet-001 --out build/harbor
```

`build/harbor/sheet-001/` is a trusted runner bundle. The solver image copies only `plan.png` into `/app`. Docker Compose disables container networking. Harbor provides the instruction and collects the two files from `/logs/artifacts/`. With `environment_mode = "separate"`, Harbor stages `tests/` (the same Python scorer and gold) in a fresh verifier container. The default export has no `solution/`. The pytest export check inspects this layout; it does **not** launch containers.

**Actual execution** requires Docker, Compose, Buildx and Harbor 0.30.0. The initial setup can download Harbor and the pinned Python base image. Run the controls above first. These commands execute a no-output trial followed by three explicit oracle replays, without model calls:

```sh
export HARBOR_TELEMETRY=0 LITELLM_LOCAL_MODEL_COST_MAP=True
uvx --from harbor==0.30.0 harbor run -e docker -a nop -p build/harbor/sheet-001 \
  --jobs-dir build/jobs --job-name nop --no-stream
for run in correct false-door swapped-numbers; do
  plansetbench harbor tasks/sheet-001 --gold verifier/sheet-001 \
    --out "build/replay/$run" --replay "build/runs/$run"
  uvx --from harbor==0.30.0 harbor run -e docker -a oracle -p "build/replay/$run/sheet-001" \
    --jobs-dir build/jobs --job-name "$run" --no-stream
done
cat build/jobs/*/*/verifier/score.json
```

`--replay` puts a selected saved answer in `solution/` for Harbor's oracle only. The oracle checks that the plan is available and `/tests/gold` is absent, then copies the saved files. Never use replay bundles for blind runs. Check `verifier/reward.txt` and the component scores in `verifier/score.json` under each trial. Expect zero for `nop` and the table values for the replays. This exercises isolation, artifact transfer and scoring, without measuring a model's ability to read the sheet.

## Reproduce the drawing

The hand-authored SVG stays with the verifier. To regenerate the checked-in raster, use Cairo, DejaVu Sans and `uvx --from cairosvg==2.9.1 cairosvg verifier/sheet-001/source.svg -o tasks/sheet-001/plan.png`. Use the checked-in PNG for comparisons so font rendering stays fixed.
