# Jobs 43 and 49: the car park with the round tower

*Made anew on 1 January 2027 from the laser survey of January 2020 (job 43). In the afternoon the slats got less tidy and the hedge came (job 49, next section). All tests pass. It replaces job 39; the old files are gone.*

![from the roundabout](look/1_from_the_roundabout.jpg)

| file | what |
|---|---|
| `out/drum_r2.json.gz` | outside and inside, 56,709 triangles in 16 pieces (origin E 486706, N 169442, z 0) |
| | `level_0` to `level_5` (six laps of one sloping floor), `columns`, `drum` (the round tower), `way_in` (its foot, from the yard), `ground_floor` (brick and dark glass), `canopy` (south side), `cores` and `roof_heads` (two stair towers), `slats` (round the upper floors), `hedge`, and new in the evening `feet`: a wall under the edge of the lowest floor, down into the ground |
| `out/drum_r2_blinds.json.gz` | only one piece, `blinds`: the tall, uneven blinds of the 2014 photo. **Lay either `slats` or `blinds`, never both** |
| `cars.json` | 516 bays. `share` is 0 at every hour, as decided. New: `roll`, because the floor slopes along the rows |
| `openings.json` | where it meets the ground, the yard and the pavement, and how low the ground has to lie inside it |
| `materials.json`, `routes.json`, `look/` | 31 materials; what the tests drive and walk; 12 pictures |

**In the model a made-up house stands there now: it has to go.** Credit for the survey: "Environment Agency LIDAR, Open Government Licence v3.0. (c) Environment Agency copyright and/or database right 2020. All rights reserved."

## Job 49: slats that don't stand like a fence, and the hedge
![from Skimped Hill Lane](look/2_from_skimped_hill_lane.jpg)
![the hedge](look/12_hedge_by_the_north_east_stair_tower.jpg)

- **No two slats are alike:** each is turned its own way, most of them by 15 to 50 degrees, one in seven the other way round. They lean by up to 0.2 m from foot to top, to either side. The gaps go from 0.12 to 0.36 m (0.22 m from one to the next on average, before 0.20 m everywhere). Three browns: 56 % middle, 22 % dark, 22 % tan. Their ends differ by up to half a metre. Dark decks and concrete edges show between them now.
- **The hedge** stands where the laser hit it, west and north of the north-east stair tower, in an L of 9 and 10 m, 1.5 m deep. Its flat top falls from 68.5 m by the yard to 68.2 m at the corner and 67.8 m at the east end, so it is 1.5 to 2 m high. It leaves 0.9 m free between itself and the decks, where one comes from the tower's door to the yard. It is a piece of its own, `hedge`, with a material of its own. Your ground comes up into it, 0.3 to 1 m.
- `slats` are still one piece. The blinds' file is the same as before, to the byte.

FINISHED: job 49

## Two things to decide
*Decided on 1 January 2027 (`TASKS.md`): `slats`, and no cars until somebody has seen one there.*
1. **Boards or blinds? I'd lay `slats`.** The job says to keep the blinds of Fo's place 6. They come from a photo of 2014. In January 2020 there were none: along both long sides the laser looks straight in at every storey, and nothing stands before the edges. Fo's place 11 then saw upright boards, close to each other, round the upper floors in November 2022 and round the tower too in May 2025. So the blinds went, and the boards came. How wide and how close the boards are, I made up.
2. **Cars or no cars?** None, as decided. But it's in use, it seems. The council allowed the flats at Winchester House on condition that 305 places for them are kept in this car park ([committee paper of November 2019](https://democratic.bracknell-forest.gov.uk/mgAi.aspx?ID=82873)), and the plans for the office next door counted on 165 more ([Bracknell News, 2020](https://www.bracknellnews.co.uk/news/18784230.bracknell-fitzwilliam-house-demolised-regenerated/)). That makes 470; I get 516 bays. `share_if_used` in `cars.json` is my guess for a house full of people's own cars.

## What the points show beyond LASER.md
- **The whole building is turned by 0.7 degrees** from OpenStreetMap's outline, and is 59.0 x 33.45 m. Columns stand every 4.8 m, 0.4 m behind the edge. That is twelve fields, each two bays wide.
- **There are six laps, not five over a closed ground floor.** On the north side the laser sees one more floor edge with its rail, from 66.9 m at the tower to 65.9 m at the stair tower, just 3.05 m under the next. On the south side it sees a floor about 1 m inside, from 64.1 to 64.9 m. So the lowest lap lies on the ground, which slopes the same way.
- **The edges are thin floors with open rails,** not walls. On the top deck the rail stands 0.33 m from the edge, lower down 0.8 m, behind the columns.
- **The tower's lane is only 3.65 m wide,** between two kerbs of 0.9 and 1.05 m, and banked inwards by 6 %. Its turns have a deep outer edge (0.9 m), no columns outside, and four piers on the inner kerb. The lowest turn has a wall round it.
- **Its foot is the same lane, straight on,** along the tangent to the yard, between kerbs and rails.
- **So two cars can't pass there.** At the low south-west corner floor and ground lie at one height (64.1 m), with no rail or wall, beside a flat forecourt and the private road. I think that was the way in. **Arrows and the first test drive:** in at that corner, up six laps, down the tower, out to the yard. The job's way, in from the yard by the tower's foot, is the second test drive. It works too, and nothing has to be changed for it, but in and out have to take turns.
- **The way from the decks to the tower** is one field wide, 4.1 m between the rails, at the north-west corner on every storey.
- A flat roof in steps along the south side, 1.9 m deep, 2 to 2.8 m over the pavement: I read it as a canopy. Something 1.8 m high round the north-east stair tower is a hedge (job 49).
- On the top deck stood eleven low things, 0.3 to 0.9 m high, most of them 2.3 x 1 m, and no cars. It looks like building work that winter.

## What I made up
The stairs and lifts inside the towers (their outlines and heights are measured), beams, lamps, signs, lines and arrows, the bays (2.4 x 4.8 m), brick and glass of the ground floor, the height bar at the yard, the look of the barriers, the canopy's posts.

## For the PC
- The ground has to lie at 63.9 m or lower inside the outline in `openings.json`, and at 61 m inside the round tower. Otherwise it comes up through the lowest floor at the west end.
- The tower's foot ends at 66.30 m, where your ground lies at 66.3 too. On the 12 m before that your ground is up to 2.5 m lower (about 64 m): the foot stands there on brick walls that go down to 62.2 m.
- There is no piece `closed` any more.

## Tests
`python ../kit_test.py . 60000 0`
```
56709 triangles in 16 pieces and 29 materials; the smallest 0.6 cm2
solid
   2764 bodies, all closed and the right way out; 5883 flat faces, 5 to 8 mm before a body
   two materials in one plane, less than 5 mm apart: 0 places one can see (181 more inside other bodies)
bays
   516 bays (deck 0: 81, deck 1: 87, deck 2: 87, deck 3: 87, deck 4: 87, deck 5: 87); a car stands in each without touching anything: True; taken at 8 h: 179, 11 h: 159, 14 h: 159, 18 h: 220, 22 h: 269
car
   in at the south-west corner, up six laps, down the tower, out to the yard: 980 m, 9799 places looked at; heights 64.11 to 82.46; tightest bend 4.71 m at the back axle (this car can do 4.04); steepest 1 in 11.1, the slope changes by at most 0.047 within a metre; least headroom 2.16 m; something nearer than 0.2 m: 0 times
   in from the yard by the foot of the tower: 74 m, 737 places looked at; heights 66.31 to 68.07; tightest bend 4.76 m at the back axle (this car can do 4.04); steepest 1 in 15.4, the slope changes by at most 0.043 within a metre; least headroom 2.20 m; something nearer than 0.2 m: 0 times
walk
   south: from the decks 0, 1, 2, 3, 4, 5 to the street at 64.40 m; from the highest 55 m and 92 steps, none higher than 0.18 m
   north_east: from the decks 0, 1, 2, 3, 4, 5 to the street at 65.56 m; from the highest 60 m and 93 steps, none higher than 0.18 m
all right   (7 s)
```
`python ../kit_laser_r2.py out/drum_r2.json.gz ../in/laser_drum.csv.gz slats not=486706.3,169418.5,486717.3,169421.9`
```
drum_r2.json.gz without slats
7772 first returns over the model, 1147 of them from the side or from a rim; the middle one 0.028 m off (model minus laser +0.006); within 15 cm 94.1 %, within 50 cm 96.2 %
those hit: level_5 galvanised 254, drum coping 160, level_4 deck 112, level_3 deck 99, level_2 deck 93, level_1 deck 79, cores brick 57, level_0 deck 54, drum spiral 26
0 of 196 cells of 4 m more than 30 cm off
all right
```
`python ../kit_under.py . ../in/ground_drum.csv.gz` (new on 1 January in the evening: can one look in under the lowest floor from the street, where the ground was lowered for it?)
```
drum: 365 places along 183 m of outline
one looks in under it, over the ground: 0 places
only where the ground slopes down before the wall: 0 places
all right
```
**Left out of the laser test:** `slats` (they came after 2020) and one box, E 486706.3 to 486717.3, N 169418.5 to 169421.9: trees over the canopy.

**Why a second laser test?** `kit_laser.py` compares each point with the highest surface. Here it says:
```
drum_r2.json.gz
7725 first returns over the model; the middle one 0.04 m off (model minus laser +0.01); within 15 cm 79 %, within 50 cm 82 %
17 of 193 cells of 4 m more than 30 cm off: E 486676.0 N 169424.0 +6.27, E 486680.0 N 169476.0 +4.65, E 486692.0 N 169476.0 +1.59, E 486696.0 N 169456.0 +3.13, E 486696.0 ...
NOT YET
```
It can't say more: 1,137 of the 7,725 points are beams that came in from the side and hit lower floors, rails and walls, or touched a thin rail with their rim. A surface drawn from the survey's own points got 81 to 83 % in it. `kit_laser_r2.py` gives those points a second look: there has to be a surface within 0.25 m beside them and 15 cm over or under them, and the laser must have been able to see it. That tests the lower floors as well. The old model gets 4 % in it, so it isn't soft.

FINISHED: job 43
