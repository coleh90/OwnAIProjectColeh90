# Sound benchmark: incomplete

Baseline profiled before optimization with `python3 bench.py original profile`, Python 3.12.3 on Linux. Unreal is a stand-in; Python 3.11 and the actual engine were unavailable.

| Scene | Mean ms | 99% ms | Worst ms | Engine calls |
|---|---:|---:|---:|---:|
| road | 0.0759 | 0.3912 | 20.774 | 66471 |
| train | 0.0692 | 0.3447 | 19.893 | 65818 |
| car | 0.0345 | 0.1815 | 19.941 | 42580 |
| bus | 0.0410 | 0.3071 | 19.505 | 37550 |
| room | 0.0448 | 0.1685 | 20.025 | 46688 |

With cProfile enabled, the road spends 0.049 s in `_follow`, 0.046 s in `_cars`, and 0.019 s in `_data` (self time). The train is similar. The car spends 0.018 s in `_engine`; the bus spends 0.022 s in `_at`; the room spends 0.031 s in `sound_r1._here` and 0.026 s in `_base`. Diary recording itself contributes overhead. These are measurements, not Unreal timings.

Choices: actual recorded bus and train paths are used; the room is a recorded shop footprint. The unavailable sound map is a synthetic fixed byte grid. The traffic actors, bus seat, audio assets, wall trace and clock are stand-ins. Each scene includes first-load cost; random seeds are fixed.

**Still open:** `sound_fast.py` is an unmodified copy of the current script, not an optimization. It has not been validated as a replacement. `compare.py`, fast measurements and diary comparisons remain to be written. The stand-in does not yet record automatic endings of one-shot sounds, and the 30% and worst-picture goals have not been evaluated. Do not install this copy.
