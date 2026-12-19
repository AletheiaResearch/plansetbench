# Iolani Barracks / archival reconstruction

Reconstruct `sheet.png` in the original sheet frame. Use the floor plan, tracing the hatched walls including tower offsets and short returns. Ignore small corner projections. Count openings with swings as doors, parallel glazing lines as windows and all other gaps between aligned wall ends as cased, including the wide passages. Keep the entrance vestibule as one room and the opposite hall as one room despite the paired wall stubs. Treat the school area open to the upper drill hall as part of that hall, using the hall name only. Use the whole 'Divided into Offices' label for one undivided enclosure. Transcribe the other names as printed, preserving abbreviations, straight apostrophes and double quotes around hall letters. Omit the parenthetical roof note.

Use the **lower left corner of the full 4096 × 3216 pixel image** as (0,0), x right, y up. Multiply pixel distances by 14.35 mm. Follow the scanned ink, including small skew. Do not rotate to north, crop away the margins for registration or stack levels over each other. Each plan stays in its own position on the sheet.

Return two UTF-8 files, at most 1 MiB each. In Harbor write both to `/logs/artifacts/`.

## cad.json

Use an object with `"units":"mm"` and `floors`, an array with one object per requested floor. Use exactly these fields:

- `level`: `"01"` for the first floor, `"02"` for the second where present.
- `walls`: straight `[x1,y1,x2,y2,width]` segments along wall axes. Join axes at intersections. Break at jambs. Estimate positive widths from the drawing. Widths are not scored.
- `openings`: objects with `kind` (`door`, `window`, `cased` or `sliding`) and `span` (`[x1,y1,x2,y2]` along the wall axis between jambs). Include exterior openings. Count a double door as one span.
- `rooms`: objects with unique local string `id` and `polygon` of 3 to 64 distinct `[x,y]` vertices in boundary order. Follow the **wall axes**, continuing across openings. Do not subtract the thickness of walls or repeat the first vertex.

Use nonzero segments, simple polygons and integer millimetres within ±10,000,000. Geometry tolerances are 90 and 200 mm. Opening types match within 250 mm and room records within 400 mm.

## rooms.csv

Use the literal header `level,room_id,number,name,finish,area_m2`. Join each polygon by level and local ID. Write `-` for absent names, absent numbers and all finishes. Those fields are unscored where absent. Compute area from your axis polygon in square metres to two decimals. Allow 2% against your polygon and 6% against the reference tracing.

Source: Library of Congress, Prints & Photographs Division, HABS HI,2-HONLU,10- Historic American Buildings Survey, National Park Service, HI-3 sheet 2, David M. Maughan, 1966. Public domain. Full sheet reduced to grayscale PNG.
