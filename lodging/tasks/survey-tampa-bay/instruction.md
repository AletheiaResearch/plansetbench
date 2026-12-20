# Tampa Bay Hotel / second floor

Use page 2, level `02`. Above the long horizontal corridor find the room with the small diagonal partition near the right match line. Take that room and the next two whole rooms to its left. Treat each as one `Unit`. Follow the main double-line walls straight through local thickenings, ignoring internal closets, small returns, partitions and the openings within each unit. Mark individual window spans between the inner wall reveals. A thin projecting leaf is a door even without an arc.

Include the `Corridor` alongside these rooms, with the opposite wall and its openings. Extend the two end partitions across the corridor only as polygon cuts, with no wall or opening on either cut.

## Registration and deliverables

Each frame gives the displayed page size including margins. Map resized images edge to edge.

Frame: issue.pdf p2 | level 02 | 2599.2x1733.76 pt | 1:96

Use the bottom left of each full displayed page in `issue.pdf` as (0,0), x right and y up. Use 1:96 for the scoped views. Multiply PDF points by 25.4 × 96 / 72 to obtain mm (6.096 mm per native pixel). Retain the margins, scan skew and individual page positions. Round only at the end.

Return two UTF-8 files of at most 1 MiB each, in `/logs/artifacts/` for Harbor. Include each scoped boundary and opening once, including exterior openings.

- `cad.json`: an object with `"units":"mm"` and `floors`, an array of objects with exactly `level` (two-digit string), `walls`, `openings` and `rooms`. Geometry uses integer mm within ±10,000,000.
- `walls`: array of nonzero straight `[x1,y1,x2,y2,width]` wall axes. Meet at axis intersections and break at jambs. Use **120 mm for every width** as a drafting convention regardless of measured thickness.
- `openings`: array of objects with `kind` (`door`, `window`, `cased` or `sliding`) and `span` (`[x1,y1,x2,y2]` between distinct jambs on the wall axis).
- `rooms`: array of objects with a unique local string `id` and a simple `polygon` of 3 to 64 distinct `[x,y]` vertices in boundary order. Follow the wall axes across openings. Do not repeat the first vertex.
- `rooms.csv`: literal header `level,room_id,number,name,finish,area_m2`. Join each polygon by level and local ID. Use `-` for each number, name or finish not requested above. Compute axis area in square metres to two decimals.

PDF scoring checks widths and all CSV fields including `-`. Geometry bands are 35 and 120 mm. Type pairing uses 250 mm and room records 400 mm. Areas must agree within 2% of both your polygon and the reference.

Source: Library of Congress, Prints & Photographs Division, Historic American Buildings Survey, National Park Service. HABS FL-362, sheets 2, 7 and 8, Reed Alan Black, 1983. Full 400 dpi survey sheets. Public domain in the United States.