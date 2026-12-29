# A guide to all scripts (`all_scripts`)

`all_scripts/game` (84 files) runs in the game; `all_scripts/imports` (116) changes the map. The per-script entries, the call graph, the list of unused scripts and the repeated functions below are made by `python3 scripts_guide.py`, which reads every script. The ten risky places at the top I picked by hand and checked by reading the lines named.

How to read an entry (at most six lines):
- **what:** the first sentence of the script's own docstring.
- **keys:** key names the script asks Unreal about (`is_input_key_down`, `unreal.Key`). Where a script only names keys in its docstring, they aren't listed.
- **reads:** data files named in the script, and how many `/Game/` assets it loads.
- **called by:** scripts that import it or look it up in `sys.modules`. Scripts started by hand, or by Unreal's startup, show "-".
- **changes:** the kinds of Unreal calls that change something (spawn, destroy, save, import, set property, move actors, materials, console, new/delete asset).

The keys and changes are found by pattern, so they can include a name that is only mentioned and never used.

## The ten places most likely to break

| # | file:line | what can go wrong |
|---|---|---|
| 1 | game/walk_r7.py:80 | `clock()` finds the bus and train players by `get_actor_label()` ('Live buses player'). Labels belong to the editor. ride_r2.py:114 already notes that "the running game gives its actors plain names", so T (time of day) would stop moving the buses outside the editor. |
| 2 | game/drive_r1.py:349 | `_find` finds the parked cars by label prefix. Same risk: no cars to get into in a packaged game. |
| 3 | game/sky_r1.py:97 | The street lights are found by the label 'T4 street light…'. If they aren't found, the lamps stay dark at night. |
| 4 | game/sky_r1.py:154 | The shop lights are found by label suffix ('…u'), with the same risk. |
| 5 | game/walk_start_v8.py:3 | Absolute path `C:/Town/Data/Incoming/Claude_2026-12-24/unreal_scripts_r16`. Walking won't start if that folder is renamed or the project moves. Older starters point to r15. |
| 6 | game/round_two.py:5 | Hard-coded `C:\Program Files\Epic Games\UE_5.8\...\UnrealEditor-Cmd.exe`. It breaks with any other install folder or engine version. |
| 7 | game/calmer_paving.py:3 | Opens a log at an absolute path under `C:\Town\Saved\Claude_2026-12-24\workers` as soon as it is imported. It raises if that folder doesn't exist. |
| 8 | game/street_trees_r1.py:5 | Absolute source folders (`trees_v4_street`) under `C:\Town\Data\Incoming`. |
| 9 | game/drive_r1.py:486 | After an error, re-enabling the walker's collision is wrapped in `except Exception: pass`. If that call fails, he walks on without collision and nobody is told. |
| 10 | game/ride_r2.py:161 | `reset()` swallows any error from `_undress()`. A bus or train interior that was put on can then stay in the world after Play stops. |

## In short
- **Entry points:** walk_r7 is the hub of the game. It imports sky_r1, drive_r1, ride_r2, traffic and tour_r2. The walk_start_v* scripts start it.
- **Unused:** several game scripts have a newer version that replaced them and that nobody imports any more: walk_r2, walk_start_v4–v7, garth_r2, live_buses_c1, tour_r1. The full list is below.
- **Things done twice:** 135 functions are copied word for word into more than one file. The biggest groups are the live_buses_c1/c2/c3 + live_trains_c1 family (about 20 shared functions each) and walk_r2…walk_r7 (`on`, `off`, `clock`, `held`). A fix in one copy doesn't reach the others.

## Every script

### game

**arrive_r1** (40 lines)  
A new place stays black until it is complete.  
keys: -  
reads: -  
called by: tour_r2, walk_r7, walk_r7_1228, walk_r7_look  
changes: console

**boards_r1** (39 lines)  
The boards on the platforms: the time and the next trains, off the same timetable and the same clock as the trains (the owner, 26 Dec 2026, 19:07; 20:23: the second and third train take turns in the bottom line; 27 Dec 2…  
keys: -  
reads: boards7_%s.json  
called by: walk_r7, walk_r7_1228, walk_r7_look  
changes: materials

**bodies_nanite** (19 lines)  
The bodies of the cars that drive (Drive_20261225_r2, 50,000 to 63,000 triangles each) as Nanite meshes: up to 160 of them move about at once now, and Nanite draws only as much of each as one can see.  
keys: -  
reads: bodies_nanite.txt; 1 /Game/ assets  
called by: -  
changes: save, set property

**bracknell_map_r1** (444 lines)  
One map with everything in it.  
keys: -  
reads: coral_outline.json, map_v4_0_log.txt, my_bridges.json, trees.csv; 9 /Game/ assets  
called by: bracknell_map_r2, rain_r1  
changes: spawn, destroy, save, set property, move actors, materials, delete asset, new asset

**bracknell_map_r2** (501 lines)  
One map with everything in it, version 4.1: made from v4_0 by a second Unreal without a window (render_jobs/ueq2_session.py), while v4_0 stays open for the owner.  
keys: -  
reads: coral_outline.json, map_%s_log.txt, map_from.txt, map_now.txt, my_bridges.json, trees.csv; 8 /Game/ assets  
called by: clear_glass_r1, ground_r3, round3  
changes: spawn, destroy, save, set property, move actors, materials, delete asset, new asset

**bracknell_r10** (23 lines)  
Project Bracknell, Claude's Unreal scripts r10, 25 Dec 2026.  
keys: -  
reads: -  
called by: bracknell_map_r1, bracknell_map_r2, live_buses_c1, live_buses_c2, live_buses_c3  
changes: nothing found

**calmer_paving** (13 lines)  
windowless: the pale paving of The Lexicon a quarter darker (it was as bright as the white walls in the sun).  
keys: -  
reads: C:\Town\Saved\Claude_2026-12-24\workers\paving.txt; 1 /Game/ assets  
called by: -  
changes: save, materials

**christmas_beads_r1** (27 lines)  
Fairy lights that stay visible from far away: every bead grows with the distance so that it is never smaller than about two pixels, and glows without taking light.  
keys: -  
reads: -; 1 /Game/ assets  
called by: -  
changes: save, materials, new asset

**christmas_r1** (114 lines)  
The Lexicon at Christmas: the tree on Union Square, the lights over Braccan Walk, cabins and shooting star.  
keys: -  
reads: .fbx, materials.json, parts.json, placements.csv, tree_lights.csv; 1 /Game/ assets  
called by: -  
changes: spawn, save, set property, materials, new asset

**clear_glass_r1** (24 lines)  
Clear glass for the landmarks in map v4.2: their panes were a quarter white paint (tint 0.8 at opacity 0.25), so shops and shelters looked milky by day.  
keys: -  
reads: -; 1 /Game/ assets  
called by: -  
changes: save, materials, new asset

**crow_land** (6 lines)  
Crowthorne, the ground under it: the owner's older blocks, trees and lights of these eleven squares go into the folder of held things (as in the other squares), and his landscape gets out of the way of both halves and Cr…  
keys: -  
reads: -  
called by: -  
changes: nothing found

**crow_volumes** (6 lines)  
Crowthorne: windows, doors, fences, plants, cars and trees as volumes.  
keys: -  
reads: -  
called by: -  
changes: nothing found

**crownwood_r1** (24 lines)  
P: the bus stop at the Crown Wood shops, with the 172 to Bracknell Bus Station just coming: the way into town that the owner knows.  
keys: -  
reads: traffic_%s.bin  
called by: w9_stops7, walk_r7, walk_r7_1228, walk_r7_look  
changes: nothing found

**drive_r1** (489 lines)  
Get into any parked car and drive through Bracknell.  
keys: A, D, Down, F, H, K, Left, Right, S, SpaceBar, Up, V, W  
reads: drive_ground.bin, drive_kinds.json, drive_parts.json; 2 /Game/ assets  
called by: round3, walk_r5, walk_r6, walk_r7, walk_r7_1228, walk_r7_look  
changes: spawn, destroy, save, set property, move actors, materials, delete asset

**equal_crow** (7 lines)  
equal_r1 for Crowthorne (set town_c...): its homes, ground pieces and walking meshes, one portion (see there), then walls one cannot walk through.  
keys: -  
reads: -  
called by: -  
changes: nothing found

**equal_north** (6 lines)  
equal_r1: the homes, ground pieces and walking meshes of the north, one portion (see there).  
keys: -  
reads: -  
called by: -  
changes: nothing found

**equal_pieces** (5 lines)  
python equal_r1 pieces, one portion (see there).  
keys: -  
reads: -  
called by: -  
changes: nothing found

**equal_places** (5 lines)  
equal_r1: landmarks, lamps, solid walls (see there).  
keys: -  
reads: -  
called by: -  
changes: nothing found

**equal_r1** (97 lines)  
The map made equal to the two newest sets, whatever stood there before: every home, ground piece, walking mesh, landmark and lamp is compared with the sets' own lists, and only what differs is changed.  
keys: -  
reads: most.txt, newest_sets.json; 1 /Game/ assets  
called by: crow_land, crow_volumes, equal_crow, equal_north, equal_pieces, equal_places, equal_south, round5_nan, round5_trees_out, round5_volumes  
changes: destroy, set property

**equal_south** (6 lines)  
equal_r1: the homes, ground pieces and walking meshes of the south, one portion (see there).  
keys: -  
reads: -  
called by: -  
changes: nothing found

**first_look** (15 lines)  
Claude, 25 Dec 2026: the first pictures of the joined map (editor view, nothing is saved).  
keys: -  
reads: -  
called by: first_look2  
changes: nothing found

**first_look2** (25 lines)  
Claude, 25 Dec 2026: more places for pictures of the joined map (editor view, nothing is saved): the north, insides, the lines between two squares.  
keys: -  
reads: -  
called by: -  
changes: nothing found

**game_look** (72 lines)  
Pictures out of the running game, one after another (time of day, weather, place).  
keys: W  
reads: %s_%s.png, .png  
called by: -  
changes: nothing found

**garth_r2** (171 lines)  
Garth Hill College's covered street (and later its other rooms), version two: pictures, materials, meshes, parts and lamps as a set of its own beside the town set.  
keys: -  
reads: T_GI_Flat_Normal.png, T_GI_FloorWear_Macro.png, T_GI_LampPanel_Glow.png, T_GI_Paint_Rough.png, T_GI_Perf_Mask.png, T_GI_board_white_Color.png; 1 /Game/ assets  
called by: -  
changes: spawn, destroy, save, import, set property, materials, new asset

**garth_r3** (173 lines)  
Garth Hill College's covered street (and later its other rooms), version two: pictures, materials, meshes, parts and lamps as a set of its own beside the town set.  
keys: -  
reads: T_GI_Flat_Normal.png, T_GI_FloorWear_Macro.png, T_GI_LampPanel_Glow.png, T_GI_Paint_Rough.png, T_GI_Perf_Mask.png, T_GI_board_white_Color.png; 1 /Game/ assets  
called by: -  
changes: spawn, destroy, save, import, set property, materials, new asset

**grass_r1** (221 lines)  
Real grass, part 2: the grass while you walk, drive, ride or fly round Bracknell.  
keys: K, O, S, T  
reads: cells_%s.bin, grass_squares.json, rings.json; 1 /Game/ assets  
called by: walk_r7, walk_r7_1228, walk_r7_look  
changes: set property, move actors, materials

**ground_grid** (39 lines)  
A ray from the sky every 2 m: where would one fall through the ground?  
keys: -  
reads: .bin, .json, .txt, _z.bin  
called by: -  
changes: nothing found

**ground_r1** (214 lines)  
Tarmac, paving and brick that stand a close look.  
keys: -  
reads: .jpg, .png, _D.jpg, ground_before.json; 5 /Game/ assets  
called by: ground_r2, ground_r3  
changes: save, import, set property, materials, new asset

**ground_r2** (67 lines)  
The new surfaces for the new map only.  
keys: -  
reads: _D.jpg  
called by: ground_r3, round3  
changes: save, set property, materials, new asset

**ground_r3** (119 lines)  
Every road in its own true tone: tarmac for v4.3.  
keys: -  
reads: .png, T_Tone_%s_%s.png, _D.jpg, round.txt, tone_squares.json; 1 /Game/ assets  
called by: -  
changes: save, import, set property, materials, new asset

**import_new_places_into_unreal_2026-12-24_r2** (560 lines)  
Imports the five new places (Point Royal, South Hill Park, Bracknell station, Tesco with Martins Heron station, The Lexicon) into Unreal 5.8.  
keys: -  
reads: %s_%s.txt, _set.json; 1 /Game/ assets  
called by: places_r10  
changes: save, import, set property, materials, new asset

**import_town_into_unreal_2026-12-25_r10** (928 lines)  
BRACKNELL HOUSES AND PLACES, tenth version (r10), Claude, 25 Dec 2026.  
keys: -  
reads: %s_%s.txt, .fbx, tiles.json, trees.csv; 7 /Game/ assets  
called by: bracknell_r10, christmas_beads_r1, christmas_r1, garth_r2, garth_r3, ride_inside_import_r1, rings_surf, w9_board_paints, w9_edges, w9_homes, w9_inside, w9_inside_paints, w9_lamps3, w9_p27, w9_p27_paints, w9_play, w9_put, w9_r27, w9_rails, w9_reef_line_paint, w9_signals, w9_stop_paints, w9_stops7, w9_trees, w9_window_rooms, workers_r1  
changes: spawn, save, import, set property, move actors, materials, new asset

**live_buses_c1** (430 lines)  
Live buses: Monday 14 December 2026 replayed on our own streets of the town (E 485000-490000, N 165000-172000) AND Crowthorne (E 482000-487000, N 163000-165000, with Buckler's Park E 484000-485000, N 165000-166000), as L…  
keys: -  
reads: live_buses.json, made_in_unreal.json; 3 /Game/ assets  
called by: -  
changes: spawn, destroy, save, set property, new asset

**live_buses_c2** (430 lines)  
(c2: Opladen Way's buses moved up to 0.9 m towards the kerb beside the refuges, 27 December) Live buses: Monday 14 December 2026 replayed on our own streets of the town (E 485000-490000, N 165000-172000) AND Crowthorne (…  
keys: -  
reads: live_buses.json, made_in_unreal.json; 3 /Game/ assets  
called by: w9_buses2  
changes: spawn, destroy, save, set property, new asset

**live_trains_c1** (451 lines)  
Live trains at Crowthorne: the timetable of Monday 14 December 2026 on the line Reading - Guildford - Gatwick, as Level Sequences.  
keys: -  
reads: live_trains.json, made_in_unreal.json, train_parts.json; 4 /Game/ assets  
called by: -  
changes: spawn, destroy, save, set property, new asset

**pie_test** (161 lines)  
Plays the map without anybody at the keyboard and writes down what happens: jumps to every place, walks, rides a bus and a train, drives a car, changes time and weather.  
keys: B, C, F, J, K, L, LeftShift, R, S, SpaceBar, T, V, W, X  
reads: /../render_jobs/map_now.txt, pie_test.json, pie_test.txt  
called by: shots_play  
changes: set property, move actors

**places_r10** (50 lines)  
The landmarks of a town set (The Lexicon, Princess Square, the station and so on): brings them in and stands them in the open test level.  
keys: -  
reads: tiles.json; 2 /Game/ assets  
called by: bracknell_map_r1, bracknell_map_r2, bracknell_r10, equal_r1, workers_r1  
changes: spawn, set property

**rain_r1** (132 lines)  
Weather while you walk round Bracknell: fair, cloudy, rain with wet streets.  
keys: -  
reads: -; 4 /Game/ assets  
called by: drive_r1, ground_r1, ground_r3, walk_r4, walk_r5, walk_r6, walk_r7, walk_r7_1228, walk_r7_look  
changes: spawn, save, set property, move actors, materials, delete asset, new asset

**relay_r1** (23 lines)  
One windowless import worker after another (workers_r1.py, relay).  
keys: -  
reads: %s_%s_of_%s.txt, stop_workers.txt  
called by: -  
changes: nothing found

**ride_inside_import_r1** (204 lines)  
True insides for the train and the buses one rides in, and the new outside of the trains: materials, pictures and meshes into the project, and the hidden sets into the map.  
keys: -  
reads: .png, materials.json, parts.json; 1 /Game/ assets  
called by: -  
changes: spawn, destroy, save, import, set property, materials, new asset

**ride_r1** (82 lines)  
Ride along on one of the buses that drive round the town (live_buses_r1) or on a train (live_trains_r1).  
keys: -  
reads: live_buses.json  
called by: ride_r2, walk_r5, walk_r6  
changes: move actors

**ride_r2** (185 lines)  
Riding with the true insides: everything of ride_r1 (B bus, Left Shift + B train, V another seat), and while he sits in a vehicle its simple inside is changed for the true one, lit for the time of day, with screens that …  
keys: -  
reads: made_in_unreal.json, next_stops.json; 1 /Game/ assets  
called by: walk_r7, walk_r7_1228, walk_r7_look  
changes: move actors, materials

**round3** (41 lines)  
Round three into the map, one step after the other: bridges, railway, Garth Hill's rooms (sets town13 and town_n3), lights of the cars, driving buses and trains.  
keys: -  
reads: -; 1 /Game/ assets  
called by: christmas_r1, equal_r1, garth_r2, garth_r3, ride_inside_import_r1, round4, round5, round5_pieces, round5_walkable, round_traffic, traffic_in_map, trains_old_stage  
changes: nothing found

**round4** (15 lines)  
Round four into the map: the direction signs with their real words, Meadow Vale's halls, corridors and rooms with the step in the ground (sets town14 and town_n4), then the new surfaces on what came in.  
keys: -  
reads: -  
called by: round5  
changes: nothing found

**round5** (26 lines)  
Round five into the map: Martins Heron's ground, the ways through the terraces, no fence or hedge across a path, the last street corrections, unseen light meshes to walk on, the buses over the whole town, moving cars (se…  
keys: -  
reads: -  
called by: round5_held, round5_surfaces, round5_volumes  
changes: nothing found

**round5_held** (5 lines)  
Round five, last part: held things out of the game, the close-up surfaces on every new piece.  
keys: -  
reads: -  
called by: -  
changes: nothing found

**round5_nan** (27 lines)  
The volumes of small parts whose lists held a missing number (a roof plant without a height: all windows and doors of that tile stayed away) are made anew without those rows.  
keys: -  
reads: kit_E*_N*.csv  
called by: -  
changes: set property

**round5_pieces** (33 lines)  
First part of round five: the new homes, ground pieces and unseen walking meshes of three sets, so many triangles at a time and then a fresh start of the editor (each mesh is worked out once when it is first loaded, and …  
keys: -  
reads: -  
called by: -  
changes: nothing found

**round5_surfaces** (5 lines)  
Round five: the close-up surfaces (tarmac, brick, paving, earth) on whatever pieces are open.  
keys: -  
reads: -  
called by: -  
changes: nothing found

**round5_trees_out** (8 lines)  
Trees that stand where none can stand (one on a platform of Bracknell station, four on the ballast) leave the map: their three volumes are made anew without them.  
keys: -  
reads: -  
called by: -  
changes: nothing found

**round5_volumes** (10 lines)  
Round five, the volumes (windows, doors, fences, plants, cars, trees) and the buses of the whole town: homes and ground are parked meanwhile.  
keys: -  
reads: -  
called by: -  
changes: nothing found

**round5_walkable** (15 lines)  
Second part of round five: what one only looks at (streets, verges, gardens, paint, forest floor) gives up its collisions, because one stands on the unseen walking meshes now; and nothing of the town takes part in Unreal…  
keys: -  
reads: -  
called by: -  
changes: set property

**round_traffic** (6 lines)  
Only the moving traffic's actor into the map.  
keys: -  
reads: -  
called by: -  
changes: nothing found

**round_two** (30 lines)  
Round two on the owner's PC while the editor is closed: the rest of the meshes with four small workers, the last steps, then the editor again.  
keys: -  
reads: hand_back.txt, round_two.txt, stop_workers.txt  
called by: -  
changes: nothing found

**session_2026-12-25** (5 lines)  
Claude, 25 Dec 2026: runs at the start of an editor that was opened with one of my two start files.  
keys: -  
reads: -  
called by: -  
changes: nothing found

**shop_lamps_r1** (36 lines)  
Lamps inside the shops of The Lexicon for map v4.2: soft lights without shadows under the ceilings, seen from 80 m; sky_r1 turns them up after dark.  
keys: -  
reads: shop_lamps_lexicon.json  
called by: -  
changes: spawn, destroy, set property, move actors

**shots_play** (61 lines)  
Pictures out of the running game, exactly as somebody walking there sees it (realistic light, streaming, trees, traffic).  
keys: -  
reads: ...\\shots.json, .png, _before.png, shots_play.txt  
called by: go_all  
changes: set property, console

**shots_r10** (58 lines)  
Pictures of the open level without the viewport, spread over many editor ticks so Nanite can stream its detail in.  
keys: -  
reads: .png, DONE.txt  
called by: first_look  
changes: spawn, destroy, set property, move actors, console

**sky_r1** (197 lines)  
Time of day while you walk round Bracknell: the real sun over Bracknell, street lamps and lit windows after dark.  
keys: -  
reads: canopy_v42.bin, canopy_v42.json, street_lamps_lexicon.json, street_lamps_stations.json, street_lamps_stops.json, street_lamps_v4.json; 3 /Game/ assets  
called by: ride_r2, sky_r1_lamps, walk_r4, walk_r5, walk_r6, walk_r7, walk_r7_1228, walk_r7_look  
changes: spawn, save, set property, move actors, materials, new asset

**sound_r1** (42 lines)  
Quiet sounds for the walk round Bracknell: rain, far traffic by the main roads, wind in the trees, tyres and motor of the car you drive.  
keys: -  
reads: .wav, sound_map.bin; 1 /Game/ assets  
called by: walk_r5, walk_r6, walk_r7, walk_r7_1228, walk_r7_look  
changes: save, import, set property

**station_crow_r1** (59 lines)  
Crowthorne station by hand: house, canopy on platform 1, brick shelter on platform 2, lamps, benches.  
keys: -  
reads: station_parts.json; 2 /Game/ assets  
called by: -  
changes: spawn, destroy, save, set property, materials

**street_trees_r1** (37 lines)  
Brings the street forms of the trees in (the same trees with their low branches off, for roads and pavements): new meshes only, in a folder of their own, with the materials that set b's trees have already.  
keys: -  
reads: .fbx, again.txt, street_trees.txt, tree_stats.json; 3 /Game/ assets  
called by: -  
changes: save, set property, delete asset

**tour_r1** (70 lines)  
J in the walk: a guided tour.  
keys: A, B, D, Down, Eight, F, Five, Four, G, Left, M, Nine, One, Right, S, Seven, Six, Three, Two, Up, W, X, Zero  
reads: -  
called by: walk_r6  
changes: set property, move actors

**tour_r2** (73 lines)  
J in the walk: a guided tour.  
keys: A, B, D, Down, Eight, F, Five, Four, G, K, Left, M, Nine, One, P, Right, S, Seven, Six, Three, Two, Up, W, X, Zero  
reads: -  
called by: walk_r7, walk_r7_1228, walk_r7_look  
changes: set property, move actors

**traffic_in_map** (19 lines)  
The moving traffic into the new map: one actor with the hidden cars, ten headlights (next/traffic/out/traffic_r1.py).  
keys: -  
reads: -; 1 /Game/ assets  
called by: round_traffic  
changes: save, materials

**train_look_r1** (72 lines)  
Gives the trains of the timetable another outside: the ready sequences keep every key, only the meshes on their coaches change.  
keys: -  
reads: live_trains.json; 4 /Game/ assets  
called by: -  
changes: save, materials

**walk_all** (76 lines)  
Walks every mapped road and path of the town the way the walker does, without a picture, and writes down where one would fall, bump into something or hit one's head.  
keys: -  
reads: .../walk_all.json, .../walks.json, .json, .txt  
called by: -  
changes: nothing found

**walk_r2** (44 lines)  
Walk through a test level at eye height.  
keys: LeftShift  
reads: -  
called by: -  
changes: set property, move actors

**walk_r3** (58 lines)  
Walk round Bracknell at eye height, and jump to a place with a number key.  
keys: Eight, Five, Four, H, LeftControl, LeftShift, Nine, One, Seven, Six, Three, Two, Zero  
reads: -  
called by: walk_start_v4  
changes: set property, move actors, console

**walk_r4** (69 lines)  
Walk round Bracknell at eye height, jump to a place with a number key, change the time of day.  
keys: Eight, Five, Four, H, LeftControl, LeftShift, M, Nine, One, R, Seven, Six, T, Three, Two, Zero  
reads: -  
called by: walk_start_v4b  
changes: set property, move actors, console

**walk_r5** (128 lines)  
Walk round Bracknell at eye height, get into a parked car and drive (F), jump to a place with a number key, change the time of day (T) and the weather (R).  
keys: B, Eight, Five, Four, H, LeftControl, LeftShift, M, N, Nine, One, R, Seven, Six, T, Three, Two, V, Zero  
reads: made_in_unreal.json  
called by: game_look, walk_start_v5  
changes: set property, move actors, console

**walk_r6** (165 lines)  
Walk round Bracknell at eye height, get into a parked car and drive (F), jump to a place with a number key, change the time of day (T) and the weather (R).  
keys: B, C, Eight, Five, Four, G, H, J, LeftControl, LeftShift, M, N, Nine, One, R, Seven, Six, T, Three, Two, V, X, Zero  
reads: made_in_unreal.json  
called by: walk_start_v6  
changes: set property, move actors, console

**walk_r7** (226 lines)  
Walk round Bracknell at eye height, get into a parked car and drive (F), jump to a place with a number key, change the time of day (T) and the weather (R).  
keys: B, C, Eight, Five, Four, G, H, I, J, K, L, LeftControl, LeftShift, M, N, Nine, One, P, R, Seven, Six, T, Three, Two, V, X, Zero  
reads: inside_spots.json, made_in_unreal.json, street_lamps_crow.json, street_lamps_lexicon.json  
called by: go_all, shots_play, w9_mem_play, walk_r7_1228, walk_r7_look, walk_start_v7, walk_start_v8  
changes: set property, move actors, console

**walk_start_v4** (14 lines)  
Claude, 25 Dec 2026: runs once when Unreal was opened with "Walk round Bracknell v4.0.cmd": switches walking on and brings the camera to Pyegrove Chase.  
keys: -  
reads: -  
called by: -  
changes: nothing found

**walk_start_v4b** (14 lines)  
Claude, 25 Dec 2026: runs once when Unreal was opened with "Walk round Bracknell v4.0.cmd": switches walking on and brings the camera to Pyegrove Chase.  
keys: -  
reads: -  
called by: -  
changes: nothing found

**walk_start_v5** (14 lines)  
Claude, 25 Dec 2026: runs once when Unreal was opened with "Walk round Bracknell v4.0.cmd": switches walking on and brings the camera to Pyegrove Chase.  
keys: -  
reads: -  
called by: -  
changes: nothing found

**walk_start_v6** (18 lines)  
Claude, 25 Dec 2026: runs once when Unreal was opened with "Walk round Bracknell v4.1.cmd": switches walking on and brings the camera to Pyegrove Chase.  
keys: -  
reads: -  
called by: -  
changes: nothing found

**walk_start_v7** (18 lines)  
Claude, 25 Dec 2026: runs once when Unreal was opened with "Walk round Bracknell v4.2.cmd": switches walking on and brings the camera to Pyegrove Chase.  
keys: -  
reads: -  
called by: -  
changes: nothing found

**walk_start_v8** (18 lines)  
Claude, 26 Dec 2026: runs once when Unreal was opened with "Walk round Bracknell v4.3.cmd": switches walking on and brings the camera to Pyegrove Chase.  
keys: -  
reads: -  
called by: -  
changes: nothing found

**walk_test** (37 lines)  
Goes over every bridge and through every subway the way the walker does, without a picture: finds steps, holes, low ceilings and things in the way.  
keys: -  
reads: .../walk_lines.json, .../walk_result.json  
called by: -  
changes: nothing found

**winter_r1** (67 lines)  
Summer and winter while you walk round Bracknell: L takes the leaves off the trees and puts the sun where it stands on 14 December (the day of the bus and train timetable), L again brings the summer back.  
keys: -  
reads: -; 4 /Game/ assets  
called by: walk_r7, walk_r7_1228, walk_r7_look  
changes: materials

**workers_r1** (207 lines)  
Brings a big set in with several editors at once.  
keys: -  
reads: %s_%d_of_%d.txt, %s_%s.txt, %s_pids.txt, .fbx, _*_of_*.txt, skip_%s.txt; 1 /Game/ assets  
called by: ground_r1, rain_r1, sky_r1, sky_r1_lamps, street_trees_r1  
changes: save, set property, materials, new asset

**write_fbx** (57 lines)  
The packs of houses_export.py (pack=1) and of forest_export.py as FBX files.  
keys: -  
reads: packs/done_%d.json  
called by: -  
changes: nothing found


### imports

**look_r1** (17 lines)  
Look closer: hold Z (or the right mouse button) for a narrower view, to read the times at a bus stop, a station board or a sign from where one stands.  
keys: Z  
reads: -  
called by: walk_r7, walk_r7_1228, walk_r7_look  
changes: set property, console

**boards_r1_new** (39 lines)  
The boards on the platforms: the time and the next trains, off the same timetable and the same clock as the trains (the owner, 26 Dec 2026, 19:07; 20:23: the second and third train take turns in the bottom line; 27 Dec 2…  
keys: -  
reads: boards7_%s.json  
called by: -  
changes: materials

**buses3_stage** (15 lines)  
Stages of next/goall/go_all.py for the buses' day c3 and the one net of moving cars c3 (it reads this file by itself; functions without arguments are the stages).  
keys: -  
reads: list.json, live/live_buses.json  
called by: -  
changes: nothing found

**buses_worker_c3** (21 lines)  
The buses' day c3: the sequences, made by a windowless Unreal while the editor stays free.  
keys: -  
reads: buses_c3.txt, made_in_unreal.json  
called by: -  
changes: delete asset

**cars3_stage** (10 lines)  
stage for go_all.py: the new car bodies of next/cars3 (27 Dec).  
keys: -  
reads: -  
called by: -  
changes: nothing found

**chain_2712** (36 lines)  
the long run of the night of 27 December 2026: every stage in order, each saved by the driver; a stage that stops is told and passed over, unless the memory is short or Unreal is gone.  
keys: -  
reads: -  
called by: -  
changes: nothing found

**go_all** (284 lines)  
Puts the finished pieces into map v4.3 stage by stage, through the open editor's queue (Python of the PC, not Unreal's own).  
keys: -  
reads: *.json.gz, *.png, *kit*.json.gz, .json, .png, .txt; 2 /Game/ assets  
called by: chain_2712, old_shells, under_read, w9_buses3  
changes: nothing found

**live_buses_c3** (430 lines)  
(c3: every line kept on the carriageway as it is after 27 December, doors at the poles; same timetable as c1 and c2) Live buses: Monday 14 December 2026 replayed on our own streets of the town (E 485000-490000, N 165000-…  
keys: -  
reads: live_buses.json, made_in_unreal.json; 3 /Game/ assets  
called by: buses_worker_c3, w9_buses3  
changes: spawn, destroy, save, set property, new asset

**old_shells** (98 lines)  
The old plain blocks that still stand half inside the 14 parades, pubs and churches of 27 December 2026: whole houses go, not single faces.  
keys: -  
reads: near_a_old_%s.json, old_cut_%s.json, old_parades.json.gz, old_report.json  
called by: go_all  
changes: nothing found

**pc_unpack** (20 lines)  
(no docstring)  
keys: -  
reads: up_list.json  
called by: -  
changes: nothing found

**rings_carve** (101 lines)  
rings_carve.py : cuts an area exactly out of triangles read from the map (numpy only).  
keys: -  
reads: -  
called by: -  
changes: nothing found

**rings_grass_import** (18 lines)  
rings_grass_import.py : the grass pictures of the squares with the new gardens (made by rings_pc.grass) come into the project under new names (..._w31).  
keys: -  
reads: rings_grass_job.json, w9rg.txt; 1 /Game/ assets  
called by: -  
changes: save, import, set property

**rings_settle** (195 lines)  
rings_settle.py (copy of next/int_rows/settle.py of 27 Dec, 18:36): puts things that were built on an OLDER copy of the ground onto the ground as map v4.3 really has it.  
keys: -  
reads: .npy  
called by: -  
changes: nothing found

**rings_stage** (55 lines)  
Stages for go_all.py: the hand-made streets round Pyegrove Chase (ring 1 and 2: Hope Avenue, Tarnbrook Way, Slaidburn Green, Bowland Drive, Cabin Moss, Burn Moor Chase, Wyresdale, Bruton Way ...).  
keys: -  
reads: p_ground.bin, rings_%s.json.gz, rings_%s_grass.npz, rings_job.json; 1 /Game/ assets  
called by: -  
changes: nothing found

**rings_surf** (56 lines)  
Bricks round windows, tiles, painted boards, block paving and render in Pyegrove Chase had one flat colour each: they keep their colour and get a surface (grain, flecks, relief) from four pictures drawn by hand (next/sur…  
keys: -  
reads: .png; 2 /Game/ assets  
called by: -  
changes: save, import, set property, materials, new asset

**rings_write_fbx** (52 lines)  
The packs of houses_export.py (pack=1) and of forest_export.py as FBX files.  
keys: -  
reads: packs/done_%d.json  
called by: -  
changes: nothing found

**rooms_stage** (16 lines)  
Stage file for go_all.py (the driver's more() reads it in): rooms behind the windows of the homes.  
keys: -  
reads: -  
called by: -  
changes: nothing found

**seam_stage** (8 lines)  
stage file for go_all.py.  
keys: -  
reads: -  
called by: -  
changes: nothing found

**signals_stage** (14 lines)  
the stage 'signals' for go_all.py, which reads this file by itself: traffic lights and signal crossings of the whole town in the British arrangement (next/signals).  
keys: -  
reads: -  
called by: -  
changes: nothing found

**sky_r1_lamps** (197 lines)  
Time of day while you walk round Bracknell: the real sun over Bracknell, street lamps and lit windows after dark.  
keys: -  
reads: canopy_v42.bin, canopy_v42.json, street_lamps_lexicon.json, street_lamps_stations.json, street_lamps_stops.json, street_lamps_v4.json; 3 /Game/ assets  
called by: -  
changes: spawn, save, set property, move actors, materials, new asset

**solid_stage** (13 lines)  
stage file for go_all.py (read in there: only functions without arguments, everything else stays inside them).  
keys: -  
reads: felt.json  
called by: -  
changes: nothing found

**trains_old_stage** (19 lines)  
One more stage for go_all.py: the trains

FINISHED: job 15
