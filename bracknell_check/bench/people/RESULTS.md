# Job 42: people who don't look like dolls (31 December 2026)

Eight grown-ups, nobody real: four women and four men, from 25 to 71 years old, 1.60 to 1.84 m tall, thin to heavy, of different skin and hair, in plain clothes without any sign or word on them. Each sits at the wheel, stands, and walks.

**Do they still look like dolls?** At the wheel, seen through a car's windows: no (`look/through_a_car.jpg`). Standing and walking, from about three metres on: no; they look like people in a good game of some years ago, and the walk looks natural. From half a metre: a little. The hair is a solid form with strands painted on it, the mouth stands still, and nobody blinks. So: **good enough for drivers and for people in the street, not for somebody one talks to.**

| | |
|---|---|
| `out/drivers.json.gz` | the eight at the wheel, 6,448 to 6,850 triangles each |
| `out/walkers.json.gz` | the eight standing at ease, and as 24 poses of one whole step (left heel to left heel) |
| `out/fbx/SK_Walker_*.fbx`, `walk.json` | the same walk with a skeleton of 15 bones and one animation, for Unreal's own importer; not asked for, but the easiest way to many walkers |
| `pictures/` | one colour and one normal picture for each, 1024 x 1024; `materials.json` says which belongs to whom |
| `look/` | `faces`, `drivers`, `through_a_car`, `standing`, `walk_side`, `walk_front`: all looked at |

## How they get into the game
- **Frame:** metres, x forward, y to the left, z up, as in the other jobs; so in Unreal (100 x, -100 y, 100 z), and the corners of every triangle in the other order.
- **Drivers:** 0 is the middle of the steering wheel. Put them where `../cars/unreal_drive/drive_kinds.json` has `steering.middle`, with the car's own turn. The hands hold a rim of 36 cm across and 3.3 cm thick that leans by 26 degrees: that is the wheel of all ten kinds. They fit under every roof and behind every door.
- They look along the road, so they sit right in the seven cars and vans where the eye is about 49 cm behind the wheel. In `mpv`, `van` and `panelvan` the car's own eye place is up to 10 cm away from theirs; from outside nobody sees it.
- **What I couldn't test:** the seats. Their shape isn't on this branch. The last line of the drivers' test says how far the bodies reach back and down; where the game's seat stands further forward, move the driver forward by that much, at most 3 cm, or the hands come off the wheel.
- **Which of them drives:** the number of the car, divided by eight, the rest. Then the same car always has the same driver.
- **Walkers, with the FBX:** import as skeletal mesh with animation, at any speed of pictures: one whole step takes `seconds` and goes `stride` metres (`walk.json`), and the game moves them by that; then no foot slides. The arms are made 28 degrees away from the body, and the animation lets them hang.
- **Walkers, without a skeleton:** 24 sets of corners for each in `poses` (tenths of a millimetre).
- Never in Unreal yet: neither the shapes nor the FBX.

## Tests: `python test_people.py`
```
drivers   (the narrowest car leaves 32 cm from the driver's middle to the door's inner side; the lowest roof, saloon, is 56 cm over the middle of the wheel)
   SM_Driver_woman_30 6518 triangles; hands 1.7 and 1.7 mm off the rim's skin, deepest 0.0 mm in it; everything else at least 31 mm from the rim; to the door 6 cm, to that roof 14; 9000 looks at neck, wrists, hips, ankles: 0 gaps
   SM_Driver_man_36 6515 triangles; hands 1.8 and 1.5 mm off the rim's skin, deepest 0.0 mm in it; everything else at least 34 mm from the rim; to the door 1 cm, to that roof 8; 9000 looks at neck, wrists, hips, ankles: 0 gaps
   SM_Driver_man_55 6844 triangles; hands 1.1 and 1.5 mm off the rim's skin, deepest 0.0 mm in it; everything else at least 40 mm from the rim; to the door 7 cm, to that roof 10; 9000 looks at neck, wrists, hips, ankles: 0 gaps
   SM_Driver_woman_62 6518 triangles; hands 1.4 and 1.5 mm off the rim's skin, deepest 0.0 mm in it; everything else at least 39 mm from the rim; to the door 10 cm, to that roof 17; 9000 looks at neck, wrists, hips, ankles: 0 gaps
   SM_Driver_man_28 6448 triangles; hands 1.8 and 1.9 mm off the rim's skin, deepest 0.0 mm in it; everything else at least 41 mm from the rim; to the door 3 cm, to that roof 7; 9000 looks at neck, wrists, hips, ankles: 0 gaps
   SM_Driver_woman_42 6515 triangles; hands 1.6 and 1.6 mm off the rim's skin, deepest 0.0 mm in it; everything else at least 28 mm from the rim; to the door 4 cm, to that roof 16; 9000 looks at neck, wrists, hips, ankles: 0 gaps
   SM_Driver_man_71 6850 triangles; hands 1.4 and 1.7 mm off the rim's skin, deepest 0.0 mm in it; everything else at least 36 mm from the rim; to the door 7 cm, to that roof 14; 9000 looks at neck, wrists, hips, ankles: 0 gaps
   SM_Driver_woman_25 6507 triangles; hands 1.6 and 1.0 mm off the rim's skin, deepest 0.0 mm in it; everything else at least 28 mm from the rim; to the door 8 cm, to that roof 18; 9000 looks at neck, wrists, hips, ankles: 0 gaps
   what a seat has to leave free, from the middle of the wheel: the back reaches 77 cm behind it (man_28), the seat of the trousers 49 cm under it (woman_62), the soles 70 cm (man_28)
walkers
   SM_Walker_woman_30 1.69 m tall, 6458 triangles; one whole step 1.30 m; lowest corner -2.0 to 0.7 mm; a standing foot slides 1 mm a pose at most, 0 on average; 28200 looks: 0 gaps standing, 0 walking
   SM_Walker_man_36 1.82 m tall, 6454 triangles; one whole step 1.40 m; lowest corner -2.1 to 0.7 mm; a standing foot slides 1 mm a pose at most, 0 on average; 28200 looks: 1 gaps standing, 3 walking
   SM_Walker_man_55 1.78 m tall, 6782 triangles; one whole step 1.36 m; lowest corner -2.3 to 0.8 mm; a standing foot slides 0 mm a pose at most, 0 on average; 28200 looks: 1 gaps standing, 3 walking
   SM_Walker_woman_62 1.64 m tall, 6456 triangles; one whole step 1.26 m; lowest corner -1.8 to 0.7 mm; a standing foot slides 0 mm a pose at most, 0 on average; 28200 looks: 0 gaps standing, 2 walking
   SM_Walker_man_28 1.85 m tall, 6387 triangles; one whole step 1.43 m; lowest corner -2.4 to 0.8 mm; a standing foot slides 0 mm a pose at most, 0 on average; 28200 looks: 1 gaps standing, 3 walking
   SM_Walker_woman_42 1.65 m tall, 6453 triangles; one whole step 1.27 m; lowest corner -1.8 to 0.7 mm; a standing foot slides 0 mm a pose at most, 0 on average; 28200 looks: 0 gaps standing, 5 walking
   SM_Walker_man_71 1.71 m tall, 6782 triangles; one whole step 1.32 m; lowest corner -2.2 to 0.8 mm; a standing foot slides 0 mm a pose at most, 0 on average; 28200 looks: 0 gaps standing, 1 walking
   SM_Walker_woman_25 1.62 m tall, 6453 triangles; one whole step 1.24 m; lowest corner -1.6 to 0.7 mm; a standing foot slides 0 mm a pose at most, 0 on average; 28200 looks: 0 gaps standing, 0 walking

all right   (3 s)
```
Looks: from all round at neck, wrists, hips and ankles; a gap is where one sees the inside of a surface. The few that are left while they walk lie under the arms, 1 to 5 of 28,200. `make_fbx.py` reads every FBX back and measures it against the 24 poses: at most 0.00 mm.

## How they are made
`python make_people.py sit`, `stand`, then `pack`, then `make_fbx.py`: 25 minutes, 1 GB. Each body is first a set of distances in space (`kit.py`): skull, muscles, cloth with folds where joints bend. From that comes a fine net of half a million triangles, over it a thin one, and the fine one's colour and relief are painted on it (`face`, `hair`, `body`, `wear`, `paint`). Who is who, with every number: `people.py`. The walk (`walk.py`) begins with the feet: each stands still from heel to toe while the body goes over it; hips and knees follow.

**The base:** the job asks for MakeHuman's mesh and shapes (CC0). They aren't in here: on my side the command that would have fetched them was refused, and I didn't look for a way round. Instead the heads begin as an average face of 468 points, the canonical face model of Google's MediaPipe (Apache License 2.0, `base/README.md`), pulled into eight different ones; everything else is drawn here. No photo was used.

**Made up:** all of it, faces, ages and clothes. If one of them looks like somebody, it is chance.

**Weak spots:** the mouths are a little open and nobody smiles; collars and hems are cut straight, with small teeth where cloth meets cloth; the bob of the woman of 62 has a small dark notch on top.

FINISHED: job 42
