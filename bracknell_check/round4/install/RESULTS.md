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

## The tests, run on 1 January 2027 with the final files of jobs 29 to 47: `python test_install.py`
```
1. all steps, one after the other
   before: 17 parts of the game are there, he was moved in 1020 of 1200 pictures, 0.63 ms a picture; 2 warnings (what the stand-in lacks): grass stopped: FileNotFoundError(#, 'No such file or directo; time of day and weather stopped: AttributeError("'NoneType' 
   step  1 in: check all right; the game starts, moved 1020, 0.71 ms, new warnings: none; 1400, 32 vehicles shown (100 % of the cars, by itself), 0.24 ms a picture (average), 0 behind their clock
   step  2 in: check all right; the game starts, moved 1020, 0.86 ms, new warnings: lights_r#: no actor "Live lights" in this map: run prepare() in the editor and save; 1400, 86 vehicles shown (100 % of the cars, by itself), 0.40 ms a picture (average), 0 behind their clock
   step  3 in: check all right; the game starts, moved 1020, 1.03 ms, new warnings: none; 1400, 86 vehicles shown (100 % of the cars, by itself), 0.61 ms a picture (average), 0 behind their clock
   step  4 in: check all right; the game starts, moved 1020, 0.89 ms, new warnings: none; 1400, 86 vehicles shown (100 % of the cars, by itself), 0.40 ms a picture (average), 0 behind their clock
   step  5 in: check all right; the game starts, moved 1020, 0.86 ms, new warnings: none; 1400, 86 vehicles shown (100 % of the cars, by itself), 0.40 ms a picture (average), 0 behind their clock
   step  6 in: check all right; the game starts, moved 1020, 0.88 ms, new warnings: none; 1400, 86 vehicles shown (100 % of the cars, by itself), 0.40 ms a picture (average), 0 behind their clock
   step  7 in: check all right; the game starts, moved 1020, 0.94 ms, new warnings: none; 1400, 86 vehicles shown (100 % of the cars, by itself), 0.48 ms a picture (average), 0 behind their clock
   step  8 in: check all right; the game starts, moved 1020, 0.87 ms, new warnings: none; 1400, 86 vehicles shown (100 % of the cars, by itself), 0.39 ms a picture (average), 0 behind their clock
   step  9 in: check all right; the game starts, moved 1020, 0.88 ms, new warnings: none; 1400, 86 vehicles shown (100 % of the cars, by itself), 0.40 ms a picture (average), 0 behind their clock
   step 10 in: check all right; the game starts, moved 1020, 0.88 ms, new warnings: none; 1400, 86 vehicles shown (100 % of the cars, by itself), 0.41 ms a picture (average), 0 behind their clock
   step 11 in: check all right; the game starts, moved 1020, 0.86 ms, new warnings: none; 1400, 86 vehicles shown (100 % of the cars, by itself), 0.41 ms a picture (average), 0 behind their clock
   step 12 in: check all right; the game starts, moved 1020, 0.86 ms, new warnings: none; 1400, 86 vehicles shown (100 % of the cars, by itself), 0.40 ms a picture (average), 0 behind their clock
   step 13 in: check all right; the game starts, moved 1020, 0.89 ms, new warnings: none; 1400, 86 vehicles shown (100 % of the cars, by itself), 0.40 ms a picture (average), 0 behind their clock
   people are wanted, but nobody has been put into the map: the game goes on, moved 1020; it says: walkers_r#: no "Live walker" in this map, or walkers_assets.json is missing: bring_in() and prepare() in the editor, then save the map
   every step a second time: nothing changed: True
   the game's own lists: ['Cooke Rise', 'Beverley Road', 'Phoenix Rise']
   what the scripts ask of each other: 41 scripts are loaded by the game; names that one uses of another and that are not there: none
6. the older tests on the scripts as they are installed now
   40 files of the game put where the tests look for theirs
   job 24, Q and the waits                    test_next.py                           all right   (229 s)
   jobs 21 and 22, walking about in buses     t_bus_r3.py 400                           nearest to anything solid, body: 3.0 cm from: seat (brack, at x -184 y -14 z 226 deck 0)   (92 s)
   jobs 23 and 33, where to?                  test_choose.py 60                      all right   (13 s)
   jobs 34 and 36, the sat-nav's voice        test_nav_voice.py 12 1                 OK   (3 s)
   job 35, the buses' voice                   test_bus_voice.py 80 1                 OK   (18 s)
   job 31, cars and buses                     test_buses.py ride same                all right   (170 s)
   job 29, cars                               test_r2.py                             all right   (93 s)
   jobs 30 and 46, lights                     test_lights.py 1730 0800 1400 0430 0540 1127 2020 2135 2210 2345 all right   (8 s)
   job 12, grass                              t_grass.py 80 5                        time a picture (without the first 100): grass_r1 0.1005 ms, grass_fast 0.0714 ms, 29 % less; the longest picture of a scene, in the middle: 1.07 and 1   (13 s)
   job 27, opening times                      test_open.py                           OK   (5 s)
   job 2, the railway's signals               test_signals.py rail_signals_fixed     clock_goes             pictures wrong       0, longest     0.00 s, lamps right at the end 2/8   (14 s)
7. each time of day as it is installed now, a minute at Twin Bridges
   04:30    41 cars past a line, 0 of them at red; behind their clock, half / 95 in 100 / most: 0.0 / 0.0 / 0.0 s; 0.22, 0.25 ms a picture, 95 in 100
   05:40   124 cars past a line, 0 of them at red; behind their clock, half / 95 in 100 / most: 0.0 / 0.0 / 0.0 s; 0.53, 0.62 ms a picture, 95 in 100
   08:00   138 cars past a line, 0 of them at red; behind their clock, half / 95 in 100 / most: 0.0 / 0.0 / 0.0 s; 0.96, 1.11 ms a picture, 95 in 100
   11:27   123 cars past a line, 0 of them at red; behind their clock, half / 95 in 100 / most: 0.0 / 0.0 / 0.0 s; 1.04, 1.47 ms a picture, 95 in 100
   14:00   130 cars past a line, 0 of them at red; behind their clock, half / 95 in 100 / most: 0.0 / 0.0 / 0.0 s; 1.03, 1.25 ms a picture, 95 in 100
   17:30   165 cars past a line, 0 of them at red; behind their clock, half / 95 in 100 / most: 0.0 / 0.0 / 0.0 s; 1.10, 1.44 ms a picture, 95 in 100
   20:20   119 cars past a line, 0 of them at red; behind their clock, half / 95 in 100 / most: 0.0 / 0.0 / 0.0 s; 0.51, 0.58 ms a picture, 95 in 100
   21:35    95 cars past a line, 0 of them at red; behind their clock, half / 95 in 100 / most: 0.0 / 0.0 / 0.0 s; 0.39, 0.46 ms a picture, 95 in 100
   22:10    71 cars past a line, 0 of them at red; behind their clock, half / 95 in 100 / most: 0.0 / 0.0 / 0.0 s; 0.28, 0.33 ms a picture, 95 in 100
   23:45    28 cars past a line, 0 of them at red; behind their clock, half / 95 in 100 / most: 0.0 / 0.0 / 0.0 s; 0.16, 0.18 ms a picture, 95 in 100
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
all right   (1009 s)
```
The two warnings at the beginning are there without any of my steps: the stand-in has no weather, and one file of the grass isn't on this branch. "No actor Live lights" goes when `prepare()` of step 2 has run in the editor. When people are wanted (step 13) but nobody has been put into the map, the game goes on without them. A test that has a limit in seconds may run a second time if this machine was busy; none had to.

FINISHED: job 37
