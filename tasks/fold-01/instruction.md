# Fold 01 | Issue a coordinated reconstruction

Reconstruct the building at the latest issue from the supplied four sheets. Use the plans, details, legend and schedule together. Resolve superseded entries and inherited values before issuing the room matrix. Use only the presentation supplied for this run. In Harbor the sheets are in `/app`; write `cad.json` and `rooms.csv` directly into `/logs/artifacts/`.

## Register the survey

Use a common building frame for both levels, in integer millimetres, positive x east and y north. The numbered and lettered grid crosses have building coordinates in each plan's control register. Sheet units, including CAD sheet units, are not building coordinates. Correct each page independently for distortion. Use figured dimensions where available and measure remaining geometry from the registered plans. Do not scale details.

## cad.json

Return an object with `"units":"mm"` and a `floors` array. Each floor has exactly these fields:

* `level`: the two-digit level as a string.
* `walls`: straight, editable segments `[x1,y1,x2,y2,width]` on the finished wall axis, with positive length and specified width. Keep inclined runs. Trim at every opening, extend to axis intersections elsewhere and avoid overlaps. Collinear splits are fine.
* `openings`: objects with `kind` (`door`, `cased`, `sliding` or `window`) and `span` (`[x1,y1,x2,y2]` along the wall axis from jamb to jamb). A paired door is one `door`. Ignore removed work, overhead services, furniture, dimensions and individual leaves.
* `rooms`: objects with `id` (your own nonempty string, unique within this floor) and `polygon` (3 to 64 distinct `[x,y]` vertices in boundary order, either winding, without repeating the first vertex). Make each boundary simple. Use centerlines continued across openings. Include every marked space, including circulation.

Use no extra or duplicate JSON fields. Coordinates and widths must be integers within ±10,000,000 mm.

## rooms.csv

Use the literal header `level,room_id,number,name,finish,area_m2`. Provide one row per room, joining `level,room_id` to the CAD level and local ID. Preserve leading zeros. Use the issued number, use name and finish code, not the local plan mark. Compute centerline area to two decimal places in square metres.

Both files must be regular UTF-8 files, at most 1 MiB each. Malformed or missing deliverables score zero. Geometry is measured at 35 and 120 mm, with exact wall widths. Opening classes and spatially linked schedule rows are scored separately. Areas must agree within 2% with both the submitted footprint and the reference. A perfect list of values in the wrong rooms loses credit.
