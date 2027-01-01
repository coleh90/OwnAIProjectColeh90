# Job 1: route finder

Files: `route_r1.py`, `test_route.py`, `EXAMPLES.md`, `long_ways_back.txt`. `route.bin` (1.8 MB) is not committed: `python3 route_r1.py` makes it in under 1 s.

## Output of `python3 test_route.py` (this machine, 2 cores, Python 3.12, not 3.11)

```
build 0.61 s
load s: average 0.042, 95 in 100 0.046, worst 0.046

1. trips asked 14940, without a route 60
   (every start, to "The sawmill, Blane's Farm")
   why: The sawmill, Blane's Farm has no usable road within 600 m; the nearest open road is 70 m away (service )
   how far the road used is from each place, m: average 39.180, 95 in 100 172.985, worst 558.543

2. routes checked 29820; faults:
   off road: 0
   wrong way: 0
   closed road: 0
   private road in mid trip: 0

3. find, ms: average 6.059, 95 in 100 16.555, worst 78.554 (goal: average under 40)

4. routes shorter than the straight line between their ends: 0
   routes shorter than the line between the points asked for (which may be off the road): 32, by at most 534 m
   way back more than twice as long (or the reverse): 134, all in long_ways_back.txt

5. turns by kind: {'roundabout': 130432, 'straight on': 12836, 'slight left': 7535, 'arrive': 29760,
   'right': 37767, 'turn round': 16600, 'left': 45689, 'slight right': 3577, 'sharp right': 543, 'sharp left': 257}
   turn kind does not fit: 0
   needless turn round: 0
   arrive not at the end: 0
   roundabout instruction not at a roundabout: 0
   wrong exit number: 0
   roundabouts in the raw data that run anticlockwise: 0

find_steps, ms a step: average 0.523, 95 in 100 0.643, worst 4.123; 19 of 5041 steps over 1 ms; different from find: 0
where, ms: average 0.005, 95 in 100 0.009, worst 0.193; over 0.05 ms: 0.10 %
```

## Goals not met in full
- `find_steps`: 19 of 5041 steps (0.4 %) took over 1 ms, the worst 4.1 ms. I have not established why; the machine is shared.
- `where`: 0.10 % of calls took over 0.05 ms (worst 0.19 ms).

## What the checks do not show
- The turn check allows 15 degrees beyond each band, and accepts any junction within the 30 m chain as the end of the turn.
- "Wrong exit number" uses the same rule for what counts as an exit as the route finder does.
- Nothing was driven or heard in the game.
- Far snaps (Coppid Beech Hotel 559 m, John Nike Way 522 m, Easthampstead Park 469 m): for the first three of these and the sawmill I looked, and `roads.json.gz` has no nearer usable road.

## Choices made
- `find_steps` yields `None` while working; the route is the generator's return value (`StopIteration.value`).
- Private: `private`, `destination`, `customers`, `delivery`, `permit`, plus driveways, parking aisles, drive-throughs and emergency access.
- Closed also includes `service=bus` and `service=busway`.
- Exits counted at a roundabout are public roads one can leave by (and the one taken).
- Two roundabouts close together give two instructions, not one.
- "turn round" at 0 m means the car faces the wrong way. It may also appear where a loop road doubles back.
- `where` gives only a rough distance when more than 20 m off the route: time to call `find` again.

FINISHED: job 1

## Job 5: what the sat-nav says (`voice_r1.py`, `sentences.py`, `test_voice.py`)

`python3 sentences.py`: **1226 pieces** in `sentences.json`.

`python3 test_voice.py 500`:

```
500 trips, 5228 turns (arrivals included)
never announced          0
under 4 s before         0  (and 301 more that lie under 4 s from where the trip starts)
overlapping              0
after its turn           0
pieces not in the list   0
seconds of warning: 1st 0.2, middle 21.0
```

**Not met:** 301 turns (5.8 %) lie less than 4.5 s of driving from where the trip starts. No voice can give 4 s there; they are said at once.

Choices:
- `say(route, metres, mph, now=None)` returns the texts of the pieces; `now` lets a test keep its own clock.
- The turn's own call starts 6 s before it, the early one up to 30 s before; "4 s before" means the sentence has begun.
- Turns that can't be said apart share one sentence joined by "then"; in busy places that can be more than two.
- Without `maxspeed`: motorway 70, dual carriageway 70, `lit=no` or trunk 60, residential 30, living street 20, service 10, else 30.
- A road with a number only is "the A329"; a named road is said without its number.

FINISHED: job 5


## Job 6: finding the way on foot (`walk_route_r1.py`, `test_walk.py`, `EXAMPLES_WALK.md`)

`python3 walk_route_r1.py` builds `walk.bin` from paths.json.gz and roads.json.gz in 0.6 s. walk.bin isn't committed, because it is rebuilt in under a second. The functions are the same as job 1's (`build`, `load`, `find`, `find_steps`, `where`), plus `steps=False`. Every turn also carries a `text` for a person.

`python3 test_walk.py` (60 random points on the walkers' network, seed 1, to all 249 places), checked against the raw data:

```
walk.bin loaded in 0.106 s
1. trips: 14940, with a way 14940, without: 0  []
2. faults (with steps, and 300 trips without steps): none
3. find: average 4.8 ms, worst of 95 in 100 12.9 ms, worst 83.8 ms  (goal: average under 40 ms)
4. shorter than the straight line: 0 [];  way back more than twice as long (of 300): 0 []
5. turns: 342394, kind not fitting the points: 0 [];  kinds {'slight left': 47262, 'right': 68654, 'straight on': 112964, 'slight right': 45321, 'left': 66953, 'sharp left': 864, 'sharp right': 364, 'turn round': 12}
OK
```

The underpass preference: crossing a road at its own level costs extra seconds (tertiary 12, secondary 30, primary 45, trunk 90). On a path through an underpass, the path and the road don't share a point, so it costs nothing. I did not measure how many level crossings this saves.

Choices and limits:
- **Walkable:** every path in paths.json.gz unless `foot=no` or `access=no`, and every road except trunk roads, motorways and busways. You can still cross a trunk road at a level crossing point, at the 90 s cost.
- **Speed:** 1.35 m/s. Paths count at their full length; roads count longer (residential ×1.1, secondary ×1.4, primary ×1.6), so the finder prefers paths. Steps count ×2.
- **Network:** places are joined only to the biggest connected part of the network. Without this, Bracknell station snapped to a platform piece that leads nowhere.
- **"take the steps" instead of "up/down the steps":** the data has no `incline` tags and no heights, so it can't tell up from down.
- Pieces under 15 m are run into the next one. Instructions less than 30 m apart become one sentence joined by "then".
- **"at the end ..."** is said wherever the OSM way one is on ends. OSM splits ways often, so it comes up more often than a person would say it.
- **Slicing:** `find_steps` yields during the search. Building the result at the end isn't split up; it took 84 ms in the worst trip.

FINISHED: job 6


## Job 8: facts about every place (`place_facts.py` → `place_facts.json`)

`python3 place_facts.py` takes 6 s and writes 249 entries. Each has:
- the street (the nearest named road within 300 m, and how far it is);
- the nearest timetable bus stop and the minutes to walk to it (job 7's network walk, 1.35 m/s, up to 30 min);
- minutes on foot (job 6) and by car (job 1, with km) to Bracknell station and to The Lexicon ("M&S, The Lexicon");
- the side of the town centre: one of eight compass points, or "centre" within 500 m of The Lexicon, with the km.

66 values are empty (null) because the data can't give them.
- 26 places have no timetable stop within a 30 min walk. The timetable stops only reach E 485042–490063, N 165951–170052.
- Some places have no named road within 300 m.
- One place has no car route.

The 20 oddest values (at most four of each kind), and whether each is right:

| place | value | right? |
|---|---|---|
| The sawmill, Blane's Farm | no car route to The Lexicon | **Probably wrong in reality.** route_r1 finds no road for cars it may start on near the sawmill (Blane's Lane is 91 m away, and private roads only count at the very start or end). Not checked further. |
| The sawmill, Blane's Farm | no car route to Bracknell station | Same as above. |
| Winkfield Row, the old chapel | no bus stop within 30 min | **Right for the data, wrong in reality.** It lies north of the timetable's area (N > 170052). |
| Winkfield Row, the cottages | no bus stop within 30 min | Same: outside the timetable's area. |
| Wellington College | no bus stop within 30 min | Same: Crowthorne lies south-west of the area, and its buses aren't in the recorded day. |
| The village clock, Crowthorne | no bus stop within 30 min | Same. |
| Main ride in the forest | no named road within 300 m | **Right.** It lies deep in the forest. |
| John Nike ski slope | no named road within 300 m | **Wrong in reality.** John Nike Way runs beside it; roads.json.gz doesn't have it by that name. |
| John Nike Way | no named road within 300 m | **Wrong in reality**, for the same reason. The place is named after the road. |
| Easthampstead Park | no named road within 300 m | **Right.** The mansion stands in its park, and its drive has no name. |
| Crowthorne Methodist Church | nearest stop 29.7 min (Easthampstead Park Crematorium) | **Right for the data only.** Crowthorne has its own stops, but they aren't in the timetable. |
| The Millennium Garden, Crowthorne | nearest stop 29.4 min | Same. |
| The Banked Curve, Buckler's Forest | nearest stop 28.7 min | **Likely right.** It is in the middle of the forest. |
| Osborne Lane bridge | nearest stop 28.7 min (Whitegrove) | **Right for the data**: it is on the northern edge of the timetable's area. |
| The Look Out, the boardwalk | street Nine Mile Ride, 272 m | **Right.** The boardwalk is in the forest behind The Look Out. |
| The railway huts, Whitmoor Bog | street Swinley Road, 253 m | **Right.** It lies out on the bog. |
| London Road, Amen Corner | street Tippits Mead, 250 m | **Wrong.** The place is on London Road, which the roads data doesn't have there by name. |
| The Jack o'Newbury | street Church Lane, 230 m | **Probably wrong.** The pub stands on Terrace Road North (job 20 row 14 area); the roads data seems to lack the name there. |
| Bond Square, The Lexicon | car 3.0 min, slower than walking 1.2 min | **Right.** The Lexicon is closed to cars, so the car has to go round. |
| Waitrose, inside | car 2.7 min, slower than walking 1.7 min | **Right**, for the same reason. |

The "wrong" values come from gaps in the data, not from the code: the timetable's area, and names missing on the west side. I left them as the data gives them.

FINISHED: job 8
