# Jobs 44 and 48: the High Street car park, inside and outside

*Made anew on 1 January 2027 from the laser survey of January 2020 (job 44). In the afternoon its side to The Ring was made as it really looks (job 48, below). In the evening it was shut: barriers down, boarding on the outside, as the owner wants it (next section). All tests pass. It replaces job 38; the old files are gone.*

![from The Ring](look/1_from_the_ring.jpg)

| file | what |
|---|---|
| `out/high_street_r2.json.gz` | inside and outside, 60,653 triangles in 14 pieces (origin E 486888, N 169240, z 0). New in the evening: the piece `feet`, a wall under the edge of the lowest floors, down into the ground; the boarding; the barriers' arms apart from `entrance` |
| | `level_1` to `level_5` (each both halves of a storey, with slopes, rails, paint, signs), `columns`, `cores` and `roof_heads` (four stair towers), `entrance` (both ways in and the way out), `outside`, `feet`, **`closed` (the boarding) and `arms_down`: these two show. `arms_up` is hidden** |
| `cars.json` | 965 bays (the council said 980), and which are taken at 8, 11, 14, 18 and 22 h: 198, 488, 457, 137, 26. `roll` is new: at the south end the floor slopes along the rows |
| `openings.json` | ways in and out, doors, footbridges, how low the ground has to lie, heights of walls and towers |
| `materials.json`, `pictures/` | 44 materials; three pictures for two of them, reckoned by `make_pictures.py` |
| `routes.json`, `look/` | what the tests drive and walk; 16 pictures: those from outside show it shut, those from inside as it was until 2023 |

Credit for the survey: "Environment Agency LIDAR, Open Government Licence v3.0. (c) Environment Agency copyright and/or database right 2020. All rights reserved."

## Shut, as it really is (the owner's decision, 1 January 2027)
![the boarding before the ways in](look/14_closed_since_2023.jpg)
![the boarding before the way out in the north](look/3_way_out_at_the_north_end.jpg)

"Close the barriers and have the boarding on the outside." So in the game: **show `closed` and `arms_down`, hide `arms_up`, no parked cars, and `lamp` doesn't glow.** That also saves you the cars and the wide lights.
- **Before both ways in:** a fence of plywood sheets round the arch, as far as the kerb of The Ring, 2.44 m high, with a gate for the workmen (chain and lock) and a plain white sign, CAR PARK CLOSED.
- **Before the way out:** sheets from the ground to the deck, 16 m wide. The small road in front of it stays free, the houses need it.
- **On every door:** all four stair towers, and both doors to the footbridges. Both footbridges themselves stand until the demolition.
- Known: the council wrote in July 2023 that it would be hoarded off in November; planning permission for the demolition is of 13 August 2026; on 3 December 2026 the work was said to begin early in 2027. **How the boarding looks I found nowhere,** and a press photo of August 2026 shows grey mesh fencing by the way in (Fo's look-up). Bare, weathered plywood is my choice. `closed()` in `make_high_street_r2.py` has every size.
- `python test_closed.py`: 1,912 rays go at all nine openings from outside, and each one ends on the boards. And all round the building there is no other place where somebody walks in.

**If he wants to drive in one day,** hide `closed` and `arms_down`, show `arms_up`, let `lamp` glow and lay `cars.json`: the tests below drive and walk through it like that.

## Job 48: the side to The Ring
![the south tower from The Ring](look/15_south_tower_from_the_ring.jpg)
![the north tower from The Ring](look/16_north_tower_from_the_ring.jpg)

All points of the job are in, with its sizes and colours:
- **Both eastern stair towers:** brick up to 3.2 m over the street. Above it teal-green metal sheets, 3 cm before the wall, with a joint every 1.5 m, two darker strips on the south tower and three on the north one, and four dark windows one above another. On top a pale glazed box with white bars, up to 89.34 m.
- **Thirteen sheets of green metal** where job 44 had concrete columns, from 73.46 to 83.62 m, 1.25 m wide, on thin arms. The firm that made them writes of 12; the survey shows a top edge, 83.5 to 83.7 m, at each of these 13 places.
- **Each deck's wall** goes by turns: of every 7.6 m two thirds brick with a teal-green coping, then a white tray with black bars over it. A panel begins at each green sheet; whether it is that way round is my guess.
- **The street floor:** a dark plinth, a low brick wall, black boards above it.
- **Undersides:** flat, with the picture of the hollows, no beams. **The headroom stays the same** (2.15 and 2.18 m at the lowest places, before 2.14 and 2.18 m). For that the decks are 0.26 m thick instead of 0.18 m.
- `waffle` lies straight along the building, one hollow every 0.90 m: that size is my guess.

**The sheets lean only a little, as the laser saw them.** 23 of its points lie on them below their top edge, and all of those within 0.3 m of an upright line. A lean of 0.3 m to one side and the other at top and bottom fits them as well as none (half of the points within 0.10 m, all within 0.35 m), if the first one by the south tower leans to the north at its top, the next to the south, and so on. So I built it like that. With 0.45 m the fit gets clearly worse. If Street View shows more, it is one number in `fins()`.

**Mended on the way:** a strip of floor 7 cm wide lay across the door to the north footbridge at chest height. It was in job 44's file, too, so please take the new one.

**For the PC:** three materials need a mask now, `grille` and `bars` (solid where u modulo 0.10 is below 0.018) and `fin` (`pictures/fin_mask.png`, a tile of 0.10 m). `waffle` has a colour picture and a relief, green down, a tile of 0.90 m. Both stand in `materials.json` with `picture`, `normal`, `mask` and `tile_m`.

FINISHED: job 48


## What the points show beyond LASER.md
- **The owner was right about the way out.** Along the north front the laser looks in under the lowest decks. Under the west half it sees a floor at the height of the small road (69.45 to 69.85 m), open to the north. From there a slope climbs east along the front wall to the lowest east deck: 69.9 m at 18 m from the west front, 70.2 m at 21, 70.6 m at 24, 70.85 m at 27, with a kerb beside it. So cars came down from E1 and left under W1, at the north-west corner.
- **Every slope has its exact place now.** Measured in metres from the south front (F1) or from the bend (F2): F1 25.5 to 30.1 (dives), F1 50.9 to 57.4 (open), F1 57.7 to 63.5 (dives), F1 109.2 to F2 8.5 (dives, two lanes, right at the bend), F2 49.4 to 60.4 (dives, two lanes), F2 70.8 to 77.1 (open). Open ones fall 1.4 m over 11.4 m, at most 1 in 7. Diving ones fall 1.4 m over 11.8 m: 1 in 8.5 where the laser sees them, and 1 in 6 on the last metres under the west deck, which it can't see. Their sides have only kerbs, about 0.2 m high.
- **The halves meet 16.1 m from the west front,** not 15.8. On the edge of the west half stands a rail, its top at 84.5 m.
- **The south end of the top deck was shut off** in 2020: a fence 1.7 m high across the west half and a rail of 1.2 m across the east half, 30 m from the south front. So nobody drove up the first slope to the top, and there one would have had only about 2.0 m over one's head.
- **Walls round the decks:** 1.15 m over the floor, but 1.65 m along the south front and on the first 28 m of the east front. On the west front they step down with the floor at the south end.
- **Something stands outside the east front,** from the east stair tower to the north one, every 7.55 to 7.6 m, 1.1 m deep, up to the top of the wall. I took it for concrete columns; it is the sheets of green metal of job 48.
- **Four stair towers with rims round their roofs.** South-west: 5 x 5.6 m, half of it up to 89.4 m. West, at the bend: 3.8 x 6 m, 87.4 m (mine is 4.3 m long, or the stairs wouldn't fit). East: 14.5 x 7 m, and north-east: 20.5 x 7 m, both 85.5 m with a motor room up to 89.3 m. Both footbridges start at these two.
- The green arch's top is level at 78.25 m, over both ways in.

## What I made up
- **The way round.** Nobody knows it. I let everybody drive with the clock, north on the west half and south on the east half, so that every turn is one to the right; up by the southern slopes, down by the northern ones. Only on E1 one drives north, to the way out.
- **On the lowest storey two things are my own,** because they have to fit: the floor at the north end of E1 tips down to the lane along the front, and the last open slope lies 5 m further south than on the other storeys. Over it E2 has an opening of 5 x 3 m.
- **The ways in** go down 1.0 m and 0.9 m from The Ring to E1, and E2 has a hole over them, or a car would hit it.
- Columns inside, lamps, signs, lines, arrows, the bays (2.5 x 4.8 m), stairs and lifts inside the towers, ticket machines, barriers and height bars.
- **Outside:** the ground floor on the Market Street side (shutters between brick piers; the survey shows only that it is a storey high there), the bars' spacing, the shape of the arch's lower edge, colours after Fo's words.

## For the PC
(See also job 48 above.)
- **The outside that stands in the game goes, all of it.** `outside`, `cores`, `roof_heads` and `entrance` take its place, and nothing has to be cut open.
- **`grille` needs a mask.** The bars before the dark gaps are thin closed sheets, because real bars would have cost some 200,000 triangles. Solid where (u modulo 0.10) is below 0.018, else see-through; u is in metres along the front.
- **The ground has to lie at 70.6 m or lower inside the whole outline, and at 69.1 m or lower under the way out** (outlines in `openings.json`). Otherwise it comes up through the lowest floor at the south end: the survey's ground is up to 72.7 m there.
- **The footbridges aren't in it.** Their doors are, 76.6 m at the south one and 78.0 m at the north one.
- The lamps' shining side is a material of its own (`lamp`). While the car park is shut it stays dark. If it opens: there are 367 lamps, too many for real lights, so let it glow, with a few wide lights per storey.

## Tests
`python ../kit_test.py . 75000 980` (60,000 inside and 15,000 outside)
```
60653 triangles in 14 pieces and 44 materials; the smallest 0.3 cm2
solid
   3509 bodies, all closed and the right way out; 8885 flat faces, 5 to 8 mm before a body
   two materials in one plane, less than 5 mm apart: 0 places one can see (45 more inside other bodies)
bays
   965 bays (deck 1: 181, deck 2: 187, deck 3: 204, deck 4: 204, deck 5: 189), wanted 980: -1.5 %; a car stands in each without touching anything: True; taken at 8 h: 198, 11 h: 488, 14 h: 457, 18 h: 137, 22 h: 26
car
   in by the south lane, up to the top, round it, down and out at the north end: 847 m, 8470 places looked at; heights 69.50 to 83.61; tightest bend 4.16 m at the back axle (this car can do 4.04); steepest 1 in 6.2, the slope changes by at most 0.088 within a metre; least headroom 2.15 m; something nearer than 0.2 m: 0 times
   in by the north lane, along E1 and out: 208 m, 2085 places looked at; heights 69.50 to 71.86; tightest bend 4.13 m at the back axle (this car can do 4.04); steepest 1 in 7.0, the slope changes by at most 0.060 within a metre; least headroom 2.18 m; something nearer than 0.2 m: 0 times
walk
   south_west: from the decks 1, 2, 3, 4, 5 to the street at 70.86 m; from the highest 45 m and 65 steps, none higher than 0.18 m
   west: from the decks 1, 2, 3, 4, 5 to the street at 68.02 m; from the highest 66 m and 91 steps, none higher than 0.18 m
   east: from the decks 1, 2, 3, 4, 5 to the street at 70.87 m; from the highest 46 m and 65 steps, none higher than 0.18 m
   north_east: from the decks 1, 2, 3, 4, 5 to the street at 69.58 m; from the highest 48 m and 73 steps, none higher than 0.18 m
all right   (14 s)
```
`python ../kit_under.py . ../in/ground_high_street.csv.gz` (new on 1 January in the evening: can one look in under the lowest floor from the street, where the ground was lowered for it?)
```
high_street: 899 places along 449 m of outline
one looks in under it, over the ground: 0 places
only where the ground slopes down before the wall: 0 places
all right
```
`python test_closed.py` (new: does anybody still get in?)
```
   ok    way in from The Ring, south lane, under the arch                320 rays,  320 would go in, 320 of them stopped by the boards
   ok    way in from The Ring, north lane, under the arch                320 rays,  320 would go in, 320 of them stopped by the boards
   ok    way out at the north end to the small road, at ground level     768 rays,  768 would go in, 768 of them stopped by the boards
   ok    door of the stair tower south_west                               72 rays,   72 would go in, 72 of them stopped by the boards
   ok    door of the stair tower west                                     56 rays,   56 would go in, 56 of them stopped by the boards
   ok    door of the stair tower east                                     72 rays,   72 would go in, 72 of them stopped by the boards
   ok    door of the stair tower north_east                               80 rays,   80 would go in, 80 of them stopped by the boards
   ok    door to the southern footbridge                                 104 rays,  104 would go in, 104 of them stopped by the boards
   ok    door to the northern footbridge                                 120 rays,  120 would go in, 120 of them stopped by the boards
   all round, every 25 cm of 449 m: without the boards one walks in at 80 places, with them at 0
all right
```
The steepest stretch is the way in, and no real slope is steeper than the test allows, so no test had to give way.

`python ../kit_laser_r2.py out/high_street_r2.json.gz ../in/laser_high_street.csv.gz`
```
high_street_r2.json.gz
10327 first returns over the model, 668 of them from the side or from a rim; the middle one 0.020 m off (model minus laser +0.008); within 15 cm 97.2 %, within 50 cm 97.9 %
those hit: level_5 galvanised 144, outside coping 132, outside brick 57, outside coping_green 40, level_5 frame 33, outside white_edge 29, level_5 top_deck 24, roof_heads white_bar 24, outside fin 23
0 of 463 cells of 4 m more than 30 cm off
all right
```
**Nothing was left out of this test.** The model of job 38 gets 8.4 % in it, with 314 of 446 cells off.

`kit_laser.py`, which looks only at the highest surface, says 91 % within 15 cm and 0.02 m in the middle, both enough. It still says NOT YET, for 12 cells along the north and south fronts, where the beams came in from the side and hit the lower storeys:
```
high_street_r2.json.gz
10327 first returns over the model; the middle one 0.02 m off (model minus laser +0.01); within 15 cm 91 %, within 50 cm 92 %
12 of 463 cells of 4 m more than 30 cm off: E 486866.0 N 169322.0 +6.05, E 486870.0 N 169322.0 +5.61, E 486874.0 N 169322.0 +7.16, E 486878.0 N 169322.0 +5.61, E 486882.0 ...
NOT YET
```
Why a second laser test was needed is written in `../drum/RESULTS.md`.

FINISHED: job 44
