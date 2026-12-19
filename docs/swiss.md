# Swiss Dwellings: 40 floors from 40 sites

Each `swiss-*` project pairs a five-sheet issue with a [solver brief](../development/tasks/swiss-taper/instruction.md). **The residential geometry comes from real buildings. The sheets, room keys, numbers, finishes and field changes are generated.** The eight pilot issues retain their original files. The 32 additions use different sites, buildings, plans and floors.

## Read one issue

Try [Taper](../development/tasks/swiss-taper/issue.pdf) for a narrow, oblique plan, [Half Round](../development/tasks/swiss-half-round/issue.pdf) for curved outdoor limits or [Linear Stack](../development/tasks/swiss-linear-stack/issue.pdf) for 28 keyed spaces and a scanned register. Page order varies. Four pages contain vector linework. The fifth is a simulated field copy of A601 or D510.

Trace solid wall axes and openings on A101. Measure keyed net regions on I201, including outdoor spaces. Standardized wall widths do not determine those limits. Use the keys to join the A601 tender register to the plan, read the details on D510 and apply the SI03 changes. Exchange the two specified numbers without moving the rooms. Use the survey grid to report `cad.json` and `rooms.csv` in the [development contract](development.md#check-scores-without-inference).

Give solvers only their assigned PDF and brief. To check saved answers on the evaluator after [setup](../README.md#run-locally), use a fresh directory:

```sh
python authoring/dev_controls.py build/swiss-controls
plansetbench compare --gold development/verifier/swiss-taper build/swiss-controls/swiss-taper/*
pytest -q tests/test_swiss.py
```

Taper scores **1.000000** for the issued design, **0.893904** for swapping two room numbers and **0.829827** for copying the tender register. Geometry stays perfect in both negative controls. The [Docker oracle procedure](development.md#check-scores-without-inference) replays saved files in Harbor. Exporting a task alone does not run it. Neither check measures a model.

## What the 32 additions cover

The 160 sheets cover 519 keyed spaces, 2,457 solid wall runs, 498 doors and 428 windows. The plans range from 7 to 28 spaces and 64.31 to 383.54 m² of keyed area, including outdoor regions. Density ranges from 3.91 to 12.37 spaces per 100 m². SI03 revises 136 finishes. Fourteen issues flatten A601 and eighteen flatten D510.

The [inventory](../development/inventory.csv) records each source tuple. The [converter](../authoring/swiss.py) checks site, building, plan and floor IDs separately against the local exclusions. All 40 selections pass all four checks. For the additions, we also compared room masks against one another, the pilot and the 48 exclusions. We aligned each floor to the long side of its minimum bounding rectangle, scaled it uniformly and compared room overlap under rotations and reflections. The [offline tests](../tests/test_swiss.py) check for repeated layouts using normalized room areas and centroid distances, check for intersecting interiors and recalculate areas. These checks cannot rule out prior exposure to the public source. Report development scores separately from blind trials.

## Attribution and modifications

[Swiss Dwellings v3.0.0](https://doi.org/10.5281/zenodo.7788422) by Matthias Standfest, Michael Franzen, Yvonne Schröder, Luis Gonzalez Medina, Yarilo Villanueva Hernandez, Jan Hendrik Buck, Yen-Ling Tan, Milena Niedzwiecka and Rachele Colmegna (Archilyse AG), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Retain this credit with the adapted tasks and references.

The [rebuild procedure](development.md#provenance-and-limitations) checks the source archive and reads only `geometries.csv`. It converts site-local metres to floor-local millimetres, simplifies net boundaries, fits axes, normalizes widths and cuts out opening spans. Adjacent units can describe different lengths of one party wall. For the additions only, we merge overlapping runs of the same width on a common axis, allowing 1.5 mm for coordinate rounding. This removes 231 redundant runs without bridging doorways. The source archive and private exclusions are unnecessary for scoring and stay outside the exports.
