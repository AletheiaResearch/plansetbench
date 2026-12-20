# Evaluate a complete PDF locally

The solver gets **the original PDF and a reviewed instruction**. The evaluator keeps the path, checksum, selected pages and views, exclusions, CAD and room labels. Only the deliverables are scored. Page selection affects the reconstruction but earns no separate points.

## Start with the synthetic issue

From the repository root after [setup](../README.md#run-locally), use a new directory for each command that writes files:

```sh
plansetbench packet verifier/bay-02
plansetbench packet verifier/bay-02 --out build/inputs
cmp examples/bay-02/packet.pdf build/inputs/packet.pdf
python authoring/bay_controls.py build/answers
plansetbench score --gold verifier/bay-02 build/answers/base-schedule
plansetbench compare --gold verifier/bay-02 build/answers/*
```

Only `build/inputs` goes into an isolated solver environment. Keep the repository, preview images, controls, results and verifier inaccessible. The CLI stages files; it does not sandbox the solver. Save the returned `cad.json` and `rooms.csv` unchanged. Read the [reference brief](../verifier/bay-02/instruction.md) for the building format and the [scoring rules](evaluation.md#scoring) for tolerances.

Bay 02 is an original exercise. The [generator](../authoring/packet.py) draws the sheets, including the stroke lettering, and renders its own tiled underlay and faded record print. The [unit design](../authoring/bays.py) drives the plan and issued takeoff. With the author dependencies installed, `python authoring/packet.py` overwrites the example PDF, [view record](../verifier/bay-02/packet.json) and two answers. Use the checked-in bytes for comparisons. The damaged record print depicts another floor. This exercise tests selection and coordination, not reconstruction from a scan alone.

## Prepare a private case outside Git

Use only material you have permission to process locally and disclose **in full** to the intended solver. Review every sheet, metadata, annotations, layers and embedded content before intake. The CLI rejects encrypted PDFs and standard file attachments. It cannot certify rights, anonymize an original, detect every hidden object or review your brief. If the file contains restricted content, answer annotations or embedded CAD, leave it out. Never send private material to remote inference, tracing, datasets or hosted runners.

On an authorized offline machine, keep the original read-only. Create an evaluator directory such as `cases/local-01` outside any checkout. Keep the input, case, solver directory, outputs, caches and logs in private storage. Use an opaque case ID and system name because they appear in reports. Install the `packet` extra for a standalone CLI, or use `uv sync --locked` in the development checkout.

The case contains four files:

1. `instruction.md` describes the target level, scope, recoverable coordinate frame, room and area conventions, and deliverables. Review it for names, answers, page indices and crop hints. Only this file and the source PDF go to the solver.
2. `cad.json` and `rooms.csv` are independently reviewed labels in the building contract. Use a two-digit level and one linked row for each scored polygon.
3. `packet.json` records the original file and private evidence. Replace the placeholder with the lowercase digest from `sha256sum` on the original. Set `cleared-local` only after review. `original-synthetic` is for authored examples, never private drawings.

```json
{
  "rights": "cleared-local",
  "source": "../../originals/issue.pdf",
  "sha256": "<64 lowercase hex characters>",
  "views": [
    {"page": 2, "label": "overall plan", "box": [0.08, 0.2, 0.92, 0.81]},
    {"page": 3, "label": "finish schedule", "box": [0, 0, 1, 1]}
  ],
  "unscored": [
    {"level": "01", "bounds_mm": [3000, 4000, 6200, 7500], "reason": "unverified existing shaft"}
  ]
}
```

`source` is a local path, absolute or relative to the case directory. Each view records a **one-based PDF page** and `[left, top, right, bottom]` as fractions of the displayed page after rotation, measured from the top left. Include evidence for revisions and schedules as well as geometry. The verifier validates page ranges and rectangles without cropping or rewriting the source. Reviewers must confirm that the boxes support the labels.

`unscored` is explicit, even when empty (`[]`). Use `[xmin, ymin, xmax, ymax]` in building millimetres on the named level, independent of the PDF boxes. Declare exclusions before runs. The scorer subtracts each rectangle's interior from wall axes on **both** sides, preserving shared boundary walls and openings. It ignores openings entirely inside a rectangle and rooms wholly within one rectangle, including their linked rows. A crossing opening or room remains scored in full. Use masks aligned to whole rooms. Do not use them to remove part of a scored room. Bay 02 excludes service and circulation areas while retaining guest unit boundaries.

## Stage and compare

```sh
case_dir="$HOME/private/cases/local-01"
plansetbench packet "$case_dir" --out "$HOME/private/inputs/trial-01"
plansetbench score --gold "$case_dir" "$HOME/private/runs/trial-01"
plansetbench compare --gold "$case_dir" "$HOME/private/runs/"*
```

Run the first command before the trial. Mount only its fresh output directory read-only into an isolated offline solver. The CLI names the files `packet.pdf` and `instruction.md`. It refuses private source, case and staging paths under Git worktrees. The Harbor and Parquet exporters reject packet directories, including the synthetic example.

After the trial the evaluator adds `run.json` beside the two outputs for `compare`. Copy `input_sha256` from the intake result. Keep [tracks and budgets](evaluation.md#compare-saved-runs) separate. Use one `packet` run per system per case. Never pool two distinct source revisions under a single ID.

```json
{"version":"0.4.0","task_id":"local-01","presentation":"packet","input_sha256":"<verified digest>","track":"agent","system":"reader@1"}
```

Both scoring commands recheck the original PDF. Comparison also checks each run's declared checksum. Freeze the instruction, view record, labels and exclusions alongside the original because its hash covers PDF bytes only.
