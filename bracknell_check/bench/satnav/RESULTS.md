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
