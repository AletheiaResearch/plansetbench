# Thames Hotel / first-floor guest wing

Reconstruct the complete red-numbered spaces in `sheet.png`. Treat each suffix as a separate space. Include all walls and openings bounding these spaces, including the corridor side and the exterior. Stop axes at the last enclosing intersection. Omit the corridor itself, clipped neighbours, the step beyond the right partition, sanitary fittings, shower screens and door leaves. Measure clear jamb spans, counting each window assembly once. Follow the change in wall thickness on the left at the internal partition.

Use the **lower left corner of the supplied 730 × 380 pixel image** as (0,0), x right, y up. At the printed 1:100 and 150 dpi, multiply pixel distances by 2540/150 mm. Keep the image margins.

Frame: sheet.png | level 01 | 730x380 px | 2540/150 mm/px

Return two UTF-8 files, at most 1 MiB each. In Harbor write both to `/logs/artifacts/`.

## cad.json

Use an object with `"units":"mm"` and `floors`, an array of one object with exactly these fields:

- `level`: the string `"01"`.
- `walls`: straight `[x1,y1,x2,y2,width]` segments along wall axes. Join axes at intersections. Break at jambs. Estimate positive widths from the drawing. Widths are not scored.
- `openings`: objects with `kind` (`door`, `window`, `cased` or `sliding`) and `span` (`[x1,y1,x2,y2]` along the wall axis between jambs).
- `rooms`: objects with unique local string `id` and `polygon` of 3 to 64 distinct `[x,y]` vertices in boundary order. Follow the wall axes, continuing across openings. Do not subtract wall thickness or repeat the first vertex.

Use nonzero segments, simple polygons and integer millimetres within ±10,000,000. Geometry tolerances are 90 and 200 mm. Opening types match within 250 mm and room records within 400 mm.

## rooms.csv

Use the literal header `level,room_id,number,name,finish,area_m2`. Join each polygon by level and local ID. Transcribe the complete red number with its lowercase suffix. Write `-` for name and finish. These fields are unscored. Compute area from your axis polygon in square metres to two decimals. Allow 2% against your polygon and 6% against the reference tracing.

Source: Peter Wardle and Colin Lacey, Level 3 Building Recording of Thames Hotel (2016), Figure 5. © The Historic Environment Consultancy, via Archaeology Data Service, https://doi.org/10.5284/1143083. CC BY 4.0, https://creativecommons.org/licenses/by/4.0/. Rendered and cropped for this task.
