# Four measured drawings form a separate scan group

Each solver receives one complete Library of Congress scan as `sheet.png` and one `instruction.md`. Return the same `cad.json` and `rooms.csv` as for the generated sets. These four projects cover six plans, 146 wall runs, 93 openings and 26 axis polygons. They test reconstruction from archival ink, not schedule reconciliation. Keep `archive` separate from the synthetic Fold `scan` presentation and from the Swiss redrawings.

| Drawing and Library of Congress record | Levels | Rooms | Openings | Matrix evidence beyond computed area |
| --- | --- | ---: | ---: | --- |
| [Gunston Hall, VA-141, sheet 5](https://www.loc.gov/item/va0433/) | First | 5 | 23 | Printed names, including one branching passage |
| [Isaac Potts House, PA-1171, sheet 3](https://www.loc.gov/item/pa0636/) | First | 5 | 16 | Boxed numbers on the hall and adjoining spaces |
| [Monterey Custom House, CA-133, sheet 3](https://www.loc.gov/item/ca0380/) | First and second | 6 | 23 | None. Trace the stippled masonry enclosures, including the separated upper rooms. |
| [John Coyne House, IA-159-AC, sheet 1](https://www.loc.gov/item/ia0238/) | First and second | 10 | 31 | Printed names, including repeated bedrooms |

## The references follow the ink

Measure from the bottom left of the **full PNG**, x right and y up. For a point at column `u`, row `v` measured from the upper left image edge, use \((x,y) = (su,s(H-v))\), where \(H\) is image height and \(s\) is the assigned mm per pixel. Round to integer millimetres. Leave slight skew and separate floor positions intact. The scorer never moves or rescales a submission. These are sheet coordinates, not a stacked building survey.

The [tracings](../authoring/archive.py) record axes, widths, jambs and room boundaries in pixels. Follow the scope in each brief, such as the open paving edge at [Potts](../archive/tasks/archive-potts/instruction.md) and the treatment of unnamed enclosures at [Coyne](../archive/tasks/archive-coyne/instruction.md). Return only scoped features. Extraneous features cost precision. Areas follow the axes, including across doorways, so they differ from net clear dimensions printed on the drawings.

The [ordinary metrics](evaluation.md#scoring) apply with these differences:

- Average geometry F1 at **90 and 200 mm**. The tighter band is about 7 to 9 pixels on these reductions. The second gives partial credit for imprecise jambs and axes. Require positive estimated widths for editable CAD but do not compare thicknesses. Opening classification still uses a 250 mm pairing limit and room records use 400 mm.
- Score only the visible label columns above. Use `-` for unobserved fields, including all finishes. They neither add credit nor reduce it. An area must agree within **6% of the reference tracing and 2% of the submitted polygon**. Even an unlabeled enclosure needs its own correctly linked area. The trusted `issue.json` selects scan scoring, never a solver declaration.
- Average the four project scores within each system and solver track. Never pool them with the 25 coordinated projects. The [full Harbor job](development.md#export-one-harbor-dataset) discovers both groups.

## Run offline

After [setup](../README.md#run-locally), use new destinations. `compare` checks a [run manifest](evaluation.md#compare-saved-runs) with `presentation` set to `archive` and `input_sha256` set to the lowercase SHA-256 of the PNG. `harbor` alone only exports a task. See the [Docker replay](development.md#check-scores-without-inference) for actual execution.

```sh
python authoring/dev_controls.py --archive build/archive-controls
plansetbench compare --gold archive/verifier/archive-potts build/archive-controls/archive-potts/*
plansetbench harbor archive/tasks/archive-potts --gold archive/verifier/archive-potts --out build/single
plansetbench parquet --tasks archive/tasks --verifier archive/verifier --out build/archive
HF_HUB_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1 python - <<'PY'
from datasets import load_dataset
path = 'build/archive/tasks/archive/data/dev.parquet'
rows = load_dataset('parquet', data_files={'dev': path}, split='dev')
assert len(set(rows['task_id'])) == 4
assert all([f['name'] for f in r['files']] == ['sheet.png'] for r in rows)
PY
```

Potts gives **1.000000** for the tracing, **0.843433** for swapped numbers, **0.821454** for a 140 mm eastward shift and **0.711379** for treating windows as doors. `swapped-labels` swaps names on Gunston and Coyne and areas on Monterey. These are saved-answer controls, not model results. Keep `build/archive/verifier/data/dev.parquet`, the source inventory and authoring materials with the evaluator. Restore all three verifier files as for [the PDF split](development.md#load-the-development-split-offline).

## Sources and checks

Credit: Library of Congress, Prints & Photographs Division, Historic American Buildings Survey (HABS), National Park Service. The [inventory](../archive/inventory.csv) records the delineator, date, survey, call number, sheet, direct master URL, TIFF SHA-256 and reduction parameters. The [Library's rights statement](https://wwws.loc.gov/rr/print/res/114_habs.html) covers original measured drawings, and NPS identifies [materials created for HABS as public domain](https://www.nps.gov/subjects/heritagedocumentation/collection.htm). Its [copyright guidance](https://www.nps.gov/subjects/heritagedocumentation/copyright-guidance.htm) explains formal documentation and third-party restrictions. These are original HABS survey sheets with credits in their title blocks, not historical photos or drawings copied into reports.

The Library's 400 dpi bilevel TIFFs carry 2000 digitization dates. The solver PNGs retain the complete sheets, reduced with Lanczos filtering to 8-bit grayscale with no extra metadata, simulated damage or annotations. To rebuild, place the four masters outside the checkout as `va0433.tif`, `pa0636.tif`, `ca0380.tif` and `ia0238.tif`, then run `python authoring/archive.py "$MASTER_DIR"` with the author dependencies. It checks master hashes before decoding, rejects overlaps after rounding and regenerates the solver files, reference files and hashes. Use the stored PNGs and briefs for comparisons.

| Sheet | Assigned mm/px | Graphic scale reading | Independent dimension reading |
| --- | ---: | --- | --- |
| Gunston | 12.2 | 10 ft ≈ 249 px | 60 ft 10 in ≈ 1,525 px |
| Potts | 9.6 | 10 ft ≈ 319 px | 55 ft 8 in ≈ 1,754 px including the oven |
| Monterey | 13.8 | 25 ft ≈ 552 px | 116 ft 8 in ≈ 2,576 px |
| Coyne | 9.6 | 15 ft ≈ 476 px | 20 ft 5 in ≈ 650 px |

All eight readings agree with the assigned scales within 1%. Checks included overlaying the exported geometry on each image, matching label positions to polygons, checking for ink near axes and jambs in the original TIFFs and recalculating areas independently with Shapely. No same-level room pair overlaps in area. These checks catch registration and transcription mistakes but cannot establish as-built accuracy. The tracings still need independent human review. The public drawings may occur in training data, so report development results only.
