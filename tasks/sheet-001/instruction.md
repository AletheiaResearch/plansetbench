# Reconstruct the floor plan

Use the dimensioned sheet `plan.png` to reconstruct the wall centerlines, openings and rectangular rooms. Coordinate each room's footprint with its schedule row. Use the printed dimensions, not pixel measurements. Coordinates are integer millimetres from the southwest exterior wall centerline intersection, with x east and y north.

Return two UTF-8 files, each at most 1 MiB. Missing or malformed files score zero. In Harbor, read `/app/plan.png` and write both files directly in `/logs/artifacts/`.

## cad.json

Use only the fields shown, with no repeated keys:

* `units`: `"mm"`.
* `walls`: list of straight horizontal or vertical centerline segments `[x1,y1,x2,y2]`. Leave gaps for all openings. Do not trace dimension lines, swing arcs, wall faces or door leaves. Collinear segments can meet at any point. Do not overlap them.
* `openings`: list of objects `{"kind":"door","span":[x1,y1,x2,y2]}`. Use `door` for a swing and `cased` for a dashed opening without a leaf. Give the full jamb-to-jamb span on the wall centerline, in either direction.
* `rooms`: list of objects `{"id":"a","bounds":[xmin,ymin,xmax,ymax]}`. Give each room a unique string ID of your choice. Use wall centerlines as the bounds, continuing across openings.

## rooms.csv

Use the header `room_id,number,name,area_m2` and one row per room. Match `room_id` to the CAD `id`, transcribe the printed room number and name, and calculate the rectangular centerline area in square metres to two decimal places. For example, a 3000 by 3000 room numbered 001 could have the row `a,001,Office,9.00`.

The four equally weighted checks are wall length coverage, typed opening spans, room bounds, and schedule rows linked to the correct bounds. Extra and missing items reduce credit. Geometry must match exactly. Item order, segment direction, ID choice and room name capitalization do not affect the score.
