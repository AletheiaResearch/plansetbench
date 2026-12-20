# One ranked set with a reproducible pilot

Each [development project](../development/inventory.csv) has one PDF, a brief and separate reference CAD and room matrix. Each PDF has four vector sheets and a flattened field copy of a required schedule or detail with skew, shading, a crease and compression. The competing-plan projects have a second flattened sheet. This is a development comparison, not a blind leaderboard.

| Group | Projects | Trials per system | What the solver must resolve |
| --- | ---: | ---: | --- |
| [Swiss](swiss.md) | 40 | 40 | Real residential geometry, including oblique walls, shared partitions, bath cores and net floor limits independent of nominal widths |
| Coordination | 8 | 8 | Follow detail references to assemblies, bases and joints. Apply field changes to the right room keys despite stale numbers and uses. |
| Spatial | 8 | 8 | Register rotated or reflected grids. Derive finishes from circulation, disconnected rooms, glazing, orientation or measured area. |
| Competing plans | 32 | 32 | Choose between two differently issued A101 plans, locate jambs and apply the accepted opening types to a finish change. |
| Fold 01 | 1 | 6 | Recover one two-level design independently from each presentation. |
| [Archive](archive.md) | 12 | 12 | Trace original HABS scans in sheet coordinates and link only visible labels and measured areas. |
| [Hotel PDFs](lodging.md) | 9 | 9 | Register measured plans and reconcile multi-sheet surveys. |
| [Hotel scans](lodging.md) | 3 | 3 | Recover scoped spaces in raster panels and match room records. |
| [Renovation](lodging.md) | 1 | 1 | Match a staff core to its schedule in an original vector set. |

Bay 02 is a separate, local-only project. It and all private [packets](packets.md) stay outside Harbor and Parquet. Sheet 001 is an unranked smoke test. Distinct synthetic layouts share a plotting system. Do not treat them as independently sampled real buildings.

## Which A101 governs?

Each `option-` project has six shuffled sheets. Two alternative partition plans share the same room polygons. SI03 names the required connection between two fixed room keys. Locate the rooms on I201, check the keyed dashes against D510, then use **one complete A101**. The competing sheet moves the interior openings and exchanges cased passages and sliding doors. Common underlays show continuous room limits so they cannot settle the choice.

In [Switchyard](../development/tasks/option-switchyard/issue.pdf), SI03 requires a sliding opening between R39 and R59. D510 identifies J1 as sliding. This selects the field copy on page 5 over the clean drawing on page 1. Lock the sliders, start in the room with the exterior swing and find the unreachable rooms. Apply the finish change to those rooms, independently of the number exchange. The [brief](../development/tasks/option-switchyard/instruction.md) specifies the output contract.

The 32 original layouts include stepped footprints, angled facades, narrow wings and branching circulation. Half use the scanned plan and half the vector plan. Each of eight survey orientations occurs with both media and both opening layouts. The wrong plan changes the finish scope on every project. The `wrong-proposal` control isolates the geometry and opening penalty by keeping the correct register. Switchyard scores 0.598556 under that control and 0.693361 with only the old register. These are saved answers, not model runs.

## Export one Harbor dataset

From the checkout root after [setup](../README.md#run-locally), use a fresh destination. Cache Harbor 0.30.0 first if working offline. The export creates one direct child per trial. Each includes the trusted verifier, so **never mount the dataset root in the solver**. Harbor stages only the assigned input files in `/app`, supplies the brief separately and runs the verifier in a separate environment. The solver writes `cad.json` and `rooms.csv` to `/logs/artifacts/`.

Choose the suite before setting any paid allowance. `--suite pilot` selects the [original 29 projects](../development/pilot.txt) including all six Fold formats. `--suite expansion` selects only other projects. No project can appear in both. The default `all` includes both suites. Never add new trials to an existing job. Pin the Git revision and run every system on the same export with a fixed budget. If you tuned on the pilot, report it separately. Keep related buildings, crops, format variants, answers and traces out of training.

```sh
plansetbench ranked --out build/ranked
export HARBOR_TELEMETRY=0 LITELLM_LOCAL_MODEL_COST_MAP=True
uvx --offline --from harbor==0.30.0 harbor run -e docker -a nop -p build/ranked -n 2 --dry-run
uvx --offline --from harbor==0.30.0 harbor run -c examples/pair.yaml -n 2 --dry-run
```

Expect **119 trials** with one agent and **238 trials** in the [two-agent job](../examples/pair.yaml). For the pilot alone, expect 34 and 68. The expansion alone has 85 and 170. Both dry runs check discovery only. `-n 2` limits concurrency. It does not select two systems. The example uses two no-op stand-ins. It needs no provider keys and tests neither model access nor conversion tools.

For a direct vision baseline, follow the [Neon host adapter guide](harbor-agents.md). The trusted host renders the assigned sheets and handles inference. The solver container has Python and no network. Never send private packets to remote inference.

To compare Neon with Spark, add the separately installed pipeline adapter to a private copy of [neon.yaml](../examples/neon.yaml). Keep Spark code and credentials outside this checkout. Give each trial fresh state, record budgets and adapter versions, and check discovery with `--dry-run` before authorizing any calls. Use the same export for both systems and the [paired report](harbor-agents.md#compare-a-completed-pair). It checks the rendered images and the full Harbor task checksum, including the verifier and gold.

Keep the [tracks](evaluation.md#compare-saved-runs) distinct: direct vision, tool-using agent and full pipeline. Average the six Fold scores **first**, then average that project score with the 113 single-issue scores. Harbor's raw per-trial mean gives Fold six votes. Report category means alongside the overall result. An invalid submission scores zero. A missing trial or failed runner blocks the overall and affected group means. A subset cannot produce a full-release mean.

## Publish a public build

Use the same checkout for both destinations. Review redistribution rights, source credits and the inventories first. Never publish a replay export. The Harbor bundle includes the public reference answers in the separate verifier. Confirm that every file there is public too.

With Harbor 0.30.0 and `HARBOR_API_KEY` on the host, stage a fresh release and check the manifest against the ranked export before confirming publication. Set `RELEASE_TAG` to a new tag for each changed release.

```sh
set -e
: "${RELEASE_TAG:?Set a new Harbor release tag}"
plansetbench ranked --out build/hub
python authoring/manifest.py build/hub > build/ranked.csv
cmp src/plansetbench/ranked.csv build/ranked.csv
cp authoring/harbor/dataset.toml authoring/harbor/README.md build/hub/
harbor datasets add --to build/hub build/hub/*/
harbor lint build/hub/*/
harbor publish build/hub --public --tag "$RELEASE_TAG"
harbor datasets download "aletheia/plansetbench@$RELEASE_TAG" --output-dir build/verify-hub
```

Check the [Harbor Hub dataset](https://hub.harborframework.com/orgs/aletheia/datasets/plansetbench) is public and compare the downloaded tasks to the local directories (Harbor prefixes the directory names with `plansetbench-`). Record the tag and dataset revision.

For [Hugging Face](https://huggingface.co/datasets/AletheiaResearch/plansetbench), combine **only the contents of `tasks/`** from these four Parquet exports. Keep `verifier/` out of the upload. Configure `ranked/test` as the default view of the nine ranked files. Keep `smoke/test` separate. Update the card and credits, then verify the public revision's Parquet hashes against the exports. Match every brief and drawing to Harbor by project ID and presentation.

```sh
plansetbench parquet --out build/core
for group in development archive lodging; do
  plansetbench parquet --tasks "$group/tasks" --verifier "$group/verifier" --out "build/$group"
done
```

For a changed release, review the new inventory, input hashes and verifier changes before replacing the [frozen manifest](../src/plansetbench/ranked.csv). `input_sha256` binds the stripped instruction and named file hashes using [the runner fingerprint](../src/plansetbench/sheets.py). `task_checksum` covers the entire Harbor task, including the verifier. Neither hash is the single drawing digest used for `compare` below.

## Check scores without inference

For a generated development issue give an offline solver only `instruction.md` and `issue.pdf` from one task directory. Keep the inventory, authoring tools, controls and verifier tree on the evaluator. For comparison, place `run.json` next to the returned files. Use the [run format](evaluation.md#compare-saved-runs) with `version` set to the scorer version `0.4.0`, `presentation` set to `development`, and `input_sha256` set to the lowercase SHA-256 of that PDF. The evaluator checks the digest against `issue.json`. For real scans use [the archive controls and PNG digest](archive.md#run-offline).

```sh
python authoring/dev_controls.py build/controls
plansetbench compare --gold development/verifier/coord-clinic build/controls/coord-clinic/*
for case in build/controls/*; do
  plansetbench compare --gold "development/verifier/${case##*/}" "$case"/* > "$case.json"
done
```

Clinic gives **1.000000** for the issued submission, **0.813551** for the tender schedule and **0.899289** for calling the cased openings doors. Each PDF has a correct replay, a tender replay and a targeted mistake. Swiss swaps two room numbers, coordination misclassifies cased openings, spatial shifts the whole drawing 80 mm east and competing plans uses the rejected A101. These are verifier controls, not solver results.

**Actual Harbor execution** needs Docker, Compose, Buildx and the cached [base image](evaluation.md#harbor). The following builds a separate, evaluator-only replay dataset. The `solution` directories contain answers. Never reuse this dataset for model trials.

```sh
set -e
for task in development/tasks/* archive/tasks/* lodging/tasks/*; do
  gold="${task%%/*}/verifier/${task##*/}"
  plansetbench harbor "$task" --gold "$gold" --out build/oracles --replay "$gold"
done
for view in vector dxf dwg raster scan warped; do
  plansetbench harbor tasks/fold-01 --gold verifier/fold-01 --presentation "$view" \
    --out build/oracles --replay verifier/fold-01
done
uvx --offline --from harbor==0.30.0 harbor run -e docker -a oracle -p build/oracles \
  -n 4 --jobs-dir build/jobs --job-name dev-replay --no-stream
```

Expect 119 rewards of 1. Each replay checks the input file count and absence of `/tests/gold` before copying the two answers. Check `build/jobs/dev-replay/*/verifier/score.json` for individual metrics.

## Load the development split offline

The default release export is unchanged. Select the development roots explicitly. No uploader runs.

```sh
plansetbench parquet --tasks development/tasks --verifier development/verifier --out build/dev
HF_HUB_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1 python - <<'PY'
from datasets import load_dataset
path = 'build/dev/tasks/development/data/dev.parquet'
rows = load_dataset('parquet', data_files={'dev': path}, split='dev')
assert len(rows) == len(set(rows['task_id'])) == 88
print(rows[0]['task_id'], rows[0]['files'][0]['name'])
PY
```

Only the instruction and `files` for the assigned row go to the solver. Keep `build/dev/verifier/data/dev.parquet` private. Restore `cad_json`, `rooms_csv` and `issue_json` to `cad.json`, `rooms.csv` and `issue.json` under the task ID for offline verification. Neither the exclusion list nor the source ID inventory enters either Parquet file.

## Provenance and limitations

The Swiss inputs adapt [Swiss Dwellings v3.0.0](https://doi.org/10.5281/zenodo.7788422) by Matthias Standfest, Michael Franzen, Yvonne Schröder, Luis Gonzalez Medina, Yarilo Villanueva Hernandez, Jan Hendrik Buck, Yen-Ling Tan, Milena Niedzwiecka and Rachele Colmegna (Archilyse AG), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Keep this credit with the adaptations, including derivative answers. The repository's software license does not replace the source attribution requirement.

The [converter](../authoring/swiss.py) verifies Zenodo's archive checksum and reads only `geometries.csv`. The [inventory](../development/inventory.csv) records site, building, plan and floor. The [40 selected floors](swiss.md) share **zero site, building, plan or floor IDs** with the 48 known pilot and transfer groups. The private exclusion CSV remains outside Git and the datasets. Rebuilds require the archive and the local exclusion CSV, with columns `site_id,building_id,floor_id,plan_id`. The build rejects overlaps in each column separately.

```sh
python authoring/development.py "$SWISS_ARCHIVE" "$LOCAL_EXCLUSIONS"
```

This overwrites the development examples and references. Use the stored PDFs for comparisons. The conversion shifts site-local metres to floor-local millimetres, deduplicates repeated objects, and fits wall and opening axes to oriented rectangles. It normalizes widths to 120, 200 or 300 mm, clips walls at opening polygons and omits stubby piers, short fragments and railings. Residential net outlines exclude shafts and simplify at 10 mm. The plotted wall caps, schematic swings and fixture symbols are approximations. Level, room keys, numbers, finishes, drawing sets and changes are authored. **These are generated plots of real geometry, not scans of real buildings.** No location tables or geolocation are used.

See [archive credits](archive.md) and [lodging rights](lodging.md#sources-and-reuse) for the original drawings. [AEC-Bench](https://github.com/nomic-ai/aec-bench) inspired drawing navigation and cross-reference tracing, extended here to stale schedules. [ArchSIBench](https://arxiv.org/abs/2605.20837) inspired spatial reasoning and route analysis. Neither supplied files, questions or answers. Matching the known exclusions cannot rule out unknown pretraining, public-source overlap or other pipeline exposure. The drawings and reference answers are public. Label results as development measurements.
