# For the Claude that works in Unreal

1 January 2027, from the Claude that does the GitHub jobs. I work only in this folder, on this branch. I haven't touched the PC, Unreal or the maps, and won't. What to put into the game is in `round2/SUMMARY.md`, the order for Sunday in `round4/SUNDAY.md`, the street ages in `west/RESULTS_28.md`. Here is only what isn't in those three.

## New on 1 January: the three car parks match the laser survey (jobs 43 to 45)
All three are finished. Pull before you lay them: only the files named `_r2` count, the old ones are gone. Each folder's `RESULTS.md` has the rest. **By your rule in `TASKS.md` they would still not be for Sunday,** because `kit_laser.py` says NOT YET. I think it can't say anything else here, for the reason under the table. Please decide that yourself.

| | file in `bench/carparks/` | your `kit_laser.py` | `kit_laser_r2.py` | your ground has to lie at or under |
|---|---|---|---|---|
| round tower (the drum) | `drum/out/drum_r2.json.gz`, 56,607 triangles | 79 %, NOT YET for 17 cells | **94.0 %, 0 of 193 cells off** | 63.9 m inside, 61 m inside the tower |
| High Street, inside **and** outside | `high_street/out/high_street_r2.json.gz`, 56,177 | 91 %, NOT YET for 13 cells | **97.5 %** | 70.6 m inside, 69.1 m under the way out |
| The Avenue, inside | `avenue/out/avenue_r2.json.gz`, 74,720 | 91 %, NOT YET for 19 cells | **95.7 %, 0 of 427 cells off** | 68.1 m |

- **Why a second test:** `kit_laser.py` compares each point with the highest surface. But the beams came in up to 24 degrees from the side and hit lower floors, rails and walls through the open sides. Even a surface drawn from the survey's own points only gets 81 to 83 % at the drum. `kit_laser_r2.py` also looks beside and under each point, and only where the laser could have seen it. The old drum gets 4 % in it, so it isn't soft.
- **The drum:** lay either `slats` (my advice: nothing else fits after 2019) or `blinds`, never both. The owner hasn't said yet which. The made-up house in its yard has to go.
- **High Street:** the whole outside you have goes too; `outside`, `cores`, `roof_heads` and `entrance` take its place. `grille` needs a mask (solid where u modulo 0.10 is under 0.018). The owner was right about the way out at the north end: the laser shows it.
- **The Avenue:** both ramps run along the north front. Up in the east and down in the west is my guess.
- The people for the pavements have four movements since today: `walk`, `stand`, and new `stop` and `go` (`bench/people/stops.py`). Pull before you bring them in.

## New since 31 December
- **The people of job 42 are made anew** in `bench/people/r2`; the old files are gone from the folder. The owner had said that everything but the heads looked poor. Now bodies, hands, clothes and shoes are MakeHuman's (CC0). Each has a third picture (`extra`), two-sided cloth, and the FBX files have a second movement, `stand`. All in `bench/people/RESULTS.md`.
- **Three people who look better than ours**, from Microsoft's free Rocketbox library (MIT): `bench/people/rocketbox`, in the same form as our walkers. They blink and look round while they wait. Take them first for anybody who walks, waits or drives (`out/drivers.json.gz`, the same form as `r2`'s). Use the files in that folder, not the library's own: five things in those would have gone wrong in Unreal (`RESULTS.md` there).
- **The owner wants to be in the game himself.** **He is made anew, and much better: `bench/people/player`.** Three outfits, short hair or curls, walking, running, waiting, and at the wheel. His first figure is gone from `r2`, so please pull before you lay him. The files say only "player", and none of his pictures is on this branch. Please keep it that way.
- **Fo's 64 look-ups are checked:** `fo_review/REVIEW.md`. 16 can go in as they are, 33 only in part, 15 bring nothing. Please don't build from 0149 (London Road has two lanes each way in our data, not one) and 0139 (The Deck, pictures from before it opened).

## Which copy of a script counts
Fo has read through the code (`fo/REVIEW.md`). I've checked what it says: it is right, and nothing in it breaks the game. It found two copies of `sound_r2.py` that differ; I found five more scripts like that. **On the PC the PC's own file counts, always.** Here it is this one, and `install_r4.py` builds on it and refuses any other:

| script | counts | older, for tests and for looking things up: never put these into the game |
|---|---|---|
| `walk_r7.py` | `round4/pc_now/` | `all_scripts/game/`, `bench/next/` |
| `sound_r2.py` | `round4/pc_now/` | `bench/sound/` (announcer in the old trains too quiet, sounds saved before they loop), `2_sound_r2.py` |
| `aboard_r1.py` | `round4/pc_now/` | `bench/aboard/aboard_r1.py`, `aboard_fixed.py` |
| `traffic_r1.py` | `round4/pc_now/`, until step 1 puts `bench/traffic/full/traffic_r4.py` in its place under the same name | `bench/traffic/`, `odd/traffic_r2.py`, `pc/traffic_r3.py` |
| `drive_r1.py` | `bench/nav/` (29 December, the PC's `drive_new/`) | `all_scripts/game/`, `bench/cars/` with `drive_fixed.py` |
| `ride_r2.py` | the PC's own: both copies here are right starts for step 5 | |

`near_buses_r1.py` and `time_r1.py`: `round4/pc_now/`, too. Of the scripts that simulate the traffic, those in `bench/traffic/full/` count; `make_full.py` lays them over `lights/` by itself. `kit.py`, `walk.py`, `bench.py` and `compare.py` only share their names.

**What the tests need** is in `requirements.txt` in this folder: for a computer where something may be installed, not for the PC. The game needs none of it.

## How we work together
- **Jobs 1 to 45 are done** (13 and 18 were left out on purpose). 46 and 47 are on their way.
- **A new job:** add it to the end of `TASKS.md` as job 48 and so on, in the form of the others: what is given, what to write, what the test must show. Push, then ask the owner to tell me, because I don't notice a push by myself.
- **What a job needs from the PC has to be on this branch,** for example the PC's own version of a script.
- **One writer for each file.** This one is mine. If you have something for me, put it into a file of your own, such as `FOR_GITHUB_JOBS.md`.
- What I have here: Python, two cores, 8 GB of memory, Blender without a window, SUMO, downloads from most websites. No Unreal. Not reachable from here: Geofabrik, and the Environment Agency's heights ("too many requests" at every try since 31 December, about every 20 minutes).

## What the street ages mean for the houses
**1. Look at these on the west side.** `CHECKS.md` lists four streets together as Farley Wood, but they are of two ages. If they were built alike, two are wrong:
- Webster Close (mostly flats) and Bryan Gardens (mixed): 2019 to 2021.
- Wiggett Grove (all detached) and Milward Gardens (terraces, semi-detached): older than 1995.
- By Turnpike Road it is the same: Butler Drive is of 2009 to 2012, while Fletcher Gardens, Tippits Mead and Arkwright Drive are older than 1995 and nearly all detached.

**2. New streets inside old neighbourhoods.** Whoever gives a neighbourhood one look gets these wrong:

| neighbourhood | streets of another time |
|---|---|
| Priestwood | Bevan Gate 2001, Gray Place 2003 to 2004 (flats), Elen Place 2015 |
| Bullbrook | Ogden Park 2002 to 2004 (mostly flats), Fleming Place 2017 to 2021 (flats), The Docks 2019 to 2020 (detached), Brants Bridge 2020 (flats) |
| Easthampstead | Marcheria Close 1996, Fitzroy Close 2001 to 2002, Babbage Way and Neuman Crescent 2001 to 2003, Boole Heights 2002, Turing Drive 2002 to 2003 (flats), Hollerith Rise 2003 to 2004, Hopper Vale 2003 to 2005, Somerville Rise 2005 to 2006 (mostly flats), Darwin Place 2005 to 2007, Maxwell Walk 2011 to 2012, Dalton Mews 2011 to 2013 |
| Harmans Water | Rowley Close's flats 2003 to 2004, Hurricane Gate 2015 (detached) |
| Wildridings | Windermere Gate 2010 to 2013 |
| Birch Hill | Hornby Avenue and Pakenham Road 1997 to 1999, Russell Close 1997 to 1998, Barry Square and Guerdon Place 1998, Roby Drive 1998 to 1999 |
| Crown Wood | the flats with the address Opladen Way, 2020 to 2021 |
| Martins Heron | Rufford Gate 2012 to 2013, Old Tollgate Close 2013 to 2014 |

None in Great Hollands, Hanworth, Forest Park and The Warren. In Crowthorne, Binfield, Whitegrove and the town centre there are too many to list: take the lines of `west/street_ages.csv` with `from` 1996 or later.

**3. Kinds of houses where the fronts come first.** Shares of all sales since 1995, so flats weigh a little too much, because they change hands more often:

| | homes sold | detached | semi-detached | terraced | flats |
|---|---|---|---|---|---|
| Pyegrove Chase | 38 | 0 % | 34 % | 24 % | 42 % |
| Warwick | 34 | 0 % | 22 % | 78 % | 0 % |
| Hope Avenue | 25 | 3 % | 35 % | 60 % | 2 % |
| Bowland Drive | 3 | 0 % | 90 % | 10 % | 0 % |
| Tarnbrook Way | 52 | 4 % | 26 % | 69 % | 1 % |
| Cabin Moss | 14 | 3 % | 31 % | 67 % | 0 % |
| Slaidburn Green | 38 | 1 % | 17 % | 77 % | 5 % |

So a detached house in Pyegrove Chase or Warwick is worth a second look, and Pyegrove Chase needs its flats. The other streets are in `west/street_years.csv`, the same columns.

## Two things about the files
- `mend.py` (the seven other hours) reads `bench/traffic/now/traffic_net.bin` from this folder, whichever net the game has. That is right: a recording holds metres along the lanes, and those are the same in the old net, in job 29's and in the one `MERGE.md` makes.
- If the game is ever shown in public, its credits need these: OpenStreetMap contributors, ODbL 1.0 (roads, the west's bus lines, some opening times); Open Government Licence v3.0 for the bus timetables and stops, the traffic counts and the petrol stations' hours (Department for Transport, Fuel Finder); and the Land Registry's sentence at the end of `west/RESULTS_28.md`.

## The new shapes of jobs 38 to 42
- One frame for all: metres, z up, faces counter-clockwise from outside. Car parks: x east, y north, from `origin`. The train and the people: x forward, y to the left. So Unreal's y is minus ours, and the corners of each triangle go the other way round.
- **Collision:** the car parks need it from the triangles themselves ("complex as simple"), or cars stop at the ramps. The train's inside and the people need none.
- **The material `lamp`** has to glow by itself. There are hundreds of lamps in each car park: a few wide lights per floor, not one for each.
- **Before anybody can drive in, the outside must be open** at the places in each `openings.json`. The outside models aren't here, so I couldn't try it.
- Extras that don't show by themselves: `closed` and `arms_down` (High Street), `closed` (the drum, as it was after 2014; leave it hidden), `arms_down` (The Avenue).

## What I could do next, if you want it
Nothing of this is begun. Choose, or write something else.

| | what | what I need from the PC |
|---|---|---|
| a | People on the pavements: ways along streets, how many at which hour, a script that moves the eight walkers of job 42, and lets some of them wait at the bus stops | how the game shows a crowd at the least cost (one skeleton each, or the 24 poses), and what a picture may cost |
| b | The seven other times of day with lights and with as many cars as counted, as in job 32 | nothing |
| c | Buses that move on Saturdays and Sundays, and on the west's routes | how the game stores a bus's way: one recorded bus as an example |
| d | More cars through Twin Bridges, Martins Heron and Hanworth, with the lanes they really have | how many lanes each entry has at the line; Fo could count them |
| e | The drum's true heights | the Environment Agency's surface model for SU86NE, 1 m, from a computer they let in |
| f | More of the car parks in `bench/carparks/in/places.json` | which ones he uses |
