# Job 37: everything into the game in one go (31 December 2026)

| file | what |
|---|---|
| `install_r4.py` | puts the finished jobs into the game, one step at a time, and takes them out again. Python 3.11, standard library only; steps 1 and 3 call a Python with numpy and scipy (`--python`) |
| `start_game.py` | runs the installed `walk_r7.py` for some seconds with a stand-in for Unreal and says whether the picture would stay black |
| `test_install.py` | the tests below |
| `../SUNDAY.md` | the order for Sunday morning |

```
python install_r4.py <folder with the game's scripts> <folder with the traffic> list | do N | undo N | check
```
Twelve steps, `list` tells what each one is, what it needs before it, what has to be done inside Unreal and what one should see. The order is 1, 2, 4 to 11, 3, 12.

**How it protects the game**
- Before a step it looks at every script it changes: is it the one that was expected? Comments, spaces and line ends may differ, code not; then it stops and says in which line. `--anyway` goes on when somebody knows that the change does no harm.
- A line goes in only where its place is found exactly once, between two marks. `undo` takes the marked lines out and leaves later changes of others alone.
- Every file that it replaces or changes is kept first, with the date, in the folder `install_r4_kept` beside the game's scripts. If one file of a step can't be written, all of them go back.
- After a step all scripts are read by Python, all names that they use of each other are looked up, and a name that is given twice in `walk_r7.py` is refused: that made the black screen on 29 December.

**What it can't know:** the PC's folder. The test folder is built from `all_scripts/game` and the six scripts of `round4/pc_now`. If the PC has other versions, `check` and `do` say so before anything is changed. Nothing here ran in Unreal.

## The tests, run on 31 December with the final files of jobs 29 to 36: `python test_install.py`
```
1. all steps, one after the other
   before: 17 parts of the game are there, he was moved in 1020 of 1200 pictures, 0.54 ms a picture; 2 warnings (what the stand-in lacks): grass stopped: FileNotFoundError(#, 'No such file or directo; time of day and weather stopped: AttributeError("'NoneType'
   step  1 in: check all right; the game starts, moved 1020, 0.48 ms, new warnings: none; 1400, 32 vehicles shown (100 % of the cars, by itself), 0.14 ms a picture (average), 0 behind their clock
   step  2 in: check all right; the game starts, moved 1020, 0.76 ms, new warnings: lights_r#: no actor "Live lights" in this map: run prepare() in the editor and save; 1400, 86 vehicles shown (100 % of the cars, by itself), 0.40 ms a picture (average), 0 behi
   step  4 in: check all right; the game starts, moved 1020, 0.77 ms, new warnings: none; 1400, 86 vehicles shown (100 % of the cars, by itself), 0.41 ms a picture (average), 0 behind their clock
   step  5 in: check all right; the game starts, moved 1020, 0.77 ms, new warnings: none; 1400, 86 vehicles shown (100 % of the cars, by itself), 0.41 ms a picture (average), 0 behind their clock
   step  6 in: check all right; the game starts, moved 1020, 0.78 ms, new warnings: none; 1400, 86 vehicles shown (100 % of the cars, by itself), 0.41 ms a picture (average), 0 behind their clock
   step  7 in: check all right; the game starts, moved 1020, 0.79 ms, new warnings: none; 1400, 86 vehicles shown (100 % of the cars, by itself), 0.41 ms a picture (average), 0 behind their clock
   step  8 in: check all right; the game starts, moved 1020, 0.80 ms, new warnings: none; 1400, 86 vehicles shown (100 % of the cars, by itself), 0.41 ms a picture (average), 0 behind their clock
   step  9 in: check all right; the game starts, moved 1020, 0.81 ms, new warnings: none; 1400, 86 vehicles shown (100 % of the cars, by itself), 0.43 ms a picture (average), 0 behind their clock
   step 10 in: check all right; the game starts, moved 1020, 0.79 ms, new warnings: none; 1400, 86 vehicles shown (100 % of the cars, by itself), 0.41 ms a picture (average), 0 behind their clock
   step 11 in: check all right; the game starts, moved 1020, 0.78 ms, new warnings: none; 1400, 86 vehicles shown (100 % of the cars, by itself), 0.41 ms a picture (average), 0 behind their clock
   step 12 in: check all right; the game starts, moved 1020, 0.86 ms, new warnings: none; 1400, 86 vehicles shown (100 % of the cars, by itself), 0.42 ms a picture (average), 0 behind their clock
   every step a second time: nothing changed: True
   the game's own lists: ['Cooke Rise', 'Beverley Road', 'Phoenix Rise']
   what the scripts ask of each other: 40 scripts are loaded by the game; names that one uses of another and that are not there: none
6. the older tests on the scripts as they are installed now
   33 files of the game put where the tests look for theirs
   job 24, Q and the waits                    test_next.py                           all right   (173 s)
   jobs 21 and 22, walking about in buses     t_bus_r3.py 400                           nearest to anything solid, body: 3.0 cm from: seat (brack, at x -184 y -14 z 226 deck 0)   (43 s)
   jobs 23 and 33, where to?                  test_choose.py 60                      all right   (10 s)
   jobs 34 and 36, the sat-nav's voice        test_nav_voice.py 12 1                 OK   (2 s)
   job 35, the buses' voice                   test_bus_voice.py 80 1                 OK   (16 s)
   job 31, cars and buses                     test_buses.py ride same                all right   (154 s)
   job 29, cars                               test_r2.py                             all right   (87 s)
   job 30, lights                             test_lights.py 1730                    all right   (4 s)
   job 12, grass                              t_grass.py 80 5                        time a picture (without the first 100): grass_r1 0.0734 ms, grass_fast 0.0592 ms, 19 % less; the longest picture of a scene, in the middle: 0.76 and 1   (10 s)
   job 27, opening times                      test_open.py                           OK   (4 s)
   job 2, the railway's signals               test_signals.py rail_signals_fixed     clock_goes             pictures wrong       0, longest     0.00 s, lamps right at the end 2/8   (11 s)
3. all out again, the last one first
   120 files, all as they were: True; nothing is in any more: check says 0
4. in and out at random, 80 runs
   664 times in, 442 out, 153 refused because of the order; in the end every file as it was
5. what it must refuse
   somebody has changed walk_r7.py                                walk_r7.py is not the one that was expected: the first difference is in line 50.  If that change is known and does no harm: --anyway
   somebody has changed traffic_r1.py                             traffic_r1.py is not the one that was expected: the first difference is in line 22.  Has somebody changed it?  Then the change has to go into the new one, too (--anyway puts the new one in as it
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

all right   (760 s)
```
The two warnings at the beginning are there without any of my steps: the stand-in has no weather, and one file of the grass isn't on this branch. "No actor Live lights" goes when `prepare()` of step 2 has run in the editor. A test that has a limit in seconds may run a second time if this machine was busy; none had to.

FINISHED: job 37
