# Crater Lake Lodge / existing second-floor annex

Reconstruct the complete guest units along the top exterior wall in the existing survey. Use `sheet.png` only. Both drawings say sheet 7. Check their title blocks: the rehabilitation proposal shows a different layout. The gray patches cover repeated guest numbers on the survey copy. Match each boxed survey ID to its printed room record. Some records fall outside the crop.

Measure the top-left 1130 × 560 pixels of the sheet, including the margins. The lower left of that rectangle is (0,0), x right and y up. The metric bar below it spans 380 image pixels for 5 m. Use 5000/380 mm per image pixel in both directions. Do not use the original print ratio at scan resolution. Keep the slight slope of the top wall.

Each guest unit includes its bathroom and closet. Draw only enclosing walls, including the exterior, shared walls and corridor side. Keep both branches where a shared wall forks around a small rectangular void by the tubs. Include the short return across its head and the corridor wall across its foot. Follow the nearer branch for each unit. Omit internal bath partitions, fittings, leaves and all work beyond the last enclosing intersection. Do not draw rooms for voids, the hall or clipped neighbours.

Frame: sheet.png | level 02 | 2048x1660 px | 5000/380 mm/px | panel 0,0,1130,560

Panel limits are left, top, right, bottom in image pixels from the top left. Use its lower-left origin.

Return two UTF-8 files, at most 1 MiB each. In Harbor write both to `/logs/artifacts/`.

## cad.json

Use an object with `"units":"mm"` and `floors`, an array of one object with exactly these fields:

- `level`: the string `"02"`.
- `walls`: straight `[x1,y1,x2,y2,width]` segments along wall axes. Join at intersections, draw shared runs once and break at jambs. Estimate positive widths. Widths are unscored.
- `openings`: objects with `kind` (`door`, `window`, `cased` or `sliding`) and `span` (`[x1,y1,x2,y2]` between jambs on the wall axis). Use the drawn jambs, not the edges of schedule bubbles. Circles mark doors and hexagons mark windows.
- `rooms`: objects with unique local string `id` and `polygon` of 3 to 64 distinct `[x,y]` vertices in boundary order. Follow the wall axes and continue across openings. Do not repeat the first vertex.

Use nonzero segments, simple polygons and integer millimetres within ±10,000,000. Geometry tolerances are 90 and 200 mm. Opening types match within 250 mm and room records within 400 mm.

## rooms.csv

Use the literal header `level,room_id,number,name,finish,area_m2`. Join each polygon by level and local ID. In `number`, write only the digits following “Guest Room” in the corresponding record. In `name`, copy the survey designation before the hyphen, including the word “Room” and its digits. Both fields are scored. Write `-` for the unscored finish. Calculate area from your axis polygon in square metres to two decimals. Allow 2% against your polygon and 6% against the reference tracing.

Source: National Park Service, Denver Service Center, Crater Lake Lodge Historic Structure Report, March 1982. Selected pages cropped, resized and arranged for this exercise. No claim to original U.S. Government works.
