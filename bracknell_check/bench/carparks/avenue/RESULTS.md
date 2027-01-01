# Jobs 45 and 50: The Avenue car park, inside and outside

*The inside was made anew on 1 January 2027 from the survey of January 2020 (job 45), the outside the same day (job 50). Both files have the same origin and belong together. All tests pass.*

![from Millennium Way, at the spot you named](look/13_from_millennium_way.jpg)
![the way in, with the eastern stair tower](look/17_way_in_with_the_east_tower.jpg)

| file | what |
|---|---|
| `out/avenue_r2.json.gz` | the inside, 86,760 triangles in 13 pieces (origin E 487040, N 169540, z 0): `level_lg`, `level_g`, `level_1` to `level_4` (each floor with the ramps that leave it, rails, paint, signs, and the beams over it), `columns`, `cores` and `roof_heads` (three stair towers, the lifts, the plant on the top deck), `hall` (glass, to The Avenue), `entrance` (two lanes), and the barriers' arms: **`arms_up` shows, `arms_down` is hidden** (since the evening of 1 January both are pieces of their own) |
| `out/avenue_outside_r2.json.gz` | **the outside, 50,210 triangles in 11 pieces** (the same origin): `bands`, `slats`, `planting`, `braces`, `shutter`, `sign`, `hedge`, `paving`, `stair_heads`, `east_wall`, `west_wall` |
| `cars.json` | **1,192 bays; the council says 1,194.** Blue badges exactly as by the council: 16, 16, 8, 10, 10, 8. Taken at 8, 11, 14, 18 and 22 h: 178, 801, 925, 549, 238 |
| `openings.json` | the three ways in, the room both ramps need, the height of each floor, the ground, **where my top deck ends in the air over the shops**, and the neighbours |
| `materials.json`, `pictures/` | 44 materials for both files; weathered planks with moss at their feet, and ivy, both reckoned by `make_pictures.py` |
| `routes.json`, `views.json`, `look/` | what the tests drive and walk; 18 pictures |

Credit for the survey: "Environment Agency LIDAR, Open Government Licence v3.0. (c) Environment Agency copyright and/or database right 2020. All rights reserved."

## The outside is different from your description in five points
The laser says so, and pictures on the page of the firm that built it say the same ([Delineate, Bracknell regeneration](https://delineate.co.uk/bracknell-regeneration/), for looking only; nothing of them is in any file here).
1. **The tiers aren't level. They climb with the ramps behind them, 1 in 10.** The top band's upper edge lies at 84.0 m at the outer ends of both halves (E 487007 and 487076) and at 81.6 m next to the gap. Each storey is the same, 3.06 m lower. From the street that is easy to miss. **So your open question has an answer: there is no fifth tier and no wall.** The lowest band comes down from 71.7 m at the outer ends to 69.4 m next to the gap, and what is left under it is hedge.
2. **Not only the gap is planted, but all three straight parts:** over the way in (E 487076 to 487095), the gap (E 487037 to 487046) and next to the western tower (E 486999 to 487007). They reach from 74.9 to 87.0 m, each with white braces in the shape of an X: four fields, two and two. Under the gap and the western one it is closed with dark blades; under the eastern one is the long green board and the way in.
3. **Both stair towers have a round end,** not only the western one. Their planks stand upright to the wall, with a band at every floor. Roofs at 87.2 m, rims at 87.4 m.
4. **The planks are turned by 45 degrees,** one way in one tier and the other way in the next, and mirrored in the two halves. So each tier is open from one side and closed from the other. They are 0.25 x 0.05 m, one every 0.35 m, 965 in all before the ramps, and a light-grey post stands behind every twentieth. (The game has 9.5 cm wide slats every 19 cm today. I counted them in the pictures against the storey of 3.06 m, which is measured.) The bands are channels of dark blue-grey steel, 0.28 m high, and look black from a distance.
5. **Each half is open below at its outer end,** where the lowest ramp comes up: two columns, a low wall, rails. I paved the ground there (`paving`), because yours has to lie lower inside the outline. The hedge begins further in and follows the lowest band down.

## What the points and the map show beyond LASER.md
- **The way in and out is at the north-east corner.** OpenStreetMap has the two lanes: way 503709223, from the junction on Millennium Way (E 487089.9, N 169582.4) to E 487088.6, N 169571.2. The street lies at 69.0 m there, the lowest floor at 68.85 m.
- **Each ramp is one lane, 4.9 m wide, and turns right at both ends.** At the top it goes round a small opening through all floors: 2 x 3.8 m, at E 487011 to 487013 and at E 487069 to 487071. In the middle, 1 in 10. At its lower end it bends into the building, banked inwards by 8 %, and reaches the floor at about N 169567, E 487035 and 487047.
- **Floor edges show on every storey, always 3.05 m under each other,** down to the lowest.
- **Where the columns stand:** the top deck has small ridges, up to 0.08 m high, 15.5 m apart. Steel beams that long are made with a slight upward bend. So the low lines between are the columns, 12.5, 28, 43.5 and 59 m north of the south front, and under each ridge runs an aisle.
- **The top deck isn't quite flat:** 84.05 to 84.2 m in most places, up to 84.7 m in the south-east.
- **The west and the east side are straight lines.** The map's outline goes up to 1.4 m too far in the west and 2 m in the east. In the west a wall, 0.44 m thick, reaches 86.57 m; in the east a strip 1.1 m thick, 87.0 m high. I read the strip as planting, like the rest. My floors now end at both.
- **On the top deck bushes stand behind both ramps,** a metre wide and about as high.
- **The lifts' block** is 9 x 15.5 m, its roof 87.7 m, its south end 89.3 m. West and east of it stand two places full of plant, up to 2.5 m high, and further north a pair of heads 3.2 m high.
- **The real top deck goes on for 13 to 17 m south of your outline,** over the shops, to a line from (486987, 169503) to (487080, 169486).

## What I made up
- **East ramp up, west ramp down.** Nobody knows. I took this way round because up to the top one then needs only right turns.
- The arrows on the floors, the cross aisles, bays of 2.4 x 4.8 m, colours of the floors, lamps, signs, walls and rails, the lifts inside, ticket machines, barriers, the glass hall, motorcycles (14), charging posts (4), and a room for plant behind the northern row on floors G to 3.
- Inside the round towers: two flights a storey, the half landing in the round end (that much the pictures show), the rest as it fits.
- **Outside:** that the western wall goes down to the ground; plain white panels under the eastern strip; the door in the dark blades by the western tower, which lets the stairs out to the street; how the ivy hangs; the letters on the green board are plain ones. The shops' signs on the eastern tower are left out on purpose.
- The colours are by eye, from pictures in different light.

## For the PC
- **The whole old outside of the car park goes,** slats, black bands, drum and stair heads. Lay both files at the same place. Nothing has to be cut open.
- **Yours to close: the south edge of my top deck, which ends in the air over the shops,** from (486987.4, 169518.4) by way of (487027.6, 169514.3), (487042.1, 169512.2) and (487079.2, 169506.4) to (487089.4, 169541.0), surface at 84.05 to 84.7 m. A wall 1.1 m high stands on it. Every corner with its height is in `openings.json`.
- **The ground has to lie at 68.1 m or lower inside the outline.** Yours rises to 71.8 m towards The Avenue. Along the front my hedges, towers and blades reach 0.24 m or more into the pavement of the survey, 68.5 m in the west to 69.0 m in the east, and the lowest floor's edge goes down to 67.95 m all round, so that nobody looks in under it.
- **The lowest floor lies in the ground** in the south and the east: the survey has 70.2 to 71.9 m there, 1.5 to 3 m over it. So a closed wall stands along those sides, up to the next floor, and behind the planks of the eastern tower up to 71.15 m.
- **At the way in both lanes end at 69.0 m,** at E 487084.7 to 487092.7, N 169574.9. That is the survey's ground there; Millennium Way itself lies at 68.9 m at this place. If your street is lower, let it rise to that, or the cars meet a step.
- **West side:** if the department store in the game ends at the map's outline, a slit of up to 1.4 m is open to the sky between it and my wall. Nobody sees it from the street or the decks.
- **Two things I didn't build, because they aren't the car park:** a wall full of ivy east of the eastern tower (from E 487100.3 on, N 169571 to 169571.7, 72.6 m high, ground at 70.6 m), and planting with white braces along the south side over the shops, which the same pictures show.
- **Two blocks in the southern corners** may be further stairs of the car park: E 486989.5 to 486995, N 169514 to 169526.5, 87.5 m high, and E 487080 to 487082.5, N 169510 to 169517, 87.4 m high. `LASER.md` counts the first as the neighbour's, so my floors run on there as in your outline. Eighteen bays would go if it is theirs.
- **Pictures:** `timber` has a tile of 3.50 m with 14 different planks side by side; v = 0 is every plank's foot. `ivy` has a tile of 1.60 m. u and v are in metres, so divide by the tile. **v runs upwards, and Unreal counts it from a picture's upper edge: take 1 - v,** or the moss sits at the planks' heads and the ivy hangs upside down. Normals have green down, which is right once v is turned. `grille` (guard rails in the towers) needs the same mask as at High Street: solid where u modulo 0.10 m is below 0.018 m.
- The lamps' shining side is a material of its own (`lamp`): glow, and a few wide lights for each floor. In the evening one sees them through the planks, as in the pictures.
- If it costs too much at a distance: `slats`, `stair_heads` and `bands` are two thirds of the outside.

## Tests
`python ../kit_test.py . 60000 0 solid file=avenue_outside_r2.json.gz` (the outside alone)
```
50210 triangles in 11 pieces and 13 materials; the smallest 3.1 cm2
solid
   1966 bodies, all closed and the right way out; 144 flat faces, 5 to 6 mm before a body
   two materials in one plane, less than 5 mm apart: 0 places one can see (0 more inside other bodies)
all right   (2 s)
```
`python ../kit_test.py . 150000 1194 also=avenue_outside_r2.json.gz` (both together; the inside alone passes, too, with 86,760 of 90,000 triangles)
```
136970 triangles in 24 pieces and 44 materials; the smallest 0.5 cm2
solid
   5397 bodies, all closed and the right way out; 8756 flat faces, 5 to 13 mm before a body
   two materials in one plane, less than 5 mm apart: 0 places one can see (66 more inside other bodies)
bays
   1192 bays (deck 1: 198, deck 2: 199, deck 3: 201, deck 4: 200, deck 5: 200, deck 6: 194), wanted 1194: -0.2 %; a car stands in each without touching anything: True; taken at 8 h: 178, 11 h: 801, 14 h: 925, 18 h: 549, 22 h: 238
car
   in from Millennium Way, up the east ramps, round the top deck, down the west ramps and out: 1333 m, 13328 places looked at; heights 68.85 to 84.47; tightest bend 4.40 m at the back axle (this car can do 4.04); steepest 1 in 7.9, the slope changes by at most 0.075 within a metre; least headroom 2.14 m; something nearer than 0.2 m: 0 times
walk
   north_west: from the decks 0, 1, 2, 3, 4, 5 to the street at 68.50 m; from the highest 88 m and 92 steps, none higher than 0.18 m
   north_east: from the decks 0, 1, 2, 3, 4, 5 to the street at 68.97 m; from the highest 89 m and 92 steps, none higher than 0.18 m
   south: from the decks 0, 1, 2, 3, 4, 5 to the street at 72.01 m; from the highest 58 m and 73 steps, none higher than 0.18 m
all right   (16 s)
```
`python test_outside.py` (nothing in an opening, nothing in a ramp, pictures)
```
openings: straight lines through each, one every 0.1 m, 0.8 m before it to 0.8 m behind it
   way in and out, two lanes, to Millennium Way: 1659 lines, 0 touch something
   door in the closed part of the front: the way out of the north-west stairs: 220 lines, 0 touch something
   door of the hall to The Avenue: 506 lines, 0 touch something
ramps: lines up, across and along, from 0.05 m over the surface to 2.2 m, against the outside alone
   west ramps: 23335 lines, 0 touch something; from the edge of the ramp to the nearest plank, band or plant 0.05 to 0.34 m over its surface: 0.15 m at least, 0.58 m in the middle
   east ramps: 23335 lines, 0 touch something; from the edge of the ramp to the nearest plank, band or plant 0.05 to 0.34 m over its surface: 0.22 m at least, 0.81 m in the middle
materials and pictures
   planks: v from 0.00 to 3.49 m on a picture of 3.50 m, so its foot with the moss shows once
   timber: on 100.0 % of its surface a metre of the picture is a metre (within a quarter)
   ivy: on 91.4 % of its surface a metre of the picture is a metre (within a quarter)
50210 triangles outside, 60000 allowed
all right
```
`python ../kit_under.py . ../in/ground_avenue.csv.gz also=avenue_outside_r2.json.gz` (new on 1 January in the evening: can one look in under the lowest floor from the street, where the ground was lowered for it?)
```
avenue: 748 places along 374 m of outline
one looks in under it, over the ground: 0 places
only where the ground slopes down before the wall: 0 places
all right
```
`python ../kit_laser_r2.py out/avenue_r2.json.gz ../in/laser_avenue.csv.gz also=avenue_outside_r2.json.gz not=486985,169514,486996.2,169526.5 not=487077.5,169505,487085.6,169517.5` (both against the survey, the towers and the edge of the top deck included)
```
avenue_r2.json.gz and avenue_outside_r2.json.gz
18136 first returns over the model, 966 of them from the side or from a rim; the middle one 0.023 m off (model minus laser -0.000); within 15 cm 96.3 %, within 50 cm 97.3 %
those hit: planting ivy 211, slats timber 146, level_4 frame 78, level_4 top_deck 67, roof_heads galvanised 58, level_3 frame 38, stair_heads band 35, cores wall_white 32, level_3 aisle 32
0 of 447 cells of 4 m more than 30 cm off
all right
```
**Left out are only the two blocks in the southern corners** (see above). With them in it, 95.1 % lie within 15 cm, and 7 of 457 cells are off, all of them there. Before job 50 five places had to be left out; the planks' top edge, the east side and the neighbour's stairs are right now. Job 40 had 67.2 % and 82 cells.

FINISHED: job 45

FINISHED: job 50
