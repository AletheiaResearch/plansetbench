# Lawrence County Courthouse / archival reconstruction

Reconstruct `sheet.png` in the original sheet frame. Use both floor plans, omitting the roof. Trace black walls at their usual thickness past the pilasters and fireplaces. Ignore hearths, flues, columns, stair details and dimensions. Include stairs in the hall on each level. Use the narrow throat at stepped jambs. Count spans with glazing rails as windows, spans labelled CASE OPENING as cased and the other through-gaps as doors, even without leaves. Keep repeated room names, using a straight apostrophe. Omit dates, addition notes and door schedule letters.

Use the **lower left corner of the full 4096 × 3134 pixel image** as (0,0), x right, y up. Multiply pixel distances by 13.9 mm. Follow the scanned ink, including small skew. Do not rotate to north, crop away the margins for registration or stack levels over each other. Each plan stays in its own position on the sheet.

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

Source: Library of Congress, Prints & Photographs Division, HABS ALA,40-MOULT,1- Historic American Buildings Survey, National Park Service, AL-310 sheet 2, Clive Richardson, 1935. Public domain. Full sheet reduced to grayscale PNG.
