# Job B: sound for less time

**Stopped on 2 January 2027: measured, and there is nothing to gain.** Copilot built the bench (pull request 2) and measured today's script; I ran it again with Python 3.11 and got the same calls into the engine, to the last one. `tick` needs 0.024 to 0.043 ms on average in the five places, and 0.11 to 0.23 ms at most in 99 of 100 pictures. A picture has 16.7 ms, so 30 % less would save about 0.01 ms. The only long picture is the very first of a game, 27 to 60 ms, when the script reads its files and the screen is still black. Please don't go on with it. What follows is the job as it was.

**Your folder:** `bracknell_check/copilot/b_sound/`

`bracknell_check/round4/pc_now/sound_r2.py` decides in every picture what the player hears: buses, cars that pass, trains, station announcements, water, rooms. It is the version that runs in the game today; don't use the two older copies. Its data lies in `bracknell_check/bench/sound/sound2/`. It stands on `sound_r1.py` (in `bracknell_check/all_scripts/game/`) and reads the tables of the scripts that move the traffic (`S` of `traffic_r1`, `ride_r1` and others).

## What to make
1. **`unreal.py`**, a stand-in with only the calls that `sound_r1` and `sound_r2` use. It counts them and keeps a diary: which sound began, at which second, how loud, at what pitch, from where, and when it ended. `bench/sound/hints_fake_ue.py` shows how somebody did it before; its paths don't exist here.
2. **`bench.py`**: five places, 120 s each at 60 pictures a second, always the same random numbers: beside a busy road, on a platform while a train comes in and leaves, in a moving car, on a bus, in a room. The output: mean, 99 % and worst time of `tick` in milliseconds, and the number of calls into the engine.
3. **`sound_fast.py`**, which takes the place of `sound_r2.py` without any other change: the same `tick`, `forget`, `prepare`, `status`, `quiet`, `sits` and `S`.
4. **`compare.py`**: runs both through the five places and compares the diaries. The same sounds, each begun and ended at the same moment to 0.1 s, as loud to 0.5 dB at every moment.

## Goals
- `tick` needs at least 30 % less time on average in at least four of the five places, and its worst picture is no worse than before.
- `compare.py` finds no difference beyond the limits above.
- Standard library only, Python 3.11.

Measure first, with `cProfile`, and write down where the time goes before you change anything. If 30 % can't be had without changing what one hears, stop at what can be had and say so with the numbers.

## Finished when
`RESULTS.md` has the table of both versions in the five places and the output of `compare.py`.
