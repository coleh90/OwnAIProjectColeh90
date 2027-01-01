Job 12: grass for less time

`python3 bench.py grass_r1` and `python3 bench.py grass_fast` (ms of Python per frame, 60 frames a second, stand-in):

| | grass_r1 | grass_fast | less |
|---|---|---|---|
| walk | 0.0250 | 0.0168 | 33 % |
| run | 0.0519 | 0.0209 | 60 % |
| drive 30 mph | 0.1014 | 0.0301 | 70 % |
| fly | 0.3712 | 0.0865 | 77 % |

`python3 compare.py` (both side by side, also with jumps and grass switched off and on):

```
walk            3600 frames: 0 near cells missing, 0 frames where anything differs
run             3600 frames: 0 near cells missing, 0 frames where anything differs
drive 30 mph    3600 frames: 0 near cells missing, 0 frames where anything differs
fly             3600 frames: 0 near cells missing, 0 frames where anything differs
jumps 0 to 3    3000 frames each: 0 near cells missing, 0 frames where anything differs
```

What changed (only the planning): which cells change with a step of the eye is worked out once and remembered; only those are looked at.

Choices and limits:
- The rings and pictures are made up: the real `rings.json` is not in the repo.
- Unreal's own time for moving and showing cells is not measured and is the same: the same calls are made.
- The remembered tables cost some memory, more the longer one plays, but the number of different steps is small.

FINISHED: job 12
