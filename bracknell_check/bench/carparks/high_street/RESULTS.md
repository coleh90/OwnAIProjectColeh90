# Job 44: the High Street car park, inside and outside, as the laser saw it

*Made anew on 1 January 2027 from the survey of January 2020. All tests pass. It replaces job 38; the old files are gone.*

![from The Ring](look/1_from_the_ring.jpg)

| file | what |
|---|---|
| `out/high_street_r2.json.gz` | inside and outside, 56,177 triangles in 12 pieces (origin E 486888, N 169240, z 0): inside 49,417, outside 6,760 |
| | `level_1` to `level_5` (each both halves of a storey, with slopes, rails, paint, signs, and the beams over it), `columns`, `cores` and `roof_heads` (four stair towers), `entrance` (both ways in and the way out), `outside`, and two extras: `arms_down` (barriers shut) and `closed` |
| `cars.json` | 965 bays (the council said 980), and which are taken at 8, 11, 14, 18 and 22 h: 198, 488, 457, 137, 26. `roll` is new: at the south end the floor slopes along the rows |
| `openings.json` | ways in and out, doors, footbridges, how low the ground has to lie, heights of walls and towers |
| `materials.json`, `routes.json`, `look/` | 31 materials; what the tests drive and walk; 14 pictures |

Credit for the survey: "Environment Agency LIDAR, Open Government Licence v3.0. (c) Environment Agency copyright and/or database right 2020. All rights reserved."

**Open or closed.** As it is, it is open. For the closed car park (since 31 October 2023) show `closed` as well (fences, boards on the doors), show `arms_down`, and no cars.

## What the points show beyond LASER.md
- **The owner was right about the way out.** Along the north front the laser looks in under the lowest decks. Under the west half it sees a floor at the height of the small road (69.45 to 69.85 m), open to the north. From there a slope climbs east along the front wall to the lowest east deck: 69.9 m at 18 m from the west front, 70.2 m at 21, 70.6 m at 24, 70.85 m at 27, with a kerb beside it. So cars came down from E1 and left under W1, at the north-west corner.
- **Every slope has its exact place now.** Measured in metres from the south front (F1) or from the bend (F2): F1 25.5 to 30.1 (dives), F1 50.9 to 57.4 (open), F1 57.7 to 63.5 (dives), F1 109.2 to F2 8.5 (dives, two lanes, right at the bend), F2 49.4 to 60.4 (dives, two lanes), F2 70.8 to 77.1 (open). Open ones fall 1.4 m over 11.4 m, at most 1 in 7. Diving ones fall 1.4 m over 11.8 m: 1 in 8.5 where the laser sees them, and 1 in 6 on the last metres under the west deck, which it can't see. Their sides have only kerbs, about 0.2 m high.
- **The halves meet 16.1 m from the west front,** not 15.8. On the edge of the west half stands a rail, its top at 84.5 m.
- **The south end of the top deck was shut off** in 2020: a fence 1.7 m high across the west half and a rail of 1.2 m across the east half, 30 m from the south front. So nobody drove up the first slope to the top, and there one would have had only about 2.0 m over one's head.
- **Walls round the decks:** 1.15 m over the floor, but 1.65 m along the south front and on the first 28 m of the east front. On the west front they step down with the floor at the south end.
- **Concrete columns stand outside the east front,** from the east stair tower to the north one, every 7.55 to 7.6 m, 1.1 m deep, up to the top of the wall. That is three bays.
- **Four stair towers with rims round their roofs.** South-west: 5 x 5.6 m, half of it up to 89.4 m. West, at the bend: 3.8 x 6 m, 87.4 m (mine is 4.3 m long, or the stairs wouldn't fit). East: 14.5 x 7 m, and north-east: 20.5 x 7 m, both 85.5 m with a motor room up to 89.3 m. Both footbridges start at these two.
- The green arch's top is level at 78.25 m, over both ways in.

## What I made up
- **The way round.** Nobody knows it. I let everybody drive with the clock, north on the west half and south on the east half, so that every turn is one to the right; up by the southern slopes, down by the northern ones. Only on E1 one drives north, to the way out.
- **On the lowest storey two things are my own,** because they have to fit: the floor at the north end of E1 tips down to the lane along the front, and the last open slope lies 5 m further south than on the other storeys. Over it E2 has an opening of 5 x 3 m.
- **The ways in** go down 1.0 m and 0.9 m from The Ring to E1, and E2 has a hole over them, or a car would hit it.
- Beams, columns inside, lamps, signs, lines, arrows, the bays (2.5 x 4.8 m), stairs and lifts inside the towers, ticket machines, barriers and height bars.
- **Outside:** the ground floor on the Market Street side (shutters between brick piers; the survey shows only that it is a storey high there), the bars' spacing, the shape of the arch's lower edge, colours after Fo's words.

## For the PC
- **The outside that stands in the game goes, all of it.** `outside`, `cores`, `roof_heads` and `entrance` take its place, and nothing has to be cut open.
- **`grille` needs a mask.** The bars before the dark gaps are thin closed sheets, because real bars would have cost some 200,000 triangles. Solid where (u modulo 0.10) is below 0.018, else see-through; u is in metres along the front.
- **The ground has to lie at 70.6 m or lower inside the whole outline, and at 69.1 m or lower under the way out** (outlines in `openings.json`). Otherwise it comes up through the lowest floor at the south end: the survey's ground is up to 72.7 m there.
- **The footbridges aren't in it.** Their doors are, 76.6 m at the south one and 78.0 m at the north one.
- The lamps' shining side is a material of its own (`lamp`): it should glow. There are 367 lamps, too many for real lights: glow, and a few wide lights per storey.

## Tests
`python ../kit_test.py . 75000 980` (60,000 inside and 15,000 outside)
```
56177 triangles in 12 pieces and 31 materials; the smallest 0.3 cm2
solid
   3354 bodies, all closed and the right way out; 8737 flat faces, 5 to 8 mm before a body
   two materials in one plane, less than 5 mm apart: 0 places one can see (13 more inside other bodies)
bays
   965 bays (deck 1: 181, deck 2: 187, deck 3: 204, deck 4: 204, deck 5: 189), wanted 980: -1.5 %; a car stands in each without touching anything: True; taken at 8 h: 198, 11 h: 488, 14 h: 457, 18 h: 137, 22 h: 26
car
   in by the south lane, up to the top, round it, down and out at the north end: 847 m, 8470 places looked at; heights 69.50 to 83.61; tightest bend 4.16 m at the back axle (this car can do 4.04); steepest 1 in 6.2, the slope changes by at most 0.088 within a metre; least headroom 2.14 m; something nearer than 0.2 m: 0 times
   in by the north lane, along E1 and out: 208 m, 2085 places looked at; heights 69.50 to 71.86; tightest bend 4.13 m at the back axle (this car can do 4.04); steepest 1 in 7.0, the slope changes by at most 0.060 within a metre; least headroom 2.18 m; something nearer than 0.2 m: 0 times
walk
   south_west: from the decks 1, 2, 3, 4, 5 to the street at 70.86 m; from the highest 45 m and 65 steps, none higher than 0.18 m
   west: from the decks 1, 2, 3, 4, 5 to the street at 68.02 m; from the highest 66 m and 91 steps, none higher than 0.18 m
   east: from the decks 1, 2, 3, 4, 5 to the street at 70.87 m; from the highest 46 m and 65 steps, none higher than 0.18 m
   north_east: from the decks 1, 2, 3, 4, 5 to the street at 69.58 m; from the highest 48 m and 73 steps, none higher than 0.18 m
all right   (11 s)
```
The steepest stretch is the way in, and no real slope is steeper than the test allows, so no test had to give way.

`python ../kit_laser_r2.py out/high_street_r2.json.gz ../in/laser_high_street.csv.gz`
```
high_street_r2.json.gz
10315 first returns over the model, 661 of them from the side or from a rim; the middle one 0.020 m off (model minus laser +0.008); within 15 cm 97.5 %, within 50 cm 98.2 %
those hit: outside coping 220, level_5 galvanised 144, outside brick 63, roof_heads coping 56, outside white_edge 29, level_5 top_deck 24, level_5 kerb 21, level_5 frame 18, roof_heads brick 17
0 of 462 cells of 4 m more than 30 cm off
all right
```
**Nothing was left out of this test.** The model of job 38 gets 8.4 % in it, with 314 of 446 cells off.

`kit_laser.py`, which looks only at the highest surface, says 91 % within 15 cm and 0.02 m in the middle, both enough. It still says NOT YET, for 13 cells along the north and south fronts, where the beams came in from the side and hit the lower storeys:
```
high_street_r2.json.gz
10315 first returns over the model; the middle one 0.02 m off (model minus laser +0.01); within 15 cm 91 %, within 50 cm 93 %
13 of 462 cells of 4 m more than 30 cm off: E 486866.0 N 169322.0 +6.05, E 486870.0 N 169322.0 +5.61, E 486874.0 N 169322.0 +7.16, E 486878.0 N 169322.0 +5.61, E 486882.0 ...
NOT YET
```
Why a second laser test was needed is written in `../drum/RESULTS.md`.

FINISHED: job 44
