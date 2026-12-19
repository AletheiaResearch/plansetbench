# Gallipolis Post Office / archival reconstruction

Reconstruct `sheet.png` in the original sheet frame. Use the floor plan, including the thin partitions. Follow the dividing wall through the central chimney, joining the axes on either side. Ignore hearths, chimney offsets, steps, beams and paving. Glazed spans with parallel rails are windows. Count the other exterior gaps and the openings through the heavy horizontal cross wall as doors. Use cased for through-gaps in the thin vertical partitions, including the span marked Cased Opening. Make one polygon per lettered space. Include the unlettered recess beside the chimney in room E, tracing its thin wall up to the chimney face. Use only the circled letter as the room number, with no name.

Use the **lower left corner of the full 3600 × 2927 pixel image** as (0,0), x right, y up. Multiply pixel distances by 7.9 mm. Follow the scanned ink, including small skew. Do not rotate to north, crop away the margins for registration or stack levels over each other. Each plan stays in its own position on the sheet.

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

Source: Library of Congress, Prints & Photographs Division, HABS OHIO,27-GAL,2- Historic American Buildings Survey, National Park Service, OH-633 sheet 1, Cliff Kernen, 1936. Public domain. Full sheet reduced to grayscale PNG.
