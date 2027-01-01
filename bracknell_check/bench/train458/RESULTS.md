# Job 41: the inside of the old 458

The new inside stands beside the old one (`*_r2`), in the same place, with the same names, and is ready in the form today's importer takes. **How it gets into the game: `NOTES_r2.md`**, about 20 minutes for somebody with Unreal. Not run in Unreal.

| | today | new |
|---|---|---|
| middle coach, triangles | 139,892 | 44,014 with its glass (45,000 allowed) |
| driving coach, one can walk through it | - | 41,670 |
| way between the seats | 36 cm | 65 cm |
| from one driver's wall to the other's | shut | open, 75.9 m |

`look/side_*.jpg`: today on the left, new on the right, from the same six spots, with the same daylight and lamps. The other pictures show the table, the first class, the doors from inside, the way through into the next coach, and (`*_baked`) what the light worked out beforehand looks like by itself, as the game's own material uses it.

## Tests: `python test_r2.py`
```
faces
   SM_In_train458       44014 triangles, 27 materials
   SM_In_train458_DM    41670 triangles, 30 materials
   doors [3484, 2908]
   1 s
holes
   M: 441000 looks from 294 places: {'a face': 405965, 'window': 26614, 'open way': 4888, 'door glass': 3531}; the back of a face 2
   DM: 417000 looks from 278 places: {'a face': 386701, 'window': 24431, 'open way': 2391, 'door glass': 3477}; the back of a face 0
   17 s
walk
   from one driver's wall to the other's: 75.9 m, nothing touched; the narrowest place (0.57 m wide) is at -20.59 m, there he has 13 mm to spare; under the folds 17 mm over his head
   up to the doors: 16 of 16 from the same way
   61 s
sit
   M: 75 of 75 seats are good to sit on; before the knees at least 16 cm; the free place on the way beside the row is at most 0 cm off
   DM: 68 of 68 seats are good to sit on; before the knees at least 16 cm; the free place on the way beside the row is at most 9 cm off
   78 s
fbx
   SM_In_train458            43966 triangles (today 139892), 12 slots, box [-966, -137, 105, 966, 137, 338] cm, lamplight 0.39, daylight 0.05 on average
   SM_In_train458_DM         41614 triangles (today none), 13 slots, box [-966, -137, 105, 834, 137, 338] cm, lamplight 0.40, daylight 0.05 on average
   SM_In_train458_DM_glass      56 triangles (today none),  1 slots, box [-562, -130, 208, 580, 130, 311] cm, lamplight 0.00, daylight 1.00 on average
   SM_In_train458_glass         48 triangles (today 16),  1 slots, box [-562, -120, 208, 562, 120, 301] cm, lamplight 0.00, daylight 1.00 on average
   SM_Train458_DoorsA         3484 triangles (today 2768), 10 slots, box [-472, -141, 98, 551, -128, 322] cm, lamplight 0.16, daylight 0.32 on average
   SM_Train458_DoorsB         2908 triangles (today 2496),  6 slots, box [-551, -141, 98, 472, -128, 322] cm, lamplight 0.15, daylight 0.33 on average
   79 s
all right   (79 s)
```
- **faces**: no two different materials in one plane closer than 4.8 mm.
- **holes**: 858,000 looks from every seat, from the way and from the doorways. Two of them meet the back of a face, both exactly on an edge. What one sees behind a door's glass is today's leaf and was not counted.
- **walk**: radius 0.28 m, height 1.8 m, whole unit of four coaches, today's folds between them. It is tight at the end doors (13 mm to spare) and under the folds (17 mm), because the opening in today's outside is only 1.87 m high; I left the outside alone.
- **sit**: a body made of boxes, 1.75 m tall, on every seat; the place to get up to is free beside every row.
- **fbx**: read back with Blender; size and direction are what `parts.json` says, which the importer in the game checks too.

## What isn't good enough yet
- The first class and the driver's wall are made after one sentence of description.
- The glass screens have no reflections in my pictures as they will have in the game.
- The new door leaves only show after one more step (NOTES_r2.md, 4).
- Everything about sizes inside is worked out, not measured; no photo with a scale was found.

All pictures looked at. After the first round the seats' backs were made anew: they were plainer than today's.

FINISHED: job 41
