# Job 38: the High Street car park, inside

**What is here**

| file | what |
|---|---|
| `out/high_street.json.gz` | the inside, 37,247 triangles in 11 pieces: `level_1` to `level_5` (each with its walls, rails, paint, signs and the ceiling over it), `columns`, `cores` (three stair towers with lifts' fronts), `roof_heads` (what of them stands above the top deck), `entrance`, and two extras: `arms_down` (the barriers shut) and `closed` |
| `materials.json` | 25 materials: name, colour, roughness, one line each |
| `cars.json` | 1,013 places (E, N, z, heading, deck), and which are taken at 8, 11, 14, 18 and 22 h: 201, 503, 472, 139, 26 |
| `openings.json` | where the outside has to be open: two lanes, three doors, two footbridges |
| `routes.json` | what the tests drive and walk |
| `look/` | 12 pictures, all but one from eye height |
| `make_high_street.py`, `../kit.py` | make all of this again; `../kit_test.py` and `../kit_look.py` test it and take the pictures |

**Corrected on 1 January 2027**, after a second look at Fo's places 7 and 8:
- **Both openings under the green arch lead in.** In the photo Fo saw, a white arrow points down over each. I had built one in and one out. Now both have the arrow, a yellow warning triangle and the height bar.
- **Where the cars left isn't known.** Our road data has one drive there, one way, into the building, and no way out on any side. In the test the car still leaves by the second opening, and a board inside level 1 still points there. Whoever drove there will remember: The Ring or Market Street? Then I build it.
- **The two footbridges from Princess Square** now have their doors on the second floor (`level_3`, floor at 76.79 m): a gap in the wall, rails, a sign, a crossing over the aisle, and boards in `closed`. Their places come from our own map data (ways 33814265 and 33814270). The bridges themselves belong to the outside. BBC News, 26 October 2026, as Fo read it: they are to come down with the car park.

**Open or closed.** As it is, it is open. For the closed car park (since 31 October 2023) show `closed` as well (fences before the lanes, boards on the doors), show `arms_down`, and no cars.

## What is known, and what I made up
Known: the outline, the heights of all decks, the ground, the way in from The Ring, about 980 places, and that the bays in the middle were taken out of use at the end to spare the structure (the council's page on the closure). I found no picture of the inside, and neither did Fo (`fo/ANSWERS_places.md`, 3 and 7), so the rest is worked out from what has to fit:
- **Four rows of bays and two aisles**, because the building is 32.7 m wide and there were bays in the middle. One drives with the clock: up the west aisle, down the east one.
- **Two ramps side by side in the middle** (E 486885, N 169186), up on the east half, down on the west half, so that every turn is one to the right. 20.2 m long, 1 in 6, with 3 m at 1 in 12 at each end.
- **The south part is half a metre lower**, as in `places.json`; both aisles climb it in 4.5 m.
- **The way in goes down** 1.5 m from The Ring to the lowest deck, the way out climbs 0.8 m to it. The deck above has a hole there, or a car would hit it: that costs level 2 its east side. South of the lanes is a wall with plant behind it.
- **Three stair towers**: south-west corner, west front (to the Market Street side, 2.8 m further down), east front. Two lifts' fronts each. They aren't on the outside model, so `roof_heads` is a piece of its own: leave it out if the roof line shouldn't change, but then nobody comes up to the top deck on foot.
- 1,013 places instead of 980 (+3.4 %).

## What the PC has to look at
- The outside must be open at the seven places in `openings.json`. The bands of brick and the white edges may run across the two lanes at level 2 (z 73.3 to 74.5): there one has to be able to pass from z 72.0 to 74.3.
- Fo saw a BBC photo of the way in: a big green arch on thick green pillars, two openings under it, each with a white arrow pointing down. If the arch isn't on the outside model yet, it belongs before my two lanes; the arrows, height bars and barriers behind it are here.
- My walls stand 0.15 m inside the outline and end 1 cm below the top of the brick bands.
- The lamps' shining side is a material of its own (`lamp`): it should glow. There are 421 lamps, far too many for real lights: glow and a few wide lights per level.

## Tests: `python ../kit_test.py . 60000 980`
```
37247 triangles in 11 pieces and 25 materials; the smallest 0.3 cm2

solid
   2251 bodies, all closed and the right way out; 7699 flat faces, 5 to 7 mm before a body
   two materials in one plane, less than 5 mm apart: 0 places one can see (73 more inside other bodies)

bays
   1013 bays (deck 1: 182, deck 2: 197, deck 3: 210, deck 4: 212, deck 5: 212), wanted 980: +3.4 %; a car stands in each without touching anything: True; taken at 8 h: 201, 11 h: 503, 14 h: 472, 18 h: 139, 22 h: 26

car
   1274 m, 12745 places looked at; heights 70.57 to 82.52; tightest bend 4.87 m at the back axle (this car can do 4.04); steepest 1 in 6.0, the slope changes by at most 0.083 within a metre; least headroom 2.12 m; something nearer than 0.2 m: 0 times

walk
   south_west: from the decks 1, 2, 3, 4, 5 to the street at 70.75 m; from the highest 46 m and 73 steps, none higher than 0.18 m
   west: from the decks 1, 2, 3, 4, 5 to the street at 68.32 m; from the highest 55 m and 89 steps, none higher than 0.17 m
   east: from the decks 1, 2, 3, 4, 5 to the street at 69.30 m; from the highest 46 m and 83 steps, none higher than 0.17 m

all right   (6 s)
```
The car is 4.6 x 1.85 m and turns in 11 m. It comes in from The Ring, drives up to the top deck, once round all of it, down and out: 1,274 m. The height bar says 2.0 m and hangs at 2.2 m; everywhere else there are at least 2.12 m.

FINISHED: job 38
