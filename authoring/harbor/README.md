# PlanSetBench

Can a system reconstruct a building when the drawings disagree? Each trial asks for editable wall axes, openings and room polygons in `cad.json`, plus a `rooms.csv` register linked to those polygons. The verifier checks both the geometry and whether the two files agree.

PlanSetBench v0.4.0 covers **119 trials across 114 projects**. Each system sees 88 generated PDF sets, six presentations of Fold 01, 12 archival sheets, 12 hotel properties and one renovation control. The [source repository](https://github.com/aletheiaresearch/plansetbench/tree/v0.4.0) includes the reference answers. For solver inputs alone, use [Hugging Face](https://huggingface.co/datasets/AletheiaResearch/plansetbench), which also includes an unranked smoke test.

## Run with Harbor

Check discovery without running a model:

```sh
harbor run -d aletheia/plansetbench@v0.4.0 -e docker -a nop --dry-run
```

For evaluation, follow the [agent guide](https://github.com/aletheiaresearch/plansetbench/blob/main/docs/harbor-agents.md). Give the solver only the assigned brief and files in `/app`. Write both outputs to `/logs/artifacts/`. The separate verifier contains public reference answers, so never give the solver access to the task directory.

## Count each project once

Average the six Fold presentations first. Take the mean of that project and the other 113 projects. Withhold it until all [119 trials](https://github.com/aletheiaresearch/plansetbench/blob/v0.4.0/src/plansetbench/ranked.csv) are accounted for. Harbor's raw trial mean gives Fold six votes. Report category diagnostics alongside the overall mean and distinguish vision models, agents and pipelines.

The [scoring rules](https://github.com/aletheiaresearch/plansetbench/blob/v0.4.0/docs/evaluation.md) retain 35/120 mm tolerances for Fold and PDF sets, and 90/200 mm for archival and hotel PNGs. Hotel PDFs and the renovation use 120 mm nominal wall widths. The hotel reference traces have undergone machine cross-checks but lack human sign-off. These are public development tasks.

## Sources

Forty projects adapt [Swiss Dwellings v3.0.0](https://doi.org/10.5281/zenodo.7788422) by Matthias Standfest, Michael Franzen, Yvonne Schröder, Luis Gonzalez Medina, Yarilo Villanueva Hernandez, Jan Hendrik Buck, Yen-Ling Tan, Milena Niedzwiecka and Rachele Colmegna (Archilyse AG), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We simplified geometry, normalized wall widths and added schematic openings, room identifiers, finishes and revisions. Preserve the credit with the adaptations.

The [12 archived sheets](https://github.com/aletheiaresearch/plansetbench/blob/v0.4.0/docs/archive.md) and nine hotel survey PDFs come from the Library of Congress, Prints and Photographs Division, Historic American Buildings Survey, National Park Service. Crater Lake Lodge uses National Park Service drawings. The renovation uses US Army Corps of Engineers drawings. Each brief credits its sources.

[Thames](https://doi.org/10.5284/1143083) and [Montrose](https://doi.org/10.5284/1118605) adapt reports by Peter Wardle and Colin Lacey, © The Historic Environment Consultancy, via Archaeology Data Service, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We rendered, cropped and traced these drawings and rearranged Montrose records. See [credits and limitations](https://github.com/aletheiaresearch/plansetbench/blob/v0.4.0/docs/lodging.md). The [Apache 2.0 license](https://github.com/aletheiaresearch/plansetbench/blob/v0.4.0/LICENSE) covers the original code and synthetic work.
