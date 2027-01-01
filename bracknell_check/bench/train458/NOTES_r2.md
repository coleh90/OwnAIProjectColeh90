# The inside of the old 458, second version (job 41)     31 December 2026

New files beside the old ones, all with `_r2`; nothing old was changed. Same axes, same origin (x forward, 0 half way between the bogies, y left, z from the rails), same floor (1.15 m), windows, doors, rows of seats, names.

| file | what |
|---|---|
| `insides_r2.py` | makes the shapes |
| `pictures_r2.py` | draws the cloth, floor, line map, board, notice, display: our own drawings, no names, no marks |
| `bake_r2.py` | works out the light for every corner with the same small ray tracer as today's, and writes everything twice: as `.json.gz` (the form of the other new shapes) and as FBX in the form today's importer takes |
| `test_r2.py` | the tests |
| `look_r2.py` | pictures, today's and new from the same places; `--baked` shows only the light in the corners, as the game's own material does |
| `seats_r2.json` | every place to sit: eye (x, y), which way one looks, foot of the back |
| `out/train458_in.json.gz` | the pieces, with `light` for every corner; `materials.json` tells colour, roughness, picture (the seven pictures lie in `pictures/`) |
| `out/ride_inside/...` | the same as FBX with `parts.json`, `materials_r2.json` and the pictures |

## Putting it into the game (needs Unreal, about 20 minutes)
1. Copy `out/ride_inside/train458/fbx/*.fbx` and `out/ride_inside/train458/parts.json` over those in `Data\Incoming\Claude_2026-12-24\ride_inside\train458\` (keep a copy of the old folder), and `out/ride_inside/common/textures/*.png` into `ride_inside\common\textures\`.
2. Add the six entries of `out/ride_inside/common/materials_r2.json` to `"materials"` in `ride_inside\common\materials.json`. They are new names (`r2_...`), nothing is replaced:

       import json; F = r'...\ride_inside\common\materials.json'; J = json.load(open(F, encoding='utf-8'))
       J['materials'].update(json.load(open(r'...\materials_r2.json'))['materials']); json.dump(J, open(F, 'w'), indent=1)

3. In the hidden editor, map open, nothing playing, nothing unsaved:

       import ride_inside_import_r1 as R
       R.run(['train458'], again=['SM_In_train458', 'SM_In_train458_glass', 'SM_Train458_DoorsA', 'SM_Train458_DoorsB'])

   The importer looks at size and direction itself (`box_cm`), puts the new meshes beside the old ones (`train458_r2`), and gives the waiting sets in the map the newest. It also brings `SM_In_train458_DM` and its glass (new names) and puts them into the map, hidden.
4. The doors: the hour sequences of the old trains name their meshes by path, so the new leaves only show after `train_look_r1.py` (all_scripts/game) has changed them over. It knows only the newer trains; one line teaches it this one (read in the code, not tried):

       import train_look_r1 as L
       L.LOOKS['today']['SM_Train458_'] = ('train458', 'white2008')
       L.use('today', dry=True, roots=('/Game/Bracknell_v3/Trains/Old_458',))     # only counts
       L.use('today', roots=('/Game/Bracknell_v3/Trains/Old_458',))

   Without this step everything else is still right: the old plain leaves stand in the new doorway.
5. In `aboard_r1.py` (and `aboard_fixed.py`), line 15, the seats have moved a little, because the way between them is wider now (65 cm instead of 36):

       was   (-106.5, -62.0, -17.5, 62.0, 106.5)
       now   (-110.5, -71.5, -32.5, 71.5, 110.5)          only for SM_Train458_...; the class 165 keeps the old ones

   In the first class (`SM_Train458_DM`, rows 8.20 and 6.42) there are four seats, not five: `(-107, -61, 61, 107)`. `limit()` says the middle of the way is 22 cm right of the coach's; it is 19.5 now, which makes no difference one can feel.
6. To take it back: `R.run(['train458'], again=...)` with the old files, or set the two waiting actors `T4 ride inside train458` and `..._glass` back to the meshes in `Ride_20261226/train458`.

**Riding in the driving coach** is possible now, if somebody wants it: a line for `MID` in `trains_old_r1.py`, `'SM_Train458_DM': dict(set='train458_DM', lamps=[(x, 0, 326) for x in (-780, -470, -160, 160, 470, 720)], hide=('ri_', 'rl_', 'ro_'))`. Not tried. The hiding of slots there takes away what one sees through the cab's windows as well.

**The way through:** both end walls have an open doorway (0.835 m wide, 1.835 m high) that meets the folds of today's `SM_Train458_Gangway`, which stays as it is and has a floor already. In the game only one coach has its true inside at a time; through the doorway one sees the next coach's simple one.

## Today's ten worst things, and what became of them
Written down from today's pictures before anything was made (`look/*_today.jpg`):
1. Seats like thin folded sheets -> cushion, back with sides and head, a grey shell behind it with a panel and a ledge to hold on to.
2. No armrests -> one at every seat, on its inner side.
3. The way between the seats 36 cm wide: nobody could walk there -> 65 cm (seats 39 cm wide instead of 44.5).
4. Doorway: a small thin screen, nothing round the door -> posts in pale blue, screens with a panel below and glass above in a bent metal frame, poles with black feet, a rail overhead, a panel with the line map.
5. Door leaves blank on the inside -> rubber seals, frames round the panes, kick plates, yellow line, buttons for open and close.
6. Ceiling: two endless white strips -> 24 single lamps with frames, dark grilles between them, joints, speakers.
7. Floor in one flat colour -> flecks, coarser mats between the doors, metal thresholds with yellow strips.
8. Racks as thin sheets -> a round rail, five slats, brackets.
9. Nothing below and round the windows -> deep rounded window frames with rubber, opening strips with handles, a ledge, the dark blue wall with the heater's grille along the floor.
10. Coach ends blank and shut -> open doorway with frame, display, framed board, fire extinguisher, hammer notice, button.

## What is known and what is made up
Known: SEEN.md and Fo's answer 9: three seats and two, tall, red cloth with a check of dark and orange lines, pale grey shells, orange-yellow poles, cream walls, dark blue below the windows, dark blue-grey floor, racks on both sides, pale ceiling with two rows of bright lamps and a dark slotted strip between them, pale blue round the doors, a board with a purple heading; first class with dark blue seats, pale blue head cloths and a gold end wall. Made up: all sizes inside, the shape of the seats, where poles, bins, tables, buttons and boards are exactly, all patterns. No operator's name, no coach letters.
