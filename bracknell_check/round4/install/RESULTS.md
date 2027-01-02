# Job 37: everything into the game in one go (31 December 2026; steps 3 and 13 are of 1 January 2027, three faults mended on 2 January)

| file | what |
|---|---|
| `install_r4.py` | puts the finished jobs into the game, one step at a time, and takes them out again. Python 3.11, standard library only; step 1 calls a Python with numpy and scipy (`--python`) |
| `start_game.py` | runs the installed `walk_r7.py` for some seconds with a stand-in for Unreal and says whether the picture would stay black; with `--again` three games one after the other, as when Play is stopped and pressed again |
| `rough.py` | plays the installed game for fifty minutes in one minute, in an awkward way: pictures of 0 to 5 s, any key, every time of day, buses that come and go, a car with the sat-nav, Play stopped and pressed again some thirty times. It says what has given up |
| `test_install.py` | the tests below |
| `../SUNDAY.md` | the order for Sunday morning |

```
python install_r4.py <folder with the game's scripts> <folder with the traffic> list | do N | undo N | check
```
Thirteen steps, `list` tells what each one is, what it needs before it, what has to be done inside Unreal and what one should see. The order is 1 to 13. Step 3 brings recordings of its own now (job 46) and takes a minute instead of half an hour. Since 1 January in the evening none of them waits for the owner any more: step 12 (shop lamps) does what he asked for, shut at the real times, but most of the lamps stay on all night; and step 13 (people on the pavements, job 47) he left to us: last of all, and only the two at the bus stop first. It shows nobody by itself.

**How it protects the game**
- Before a step it looks at every script it changes: is it the one that was expected? Comments, spaces and line ends may differ, code not; then it stops and says in which line. `--anyway` goes on when somebody knows that the change does no harm.
- A line goes in only where its place is found exactly once, between two marks. `undo` takes the marked lines out and leaves later changes of others alone.
- Every file that it replaces or changes is kept first, with the date, in the folder `install_r4_kept` beside the game's scripts. If one file of a step can't be written, all of them go back.
- If a step is cut off half-way (the PC goes off, the window is closed), `list` and `check` say so, and `do N` once more takes out what is there and puts the step in from the start. The same for `undo`. Until 2 January `do` took such a step for finished; GitHub Copilot found that.
- The recordings of the cars (steps 2 and 3) are stored unpacked on the PC, in the same format and the same to the last byte: T reads a whole one, and unpacking took 190 to 260 ms. Now it is 12 to 100 ms. They need 354 MB there instead of 160.
- `check` also names a step that is older than the branch: it lacks a line that it brings now, or one of its files has a newer version. `undo`, then `do`.
- After a step all scripts are read by Python, all names that they use of each other are looked up, and a name that is given twice in `walk_r7.py` is refused: that made the black screen on 29 December.

**What it can't know:** the PC's folder. The test folder is built from `all_scripts/game` and the six scripts of `round4/pc_now`. If the PC has other versions, `check` and `do` say so before anything is changed. Nothing here ran in Unreal.

## The tests, run on 2 January 2027 with the final files: `python test_install.py`
```
1. all steps, one after the other
   before: 17 parts of the game are there, he was moved in 1020 of 1200 pictures, 0.90 ms a picture; 2 warnings (what the stand-in lacks): grass stopped: FileNotFoundError(#, 'No such file or directo; time of day and weather stopped: AttributeError("'NoneType'
   step  1 in: check all right; the game starts, moved 1020, 0.93 ms, new warnings: none; 1400, 32 vehicles shown (100 % of the cars, by itself), 0.25 ms a picture (average), 0 behind their clock
   step  2 in: check all right; the game starts, moved 1020, 1.30 ms, new warnings: none; 1400, 86 vehicles shown (100 % of the cars, by itself), 0.68 ms a picture (average), 0 behind their clock
   step  3 in: check all right; the game starts, moved 1020, 1.29 ms, new warnings: none; 1400, 86 vehicles shown (100 % of the cars, by itself), 0.69 ms a picture (average), 0 behind their clock
   step  4 in: check all right; the game starts, moved 1020, 1.37 ms, new warnings: none; 1400, 86 vehicles shown (100 % of the cars, by itself), 0.73 ms a picture (average), 0 behind their clock
   step  5 in: check all right; the game starts, moved 1020, 1.28 ms, new warnings: none; 1400, 86 vehicles shown (100 % of the cars, by itself), 0.69 ms a picture (average), 0 behind their clock
   step  6 in: check all right; the game starts, moved 1020, 1.32 ms, new warnings: none; 1400, 86 vehicles shown (100 % of the cars, by itself), 0.66 ms a picture (average), 0 behind their clock
   step  7 in: check all right; the game starts, moved 1020, 1.28 ms, new warnings: none; 1400, 86 vehicles shown (100 % of the cars, by itself), 0.71 ms a picture (average), 0 behind their clock
   step  8 in: check all right; the game starts, moved 1020, 1.35 ms, new warnings: none; 1400, 86 vehicles shown (100 % of the cars, by itself), 0.71 ms a picture (average), 0 behind their clock
   step  9 in: check all right; the game starts, moved 1020, 1.33 ms, new warnings: none; 1400, 86 vehicles shown (100 % of the cars, by itself), 0.74 ms a picture (average), 0 behind their clock
   step 10 in: check all right; the game starts, moved 1020, 1.31 ms, new warnings: none; 1400, 86 vehicles shown (100 % of the cars, by itself), 0.70 ms a picture (average), 0 behind their clock
   step 11 in: check all right; the game starts, moved 1020, 1.36 ms, new warnings: none; 1400, 86 vehicles shown (100 % of the cars, by itself), 0.72 ms a picture (average), 0 behind their clock
   step 12 in: check all right; the game starts, moved 1020, 1.41 ms, new warnings: none; 1400, 86 vehicles shown (100 % of the cars, by itself), 0.69 ms a picture (average), 0 behind their clock
   step 13 in: check all right; the game starts, moved 1020, 1.33 ms, new warnings: none; 1400, 86 vehicles shown (100 % of the cars, by itself), 0.71 ms a picture (average), 0 behind their clock
   the cars of the ten times of day are the same to the last byte; to unpack them takes 24 ms on average when T is pressed, as they lie on the branch 108 ms
   people are wanted, but nobody has been put into the map: the game goes on, moved 1020; it says: walkers_r#: no "Live walker" in this map, or walkers_assets.json is missing: bring_in() and prepare() in the editor, then save the map
   every step a second time: nothing changed: True
   the game's own lists: ['Cooke Rise', 'Beverley Road', 'Phoenix Rise']
   what the scripts ask of each other: 41 scripts are loaded by the game; names that one uses of another and that are not there: none
9. Play once more, and once more, without closing Unreal; the lights are put into the map after the first
   Play no. 1: 86 cars round him, 0 changes of a traffic light; grass stopped: FileNotFoundError(#, 'No such file or directory'); lights_r#: no actor "Live lights" in this map: run prepare() in the ed; time of day and weather stopped: AttributeError("'NoneType' object has; walkers_r#: no "Live walker" in this map, or walkers_assets.json is mi
   Play no. 2: 86 cars round him, 70 changes of a traffic light; grass stopped: FileNotFoundError(#, 'No such file or directory'); time of day and weather stopped: AttributeError("'NoneType' object has; walkers_r#: no "Live walker" in this map, or walkers_assets.json is mi
   Play no. 3: 86 cars round him, 70 changes of a traffic light; grass stopped: FileNotFoundError(#, 'No such file or directory'); time of day and weather stopped: AttributeError("'NoneType' object has; walkers_r#: no "Live walker" in this map, or walkers_assets.json is mi
6. the older tests on the scripts as they are installed now
   40 files of the game put where the tests look for theirs
   job 24, Q and the waits                    test_next.py                           all right   (288 s)
   jobs 21 and 22, walking about in buses     t_bus_r3.py 400                           nearest to anything solid, body: 3.0 cm from: seat (brack, at x -184 y -14 z 226 deck 0)   (81 s)
   jobs 23 and 33, where to?                  test_choose.py 60                      all right   (20 s)
   jobs 34 and 36, the sat-nav's voice        test_nav_voice.py 12 1                 OK   (5 s)
   job 35, the buses' voice                   test_bus_voice.py 80 1                 OK   (27 s)
   job 31, cars and buses                     test_buses.py ride same                all right   (269 s)
   job 29, cars                               test_r2.py                             all right   (141 s)
   jobs 30 and 46, lights                     test_lights.py 1730 0800 1400 0430 0540 1127 2020 2135 2210 2345 all right   (11 s)
   job 12, grass                              t_grass.py 80 5                        time a picture (without the first 100): grass_r1 0.1444 ms, grass_fast 0.1022 ms, 29 % less; the longest picture of a scene, in the middle: 1.51 and 1   (17 s)
   job 27, opening times                      test_open.py                           OK   (13 s)
   job 2, the railway's signals               test_signals.py rail_signals_fixed     clock_goes             pictures wrong       0, longest     0.00 s, lamps right at the end 2/8   (20 s)
7. each time of day as it is installed now, a minute at Twin Bridges
   04:30    41 cars past a line, 0 of them at red; behind their clock, half / 95 in 100 / most: 0.0 / 0.0 / 0.0 s; 0.31, 0.38 ms a picture, 95 in 100
   05:40   124 cars past a line, 0 of them at red; behind their clock, half / 95 in 100 / most: 0.0 / 0.0 / 0.0 s; 0.82, 0.97 ms a picture, 95 in 100
   08:00   137 cars past a line, 0 of them at red; behind their clock, half / 95 in 100 / most: 0.0 / 0.0 / 0.0 s; 1.63, 1.93 ms a picture, 95 in 100
   11:27   123 cars past a line, 0 of them at red; behind their clock, half / 95 in 100 / most: 0.0 / 0.0 / 0.0 s; 1.65, 1.97 ms a picture, 95 in 100
   14:00   129 cars past a line, 0 of them at red; behind their clock, half / 95 in 100 / most: 0.0 / 0.0 / 0.0 s; 1.61, 1.95 ms a picture, 95 in 100
   17:30   164 cars past a line, 0 of them at red; behind their clock, half / 95 in 100 / most: 0.0 / 0.0 / 0.0 s; 1.78, 2.11 ms a picture, 95 in 100
   20:20   119 cars past a line, 0 of them at red; behind their clock, half / 95 in 100 / most: 0.0 / 0.0 / 0.0 s; 0.77, 0.92 ms a picture, 95 in 100
   21:35    95 cars past a line, 0 of them at red; behind their clock, half / 95 in 100 / most: 0.0 / 0.0 / 0.0 s; 0.60, 0.72 ms a picture, 95 in 100
   22:10    71 cars past a line, 0 of them at red; behind their clock, half / 95 in 100 / most: 0.0 / 0.0 / 0.0 s; 0.44, 0.53 ms a picture, 95 in 100
   23:45    28 cars past a line, 0 of them at red; behind their clock, half / 95 in 100 / most: 0.0 / 0.0 / 0.0 s; 0.22, 0.27 ms a picture, 95 in 100
3. all out again, the last one first
   120 files, all as they were: True; nothing is in any more: check says 0
4. in and out at random, 80 runs
   600 times in, 380 out, 285 refused because of the order; in the end every file as it was
5. what it must refuse
   somebody has changed walk_r7.py                                walk_r7.py is not the one that was expected: the first difference is in line 50.  If that change is known and does no harm: --anyway
   somebody has changed traffic_r1.py                             traffic_r1.py is not the one that was expected: the first difference is in line 22.  Has somebody changed it?  Then the change has to go into the new one, too (--anyway puts the new one in as it is)
   the place for the line is there twice                          walk_r7.py: the place for a line was found 2 times instead of once: "except Exception as e: PLACES = None; unreal.log_warning('no list of places: %r' % e)"
   the place is not there                                         walk_r7.py: the place for a line was found 0 times instead of once: "except Exception as e: PLACES = None; unreal.log_warning('no list of places: %r' % e)"
   step 7 without step 6                                          step 6 has to be in before it: Tab in the car: where to? The sat-nav shows the way
   there is another choose_r1.py already                          there is another choose_r1.py in .../x/unreal_scripts_r16 already
   a part it stands on is missing                                 places_r1.py is missing in the game, and this step stands on it
   another net of roads                                           traffic_net.bin has 100 lanes, not 47853: none of the recordings here plays on it
   a new line gives KEYS a second time (29 December)              walk_r7.py would have a name twice that must be there only once: KEYS
   a new line that Python cannot read                             with the new lines Python could not read it any more: walk_r7.py: invalid syntax (walk_r7.py, line 255)
   the seventh of nine files cannot be written                    roads.json.gz could not be written (is Unreal still open?): [Errno 13] the file is open somewhere: '.../y/unreal_scripts_r16/roads.json.gz'.  Everything is as it was
   cut off after five of nine files, then undo                    every file as it was: True
   somebody changes another line of walk_r7.py, then undo         only the lines of the step go, his change stays
   check: a function that another script calls is gone            aboard_r1.py, line 83: near_buses_r1.near
   check: a script that cannot be read                            rain_r1.py: invalid syntax (rain_r1.py, line 5)
   check: KEYS twice in walk_r7.py                                walk_r7.py: KEYS
          the game itself then: ['walk, fault 1: TypeError("unsupported operand type(s) for +: \'dict\' and \'tuple\'")']
8. cut off half-way, then the same order once more
   139 cuts in 13 steps, 62 of them left the scripts half old and half new; afterwards every file was as it should be; check says so, too
all right   (1673 s)
```
**`python rough.py`, seeds 1 to 8, with every step in:** 229 games, 140,957 pictures, 31,416 journeys of buses, 234 times in a car, 89 waits skipped with Q, 30,378 changes of a light, 757 pieces of the sat-nav's voice, 54 of the buses'. Given up: nothing. Warnings from what the steps bring: none. The scripts need 1.1 to 1.3 ms in half of the pictures, and 205 to 250 ms in the longest one, when T is pressed (138 ms with the scripts that are on the PC now). The same session with the files as they were on 2 January at 4:00 ends with "given up: lights_r1" in its second game.

**A file that is missing, empty or cut in half** (14 data files, each in these three ways): the game goes on every time, and only the part that needs the file stops.

The two warnings at the beginning are there without any of my steps: the stand-in has no weather, and one file of the grass isn't on this branch. "No actor Live lights" goes when `prepare()` of step 2 has run in the editor. When people are wanted (step 13) but nobody has been put into the map, the game goes on without them. A test that has a limit in seconds may run a second time if this machine was busy; none had to.

FINISHED: job 37
