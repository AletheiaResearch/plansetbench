# Evaluating PlanSetBench v0.4.0

Run the [local example](../README.md#run-locally) first. For scoring, tests and Parquet alone, `uv sync --locked` suffices. Only the controls and drawing authoring tools need the `author` group. Use fresh output directories for each export.

## Compare saved runs

For Bay 02 or a rights-cleared private PDF, follow the [packet guide](packets.md). Packet runs use the same scoring and tracks below, with a single presentation and an input checksum. Packets stay out of Harbor and Parquet.

For Fold 01, give a solver only the [instruction](../tasks/fold-01/instruction.md) and one complete set of four sheets. Keep all other presentations, caches, run directories, the checkout, the authoring tools and the gold answers out of reach. Reset state between presentations. Never give the solver a score to revise its submission.

| Track | How the system produces `cad.json` and `rooms.csv` |
| --- | --- |
| `vision` | A general-purpose vision model answers directly without external tools. Save both outputs verbatim. |
| `agent` | The agent chooses tools, inspects results and iterates within a fixed budget. |
| `pipeline` | A complete system such as Spark processes the input, including its own conversion to the neutral contract. |
| `control` | Evaluator fixtures only. Exclude these from comparisons of solvers. |

Keep the input presentation, tool access, time and call limits fixed within each comparison. Record those conditions and the system revision. If a system cannot accept a format, report that gap. Substituting a clean render for a damaged input or a DXF for a DWG changes the task. Save outputs without human correction.

The evaluator adds `run.json` alongside the two files. The CLI trusts track and presentation declarations. Use a distinct `system` name per revision within each track.

```json
{"version":"0.4.0","task_id":"fold-01","presentation":"warped","track":"agent","system":"reader@1"}
```

```sh
plansetbench score --gold verifier/fold-01 runs/reader-warped
plansetbench compare --gold verifier/fold-01 runs/* > comparison.json
```

`score` needs only the two deliverables. `compare` checks the version and task ID, rejects duplicate presentations per system and groups results by track, system and presentation. Use a separate invocation per project. Each of `vector`, `dxf`, `dwg`, `raster`, `scan` and `warped` gets equal weight in the project mean. A missing run leaves `project_score` null. A registered run with missing files scores zero. Report partial results by presentation, never as a complete project score. The original `sheet-001` uses `smoke`, has `ranking: false` and stays out of all project means.

## Scoring

The [full release](../src/plansetbench/ranked.csv) has one project-weighted mean and nine category diagnostics. Average the six Fold trials first, then average the 114 project scores. The [paired report](harbor-agents.md#compare-a-completed-pair) requires all 119 trials on identical inputs and verifiers. Do not average category means or raw trial scores.

Use the [archive rules](archive.md) for the 12 standalone HABS PNGs and the three [hotel PNGs](lodging.md). They use wider geometry bands and ignore unobserved columns. The ten lodging PDFs use the ordinary rules below with a nominal 120 mm width, even when their pages contain survey scans. Fold 01's `scan` presentation also follows the ordinary rules.

The [offline scorer](../src/plansetbench/challenge.py) works in millimetres on the latest issue. It compares geometry within each level and uses all levels' matches and totals for F1: twice the matched amount divided by the expected plus submitted amount. Two empty sets receive 1. Extra items reduce precision. Missing items reduce recall.

| Measure | Rule |
| --- | --- |
| Wall axes | Same width and at most 5° apart. Project each run onto the other, clip to the tolerance band, union overlapping intervals and take the smaller of the two covered lengths. Charge all submitted length, including duplicates. |
| Opening spans | Use the larger jamb error in the better of the two directions. Ignore type for this measure. |
| Room polygons | Measure the greatest distance from any vertex or edge midpoint to the other boundary, in both directions. This samples the boundary rather than comparing areas alone. |
| Opening types | Within 250 mm, require the paired opening's class to agree. Average class F1 equally across doors, cased openings, sliders and windows so common windows cannot dominate. |
| Coordination | Within 400 mm, join the submitted polygon to the row by level and local ID. Match number, name, finish and area together. Preserve leading zeros, ignore case for names and finishes, and require area within 2% of both the issued value and the submitted polygon. |

The scorer pairs spans and polygons one-to-one, nearest first, before testing the class or schedule. For walls, spans and polygons it averages each measure's F1 at **35 mm and 120 mm**, then takes the geometric mean of those three averages. The final score is the geometric mean of **geometry, opening types and coordination**. A missing capability cannot earn a positive total. `by_tolerance`, `by_kind` and `by_field` show which checks failed. Scores round to six decimals.

The [contract](../tasks/fold-01/instruction.md) limits each file to 1 MiB. Missing, malformed or symlinked files score zero with a diagnostic. Valid partial submissions receive partial metrics. Invalid references or incompatible manifests stop the CLI. The smoke scorer instead averages exact wall coverage, typed spans, rectangular room bounds and joined schedule F1 with equal weights.

## Harbor

For all eligible projects in one job, see [the ranked dataset and paired dry run](development.md#export-one-harbor-dataset). The commands below cover individual release tasks.

**Export only.** This writes a trusted runner bundle without starting Harbor or Docker. The pytest export checks also stop at this boundary.

```sh
plansetbench harbor tasks/fold-01 --presentation warped \
  --gold verifier/fold-01 --out build/harbor
```

The exporter checks file names and SHA-256 digests against the [input inventory](../tasks/fold-01/inputs.json). Only the four JPEGs enter `/app` in this example. Docker Compose disables container networking. Harbor supplies the instruction and collects `/logs/artifacts/cad.json` and `/logs/artifacts/rooms.csv`. `environment_mode = "separate"` stages the scorer and gold under `/tests` in a fresh verifier container. Never mount the parent bundle into the solver. The default export omits `solution/`.

**Actual execution.** Install Docker with Compose and Buildx. Cache Harbor 0.30.0 and the pinned Python base image before disconnecting. The first command runs an empty submission. The loop then replays saved answers from the local example, one per presentation, without calling a model.

```sh
export HARBOR_TELEMETRY=0 LITELLM_LOCAL_MODEL_COST_MAP=True
uvx --from harbor==0.30.0 harbor run -e docker -a nop \
  -p build/harbor/fold-01-warped --jobs-dir build/jobs --job-name nop --no-stream
for pair in warped:correct dwg:dash-is-door scan:base-schedule \
            raster:ignore-si18 vector:swapped-numbers dxf:trace-faces; do
  view=${pair%:*}
  run=${pair#*:}
  plansetbench harbor tasks/fold-01 --presentation "$view" --gold verifier/fold-01 \
    --out "build/replay/$run" --replay "build/runs/$run"
  uvx --from harbor==0.30.0 harbor run -e docker -a oracle \
    -p "build/replay/$run/fold-01-$view" --jobs-dir build/jobs --job-name "$run" --no-stream
done
cat build/jobs/*/*/verifier/score.json
```

`--replay` places the specified pair in `solution/` for the oracle. It checks the input inventory in `/app` and the absence of `/tests/gold`, then copies the answer. **Never use replay bundles for blind trials.** Check each job's `result.json` for exceptions, then each trial's `verifier/reward.txt` and `verifier/score.json`. Expect zero for `nop` and the [control scores](../README.md#run-locally) for the replays. They exercise isolation and artifact transfer, not input interpretation. The stock solver image includes Python, not a CAD or OCR toolchain. Provision and record any permitted tools before a real run.

## Hugging Face Datasets

The [public dataset](https://huggingface.co/datasets/AletheiaResearch/plansetbench) defaults to `ranked/test`. This view reads all 119 ranked rows from the nine underlying configurations. Do not append those configurations again. `smoke/test` is separate. Pin the release revision independently of the scorer version. On the evaluator machine:

```python
from datasets import load_dataset

rows = load_dataset(
    "AletheiaResearch/plansetbench", "ranked", split="test", revision="v0.4.0"
)
assert len(rows) == len(set(zip(rows["task_id"], rows["presentation"]))) == 119
assert len(set(rows["task_id"])) == 114 and all(rows["ranking"])
```

Give the solver only one row's instruction and named file bytes. Keep the dataset cache, alternate views and Git checkout out of reach. The Git repository includes the development answers and controls. The Hugging Face dataset does not.

For offline use, export locally. The default export covers Fold and the smoke test. This example inspects the warped view without contacting the Hub.

```sh
plansetbench parquet --out build/parquet
HF_HUB_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1 python - <<'PY'
from datasets import load_dataset

path = "build/parquet/tasks/warped/data/test.parquet"
row = load_dataset("parquet", data_files={"test": path}, split="test")[0]
print(row["task_id"], row["version"], row["presentation"])
print([(f["name"], len(f["content"])) for f in row["files"]])
print(row["instruction"])
PY
```

The separate `build/parquet/verifier/data/test.parquet` stores one answer per project. Join on both `task_id` and `version` in a trusted evaluator. Write `cad_json` and `rooms_csv` to `cad.json` and `rooms.csv` under a directory named after the task for `--gold`. Record the Git commit with the dataset revision so another evaluator can reproduce the run. The exporter uploads nothing.

## Reproduce and audit the inputs

The [design source](../authoring/fold.py) uses different partitions on each level. The [sheets](../authoring/sheets.py) show revision C plans, a revision B schedule and revision D details. The verifier applies the field instructions, then polygonizes the changed axes and calculates areas. The controls grant every unaffected part of the answer, including exact registration for the heavy-stroke DXF trace. Their manifest uses `dxf` as a common control view. The replays above deliberately reuse those files to check other transports.

With `uv sync --locked --group author` and GNU LibreDWG 0.15 on `PATH`, run `python authoring/build.py --verify`. It checks issued gold against the design, native PDF paths and text, image-only scans, raster pixels, deterministic damage and the input hashes. It reads all DXF and R2000 DWG sheets back with ezdxf and `dwgread` and compares linework, text, angles, colours and weights to the visible ink. It checks layers, entity metadata and known answer markers. Run without `--verify` to rewrite inputs, hashes and gold with `dxf2dwg`. Use the checked-in bytes for comparisons. The smoke [source SVG](../verifier/sheet-001/source.svg) stays with its verifier.

Before a blind release, hold out unrelated buildings and drawing styles, keep all views of each building in the same split, review the drawings and gold independently, and calibrate tolerances against human reconstructions. Freeze budgets and run actual systems on unseen projects. Store held-out answers separately from the public development controls.
