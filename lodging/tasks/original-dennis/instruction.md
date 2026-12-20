# Dennis Hotel / dormer change

Use page 2. Trace the four even-numbered rooms from 478 through 484 on `04` and the corresponding rooms on `05` in the upper dormer inset. Follow the stepped black wall returns up to the dormer windows, ignoring the fine roof lines. Place the window axes midway through the frames. Count separate window spans between black piers.

Trace only the numbered spaces. Stop at the side walls of the shared bath and closet strips, including openings to them. Absorb the small angled closet internal to a numbered room, ignoring its partitions and opening. Use the printed numbers.

Measure each door span along the wall axis between the two solid-to-gap jamb edges where the black wall stops and resumes. Ignore hinge points, leaves and swing arcs when locating the edges. Classify a bare gap without a swing as `cased`; count opposed swings as a single `door`.

## Registration and deliverables

Each frame gives the displayed page size including margins. Map resized images edge to edge. Bands separate drawings by percent of page height from the top. Keep the full-page origin.

Frame: issue.pdf p2 | level 04 | 2609.28x1733.76 pt | 1:192 | band 23-80%
Frame: issue.pdf p2 | level 05 | 2609.28x1733.76 pt | 1:192 | band 0-23%

Use `issue.pdf`. Take the **bottom left of each full displayed page** after PDF rotation as (0,0), x right and y up. Use 1:192, i.e. multiply PDF points by 25.4 × 192 / 72 to obtain mm (12.192 mm per pixel at 400 dpi, before rounding). Follow the ink including small skew. Do not deskew, trim margins, align to north or stack plans over one another.

Return only scoped boundaries and openings, once each. Write two UTF-8 files of at most 1 MiB each, in `/logs/artifacts/` for Harbor.

- `cad.json`: an object with `"units":"mm"` and `floors`, an array of objects with exactly `level` (two-digit string), `walls`, `openings` and `rooms`. Geometry uses integer mm within ±10,000,000. Round once at the end.
- `walls`: array of straight nonzero `[x1,y1,x2,y2,width]` axis segments. Meet at axis intersections and break at jambs. Use **120 mm for every width** as a drafting convention, regardless of printed thickness.
- `openings`: array of objects with `kind` (`door`, `window`, `cased` or `sliding`) and `span` (`[x1,y1,x2,y2]` between distinct jambs on the wall axis). Include exterior openings. Count a double door once.
- `rooms`: array of objects with a unique local string `id` and a simple `polygon` of 3 to 64 distinct `[x,y]` vertices in boundary order. Follow axes across openings. Do not repeat the first vertex.
- `rooms.csv`: literal header `level,room_id,number,name,finish,area_m2`. Join each polygon by level and local ID. Use `-` for every field among number, name and finish not requested above. Compute axis area in square metres to two decimals.

PDF scoring checks widths and all CSV fields including `-`. Geometry bands are 35 and 120 mm. Type pairing uses 250 mm and room records 400 mm. Areas must agree within 2% of both your polygon and the reference.

Source: Library of Congress, Prints & Photographs Division, Historic American Buildings Survey, National Park Service. HABS NJ,1-ATCI,6- (NJ-862), sheets 5, 6, 7 and 9 (Pamela C. Woodworth, Office of John Milner Associates). Full 400 dpi survey scans in PDF. Public domain in the United States.