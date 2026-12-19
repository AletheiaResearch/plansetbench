# PlanSetBench

Can a system reconstruct a building when the drawings disagree? Each trial asks for editable wall axes, openings and room polygons in `cad.json`, plus a `rooms.csv` register linked to those polygons. The verifier checks both the geometry and whether the two files agree.

This public development benchmark covers **34 trials across 29 projects**. The [source repository](https://github.com/aletheiaresearch/plansetbench) includes the reference answers. For solver inputs alone, use [Hugging Face](https://huggingface.co/datasets/AletheiaResearch/plansetbench), which also includes an unranked smoke test.

## Run with Harbor

Check discovery without running a model:

```sh
harbor run -d aletheia/plansetbench -e docker -a nop --dry-run
```

For evaluation, follow the [agent guide](https://github.com/aletheiaresearch/plansetbench/blob/main/docs/harbor-agents.md). Give the solver only the assigned brief and files in `/app`. Write both outputs to `/logs/artifacts/`. The separate verifier contains public reference answers, so never give the solver access to the task directory.

## Report two scores

- **Coordinated drawings:** Average the six presentations of Fold 01 first, then average that score with the 24 five-sheet PDF projects. Each project counts once.
- **Archival scans:** Average the four survey drawings separately. They use different geometric tolerances and omit fields the drawings do not show.

Harbor's raw trial mean mixes the groups and counts Fold six times. Report vision models, tool-using agents and pipelines separately. See the [scoring rules](https://github.com/aletheiaresearch/plansetbench/blob/main/docs/evaluation.md).

## Sources

Eight projects adapt [Swiss Dwellings v3.0.0](https://doi.org/10.5281/zenodo.7788422) by Matthias Standfest, Michael Franzen, Yvonne Schröder, Luis Gonzalez Medina, Yarilo Villanueva Hernandez, Jan Hendrik Buck, Yen-Ling Tan, Milena Niedzwiecka and Rachele Colmegna (Archilyse AG), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We simplified geometry, normalized wall widths and added schematic openings, room identifiers, finishes and revisions. Preserve the credit with the adaptations.

The [four scans](https://github.com/aletheiaresearch/plansetbench/blob/main/docs/archive.md) come from the Library of Congress, Prints and Photographs Division, Historic American Buildings Survey, National Park Service. Each brief credits the original drawing. We reduced the full sheets to grayscale PNGs. The [Apache 2.0 license](https://github.com/aletheiaresearch/plansetbench/blob/main/LICENSE) covers the original code and synthetic work.
