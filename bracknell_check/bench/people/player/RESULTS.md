# The player, made anew (1 January 2027)

The owner's own figure, 1.89 m tall, in three outfits. It takes the place of the one from `../r2`, which is gone from there. This one is built from Microsoft's Rocketbox library (see `../rocketbox`), because its skin, cloth and movements look much better than what I had. The face has his shape: I bent the library's heads to points read off two pictures the owner gave for this.

**How does he look?** From three steps away like a man, not like a doll. From half a metre still good: he has pores, stubble and dark eyes, he blinks and looks round. From there one sees that the curls are strips with painted rings, and that there is no glass in the glasses. He can't talk.

| | |
|---|---|
| `out/fbx/SK_Walker_player.fbx` | curls, purple tie-dyed T-shirt, jeans; 18,912 triangles |
| `out/fbx/SK_Walker_player_short.fbx` | cropped hair, yellow T-shirt, jeans; 10,753 |
| `out/fbx/SK_Walker_player_hoodie.fbx` | curls, dark hoodie, dark jeans; 19,177 |
| `out/fbx/walk.json` | how far one whole step of `walk` and of `run` goes, and how long it takes |
| `out/drivers.json.gz` | all three at the wheel: `SM_Driver_player`, `_short`, `_hoodie` |
| `pictures/`, `materials.json` | each outfit has its own clothes; head and hair are the same for all three |
| `look/` | `outfits`, `faces`, `moves`, `in_a_car` |

## Putting him in
- **On foot:** like `../rocketbox`: skeletal mesh with a root and 80 bones, centimetres, z up, looking along +x. Three movements in each file: `walk` and `run` on the spot, `stand` (47 seconds, begins again without a jump).
- **Speeds:** `walk` is made for 1.56 m/s, `run` for 3.2. `7_walk_r7.py` moves him at 1.70 and, with Left Shift, at 6.2 m/s. So play `walk` 1.09 times and `run` 1.9 times as fast, and no foot slides. Better still would be a slower Left Shift: 6.2 m/s is a sprint.
- **His eyes are 1.76 m up;** the game's camera is at 1.65 m.
- **At the wheel:** 0 is the middle of the steering wheel (`steering.middle` of each kind, with the car's own turn), metres, x forward, y left. In his own car instead of the crowd's driver.
- **Materials:** clothes (`person_player`, `person_player_short`, `person_player_hoodie`), head with glasses (`person_player_head`), hair (`person_player_hair`, masked at .40). All two-sided. `extra`: roughness in green, nothing else.
- **Keep him out of the crowd,** and his name out of the files. They say only "player". None of his pictures is on this branch, and no picture's pixel in any texture. Please keep it that way.
- **Never in Unreal yet.** Only read back with Blender.

## Tests: `python test_player.py`, `python ../rocketbox/seat.py out/drivers.json.gz`
```
player: 18912 triangles, 1.88 m tall without the hair, 81 bones, at most 4 a corner (weights 1.000 to 1.000) all right
   pictures there for ['person_player', 'person_player_head', 'person_player_hair'] all right | looks along +x: all right
   read back against what was meant: at most 0.47 mm all right
   walk: 1.56 m/s, soles between -14 and 4 mm over the ground, the last picture is 0.0 mm from the first, a planted foot slides 4 and 2 mm in a second all right
   run: 3.21 m/s, soles between -12 and 95 mm over the ground, the last picture is 0.0 mm from the first, a planted foot slides 26 and 28 mm in a second all right
   stand: 47.0 s, soles -1 to 4 mm, last from first 0.0 mm all right
   glasses: 708 triangles, 5.7 mm off the skin at the nearest in front, -3.7 at the temples and ears; the eyes are 42 mm behind them all right
   hair: 11349 triangles, lowest in front 74 mm over the eyes all right
player_short: 10753 triangles, 1.88 m tall without the hair, 81 bones, at most 4 a corner (weights 1.000 to 1.000) all right
   pictures there for ['person_player_short', 'person_player_head', 'person_player_hair'] all right | looks along +x: all right
   read back against what was meant: at most 0.47 mm all right
   walk: 1.56 m/s, soles between -14 and 4 mm over the ground, the last picture is 0.0 mm from the first, a planted foot slides 4 and 2 mm in a second all right
   run: 3.21 m/s, soles between -12 and 95 mm over the ground, the last picture is 0.0 mm from the first, a planted foot slides 26 and 28 mm in a second all right
   stand: 47.0 s, soles -1 to 4 mm, last from first 0.0 mm all right
   glasses: 708 triangles, 5.7 mm off the skin at the nearest in front, -3.7 at the temples and ears; the eyes are 42 mm behind them all right
   hair: 3190 triangles, lowest in front 76 mm over the eyes all right
player_hoodie: 19177 triangles, 1.89 m tall without the hair, 81 bones, at most 4 a corner (weights 1.000 to 1.000) all right
   pictures there for ['person_player_hoodie', 'person_player_head', 'person_player_hair'] all right | looks along +x: all right
   read back against what was meant: at most 0.47 mm all right
   walk: 1.57 m/s, soles between -11 and 4 mm over the ground, the last picture is 0.0 mm from the first, a planted foot slides 5 and 2 mm in a second all right
   run: 3.22 m/s, soles between -11 and 98 mm over the ground, the last picture is 0.0 mm from the first, a planted foot slides 35 and 37 mm in a second all right
   stand: 47.0 s, soles -2 to 4 mm, last from first 0.0 mm all right
   glasses: 708 triangles, 6.0 mm off the skin at the nearest in front, -3.0 at the temples and ears; the eyes are 42 mm behind them all right
   hair: 11349 triangles, lowest in front 74 mm over the eyes all right
ALL RIGHT

at the wheel
   SM_Driver_player         18912 triangles; hands 0.8 and 0.8 mm off the rim, the deepest 0.7; everything else at least 62 mm from it; to the door 6 cm, to the lowest roof (saloon) 5; behind the wheel 71 cm, under it 77
   SM_Driver_player_short   10753 triangles; hands 0.8 and 0.8 mm off the rim, the deepest 0.7; everything else at least 62 mm from it; to the door 6 cm, to the lowest roof (saloon) 8; behind the wheel 68 cm, under it 77
   SM_Driver_player_hoodie  19177 triangles; hands 0.9 and 0.8 mm off the rim, the deepest 0.7; everything else at least 71 mm from it; to the door 5 cm, to the lowest roof (saloon) 5; behind the wheel 73 cm, under it 77
ALL RIGHT
```
`run` lifts both feet off the ground for a moment, up to 98 mm, as running does.

## How he is made
`paint_head.py`, `paint_clothes.py`, `make_player.py`, then `test_player.py` and `look_player.py`: three minutes. They need the library's folder (`ROCKETBOX`).

- **Head:** `face.npz` holds the finished shape. It comes from 62 of the library's men, whose heads all share one net: their average, moved along the ways in which they differ until eyes, nose, mouth, chin, ears and outline fell on the points of both pictures (about 2 mm off on average, 5 at the ears).
- **Face picture:** one of the library's (`Construction_Male_08`), skin and hair darker, his hairline and brows, no lines on the forehead.
- **Clothes:** `Male_Adult_16` and `Male_Adult_20`, dyed. A print, a name on the shoes, stitched signs on the back pockets and a watch are gone.
- **Hair and glasses** are drawn here (`../r2/player.py`, `parts.py`).

**Licence:** MIT, as the library (`LICENSE_rocketbox.txt`; keep it with the files).

**Weak spots:** the folds of the clothes stay the same at the wheel; the brows look a little smooth from close up; the same T-shirt cut for two outfits.

FINISHED
