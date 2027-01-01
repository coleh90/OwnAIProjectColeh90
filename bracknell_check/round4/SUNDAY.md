# Sunday 3 January: putting it all in, one row after the other

For the Claude at the PC. Brought up to date on 1 January, after jobs 43 to 50 and your decisions in `TASKS.md`. Each step goes in with one line, and comes out again with one line. **Nothing here has run in Unreal yet**, only with a stand-in, so start the game after every row and look before you go on.

**Sunday is on:** the owner has said yes to the seven fixes, to this list and to the car parks that are ready, provided his PC is on. Two rows still wait for a word from him; they stand at the end of the table. "Before Sunday" below is worth doing on Saturday.

**9:00, the seven fixes of 29 December (about an hour).** They need Unreal open and come before everything else.

**10:00, get ready (10 min).** Unreal closed. Copy the two folders `unreal_scripts_r16` and `traffic_c1` whole. Pull this branch. Then, in `bracknell_check/round4/install` (G and T are those two folders):
```
python install_r4.py G T check             must end with "All right"
python start_game.py G T                   starts the real walk_r7.py without Unreal and says whether the picture would stay black
```
Nothing is installed with pip. Only step 1 needs numpy and scipy: add `--python` and the path of the Python on the PC that has them.

Then for every row: close Unreal, `python install_r4.py G T do N`, `python start_game.py G T`, open Unreal, do what the step prints, play, look, read the log. **A** matters most, **B** comes next, **C** can wait for another day. If the morning gets short, leave out from the bottom up.

| time | | steps | in Unreal | look for |
|---|---|---|---|---|
| 10:10 | A | `do 1 --python ...` cars drive smoothly and stop for buses (makes the net anew, 1 min) | nothing | Twin Bridges by day, 2 minutes: no car in another, none slides sideways at a merge, cars wait behind a bus at its stop |
| 10:20 | A | `do 2` lights that change, fuller roads at 8:00, 14:00 and 17:30 | `prepare()` as printed, save the map | T until 17:30, Twin Bridges: cars stop at red and go at green. Is it still 60 pictures a second? If not: "If it is too slow" below |
| 10:40 | A | `do 3` the seven other times of day, now with as many cars as counted and with lights, too (job 46; only copies files) | nothing | T until 21:35, Twin Bridges: the lights change, the few cars stop at red |
| 10:45 | A | `do 4` Q at stops | nothing | Q on a platform, twice: the train comes in |
| 10:55 | B | `do 5` walking about in buses | nothing | B at a stop, W: do his feet stand on the bus's floor, on the stairs, too? |
| 11:05 | B | `do 6` where to? | nothing | in a car, Tab, Coral Reef: the way on the screen in the dashboard |
| 11:15 | B | `do 7 8` voices | `prepare()` twice, as printed: 1,720 short sounds, 10 to 15 minutes | drive with the sat-nav, then ride a bus: does one hear both over the motor? |
| 11:40 | A | **the drum's place:** the made-up house and your slatted block go, and the ground under the new floors (20 min) | the outline in `openings.json`: 63.9 m or lower, 61 m inside the round tower | |
| 12:00 | A | **the drum,** `bench/carparks/drum/RESULTS.md` | 16 pieces, with `slats`, `hedge` and `feet`, without `blinds`; collision from the triangles; lamps glow; no parked cars | from the roundabout on Skimped Hill Lane: does it stand on the ground all round? Its heights are measured now, by the laser survey of 2020. Drive up through the decks and down by the tower |
| 12:30 | A | **High Street's place:** the old outside with its windows, doors and parked cars, and the ground under it (20 min) | 70.6 m or lower inside the outline, 69.1 m under the way out; the footbridges stay, at 78.02 and 76.62 m | |
| 12:50 | A | **High Street,** `bench/carparks/high_street/RESULTS.md` (job 48 is in) | 13 pieces, inside and outside; masks for `grille`, `bars` and `fin`, pictures for `waffle`; `cars.json` for the parked cars. It has been shut since October 2023: `closed` and `arms_down` show that, hide both if he wants to drive in | from The Ring: the two teal-green towers, the green sheets between them, the arch. Then in, up to the top and out at the north end; walk down a stair tower |
| 13:20 | B | **The Avenue's place:** the old outside with slats, bands, drum and stair heads, the made-up inside if there is one, and the ground under it (20 min) | 68.1 m or lower inside the outline; the shops on The Avenue and the department store stay | |
| 13:40 | B | **The Avenue,** `bench/carparks/avenue/RESULTS.md` (job 50 is in) | two files at the same place, 12 and 11 pieces; pictures for `timber` and `ivy`, a mask for `grille`; `cars.json` for the parked cars; `arms_down` hidden. Then close the top deck's south edge over the shops, its corners are in `openings.json` | from Millennium Way: four tiers of planks that climb with the ramps, the planted walls with white braces. Then in at the north-east corner, up by five ramps, round the top deck and down the western ones |
| after that | C | `do 9 10 11` grass, street names, a hitch less | nothing | run over a meadow: the grass stays round him. Y in Quelm Park: Cooke Rise |
| | C | the old 458 inside: `bench/train458/NOTES_r2.md` (20 min) | the importer that is there; copies of the old folder first | 65 cm of way between the seats, through the open gangway to the next coach; the light in the corners |
| | C | eleven drivers, and the player in his own car (30 min): `bench/people/RESULTS.md`, then `rocketbox/out/drivers.json.gz` (three, the best), `r2/out/drivers.json.gz` (eight), `player/out/drivers.json.gz` | new meshes at `steering.middle` of each kind, body material two-sided, today's dolls hidden | from the pavement: hands on the wheel, nobody in the seat's back or the roof, no holes at collars and cuffs |
| only if he says yes | | `do 12` shop lamps by the real hours: dark from 18:45 | nothing | The Lexicon at 17:30 and at 20:20 |
| only if he says yes | | `do 13` people on the pavements (job 47, about an hour) | `bring_in()`, materials, `prepare()`, save the map, as printed | first only two people at the bus stop at Crown Wood: `show('two')`, then P |

The times of the three car parks are guesses: nobody has laid shapes of this size yet. The Avenue is the largest, 136,970 triangles with its outside. If the morning is over after High Street, it stands on its own another day: nothing else waits for it. Best on a copy of the map, because they touch no script.

## Before Sunday, without Unreal
1. **Try the whole installation on copies.** Copy both folders to a new place and let `G2` and `T2` be those: `check`, then `do 1 2 3 4 5 6 7 8 9 10 11 --python ...`, `check`, `start_game.py G2 T2`. It takes ten minutes, touches neither the game nor the map, and shows whether your own scripts still are the ones I built on. Every line with STOPPED goes into `FOR_GITHUB_JOBS.md`, and I mend it.
2. **Look at the pictures** in `carparks/drum/look`, `carparks/high_street/look` and `carparks/avenue/look` beside what you have seen on Street View. What is wrong there costs a line from you, and no hour on Sunday.
3. **Ask him** what only he knows: does he want the shops dark after 18:45 (step 12), may people walk (step 13), and should High Street's barriers stand open although it is shut?

## If the screen stays black
1. Stop playing. In the Output Log look for the first `walk, fault`: it names the script.
2. Close Unreal, `python install_r4.py G T undo N` with the last step put in, `check`, `start_game.py`, open Unreal, play. It must be as before.
3. Still black? Then it isn't the last step: undo the others from the end, or put the two copied folders back.
4. Leave that step out, write the line of the log into `FOR_GITHUB_JOBS.md`, and go on with the next row: only 2 needs 1, 3 needs 2, 7 needs 6, and 13 needs 3.

If a script has been changed since 29 December, `do` stops and says in which line. If that change does no harm to the step, add `--anyway`; the place for the new line must still be found exactly once.

## If it is too slow
The cars cost most. `import traffic_r1 as T; print(T.status())` says how many milliseconds. Above 2 ms it leaves cars out by itself, evenly; `T.share(.6)` shows only six in ten, `T.share()` lets it choose again. If the graphics are the limit instead (more cars on the picture), the same line helps.

## What is left out on Sunday, and why
- **People who walk** (step 13): ready and tested, but held back, as he wished. The step brings the files; nobody is seen until somebody writes `show()`.
- **The player on foot** (`bench/people/player/out/fbx`, three outfits): as far as I can see in `7_walk_r7.py`, the walking game shows no figure today. If there is time left: his figure under the camera, seen from behind, `walk` while he goes, `run` with Left Shift, `stand` while he waits.
- **Moving buses on Saturday, Sunday and in the west:** not begun; the game's buses are recorded for Monday only. It waits for one recorded bus from the PC.
- `flows_r1.py`, `bus_r2.py`, `walk_route_r2.py`, `place_facts_r2.json`, the weekend's timetables: ready, but nothing in the game asks for them.
- The voices A and B: ready, C is the one he chose.
