# Job 11: bend a seam

`seam.py` has `bend(verts, edge, width=1500.0)`; it returns the new z of every vertex. Test: `python3 test_seam.py` (Python 3.12 here, not 3.11; no Unreal).

```
flat, 18 cm      9801 vertices | border off 0 cm | moved beyond width 0 | above one another differ 0.000 cm | any two < 30 cm differ 0.450 cm | largest move 18.0
flat, 3 cm       9801 vertices | border off 0 cm | moved beyond width 0 | above one another differ 0.000 cm | any two < 30 cm differ 0.075 cm | largest move 3.0
sloping          9801 vertices | border off 0 cm | moved beyond width 0 | above one another differ 0.000 cm | any two < 30 cm differ 0.450 cm | largest move 18.0
with a kerb      9882 vertices | border off 0 cm | moved beyond width 0 | above one another differ 0.000 cm | any two < 30 cm differ 0.250 cm | largest move 10.0
road and verge   9882 vertices | border off 0 cm | moved beyond width 0 | above one another differ 0.000 cm | any two < 30 cm differ 0.375 cm | largest move 15.0
slope of the shift: at the start 0.000024, at the end 0.000024 cm per cm (half way, the steepest: 0.0180)
big one: 200000 vertices in 0.10 s (goal under 2)
```

## One demand is not met as written
"Vertices less than 30 cm apart move by the same amount to 1 mm": **not met** for side-by-side vertices (up to 4.5 mm with an 18 cm lift), and it can't be. Going from 18 cm to 0 over 15 m needs on average 3.6 mm per 30 cm. To meet it, widen the fade to about 81 m, or allow 4.5 mm.
It is met (0.000) for points above one another, which is what keeps kerbs and steps their height.

## Choices
- The shift depends only on the place in plan. Cubic fade: flat at both ends, and the gentlest such curve used here.
- A step in the edge at one y is matched in height order. If the neighbour's kerb is higher or lower than ours, the kerb's height changes at the border, because "exactly `edge`" wins.
- Past the ends of the border, the distance is measured to the end point.
- Vertices within 5 mm of x = 0 are the border. With none there, it raises `ValueError`.
- "Exact" holds at vertices; an edge point with no vertex of ours can't be met.

FINISHED: job 11
