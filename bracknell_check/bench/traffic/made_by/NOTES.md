# Moving traffic: notes (traffic helper, 25 Dec 2026)

**Read the block 'SECOND ROUND' at the end first: it replaces the results table, weak points 1 to 4 and the demand cap further up.**

State: complete chain from our carriageway centre lines to game data and a player, rehearsed on a stand-in only. **Nothing was run in Unreal.** Numbers of the checks: `out/checks/`.

## Counted (Department for Transport, read 25 Dec 2026 through WebFetch from roadtraffic.dft.gov.uk/api, Open Government Licence)
- Bracknell Forest is local authority 180: 82 count points, 46 inside E 485000-490000, N 165000-172000.
- Yearly average daily flow by direction, cars and vans (`work/dft_aadf_dir.csv`): 12 points on A roads for 2024 (4 of them counted in 2024, 8 estimated by the DfT from the year before), 15 minor-road points (2 from 2024, 13 from 2019, the last year the API lists them). 12 minor points have no value in 2019 or 2022-24 and were NOT fetched: 919554, 919560, 930524, 930525, 930526, 944776, 944779, 944780, 944786, 951820, 951821, 990080.
- Hourly counts 07:00-19:00 by direction at point 6910 (A322 Bagshot Road, 8 May 2024): `work/dft_raw_6910_20240508.csv`. Used as the shape of the day for hours 07-18 on ALL roads (both directions together: the tide on other roads is not known).
- Share of vans: as counted at each point (lgvs / (cars + lgvs), about 14 %). Lorries (2-6 %) and motorcycles are left out; buses come from the timetable.
- Which of our road pieces each point lies on: `work/count_edges.csv` (nearest piece of the right road number and direction; all within 16 m).

## Measured against our own model
- Lanes: from `buses_north/work/net_all.pkl` (our carriageway centre lines, widths from the laser fit), cut at the drawn box x 0..5000, y 0..7000: 294 km of road, 652 km of lanes and junction curves. Lane width = carriageway width / lanes (2.1 to 3.65 m), left of the centre line on two-way roads.
- Heights: mean of the road triangles (g_road, g_service ...) under both wheel tracks (0.75 m each side), every 2 m, through `scripts/bn/heights.py` (copy of buses_north's). Under bridge decks the road underneath is taken (474 points mended).
- Wheel tracks not over a road surface of the model: 7.7 km of 652 km of lane (`out/lanes_off_the_road.csv`: kerbs and islands at junctions, slip roads the town does not draw).

## Assumed (not counted, not measured)
- Night hours: shape of the DfT's table TRA0307 (weekday, by hour) **from memory**: the table itself could not be found today (one web search, no hit). Index, average hour = 100: 00h 18, 01h 12, 02h 10, 03h 12, 04h 20, 05h 44, 06h 95, 19h 105, 20h 76, 21h 58, 22h 44, 23h 30. A weekday = 1.04 x the average day; December = 0.97 x the year.
- Homes: one home per 7 m of estate street (about 23,000 homes on 161 km), 2.6 car-driver trips a home a day that start or end at home; 45 % of them leave or enter the town at its edge, the rest go to or come from distributor roads in town. Share leaving home: 80 % until 09:30, 50 % midday, 30 % at 17:30, 20 % evening. These trips are put on the roads first; the rest of each count is filled by SUMO's routeSampler from 47,000 candidate routes (edge to edge 45 %, edge to town 20 %, town to edge 20 %, town to town 15 %; each must pass two count points).
- Cars pop in and out of view where a trip begins or ends: at the edge of the box, and **in the middle of an estate street for home trips** (no driveways, no pulling out from the kerb).
- Speeds: the map's limit, else by class (buses_north's table); estate roads at most 25 mph, shared streets 15 mph; bends: sideways pull 2.0 m/s2 over the piece of road (long roads cut into 100 m pieces); turns in junctions SUMO's own (5.5 m/s2 limit).
- Drivers: SUMO's Krauss model, 2.4 m/s2 up, 4.0 down, 1.2 s headway, 2.2 m gap standing, speed about the limit +-8 %.
- Roundabouts: those inside have priority (netconvert, left-hand). Mini roundabouts: plain give-way junctions.
- **Signals (weak):** the map has signals at 84 junction nodes. Only the 6 crossings where a main road is cut straight through a roundabout (A322 at the Hanworth roundabout) keep signals (netconvert's own fixed programme, 72 s cycle). **All other signal junctions run as GIVE-WAY junctions in their drawn form** (main road first; crossing a dual carriageway in two goes). Tried on 25 Dec at 08:00 and dropped: netconvert's guessed programmes at all of them, actuated (820 vehicles stood over 3 min) and fixed (665); the 9 big crossings joined into one junction each, as give-way (cars locked across each other, 17,000 overlap pair-seconds) and with one fixed programme (A322 at 6 mph). `SIGNALS=big` or `all` before t1_net.py builds those variants. Signalled pedestrian crossings: always green for cars. Real stage plans are not public.
- **Peak demand is cut (weak):** even so the simulated junctions of the A322 and the big roundabouts pass too little. `t2_demand.py` therefore puts at most 5.0 % of the day's flow into an hour (CAP): 08:00 and 17:30 get about 62 % of what the counts give, 14:00 about 82 %, the other six times all of it. The flow tables in `out/checks/flows_*.csv` compare with the FULL counted flow, so the shortfall shows.
- Kinds: the ten kinds of the driving car; shares hatch 24, mini 10, family 14, SUV 16, big SUV 5, estate 6, saloon 7, MPV 4, van 9, panel van 5 (assumed); colours by the parked cars' shares (cars3.json: grey 15, dark grey 10, black 21, blue 16, white 16, silver 8, red 8, green 3; the four rare colours left out); vans mostly white (assumed).
- Loop: each time of day is 20 minutes that start at the clock time, after 20 minutes of run-in. When the 20 minutes begin again every car changes place at once (not hidden).
- The seated driver: an adult of about 1.75 m, sizes assumed, three variants, placed from each kind's eye point and steering wheel (drive_kinds.json).

## Buses
`scripts/t3b_buses.py` turns `buses_north/out/tracks_for_traffic.pkl` (taken 20:30; if it is made again, run t3b and the times again) into moving obstacles: each simulation step every bus in view is put where the timetable has it (TraCI moveToXY through libsumo); cars queue behind it and give way to it. The buses themselves are not in the traffic files (live_buses_r2 shows them).

## Files
- `out/traffic_r1.py` the player; `out/walk_r6.py` = walk_r5.py + 5 lines (import, reset, key C, tick): replaces `integrate/unreal/walk_r5.py`.
- `out/traffic/traffic_net.bin` (3.3 MB, lanes; shared by all times) + `traffic_HHMM.bin` (nine); `out/unreal_drive/drive_kinds.json` (copy; the player reads it).
- `out/traffic_parts/` 30 drivers + 10 lamp-glow meshes (FBX) + traffic_parts.json; `out/checks/`; `out/parked_cars_in_a_lane.csv`; `out/lanes_off_the_road.csv`; `look/` plans and pictures.
- Scripts in order: t1_net, t2_demand (pools, then a time), t3b_buses, t3_sim, t4_export (net, then a time), t9_checks, t8_plans, t7_parts, t10_pictures, t6_player; `scripts/run_all.sh [times]` = t2+t3+t4+t9 for each time.

## Results (25 Dec, 21:45; tables in out/checks/: summary.csv, checks_HHMM.txt, flows_HHMM.csv, overlaps_HHMM.csv)
| time | demand put in | vehicles in 20 min | most at once | flow at the 53 DfT point-directions, simulated / counted share | GEH < 5 | given up after 3 min | overlap pair-seconds |
|---|---|---|---|---|---|---|---|
| 04:30 | 100 % | 615 | 170 | 2,880 / 2,747 veh/h | 53 of 53 | 0 | 175 |
| 05:40 | 100 % | 1,504 | 427 | 6,765 / 6,989 | 52 | 13 | 523 |
| 08:00 | 62 % | 4,181 | 1,805 | 15,591 / 29,075 (54 %) | 13 | 90 | 34,222 |
| 14:00 | 83 % | 4,270 | 2,087 | 13,881 / 21,751 (64 %) | 27 | 123 | 7,202 |
| 17:30 | 61 % | 4,270 | 2,125 | 13,770 / 29,363 (47 %) | 12 | 166 | 14,832 |
| 20:20 | 100 % | 1,888 | 630 | 8,082 / 8,706 | 50 | 42 | 1,652 |
| 21:35 | 100 % | 1,317 | 382 | 6,096 / 6,241 | 53 | 0 | 585 |
| 22:10 | 100 % | 1,129 | 306 | 5,238 / 5,312 | 52 | 0 | 431 |
| 23:45 | 100 % | 580 | 174 | 2,745 / 2,867 | 53 | 2 | 238 |
- Speeds (mean mph, limit in brackets): at 04:30 and 23:45 trunk 37 (51), primary 32 (43), estate roads 18 (28), roundabouts 17; at 08:00 trunk 16 (50), primary 16, estate roads 17; 17:30 trunk 15.
- Longest queues 08:00: 89 cars standing on Berkshire Way before Twin Bridges, 67 on Mill Lane, 62 on Great Hollands Road, 60 on the A322 before the Hanworth roundabout.
- On the right-hand side of a two-way road: 0 m at all nine times. Wheel tracks not over a road surface of the model: 1.0 to 1.2 % of the distance driven.
- Player with the stand-in (out/player_test_0800.txt; machine busy with three other helpers): 160 cars at Twin Bridges 3.9 to 4.3 ms a picture, 50 to 60 cars 0.7 to 1.1 ms. **The aim of 2 ms for 160 cars is NOT met**, and the stand-in's Transform costs nothing like Unreal's. Largest move of a body in one picture 75 cm, largest turn 10.7 degrees, no jumps over 1.2 m. Walker or his car 38 m ahead of a car doing 35 mph: it stops after 4.5 s, 3.3 to 3.6 m short; 11 cars queue behind; all drive on when he leaves.
- Parked cars standing in a lane that traffic uses: **5,228 of 22,325** (`out/parked_cars_in_a_lane.csv`; estate streets where the town parks cars on the carriageway). The moving cars drive through them: nothing swerves round a parked car.
- Pictures: `look/plan_*_0800.png` (Twin Bridges, Sports Centre, Hanworth/A322 roundabouts, 10 minutes into 08:00), `look/eye_*_0800.png` (ground and cars only), `look/driver_*.png`.

## Known wrong or weak (worst first)
1. **Cars inside each other.** The overlap pair-seconds above are real in the data: (a) queues at the peaks hold cars 2 to 3 m apart in one lane at some approaches (Great Hollands Road / Crowthorne Road at 08:00 has 27,000 of the 34,000); SUMO itself reports no car-to-car collision there, so the cause is not found (not the lane-length scaling: checked); (b) the timetable buses do not react and plough through standing queues: cars are not removed for it (20:20 test: 16 cars hit by a bus in 40 minutes); (c) cars waiting at the six signal crossings on the short pieces of the A322 inside the Hanworth roundabout.
2. **Peak flows are half the counted ones** (08:00 54 %, 17:30 47 %, 14:00 64 %), and the A322 crawls at 15 mph at the peaks: junction capacity without real signal plans. Off-peak and night match the counts.
3. **5,228 parked cars stand in lanes** the traffic drives (see above). Either leave those out of the town or keep traffic off those streets.
4. Cars appear and vanish in the middle of estate streets (home trips), at the box edge, where the simulation gave a car up (90 to 166 at the peaks), and all at once when the 20 minutes begin again.
5. 14:00 was simulated WITHOUT the buses as obstacles: with them libsumo crashed (segmentation fault, twice, right after bus687's first move). The other eight times have them.
6. Signals: see Assumed. Mini roundabouts are plain give-way junctions. No lorries, no motorcycles, no taxis waiting, nobody parks.
7. prepare() and import_parts() never ran anywhere. 160 bodies of 50,000 to 63,000 triangles each may be too much without Nanite.
8. The driver: 792 triangles, looked at from 3, 8 and 20 m in Blender (one round only, not four): reads as a pale head and shoulders behind the glass; skin may be too light in dull weather. Lamp glow = flat discs on the lamps (unlit material), not tried in Unreal. Wheels are left off beyond 300 m, drivers beyond 90 m.
9. Front wheels steer only by the bend of the path; brake lamps do not light; no indicators (not asked).


# SECOND ROUND (25 Dec, 21:52 to 22:25, asked by the coordinator; the files in out/traffic/ are from this round)
`import_parts()` and `prepare()` ran in the real editor (coordinator). Same file names; the vehicle files have one more array, `fl`.

## What was done
1. **Lanes bent round parked cars** (`t4_export.py net`, function bend_round_parked): the parked cars are the ground squares' `cars` entries (kind, x, y, z, yaw in radians; 22,325). For every lane that traffic used, each car nearer than 1.35 m to the lane's line (1.0 m = half a car with mirrors, ASSUMED, + 0.35 m of air) pushes the line sideways, to its right (away from the kerb, over the middle line if need be) or, if there is no room, to its left; raised-cosine ramps of 12 m beginning 2 m before and after the car, neighbours merge; the push fades to nothing over the last 5 m of each lane (so that lanes still join at junctions). Room = the carriageway's own width (laser fit) less 1.0 m. Heights and arc lengths are taken after the bend. **3,427 parked cars are bent round (2,773 lanes moved, most 4.4 m); 2,227 are on `out/parked_cars_to_take_out.csv`**: 1,007 no room on either side, 1,042 too near the end of a lane (a junction, or one of my 100 m cuts), 9 parked on both sides, 169 still inside another lane or a junction curve after the bends (found by the check, added). `look/plan_bent_lane.png`.
2. **Overlap filter** (`t5_filter.py`, between two runs of t4): every half second, outlines 0.15 m slimmer, cars against cars and against the timetable buses (all nine times, 14:00 too); vehicles taken out worst first. Left: no pair over 0.5 s and nobody in a bus at any time (pairs that touch at one half-second sample remain: 4 to 196 per time).
3. **Peaks:** CAP in t2_demand.py is now 0.032 of the day per hour: 08:00 40 %, 17:30 39 %, 14:00 53 % of the counted demand. The A322 runs at 46 to 47 mph on its pieces over 150 m (limit 50 to 70).
4. **Player:** a vehicle is not shown for the first time within 150 m in front of him (80 degrees each side of the control rotation) unless at the town's edge; a vehicle whose record ends in mid-town (flag 2 in `fl`) within 150 m in front of him stands where it is until he looks away or is further off. Rehearsal: 52 cars appeared in 2 minutes, 1 of them in front of him within 150 m; 6 vanished, none in front.
5. **Loop:** unchanged (all at once every 20 minutes); with point 4 the new cars then come in out of his sight, the old ones still vanish at once. Not easy to do better without a second copy of the data in memory.

## Results, second round (out/checks/summary.csv)
| time | demand | vehicles in file | taken out by the filter | pairs over 0.5 s | in a bus | flow simulated / counted | A322 mph |
|---|---|---|---|---|---|---|---|
| 04:30 | 100 % | 602 | 13 | 0 | 0 | 2,880 / 2,747 | 48 |
| 05:40 | 100 % | 1,455 | 49 | 0 | 0 | 6,765 / 6,989 | 48 |
| 08:00 | 40 % | 2,415 | 172 | 0 | 0 | 10,995 / 29,075 (38 %) | 46 |
| 14:00 | 53 % | 2,205 | 266 | 0 | 0 | 10,428 / 21,751 (48 %) | 47 |
| 17:30 | 39 % | 2,375 | 184 | 0 | 0 | 10,878 / 29,363 (37 %) | 46 |
| 20:20 | 100 % | 1,800 | 88 | 0 | 0 | 8,082 / 8,706 (93 %) | 47 |
| 21:35 | 100 % | 1,287 | 30 | 0 | 0 | 6,096 / 6,241 | 49 |
| 22:10 | 100 % | 1,106 | 23 | 0 | 0 | 5,238 / 5,312 | 49 |
| 23:45 | 100 % | 569 | 11 | 0 | 0 | 2,745 / 2,867 | 49 |
(The flows are counted in the simulation BEFORE the filter took vehicles out: what is shown is 2 to 11 % less.)
- Player, stand-in, machine shared with the coordinator's builds: 47 cars 1.2 ms, 78 cars 3.9 ms, 28 cars 1.2 ms a picture on average (95th percentile 8.5 to 10 ms: other processes). First round, quieter machine: 160 cars 3.9 to 4.3 ms. Aim of 2 ms for 160 not met.
- No jump over 1.2 m in 2 minutes; largest turn in one picture 32.6 degrees (first round 10.7: a bend's end near a junction, see weak 2).
- 'On the right-hand side' in the check table is now 14 to 58 km per time: lanes bent over the middle line round parked cars count there. Before the bends it was 0.

## Weak, second round (worst first)
1. Peaks carry 37 to 48 % of the counted flow, as asked: moving rather than standing.
2. A bend that ends at a junction is cut short over 5 m: a quick sideways flick there (seen in look/plan_bent_lane.png). Oncoming cars do not give way to a car that pulls out round parked cars: where they would have met, the filter took one of them out.
3. A car whose record ended in his sight stands in the lane; others drive through it (it is not made an obstacle, to keep it cheap).
4. 14:00 was simulated without buses as obstacles (libsumo crash); the filter took out the 196 cars that then met a bus.
5. `part` in the take-out list is SM_Car_<kind>: the colour variant is not known here; match by place (x_ue_cm, y_ue_cm).
6. The bent lanes were not checked against kerbs again one by one: room was taken from the carriageway width; wheel tracks off a road surface stay at 1.0 to 1.1 % of the distance driven.
7. Everything else as in the first list (signals, home trips' share, night shape from memory, driver pictures one round).
