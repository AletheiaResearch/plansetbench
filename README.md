![PlanSetBench](brand/banner.png)

**Can a system reconstruct a building when the drawings disagree?** PlanSetBench scores editable CAD and a linked room matrix. It reports results separately for vision models, tool-using agents and full pipelines.

[Run locally](#run-locally) · [Output contract](tasks/fold-01/instruction.md) · [Scoring](docs/evaluation.md#scoring) · [Harbor](docs/evaluation.md#harbor) · [Hugging Face Datasets](docs/evaluation.md#hugging-face-datasets)

## Fold 01 · Two floors, four sheets, one building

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
python authoring/controls.py build/runs
plansetbench score --gold verifier/fold-01 build/runs/dash-is-door
plansetbench compare --gold verifier/fold-01 build/runs/* > build/comparison.json
pytest -q
```

These **saved-answer controls** start from the issued design and introduce specific mistakes. They check the scorer. They do not measure any model's ability to read the drawings.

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

Give each solver the [instruction](tasks/fold-01/instruction.md) and only its assigned sheets in a fresh workspace. Keep the checkout and reference answers on the evaluator machine. The [evaluation guide](docs/evaluation.md) covers run manifests, track rules, scoring tolerances, local Parquet and separate Harbor verification.

**v0.2.0 is a private synthetic pilot.** Fold 01 counts as one project across all six presentations. A project score requires all six runs. A blind comparison still needs independently reviewed, unseen buildings and real solver trials. The benchmark uses no client drawings or proprietary engine code.

### Unranked smoke test

[Sheet 001](tasks/sheet-001/plan.png) checks the scoring setup with three rooms and a [simpler contract](tasks/sheet-001/instruction.md). It contributes **zero** ranking projects. Expect 1.000000 for the reference, 0.916667 for a false door and 0.833333 for swapped numbers.

```sh
python examples/make_controls.py build/smoke
plansetbench compare --gold verifier/sheet-001 build/smoke/*
```
