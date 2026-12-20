# The Blenheim Hotel / paired service strips

Use the lower plan on page 2, level `05`. Take the two rows of rooms numbered 570 through 573 and 555 through 558, including the intervening bath and closet strips and the corridor between the rows. Give each numbered space its printed number. Give each bath the printed name `B`, each small cupboard next to the hall the name `Closet` and the hall `Corridor`. Join the two cut points at each end of the corridor for its polygon only.

Follow the centres of the solid black walls straight through column bumps. Ignore the fine projections outside the window bands. Count each gap between black piers as one window, including the bath lights. Treat folding closet leaves as doors. Count opposed swings in one opening once. Include connections even to rooms outside the selected range.

## Registration and deliverables

Each frame gives the displayed page size including margins. Map resized images edge to edge.

Frame: issue.pdf p2 | level 05 | 2607.84x1733.76 pt | 1:192

Use the bottom left of each full displayed page in `issue.pdf` as (0,0), x right and y up. Use 1:192 for the scoped views. Multiply PDF points by 25.4 × 192 / 72 to obtain mm (12.192 mm per native pixel). Retain the margins, scan skew and individual page positions. Round only at the end.

Return two UTF-8 files of at most 1 MiB each, in `/logs/artifacts/` for Harbor. Include each scoped boundary and opening once, including exterior openings.

- `cad.json`: an object with `"units":"mm"` and `floors`, an array of objects with exactly `level` (two-digit string), `walls`, `openings` and `rooms`. Geometry uses integer mm within ±10,000,000.
- `walls`: array of nonzero straight `[x1,y1,x2,y2,width]` wall axes. Meet at axis intersections and break at jambs. Use **120 mm for every width** as a drafting convention regardless of measured thickness.
- `openings`: array of objects with `kind` (`door`, `window`, `cased` or `sliding`) and `span` (`[x1,y1,x2,y2]` between distinct jambs on the wall axis).
- `rooms`: array of objects with a unique local string `id` and a simple `polygon` of 3 to 64 distinct `[x,y]` vertices in boundary order. Follow the wall axes across openings. Do not repeat the first vertex.
- `rooms.csv`: literal header `level,room_id,number,name,finish,area_m2`. Join each polygon by level and local ID. Use `-` for each number, name or finish not requested above. Compute axis area in square metres to two decimals.

PDF scoring checks widths and all CSV fields including `-`. Geometry bands are 35 and 120 mm. Type pairing uses 250 mm and room records 400 mm. Areas must agree within 2% of both your polygon and the reference.

Source: Library of Congress, Prints & Photographs Division, Historic American Buildings Survey, National Park Service. HABS NJ-864, sheets 4, 5 and 9, Robert E. Clarke, Office of John Milner Associates. Full 400 dpi survey sheets. Public domain in the United States.