# Hotel San Diego / room connections

On pages 2 and 3 trace the three suites nearest the top along the far right exterior, beginning at the corner, on levels `05` and `06`. Include private baths, closets and entry space within each suite. Ignore subdivisions and openings internal to it. Exclude the corridor and service pockets between baths, including the narrow pocket without a door. Follow the small steps at these pockets, carrying each adjoining wall axis straight through columns. Use the hatched wall axis across exterior windows. Include connections even to rooms outside the scope. Two swings in the same opening count once.

Use the printed room numbers. For `finish`, transcribe just the material noun (`CARPET`, `VINYL` or `TILE`) for a floor keynote placed directly in the main sleeping space without a leader. Ignore leaders to other elements. Do not propagate a typical finish. Use `-` if unmarked. The dimension strings govern scale here, not the graphic bar.

## Registration and deliverables

Each frame gives the displayed page size including margins. Map resized images edge to edge.

Frame: issue.pdf p2 | level 05 | 2590.74x1745.28 pt | 1:128
Frame: issue.pdf p3 | level 06 | 2590.74x1745.28 pt | 1:128

Use `issue.pdf`. Take the **bottom left of each full displayed page** after PDF rotation as (0,0), x right and y up. Use 1:128, i.e. multiply PDF points by 25.4 × 128 / 72 to obtain mm (8.128 mm per pixel at 400 dpi, before rounding). Follow the ink including small skew. Do not deskew, trim margins, align to north or stack plans over one another.

Return only scoped boundaries and openings, once each. Write two UTF-8 files of at most 1 MiB each, in `/logs/artifacts/` for Harbor.

- `cad.json`: an object with `"units":"mm"` and `floors`, an array of objects with exactly `level` (two-digit string), `walls`, `openings` and `rooms`. Geometry uses integer mm within ±10,000,000. Round once at the end.
- `walls`: array of straight nonzero `[x1,y1,x2,y2,width]` axis segments. Meet at axis intersections and break at jambs. Use **120 mm for every width** as a drafting convention, regardless of printed thickness.
- `openings`: array of objects with `kind` (`door`, `window`, `cased` or `sliding`) and `span` (`[x1,y1,x2,y2]` between distinct jambs on the wall axis). Include exterior openings. Count a double door once.
- `rooms`: array of objects with a unique local string `id` and a simple `polygon` of 3 to 64 distinct `[x,y]` vertices in boundary order. Follow axes across openings. Do not repeat the first vertex.
- `rooms.csv`: literal header `level,room_id,number,name,finish,area_m2`. Join each polygon by level and local ID. Use `-` for every field among number, name and finish not requested above. Compute axis area in square metres to two decimals.

PDF scoring checks widths and all CSV fields including `-`. Geometry bands are 35 and 120 mm. Type pairing uses 250 mm and room records 400 mm. Areas must agree within 2% of both your polygon and the reference.

Source: Library of Congress, Prints & Photographs Division, Historic American Buildings Survey, National Park Service. HABS CA-2781, sheets 7, 8 and 9 (Joseph P. Castro, Architect Milford Wayne Donaldson, FAIA). Full 400 dpi survey scans in PDF. Public domain in the United States.