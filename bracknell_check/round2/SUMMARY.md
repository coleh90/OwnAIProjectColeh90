# What can go into the game (1 January 2027, after jobs 31 to 51)

Everything here is tested, but **nothing has ever run in Unreal.** `round4/install/install_r4.py` puts the scripts in, one step at a time in this order, and takes each one out again byte for byte; `round4/SUNDAY.md` says when, and what to look for. First the seven fixes of 29 December. On 2 January a second look found three faults, in the installer and in steps 2, 8 and 13; all are mended (top of `HANDOVER.md`).

| step | what (job) | what it replaces or brings (`round4/install` knows every file) | what it needs in Unreal |
|---|---|---|---|
| 1 | cars drive smoothly, keep their distance, stop for buses (29, 31, 32) | `traffic/full/traffic_r4.py` for `traffic_r1.py`; the PC's own `traffic_net.bin`, made smooth | nothing |
| 2 | lights that change, twice as many cars at 8:00, 14:00 and 17:30 (30, 32) | `traffic/full/`: three recordings for the old ones; new `lights_*.bin`, `lights_r1.py` | `prepare()` once in the editor, save the map |
| 3 | the seven other times of day: as many cars as counted, and lights, too (46) | `traffic/full/`: seven recordings for the old ones, seven new `lights_*.bin` | nothing |
| 4, 5 | Q at a stop: what comes next (24); walking about in buses (22) | new `next_r1.py`, `aboard_bus_r3.py` with their data | a look at the jump, and at his feet on the stairs |
| 6, 7 | Tab in the car: where to?, in the west, too (23, 33, 36); it speaks in voice C (34) | new `nav_r3.py`, `choose_r1.py`, `route.bin` and others; `nav_voice_r1.py`, `voice_C.zip` | step 7: `prepare()` brings 1,366 short sounds in |
| 8 | buses say their number, where they go and the next stop (35) | new `bus_voice_r1.py`, `voice_bus.zip` | `prepare()`, 354 sounds |
| 9, 10, 11 | faster grass (12), eight street names (36), a hitch less (21) | `grass_fast.py` for `grass_r1.py`; the game's own lists; one line | a look |
| 12 | shops shut at their real times, and most of their lamps stay on all night (27), as the owner wants it | new `open_r1.py`, `open_hours.json` | a look |
| 13 | people on the pavements at four times of day (47): last of all, and only the two at the bus stop first | new `walkers_r1.py`, four `walkers_*.bin`, `bench/people` | figures, 68 hidden actors; for everybody a look over all their ways |
| shapes | car parks by the laser survey, all three with their outsides: the drum (43, 49), High Street (44, 48; shut and boarded up, as it really is), The Avenue (45, 50) | the made-up house and the slatted block; the whole old outsides of High Street and The Avenue | the ground lowered, collision from the triangles, glowing lamps, masks |
| shapes | Princess Square inside (51): the hall on two floors, both lanterns, the escalators, 51 shop fronts, in its true place by the laser; not for Sunday | nothing: there was none | openings in your outside and windows for the two lanterns, light that changes its colour with the hour |
| shapes | the old 458 inside (41); eleven drivers who aren't dolls, and the player himself (42 and after) | the old FBX files, `NOTES_r2.md`; today's drivers | 20 min with today's importer; meshes at `steering.middle`, two-sided material |

**Ready, but nothing in the game asks for it yet:** the player on foot, voices A and B (34), `bus_r2.py`, `walk_route_r2.py`, `place_facts_r2.json` (21), the weekend's timetables and the west's lines (25), `flows_r1.py` (26), `west/street_ages.csv` (28). **Overtaken, don't use:** `traffic_fast.py`, `traffic_r2.py`, `traffic_r3.py`, job 30's recordings, `nav_r2.py`, `aboard_bus_r1.py` and `_r2`, `walk_route_r1.py`, `bus_r1.py`, `place_facts.json`.

**Not good enough yet**
- Roads: 54 to 72 % of the counted cars at 8:00, 14:00 and 17:30, 75 % at 11:27, 94 to 99 % at the six quiet times. Twin Bridges is full at 59 %. One waits longer there, and queues are up to 400 m long.
- After an hour the cars and the people begin again while the buses drive on; moving buses exist for Mondays only.
- Car parks: outlines, floors, slopes and towers are measured, the outsides made after pictures. Stairs, lamps, signs, lines and most of the insides are made up, because nobody found a picture of them.
- Faces: nobody can talk, and the eight of `people/r2` don't blink either. Fine behind glass and in the street.
- The names in the voices: 41 that may be said wrongly stand in `nav/voice/`; he hasn't answered yet.
