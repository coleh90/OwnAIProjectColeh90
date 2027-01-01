# Job 39: the car park with the round tower, Skimped Hill Lane

*Made and tested. The heights are worked out, not measured, and checked against one free estimate: see below.*

**What is here**

| file | what |
|---|---|
| `out/drum.json.gz` | outside and inside, 30,996 triangles in 14 pieces (origin E 486706, N 169442, z 0) |
| | `drum` (the round tower with its two lanes, piers, crash barriers, brick foot), `way_in`, `level_0` to `level_4`, `columns`, `blinds`, `ground_floor` (brick and dark glass), `stair_block` (the brick tower beside it), `cores` (two stair towers), `roof_heads`, and the extra `closed` (boards, fence, gate) |
| `materials.json` | 29 materials: name, colour, roughness, one line each |
| `cars.json` | 370 places, 74 on each floor. `share` is for today and is **0 at every hour**; `share_when_used` is my guess for the years when office workers filled it |
| `openings.json` | where the road joins, and two doors |
| `routes.json` | what the tests drive and walk |
| `look/` | 10 pictures from eye height, two of them from the roundabout and the A329; number 10 with `closed` |

**In the model a made-up house stands there now: it has to go.**

**Shut or not? Corrected on 1 January 2027.** I had called `closed` (boards, fence, gate) "as it is today", after one account that the doors were locked for good in June 2014. Fo's place 6 has newer hints: somebody wrote in November 2021 that the lifts had just been replaced, and pictures of May 2025 show a private car park's entry gantry near it, and no cars on the decks. Neither proves that it's in use. So for now: **leave `closed` away, and put no cars in it.** `closed` stays for the years after 2014.

## What is known, and what I made up
- **Known from OpenStreetMap** (ways 547022905 and 547022906, © OpenStreetMap contributors, ODbL): the outline of the block, and the round part: its middle is E 486686.71, N 169467.22, its radius 11.0 m (the points of the outline lie on that circle within 2 cm). The road comes to its south-east side.
- **Known from Fo's answer 6** (photos looked at, not copied): blinds of tan metal over 30 ft high and 2.5 ft wide, hung on in random order, broad side or edge forward; brick ground floor with dark glass; about five levels; an open spiral of more than one full turn between square concrete piers with galvanised crash barriers, stained and green low down; a slimmer brick tower beside it; a flat roof with the lift's motor room.
- **Worked out**: five floors at 64.20, 66.95, 69.70, 72.45 and 75.20 m. The ground there lies between 64.1 and 65.6 m, and four floors of 2.75 m are what fits behind blinds of "over 30 ft" on a brick ground floor. The road comes in on the first floor above the ground, rising 1 in 14 at most.
- **Made up**: the order of the blinds, the bays (2.4 x 4.8 m), two lanes in the round tower, up on the outer one with the clock, down on the inner one, one turn for each floor.

**The heights are not measured.** The job asks for the Environment Agency's surface heights. Their service answered every try on 31 December, from 13:50 to 19:41 (the last six 45 minutes apart), with "429, too many requests"; it seems to count everybody who comes from the same address as I do. Instead I checked mine against something that is free and independent: Microsoft's building footprints, with heights estimated from pictures taken from the air (Global ML Building Footprints, ODbL). They have this block with 2,180 m2 (its outline: 2,189 m2) and **13.2 m of height**. Mine is 12.1 m to the top of the blinds and 14.8 m to the top of the stair heads. So the number of floors should be right; the height of each may be 0.2 to 0.3 m off.
If the PC still has the 2020 surface model that the other two car parks' heights came from (tile SU86NE), one line changes everything: `python make_drum.py <ground floor> <from floor to floor> <floors>`, now `64.20 2.75 5`. Then the tests once more: they judge the ramps and the headroom again.

## What the PC has to look at
- `ground_floor` goes down to 63.9 m, so it stands in the ground on every side; the ramp of `way_in` begins at 66.3 m on the side of Skimped Hill Lane. If the ground of the model is higher or lower there, move `way_in`'s foot, not the building.
- The lamps' shining side is a material of its own (`lamp`). Until we know whether it's in use, it should stay dark.
- **The brick** is red-brown all round, after a photo of the side towards the roundabout. Fo's look 0132, 12 m from the east side, saw a "low grey brick wall" there. Only a picture of that side can settle it.

## Tests: `python ../kit_test.py . 60000 0`
```
30996 triangles in 14 pieces and 29 materials; the smallest 0.3 cm2

solid
   1361 bodies, all closed and the right way out; 3760 flat faces, 5 to 8 mm before a body
   two materials in one plane, less than 5 mm apart: 0 places one can see (0 more inside other bodies)

bays
   370 bays (deck 0: 74, deck 1: 74, deck 2: 74, deck 3: 74, deck 4: 74); a car stands in each without touching anything: True; taken at 8 h: 133, 11 h: 268, 14 h: 254, 18 h: 62, 22 h: 6

car
   453 m, 4532 places looked at; heights 66.30 to 75.21; tightest bend 4.89 m at the back axle (this car can do 4.04); steepest 1 in 6.7, the slope changes by at most 0.054 within a metre; least headroom 2.20 m; something nearer than 0.2 m: 0 times

walk
   south: from the decks 0, 1, 2, 3, 4 to the street at 64.32 m; from the highest 44 m and 65 steps, none higher than 0.18 m
   north_east: from the decks 0, 1, 2, 3, 4 to the street at 66.95 m; from the highest 35 m and 48 steps, none higher than 0.18 m

all right   (7 s)
```
The car comes in from Skimped Hill Lane, drives up the round tower to the top, round the top deck, down and out: 453 m.

FINISHED: job 39
