# The National / Scott’s Hotel / upper rooms

Use the upper row of rooms 407 through 413 on page 2 (`04`) and rooms 508 through 513 on page 3 (`05`). Keep the recessed entrance at the fire escape. Ignore projections for chimneys, brick hearths, trim and pilasters. Use the main wall faces, including plaster, and the full masonry openings between hatched piers. Ignore bricked-up openings. A casement swing at an exterior window is not a door. Take door spans from the plan jambs, not scheduled leaf sizes.

Use the printed numbers and the name `Room`. For `finish`, combine the floor material noun from the plan note with the entry door TYPE and TRIM from the schedule on page 4. Join these three uppercase values with `/` and no spaces. Use the circled door mark to look up each entry. The type I is a letter.

## Registration and deliverables

Each frame gives the displayed page size including margins. Map resized images edge to edge.

Frame: issue.pdf p2 | level 04 | 1674x1365.12 pt | 1:64
Frame: issue.pdf p3 | level 05 | 1674x1365.12 pt | 1:64

Use the bottom left of each full displayed page in `issue.pdf` as (0,0), x right and y up. Use 1:64 for the scoped views. Multiply PDF points by 25.4 × 64 / 72 to obtain mm (4.064 mm per native pixel). Retain the margins, scan skew and individual page positions. Round only at the end.

Return two UTF-8 files of at most 1 MiB each, in `/logs/artifacts/` for Harbor. Include each scoped boundary and opening once, including exterior openings.

- `cad.json`: an object with `"units":"mm"` and `floors`, an array of objects with exactly `level` (two-digit string), `walls`, `openings` and `rooms`. Geometry uses integer mm within ±10,000,000.
- `walls`: array of nonzero straight `[x1,y1,x2,y2,width]` wall axes. Meet at axis intersections and break at jambs. Use **120 mm for every width** as a drafting convention regardless of measured thickness.
- `openings`: array of objects with `kind` (`door`, `window`, `cased` or `sliding`) and `span` (`[x1,y1,x2,y2]` between distinct jambs on the wall axis).
- `rooms`: array of objects with a unique local string `id` and a simple `polygon` of 3 to 64 distinct `[x,y]` vertices in boundary order. Follow the wall axes across openings. Do not repeat the first vertex.
- `rooms.csv`: literal header `level,room_id,number,name,finish,area_m2`. Join each polygon by level and local ID. Use `-` for each number, name or finish not requested above. Compute axis area in square metres to two decimals.

PDF scoring checks widths and all CSV fields including `-`. Geometry bands are 35 and 120 mm. Type pairing uses 250 mm and room records 400 mm. Areas must agree within 2% of both your polygon and the reference.

Source: Library of Congress, Prints & Photographs Division, Historic American Buildings Survey, National Park Service. HABS MO-1131, sheets 4, 5, 6, 9 and 15, 1940 Public Works Administration Program FP 498-A. Full 400 dpi survey sheets. Public domain in the United States.