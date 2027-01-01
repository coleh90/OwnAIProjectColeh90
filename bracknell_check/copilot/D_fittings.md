# Job D: sixteen shop fittings for Princess Square

**Your folder:** `bracknell_check/copilot/d_fittings/`

Princess Square is a shopping centre that one walks through in the game (`bracknell_check/bench/princess_square/`). Its 33 open shops now hold only boxes with pictures on them. Make sixteen fittings that stand in the shops and look like what they are from 2 m away. Claude places them afterwards and looks at them; you get everything by numbers.

## The list
Sizes in metres: width x depth x height over all, good to 1 cm. Triangles: at most 900 each, 10,000 together.

| | piece | size | what it is |
|---|---|---|---|
| 1 | `counter_till` | 1.60 x 0.60 x 1.30 | counter 0.95 high; a till with a tilted screen and a drawer, a card reader |
| 2 | `counter_cafe` | 2.40 x 0.70 x 1.45 | counter 0.95 high; on the left a glass case with three trays of cakes, on the right a coffee machine with two spouts and six cups on top |
| 3 | `counter_bakery` | 2.40 x 0.90 x 1.35 | body 0.75 high, above it a slanting glass front and two shelves with twenty loaves |
| 4 | `phone_table` | 1.60 x 0.80 x 1.09 | table with eight phones on small feet |
| 5 | `phone_wall` | 2.40 x 0.35 x 2.10 | back wall with four rows of hanging packets |
| 6 | `glasses_wall` | 2.00 x 0.30 x 2.10 | white wall with five rows of six pairs of glasses, a mirror strip in the middle |
| 7 | `shoe_wall` | 2.40 x 0.35 x 2.10 | five shelves with six pairs of shoes each |
| 8 | `round_rail` | 0.95 x 0.95 x 1.35 | a ring on a stand with a cross foot, 24 garments hanging round it, in five colours and three lengths |
| 9 | `two_tier_rail` | 1.50 x 0.55 x 1.60 | two straight rails, the front one lower, 14 garments on each |
| 10 | `bag_shelf` | 1.80 x 0.40 x 2.00 | four shelves with five handbags each, with handles |
| 11 | `card_spinner` | 0.50 x 0.50 x 1.70 | four sides with six rows of cards, on a foot |
| 12 | `jewel_case` | 1.20 x 0.55 x 1.00 | table with a glass top, under it dark pads with rings and two necklace busts |
| 13 | `styling_chair` | 0.65 x 0.75 x 1.05 | hairdresser's chair: round foot, one leg, arms, back, footrest |
| 14 | `wash_basin` | 0.65 x 1.20 x 1.00 | reclining seat with a basin behind its head |
| 15 | `key_machine` | 1.00 x 0.60 x 1.30 | workbench with a key cutter (two wheels, two clamps, a motor box) and a rack of tools |
| 16 | `basket_stack` | 0.45 x 0.35 x 0.90 | eight shopping baskets in each other, the handles folded |

## How a piece stands
Its middle at x = 0, its back at y = 0, its front towards -y (the customer stands there and looks north, so x runs to his right), its foot at z = 0. Round ones have their middle at y = minus half the depth.

## How it is made
With the kit in `bracknell_check/bench/carparks/kit.py` (read its first 100 lines: `box`, `bar`, `rod`, `prism`, `hexa`, `face`). The rules that the test checks:
- Everything that has a body is a closed solid.
- What stands on something reaches 5 to 10 mm into it, so that no two faces lie in one plane.
- Nothing thinner than 3 mm.

A worked example, a simple table with four phones, which passes the test:

```python
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'bench', 'carparks'))
from kit import Frame, Shape
F = Frame(0.0, 0.0, 1.0, 0.0)          # a = x; b = -y, towards the customer
X = Shape((0.0, 0.0))

def small_table(p='small_table'):
    X.box(p, 'counter', F, -.80, .80, .00, .80, .84, .90)                       # the top: a from, a to, b from, b to, z from, z to
    for a in (-.72, .72): X.box(p, 'front_dark', F, a - .03, a + .03, .08, .72, .00, .85)          # two legs, 10 mm into the top
    for i in range(4):
        a = -.57 + i * .38
        X.box(p, 'front_dark', F, a - .02, a + .02, .48, .52, .89, .95)          # a small foot
        X.box(p, 'screen', F, a - .038, a + .038, .494, .506, .94, 1.09)          # the phone on it

small_table(); X.save(os.path.join(HERE, 'out', 'fittings.json.gz'))
```

**Materials:** use the names in `bench/princess_square/materials.json` where one fits (`counter`, `front_dark`, `shelf`, `brushed`, `mirror`, `shop_glass`, `chair`, `screen` ...). Up to fourteen new ones go into your own `materials.json` in the same form: name, colour (0 to 255), roughness, what. No pictures.

**No brands, no logos, no letters, and no design that one knows from a maker.** No figures of people, and no heads on the busts.

## Files
`make_fittings.py`, `out/fittings.json.gz` (one piece per fitting), `materials.json`, `test_fittings.py`, `look/all.png`, `RESULTS.md`.

`look/all.png`: all sixteen in four rows, seen from the front left and a little from above, each with its name, lit from one side, 1600 pixels wide. Draw it yourself from the triangles (a z-buffer in numpy is enough) or with Blender's `bpy`. Look at it if you can, and mend what doesn't look like the thing it is.

## Finished when
- `python ../../bench/carparks/kit_test.py . 10000 0 solid` says `all right` (run it in your folder; it needs `bpy`, `numpy` and `shapely`).
- `python test_fittings.py` says `all right`: each of the sixteen has its size to 1 cm, its place, at most 900 triangles, and only materials that are in one of the two lists.
- Both outputs stand in `RESULTS.md`.

If time runs short, finish the pieces in this order: 1, 7, 8, 3, 2, 13, 4, 6, 10, 11, 9, 12, 14, 5, 16, 15.
