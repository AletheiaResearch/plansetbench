# Twelve hotel properties and a renovation control

The [inventory](../lodging/inventory.csv) covers 38 sheets and 17 levels. The 13 projects contribute one vote each to the [full benchmark](development.md#export-one-harbor-dataset). Keep the renovation out of hotel-only diagnostics. These are scoped reconstructions, so tracing every visible room can reduce precision.

| Category | Projects | What to reconstruct |
| --- | ---: | --- |
| `hotel-pdf` | 9 | Survey drawings with plan, detail, elevation and schedule sheets. [Dennis](../lodging/tasks/original-dennis/instruction.md) puts two levels on one page. [New National](../lodging/tasks/survey-new-national/instruction.md) requires a schedule on another page. Tampa Bay shows the hotel in university use. |
| `hotel-scan` | 3 | [Crater Lake](../lodging/tasks/lodging-crater/instruction.md) contrasts the survey with a proposal. [Montrose](../lodging/tasks/lodging-montrose/instruction.md) repeats IDs across floors. [Thames](../lodging/tasks/lodging-thames/instruction.md) separates bedrooms from bathrooms with letter suffixes. |
| `renovation` | 1 | A [vector PDF](../lodging/tasks/original-renovation/instruction.md) with a staff core and a separate finish schedule tests whether a solver can join native plan geometry to records. |

## Use the frame in the brief

For PDFs, use the displayed page after rotation, with the lower left corner as the origin. Keep all margins, including when the brief identifies one band of the page. Convert points to millimetres using the stated drawing scale. For PNGs, follow the specified panel origin and millimetres per pixel. Montrose has two independent origins. Retain the tilt of the ink and round only after converting to millimetres.

The ten PDFs use the `development` presentation and [35/120 mm bands](evaluation.md#scoring). Every submitted wall must use the specified nominal **120 mm** width. This is a drafting convention, unrelated to the measured thickness of a particular partition. Keep measured values in the source CAD. The three PNGs use the `archive` presentation and [90/200 mm bands](archive.md#the-references-follow-the-ink). Widths must be positive but do not affect their scores. The `presentation` field selects the contract, while `category` identifies the diagnostic group.

## Reference limits

The reference authors compared independent machine traces and rechecked disagreements against the source drawings. **No human has signed off on the tracings.** Small dormer returns at Dennis, repeated window divisions at Wonderland and outlined jambs at Huntington remain sensitive to interpretation. At Huntington measure to the centre of the short wall-end stroke. At Montrose the second-floor Room 7 bathroom opening is sliding: plate 150 in the source report shows the panel, recessed pull and track. The Thames and Montrose scales are nominal. These labels describe the drawing, not surveyed physical dimensions.

## Sources and reuse

The [PDF source list](../lodging/sources/pdf-masters.csv) and [scan source list](../lodging/sources/scan-masters.csv) give master URLs and SHA-256 digests. Keep each brief's credit with the drawing. Exclude the entire source building and its derivatives from training, including alternate pages, crops, traces and schedules.

- Nine hotel surveys: Library of Congress, Prints & Photographs Division, Historic American Buildings Survey, National Park Service. We assembled the credited [formal survey drawings](https://www.nps.gov/subjects/heritagedocumentation/copyright-guidance.htm) into PDF sets.
- Crater Lake Lodge: National Park Service, Denver Service Center, 1982. We cropped and arranged selected plans and records. Renovation: US Army Corps of Engineers, Fort Worth District, W9126G21B0007, January 2020. We selected five original pages. The US public-domain assessment covers the selected federal works only.
- [Thames Hotel](https://doi.org/10.5284/1143083): Peter Wardle and Colin Lacey, *Level 3 Building Recording of Thames Hotel* (2016), figure 5. © The Historic Environment Consultancy, via Archaeology Data Service, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Rendered, cropped and traced.
- [Montrose Hotel](https://doi.org/10.5284/1118605): Peter Wardle and Colin Lacey, *Level 3 Building Recording of Montrose Hotel* (2017), figures 10–11 and selected room records. © The Historic Environment Consultancy, via Archaeology Data Service, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Rendered, cropped, enlarged, rearranged and traced.
