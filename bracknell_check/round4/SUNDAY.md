# Sunday 3 January: putting it all in, one row after the other

For the Claude at the PC. Brought up to date on 1 January in the evening, after jobs 43 to 50, your decisions in `TASKS.md` and the owner's three answers, and on 2 January in the morning after a second look at the scripts. **That look found three faults, in the installer and in steps 2, 8 and 13, all mended: pull first** (top of `HANDOVER.md`). Each step goes in with one line, and comes out again with one line. **Nothing here has run in Unreal yet**, only with a stand-in, so start the game after every row and look before you go on.

**Sunday is on:** the owner has said yes to the seven fixes, to this list and to the car parks that are ready, provided his PC is on. "Before Sunday" below is worth doing on Saturday.

**His three answers of 1 January, 17:32** (nothing waits for him any more):
1. *The shops:* shut at their real times, but most lights stay on, above all in supermarkets, where the staff work into the night. That is step 12 now, in the row with 9 to 11.
2. *People on the pavements:* he left it to us. Yes, but last, and only the two at the bus stop first: last row of the table.
3. *High Street:* barriers down, boarding on the outside. It is built; the row for High Street says which pieces show.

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
| 10:20 | A | `do 2` lights that change, fuller roads at 8:00, 14:00 and 17:30 | `prepare()` as printed, save the map | T until 17:30, Twin Bridges: cars stop at red and go at green. **Then Esc, and play again: do the lights still change?** T halts the picture for 0.2 to 0.3 s, once a press. Is it still 60 pictures a second? If not: "If it is too slow" below |
| 10:40 | A | `do 3` the seven other times of day, now with as many cars as counted and with lights, too (job 46; only copies files) | nothing | T until 21:35, Twin Bridges: the lights change, the few cars stop at red |
| 10:45 | A | `do 4` Q at stops | nothing | Q on a platform, twice: the train comes in |
| 10:55 | B | `do 5` walking about in buses | nothing | B at a stop, W: do his feet stand on the bus's floor, on the stairs, too? |
| 11:05 | B | `do 6` where to? | nothing | in a car, Tab, Coral Reef: the way on the screen in the dashboard |
| 11:15 | B | `do 7 8` voices | `prepare()` twice, as printed: 1,720 short sounds, 10 to 15 minutes | drive with the sat-nav, then ride a bus: does one hear both over the motor? T while the bus speaks: does the next bus speak again? |
| 11:40 | A | **the drum's place:** the made-up house and your slatted block go, and the ground under the new floors (20 min) | the outline in `openings.json`: 63.9 m or lower, 61 m inside the round tower | |
| 12:00 | A | **the drum,** `bench/carparks/drum/RESULTS.md` | 16 pieces, with `slats`, `hedge` and `feet`, without `blinds`; collision from the triangles; lamps glow; no parked cars | from the roundabout on Skimped Hill Lane: does it stand on the ground all round? Its heights are measured now, by the laser survey of 2020. Drive up through the decks and down by the tower |
| 12:30 | A | **High Street's place:** the old outside with its windows, doors and parked cars, and the ground under it (20 min) | 70.6 m or lower inside the outline, 69.1 m under the way out; the footbridges stay, at 78.02 and 76.62 m | |
| 12:50 | A | **High Street,** `bench/carparks/high_street/RESULTS.md` (job 48 is in) | 14 pieces, inside and outside; masks for `grille`, `bars` and `fin`, pictures for `waffle`. **It is shut: `closed` (the boarding) and `arms_down` show, `arms_up` is hidden, no parked cars, `lamp` doesn't glow** | from The Ring: the two teal-green towers, the green sheets between them, the arch, the boarding round it. Then the small road in the north: boards before the whole way out. He can't get in, by car or on foot |
| 13:20 | B | **The Avenue's place:** the old outside with slats, bands, drum and stair heads, the made-up inside if there is one, and the ground under it (20 min) | 68.1 m or lower inside the outline; the shops on The Avenue and the department store stay | |
| 13:40 | B | **The Avenue,** `bench/carparks/avenue/RESULTS.md` (job 50 is in) | two files at the same place, 13 and 11 pieces; pictures for `timber` and `ivy`, a mask for `grille`; `cars.json` for the parked cars; `arms_up` shows, `arms_down` is hidden. Then close the top deck's south edge over the shops, its corners are in `openings.json` | from Millennium Way: four tiers of planks that climb with the ramps, the planted walls with white braces. Then in at the north-east corner, up by five ramps, round the top deck and down the western ones |
| after that | C | `do 9 10 11 12` grass, street names, a hitch less, shops shut at their real times | nothing | run over a meadow: the grass stays round him. Y in Quelm Park: Cooke Rise. The Lexicon at 17:30: every shop lit; at 20:20: most still lit, some low, a few dark |
| | C | the old 458 inside: `bench/train458/NOTES_r2.md` (20 min) | the importer that is there; copies of the old folder first | 65 cm of way between the seats, through the open gangway to the next coach; the light in the corners |
| | C | eleven drivers, and the player in his own car (30 min): `bench/people/RESULTS.md`, then `rocketbox/out/drivers.json.gz` (three, the best), `r2/out/drivers.json.gz` (eight), `player/out/drivers.json.gz` | new meshes at `steering.middle` of each kind, body material two-sided, today's dolls hidden | from the pavement: hands on the wheel, nobody in the seat's back or the roof, no holes at collars and cuffs |
| the very last | C | `do 13` people (job 47, about an hour): only the two at the bus stop | `bring_in()`, materials, `prepare()`, save the map, as printed | `show('two')`, then P: two people at the bus stop in Crown Wood. Everybody else, `show('all')`, on another day, if these two look right |

The times of the three car parks are guesses: nobody has laid shapes of this size yet. The Avenue is the largest, 136,970 triangles with its outside. If the morning is over after High Street, it stands on its own another day: nothing else waits for it. Best on a copy of the map, because they touch no script.

## Before Sunday, without Unreal
1. **Try the whole installation on copies.** Copy both folders to a new place and let `G2` and `T2` be those: `check`, then `do 1 2 3 4 5 6 7 8 9 10 11 12 13 --python ...`, `check`, `start_game.py G2 T2`, and `rough.py G2 T2`: fifty minutes of play in one minute, with long pictures, any key, every time of day, and Play stopped and pressed again; it must say "given up: nothing" and "faults ...: none". It takes ten minutes, touches neither the game nor the map, and shows whether your own scripts still are the ones I built on. Every line with STOPPED goes into `FOR_GITHUB_JOBS.md`, and I mend it.
2. **Look at the pictures** in `carparks/drum/look`, `carparks/high_street/look` and `carparks/avenue/look` beside what you have seen on Street View. What is wrong there costs a line from you, and no hour on Sunday.
3. **Princess Square's inside** is job 51, begun on 1 January in the evening because he asked for it. It isn't for Sunday. What I need from you for it stands in `HANDOVER.md`.

## If the screen stays black
1. Stop playing. In the Output Log look for the first `walk, fault`: it names the script.
2. Close Unreal, `python install_r4.py G T undo N` with the last step put in, `check`, `start_game.py`, open Unreal, play. It must be as before.
3. Still black? Then it isn't the last step: undo the others from the end, or put the two copied folders back.
4. Leave that step out, write the line of the log into `FOR_GITHUB_JOBS.md`, and go on with the next row: only 2 needs 1, 3 needs 2, 7 needs 6, and 13 needs 3.

If a script has been changed since 29 December, `do` stops and says in which line. If that change does no harm to the step, add `--anyway`; the place for the new line must still be found exactly once.

## If it is too slow
The cars cost most. `import traffic_r1 as T; print(T.status())` says how many milliseconds. Above 2 ms it leaves cars out by itself, evenly; `T.share(.6)` shows only six in ten, `T.share()` lets it choose again. If the graphics are the limit instead (more cars on the picture), the same line helps.

## What is left out on Sunday, and why
- **Everybody on the pavements:** ready and tested, but only after the two at the bus stop have shown that the figures are good enough, and after all three car parks stand: they change the ground and what is in the way, so `look_over()` comes after them.
- **The player on foot** (`bench/people/player/out/fbx`, three outfits): as far as I can see in `7_walk_r7.py`, the walking game shows no figure today. If there is time left: his figure under the camera, seen from behind, `walk` while he goes, `run` with Left Shift, `stand` while he waits.
- **Moving buses on Saturday, Sunday and in the west:** not begun; the game's buses are recorded for Monday only. It waits for one recorded bus from the PC.
- `flows_r1.py`, `bus_r2.py`, `walk_route_r2.py`, `place_facts_r2.json`, the weekend's timetables: ready, but nothing in the game asks for them.
- The voices A and B: ready, C is the one he chose.
