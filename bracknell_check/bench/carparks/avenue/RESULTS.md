# Job 40: The Avenue car park, inside

**What is here**

| file | what |
|---|---|
| `out/avenue.json.gz` | the inside, 54,600 triangles in 12 pieces: `level_lg`, `level_g`, `level_1` to `level_4` (each with its rails, paint, signs and the ceiling over it), `columns`, `cores` (three stair towers with lifts' fronts), `halls` (the glass hall on the south side, floor by floor), `roof_heads` (what stands above the top deck), `entrance`, and one extra: `arms_down` (the barriers shut) |
| `materials.json` | 36 materials: name, colour, roughness, one line each |
| `cars.json` | 1,166 places (E, N, z, heading, deck, blue badge or not), and which are taken at 8, 11, 14, 18 and 22 h: 168, 769, 891, 517, 223 |
| `openings.json` | where the outside has to be open: two lanes, three doors |
| `routes.json` | what the tests drive and walk |
| `look/` | 10 pictures, all but one from eye height |
| `make_avenue.py`, `../kit.py`, `../kit_parts.py` | make all of this again |

## What is known, and what I made up
Known: the outline, the top deck at 84.2 m, floors 3.32 m apart; from the council's page 1,194 bays, the blue-badge bays floor by floor, 14 motorcycle bays and 4 charging points on the lower ground floor, 2 m of height, machines in the lobbies; the way in and out on Millennium Way; the ground floor opens onto The Avenue. Neither Fo nor I found a picture of the inside. Worked out from that:
- **Six floors**: lower ground 67.60 m, ground 70.92, then 74.24, 77.56, 80.88 and the open top at 84.20. That fits the ground: Millennium Way lies at about 68.4 m, The Avenue at 71.8 m.
- **Eight rows of bays, four aisles from west to east**, a cross aisle at both ends. The floor is 95 m by 62 m, and this is the only plan I found that holds 1,194 bays: mine has 1,166 (-2.3 %). The blue-badge bays are exactly the council's: 16, 16, 8, 10, 10, 8, opposite the hall.
- **Two ramps side by side in the middle** (E 487045, N 169545), up on the south half, down on the north half, 24 m long, 1 in 6.3 with softer ends. One drives with the clock and always turns right.
- **The lanes** come in on the flat piece of the north front (E 487011 to 487030), 0.8 m down to the lower ground floor. The ground floor has no beams over them, so there are 2.3 m to drive under.
- **The hall** in the piece that stands out to the south: lifts and stairs on its west side, glass on the east; on the ground floor it rises 0.8 m to The Avenue, 1 in 10, without a step. Two more stair towers in the north-west and north-east corners.
- **A colour for each floor** on the columns (violet, green, orange, blue, red, yellow), grey coated floors, white steel. My own choice, not seen.

## What the PC has to look at
- The outside must be open at the five places in `openings.json`; the timber slats may run across the lanes and the hall's door.
- Everything stays 0.45 m inside the outline. `roof_heads` stands up to 87.1 m, as the stair heads in `places.json`.
- The lamps' shining side is a material of its own (`lamp`): glow, and a few wide lights per floor instead of 535 real ones.

## Tests: `python ../kit_test.py . 90000 1194`
```
54600 triangles in 12 pieces and 36 materials; the smallest 0.5 cm2

solid
   3378 bodies, all closed and the right way out; 9784 flat faces, 5 to 12 mm before a body
   two materials in one plane, less than 5 mm apart: 0 places one can see (147 more inside other bodies)

bays
   1166 bays (deck 1: 165, deck 2: 199, deck 3: 201, deck 4: 200, deck 5: 200, deck 6: 201), wanted 1194: -2.3 %; a car stands in each without touching anything: True; taken at 8 h: 168, 11 h: 769, 14 h: 891, 18 h: 517, 22 h: 223

car
   1510 m, 15100 places looked at; heights 67.60 to 84.21; tightest bend 4.80 m at the back axle (this car can do 4.04); steepest 1 in 6.3, the slope changes by at most 0.082 within a metre; least headroom 2.19 m; something nearer than 0.2 m: 0 times

walk
   north_west: from the decks 1, 2, 3, 4, 5, 6 to the street at 67.25 m; from the highest 57 m and 102 steps, none higher than 0.18 m
   north_east: from the decks 1, 2, 3, 4, 5, 6 to the street at 69.20 m; from the highest 48 m and 90 steps, none higher than 0.18 m
   south hall: from the decks 1, 2, 3, 4, 5, 6 to the street at 71.75 m; from the highest 79 m and 80 steps, none higher than 0.17 m

all right   (23 s)
```
The car comes in from Millennium Way, drives up to the top, once round all of it, down and out: 1,510 m.

All ten pictures looked at, one by one; two were taken again after an arrow had lain on the zebra crossing and some lines had been painted twice (the test looks for that now). Left out: the car-cleaning place on the lower ground floor and the machine for late payers at the way out, which the council names but nobody describes.

FINISHED: job 40
