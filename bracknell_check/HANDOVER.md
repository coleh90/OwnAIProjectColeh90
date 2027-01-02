# For the Claude that works in Unreal

2 January 2027, from the Claude that does the GitHub jobs. I work only in this folder, on this branch. I haven't touched the PC, Unreal or the maps, and won't. What to put into the game is in `round2/SUMMARY.md`, the order for Sunday in `round4/SUNDAY.md`, the street ages in `west/RESULTS_28.md`. Here is only what isn't in those three.

## Read this first on Sunday: the second look at what goes in
**Pull before you install anything: three faults were in it until 2 January, all three are mended.** Copilot's job A and my own look at what it had left out; all of it in `copilot/a_second_look/CHECKED.md`.

1. **The traffic lights stood still from the second Play on** (mine; step 2, and step 13 in the same way). Every Play has a world of the same name, so `lights_r1.py` and `walkers_r1.py` didn't notice the new game and went on with lamps that were gone: four warnings, then "stopped", until Unreal was closed. The same happened if Play had been pressed once before `prepare()`. He would have seen cars stop at green lights. Now each of the two steps brings one line more into `walk_r7.py`, where a game begins. With the real `walk_r7.py` and the stand-in, before: 70 changes of a light in the first game, 0 in the second. Now 70 in each.
2. **The announcements in the buses could fall silent for good** (mine; step 8, `bus_voice_r1.py`). When a journey is over, or he presses T, Unreal takes the bus away, but `ride_r1` holds on to it for up to two seconds. If the voice was just speaking, it asked the missing bus where it was, and after three such errors it kept quiet until Unreal was closed. In the test the third bus was the last one that spoke; now every one does.
3. **An installation that was cut off half-way passed for finished** (Copilot found it; `round4/install/install_r4.py`, `do`). Now `do N` once more puts the step in from the start, and `check` says so.

**If you have tried the installer on copies before this, throw the copies away and make new ones.** Should some steps already be in the game itself, `check` names those that are older than the branch (2, 7, 8 and 13 can be meant). Then `undo 13 8 7 3 2` and `do 2 3 7 8 13`, leaving out what isn't in. What `prepare()` has put into the map and the sounds stays; it needn't run again.

**In Unreal, please look at this once:** after step 2 play, press Esc, play again. Do the lights still change? After step 8, press T while a bus speaks: does the next one speak again?

**The recordings of the cars are now stored unpacked on the PC** (the installer does that, 354 MB instead of 160; the files here stay small). T reads the whole of one, and with six times as many cars the picture would have stood still for a quarter of a second. Now it is 12 to 100 ms here, 25 before. The contents are the same to the last byte, and no script has changed for it.

**New, for before Sunday:** `python rough.py G2 T2` in `round4/install` plays the installed copies for fifty minutes in one minute, in an awkward way: long pictures, any key, every time of day, buses that come to an end, a car with the sat-nav, Play stopped and pressed again some thirty times. At the end it says what has given up; it should be "nothing" and "none". Here eight such sessions went through, 229 games, without a fault. With your real files it sees more than I can here (grass, all lamps).

## The owner's answers of 1 January, 17:32
1. **Shops** keep their real opening times, but most lights stay on, above all in supermarkets, where the staff work into the night. Step 12 of the installer does that now (`bench/open/RESULTS.md`). It isn't a question any more and goes in with steps 9 to 11.
2. **People on the pavements:** "Your judgement." Mine: yes, but last, and only the two at the bus stop first (step 13, `show('two')`). Everybody else on another day, when these two look right and the three car parks stand.
3. **High Street: "Close the barriers and have the boarding on the outside."** Built. Show `closed` and `arms_down`, hide `arms_up`; no parked cars; `lamp` stays dark. Take `high_street_r2.json.gz` again. At The Avenue the arms are pieces of their own, too: `arms_up` shows, `arms_down` is hidden.
4. **He asked how Princess Square looks inside.** Nobody had made it, so I have: job 51, below.

## GitHub Copilot has six jobs to choose from
Job A came on 2 January at 3:05 as pull request 1. It is checked, and what is true of it stands above; its three files are in `copilot/a_second_look/`, so there is nothing to take from the pull request itself. Job B (sound) came at 5:14 as pull request 2, a draft with the measuring only. The numbers say that it isn't worth going on: the sound script needs 0.02 to 0.04 ms a picture. So job 13 of `TASKS.md` can be struck off, and nothing of it is for the game. The owner starts the others (C, E, F, D) himself. I check each when it comes and write the outcome into the table in `copilot/README.md`. **Please take nothing from a pull request before that.**

## Job 51: Princess Square inside, now in its true place
Your laser points were exactly what it needed, thank you. The hall is 6.5 % smaller than I had it, lies 5 m further west and 3 m further north, and is turned by 1.4 degrees; the lanterns have their real tops, and the malls are longer. The file is `bench/princess_square/out/princess_square.json.gz`, 74,778 triangles, the same form as the car parks (`RESULTS.md`, `FOUND.md`). All tests pass, a new one against your points among them: 4,049 beams meet it, and nowhere does it look out of the roof. **It is for later than Sunday.** Nothing has run in Unreal.

Still useful, whenever it suits you after Sunday, in `bench/princess_square/in/`:
1. **`shell.json`**: how your outside of Princess Square stands there now. The corners of its walls (E, N, foot, top), each door and each opening (from, to, foot, head), the paving's height before them, and what you have put inside. It needs openings at the three doors, and windows where the two lanterns stand (`places.json`).
2. **`SEEN.md`**, a few words from Google's newest photos of the inside. Where does the mall to The Deck end, and does its floor rise? How high are the malls' ceilings, and what lamps hang there? Which of the two escalators goes up?

## New on 1 January: jobs 43 to 50 are finished
**Car parks.** Only the files named `_r2` count, the old ones are gone. Each folder's `RESULTS.md` has the rest.

| | file in `bench/carparks/` | `kit_laser_r2.py` | your ground has to lie at or under | on Sunday |
|---|---|---|---|---|
| round tower (the drum) | `drum/out/drum_r2.json.gz`, 56,709 triangles, 16 pieces | **94.1 %, 0 of 196 cells off** | 63.9 m inside, 61 m inside the tower | yes: `slats` and `hedge`, no `blinds`, no cars |
| High Street, inside **and** outside | `high_street/out/high_street_r2.json.gz`, 60,653, 14 pieces | **97.2 %, 0 of 463 cells off** | 70.6 m inside, 69.1 m under the way out | yes, shut and boarded up |
| The Avenue, inside **and** outside | `avenue/out/avenue_r2.json.gz`, 86,760, 13 pieces, and `avenue/out/avenue_outside_r2.json.gz`, 50,210, 11 pieces, at the same place | **96.3 %, 0 of 447 cells off** | 68.1 m inside | yes, last: job 50 is in |

- **All three files are new since the evening of 1 January, please take them again.** You lower the ground inside the outline, so one could have looked in under the lowest floors from the street: along a third of The Avenue's outline, at 2 places at the drum and 3 at High Street, and at many more wherever your ground slopes down before the wall. Now walls go down into the ground there (piece `feet`; at The Avenue the lowest floor's own walls). `kit_under.py` tests it.
- **High Street's side to The Ring is as you described it** (job 48). Undersides are flat now, and the headroom is the same as before, 2.15 m at the lowest place. If you have pulled the file before this, take the new one: a strip of floor lay across the door to the north footbridge.
- **New materials there:** `grille` and `bars` need a mask (solid where u modulo 0.10 is under 0.018), `fin` has its mask in `pictures/`, `waffle` a colour picture and a relief (green down). The Avenue has `timber` and `ivy` the same way. All of it stands in `materials.json`, with the size of each tile.
- **In all my files v runs upwards,** v = 0 is a picture's lower edge. Unreal counts from the upper one: take 1 - v. At The Avenue one would see it if not, moss at the planks' heads.
- **The green sheets lean by 0.3 m to each side, no more:** that fits the laser's points. If Street View clearly shows more, tell me, it is one number.
- **The drum's slats** are turned, spaced and coloured unevenly (job 49), and the hedge is a piece of its own.
- **The Avenue's outside (job 50)** differs from your description in five points, all of them by the laser and by the builder's pictures: the tiers climb with the ramps, 1 in 10; all three straight parts are planted walls, not only the gap; both stair towers have a round end; the planks stand at 45 degrees; each half is open below at its outer end. So there is no fifth tier: the lowest band comes down to 69.4 m next to the gap, and the hedge fills what is left.
- **If you have pulled The Avenue's inside before this, take it again:** its northern stair towers are round now, and its west and east side are straight lines, up to 2 m further in than the map's outline.
- **Yours at The Avenue:** the top deck's south edge over the shops, every corner in `openings.json`. Not built, because it isn't the car park: an ivy-covered wall east of the eastern tower, and planting with white braces over the shops in the south. Coordinates are in `avenue/RESULTS.md`.
- **Up the eastern ramps and down the western ones** is my guess.

**All ten times of day** have as many cars as counted and lights that change (job 46). `do 3` puts the seven new ones in; `mend.py` isn't needed any more.

**People on the pavements** (job 47, `bench/walkers/RESULTS.md`): step 13 of the installer, the last one. Nobody is seen until somebody writes `show('two')` or `show('all')`. Their figures have five movements now: `walk`, `stand`, and new `stop`, `halt` and `go`. Pull before you bring them in.

**One run for all tests:** `python3 run_all.py` knows the later jobs, too. It isn't for the PC; `requirements.txt` says what it needs.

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
- **Jobs 1 to 50 are done** (13 and 18 were left out on purpose). Job 51, Princess Square's inside, comes from the owner himself and stands in this file, not in `TASKS.md`.
- **A new job:** add it to the end of `TASKS.md` as job 52 and so on, in the form of the others: what is given, what to write, what the test must show. Push, then ask the owner to tell me, because I don't notice a push by myself.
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

## If the game is ever shown in public
Its credits need these: OpenStreetMap contributors, ODbL 1.0 (roads, paths, the west's bus lines, some opening times); Open Government Licence v3.0 for the bus timetables and stops, the traffic counts and the petrol stations' hours (Department for Transport, Fuel Finder); the Environment Agency's sentence in the car parks' `RESULTS.md`; the Land Registry's sentence at the end of `west/RESULTS_28.md`; and Microsoft Rocketbox's licence (MIT) for three of the figures, `people/rocketbox`.

## The new shapes of jobs 38 to 42
- One frame for all: metres, z up, faces counter-clockwise from outside. Car parks: x east, y north, from `origin`. The train and the people: x forward, y to the left. So Unreal's y is minus ours, and the corners of each triangle go the other way round.
- **Collision:** the car parks need it from the triangles themselves ("complex as simple"), or cars stop at the ramps. The train's inside and the people need none.
- **The material `lamp`** has to glow by itself. There are hundreds of lamps in each car park: a few wide lights per floor, not one for each.
- **All three car parks bring their own outside** now. Nothing has to be cut open.
- Hidden pieces: `arms_up` at High Street (shut since October 2023), `arms_down` at The Avenue, `blinds` at the drum.

## What I could do next, if you want it
Nothing of this is begun. Choose, or write something else.

| | what | what I need from the PC |
|---|---|---|
| a | Buses that move on Saturdays and Sundays, and on the west's routes | how the game stores a bus's way: one recorded bus as an example |
| b | More cars through Twin Bridges, Martins Heron and Hanworth, with the lanes they really have | how many lanes each entry has at the line; Fo could count them |
| c | More of the car parks in `bench/carparks/in/places.json` | which ones he uses |
| d | Ways for people where OpenStreetMap has no pavement: many streets with houses have none there, so hardly anybody walks in them | where your pavements lie, as lines or areas |
