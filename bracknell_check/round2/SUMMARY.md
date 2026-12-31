# What can go into the game (31 December 2026)

Nearly every test of these jobs was run again on 31 December and passed (`RERUN_2026-12-31.txt`), but **none of this has ever run in Unreal.** So one step at a time: put it in, start the game once, read the log, look, then the next. The lines to add stand in each folder's results file. The seven fixes of 29 December that wait on the game's PC go in before all this; two of them change the same files as step 1.

| | what | files under `bench/`, and what they replace | what it needs from somebody with Unreal |
|---|---|---|---|
| 1 | cars keep their distance and drive smoothly (job 29) | `traffic/odd/traffic_r2.py` as `traffic_r1.py`, `traffic_net_r2.bin` as `traffic_net.bin` | the PC has changed both files itself: `MERGE.md` says how to get both changes. No editor work. The seven other hours: `mend.py` |
| 2 | lights that change, and cars that stop at them (30) | `traffic/lights/`: three recordings for the old ones; new beside them `lights_*.bin`, `stops.json`, `heads.json`; new `lights_r1.py` | step 1, or cars still pass at red. `prepare()` once in the editor, never while playing, then save the map: untried there; `unprepare()` undoes it |
| 3 | Q at a stop or platform: what comes next, and no waiting (24) | `next/next_r1.py`, `next_times.json`: new | does the picture stand still for a moment in the jump? |
| 4 | walking about in all ten kinds of bus (22) | `aboard/aboard_bus_r3.py`, `bus_rooms.json`: new | do his feet stand right in the back and on the stairs? |
| 5 | Tab in the car: where to? The sat-nav guides (23) | `nav/choose_r1.py`, `car_stops.json`, `nav_r3.py` in front of `nav_r1.py`, and the files `RESULTS_23.md` lists | nothing; it is silent until somebody records the 1,231 pieces of its voice |
| 6 | grass for a quarter to a third less time (12) | `grass/grass_fast.py` as `grass_r1.py` | a look; if `grass_r1.py` has changed since 29 December, the same change |
| 7 | shop lamps by the real opening times (27) | `open/open_r1.py`, `open_hours.json`: new | its one line has never run. It makes the town centre dark from 18:45: a matter of taste, so ask first |

Beside any of them, once everything is loaded: `gc.collect(); gc.freeze()` in `walk_r7.py`. It takes away a picture of 13 ms now and then.
**Ready, but nothing in the game asks for it yet:** `bus_r2.py`, `walk_route_r2.py`, `place_facts_r2.json` (21), the timetables of Saturday and Sunday and the west's bus lines (25), `flows_r1.py` (26). For whoever builds the houses: `west/street_ages.csv` (28), the age of 1,393 streets, 432 of them from homes really sold as new. **Overtaken, don't use:** `traffic_fast.py`, `nav_r2.py`, `aboard_bus_r1.py` and `_r2`, `walk_route_r1.py`, `bus_r1.py`, `place_facts.json`.

**Not good enough yet**
- By day the roads are too empty: about 30 % of the real cars at the peaks, 47 % at two o'clock. It takes new recordings, made after `flow_hours.json`, and nobody knows yet how many cars the junctions can pass.
- After an hour the cars begin again while the buses drive on: from then on the lights don't wait for buses. At Twin Bridges the lanes are too close, so cars still touch 30 to 75 times an hour.
- The sat-nav's roads end at E 484,900: Jennett's Park, Amen Corner and Binfield are missing. At weekends the moving buses are still Monday's.
- How old the streets are (28): for 533 older streets only "before 1995" is known, not the decade; Forest Park's "late 1980s" rests on Wikipedia. No paper gave the colours of walls and windows street by street.
- A trap: two different files are called `stops.json` and two `heads.json`. Those of `traffic/lights/` belong beside the recordings, those of `buses/` must not land there.
