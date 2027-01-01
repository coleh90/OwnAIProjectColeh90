# Job 21: a second opinion on the first round

**In short:** of the nine modules only `grass_fast.py` can go into the game as it is. Six had faults that a player would meet; each has a mended copy with the next number, and those can go in, on the conditions in the last column. The bus insides have to wait for their true sizes (job 22).

What each module promises and how I meant to break it was written down before I read its results: `PROMISES.md`. The tests are my own (`t_*.py`) and don't use the old ones.

| module | how it was attacked | runs | faults found | mended | fit for the game |
|---|---|---|---|---|---|
| `bench/nav/nav_r2.py` (job 19) | 23 attacks on its calls; a driver who misses turns, turns round and drives back; pictures of 5 to 250 ms; three hours at the wheel | 210 + 70 drives, 552 roundabouts | 9 of the 23 attacks went through. Whoever turns round on the way never gets a new way: 39 of 210 drives and all 70 that did it on purpose never arrive. The arrow at a roundabout points to the wrong side at 72 of 552. No "you have arrived" when one is already there, "Finding the way…" for ever when there is none. A failing voice ends the guiding | `nav_r3.py`: 23 of 23 attacks, 280 of 280 drives, 0 of 552 arrows wrong | r2: no. **r3: yes**, see "What nav_r3 needs" |
| `bench/aboard/aboard_bus_r1.py` (job 10) | random keys in all ten kinds of bus, bends, braking, doors closing on him, the bus vanishing or changing kind with him in it | 4,000 scenes | 988 scenes with a fault: stands in a seat 481, put on another seat 449, jumps 19, stuck 14, in the closed door while it drives 13, falls off the stairs 12. Never: exceptions, out of a moving bus, left behind in a vanished one | `aboard_bus_r2.py`: 0 of 4,000 | r1: no. **r2: not yet**, its sizes are assumed (job 22) |
| `bench/satnav/walk_route_r1.py` (job 6) | 600 walks laid on the raw map: what is crossed, on which side, along what | 600 + 800 walks | 63 of 600 walks lead along one-way carriageways of the A329 and other primary roads, 19 round a big roundabout. 3.1 km across private ground. A main road crossed 53 times (at 21 spots) with an underpass within 150 m. Five trips "without steps" find no way at all | `walk_route_r2.py`: carriageways 4.1 km -> 0.5 km, roundabouts none, private ground 0.6 km, 18 crossings at 3 spots, a way for every trip | r1: no. **r2: yes** (nothing in the game asks for it yet; `bus_r2` needs it) |
| `bench/buses/bus_r1.py` (job 7) | every stop at 3,710 times, round midnight and after the last bus among them; trips against a search that tries every bus; five trips by hand from the csv | 3,710 questions, 300 trips | Nothing after the last bus (665 times) and too few buses at the end of the day (479). After midnight the last 703, on its way until 00:40, doesn't exist for it (42). Nobody can get off at the end of 82 of the 486 journeys, so 5 of 300 trips arrive up to 16 minutes later than need be. 13 of 61 walks go up to 11 minutes past a stop of the very same bus | `bus_r2.py`: none of these left, all 188 stops have a place | r1: no. **r2: yes**; `load()` while the game loads, `trip_steps()` in the game (1.2 ms a picture at most) |
| `bench/satnav/place_facts.json` (job 8) | 20 places at random from the raw data, then all 249 | 249 places | Of the 20, one walk is a minute short. Of all 249: another street than anybody would name, or none (38: The Ring for the High Street, Western Road for the BP on Wokingham Road); the nearest stop is one where no bus ever stops (11); the walk leaves out the last metres, up to 5 minutes (11) | `place_facts_r2.json`: 2 without a street, the others 0 | r1: no. **r2: yes** |
| `SCRIPTS.md` (job 15) | 10 lines at random against the code, and the ten risky places | 10 + 10 lines | 6 lines hold, 3 partly, 1 is wrong: "reads" means "names a file". The ten risky places are all where it says | `SCRIPTS_files.md`: the 63 files that are only written, the 71 read and written | for people only: **yes**, with that list beside it |
| `west/ANSWERS.csv`, rows 13 to 24 (job 20) | every source opened | 12 sources | holds 6, partly 5, doesn't hold 1 (row 17: the link leads elsewhere now, the facts are right). Two real mistakes: Jennett's Park does not stand on the RAF Staff College (that is The Parks); Musica opened in November 2025, not in 2026 | marks and better sources in `west_sources.csv`; new answers in job 28 | not for the game; **use rows 14, 16, 18, 23, 24 only with the marks** |
| `bench/grass/grass_fast.py` (job 12) | both scripts side by side: new places, jumps, corners of four squares, up and down, long pictures, a square without pictures, a second game, other sets of rings | 600 places, 219,000 pictures, 3.4 million calls | none: the same calls in the same order | not needed | **yes**, in the place of `grass_r1.py` |
| `bench/satnav/voice_r1.py` (job 5) | 400 trips, 100 sentences read at random | 6,242 sentences | About 20 in 100 nobody would say: "carry straight on onto" (131), "turn round when you can onto" the road he is on (126), "the first exit onto Twin Bridges Roundabout" (92). 169 distances over 25 % wrong ("in a quarter of a mile" at 550 m). One picture in 100 with a search takes 13 ms | `voice_r2.py`, `sentences_r2.json`: 0, 0, 0, 28 distances; 99 pictures in 100 under 0.7 ms | r1: no. **r2: yes**, once its 1,231 pieces are recorded |

## What nav_r3 needs
- `drive_fixed.NAV = nav_r3` instead of nav_r1. Beside it: `nav_r1.py`, `satnav.bin`, `route_r1.py`, `route.bin`, `voice_r1.py`, `voice_r2.py`, `roads.json.gz`; for `nav_r3.speak` the recorded pieces of `sentences_r2.json`.
- `nav_r3.warm()` once while the game loads (0.15 s), otherwise the first destination costs one long picture.
- Somebody who tells it where to go: job 23. Until then it is nav_r1 line by line.
- `drive_r1` calls the sat-nav only from the driver's seat (V). From behind the car, guiding and voice pause.
- `roads.json.gz` ends at about E 484,900: Jennett's Park, Amen Corner and John Nike Way have hardly any roads in it. 25 places lie more than 100 m from where the roads end (Coppid Beech Hotel 559 m).

## For the game as a whole
Python's own tidying-up walks through everything that was loaded: **one picture of 13 ms now and then**. Remedy, once after everything is loaded, in `walk_r7`: `import gc; gc.collect(); gc.freeze()`. With it the longest picture of `bus_r2.trip_steps` in 200 trips fell from 13.5 to 2.3 ms.

## The three stops without a place
Found in NaPTAN (Department for Transport, Open Government Licence), which has two of them as "inactive" since November 2023; the timetable still names them.

| stop | east, north | NaPTAN | bus |
|---|---|---|---|
| Bracknell Fowlers Lane (NW-bound) | 486559, 169696 | 0380F559G696 | 157 |
| Bracknell Fowlers Lane (SE-bound) | 486593, 169678 | 0380F593G678 | 158 |
| Forest Park Mendip Road | 488517, 167755 | 0380H517I755 | X94 westwards |

## Five trips by hand
From the rows of the csv, with the walks of `walk_route_r2`. `bus_r2` gives the same five.

| trip | what the csv gives | bus_r1 |
|---|---|---|
| Crown Wood shops -> bus station, 08:00 | 172 from Crownwood Shops, no walk, 08:17, there 08:28 | the same bus, but 12 minutes on foot to Birch Hill first |
| Bus station -> The Look Out, 11:00 | 171 at 11:15, one bus, there 11:32 (with a change one minute earlier) | with the change, 11:31 |
| Garth Hill College -> Crown Wood shops, 15:20 | 171 at 15:50, there 16:00 | the same |
| Bus station -> Tesco, Martins Heron, 00:20 | on foot, 33 minutes; the 703 that leaves North Ascot at 00:32 comes the other way | on foot |
| Padel courts -> The Old Manor, 09:28 | 4 at 09:36, off at the bus station 09:42, there 09:51 | 171 at 09:48, there 09:58: can't get off the 4 where it ends |

There is no stop served once a day; the rarest have two buses. Asked a second before, at and a second after the first and the last bus.

## Where a walker still crosses a main road beside an underpass
In 600 walks the liking for underpasses saves 173 of 708 crossings of trunk, primary and secondary roads with r1 (319 of 2,420 with the tertiary ones), and makes a walk 13 m longer. With r2 it is 150 of 606, and far fewer walks go along those roads at all.

Left with r2, 18 times at three spots:
- Church Road by The Old Manor, E 487345 N 169346 and E 487357 N 169366 (14 times). The map joins the pub to that road only.
- New Forest Ride, E 488890 N 168458 (4 times): through the underpass it would be 400 m further.

## SCRIPTS.md, the ten lines
Holds: 225, 239, 623, 1131, 1369, 1579. Partly: 127 (`crownwood_r1` changes nothing in Unreal itself, but the hour of buses, trains and cars), 646 (`buses_c3.txt` is its log), 1108 (`w9_mend` loads two paints, not one). Wrong: 1129 (`w9_near` writes `near_*.json`, it doesn't read it).

## Run it again
In `round2/`; the numbers above are from these runs of 29 December.

```
python3 t_nav.py nav_r3 calls                nav_r2: 14 of 23 attacks held             nav_r3: 23 of 23 attacks held
python3 t_nav.py nav_r3 drives 210           nav_r2:   arrived 171 of 210              nav_r3:   arrived 210 of 210
python3 t_nav.py nav_r3 back 70              nav_r2:   arrived 0 of 70                 nav_r3:   arrived 70 of 70
python3 t_nav.py nav_r3 arrows 200           nav_r2: 72 of 552 point to the other side nav_r3: 0 of 552 point to the other side
python3 t_nav.py nav_r3 hours 3              3.0 hours without a stop: 31 destinations, 31 ways, 0 stuck, 592 sentences, 0 warnings; memory 69 -> 69 MB
python3 t_voice.py voice_r2 400              6261 sentences; never said 0, said under 4 s before the turn 7; four turns or more in one sentence 3; over 12 seconds long 6
python3 t_bus.py aboard_bus_r2 4000          aboard_bus_r2: 4000 scenes, 0 with a fault, 362 s
python3 t_walk.py walk_route_r2 600          level crossings: trunk 1, primary 139, secondary 316, tertiary 1516; under or over 1463; whole way 3.1 ms, longest slice 0.85 ms
python3 t_buses.py bus_r2 400                next_buses 3710 questions, 0 wrong; 400 trips, 0 not what a person would choose; in slices 0.53 ms, at most 1.17
python3 t_facts.py ../bench/satnav/place_facts_r2.json 249      street 4, by car 1, no way by car 2 (the mansion at Easthampstead Park and the ride in the forest have no street within 300 m, no car gets to the sawmill)
python3 t_grass.py 400 6                     scenes with a difference: 0; the same calls in another order: 0; grass_r1 0.0936 ms, grass_fast 0.0714 ms
```

The grass saves 24 to 33 % in my scenes, which jump about more than a player does; job 12's own bench says 33 to 77 %. What it remembers grows to 1.7 MB in an hour and then stays.

FINISHED: job 21
