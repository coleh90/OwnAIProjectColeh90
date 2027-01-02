# Results

Python 3.12.3 on Linux; Python 3.11 and Unreal on Windows were not available.

`python3 finding_1.py`:

```text
retry says already installed: True
timetable missing: True ; walk hook installed: False
exit: 1
```

The test interrupts the real installer immediately before its second target write, then reconstructs its state as after a process restart.

Existing suites were run in an isolated copy with Python 3.12 and the listed test dependencies; times include no real Unreal calls:

```text
round4/install: test_install.py quick
  13 steps installed and undone; 120 files restored; 8 random runs
  all right (134 s)
bench/traffic/full: test_share.py 1730 same
  traffic_r4.py with all cars, and traffic_r3.py: 160 cars shown, faults 0, pictures that differ: 0 of 720
  all right
bench/traffic/lights: test_lights.py 0800
  54 crossings: 108 looks; clock moved on by half an hour: 1 jump
  all right
bench/walkers: test_walkers.py 2135
  68 actors; 0 of 205 people left out; 84 went around a post, 0 still touched it
  all right (30 s)
bench/open: test_open.py
  every minute of the week, 2842560 questions: the same as the plain reading
  through midnight nothing changes
  OK
```

`test_next.py stops 30` and `t_bus_r3.py 100 0 1` were stopped before completion; no outcome is claimed for either. Rows 7-9 were not run.
