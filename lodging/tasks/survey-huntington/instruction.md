# Huntington Hotel / angular bays

On page 1, level `01`, use the straight vertical end of the **right** wing. Take the two large rooms with pointed triangular window bays opposite each other across the corridor, immediately above the stair-end rooms. Add the rectangular room directly above each of these two. Trace only the main `Guest` spaces. Stop at the transverse partitions bounding the small service compartments. Include all openings to these compartments and any inter-room connection. Classify bare gaps as `cased`.

For doors and bare gaps, take each jamb at the centre of the short stroke joining the two wall faces. Ignore the swing and leaf. Where the wall axes on opposite sides of an opening differ, join their jambs across the gap.

Include the `Corridor` between these rooms. Close the polygon across the corridor at the upper and lower limits without adding walls or openings there. Keep the diagonal windows on the centre of their frames, extending the facets to meet through the corner piers. Ignore mouldings, column bumps and the thin line outside the walls.

## Registration and deliverables

Each frame gives the displayed page size including margins. Map resized images edge to edge.

Frame: issue.pdf p1 | level 01 | 2597.76x1733.76 pt | 1:192

Use the bottom left of each full displayed page in `issue.pdf` as (0,0), x right and y up. Use 1:192 for the scoped views. Multiply PDF points by 25.4 × 192 / 72 to obtain mm (12.192 mm per native pixel). Retain the margins, scan skew and individual page positions. Round only at the end.

Return two UTF-8 files of at most 1 MiB each, in `/logs/artifacts/` for Harbor. Include each scoped boundary and opening once, including exterior openings.

- `cad.json`: an object with `"units":"mm"` and `floors`, an array of objects with exactly `level` (two-digit string), `walls`, `openings` and `rooms`. Geometry uses integer mm within ±10,000,000.
- `walls`: array of nonzero straight `[x1,y1,x2,y2,width]` wall axes. Meet at axis intersections and break at jambs. Use **120 mm for every width** as a drafting convention regardless of measured thickness.
- `openings`: array of objects with `kind` (`door`, `window`, `cased` or `sliding`) and `span` (`[x1,y1,x2,y2]` between distinct jambs on the wall axis).
- `rooms`: array of objects with a unique local string `id` and a simple `polygon` of 3 to 64 distinct `[x,y]` vertices in boundary order. Follow the wall axes across openings. Do not repeat the first vertex.
- `rooms.csv`: literal header `level,room_id,number,name,finish,area_m2`. Join each polygon by level and local ID. Use `-` for each number, name or finish not requested above. Compute axis area in square metres to two decimals.

PDF scoring checks widths and all CSV fields including `-`. Geometry bands are 35 and 120 mm. Type pairing uses 250 mm and room records 400 mm. Areas must agree within 2% of both your polygon and the reference.

Source: Library of Congress, Prints & Photographs Division, Historic American Buildings Survey, National Park Service. HABS CA-2251, sheets 2, 4 and 14, de Bretteville and Polyzoides. Full 400 dpi survey sheets. Public domain in the United States.