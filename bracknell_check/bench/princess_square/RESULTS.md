# Job 51: Princess Square inside

*Built on 1 January 2027, because the owner asked how it looks inside. On 2 January the laser's points came: now it has its true size, its true place and the lanterns' real tops. All tests pass. **Nothing has run in Unreal.** Still open: how your outside stands there, and where exactly the mall to The Deck ends.*

![from the western gallery](look/1_from_the_west_gallery.jpg)
![the western lantern at dusk](look/3_western_lantern_at_dusk.jpg)

| file | what |
|---|---|
| `out/princess_square.json.gz` | 74,778 triangles in 20 pieces, in the same form as the car parks (origin E 486945, N 169197, z 0) |
| | `floors`, `gallery` (the upper floor), `malls` (ceilings below), `band` (1,000 timber slats), `rails`, `columns`, `ceiling`, `lantern_west`, `lantern_east`, `frames` (12 and 6 of them), `escalators`, `walls`, `pilasters`, `shops_up`, `shops_down`, `block`, `signs`, `doors`, `furniture`, and `portal` (the front on Braccan Walk: leave it out if yours has one) |
| `materials.json`, `pictures/` | 58 materials; 12 pictures, all reckoned by `make_pictures.py` |
| `places.json` | the three ways in, the front on Braccan Walk, what has to be free of your shapes, where both lanterns have their windows |
| `in/` | the laser's points |
| `lights.json` | 282 places for lamps, sorted by kind, and which of them need a real light |
| `routes.json`, `views.json`, `look/` | twelve ways on foot, and 16 pictures |
| `FOUND.md` | what is measured, what is read off plans, what it looks like, and every source |
| `make_princess.py`, `look_princess.py`, `test_princess.py` | made, drew and tested it |

## What is in it
- **The hall** on two floors, 31.8 x 22.8 m in the clear, with the folded band of timber slats, the glass and the oak handrail round it.
- **Both lanterns:** sloping sheets with trees on them, twelve square frames hanging in the western one, six in the eastern one, upright windows over them and a dark roof on top.
- **The pair of escalators.** They stand still, but one can walk up: 28 steps of 0.18 m.
- **The mall to Braccan Walk** with its sliding doors, **the mall to The Deck,** the way past Shopmobility to The Ring, the lifts on both floors.
- **51 shop fronts,** 36 of them open, with something in every one: shelves, clothes, books, chairs at mirrors, tables in the cafes. One can walk in, as far as the counter at the small ones. The signs only say what is sold. No real names.

## Putting it in
1. **It stands where it belongs.** The western lantern is good to 0.05 m, the rest of the hall to about 0.3 m, the doors on Braccan Walk to 0.5 m, those to The Ring to 1 m, those to The Deck to about 5 m along their mall. `PLACE` at the top of `make_princess.py` moves and turns everything, if your outside should stand differently.
2. **Your outside needs real openings** at the three doors, and nothing of it may stand inside the two outlines under `keep_free`. `front` has the two ends of the frame over the doors on Braccan Walk, flush with the real front. **Both lanterns need windows in your roof:** `lanterns` has their middle, sill and eaves. If your roof is closed there, let the material `lantern_glass` glow by day.
3. **Collision** from the triangles for `floors`, `gallery`, `malls`, `walls`, `rails`, `columns`, `escalators`, `shops_up`, `shops_down`, `block`, `doors`, `furniture`, `pilasters`. None for the rest.
4. **Materials:** v runs upwards, so 1 - v in Unreal. `tile_m` is the size of one tile of a picture, across and up, in the units u and v count in. `see_through` marks the three kinds of glass, `metal` what is metal, and `glow` how strongly something shines, compared with a white wall in the hall.
5. **The sheets change their colour with the hour:** picture x colour, strongest at their lower edge (v = 0), fading over 6.6 m. What I took, red, green, blue from 0 to 1, below and further up: by day 0.66 0.84 1.00 and 0.92 0.96 1.00; afternoon 1.00 0.22 0.03 and 1.00 0.46 0.14; dusk 1.00 0.05 0.36 and 0.24 0.14 1.00. `led`, the dots along the frames, follow in the same colour.
6. **Lamps:** two wide ones in the lanterns, one in each shop near him, every third of the small ones. All the others only glow.

## What is made up
- What the shops look like inside, which shop is which colour, and which ones are empty.
- The mall to The Deck climbs evenly by 0.84 m. Only its two ends are known: 76.28 m here, 77.12 m on The Deck's drawing.
- Two long benches and four bins in the hall.
- The trees are my own, not copies of theirs. The floor's pattern is strewn at random.
- The timber's colour comes from two press photos, as its brightness beside the white wall. By eye it is a golden oak.
- The malls are as high as the gallery's underside, 3.13 m, with two rows of round lamps.
- What the eastern lantern looks like high up, over the white block, no photo shows. There it is plain and dark.

## Tests
`python test_princess.py`. The newest one is `laser`: it drops every one of the laser's beams onto the model. Nothing looks out of the real roof, both lanterns stand under theirs, and the gallery, the doors and the front lie where the beams met them. `sky`: from every two metres of the twelve ways it looks in 12,000 directions. It found slits of 5 to 60 mm that the other tests had let through (between shop fronts, over the glass doors, above the kiosk), and a wider one at the top of a wall. They are closed.
```
solid
   74778 triangles in 20 pieces and 58 materials; the smallest 0.1 cm2
   4388 bodies, all closed and the right way out; 8278 flat faces, 5 to 11 mm before a body
   two materials in one plane, less than 5 mm apart: 0 places one can see (3 more inside other bodies)
floor
   hall                    3692 places, no floor at 0, something stands at 119, nothing overhead at 0; least room overhead 2.25 m
   to Braccan Walk         1001 places, no floor at 0, something stands at 4, nothing overhead at 0; least room overhead 3.11 m
   to The Ring              480 places, no floor at 0, something stands at 2, nothing overhead at 0; least room overhead 3.11 m
   to the lifts             198 places, no floor at 0, something stands at 0, nothing overhead at 0; least room overhead 3.11 m
   to The Deck             1210 places, no floor at 0, something stands at 0, nothing overhead at 0; least room overhead 3.10 m
   gallery                 2689 places, no floor at 0, something stands at 147, nothing overhead at 0; least room overhead 2.99 m
   to the lifts upstairs    154 places, no floor at 0, something stands at 0, nothing overhead at 0; least room overhead 2.44 m
glass
   gaps: 3.3 m at x 30.7 y 16.1, 0.1 m at x 19.5 y 24.4, 0.1 m at x 13.6 y 24.4, 0.1 m at x 8.9 y 24.4, 0.1 m at x 0.0 y 15.4
   1044 places round the opening; open only for 3.2 m, round x 30.7, y 16.1, where the escalators arrive
walk
   from braccan walk         63.5 m,  0 steps, none higher than 0.01 m, ends at -0.00 m
   up the left escalator     15.7 m, 28 steps, none higher than 0.18 m, ends at +5.05 m
   up the right escalator    15.7 m, 28 steps, none higher than 0.18 m, ends at +5.05 m
   round the gallery        124.0 m,  0 steps, none higher than 0.00 m, ends at +5.05 m
   upstairs to the lifts     11.8 m,  0 steps, none higher than 0.00 m, ends at +5.05 m
   to the deck               71.5 m,  0 steps, none higher than 0.01 m, ends at +0.85 m
   to the ring               36.6 m,  0 steps, none higher than 0.01 m, ends at +0.01 m
   to the lifts              23.5 m,  0 steps, none higher than 0.00 m, ends at -0.00 m
   into the store             7.3 m,  0 steps, none higher than 0.01 m, ends at -0.01 m
   into the bookshop          4.6 m,  0 steps, none higher than 0.01 m, ends at +5.04 m
   into the nail bar          2.7 m,  0 steps, none higher than 0.01 m, ends at +5.04 m
   into the barber            7.6 m,  0 steps, none higher than 0.01 m, ends at +0.01 m
sky
   207 places, 2484000 looks: 1393 go out through the open doors, 0 through a gap
size
   opening, west to east                wanted  31.79, is  31.74
   opening, south to north              wanted  22.81, is  22.77
   floor of the gallery                 wanted   5.05, is   5.05
   ceiling                              wanted  10.38, is  10.38
   underside of the beam, its middle    wanted   9.54, is   9.54
   ceiling over the northern gallery    wanted   8.13, is   8.14
   ceiling of the malls                 wanted   3.13, is   3.13
   frames in the western lantern        wanted  12.00, is  12.00
   the lowest one, its side             wanted   8.88, is   8.88
   the lowest one, over the floor       wanted   9.74, is   9.74
   from one to the next                 wanted   0.77, is   0.77
   frames in the eastern lantern        wanted   6.00, is   6.00
   slope of the escalators, degrees     wanted  30.00, is  30.04
   white columns                        wanted   7.00, is   7.00
laser
   4049 beams meet the building from above, 20 went in through its glass strips; at 0 it looks out of the roof by more than 0.15 m
   western lantern: its middle is 0.06 m from the middle of the roof the laser saw over it (136 points); that roof stands out over the windows by 0.82 m
   eastern lantern: its roof stands out over the windows by 0.66 m in the west and 0.35 m in the north
   floor of the gallery at 81.33 m; through the glass the laser saw a deck at 81.25 m (56 points)
   floor at the doors 76.28 m, the paving before them 76.26 m (27 points)
   front on Braccan Walk: 10 points of its upper edge lie -0.57 to 0.03 m before the frame, in the middle 0.01
all right
```
FINISHED: job 51
