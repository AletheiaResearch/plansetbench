# Reconstruct the guest wing

Use the complete PDF issue to reconstruct the level 05 guest units in the east wing at the latest revision. Select the applicable views and reconcile the plans, enlarged details, schedules and changes. Return two UTF-8 files, each at most 1 MiB.

Use grid intersection 1/B as (0,0), positive x toward increasing grid numbers and positive y toward plan north. Use figured dimensions where available. Convert inches to millimetres using 25.4 and round each final coordinate and thickness to the nearest integer. Keep negative coordinates south of the origin.

## cad.json

Return an object with `"units":"mm"` and a `floors` array containing one object. Use exactly these fields in that object:

* `level`: the string `"05"`.
* `walls`: editable straight segments `[x1,y1,x2,y2,width]` on finished wall axes. Include the perimeter of every guest unit, its bath partitions and plumbing chase returns. Count shared walls once. Continue to axis intersections and trim at rough openings. Use the scheduled total width. Exclude furniture, fittings, casework, piers, equipment and overhead work.
* `openings`: objects with `kind` (`door`, `sliding`, `window` or `cased`) and `span` (`[x1,y1,x2,y2]` from rough jamb to rough jamb on the wall axis). Treat a window assembly as one opening. Include the unit entries. Exclude work beyond the guest units, including the stairs, service core and common circulation, but retain all walls and openings bounding units.
* `rooms`: one object per guest unit, with a unique nonempty local string `id` and a `polygon` of 3 to 64 distinct `[x,y]` vertices in boundary order. Trace the gross unit to the enclosing wall axes, continuing across openings. Include the bath and chase within that footprint. Do not repeat the starting vertex or make separate rooms for interior spaces.

Use no extra or duplicate fields. Use nonzero segments, positive widths, simple polygons and integers within ±10,000,000 mm.

## rooms.csv

Use the literal header `level,room_id,number,name,finish,area_m2`. Join each unit to its polygon by level and local ID. Preserve leading zeros. Report the issued room number, scheduled use name, current primary sleeping area floor finish code and gross centerline area to two decimal places in square metres.

Geometry is measured at 35 and 120 mm with exact wall widths. Opening classes and spatially linked rows are scored separately. Areas must agree within 2% with both the submitted footprint and the reference.
