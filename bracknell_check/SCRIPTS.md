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
One more stage for go_all.py: the trains of about 2010 as a second choice (next/trains_old/NOTES.md, "How to switch", step 2).  
keys: -  
reads: -  
called by: -  
changes: nothing found

**trees_stage** (19 lines)  
the stage 'trees' of go_all.py (its more() takes this file by itself): after every stage that clears trees for its own place (sites, land, rails, r27, p27), before 'woods'.  
keys: -  
reads: ivy.json.gz, ivy_before_trees.json.gz  
called by: -  
changes: nothing found

**under_names** (9 lines)  
which pieces give the ground at an underpass when the four usual kinds do not: names by height at a few places (reads only)  
keys: -  
reads: -  
called by: -  
changes: nothing found

**under_read** (29 lines)  
Heights round every underpass of the town, read from above in the open editor (changes nothing) -> patches\subways_depth.zip Claude, 28 December 2026  
keys: -  
reads: \depths_done_%s.json, \patches\subways.json, info.json  
called by: -  
changes: nothing found

**w9_blocks** (57 lines)  
Buildings put right on 27 December 2026 (map v4.3): takes the wrong ones out of the town's house meshes and stands the new ones.  
keys: -  
reads: \blocks.json, \blocks_cut.json, \blocks_near.json; 1 /Game/ assets  
called by: w9_forest_end, w9_ghost, w9_inside, w9_joseph, w9_site  
changes: nothing found

**w9_board_paints** (55 lines)  
Paints for the new platform boards (windowless Unreal; run w9_lamp_paints first): the picture with all the words, the lamps' face, and a band for the line that runs, which really moves, so that Unreal keeps its letters s…  
keys: -  
reads: C:\Town\Saved\Claude_2026-12-24\workers\w9bp.txt, \T_Boards7_%s.png, \T_Boards7_martins_heron.png, \boards7_paint.json, \boards7_shapes.json; 2 /Game/ assets  
called by: -  
changes: save, import, set property, materials, delete asset, new asset

**w9_boards7** (99 lines)  
The new platform boards for map v4.3 (open editor, no game running): Martins Heron (instead of the ones of 26 December) and Bracknell station (three on platform 1 instead of the plain black screens, one on platform 2).  
keys: -  
reads: boards7_dump_%s.json, boards7_shapes.json; 1 /Game/ assets  
called by: go_all  
changes: spawn, destroy, save, set property, materials

**w9_buses2** (16 lines)  
Puts the buses' day c2 into map v4.3 in place of c1 and tells the walking script about it.  
keys: -  
reads: -; 1 /Game/ assets  
called by: go_all  
changes: nothing found

**w9_buses3** (125 lines)  
The buses' day c3 and the one net of moving cars c3 (27 December 2026).  
keys: -  
reads: .bin, buses_c3_was.json, cars_out3.json, list.json, live_buses.json, made_in_unreal.json; 1 /Game/ assets  
called by: buses3_stage  
changes: nothing found

**w9_busgate** (44 lines)  
The bus link, footways, island, lines, signs and planting between Bracknell bus station and The Ring (the owner, 26 December 2026: "the road design between the bus station and the high street car park is off").  
keys: -  
reads: \busgate.json, \busgate_cut.json, busgate_put.json; 1 /Game/ assets  
called by: go_all  
changes: destroy

**w9_busgate_grass** (17 lines)  
The grass pictures of the town centre square with the bus link in them (_w11).  
keys: -  
reads: .png, C:\Town\Saved\Claude_2026-12-24\workers\w9bg.txt; 1 /Game/ assets  
called by: -  
changes: save, import, set property

**w9_cars3** (52 lines)  
The new car bodies of next/cars3 in map v4.3 (open editor).  
keys: -  
reads: set.json, was.json; 1 /Game/ assets  
called by: cars3_stage  
changes: nothing found

**w9_cars3_import** (51 lines)  
The parked cars with the new bodies of next/cars3 (windowless Unreal): body and glass of every kind come into a NEW folder under their old names, with the paints of the car that stands in the map now, and one copy for ev…  
keys: -  
reads: C:\Town\Saved\Claude_2026-12-24\workers\w9c3.txt, \set.json; 2 /Game/ assets  
called by: -  
changes: save, import, set property, materials, new asset

**w9_edge_import** (48 lines)  
Brings the dense plants for the woods' edges in (windowless Unreal): 19 shapes, their leaf paints, and the plain colours of the little brick shelter.  
keys: -  
reads: .fbx, C:\Town\Saved\Claude_2026-12-24\workers\w9ed.txt, \edges.json; 2 /Game/ assets  
called by: -  
changes: save, import, set property, materials, new asset

**w9_edges** (107 lines)  
Dense edges for the woods in map v4.3 (the owner, 27 December 2026: "Compare foliage/tree density to street view photos").  
keys: -  
reads: \w2\shelters2.json, edges.json, ivy.json.gz, north.json.gz, plants.json.gz, put.json; 1 /Game/ assets  
called by: go_all, w9_busgate, w9_inside  
changes: spawn, destroy, save, set property, new asset

**w9_forest_end** (93 lines)  
The medical centre by Sainsbury's (Forest End) with its inside, in map v4.3.  
keys: -  
reads: \forest_end.json, \forest_end_cut.json, \forest_end_land.json; 2 /Game/ assets  
called by: go_all  
changes: spawn, destroy, set property, materials, delete asset

**w9_ghost** (17 lines)  
Holy Ghost Catholic Church, Crowthorne, in map v4.3 (27 December 2026): takes the town's plain block out and stands the real shape.  
keys: -  
reads: \ghost.json; 1 /Game/ assets  
called by: -  
changes: nothing found

**w9_grass** (30 lines)  
Grass kept off the hard courts, cricket squares and bowling greens, and the ponds' second version joined with the garages' version (_w6).  
keys: -  
reads: \T_Grass_D_%s_w6.png, \grass_v1\**\T_Grass_D_%s.png, \w2\grass4\*_w4.png, \w2\grass4\T_Grass_D_%s_w4.png, \w2\grass4\T_Grass_D_E487_N166_w5.png, \w3\pitches.json  
called by: -  
changes: nothing found

**w9_grass10** (18 lines)  
Grass kept off the pavement round the old inn (_w10).  
keys: -  
reads: \T_Grass_D_%s_w10.png, \w3\T_Grass_D_%s_w7.png, \w3\grass6\T_Grass_D_%s_w6.png, \w3\grass8\T_Grass_D_%s_w8.png, \w3\grass9\T_Grass_D_%s_w9.png, \w3\inn_ground.json  
called by: -  
changes: nothing found

**w9_grass10_import** (22 lines)  
Black for timbers, and the grass picture _w10 (map v4.3, 27 December 2026).  
keys: -  
reads: C:\Town\Saved\Claude_2026-12-24\workers\w9t.txt, \w3\grass10\T_Grass_D_*_w10.png; 4 /Game/ assets  
called by: -  
changes: save, import, set property, materials, new asset

**w9_grass11** (12 lines)  
Grass kept off the paving and out of the rooms of the medical centre by Sainsbury's (_w11).  
keys: -  
reads: \T_Grass_D_%s_w11.png, \w3\forest_end.json, \w3\grass10\T_Grass_D_%s_w10.png, \w3\grass8\T_Grass_D_%s_w8.png, \w3\grass9\T_Grass_D_%s_w9.png  
called by: -  
changes: nothing found

**w9_grass11_import** (16 lines)  
The grass picture _w11 (map v4.3, 27 December 2026).  
keys: -  
reads: C:\Town\Saved\Claude_2026-12-24\workers\w9g11.txt, \w3\grass11\T_Grass_D_*_w11.png; 1 /Game/ assets  
called by: -  
changes: save, import, set property

**w9_grass12_import** (16 lines)  
The grass picture _w12 (map v4.3, 27 December 2026).  
keys: -  
reads: C:\Town\Saved\Claude_2026-12-24\workers\w9g12.txt, \w3\grass12\T_Grass_D_*_w12.png; 1 /Game/ assets  
called by: -  
changes: save, import, set property

**w9_grass7** (31 lines)  
Paints for courts and pitches, and the grass pictures _w6 (map v4.3, 27 December 2026).  
keys: -  
reads: C:\Town\Saved\Claude_2026-12-24\workers\w9c.txt, \w3\T_Grass_D_E487_N166_w7.png, \w3\T_Grass_H_E487_N166_w7.png; 3 /Game/ assets  
called by: -  
changes: save, import, set property, materials, delete asset, new asset

**w9_grass8** (20 lines)  
Grass kept off the playgrounds' soft surfacing (_w8).  
keys: -  
reads: \T_Grass_D_%s_w8.png, \w3\T_Grass_D_%s_w7.png, \w3\grass6\T_Grass_D_%s_w6.png, \w3\play.json  
called by: -  
changes: nothing found

**w9_grass8_import** (26 lines)  
Paints for courts and pitches, and the grass pictures _w6 (map v4.3, 27 December 2026).  
keys: -  
reads: C:\Town\Saved\Claude_2026-12-24\workers\w9d.txt, \w3\grass8\T_Grass_D_*_w8.png; 3 /Game/ assets  
called by: -  
changes: save, import, set property, materials, delete asset, new asset

**w9_grass9** (20 lines)  
Grass kept off the playgrounds' soft surfacing (_w9): Warfield Park's homes.  
keys: -  
reads: \T_Grass_D_%s_w9.png, \w3\T_Grass_D_%s_w7.png, \w3\grass6\T_Grass_D_%s_w6.png, \w3\grass8\T_Grass_D_%s_w8.png, \w3\homes.json  
called by: -  
changes: nothing found

**w9_grass9_import** (26 lines)  
Paints for courts and pitches, and the grass pictures _w6 (map v4.3, 27 December 2026).  
keys: -  
reads: C:\Town\Saved\Claude_2026-12-24\workers\w9e.txt, \w3\grass9\T_Grass_D_*_w9.png; 3 /Game/ assets  
called by: -  
changes: save, import, set property, materials, delete asset, new asset

**w9_homes** (79 lines)  
Warfield Park's homes in map v4.3 (27 December 2026): designs as instances, paths and drives on the ground.  
keys: -  
reads: \homes.json, \homes_cut.json, \homes_near.json; 1 /Game/ assets  
called by: -  
changes: spawn, destroy, save, set property, materials, new asset

**w9_inn_ground** (21 lines)  
Ground, garden wall, pergola and tables round the old inn on the High Street (map v4.3, 27 December 2026).  
keys: -  
reads: \inn_ground.json; 1 /Game/ assets  
called by: -  
changes: materials

**w9_inside** (170 lines)  
Stands buildings with their insides in map v4.3: w3\insides\<place>.json.gz (form in next/insides/RULES.md, section 6) and the shared parts shopkit_*.json.gz, petrol_kit*.json.gz.  
keys: -  
reads: .json.gz, insides_cut.json, insides_land.json, kit_slots.json, put.json; 2 /Game/ assets  
called by: go_all  
changes: spawn, destroy, save, set property, materials, new asset

**w9_inside_paints** (56 lines)  
Paints of the insides (pub, supermarkets, petrol stations) for map v4.3, windowless Unreal.  
keys: -  
reads: C:\Town\Saved\Claude_2026-12-24\workers\w9in.txt, \*.json.gz; 8 /Game/ assets  
called by: -  
changes: save, import, set property, materials, new asset

**w9_joseph** (17 lines)  
St Joseph's Catholic Church, Stanley Walk, in map v4.3 (27 December 2026): takes the town's plain block out and stands the real shape.  
keys: -  
reads: \joseph.json; 1 /Game/ assets  
called by: -  
changes: nothing found

**w9_junction** (59 lines)  
The junction of Coral Reef, David Lloyd and Nine Mile Ride as Street View shows it (the owner, 27 December 2026).  
keys: -  
reads: \cuts5.json, \junction5.json, junction5_plants.json; 1 /Game/ assets  
called by: w9_busgate, w9_opladen, w9_signals  
changes: destroy, set property

**w9_lamp_paints** (45 lines)  
Paints for the new lamps (windowless Unreal): fourteen plain ones, and one that shines after dark for the LEDs.  
keys: -  
reads: C:\Town\Saved\Claude_2026-12-24\workers\w9lp.txt; 3 /Game/ assets  
called by: -  
changes: save, set property, materials, new asset

**w9_lamps3** (110 lines)  
New lamps in map v4.3 (the owner, 27 December 2026, on the lamp over the board at Martins Heron: "Light doesn't look realistic enough - then again i haven't seen it at night").  
keys: -  
reads: \street_lamps_stations.json, \street_lamps_v43.json, lamps3.json, lamps3_lit.json, lamps3_rows.json, lamps_mh.json; 1 /Game/ assets  
called by: go_all, w9_lamps_rust, w9_move_poles  
changes: spawn, destroy, save, set property, materials, new asset

**w9_lamps_rust** (59 lines)  
Rust-brown lamp columns round the bus station (27 December 2026).  
keys: -  
reads: lamps3.json, lamps3_rows.json, lamps_black.json, lamps_rust.json; 1 /Game/ assets  
called by: -  
changes: save, set property, materials, new asset

**w9_land** (161 lines)  
Lowers the owner's landscape in map v4.3 where it stands above new floors, forecourts, roads and lake beds.  
keys: -  
reads: files.json, land.json, land_all.json, land_state.json  
called by: -  
changes: spawn, destroy

**w9_land_lakes** (129 lines)  
Beds for the lakes, ponds and brooks of map v4.3: the town's own grass and soil under the water are cut away, a bed is laid (shallow muddy margin, dark silt with leaves further in), and the water sheets take the new wate…  
keys: -  
reads: lakes.json, lakes_cut.json, lakes_cut_done.json, lakes_lay.json.gz, near_a_lakes_%03d.json; 2 /Game/ assets  
called by: -  
changes: destroy, save, set property, materials, delete asset

**w9_land_paints** (70 lines)  
Water for the lakes, ponds and brooks of map v4.3 that have a bed (windowless Unreal): one material of the kind "Single Layer Water" and three paints of it.  
keys: -  
reads: C:\Town\Saved\Claude_2026-12-24\workers\w9ld.txt; 1 /Game/ assets  
called by: -  
changes: save, set property, materials, new asset

**w9_mem_light** (26 lines)  
Two switches that save memory and cannot be seen.  
keys: -  
reads: light_before.json  
called by: go_all, w9_mem_play  
changes: console

**w9_mem_look** (244 lines)  
Where does the memory go?  
keys: -  
reads: .json, .txt, BaseEngine.ini, _*.json; 1 /Game/ assets  
called by: w9_mem_light, w9_mem_standins, w9_mem_unload  
changes: console

**w9_mem_play** (47 lines)  
Starts Bracknell for PLAYING with one copy of the town in the memory instead of two: Unreal opens on its own small empty map, presses Play by itself, and the running game goes on to v4.3.  
keys: -  
reads: -; 1 /Game/ assets  
called by: -  
changes: nothing found

**w9_mem_standins** (46 lines)  
Smaller stand-ins for the town's ground.  
keys: -  
reads: standins.json  
called by: -  
changes: nothing found

**w9_mem_standins_night** (31 lines)  
Runs w9_mem_standins_run.py again and again until every mesh of mem\standins.json has its small stand-in.  
keys: -  
reads: _before.txt, standins.json, standins_done.json, stop_standins.txt, w9si.txt  
called by: -  
changes: nothing found

**w9_mem_standins_run** (32 lines)  
Works through mem\standins.json in an Unreal without a window: a smaller stand-in net for each mesh (see w9_mem_standins.py), saves it, goes on for at most 12 minutes, then ends; the next start goes on where this one sto…  
keys: -  
reads: standins.json, standins_done.json, w9si.txt  
called by: -  
changes: save, set property

**w9_mem_unload** (37 lines)  
Lets go of the volumes that the building scripts brought into the open editor (load_actors) and never gave back.  
keys: -  
reads: let_go.json  
called by: go_all  
changes: nothing found

**w9_mem_who** (30 lines)  
Who holds the memory of this PC?  
keys: -  
reads: -  
called by: -  
changes: nothing found

**w9_mend** (17 lines)  
Small gaps closed: the paving by The Bull and the open steps at the Crown Wood stop (map v4.3, 27 December 2026).  
keys: -  
reads: bull_patch.json, stop_patch.json; 1 /Game/ assets  
called by: -  
changes: nothing found

**w9_more** (26 lines)  
Giant redwoods and the brickworks chimney in map v4.3 (27 December 2026).  
keys: -  
reads: \more.json; 1 /Game/ assets  
called by: -  
changes: nothing found

**w9_move_poles** (143 lines)  
Bus-stop poles, lamps, a signal cabinet and some garden fences out of the way of our own buses and cars (27 December 2026).  
keys: -  
reads: _undone.json, lamps3.json, move_poles.json, move_poles_was.json, stops7.json, stops7_shapes.json  
called by: -  
changes: nothing found

**w9_near** (18 lines)  
Lists every triangle near a few spots, for mending small gaps (27 December 2026).  
keys: -  
reads: \near_%s_%s.json  
called by: go_all, old_shells, w9_busgate, w9_forest_end, w9_inside  
changes: nothing found

**w9_open** (44 lines)  
Archways and paths opened through houses of map v4.3 (27 December 2026).  
keys: -  
reads: \open_cut.json, \open_near2.json, \openings.json; 1 /Game/ assets  
called by: -  
changes: nothing found

**w9_opladen** (52 lines)  
Opladen Way as it is painted in reality: red hatched strip along the middle, white hatching, pockets with arrows, crossing with red approaches, refuges with lit bollards and keep-left signs, timber knee rail.  
keys: -  
reads: \opladen.json, \opladen_dump.json; 1 /Game/ assets  
called by: go_all  
changes: nothing found

**w9_opladen_paints** (22 lines)  
Paints for Opladen Way: worn red surfacing, lit bollards, sign blue, dark timber, buff tactile paving (windowless).  
keys: -  
reads: C:\Town\Saved\Claude_2026-12-24\workers\w9op.txt; 3 /Game/ assets  
called by: -  
changes: save, materials, new asset

**w9_p27** (210 lines)  
Stands the places of 27 December 2026 (p27\site_<name>.json.gz, made in the cloud by next/int_sites) in map v4.3.  
keys: -  
reads: .gz, base_%s.npy, cut_%s.json, near_a_p27_%s.json, now_%s.json.gz, paints.json; 1 /Game/ assets  
called by: -  
changes: spawn, destroy, save, set property, new asset

**w9_p27_paints** (55 lines)  
Paints of the places of 27 December 2026 (list: w3\p27\paints.json), windowless Unreal.  
keys: -  
reads: C:\Town\Saved\Claude_2026-12-24\workers\w9p27.txt, \w3\p27\%s.png, \w3\p27\paints.json; 4 /Game/ assets  
called by: -  
changes: save, import, set property, materials, new asset

**w9_p27_pc** (295 lines)  
The sums between near() and go() of w9_p27.py, in plain Python with numpy, on the PC (called by p27_stage.py; no Unreal, no cloud paths).  
keys: -  
reads: base_%s.npy, cut_%s.json, near_a_p27_%s.json, now_%s.json.gz, places.json, site_%s.json.gz  
called by: -  
changes: nothing found

**w9_paints** (29 lines)  
Paints for courts and pitches, and the grass pictures _w6 (map v4.3, 27 December 2026).  
keys: -  
reads: C:\Town\Saved\Claude_2026-12-24\workers\w9.txt, \w3\grass6\T_Grass_D_*_w6.png; 3 /Game/ assets  
called by: -  
changes: save, import, set property, materials, delete asset, new asset

**w9_paints2** (18 lines)  
Three more plain paints for the new buildings (map v4.3, 27 December 2026).  
keys: -  
reads: C:\Town\Saved\Claude_2026-12-24\workers\w9b.txt; 2 /Game/ assets  
called by: -  
changes: save, materials, delete asset, new asset

**w9_paints3** (29 lines)  
Plain paints for shop boards, frames and furniture of the shop parades (windowless).  
keys: -  
reads: C:\Town\Saved\Claude_2026-12-24\workers\w9p3.txt; 4 /Game/ assets  
called by: -  
changes: save, materials, new asset

**w9_patch** (57 lines)  
Small pieces of ground of our own in map v4.3 (a slope, a filled hole, a skin over a wall): every piece from a file of faces.  
keys: -  
reads: strip.json; 1 /Game/ assets  
called by: w9_reef_plates  
changes: spawn, destroy, save, set property, materials

**w9_pitch** (129 lines)  
Pitches and courts of 27 December 2026 (map v4.3): draws the orders of pitches.json on the ground that is there.  
keys: -  
reads: \pitches.json; 1 /Game/ assets  
called by: w9_homes, w9_play  
changes: nothing found

**w9_play** (68 lines)  
Playgrounds of map v4.3 (27 December 2026): own equipment as instances, soft surfacing on the ground, bow-top fences.  
keys: -  
reads: \play.json; 1 /Game/ assets  
called by: -  
changes: spawn, destroy, save, set property, materials, new asset

**w9_put** (167 lines)  
Street lights and roadside cabinets at the council's own places in map v4.3 (lamps.json from next/lamps).  
keys: -  
reads: .json, \felled.json, \felled_done.json, \lamps.json, bridges.json, trees_all.bin; 2 /Game/ assets  
called by: w9_blocks, w9_busgate, w9_cars3, w9_edges, w9_forest_end, w9_ghost, w9_homes, w9_inn_ground, w9_inside, w9_joseph, w9_junction, w9_lamps3, w9_mend, w9_more, w9_near, w9_open, w9_opladen, w9_p27, w9_pitch, w9_play, w9_r27, w9_rails, w9_signals, w9_site, w9_smoke, w9_solid, w9_stops7, w9_thatch, w9_trees  
changes: spawn, destroy, save, set property, new asset

**w9_r27** (240 lines)  
Common tools for everything of 27 December that is not a single building (islands, town centre, stations' lamps, route from Opladen Way to Market Street, hedges, cars, plants).  
keys: -  
reads: .gz, _cut.json, near_a_%s.json, put.json; 5 /Game/ assets  
called by: w9_seam, w9_signals  
changes: spawn, destroy, save, set property, materials, new asset

**w9_r27_pc** (193 lines)  
The sums between dump() and lay() / cut() for the set of 27 December (w9_r27.py), in plain Python with numpy, on the PC: moves what is laid onto the map's own ground (w9_settle.py) and finds the faces of the old ground t…  
keys: -  
reads: (?:_w(\d+))?\.png, .gz, .npy, .png, _before_r27.json, _w*.png  
called by: w9_seam_pc, w9_signals_pc  
changes: nothing found

**w9_rails** (105 lines)  
Pedestrian guard rails and steel crash barriers where the laser survey of January 2020 shows them and our ground agrees.  
keys: -  
reads: rails_kit.json, rails_rows.json; 2 /Game/ assets  
called by: go_all  
changes: spawn, destroy, save, set property, materials, new asset

**w9_redwood_import** (27 lines)  
Brings the giant redwood in (windowless Unreal).  
keys: -  
reads: C:\Town\Data\Incoming\Claude_2026-12-24\w3\SM_Tree_Wellingtonia_v4_a.fbx, C:\Town\Saved\Claude_2026-12-24\workers\w9f.txt; 1 /Game/ assets  
called by: -  
changes: save, import, set property, materials

**w9_reef_line_paint** (22 lines)  
Paint for the worn blue lines in Coral Reef's car park (windowless Unreal).  
keys: -  
reads: C:\Town\Saved\Claude_2026-12-24\workers\w9rl.txt; 1 /Game/ assets  
called by: -  
changes: delete asset, new asset

**w9_reef_lines** (22 lines)  
Coral Reef's car park in map v4.3 (the owner, 27 December 2026, on the arrow across the parking bays: "Blue arrows look out of place").  
keys: -  
reads: reef_lines.json, reef_lines_dump.json; 1 /Game/ assets  
called by: go_all  
changes: set property

**w9_reef_plates** (24 lines)  
Coral Reef's slides: post collars that hang in the air (their posts are not in the model) taken out of a copy of our own; the owner's own piece stays as it is.  
keys: -  
reads: reef_plates.json; 1 /Game/ assets  
called by: -  
changes: save, set property, delete asset, new asset

**w9_rooms_children** (20 lines)  
Windowless: every paint that the stage 'rooms' may need for the windows of known fronts, made beforehand (in the open editor each one costs 25 seconds and memory).  
keys: -  
reads: w9rc.txt; 1 /Game/ assets  
called by: -  
changes: nothing found

**w9_seam** (11 lines)  
lays what w9_seam_pc.py worked out: the strip under the seam and the upright kerb faces that were missing (stages r27route2, r27centre).  
keys: -  
reads: _seam.json  
called by: seam_stage  
changes: nothing found

**w9_seam_pc** (57 lines)  
The seam between old and new ground (stages r27route2, r27centre), on the PC, files only: a strip of road 1.5 cm under the surface along the outline of what was cut, so that no sky shows through a hair-wide gap; and the …  
keys: -  
reads: _seam.json  
called by: -  
changes: nothing found

**w9_settle** (216 lines)  
settle.py (on the PC: w3\w9_settle.py): puts things that were built on an OLDER copy of the ground onto the ground as map v4.3 really has it.  
keys: -  
reads: .npy  
called by: w9_p27_pc, w9_r27_pc, w9_seam_pc, w9_signals_pc  
changes: nothing found

**w9_sharp** (23 lines)  
Texture places in full precision for my own laid pieces that are not Nanite: in half precision a place 650 m from the zero is only good to half a metre, and small faces show bars instead of tarmac (seen at the seams of B…  
keys: -  
reads: -; 1 /Game/ assets  
called by: seam_stage  
changes: set property

**w9_signals** (192 lines)  
Traffic lights and signal crossings of the whole town in the British arrangement: posts, lights, push-button boxes, red men, cabinets, stop lines, zigzags, studs, blister paving, four middle islands.  
keys: -  
reads: signals.json, signals_dump.json, signals_now.json, signals_rows_now.json; 1 /Game/ assets  
called by: signals_stage  
changes: spawn, destroy, save, set property, materials, new asset

**w9_signals_pc** (22 lines)  
The sums for the traffic lights between dump() and lay(), on the PC, in plain Python with numpy (no Unreal): the flat pieces and the four middle islands were built on the ground of 26 December; here they move onto the gr…  
keys: -  
reads: near_a_signals.json, near_a_signals_drop.json, signals.json, signals_base_%s.npy, signals_drop_cut.json, signals_now.json  
called by: signals_stage  
changes: nothing found

**w9_site** (31 lines)  
Stands ready-made places (site_<name>.json: buildings with their paints, outlines to clear) in map v4.3 and takes the town's plain blocks out.  
keys: -  
reads: \site_%s.json; 2 /Game/ assets  
called by: go_all  
changes: nothing found

**w9_smoke** (14 lines)  
The old inn at 79 High Street in map v4.3 (27 December 2026): takes the plain white block out of the Lexicon's details and stands the new building.  
keys: -  
reads: \smoke.json, \smoke_cut.json; 1 /Game/ assets  
called by: -  
changes: nothing found

**w9_smoke_paint** (25 lines)  
Paint for the old inn on the High Street (windowless).  
keys: -  
reads: C:\Town\Saved\Claude_2026-12-24\workers\w9s.txt, \w3\%s.png; 3 /Game/ assets  
called by: -  
changes: save, import, set property, materials, new asset

**w9_smoke_paint2** (23 lines)  
Darker paints for the old inn and the thatched roofs (windowless).  
keys: -  
reads: C:\Town\Saved\Claude_2026-12-24\workers\w9s2.txt, \w3\%s.png; 3 /Game/ assets  
called by: -  
changes: save, import, set property, materials, new asset

**w9_solid** (70 lines)  
Unseen solid pieces, so that one no longer walks through shelves, tills, counters, tables and shop windows of the insides, the medical centre and the rooms behind the shop fronts.  
keys: -  
reads: .json.gz, solid_%s.json.gz  
called by: solid_stage  
changes: spawn, destroy, save, set property

**w9_stop_glass** (62 lines)  
Clear panes for the bus shelters (27 December 2026).  
keys: -  
reads: C:\Town\Saved\Claude_2026-12-24\workers\w9sg.txt, stops7_shapes.json; 3 /Game/ assets  
called by: go_all, w9_stops_again  
changes: save, set property, materials, new asset

**w9_stop_paints** (67 lines)  
Paints for the new bus stops (windowless Unreal, about a quarter of a minute; run w9_lamp_paints first): the words of all signs and timetables out of one picture of data, the lit poster, frosted panes, and seventeen plai…  
keys: -  
reads: C:\Town\Saved\Claude_2026-12-24\workers\w9sp.txt, \T_Stops7_posters.png, \T_Stops7_words.png, \stops7_paint.json; 3 /Game/ assets  
called by: -  
changes: save, import, set property, materials, delete asset, new asset

**w9_stops7** (155 lines)  
New bus stops in map v4.3 (the owner, 27 December 2026: "Maybe include more realistic bus stops, where you can recognise that the bus stop is from Bracknell and also has readable bus times?").  
keys: -  
reads: \street_lamps_stops.json, stops7.json, stops7_old.json, stops7_out.json, stops7_put.json, stops7_shapes.json; 2 /Game/ assets  
called by: go_all, w9_edges, w9_move_poles, w9_stops_again  
changes: spawn, destroy, save, set property, materials, new asset

**w9_stops_again** (11 lines)  
Five bus stops put right after the checker's walk (27 December 2026): Goodwood Crescent gets the dark green shelter of Buckler's Park instead of two poles, double poles at Goodwood Crescent and Deepdale go, no shelter at…  
keys: -  
reads: stops7.json  
called by: w9_move_poles  
changes: nothing found

**w9_thatch** (19 lines)  
Thatched roofs in map v4.3 (27 December 2026).  
keys: -  
reads: \thatch.json, \thatch_cut.json, \thatch_near.json, \thatch_where.json; 1 /Game/ assets  
called by: -  
changes: nothing found

**w9_thatch_paint** (25 lines)  
Thatch paints (windowless).  
keys: -  
reads: C:\Town\Saved\Claude_2026-12-24\workers\w9g.txt, \w3\%s.png; 3 /Game/ assets  
called by: -  
changes: save, import, set property, materials, new asset

**w9_tree_import** (37 lines)  
Brings three new evergreens in (windowless Unreal): a Leyland cypress, a holly tree, a cherry laurel, with leaf paints of their own.  
keys: -  
reads: .fbx, C:\Town\Saved\Claude_2026-12-24\workers\w9tr.txt, \shapes.json; 2 /Game/ assets  
called by: -  
changes: save, import, set property, materials, new asset

**w9_trees** (146 lines)  
All changes to the trees of map v4.3 in one stage (27 December 2026): which are evergreen and which bare in winter, from the laser survey of January 2020, and every tree that was seen on Street View, in papers or in the …  
keys: -  
reads: _back.json, put.json, trees.json.gz, was_%s.json; 1 /Game/ assets  
called by: trees_stage  
changes: spawn, destroy, save, set property, new asset

**w9_window_rooms** (239 lines)  
Rooms behind the windows of the homes, by paint alone (27 December 2026).  
keys: -  
reads: .png, C:\Town\Saved\Claude_2026-12-24\workers\w9wr.txt, window_rooms.json; 2 /Game/ assets  
called by: rooms_stage, w9_rooms_children  
changes: save, import, set property, materials, new asset

**walk_r7_1228** (231 lines)  
Walk round Bracknell at eye height, get into a parked car and drive (F), jump to a place with a number key, change the time of day (T) and the weather (R).  
keys: B, C, Eight, Five, Four, G, H, I, J, K, L, LeftControl, LeftShift, M, MouseScrollUp, N, Nine, One, P, R, Seven, Six, T, Three, Two, V, X, Zero  
reads: inside_spots.json, made_in_unreal.json, street_lamps_crow.json, street_lamps_lexicon.json  
called by: -  
changes: set property, move actors, console

**walk_r7_look** (226 lines)  
Walk round Bracknell at eye height, get into a parked car and drive (F), jump to a place with a number key, change the time of day (T) and the weather (R).  
keys: B, C, Eight, Five, Four, G, H, I, J, K, L, LeftControl, LeftShift, M, N, Nine, One, P, R, Seven, Six, T, Three, Two, V, X, Zero  
reads: inside_spots.json, made_in_unreal.json, street_lamps_crow.json, street_lamps_lexicon.json  
called by: -  
changes: set property, move actors, console


## Who calls whom (imports and sys.modules lookups)

- bracknell_map_r1 → bracknell_r10, places_r10
- bracknell_map_r2 → bracknell_map_r1, bracknell_r10, places_r10
- bracknell_r10 → import_town_into_unreal_2026-12-25_r10, places_r10
- buses3_stage → w9_buses3
- buses_worker_c3 → live_buses_c3
- cars3_stage → w9_cars3
- chain_2712 → go_all
- christmas_beads_r1 → import_town_into_unreal_2026-12-25_r10
- christmas_r1 → import_town_into_unreal_2026-12-25_r10, round3
- clear_glass_r1 → bracknell_map_r2
- crow_land → equal_r1
- crow_volumes → equal_r1
- drive_r1 → rain_r1
- equal_crow → equal_r1
- equal_north → equal_r1
- equal_pieces → equal_r1
- equal_places → equal_r1
- equal_r1 → places_r10, round3
- equal_south → equal_r1
- first_look → shots_r10
- first_look2 → first_look
- game_look → walk_r5
- garth_r2 → import_town_into_unreal_2026-12-25_r10, round3
- garth_r3 → import_town_into_unreal_2026-12-25_r10, round3
- go_all → old_shells, shots_play, w9_boards7, w9_buses2, w9_busgate, w9_edges, w9_forest_end, w9_inside, w9_lamps3, w9_mem_light, w9_mem_unload, w9_near, w9_opladen, w9_rails, w9_reef_lines, w9_site, w9_stop_glass, w9_stops7, walk_r7
- ground_r1 → rain_r1, workers_r1
- ground_r2 → ground_r1
- ground_r3 → bracknell_map_r2, ground_r1, ground_r2, rain_r1
- live_buses_c1 → bracknell_r10
- live_buses_c2 → bracknell_r10
- live_buses_c3 → bracknell_r10
- old_shells → go_all, w9_near
- places_r10 → import_new_places_into_unreal_2026-12-24_r2
- rain_r1 → bracknell_map_r1, workers_r1
- ride_inside_import_r1 → import_town_into_unreal_2026-12-25_r10, round3
- ride_r2 → ride_r1, sky_r1
- rings_surf → import_town_into_unreal_2026-12-25_r10
- rooms_stage → w9_window_rooms
- round3 → bracknell_map_r2, drive_r1, ground_r2
- round4 → round3
- round5 → round3, round4
- round5_held → round5
- round5_nan → equal_r1
- round5_pieces → round3
- round5_surfaces → round5
- round5_trees_out → equal_r1
- round5_volumes → equal_r1, round5
- round5_walkable → round3
- round_traffic → round3, traffic_in_map
- seam_stage → w9_seam, w9_sharp
- shots_play → pie_test, walk_r7
- signals_stage → w9_signals, w9_signals_pc
- sky_r1 → workers_r1
- sky_r1_lamps → sky_r1, workers_r1
- solid_stage → w9_solid
- street_trees_r1 → workers_r1
- tour_r2 → arrive_r1
- traffic_in_map → round3
- trains_old_stage → round3
- trees_stage → w9_trees
- under_read → go_all
- w9_blocks → w9_put
- w9_board_paints → import_town_into_unreal_2026-12-25_r10
- w9_buses2 → live_buses_c2
- w9_buses3 → go_all, live_buses_c3
- w9_busgate → w9_edges, w9_junction, w9_near, w9_put
- w9_cars3 → w9_put
- w9_edges → import_town_into_unreal_2026-12-25_r10, w9_put, w9_stops7
- w9_forest_end → w9_blocks, w9_near, w9_put
- w9_ghost → w9_blocks, w9_put
- w9_homes → import_town_into_unreal_2026-12-25_r10, w9_pitch, w9_put
- w9_inn_ground → w9_put
- w9_inside → import_town_into_unreal_2026-12-25_r10, w9_blocks, w9_edges, w9_near, w9_put
- w9_inside_paints → import_town_into_unreal_2026-12-25_r10
- w9_joseph → w9_blocks, w9_put
- w9_junction → w9_put
- w9_lamps3 → import_town_into_unreal_2026-12-25_r10, w9_put
- w9_lamps_rust → w9_lamps3
- w9_mem_light → w9_mem_look
- w9_mem_play → w9_mem_light, walk_r7
- w9_mem_standins → w9_mem_look
- w9_mem_unload → w9_mem_look
- w9_mend → w9_put
- w9_more → w9_put
- w9_move_poles → w9_lamps3, w9_stops7, w9_stops_again
- w9_near → w9_put
- w9_open → w9_put
- w9_opladen → w9_junction, w9_put
- w9_p27 → import_town_into_unreal_2026-12-25_r10, w9_put
- w9_p27_paints → import_town_into_unreal_2026-12-25_r10
- w9_p27_pc → w9_settle
- w9_pitch → w9_put
- w9_play → import_town_into_unreal_2026-12-25_r10, w9_pitch, w9_put
- w9_put → import_town_into_unreal_2026-12-25_r10
- w9_r27 → import_town_into_unreal_2026-12-25_r10, w9_put
- w9_r27_pc → w9_settle
- w9_rails → import_town_into_unreal_2026-12-25_r10, w9_put
- w9_reef_line_paint → import_town_into_unreal_2026-12-25_r10
- w9_reef_plates → w9_patch
- w9_rooms_children → w9_window_rooms
- w9_seam → w9_r27
- w9_seam_pc → w9_r27_pc, w9_settle
- w9_signals → import_town_into_unreal_2026-12-25_r10, w9_junction, w9_put, w9_r27
- w9_signals_pc → w9_r27_pc, w9_settle
- w9_site → w9_blocks, w9_put
- w9_smoke → w9_put
- w9_solid → w9_put
- w9_stop_paints → import_town_into_unreal_2026-12-25_r10
- w9_stops7 → crownwood_r1, import_town_into_unreal_2026-12-25_r10, w9_put
- w9_stops_again → w9_stop_glass, w9_stops7
- w9_thatch → w9_put
- w9_trees → import_town_into_unreal_2026-12-25_r10, w9_put
- w9_window_rooms → import_town_into_unreal_2026-12-25_r10
- walk_r4 → rain_r1, sky_r1
- walk_r5 → drive_r1, rain_r1, ride_r1, sky_r1, sound_r1
- walk_r6 → drive_r1, rain_r1, ride_r1, sky_r1, sound_r1, tour_r1
- walk_r7 → arrive_r1, boards_r1, crownwood_r1, drive_r1, grass_r1, look_r1, rain_r1, ride_r2, sky_r1, sound_r1, tour_r2, winter_r1
- walk_r7_1228 → arrive_r1, boards_r1, crownwood_r1, drive_r1, grass_r1, look_r1, rain_r1, ride_r2, sky_r1, sound_r1, tour_r2, walk_r7, winter_r1
- walk_r7_look → arrive_r1, boards_r1, crownwood_r1, drive_r1, grass_r1, look_r1, rain_r1, ride_r2, sky_r1, sound_r1, tour_r2, walk_r7, winter_r1
- walk_start_v4 → walk_r3
- walk_start_v4b → walk_r4
- walk_start_v5 → walk_r5
- walk_start_v6 → walk_r6
- walk_start_v7 → walk_r7
- walk_start_v8 → walk_r7
- workers_r1 → import_town_into_unreal_2026-12-25_r10, places_r10

## Game scripts nobody calls, while a newer version of the same name exists

- game/garth: garth_r2 superseded by garth_r3
- game/live_buses: live_buses_c1 superseded by live_buses_c2
- game/walk: walk_r2 superseded by walk_r7
- game/walk_start: walk_start_v4, walk_start_v4b, walk_start_v5, walk_start_v6, walk_start_v7 superseded by walk_start_v8
- imports/walk: walk_r7_look superseded by walk_r7_1228

## Game scripts that no other script imports (entry points or unused)

bodies_nanite, calmer_paving, christmas_beads_r1, christmas_r1, clear_glass_r1, crow_land, crow_volumes, equal_crow, equal_north, equal_pieces, equal_places, equal_south, first_look2, game_look, garth_r2, garth_r3, ground_grid, ground_r3, live_buses_c1, live_trains_c1, relay_r1, ride_inside_import_r1, round5_held, round5_nan, round5_pieces, round5_surfaces, round5_trees_out, round5_volumes, round5_walkable, round_traffic, round_two, session_2026-12-25, shop_lamps_r1, station_crow_r1, street_trees_r1, train_look_r1, walk_all, walk_r2, walk_start_v4, walk_start_v4b, walk_start_v5, walk_start_v6, walk_start_v7, walk_start_v8, walk_test, write_fbx

## Functions written twice (same body in different files)

- off: walk_r2:40, walk_r3:54, walk_r4:65, walk_r5:124, walk_r6:161, walk_r7:222, walk_r7_1228:227, walk_r7_look:222
- on: walk_r2:36, walk_r3:51, walk_r4:62, walk_r5:121, walk_r6:158
- clock: walk_r5:38, walk_r6:45, walk_r7:76, walk_r7_1228:76, walk_r7_look:76
- held: walk_r5:50, walk_r6:57, walk_r7:88, walk_r7_1228:88, walk_r7_look:88
- unsaved: live_buses_c1:43, live_buses_c2:43, live_trains_c1:37, live_buses_c3:43
- stop_if_unsaved: live_buses_c1:48, live_buses_c2:48, live_trains_c1:42, live_buses_c3:48
- ints: live_buses_c1:63, live_buses_c2:63, live_trains_c1:57, live_buses_c3:63
- hours_of: live_buses_c1:76, live_buses_c2:76, live_trains_c1:70, live_buses_c3:76
- axes: live_buses_c1:120, live_buses_c2:120, live_trains_c1:153, live_buses_c3:120
- at_time: live_buses_c1:129, live_buses_c2:129, live_trains_c1:162, live_buses_c3:129
- _new_sequence: live_buses_c1:138, live_buses_c2:138, live_trains_c1:171, live_buses_c3:138
- _spawnable: live_buses_c1:146, live_buses_c2:146, live_trains_c1:179, live_buses_c3:146
- _spawn_keys: live_buses_c1:159, live_buses_c2:159, live_trains_c1:192, live_buses_c3:159
- _keys: live_buses_c1:174, live_buses_c2:174, live_trains_c1:207, live_buses_c3:174
- _attach: live_buses_c1:180, live_buses_c2:180, live_trains_c1:213, live_buses_c3:180
- _made_hours: live_buses_c1:283, live_buses_c2:283, live_trains_c1:281, live_buses_c3:283
- _start_seconds: live_buses_c1:289, live_buses_c2:289, live_trains_c1:287, live_buses_c3:289
- _settings: live_buses_c1:296, live_buses_c2:296, live_trains_c1:294, live_buses_c3:296
- _settings_probe: live_buses_c1:428, live_buses_c2:428, live_trains_c1:449, live_buses_c3:428
- world: w9_forest_end:12, w9_inside:9, w9_patch:7, w9_solid:10
- meta: live_buses_c1:55, live_buses_c2:55, live_buses_c3:55
- meshes: live_buses_c1:86, live_buses_c2:86, live_buses_c3:86
- find: live_buses_c1:101, live_buses_c2:101, live_buses_c3:101
- text_slugs: live_buses_c1:114, live_buses_c2:114, live_buses_c3:114
- _hour: live_buses_c1:185, live_buses_c2:185, live_buses_c3:185
- make: live_buses_c1:250, live_buses_c2:250, live_buses_c3:250
- _play_tick: live_buses_c1:301, live_buses_c2:301, live_buses_c3:301
- _show_standing: live_buses_c1:326, live_buses_c2:326, live_buses_c3:326
- on: live_buses_c1:342, live_buses_c2:342, live_buses_c3:342
- off: live_buses_c1:366, live_buses_c2:366, live_buses_c3:366

(135 functions are repeated word for word in more than one file)


FINISHED: job 15
