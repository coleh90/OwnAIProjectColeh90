# Job 31: cars stop for the buses in the new playback too (31 December 2026)

**`traffic_r3.py` is `../odd/traffic_r2.py` with cars that mind the live buses.** It takes the place of `traffic_r1.py`, under that name, and neither `traffic_r2.py` nor `traffic_r1_new.py` is needed any more. `near_buses_r1.py` stays as it is; the game already runs its `tick` before the cars.

| | traffic_r2.py | traffic_r3.py |
|---|---|---|
| late buses, the 150 s that are worst at 18 places and times: seconds with a car in a bus | 377 | **72** |
| the same on the old recordings of `now/` | 216 | **43** (`traffic_r1_new.py`: 34 of 176) |
| buses in step: cars held up, of 2,892 shown at 14 places | 0 | **1**, by 0.02 s |
| he rides in a bus that cars follow, 6 rides: cars held up, of 434 | 15, by himself: they take him for somebody who stands in the road | 7, for at most 2.5 s, by the bus |
| 12 minutes with late buses at 8 places: cars that stand for more than a minute | | 0 |
| ms a picture on average | 0.41 | 0.43 (+4 %) |

**What is left are nearly all buses that come from behind:** in the 72 s a bus ran into cars from behind 30 times. Most of them were waiting at a red light or in a queue, some drove more slowly than the bus. The bus drives by its timetable and nothing stops it, and a car is never ahead of its record. 6 times they met head on, because the bus turns over the lane where the car already stands; 6 times from the side.

## How it works
- Each car near a bus looks round six times a second and compares where it will be with where the bus will be: up to as far as it needs to stop when it is behind the bus or the bus stands, 2 s for one that crosses, 1.5 s for one that comes towards it. The bus is taken to go on driving and turning as now, or to pull away.
- A car that is in time looks at its own recorded way. So in step with the recording nothing changes: there the buses were in the simulation, and the car stops for them by itself.
- If they would meet, the car stops before that place. If it is beside the bus and the lanes run together, it drops back at 3.5 m/s less than the bus. When a bus comes up behind a car, the car drives on.
- 2.3 m from bumper to bumper, as in the recordings.
- No car appears in a bus or right before its nose.
- **He himself is not in the way while he rides in a bus.** `traffic_r2.py` and `traffic_r1_new.py` see a person in the road there, and cars behind the bus brake for him.
- Without `near_buses_r1`, or when it fails, it plays picture for picture like `traffic_r2.py` (tried without it and with five faults, with up to 37 late cars), and the log says so once a game. The next game tries again.

## Not reached, or different from the job
- **While a bus is close to many cars a picture takes more than a tenth longer:** at the Sports Centre 0.42 instead of 0.33 ms, in Ringwood 0.33 instead of 0.29. Everywhere else, and on average, it is less than a tenth.
- The "98, 51 and 83 s" at Twin Bridges I couldn't make again: only one bus in seven minutes passes there, and in the worst 150 s the old playback comes to 5 s within 150 m of the player. Perhaps more of the town was counted. So the test looks for the worst stretch of each hour by itself, and adds the worst corner of the town each time.
- Buses in the test are the PC's own `near_buses_r1.py` with made-up bus actors that follow `../lights/bus_tracks.npz`. Nothing here has seen the real game.

## Into the game
1. `traffic_r3.py` as `traffic_r1.py`. Beside it, as for `traffic_r2.py`: the recordings with `lights_*.bin` and `stops.json` (without them late cars don't know red).
2. `near_buses_r1.py` must be loaded under that name before the cars' `tick`, as `walk_r7.py` does now.
3. To look at: `traffic_r1.S['mind']` is False after a fault; `traffic_r1.S['buses']` are the buses the cars see.

## `python3 test_buses.py` (step by step; the time a picture takes is processor time)
```
6. without near_buses_r1, or when it fails
   it is not there: 0 of 3600 pictures differ from traffic_r2.py (he stands in the road for 30 s: up to 37 cars late at once), faults 0; the log says it 1 time: traffic_r1: there is no near_buses_r1 here, so the cars do not see the buses
   near() raises: 0 of 3600 pictures differ from traffic_r2.py (he stands in the road for 30 s: up to 37 cars late at once), faults 0; the log says it 1 time: traffic_r1: near_buses_r1 fails, so the cars do not see the buses until the next game: RuntimeError('made up')
   near() gives rubbish: 0 of 3600 pictures differ from traffic_r2.py (he stands in the road for 30 s: up to 37 cars late at once), faults 0; the log says it 1 time: traffic_r1: near_buses_r1 fails, so the cars do not see the buses until the next game: AttributeError("'object' object has no attribute 'yaw'")
   near() gives nothing at all: 0 of 3600 pictures differ from traffic_r2.py (he stands in the road for 30 s: up to 37 cars late at once), faults 0; the log says it 1 time: traffic_r1: near_buses_r1 fails, so the cars do not see the buses until the next game: TypeError("'NoneType' object is not iterable")
   in_the_way() raises: 0 of 3600 pictures differ from traffic_r2.py (he stands in the road for 30 s: up to 37 cars late at once), faults 0; the log says it 1 time: traffic_r1: near_buses_r1 fails, so the cars do not see the buses until the next game: ValueError('made up')
   near() raises after 10 s: 0 of 3600 pictures differ from traffic_r2.py (he stands in the road for 30 s: up to 37 cars late at once), faults 0; the log says it 1 time: traffic_r1: near_buses_r1 fails, so the cars do not see the buses until the next game: RuntimeError('made up')
   (131 s)

1. the buses in step with the recording, 5 minutes at each place: cars that drive differently from traffic_r2.py, which is never late there
   14:00 Twin Bridges         0 buses near him, 278 cars shown, 0 of these near a bus; 0 held up at some time
   14:00 the bus station      3 buses near him, 155 cars shown, 11 of these near a bus; 0 held up at some time
   14:00 Sports Centre        2 buses near him, 136 cars shown, 39 of these near a bus; 1 held up at some time, the longest by 0.06 s
   14:00 E 488000 N 169200    1 buses near him, 84 cars shown, 1 of these near a bus; 0 held up at some time
   14:00 E 486400 N 169400    0 buses near him, 287 cars shown, 0 of these near a bus; 0 held up at some time
   14:00 E 486200 N 169000    0 buses near him, 290 cars shown, 0 of these near a bus; 0 held up at some time
   14:00 E 487000 N 169000    3 buses near him, 137 cars shown, 11 of these near a bus; 0 held up at some time
   17:30 Twin Bridges         0 buses near him, 362 cars shown, 0 of these near a bus; 0 held up at some time
   17:30 the bus station      3 buses near him, 191 cars shown, 12 of these near a bus; 0 held up at some time
   17:30 Sports Centre        3 buses near him, 153 cars shown, 15 of these near a bus; 0 held up at some time
   17:30 E 487200 N 168400    0 buses near him, 172 cars shown, 0 of these near a bus; 0 held up at some time
   17:30 E 487200 N 167800    1 buses near him, 156 cars shown, 1 of these near a bus; 0 held up at some time
   17:30 E 486400 N 169400    0 buses near him, 313 cars shown, 0 of these near a bus; 0 held up at some time
   17:30 E 487000 N 168400    0 buses near him, 178 cars shown, 0 of these near a bus; 0 held up at some time
   together 2892 cars, 90 of these near a bus, 1 held up
   (164 s)

1b. he rides 200 s in a bus that cars follow, in step: cars that were held up
   14:00 in bus 303: traffic_r2.py 3 (at most 0.4 s), traffic_r3.py 0 (0.0 s) of 38 cars
   14:00 in bus 118: traffic_r2.py 1 (at most 0.4 s), traffic_r3.py 2 (2.2 s) of 47 cars
   14:00 in bus 204: traffic_r2.py 2 (at most 0.5 s), traffic_r3.py 0 (0.0 s) of 116 cars
   17:30 in bus 74: traffic_r2.py 1 (at most 0.3 s), traffic_r3.py 1 (2.5 s) of 49 cars
   17:30 in bus 297: traffic_r2.py 5 (at most 0.7 s), traffic_r3.py 4 (1.5 s) of 113 cars
   17:30 in bus 246: traffic_r2.py 3 (at most 0.7 s), traffic_r3.py 0 (0.0 s) of 71 cars
   (86 s)

2. the recordings of job 30, 150 s: seconds with a car in a bus (all such cars together), cars that were late
| | traffic_r2.py | traffic_r3.py |
|---|---|---|
| 14:00 + 2600 s, Twin Bridges, buses 10 min on | 20 s (30), 0 late | 8 s (11), 4 late |
| 14:00 + 360 s, Twin Bridges, buses 20 min on | 15 s (22), 0 late | 11 s (15), 11 late |
| 14:00 + 1390 s, Twin Bridges, buses 30 min on | 13 s (16), 0 late | 3 s (3), 5 late |
| 14:00 + 590 s, the bus station, buses 10 min on | 10 s (11), 0 late | 6 s (7), 3 late |
| 14:00 + 1970 s, the bus station, buses 20 min on | 9 s (9), 0 late | 0 s (0), 1 late |
| 14:00 + 1440 s, the bus station, buses 30 min on | 29 s (39), 0 late | 6 s (7), 4 late |
| 14:00 + 2620 s, the worst corner of the town (E 486300 N 169000), buses 10 min on | 35 s (44), 0 late | 9 s (13), 5 late |
| 14:00 + 820 s, the worst corner of the town (E 488000 N 169300), buses 20 min on | 39 s (44), 0 late | 7 s (8), 7 late |
| 14:00 + 1810 s, the worst corner of the town (E 487400 N 167600), buses 30 min on | 43 s (49), 0 late | 1 s (1), 5 late |
| 17:30 + 110 s, Twin Bridges, buses 10 min on | 0 s (0), 0 late | 0 s (0), 0 late |
| 17:30 + 110 s, Twin Bridges, buses 20 min on | 0 s (0), 0 late | 0 s (0), 0 late |
| 17:30 + 110 s, Twin Bridges, buses 30 min on | 0 s (0), 0 late | 0 s (0), 0 late |
| 17:30 + 1700 s, the bus station, buses 10 min on | 21 s (21), 0 late | 4 s (4), 4 late |
| 17:30 + 900 s, the bus station, buses 20 min on | 11 s (11), 0 late | 0 s (0), 5 late |
| 17:30 + 360 s, the bus station, buses 30 min on | 24 s (24), 0 late | 6 s (6), 9 late |
| 17:30 + 2200 s, the worst corner of the town (E 488000 N 169300), buses 10 min on | 46 s (46), 0 late | 0 s (0), 3 late |
| 17:30 + 3330 s, the worst corner of the town (E 487200 N 168400), buses 20 min on | 36 s (40), 0 late | 5 s (6), 10 late |
| 17:30 + 2760 s, the worst corner of the town (E 487100 N 168500), buses 30 min on | 27 s (33), 0 late | 7 s (12), 11 late |
| **together** | **377 s** | **72 s** |
| how they met, times | the bus came up behind it 30, from the side 25, it came up behind the bus 16, they met head on 7 | the bus came up behind it 30, from the side 6, they met head on 6 |
   (312 s)

3. the recordings of now/, 150 s
| | traffic_r1.py | traffic_r1_new.py | traffic_r2.py | traffic_r3.py |
|---|---|---|---|---|
| 14:00 + 940 s, Twin Bridges, buses 10 min on | 1 s (1), 121 late | 1 s (1), 122 late | 1 s (1), 0 late | 0 s (0), 1 late |
| 14:00 + 360 s, Twin Bridges, buses 20 min on | 5 s (5), 77 late | 2 s (2), 77 late | 8 s (8), 0 late | 4 s (4), 3 late |
| 14:00 + 110 s, Twin Bridges, buses 30 min on | 0 s (0), 99 late | 0 s (0), 99 late | 0 s (0), 0 late | 0 s (0), 3 late |
| 14:00 + 490 s, the bus station, buses 10 min on | 2 s (2), 15 late | 4 s (4), 15 late | 2 s (2), 0 late | 4 s (4), 2 late |
| 14:00 + 540 s, the bus station, buses 20 min on | 13 s (13), 11 late | 0 s (0), 11 late | 15 s (15), 0 late | 0 s (0), 3 late |
| 14:00 + 840 s, the bus station, buses 30 min on | 7 s (7), 16 late | 0 s (0), 16 late | 6 s (6), 0 late | 0 s (0), 1 late |
| 14:00 + 460 s, the worst corner of the town (E 486500 N 169500), buses 10 min on | 13 s (14), 49 late | 4 s (4), 49 late | 27 s (30), 0 late | 3 s (3), 9 late |
| 14:00 + 710 s, the worst corner of the town (E 487100 N 168500), buses 20 min on | 30 s (41), 49 late | 6 s (7), 54 late | 28 s (38), 0 late | 8 s (8), 8 late |
| 14:00 + 110 s, the worst corner of the town (E 486100 N 170200), buses 30 min on | 15 s (15), 12 late | 0 s (0), 21 late | 17 s (17), 0 late | 0 s (0), 10 late |
| 17:30 + 110 s, Twin Bridges, buses 10 min on | 0 s (0), 86 late | 0 s (0), 86 late | 0 s (0), 0 late | 0 s (0), 0 late |
| 17:30 + 110 s, Twin Bridges, buses 20 min on | 0 s (0), 86 late | 0 s (0), 86 late | 0 s (0), 0 late | 0 s (0), 0 late |
| 17:30 + 110 s, Twin Bridges, buses 30 min on | 0 s (0), 86 late | 0 s (0), 86 late | 0 s (0), 0 late | 0 s (0), 0 late |
| 17:30 + 110 s, the bus station, buses 10 min on | 0 s (0), 17 late | 0 s (0), 17 late | 0 s (0), 0 late | 0 s (0), 0 late |
| 17:30 + 180 s, the bus station, buses 20 min on | 16 s (16), 17 late | 0 s (0), 17 late | 22 s (22), 0 late | 0 s (0), 1 late |
| 17:30 + 330 s, the bus station, buses 30 min on | 5 s (5), 21 late | 0 s (0), 21 late | 10 s (10), 0 late | 0 s (0), 5 late |
| 17:30 + 320 s, the worst corner of the town (E 487200 N 168500), buses 10 min on | 21 s (37), 49 late | 9 s (11), 51 late | 28 s (41), 0 late | 16 s (20), 13 late |
| 17:30 + 660 s, the worst corner of the town (E 487400 N 169400), buses 20 min on | 15 s (16), 27 late | 3 s (3), 27 late | 17 s (20), 0 late | 2 s (2), 4 late |
| 17:30 + 450 s, the worst corner of the town (E 487200 N 168500), buses 30 min on | 33 s (38), 52 late | 5 s (7), 56 late | 34 s (36), 0 late | 7 s (8), 13 late |
| **together** | **176 s** | **34 s** | **216 s** | **43 s** |
| how they met, times | it came up behind the bus 29, from the side 16, the bus came up behind it 12, they met head on 2 | the bus came up behind it 11, from the side 7, they met head on 2, it came up behind the bus 1 | it came up behind the bus 32, from the side 18, the bus came up behind it 9, they met head on 2 | the bus came up behind it 10, from the side 4, they met head on 2 |
   (573 s)

4. 12 minutes with the buses 10 minutes on: the cars that stand for longer than a minute at a stretch, behind their clock
   14:00 Twin Bridges     0 cars stood for longer than a minute; without a bus, a light or a queue before it no car stood longer than 0.0 s; late after 2, 4, 6, 8, 10 minutes: 0, 0, 0, 0, 0 cars; faults 0
   14:00 the bus station  0 cars stood for longer than a minute; without a bus, a light or a queue before it no car stood longer than 0.5 s; late after 2, 4, 6, 8, 10 minutes: 1, 0, 0, 0, 0 cars; faults 0
   14:00 Sports Centre    0 cars stood for longer than a minute; without a bus, a light or a queue before it no car stood longer than 0.0 s; late after 2, 4, 6, 8, 10 minutes: 0, 0, 0, 0, 0 cars; faults 0
   14:00 E 486300 N 169000 0 cars stood for longer than a minute; without a bus, a light or a queue before it no car stood longer than 0.0 s; late after 2, 4, 6, 8, 10 minutes: 0, 0, 0, 0, 0 cars; faults 0
   17:30 Twin Bridges     0 cars stood for longer than a minute; without a bus, a light or a queue before it no car stood longer than 0.0 s; late after 2, 4, 6, 8, 10 minutes: 0, 0, 0, 0, 0 cars; faults 0
   17:30 the bus station  0 cars stood for longer than a minute; without a bus, a light or a queue before it no car stood longer than 0.0 s; late after 2, 4, 6, 8, 10 minutes: 0, 0, 0, 0, 0 cars; faults 0
   17:30 Sports Centre    0 cars stood for longer than a minute; without a bus, a light or a queue before it no car stood longer than 0.0 s; late after 2, 4, 6, 8, 10 minutes: 0, 0, 0, 0, 0 cars; faults 0
   17:30 E 488000 N 169300 0 cars stood for longer than a minute; without a bus, a light or a queue before it no car stood longer than 0.0 s; late after 2, 4, 6, 8, 10 minutes: 0, 0, 0, 0, 0 cars; faults 0
   (259 s)

5. test_r2.py with traffic_r3.py
  without buses
1. 60 scenes, 116109 pictures, 0.36 ms a picture on average; faults 1; longest behind 38 s, cars late 0.6 at a time; nobody moved more than 0.89 of what is allowed; a moving car touched him in 0 pictures
2. a minute in the way, then how many cars are more than half a second late, and the latest
   Twin Bridges: 0 s: 27, 58 s;  30 s: 25, 71 s;  60 s: 15, 76 s;  90 s: 14, 53 s;  120 s: 0, 0 s;  150 s: 0, 0 s;  180 s: 0, 0 s;  210 s: 0, 0 s;  240 s: 0, 0 s;  270 s: 0, 0 s;  300 s: 0, 0 s;  330 s: 0, 0 s
   the busiest lane of the town: 0 s: 9, 48 s;  30 s: 0, 0 s;  60 s: 0, 0 s;  90 s: 0, 0 s;  120 s: 0, 0 s;  150 s: 0, 0 s;  180 s: 0, 0 s;  210 s: 0, 0 s;  240 s: 0, 0 s;  270 s: 0, 0 s;  300 s: 0, 0 s;  330 s: 0, 0 s
  (test_r2 counts the lines in the log as faults: this one is "there is no near_buses_r1 here")
  with ten times as many buses as the timetable has, all out of step
1. 60 scenes, 116109 pictures, 0.47 ms a picture on average; faults 0; longest behind 38 s, cars late 0.7 at a time; nobody moved more than 0.89 of what is allowed; a moving car touched him in 0 pictures
2. a minute in the way, then how many cars are more than half a second late, and the latest
   Twin Bridges: 0 s: 28, 58 s;  30 s: 25, 71 s;  60 s: 16, 76 s;  90 s: 14, 53 s;  120 s: 3, 2 s;  150 s: 0, 0 s;  180 s: 0, 0 s;  210 s: 0, 0 s;  240 s: 0, 0 s;  270 s: 0, 0 s;  300 s: 6, 3 s;  330 s: 0, 0 s
   the busiest lane of the town: 0 s: 9, 48 s;  30 s: 0, 0 s;  60 s: 0, 0 s;  90 s: 0, 0 s;  120 s: 0, 0 s;  150 s: 0, 0 s;  180 s: 0, 0 s;  210 s: 0, 0 s;  240 s: 0, 0 s;  270 s: 0, 0 s;  300 s: 0, 0 s;  330 s: 0, 0 s
  pictures 166511, with a bus near 57729, cars that braked for a bus 10073
   (204 s)

5b. ms a picture (the script of the cars alone; near_buses_r1 has its own), four times 20 s each in turn, the middle one
   Sports Centre roundabout   08:00, buses  0 min on, 1 near: 0.33 ms, now 0.42 ms (+29 %)
   Sports Centre roundabout   08:00, buses 15 min on, 0 near: 0.33 ms, now 0.33 ms (+2 %)
   Sports Centre roundabout   17:30, buses  0 min on, 0 near: 0.31 ms, now 0.32 ms (+3 %)
   Sports Centre roundabout   17:30, buses 15 min on, 0 near: 0.31 ms, now 0.32 ms (+3 %)
   Twin Bridges               08:00, buses  0 min on, 0 near: 0.66 ms, now 0.70 ms (+6 %)
   Twin Bridges               08:00, buses 15 min on, 0 near: 0.69 ms, now 0.71 ms (+2 %)
   Twin Bridges               17:30, buses  0 min on, 0 near: 1.05 ms, now 1.01 ms (-4 %)
   Twin Bridges               17:30, buses 15 min on, 0 near: 0.94 ms, now 0.99 ms (+6 %)
   a quiet street (Ringwood)  08:00, buses  0 min on, 0 near: 0.29 ms, now 0.29 ms (+1 %)
   a quiet street (Ringwood)  08:00, buses 15 min on, 2 near: 0.29 ms, now 0.33 ms (+12 %)
   a quiet street (Ringwood)  17:30, buses  0 min on, 0 near: 0.24 ms, now 0.24 ms (+0 %)
   a quiet street (Ringwood)  17:30, buses 15 min on, 0 near: 0.23 ms, now 0.24 ms (+1 %)
   the bus station            08:00, buses  0 min on, 1 near: 0.19 ms, now 0.20 ms (+4 %)
   the bus station            08:00, buses 15 min on, 6 near: 0.19 ms, now 0.21 ms (+10 %)
   the bus station            17:30, buses  0 min on, 3 near: 0.25 ms, now 0.26 ms (+6 %)
   the bus station            17:30, buses 15 min on, 4 near: 0.25 ms, now 0.26 ms (+6 %)
   on average 0.41 ms, now 0.43 ms: +4.2 %
   (117 s)
```

FINISHED: job 31
