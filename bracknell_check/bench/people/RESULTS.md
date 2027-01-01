# Job 42: people who don't look like dolls (second round, 1 January 2027)

Eight grown-ups, nobody real, and one more: **the player**, the owner's own figure. Bodies, hands, clothes and shoes are new, from MakeHuman (CC0). **The first round of 31 December is gone from this folder:** its people looked like dolls below the neck. It stays in GitHub's history (commit b810265).

**Do they still look like dolls?** I looked at each of them: standing from the front and from behind, and at the wheel from the front, from behind and through the side window. In a car and in the street: no. They stand with their weight on one leg, cloth falls in folds, hands close round the wheel. From half a metre: yes, a little. The faces don't move, nobody blinks, the women's hair is strips with painted strands. **So: good for drivers and for people in the street, and for the player seen from a few steps behind. Not for talking to.**

| | |
|---|---|
| `r2/out/drivers.json.gz` | the eight at the wheel, 5,897 to 6,980 triangles each |
| `r2/out/walkers.json.gz` | the eight standing at ease, and as 24 poses of one whole step |
| `r2/out/player.json.gz` | the player in two outfits, `player` (purple tie-dyed T-shirt, white shoes) and `player_hoodie` (dark hoodie): at the wheel, standing, walking; 25,586 and 27,420 triangles |
| `r2/out/fbx/SK_Walker_*.fbx`, `walk.json` | all ten with a skeleton of 15 bones and two movements: `walk`, and `stand` (8 seconds of waiting: he breathes, looks about) |
| `r2/pictures/`, `r2/materials.json` | 2048 x 2048 for each: colour, relief, one more (below), and the hair; who has which |
| `r2/look/` | `faces`, `drivers`, `through_a_car`, `standing`, `walk_side`, `walk_front`, `walk_behind`, `one_step`, `player`, `player_in_a_car` |

## How they get into the game
- **Frame:** metres, x forward, y to the left, z up, as in the other jobs; so in Unreal (100 x, -100 y, 100 z), and the corners of every triangle in the other order. The FBX files are in centimetres, z up, and look along +x.
- **Two materials a person.** The body's has to be **two-sided**: collars, cuffs and hems have no inner side of their own. The hair's is masked (`clip` .40) and two-sided.
- **The third picture, `extra`** (not sRGB): green is the roughness of every place. Red says where the top may be dyed, blue where the trousers may. Multiply by a tint for each copy, and make each copy 96 to 104 % as tall: then the same eight pass for fifty.
- **Drivers:** 0 is the middle of the steering wheel: `steering.middle` in `../cars/unreal_drive/drive_kinds.json`, with the car's own turn. The hands hold a rim of 36 cm across and 3.3 cm thick that leans by 26 degrees, the wheel of all ten kinds. They fit under every roof and behind every door.
- **At the wheel** player_hoodie and woman_30 have a relief picture of their own (`person_..._sit`), because their cloth falls in other folds there. The others keep theirs.
- **What I couldn't test:** the seats. Their shape isn't on this branch. The last line of the drivers' test says how far the bodies reach back and down. Where the game's seat stands further forward, move the driver forward, at most 3 cm, or the hands come off the wheel.
- **Which of them drives:** the number of the car, divided by eight, the rest. Then the same car always has the same driver.
- **Walkers:** import the FBX as a skeletal mesh with both animations. One whole step of `walk` takes `seconds` and goes `stride` metres (`walk.json`), and the game moves them by that; then no foot slides. `stand` is for bus stops. Without a skeleton: 24 sets of corners in `poses` (tenths of a millimetre).
- **Many at once** (from a look round the web, not tried): plain skeletal mesh components with one looped walk and a start by chance, moved by a script, no Character class. Lighter copies at 8, 20 and 50 m: about 3,000, 1,200 and 400 triangles. Unreal makes those itself.
- **The player:** in his own car `SM_Driver_player` instead of the crowd's driver; he sits 4 cm lower and further forward than others of his height would, because of roofs and headrests. On foot `SK_Walker_player.fbx`, seen from behind. He isn't one of the eight, so nobody meets himself in the street.
- **Never in Unreal yet:** neither the shapes nor the FBX files.

## Tests: `python test2.py drivers walkers`, `python test2.py player`
```
drivers   (the narrowest car leaves 32 cm from the driver's middle to the door's inner side; the lowest roof, saloon, is 56 cm over the middle of the wheel)
   woman_30   6979 triangles; hands 0.5 and 0.4 mm off the rim's skin, deepest 0.1 mm in it; everything else at least 31 mm from the rim; to the door 7 cm, to that roof 14; hair before the eyes 0 %; 9000 looks at neck, wrists, hips, ankles: 0 gaps, 0.5 % see into a sleeve or a collar
   man_36     6980 triangles; hands 0.5 and 0.1 mm off the rim's skin, deepest 0.0 mm in it; everything else at least 56 mm from the rim; to the door 3 cm, to that roof 8; hair before the eyes 0 %; 9000 looks at neck, wrists, hips, ankles: 1 gaps, 0.2 % see into a sleeve or a collar
   man_55     6980 triangles; hands 0.5 and 1.0 mm off the rim's skin, deepest 0.1 mm in it; everything else at least 45 mm from the rim; to the door 9 cm, to that roof 11; hair before the eyes 0 %; 9000 looks at neck, wrists, hips, ankles: 0 gaps, 0.4 % see into a sleeve or a collar
   woman_62   6979 triangles; hands 0.2 and 0.2 mm off the rim's skin, deepest 0.1 mm in it; everything else at least 49 mm from the rim; to the door 11 cm, to that roof 17; hair before the eyes 0 %; 9000 looks at neck, wrists, hips, ankles: 0 gaps, 0.4 % see into a sleeve or a collar
   man_28     6649 triangles; hands 0.6 and 0.6 mm off the rim's skin, deepest 0.1 mm in it; everything else at least 111 mm from the rim; to the door 6 cm, to that roof 8; hair before the eyes 0 %; 9000 looks at neck, wrists, hips, ankles: 0 gaps, 0.3 % see into a sleeve or a collar
   woman_42   6980 triangles; hands 0.2 and 0.1 mm off the rim's skin, deepest 0.0 mm in it; everything else at least 32 mm from the rim; to the door 4 cm, to that roof 16; hair before the eyes 0 %; 9000 looks at neck, wrists, hips, ankles: 0 gaps, 0.5 % see into a sleeve or a collar
   man_71     5897 triangles; hands -0.0 and 0.2 mm off the rim's skin, deepest 0.1 mm in it; everything else at least 45 mm from the rim; to the door 9 cm, to that roof 14; hair before the eyes 0 %; 9000 looks at neck, wrists, hips, ankles: 1 gaps, 0.4 % see into a sleeve or a collar
   woman_25   6980 triangles; hands 0.8 and 0.7 mm off the rim's skin, deepest 0.0 mm in it; everything else at least 45 mm from the rim; to the door 12 cm, to that roof 18; hair before the eyes 0 %; 9000 looks at neck, wrists, hips, ankles: 2 gaps, 0.6 % see into a sleeve or a collar
   what a seat has to leave free, from the middle of the wheel: the back reaches 72 cm behind it (man_36), the seat of the trousers 54 cm under it (woman_62), the soles 69 cm (man_28)
walkers
   woman_30   1.68 m tall, 6979 triangles; one whole step 1.30 m; lowest corner -3.2 to 2.2 mm; a standing foot slides 2 mm a pose at most, 1 on average; hair before the eyes 0 %, in the clothes 0 %; 28200 looks: 0 gaps standing, 0 walking, 0.6 % see into the clothes
   man_36     1.81 m tall, 6980 triangles; one whole step 1.40 m; lowest corner -2.9 to 3.1 mm; a standing foot slides 3 mm a pose at most, 1 on average; hair before the eyes 0 %, in the clothes 0 %; 28200 looks: 0 gaps standing, 1 walking, 0.3 % see into the clothes
   man_55     1.76 m tall, 6980 triangles; one whole step 1.36 m; lowest corner -3.1 to 4.6 mm; a standing foot slides 3 mm a pose at most, 1 on average; hair before the eyes 0 %, in the clothes 0 %; 28200 looks: 1 gaps standing, 3 walking, 0.5 % see into the clothes
   woman_62   1.62 m tall, 6979 triangles; one whole step 1.26 m; lowest corner -3.4 to 2.0 mm; a standing foot slides 1 mm a pose at most, 0 on average; hair before the eyes 0 %, in the clothes 1 %; 28200 looks: 0 gaps standing, 1 walking, 0.4 % see into the clothes
   man_28     1.84 m tall, 6649 triangles; one whole step 1.43 m; lowest corner -2.5 to 4.3 mm; a standing foot slides 2 mm a pose at most, 1 on average; hair before the eyes 0 %, in the clothes 0 %; 28200 looks: 1 gaps standing, 2 walking, 0.2 % see into the clothes
   woman_42   1.64 m tall, 6980 triangles; one whole step 1.27 m; lowest corner -3.3 to 2.1 mm; a standing foot slides 1 mm a pose at most, 1 on average; hair before the eyes 0 %, in the clothes 0 %; 28200 looks: 1 gaps standing, 1 walking, 0.6 % see into the clothes
   man_71     1.71 m tall, 5897 triangles; one whole step 1.32 m; lowest corner -3.1 to 3.6 mm; a standing foot slides 1 mm a pose at most, 1 on average; hair before the eyes 0 %, in the clothes 0 %; 28200 looks: 0 gaps standing, 0 walking, 0.5 % see into the clothes
   woman_25   1.60 m tall, 6980 triangles; one whole step 1.24 m; lowest corner -3.3 to 1.7 mm; a standing foot slides 1 mm a pose at most, 0 on average; hair before the eyes 0 %, in the clothes 0 %; 28200 looks: 1 gaps standing, 6 walking, 0.6 % see into the clothes

all right   (7 s)

drivers   (the narrowest car leaves 32 cm from the driver's middle to the door's inner side; the lowest roof, saloon, is 56 cm over the middle of the wheel)
   player     25586 triangles; hands -0.0 and 0.0 mm off the rim's skin, deepest 0.1 mm in it; everything else at least 108 mm from the rim; to the door 5 cm, to that roof 5; hair before the eyes 0 %; 9000 looks at neck, wrists, hips, ankles: 0 gaps, 0.2 % see into a sleeve or a collar
   player_hoodie 27420 triangles; hands -0.0 and -0.0 mm off the rim's skin, deepest 0.1 mm in it; everything else at least 51 mm from the rim; to the door 3 cm, to that roof 5; hair before the eyes 0 %; 9000 looks at neck, wrists, hips, ankles: 1 gaps, 0.8 % see into a sleeve or a collar
   what a seat has to leave free, from the middle of the wheel: the back reaches 75 cm behind it (player_hoodie), the seat of the trousers 50 cm under it (player_hoodie), the soles 74 cm (player_hoodie)
walkers
   player     1.94 m tall, 25586 triangles; one whole step 1.47 m; lowest corner -2.9 to 2.8 mm; a standing foot slides 3 mm a pose at most, 1 on average; hair before the eyes 0 %, in the clothes 0 %; 28200 looks: 1 gaps standing, 0 walking, 0.2 % see into the clothes
   player_hoodie 1.94 m tall, 27420 triangles; one whole step 1.47 m; lowest corner -2.9 to 2.8 mm; a standing foot slides 3 mm a pose at most, 1 on average; hair before the eyes 0 %, in the clothes 0 %; 28200 looks: 0 gaps standing, 2 walking, 0.5 % see into the clothes

all right   (4 s)
```
New in this round: does skin come through the cloth? It did, at two T-shirts' shoulders, and the older tests hadn't seen it. `make_fbx2.py` reads every FBX back and measures both movements: at most 0.01 mm off. In `stand` the 15 bones come within 1 to 2 mm of the shape in `walkers.json.gz` on average, 36 mm at the worst place.

## How they are made
`make2.py make`, `pack`, `player`, then `test2.py`, `make_fbx2.py`, `looks.py`: half an hour, 3 GB. MakeHuman's data has to lie beside it (`MH_SRC`, `MH_ASSETS` in `mh.py`): the program's source from GitHub, and its clothes, skins and hair from its own asset server. `mh.py` reads and shapes the body, `rig.py` poses it, `drape.py` lets plain cloth fall on it (Blender's cloth simulation), `make2.py` lays one light net over each person for three positions and paints the pictures, `player.py` makes the curls, the glasses and the hood. Who is who, with every number: `people2.py`. The walk is that of the first round (`walk.py`): each foot stands still from heel to toe while the body goes over it.

**Licence.** MakeHuman's `LICENSE.md` puts base mesh, shapes, skins, hair, clothes and poses under CC0 1.0: free for everything, no credit needed. Its program is AGPL; nothing of it is in here or was run. Some clothes' files still carry an old AGPL line; the licence file says CC0 for all of them. Signs on the clothes were painted over, and three kinds of shoes that look like a brand's were left out.

**Made up:** the eight, all of it. If one of them looks like somebody, it is chance. **The player** was shaped by eye and by a few measured points after pictures the owner gave for this. No picture of him is in here, and no picture's pixel in any texture.

**Weak spots:** hands hang a little open; the fringe of the woman of 42 is stiff; the older man's ring of hair ends in points at the neck; at the wheel a small slit stays between the hood and the back.

FINISHED: job 42
