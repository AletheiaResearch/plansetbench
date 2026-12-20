# Twelve measured drawings form a separate scan group

Each solver receives one complete Library of Congress scan as `sheet.png` and one `instruction.md`. Return the same `cad.json` and `rooms.csv` as for the generated sets. These **12 projects cover 16 plans, 605 wall segments, 383 openings and 105 axis polygons**. They test reconstruction from archival ink. Keep `archive` separate from the synthetic Fold `scan` presentation and from the Swiss redrawings.

| Drawing and Library of Congress record | Levels | Rooms | Openings | Matrix evidence beyond computed area |
| --- | --- | ---: | ---: | --- |
| [Gunston Hall, VA-141, sheet 5](https://www.loc.gov/item/va0433/) | First | 5 | 23 | Printed names, including one branching passage |
| [Isaac Potts House, PA-1171, sheet 3](https://www.loc.gov/item/pa0636/) | First | 5 | 16 | Boxed numbers on the hall and adjoining spaces |
| [Monterey Custom House, CA-133, sheet 3](https://www.loc.gov/item/ca0380/) | First and second | 6 | 23 | None. Trace the stippled masonry enclosures, including the separated upper rooms. |
| [John Coyne House, IA-159-AC, sheet 1](https://www.loc.gov/item/ia0238/) | First and second | 10 | 31 | Printed names, including repeated bedrooms |
| [Iowa County Courthouse, Dodgeville, WI-28-15, sheet 1](https://www.loc.gov/item/wi0077/) | First and second | 13 | 39 | Script names, repeated offices and vaults, two stair halls |
| [Old Courthouse, Williamsburg, VA-528, sheet 3](https://www.loc.gov/item/va0632/) | First | 7 | 22 | Named rooms around the courtroom, excluding the unlabeled lobby |
| [Gallipolis Post Office, OH-633, sheet 1](https://www.loc.gov/item/oh0239/) | First | 5 | 17 | Circled A through E as room numbers, with a partition through the chimney |
| [Vermilion Life Saving Station, MI-446, sheet 2](https://www.loc.gov/item/mi0716/) | First | 10 | 28 | Names including additions, distinct from the historical notes on infilled openings |
| [Matheson House, FL-395, sheet 2](https://www.loc.gov/item/fl0355/) | First | 10 | 37 | Names including bedroom digits, repeated baths and two foyers |
| [Iolani Barracks, HI-3, sheet 2](https://www.loc.gov/item/hi0046/) | First | 14 | 56 | Names including quoted hall letters, tower rooms and repeated supply rooms |
| [Southern Pacific Railroad Depot, Hearne, TX-269, sheet 2](https://www.loc.gov/item/tx0547/) | First | 9 | 39 | Names along oblique partitions, including historical labels for segregated waiting rooms |
| [Lawrence County Courthouse, Moulton, AL-310, sheet 2](https://www.loc.gov/item/al0274/) | First and second | 11 | 52 | Names including paired vaults and witness rooms, excluding door tags |

## The references follow the ink

Measure from the bottom left of the **full PNG**, x right and y up. For a point at column `u`, row `v` measured from the upper left image edge, use \((x,y) = (su,s(H-v))\), where \(H\) is image height and \(s\) is the assigned mm per pixel. Round to integer millimetres. Leave slight skew and separate floor positions intact. The scorer never moves or rescales a submission. These are sheet coordinates, not a stacked building survey.

The [tracings](../authoring/archive.py) record axes, widths, jambs and room boundaries in pixels. Follow the scope in each brief, such as the open paving edge at [Potts](../archive/tasks/archive-potts/instruction.md) and the treatment of unnamed enclosures at [Coyne](../archive/tasks/archive-coyne/instruction.md). Return only scoped features. Extraneous features cost precision. Areas follow the axes, including across doorways, so they differ from net clear dimensions printed on the drawings.

The [ordinary metrics](evaluation.md#scoring) apply with these differences:

- Average geometry F1 at **90 and 200 mm**. The tighter band is about 6 to 11 pixels on these reductions. The second gives partial credit for imprecise jambs and axes. Require positive estimated widths for editable CAD but do not compare thicknesses. Opening classification still uses a 250 mm pairing limit and room records use 400 mm.
- Score only the visible label columns above. Use `-` for unobserved fields, including all finishes. They neither add credit nor reduce it. An area must agree within **6% of the reference tracing and 2% of the submitted polygon**. Even an unlabeled enclosure needs its own correctly linked area. The trusted `issue.json` selects scan scoring, never a solver declaration.
- Report the 12-project diagnostic alongside the [full project-weighted mean](development.md#export-one-harbor-dataset). Each archive project contributes one vote to that mean. The three hotel PNGs use the same tolerances but have their own category. For comparisons to the pilot, the first four scans, briefs and references are unchanged.

## Run offline

After [setup](../README.md#run-locally), use new destinations. `compare` checks a [run manifest](evaluation.md#compare-saved-runs) with `presentation` set to `archive` and `input_sha256` set to the lowercase SHA-256 of the PNG. `harbor` alone only exports a task. See the [Docker replay](development.md#check-scores-without-inference) for actual execution.

```sh
python authoring/dev_controls.py --archive build/archive-controls
for gold in archive/verifier/*; do
    plansetbench compare --gold "$gold" "build/archive-controls/${gold##*/}"/*
done
plansetbench harbor archive/tasks/archive-potts --gold archive/verifier/archive-potts --out build/single
plansetbench parquet --tasks archive/tasks --verifier archive/verifier --out build/archive
HF_HUB_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1 python - <<'PY'
from datasets import load_dataset
path = 'build/archive/tasks/archive/data/dev.parquet'
rows = load_dataset('parquet', data_files={'dev': path}, split='dev')
assert len(rows) == len(set(rows['task_id'])) == 12
assert all([f['name'] for f in r['files']] == ['sheet.png'] for r in rows)
PY
```

All 12 saved tracings score **1.000000**. Swapping two labels scores 0.843433 to 0.949914, shifting the drawing 140 mm east scores 0.817333 to 0.832994 and calling all windows doors scores 0.641629 to 0.866239. `swapped-labels` swaps numbers on Potts and Gallipolis, areas on Monterey and names elsewhere. These controls do not measure model performance.

Keep `build/archive/verifier/data/dev.parquet`, the source inventory and authoring materials with the evaluator. Restore all three verifier files as for [the PDF split](development.md#load-the-development-split-offline).

## Sources and checks

Credit: Library of Congress, Prints & Photographs Division, Historic American Buildings Survey (HABS), National Park Service. The [inventory](../archive/inventory.csv) records the delineator, date, survey, call number, sheet, direct master URL, TIFF SHA-256 and reduction parameters. The [Library's rights statement](https://wwws.loc.gov/rr/print/res/114_habs.html) covers original measured drawings, and NPS identifies [materials created for HABS as public domain](https://www.nps.gov/subjects/heritagedocumentation/collection.htm). Its [copyright guidance](https://www.nps.gov/subjects/heritagedocumentation/copyright-guidance.htm) explains formal documentation and third-party restrictions. These are original HABS survey sheets with credits in their title blocks, not historical photos or drawings copied into reports.

The [Hearne title sheet](https://tile.loc.gov/storage-services/master/pnp/habshaer/tx/tx0500/tx0547/sheet/00001a.tif) dates the cooperative survey to 1979–1980. The [Moulton title sheet](https://tile.loc.gov/storage-services/master/pnp/habshaer/al/al0200/al0274/sheet/00000a.tif) dates the drawings to 1935. The Library's 400 dpi bilevel TIFFs carry digitization dates of 2000 except Matheson (2004) and Vermilion (2008). Each PNG retains the complete sheet, reduced with Lanczos filtering to 8-bit grayscale with no extra metadata, simulated damage or annotations.

To rebuild, download each inventory `master_url` outside the checkout. Name the TIFF after the record directory immediately before `/sheet/`, for example `wi0077.tif`. Run `python authoring/archive.py "$MASTER_DIR"` with the author dependencies. It checks master hashes before decoding, rejects overlaps after rounding and regenerates the solver files, reference files and hashes. Use the stored PNGs and briefs for comparisons.

| Sheet | Assigned mm/px | Graphic scale reading | Dimension or second scale reading |
| --- | ---: | --- | --- |
| Gunston | 12.2 | 10 ft ≈ 249 px | 60 ft 10 in ≈ 1,525 px |
| Potts | 9.6 | 10 ft ≈ 319 px | 55 ft 8 in ≈ 1,754 px including the oven |
| Monterey | 13.8 | 25 ft ≈ 552 px | 116 ft 8 in ≈ 2,576 px |
| Coyne | 9.6 | 15 ft ≈ 476 px | 20 ft 5 in ≈ 650 px |
| Dodgeville | 13.85 | 30 ft ≈ 663 px | 42 ft ≈ 920 px |
| Williamsburg | 12.25 | 10 ft ≈ 250 px | 61 ft 4 in ≈ 1,532 px |
| Gallipolis | 7.9 | 15 ft ≈ 580 px | 27 ft 1 in ≈ 1,040 px |
| Vermilion | 8.13 | 8 ft ≈ 300 px | 31 ft 9 in ≈ 1,192 px |
| Matheson | 10.0 | 8 ft ≈ 245 px | 39 ft 8 in ≈ 1,203 px |
| Iolani | 14.35 | 25 ft ≈ 532 px | 102 ft 2 in ≈ 2,170 px |
| Hearne | 10.74 | 10 ft ≈ 283 px | 3 m ≈ 281 px on the metric bar |
| Moulton | 13.9 | 24 ft ≈ 529 px | 54 ft ≈ 1,184 px |

All 24 readings agree with the assigned scales within 1%. Hearne lacks a written building dimension. Its printed 1:48 scale at 400 dpi also gives 10.74 mm/px after reduction from 14,434 to 4,096 pixels wide.

Checks included inspecting the exported axes, jambs and labeled polygons over each plan, sampling the TIFFs for nearby ink and recalculating areas independently with Shapely. No same-level room pair overlaps in area. At stepped openings such as Dodgeville's entrance, the reference projects the narrow throat onto the wall axis. Measuring the wider exterior gap would shift both jambs.

The references describe the drawings, not necessarily a single historical condition. For example, Vermilion's surveyors rectified the plan and Iolani pairs rebuilt walls with earlier uses. **Independent human review is still needed.** Public drawings may occur in training data, so report development results only.
