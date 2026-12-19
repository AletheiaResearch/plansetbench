# Alternating Bays / level 01

Recover the issued construction layout and current room register from `issue.pdf`. Coordinate the tender register with the applicable details, floor limits and field instructions. Use building survey X and Y in millimetres, including negative coordinates. Calibrate the plan against the grid control. The sheet axes need not point in increasing survey directions.

Return two UTF-8 files, at most 1 MiB each. In Harbor write both to `/logs/artifacts/`.

## cad.json

Use an object with `"units":"mm"` and `floors`, an array of one object with these fields:

- `level`: the string `"01"`.
- `walls`: straight `[x1,y1,x2,y2,width]` segments. Trace all double-line partition and envelope runs in the setting-out plan once, on axis from end cap to end cap. Use the width for the indicated fill. Stop at opening jambs. Omit fixtures, furniture, grid, dimensions, room limit lines and overhead work.
- `openings`: objects with `kind` (`door`, `window`, `sliding` or `cased`) and `span` (`[x1,y1,x2,y2]` on axis between jamb ticks). Include exterior openings. Count each window assembly once, irrespective of mullions.
- `rooms`: one object per keyed floor region, with unique nonempty local string `id` and `polygon` of 3 to 64 distinct `[x,y]` vertices in boundary order. Follow the black floor-limit line, including across openings. Use the measured net limits, including keyed outdoor spaces. Do not infer them from the standardized wall widths. Unkeyed circulation and shafts are not rooms. Do not close the list by repeating a vertex.

Use no extra or duplicate fields. Use nonzero segments, positive widths, simple polygons and integer coordinates within ±10,000,000 mm. Geometry tolerances are 35 and 120 mm. Widths must match exactly.

## rooms.csv

Use the literal header `level,room_id,number,name,finish,area_m2`. Join each polygon by level and local ID. Preserve leading zeros. Return current room number (not the R key), use designation, final floor finish code and polygon area in square metres to two decimals. The area must agree with the submitted and issued boundaries within 2%.

Generated adaptation of [Swiss Dwellings v3.0.0](https://doi.org/10.5281/zenodo.7788422), Matthias Standfest, Michael Franzen, Yvonne Schröder, Luis Gonzalez Medina, Yarilo Villanueva Hernandez, Jan Hendrik Buck, Yen-Ling Tan, Milena Niedzwiecka and Rachele Colmegna (Archilyse AG), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Translated, simplified geometry with normalized wall widths and schematic openings. The plots, identifiers, finishes and revisions are new. These are not original construction documents.
