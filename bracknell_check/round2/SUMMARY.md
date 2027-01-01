# What can go into the game (1 January 2027, after jobs 31 to 42)

Everything here is tested, but **nothing has ever run in Unreal.** `round4/install/install_r4.py` puts the scripts in, one step at a time in this order, and takes each one out again byte for byte; `round4/SUNDAY.md` says when, and what to look for. First the seven fixes of 29 December.

| step | what (job) | what it replaces or brings (`round4/install` knows every file) | what it needs in Unreal |
|---|---|---|---|
| 1 | cars drive smoothly, keep their distance, stop for buses (29, 31, 32) | `traffic/full/traffic_r4.py` for `traffic_r1.py`; the PC's own `traffic_net.bin`, made smooth | nothing |
| 2 | lights that change, twice as many cars at 8:00, 14:00 and 17:30 (30, 32) | `traffic/full/`: three recordings for the old ones; new `lights_*.bin`, `lights_r1.py` | `prepare()` once in the editor, save the map |
| 4, 5 | Q at a stop: what comes next (24); walking about in buses (22) | new `next_r1.py`, `aboard_bus_r3.py` with their data | a look at the jump, and at his feet on the stairs |
| 6, 7 | Tab in the car: where to?, in the west, too (23, 33, 36); it speaks in voice C (34) | new `nav_r3.py`, `choose_r1.py`, `route.bin` and others; `nav_voice_r1.py`, `voice_C.zip` | step 7: `prepare()` brings 1,366 short sounds in |
| 8 | buses say their number, where they go and the next stop (35) | new `bus_voice_r1.py`, `voice_bus.zip` | `prepare()`, 354 sounds |
| 9, 10, 11 | faster grass (12), eight street names (36), a hitch less (21) | `grass_fast.py` for `grass_r1.py`; the game's own lists; one line | a look |
| 3 | the seven other times of day as smooth as step 1 (29) | the PC's own `traffic_*.bin` | nothing; 30 min of computing |
| 12 | shop lamps by the real hours (27): dark from 18:45, so ask him first | new `open_r1.py`, `open_hours.json` | a look |
| shapes | the old 458 inside (41), `train458/` | the old FBX files, `NOTES_r2.md` | 20 min with today's importer |
| shapes | eight drivers who aren't dolls, and the player himself (42, made anew on 1 January), `people/r2/` | today's drivers | meshes at `steering.middle`, two-sided material; are the seats in the way? |
| shapes | car parks: the drum outside and inside (39), High Street (38), The Avenue (40), `carparks/` | the made-up house at the drum | the outsides opened, collision, glowing lamps |

**Ready, but nothing in the game asks for it yet:** three better-looking people from Microsoft's free library (`bench/people/rocketbox`), the eight and the player with a skeleton, walking and waiting (42), voices A and B (34), `bus_r2.py`, `walk_route_r2.py`, `place_facts_r2.json` (21), the weekend's timetables and the west's lines (25), `flows_r1.py` (26), `west/street_ages.csv` (28). **Overtaken, don't use:** `traffic_fast.py`, `traffic_r2.py`, `traffic_r3.py`, job 30's recordings, `nav_r2.py`, `aboard_bus_r1.py` and `_r2`, `walk_route_r1.py`, `bus_r1.py`, `place_facts.json`.

**Not good enough yet**
- Roads: 54 to 72 % of the counted cars, not 100; Twin Bridges is full at 59 %. One waits longer there, and queues are up to 400 m long. The seven other times of day are as empty as before, and their lights stand still.
- After an hour the cars begin again while the buses drive on; moving buses exist for Mondays only.
- The drum's heights are worked out, not measured: the Environment Agency's service never let me in. Microsoft's estimate for the block (13.2 m) agrees with them. Nobody found a picture of any car park's inside, so plans and ramps there are worked out from the outline, the heights and the number of bays.
- High Street car park: the ways in and out are where they were, but slope, barriers and bays are worked out. It has been shut since October 2023.
- Our own people's faces don't move, and nobody blinks: fine behind glass and in the street, not for talking to. The three from Microsoft's library do blink.
- The names in the voices: 41 that may be said wrongly stand in `nav/voice/`; he hasn't answered yet.
