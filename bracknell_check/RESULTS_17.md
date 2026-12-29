# Job 17: one command for everything (`run_all.py`)

`python3 run_all.py` runs 23 benches and tests, four at a time, and prints one table: name, passed, seconds, what changed since the last run (from `last.json`) and the last line of output. `python3 run_all.py cars nav` runs only the rows whose names contain those words; the other rows in last.json are kept.

How a row passes: the command exits with code 0 and, where a row names a word ("OK", "FINE"), that word appears in its last 15 lines. The slow tests run on part of their trips to stay well under 10 minutes; the row name says "part". The full runs are in each job's RESULTS.md.

It needs numpy, Pillow and shapely (`pip install numpy pillow shapely`). shapely is used by bench/cars, and without it the four car rows fail at import.

The run on 29 December (the "since the last run" column compares with an earlier run of only the car rows):

```
name                         passed seconds  since the last run             last line
1 route (part: 5 starts)     yes       30.6  new                            start 4 done
2 traffic compare            yes       11.7  new                            OK
2 traffic bench              yes       11.1  new                            done
3 cars fuzz (part: 300)      yes       57.5  time +42%                        moves by itself                               0 drives
3 cars dt                    yes        3.4  last line changed                 per tick: 0.22 ms of Python here, calls {'get_time_seconds': 1, 'is_input_key_down': 11
3 cars crash                 yes       57.3  same                           mini at 110 pictures a second: 0.4 km in ten minutes, most 20 mph, touching 38 % of the ti
3 cars misc                  yes        2.4  same                                pulls away to 11 mph in 3 s
5 voice (part: 100)          yes        7.0  new                            seconds of warning: 1st 0.2, middle 19.4
6 walk (part: 10 starts)     yes       31.7  new                            OK
7 buses                      yes        2.3  new                            OK
8 place facts                yes        8.8  new                            Waitrose, inside                              car 2.7 min slower than walking 1.7 min to T
9 aboard fuzz (part: 1000)   yes       27.8  new                            aboard_fixed: 1000 scenes, 0 faults
9 walk t701                  yes        0.7  new                            ten minutes: got out 3 times, biggest step 25 cm in one picture, faults [] False
9 walk t458                  yes        0.7  new                            ten minutes: got out 0 times, biggest step 25 cm in one picture, faults [] False
9 walk t165B                 yes        0.6  new                            ten minutes: got out 1 times, biggest step 21 cm in one picture, faults [] False
10 bus lion                  yes        0.2  new                            FINE lion
10 bus south                 yes        0.1  new                            FINE south
10 bus brack                 yes        0.1  new                            FINE brack
11 seam                      yes        0.3  new                            big one: 200000 vertices in 0.08 s (goal under 2)
12 grass compare             yes       34.6  new                            jumps 3         3000 frames: 0 near cells missing, 0 frames where anything differs
14 signals                   yes       13.8  new                            clock_goes             pictures wrong       0, longest     0.00 s, lamps right at the end 
16 check names               yes        0.7  new                            8 files, 10 to look at
19 nav (part: 12 drives)     yes       73.7  new                            OK

23 of 23 passed in 143 s (4 at a time)
```

Side effect: some tests write their own outputs again: `satnav/long_ways_back.txt`, `nav/look_*.png` (the part run makes other pictures) and `cars/work/`. After a run, `git checkout -- bench` brings back the committed ones.

Not included: job 4 (`import_scripts/FINDINGS.md` is a read-through with nothing to run), job 13 (left out), job 15 (a document; `python3 scripts_guide.py` rebuilds its generated part) and job 20 (web search).

FINISHED: job 17
