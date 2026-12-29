# Jobs, in order

## Read this first (29 December, 19:30)
- **Order now: 19, 20, 10, 6, 7, 8, 15, 17. Then stop.** Finished: 1 to 5, 9, 11, 12, 14, 16. Left out on purpose: 13 (quick enough already) and 18 (it never ends).
- Every word costs money in this session. Read only the files a job needs, not `all_scripts` as a whole. No sub-agents. Print the last lines of a test, not all of it.
- Push to GitHub after every job, so nothing is lost if the credit runs out.
- `aboard_fixed.py`, `drive_fixed.py` and `rail_signals_fixed.py` are used in the game now. Thank you, they were good.

These scripts belong to a walk-round model of the town of Bracknell (UK) in Unreal Engine 5.8, played on a PC at about 60 pictures a second. The processor is the limit, not the graphics card. All game logic is Python that Unreal calls once a picture.

## Rules for every job
- Work on the branch `bracknell-check`. After each job, commit **and push to GitHub**, then go on with the next one without asking.
- Don't change any file that is already here. Put new files in the job's own folder, with the names given below.
- Files for the game (`route_r1.py`, `traffic_fast.py`, `drive_fixed.py`): Python 3.11, standard library only. Tests may use numpy (`pip install numpy`).
- `unreal` can't be installed. In each `bench` folder, `unreal.py` stands in for it.
- **Which job is next?** A job is finished when a `RESULTS.md` (or `FINDINGS.md`) says `FINISHED: job N`. Take the first one of the order above that isn't. If one is half done, carry on with it instead of starting again.
- A session ends after at most 59 minutes. Commit and push at least every 15 minutes, also when something is only half done, and note at the end of its `RESULTS.md` what comes next.
- Never ask before going on. Where something is open, choose, and write down what you chose. Stay inside `bracknell_check`, on this branch, without pull requests.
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

## Job 5: what the sat-nav says (`bench/satnav`)
Add to the route finder, in `voice_r1.py`:
- `limit_at(east, north, heading)`: the speed limit in mph of the road one is on (`maxspeed`, else the usual UK rule for that kind of road).
- `sentences.py` writes `sentences.json`: everything the voice can need, cut into pieces that are recorded once and joined: distances in yards and miles, directions, exits, "then", "you have arrived", and every road name that can come up. British wording. Give the number of pieces.
- `say(route, metres, mph)`: which pieces to play now, or nothing. Early enough for the speed, once well before and once at the turn; two turns close together in one sentence.

Test over 500 random trips: every turn is announced at least 4 s before it at the speed limit, no two announcements overlap (allow 0.6 s a piece plus 0.4 s a word), none comes after its turn.

## Job 6: finding the way on foot (`bench/satnav`)
`paths.json.gz` holds 6,307 footpaths, cycleways, steps and tracks. With `roads.json.gz` they make the network for walkers. The town is known for its underpasses, and people get lost in them.

Write `walk_route_r1.py` with the same functions as job 1, for walking (1.35 m/s), and an option without steps. Prefer paths and underpasses to crossing big roads; no walking along trunk roads. Directions a person can follow: "through the underpass", "down the steps", "along the path beside Bagshot Road", "at the end turn left". Tests as in job 1. `EXAMPLES_WALK.md` with ten walks, among them Crown Wood shops → The Look Out, Bracknell station → Garth Hill College, Meadow Vale Primary School → The Lexicon.

## Job 7: which bus to take (`bench/buses`)
`stops.json` has the bus stops, `times_at_stops.csv.gz` one weekday's buses. Join the two by the stops' names and list those that don't match.

Write `bus_r1.py`: `stops_near(east, north, metres)`, `next_buses(stop, time, n)` and `trip(from, to, time)`: walk, bus, at most one change, walk, or "walking is quicker". Use job 6 for the walking. Tests: every bus is caught before it leaves; times never run backwards; no trip is slower than walking; average under 60 ms. `EXAMPLES_BUS.md`: Crown Wood shops → bus station at 08:00, 12:30 and 17:15, and seven others.

## Job 8: facts about every place (`bench/satnav`)
From jobs 1, 6 and 7, write `place_facts.json` for all 249 places: the street it is on, the nearest bus stop and the minutes to it, minutes on foot and by car to Bracknell station and to The Lexicon, and which side of the town centre it lies on. Only what can be worked out from the data. List the 20 oddest values and say whether each is right.

## Job 9: break the boarding (`bench/aboard`)
`aboard_r1.py` lets a player walk into trains, through them and out again. `python3 walk.py t701`, `t458` and `t165B` try it with three kinds of train.

Write `fuzz_aboard.py`: 5,000 short random scenes. He reaches the door as the train moves off, stands in the doorway, changes coach in a bend, presses keys at the wrong moment; the train vanishes because the older trains are switched on; he is put somewhere else; trains stand at both platforms; 20 to 144 pictures a second. Look for: left behind although inside, carried along although outside, out through a closed door or a moving train, through a wall, stuck, exceptions. Mend in `aboard_fixed.py` with the smallest change; `walk.py` must still say FINE for all three.

## Job 10: walk about in a bus (`bench/aboard`)
In a bus the player only gets a seat. Write `aboard_bus_r1.py` after the pattern of `aboard_r1.py`, so that he can walk about in it, go up the stairs of a double-decker, sit down on any seat, and get off only where the bus stands. The insides are built by the scripts in `bus_insides/`: take doors, aisle, seats, stairs and heights from there and list them in a table for each kind of bus. Test with `walk_bus.py` in the way of `walk.py`.

## Job 11: bend a seam (`bench/seam`)
Two pieces of ground meet along a line, but one lies 3 to 18 cm higher. Write `seam.py` with `bend(verts, edge, width=1500.0)`: `verts` is a list of (x, y, z) in cm, the border is x = 0, `edge` the heights [(y, z)] it must have there. Returns new heights:
- exactly `edge` at the border, fading out smoothly to nothing over `width` (no kink where it starts or ends);
- x and y stay; vertices less than 30 cm apart move by the same amount to 1 mm, so that kerbs and steps keep their height;
- nothing further away than `width` moves.
Make the test pieces yourself: flat, sloping, with kerbs, with a road and its verge, 200,000 vertices. Under 2 s for the big one.

## Job 12: grass for less time (`bench/grass`)
`../../9_grass_r1.py` lays grass round the player. Make a stand-in for `unreal` with only the calls it uses, small made-up pictures, and `bench.py` that walks, runs, drives at 30 mph and flies. Then `grass_fast.py`: the same cells in view for at least 30 % less time. `compare.py` must show that no cell within 40 m is missing at any moment.

## Job 13 (left out): sound for less time (`bench/sound`)
`sound_r2.py` with its data in `sound2/`; `hints_fake_ue.py` shows how we stood in for Unreal. Build a bench with a stand on a busy road, on the platform while a train comes in, in a car and in a room. Then `sound_fast.py`: the same decisions (which sounds, how loud to 0.5 dB, when) for at least 30 % less time.

## Job 14: the railway's signals (`bench/signals`)
`rail_signals_r1.py` with `rail_signals.json`. Test a whole day, and: the clock jumping forwards and back, midnight, the older trains switched on, an actor missing, a paint missing. No signal may ever show green or yellow into a stretch with a train in it. Mend in `rail_signals_fixed.py`.

## Job 15: a guide to all scripts (`SCRIPTS.md`)
`all_scripts/game` runs in the game, `all_scripts/imports` changes the map. For each script, at most six lines: what it does, the keys it listens to, the files it reads, who calls it, what it changes. Then: who calls whom, scripts that nobody uses any more, things done twice, and the ten places most likely to break, with file and line.

## Job 16: a checker for Unreal names (`tools/check_names.py`)
`python3 tools/check_names.py file.py ...` collects every `unreal.X`, method and property name a script uses and compares them with those in `all_scripts`, which have all run. It prints names that are new and calls with another number of arguments than anywhere else, with the line. Try it on `import_scripts` and add what it finds to job 4.

## Job 17: one command for everything (`run_all.py`)
Runs every bench and test of the jobs above in under 10 minutes and prints one table: name, passed or not, time, and what changed since the last run (`last.json`).

## Job 18 (only when somebody asks for it): second look, again and again
When everything above is finished, begin again at job 1. Read each result as somebody who hasn't seen it and wants to prove it wrong. Write its three weakest points into `REVIEW.md` with the date, test them, mend what is real, run `run_all.py`, commit and push. Then the next job. After job 17, start again at job 1.

## Job 19: a sat-nav that guides (`bench/nav`)
`nav_r1.py` draws the small map on the screen in the car, and `drive_r1.py` calls its `tick()` while he sits at the wheel. `nav_look.py` draws the same picture with Pillow, without Unreal. `../satnav/route_r1.py` (job 1) finds the way and `voice_r1.py` (job 5) knows what to say and when. Nobody has joined them yet.

Write `nav_r2.py`. It takes the place of nav_r1 without any change in drive_r1 (same `tick` and `forget`), and adds:
- `go_to(name, east, north)`, `stop()`, and `guiding()`, which returns the name, the metres and the minutes left, or `None`.
- While it guides: the way as a thick line under the car's arrow. At the top an arrow for the next turn, how far it is ("350 yards", "0.4 miles") and the name of the road one turns into. At the bottom the minutes and miles left, and the speed limit in a red ring. Without a destination the picture is exactly nav_r1's. No maker's look or name.
- More than 25 m off the way for 2 s: a new way with `find_steps`, at most 1 ms of it in one picture, while the old way stays on the screen.
- `speak`: a function set from outside, called with the list of pieces when something is to be said.
- If anything fails: nav_r1's picture and one warning in the log.

Frames: the game's x = (E - 488000) * 100 and y = (168000 - N) * 100, in centimetres; yaw 0 is east and 90 is south.

Goals: three drawings a second as now, each under 3 ms; every other picture under 0.05 ms on average; `route.bin` loaded once, in under 0.3 s.

Test (`test_nav.py`): 30 drives (seed 1) with a simple car that follows the way at the speed limit, and 10 of them take a wrong turn on purpose. Every one arrives, every turn is on the screen before it comes, no two announcements overlap, 95 pictures in 100 stay under 4 ms. Save six pictures of the screen as `look_*.png` and look at them: no text over other text or outside the screen.

## Job 20: twelve facts about the west side (`west/CHECKS.md`)
Needs web search. The file says what to look up (rows 13 to 24), the rules and the format. Answers in `west/ANSWERS.csv`. "Couldn't find" is a useful answer, a guess isn't.
