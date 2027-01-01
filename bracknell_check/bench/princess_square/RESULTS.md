# Job 51: Princess Square inside

*Begun and built on 1 January 2027 in the evening, because the owner asked how it looks inside. All tests pass. **Nothing has run in Unreal, and where it stands in the town is good to about 3 m only** until the laser's points are here (`HANDOVER.md` says what I need).*

![from the western gallery](look/1_from_the_west_gallery.jpg)
![the western lantern at dusk](look/3_western_lantern_at_dusk.jpg)

| file | what |
|---|---|
| `out/princess_square.json.gz` | 71,134 triangles in 20 pieces, in the same form as the car parks (origin E 486950, N 169194, z 0) |
| | `floors`, `gallery` (the upper floor), `malls` (ceilings below), `band` (1,000 timber slats), `rails`, `columns`, `ceiling`, `lantern_west`, `lantern_east`, `frames` (12 and 6 of them), `escalators`, `walls`, `pilasters`, `shops_up`, `shops_down`, `block`, `signs`, `doors`, `furniture`, and `portal` (the front on Braccan Walk: leave it out if yours has one) |
| `materials.json`, `pictures/` | 57 materials; 12 pictures, all reckoned by `make_pictures.py` |
| `places.json` | the three ways in, what has to be free of your shapes, where the glass roofs stick out |
| `lights.json` | 265 places for lamps, sorted by kind, and which of them need a real light |
| `routes.json`, `views.json`, `look/` | twelve ways on foot, and 16 pictures |
| `FOUND.md` | what is measured, what is read off plans, what it looks like, and every source |
| `make_princess.py`, `look_princess.py`, `test_princess.py` | made, drew and tested it |

## What is in it
- **The hall** on two floors, 34 x 24.4 m in the clear, with the folded band of timber slats, the glass and the oak handrail round it.
- **Both lanterns:** sloping sheets with trees on them, twelve square frames hanging in the western one, six in the eastern one, glass roofs above.
- **The pair of escalators.** They stand still, but one can walk up: 28 steps of 0.19 m.
- **The mall to Braccan Walk** with its sliding doors, **the mall to The Deck,** the way past Shopmobility to The Ring, the lifts on both floors.
- **46 shop fronts,** 33 of them open, with something in every one: shelves, clothes, books, chairs at mirrors, tables in the cafes. One can walk in, as far as the counter at the small ones. The signs only say what is sold. No real names.

## Putting it in
1. **Move it first, if need be.** `PLACE` at the top of `make_princess.py` has the place, the direction and the floor's height. When your laser file is here I do it myself. Until then you could lay it by hand: the doors on Braccan Walk in `places.json` have to meet yours.
2. **Your outside needs real openings** at the three doors, and nothing of it may stand inside the two outlines under `keep_free`. Both glass roofs stick out of a flat roof, the western one up to 98.3 m.
3. **Collision** from the triangles for `floors`, `gallery`, `malls`, `walls`, `rails`, `columns`, `escalators`, `shops_up`, `shops_down`, `block`, `doors`, `furniture`, `pilasters`. None for the rest.
4. **Materials:** v runs upwards, so 1 - v in Unreal. `tile_m` is the size of one tile of a picture, across and up. `see_through` marks the three kinds of glass, `metal` what is metal, and `glow` how strongly something shines, compared with a white wall in the hall.
5. **The sheets change their colour with the hour:** picture x colour, strongest at their lower edge (v = 0), fading over 6.6 m. What I took, red, green, blue from 0 to 1, below and further up: by day 0.66 0.84 1.00 and 0.92 0.96 1.00; afternoon 1.00 0.22 0.03 and 1.00 0.46 0.14; dusk 1.00 0.05 0.36 and 0.24 0.14 1.00. `led`, the dots along the frames, follow in the same colour.
6. **Lamps:** two wide ones in the lanterns, one in each shop near him, every third of the small ones. All the others only glow.

## What is made up
- What the shops look like inside, which shop is which colour, and which ones are empty.
- The mall to The Deck climbs evenly by 1.6 m. Only its two ends are known: 75.4 m here, 77.12 m on The Deck's drawing.
- Two long benches and four bins in the hall.
- The trees are my own, not copies of theirs. The floor's pattern is strewn at random.
- The timber's colour comes from two press photos, as its brightness beside the white wall. By eye it is a golden oak.
- The malls are as high as the gallery's underside, 3.35 m, with two rows of round lamps.

## Tests
`python test_princess.py`. The newest one is `sky`: from every two metres of the twelve ways it looks in 12,000 directions. It found slits of 5 to 60 mm that the other tests had let through (between shop fronts, over the glass doors, above the kiosk), and a wider one at the top of a wall. They are closed.
```
solid
   71134 triangles in 20 pieces and 57 materials; the smallest 0.1 cm2
   4121 bodies, all closed and the right way out; 7890 flat faces, 5 to 13 mm before a body
   two materials in one plane, less than 5 mm apart: 0 places one can see (11 more inside other bodies)
floor
   hall                    3692 places, no floor at 0, something stands at 119, nothing overhead at 0; least room overhead 2.40 m
   to Braccan Walk          780 places, no floor at 0, something stands at 4, nothing overhead at 0; least room overhead 3.32 m
   to The Ring              516 places, no floor at 0, something stands at 4, nothing overhead at 0; least room overhead 2.69 m
   to the lifts             198 places, no floor at 0, something stands at 0, nothing overhead at 0; least room overhead 3.33 m
   to The Deck              940 places, no floor at 0, something stands at 0, nothing overhead at 0; least room overhead 3.31 m
   gallery                 2689 places, no floor at 0, something stands at 147, nothing overhead at 0; least room overhead 3.20 m
   to the lifts upstairs    154 places, no floor at 0, something stands at 0, nothing overhead at 0; least room overhead 2.51 m
glass
   gaps: 3.3 m at x 30.7 y 16.1, 0.1 m at x 0.0 y 15.4
   1044 places round the opening; open only for 3.2 m, round x 30.7, y 16.1, where the escalators arrive
walk
   from braccan walk         59.7 m,  0 steps, none higher than 0.01 m, ends at +0.00 m
   up the left escalator     16.8 m, 28 steps, none higher than 0.19 m, ends at +5.40 m
   up the right escalator    16.8 m, 28 steps, none higher than 0.19 m, ends at +5.40 m
   round the gallery        132.7 m,  0 steps, none higher than 0.00 m, ends at +5.40 m
   upstairs to the lifts     12.6 m,  0 steps, none higher than 0.00 m, ends at +5.40 m
   to the deck               62.9 m,  0 steps, none higher than 0.01 m, ends at +1.61 m
   to the ring               40.6 m,  0 steps, none higher than 0.01 m, ends at +0.01 m
   to the lifts              25.2 m,  0 steps, none higher than 0.00 m, ends at +0.00 m
   into the store             7.8 m,  0 steps, none higher than 0.01 m, ends at -0.01 m
   into the bookshop          4.9 m,  0 steps, none higher than 0.01 m, ends at +5.39 m
   into the nail bar          2.9 m,  0 steps, none higher than 0.01 m, ends at +5.39 m
   into the barber            8.1 m,  0 steps, none higher than 0.01 m, ends at +0.02 m
sky
   213 places, 2556000 looks: 1534 go out through the open doors, 0 through a gap
size
   opening, west to east                wanted  34.00, is  33.95
   opening, south to north              wanted  24.40, is  24.35
   floor of the gallery                 wanted   5.40, is   5.40
   ceiling                              wanted  11.10, is  11.10
   underside of the beam, its middle    wanted  10.20, is  10.20
   ceiling over the northern gallery    wanted   8.70, is   8.70
   ceiling of the malls                 wanted   3.35, is   3.35
   frames in the western lantern        wanted  12.00, is  12.00
   the lowest one, its side             wanted   9.50, is   9.50
   the lowest one, over the floor       wanted  10.42, is  10.42
   from one to the next                 wanted   0.82, is   0.82
   frames in the eastern lantern        wanted   6.00, is   6.00
   slope of the escalators, degrees     wanted  30.00, is  30.03
   white columns                        wanted   7.00, is   7.00
all right
```
FINISHED: job 51, but for its exact place in the town
