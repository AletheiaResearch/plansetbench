![PlanSetBench](brand/banner.png)

**Can a system reconstruct a building when the drawings disagree?** PlanSetBench scores editable CAD and a linked room matrix. It reports results separately for vision models, tool-using agents and full pipelines.

[Run locally](#run-locally) · [Private PDF intake](docs/packets.md) · [Scoring](docs/evaluation.md#scoring) · [Harbor](docs/evaluation.md#harbor) · [Neon and paired runs](docs/harbor-agents.md) · [Hugging Face Datasets](docs/evaluation.md#hugging-face-datasets)

## One ranked set, 114 projects

PlanSetBench v0.4.0 gives every system the same [119 tasks](src/plansetbench/ranked.csv). Average the six presentations of Fold 01 first, then count every project once. The [paired report](docs/harbor-agents.md#compare-a-completed-pair) withholds the overall mean if a trial is missing, fails to run or differs from the frozen release. It also breaks down results by category.

The [pilot](development/pilot.txt) covers eight Swiss Dwellings floors, eight original coordination sets, eight spatial challenges, four archival sheets and six formats of Fold 01. Try [Hinge](development/tasks/swiss-hinge/issue.pdf), [Clinic](development/tasks/coord-clinic/issue.pdf) or [Fan](development/tasks/space-fan/issue.pdf). The Swiss plots adapt real geometry under CC BY 4.0. All five-sheet issues are generated.

The expansion adds **32 [Swiss Dwellings floors](docs/swiss.md)** and **32 competing-plan projects**. Trace the curved outdoor limits in [Half Round](development/tasks/swiss-half-round/issue.pdf) or reconcile 28 spaces with a scanned register in [Linear Stack](development/tasks/swiss-linear-stack/issue.pdf). In [Switchyard](development/tasks/option-switchyard/issue.pdf) the cleaner of two architectural drawings might be the wrong one. A single opening identifies the accepted scheme. After choosing it, determine which rooms become unreachable when the sliding doors lock. See the [project inventory](development/inventory.csv) and [task guide](docs/development.md#which-a101-governs).

The expansion also adds **eight public-domain scans** to the [Historic American Buildings Survey archive](docs/archive.md). Try [Dodgeville](archive/tasks/archive-dodgeville/sheet.png) for paired floors, [Hearne](archive/tasks/archive-hearne/sheet.png) for oblique walls or [Gallipolis](archive/tasks/archive-gallipolis/sheet.png) for circled room letters.

The [lodging set](docs/lodging.md) adds **12 real hotel properties and one non-hotel renovation**. Match repeated room IDs to the correct floor at [Montrose](lodging/tasks/lodging-montrose/sheet.png), or trace the dormers at [Dennis](lodging/tasks/original-dennis/issue.pdf). The source drawings and reference traces are public. No client files enter the benchmark.

After [setup](#run-locally), `plansetbench ranked --out build/ranked` exports the complete benchmark without model calls. Use `--suite pilot` for the original 34 trials or `--suite expansion` for the 85 new ones.

[Harbor Hub](https://hub.harborframework.com/orgs/aletheia/datasets/plansetbench) packages the tasks with separate verifiers. [Hugging Face](https://huggingface.co/datasets/AletheiaResearch/plansetbench) provides the same briefs and drawings in `ranked`, plus an unranked `smoke` check. **Give each solver only its assigned brief and files.** Report results as public development measurements.

## Bay 02 · Which plan governs?

| Full 42 × 30 inch plot | Mirrored units, enlarged |
| :---: | :---: |
| [![Full guest wing sheet with dimension chains, plan, insets and notes](examples/bay-02/sheet.png)](examples/bay-02/sheet.png) | [![Mirrored baths, door swings, service chases and a finish revision cloud](examples/bay-02/detail.png)](examples/bay-02/detail.png) |

The solver receives a [ten-page PDF](examples/bay-02/packet.pdf) and a [brief](verifier/bay-02/instruction.md). Two floors look nearly identical. A ceiling plan, a tiled mechanical underlay and a faded record print compete with the architectural plan. The lettering on the rotated plot consists of strokes, so searching for room numbers returns nothing.

Recover the wall axes and 84 openings, then link 28 guest units to their issued uses and finishes. Four finishes changed after the schedule went out. The [packet workflow](docs/packets.md) keeps page selections, view boxes and scoring exclusions with the evaluator. The previews above never enter the solver directory.

## Fold 01 · A controlled comparison across six formats

| A101 · Plotted plan | A101 · Warped field copy |
| :---: | :---: |
| [![Lower floor with angled walls, dashed spans and a survey grid](tasks/fold-01/raster/A101.png)](tasks/fold-01/raster/A101.png) | [![The same plan after perspective distortion, curling, a crease and compression](tasks/fold-01/warped/A101.jpg)](tasks/fold-01/warped/A101.jpg) |

A dashed gap could be a cased opening or a sliding door. The [detail sheet](tasks/fold-01/raster/A501.png) tells them apart and moves a wall on the [upper floor](tasks/fold-01/raster/A102.png), changing three room areas. The [schedule](tasks/fold-01/raster/A601.png) predates both plans. Which room numbers, uses and finishes still apply?

Each run receives **one presentation**: [vector PDF](tasks/fold-01/vector/set.pdf), [DXF](tasks/fold-01/dxf), [DWG](tasks/fold-01/dwg), [PNG](tasks/fold-01/raster), [scanned PDF](tasks/fold-01/scan/set.pdf) or [warped JPEG](tasks/fold-01/warped). The solver aligns both floors to a common grid and returns two files:

- `cad.json` with wall axes and widths in millimetres, 60 openings classified by type and 28 room polygons.
- `rooms.csv` with each room's number, name, finish and area linked to its polygon by level and local ID.

## Run locally

From the repository root, use Python 3.11+ and [uv](https://docs.astral.sh/uv/). The first sync installs the CLI, tests and drawing tools. The remaining commands work offline and make no model calls. Use a fresh output directory.

```sh
uv sync --locked --group author
. .venv/bin/activate
plansetbench packet verifier/bay-02 --out build/solver
python authoring/bay_controls.py build/bay
plansetbench compare --gold verifier/bay-02 build/bay/* > build/bay.json
python authoring/controls.py build/runs
plansetbench score --gold verifier/fold-01 build/runs/dash-is-door
plansetbench compare --gold verifier/fold-01 build/runs/* > build/comparison.json
pytest -q
```

These **saved-answer controls** start from the issued design and introduce specific mistakes. They check the scorer. They do not measure any model's ability to read the drawings.

| Bay 02 control | Geometry | Opening types | Coordination | Score |
| --- | ---: | ---: | ---: | ---: |
| Issued design | 1.000 | 1.000 | 1.000 | **1.000000** |
| Use the base finish schedule | 1.000 | 1.000 | 0.857 | **0.949914** |
| Treat both sliding bath doors as swings | 1.000 | 0.661 | 1.000 | **0.870925** |
| Submit level 04 instead of 05 | 0.000 | 0.000 | 0.000 | **0.000000** |

| Fold 01 control | Geometry | Opening types | Coordination | Score |
| --- | ---: | ---: | ---: | ---: |
| Issued design | 1.000 | 1.000 | 1.000 | **1.000000** |
| Swap two room numbers | 1.000 | 1.000 | 0.929 | **0.975600** |
| Ignore the wall and slider changes | 0.950 | 0.958 | 0.893 | **0.933361** |
| Use the old room schedule | 1.000 | 1.000 | 0.643 | **0.863054** |
| Trace heavy DXF strokes as wall axes | 0.572 | 1.000 | 1.000 | **0.829972** |
| Shift the drawing 80 mm east | 0.565 | 1.000 | 1.000 | **0.826774** |
| Call every dashed opening a door | 1.000 | 0.431 | 1.000 | **0.755282** |
| Reuse the lower plan upstairs | 0.803 | 0.771 | 0.607 | **0.721674** |
| Submit only the lower floor | 0.666 | 0.651 | 0.667 | **0.661366** |

## Compare saved outputs

Give each solver a fresh workspace with just the two staged files for Bay 02, or the [Fold 01 instruction](tasks/fold-01/instruction.md) and its assigned sheets. Keep the checkout and reference answers on the evaluator machine. The [evaluation guide](docs/evaluation.md) covers run manifests, track rules, scoring tolerances, local Parquet and separate Harbor verification.

Bay 02 stays outside Harbor and Parquet. The local Parquet command defaults to Fold 01 and the smoke test. Export the [other three inventories](docs/development.md#publish-a-public-build) separately when building the combined dataset.

### Unranked smoke test

[Sheet 001](tasks/sheet-001/plan.png) checks the scoring setup with three rooms and a [simpler contract](tasks/sheet-001/instruction.md). It contributes **zero** ranking projects. Expect 1.000000 for the reference, 0.916667 for a false door and 0.833333 for swapped numbers.

```sh
python examples/make_controls.py build/smoke
plansetbench compare --gold verifier/sheet-001 build/smoke/*
```
