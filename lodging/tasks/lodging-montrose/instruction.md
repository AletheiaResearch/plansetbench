# Montrose Hotel / guest bedroom survey

Reconstruct the bedrooms marked in red **7 and 9 on each floor** in `sheet.png`. Match each room to its description by floor and red survey ID. The record excerpts below the plans are mixed across floors and include other rooms. Use only this sheet.

## Scope and scale

The two plan panels occupy the top 1132 pixels. Each is 820 pixels wide. Use the lower left of **each panel** as its own origin, including the margins. For an image point (u,v) from the sheet's upper left, use x = u on the left or u − 820 on the right, and y = 1132 − v. Multiply both by 2540/300 mm per pixel (printed 1:100 at A4, rendered at 150 dpi and enlarged exactly 2×). Round once at the end. Keep the actual tilt. Do not rotate or align the floors to each other.

Draw the walls and openings enclosing those bedrooms only, including doors to the corridor and en-suite bathrooms. Follow each bedroom around the bathroom, excluding its floor area. Stop at the last enclosing wall junction. Omit fixtures, leaves, swing arcs and walls that only bound neighbouring spaces. A door may have a faint leaf or no drawn arc.

Use the midpoint between the two wall faces. Keep substantial thickness changes along a run: where one face steps, join the local axes with a short transverse segment. Ignore small corner nibs, jamb rebates and window splays when fitting the through axes. Bridge each opening between the axes at its two jambs, even where the thickness differs across a door. Count a window assembly once, using the outer wall breaks for its span.

Frame: sheet.png | level 01 | 1640x1616 px | 2540/300 mm/px | panel 0,0,820,1132
Frame: sheet.png | level 02 | 1640x1616 px | 2540/300 mm/px | panel 820,0,1640,1132

## Submission

Return two UTF-8 files, at most 1 MiB each. In Harbor write them to `/logs/artifacts/`.

`cad.json`: an object with `"units":"mm"` and `floors`, an array of two objects, each with exactly these fields:

- `level`: `"01"` for the first floor or `"02"` for the second.
- `walls`: straight `[x1,y1,x2,y2,width]` axis segments. Join at intersections, draw shared runs once and break at jambs. Estimate positive widths. Widths are unscored.
- `openings`: objects with `kind` (`door`, `window`, `cased` or `sliding`) and `span` (`[x1,y1,x2,y2]` along the opening between jambs).
- `rooms`: objects with a unique local string `id` and a `polygon` of 3 to 64 distinct `[x,y]` vertices in boundary order. Follow wall axes and continue across openings. Do not repeat the first vertex.

Use nonzero segments, simple polygons and integer millimetres within ±10,000,000. Geometry tolerances are 90 and 200 mm. Opening types match within 250 mm and room records within 400 mm.

`rooms.csv`: use the literal header `level,room_id,number,name,finish,area_m2`. Join each polygon by level and local ID. Write the bedroom digits from **Current Function** in `number`. For `name` copy the survey designation, just the word `Room`, one space and the red ID. Both fields are scored. Write `-` for the unscored finish. Calculate the axis polygon area in square metres to two decimals. Allow 2% against your polygon and 6% against the reference tracing.

Source: Peter Wardle and Colin Lacey, *Level 3 Building Recording of Montrose Hotel* (2017), figures 10–11 and selected room records. © The Historic Environment Consultancy, via Archaeology Data Service, https://doi.org/10.5284/1118605. CC BY 4.0, https://creativecommons.org/licenses/by/4.0/. Rendered, cropped, enlarged and rearranged for this task.
