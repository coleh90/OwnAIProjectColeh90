# Second round: four jobs

These scripts belong to a walk-round model of the town of Bracknell (UK) in Unreal Engine 5.8, played on a PC at about 60 pictures a second. The processor is the limit, not the graphics card. All game logic is Python that Unreal calls once a picture.

## Rules for all four
- Work on the branch `bracknell-check`. After each job, commit **and push to GitHub**, then go on with the next one without asking.
- Don't change any file that is already here. Put new files in the job's own folder, with the names given below.
- Files for the game (`route_r1.py`, `traffic_fast.py`, `drive_fixed.py`): Python 3.11, standard library only. Tests may use numpy (`pip install numpy`).
- `unreal` can't be installed. In each `bench` folder, `unreal.py` stands in for it.
- **Run what you write.** Put the real output of the tests in `RESULTS.md` in the job's folder. If a goal isn't reached, say so with the numbers. "Couldn't be made faster without changing X" is a useful answer. Don't call anything sure that you haven't run or can't point to by line.

## Job 1: a route finder for the car (`bench/satnav`)
The cars have a screen that draws the roads round the car. It can't guide anyone yet, and visitors who don't know the town get lost.

Given: `roads.json.gz` (7,271 roads from OpenStreetMap: tags, and points in metres east and north) and `places.json` (249 places to go to). Roads join where they have exactly the same point.

Write `route_r1.py`:
- `build(src, dst)`: makes a compact `route.bin` once, outside the game.
- `load(path)`: reads it, in under 0.3 s.
- `find(east, north, heading, to_east, to_north)`: the fastest way by car. Returns `None`, or a dict with `points` [(east, north), ...], `metres`, `seconds` and `turns`: a list of dicts with `at` (metres from the start), `kind` ("left", "right", "slight left", "slight right", "sharp left", "sharp right", "straight on", "roundabout", "turn round", "arrive"), `exit` (1, 2, 3 ... at a roundabout, else `None`) and `road` (the name or number of the road one turns into). `heading` is the car's compass direction.
- `find_steps(...)`: the same as a generator that gives control back after at most 1 ms of work, so the game can spread it over several pictures.
- `where(route, east, north)`: metres along the route, metres away from it, and the next turn. Under 0.05 ms, because it runs every picture.

Rules of the road: drive on the left, go clockwise round roundabouts, obey one-way streets (`oneway`, and `junction=roundabout` is always one-way). Don't use `highway=busway` or roads closed to cars (`access`, `vehicle`, `motor_vehicle` or `motorcar` is `no`). Use private roads and car parks only for the first and last part of a trip. Use `maxspeed` where it is given, else sensible UK speeds, and add a few seconds for each give-way and roundabout. Junctions that lie within 30 m of each other should give one instruction, not three.

Write `test_route.py`, which checks against the raw data and not against your own graph:
1. From 60 random points on roads (seed 1) to every place: a route, or a list of the places with none and why.
2. No piece of any route goes against a one-way street or uses a closed road.
3. `find`: average, worst of 95 in 100 and worst time in ms. Goal: average under 40 ms.
4. No route is shorter than the straight line. List every trip whose way back is more than twice as long.
5. For every turn, the change of direction in the points fits its `kind`, and roundabout exits are counted clockwise from where one comes in.

Write `EXAMPLES.md` with the spoken directions for ten trips, for somebody who knows the town to read through. Include: Crown Wood shops, the bus stop → Bracknell station; Bracknell station → The Look Out; Garth Hill College → Meadow Vale Primary School; Sainsbury's → Martins Heron station; The Golden Retriever → Crowthorne station.

## Job 2: the same traffic for less time (`bench/traffic`)
`python3 bench.py fast` shows what `traffic_r1.py` costs at three places. On our machine that is 0.49, 1.19 and 0.33 ms a picture on average.

Write `traffic_fast.py`: a copy that shows the same traffic for less time.
- Goal: at least 40 % less on average at "Twin Bridges roundabout", and no worse in "worst of 95 in 100" at any of the three.
- `python3 compare.py traffic_r1.py traffic_fast.py` must end with `OK`. It allows small differences far away, so distant vehicles may move less often.
- Every other line of `python3 bench.py traffic_fast.py` must stay as good: cars stop for the walker, no jumps, 0 faults.
- In `RESULTS.md`, list each change and what it saved, measured one at a time.

## Job 3: break the car (`bench/cars`)
`python3 dt.py new flat hatch`, `python3 crash.py new` and `python3 misc.py` test the driving in `drive_r1.py`. (`DRIVE=drive_fixed.py python3 dt.py new flat hatch` tests another version.)

Write `fuzz.py`: at least 2,000 random drives of 30 s with a fixed seed. Vary the kind of car, the keys, dry and wet, hills, walls and parked cars at any angle, and 20 to 144 pictures a second with some very long ones in between. Look for:
- exceptions, or numbers that are no numbers;
- a car deeper than 3 cm in a wall or another car;
- a car that can't get away within 4 s although the way back or forward is free;
- a jump of more than its speed allows in one picture;
- a car that goes faster than its kind can, or moves by itself on the flat.

For each fault, give the seed and the shortest drive that shows it. Then write `drive_fixed.py` with the smallest change that cures it, and show `fuzz.py`, `dt.py`, `crash.py` and `misc.py` before and after. If you find none, say what you tried.

## Job 4: read the scripts that change the map (`import_scripts`)
These run for the first time tomorrow in the real Unreal editor, and somebody will be waiting for them. Read them against Unreal 5.8's Python API and write `import_scripts/FINDINGS.md`:
- calls that would raise in 5.8 (name, argument order, type), with the line and the correct call;
- what stays half done in the map if a step stops in the middle, and whether running it again puts that right;
- anything that would load or save something other than what the script says it does.

One line per finding: file and line, "sure" or "not sure", what happens, what to write instead. "Sure" only if you can name the page of Epic's documentation or show the contradiction in the code.
