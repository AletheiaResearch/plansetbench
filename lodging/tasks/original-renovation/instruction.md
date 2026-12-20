# DLA renovation / staff core

Reconstruct the enclosed rooms within detail **A1 on 3A411** (page 1, level `01`). Omit the open warehouse, other views and rooms elsewhere. Follow the centre of each insulated partition, including the liner at the left and the insulation across the top. Continue straight through columns, ignoring local boxing, furniture, equipment and the outer shell. Include openings into the warehouse. Use the full plotted wall gaps between jambs. Check the interior glazing against the window schedule.

Join plan tags to the room schedule on 3A602. Transcribe its numbers and names, collapsing line breaks to single spaces. In `finish` concatenate the **wall** and **ceiling** finish codes in that order with a single `/` and no spaces.

## Registration and deliverables

Each frame gives the displayed page size including margins. Map resized images edge to edge.

Frame: issue.pdf p1 | level 01 | 2448x1584 pt | 1:48

Use `issue.pdf`. Take the **bottom left of each full displayed page** after PDF rotation as (0,0), x right and y up. Use 1:48, i.e. multiply PDF points by 25.4 × 48 / 72 to obtain mm (8.46667 mm per pixel at 144 dpi, before rounding). Follow the ink including small skew. Do not deskew, trim margins, align to north or stack plans over one another.

Return only scoped boundaries and openings, once each. Write two UTF-8 files of at most 1 MiB each, in `/logs/artifacts/` for Harbor.

- `cad.json`: an object with `"units":"mm"` and `floors`, an array of objects with exactly `level` (two-digit string), `walls`, `openings` and `rooms`. Geometry uses integer mm within ±10,000,000. Round once at the end.
- `walls`: array of straight nonzero `[x1,y1,x2,y2,width]` axis segments. Meet at axis intersections and break at jambs. Use **120 mm for every width** as a drafting convention, regardless of printed thickness.
- `openings`: array of objects with `kind` (`door`, `window`, `cased` or `sliding`) and `span` (`[x1,y1,x2,y2]` between distinct jambs on the wall axis). Include exterior openings. Count a double door once.
- `rooms`: array of objects with a unique local string `id` and a simple `polygon` of 3 to 64 distinct `[x,y]` vertices in boundary order. Follow axes across openings. Do not repeat the first vertex.
- `rooms.csv`: literal header `level,room_id,number,name,finish,area_m2`. Join each polygon by level and local ID. Use `-` for every field among number, name and finish not requested above. Compute axis area in square metres to two decimals.

PDF scoring checks widths and all CSV fields including `-`. Geometry bands are 35 and 120 mm. Type pairing uses 250 mm and room records 400 mm. Areas must agree within 2% of both your polygon and the reference.

Source: US Army Corps of Engineers, Fort Worth District, W9126G21B0007, January 2020. Original PDF pages 148, 149, 156, 158 and 159, without annotations. Public domain in the United States.