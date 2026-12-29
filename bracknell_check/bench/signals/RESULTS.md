# Job 14: the railway's signals

`python3 test_signals.py` (Python 3.12, stand-in `unreal.py`; not run in Unreal). A "wrong picture": a lamp shows yellow or green while the timetable says red, while a train is in its stretch, or while the clock can't be read.

```
timetable alone: 194 stretches looked at, 0 times not red with a train in it
--- rail_signals_r1
whole_day              pictures wrong     775, longest     0.40 s, lamps right at the end 8/8
jumps                  pictures wrong   54572, longest     2.34 s, lamps right at the end 8/8
midnight               pictures wrong       0, longest     0.00 s, lamps right at the end 8/8
sound_stops            pictures wrong   17956, longest   184.40 s, lamps right at the end 8/8
older_trains           pictures wrong     524, longest     0.40 s, lamps right at the end 8/8
actor_without_mesh     pictures wrong       0, longest     0.00 s, lamps right at the end 3/8   warnings 6
actor_dies             pictures wrong    8296, longest   184.40 s, lamps right at the end 5/8   warnings 6
paint_missing_red      pictures wrong  143182, longest  7159.10 s, lamps right at the end 5/8
paint_missing_yellow   pictures wrong      91, longest     0.40 s, lamps right at the end 6/8
paint_missing_green    pictures wrong      62, longest     0.40 s, lamps right at the end 6/8
play_again             pictures wrong       0, longest     0.00 s, lamps right at the end 4/8   warnings 6
clock_goes             pictures wrong    1200, longest    60.00 s, lamps right at the end 8/8
--- rail_signals_fixed
whole_day              pictures wrong       0, longest     0.00 s, lamps right at the end 8/8
jumps                  pictures wrong       0, longest     0.00 s, lamps right at the end 8/8
midnight               pictures wrong       0, longest     0.00 s, lamps right at the end 8/8
sound_stops            pictures wrong       0, longest     0.00 s, lamps right at the end 8/8
older_trains           pictures wrong       0, longest     0.00 s, lamps right at the end 8/8
actor_without_mesh     pictures wrong       0, longest     0.00 s, lamps right at the end 7/8
actor_dies             pictures wrong       0, longest     0.00 s, lamps right at the end 7/8   warnings 1
paint_missing_red      pictures wrong       0, longest     0.00 s, lamps right at the end 4/8
paint_missing_yellow   pictures wrong       0, longest     0.00 s, lamps right at the end 6/8
paint_missing_green    pictures wrong       0, longest     0.00 s, lamps right at the end 6/8
play_again             pictures wrong       0, longest     0.00 s, lamps right at the end 8/8
clock_goes             pictures wrong       0, longest     0.00 s, lamps right at the end 2/8
```
(Fewer than 8 "right" in the fixed version is meant: the missing actor, or lamps held at red.)

## Causes and mends (`rail_signals_fixed.py`)
- Looked only every 0.4 s: now every picture.
- Took the sound script's copy of the clock, which stands still if that script stops: reads the buses' player.
- Clock unreadable, or paint missing: shows red (with no red paint, lamps stay as built).
- One bad actor stopped all signals after six errors, frozen in their last colour: only that one is dropped.
- Play again has the same world name, so it kept dead actors: the world object is compared too.

## Limits
- Reading the player every picture is a few engine calls more; **cost not measured in Unreal**.
- Trains' places come from the signals' own timetable; the train file isn't in the repo. Train length is unknown. The stretch beyond the last signal each way (U624, D409) can't be checked. D532 is always red.
- `walk_r7.py` here does not call the signals at all. To use the mend, import `rail_signals_fixed` there.
- The older trains are taken to keep the same clock, as `5_trains_old_r1.py` says.

FINISHED: job 14
