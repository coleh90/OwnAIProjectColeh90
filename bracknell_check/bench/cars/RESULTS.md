# Job 3: car fuzz

**Result:** one kind of fault found (the car ends up more than 3 cm inside a wall), with three causes. 45 of 2,000 drives before, 8 after. **Not fully cured:** the 8 left all have the game's deliberately shrunk "wedged" box (below).

No exceptions, bad numbers, stuck cars, jumps, over-speed, self-movement, or depth in parked cars or posts were found.

## Fuzz output (2,000 drives, seeds 1000-2999, about 7 minutes)

```
drive_r1.py: 2000 drives of 30 s, seeds 1000 to 2999, 45 with a fault
  deeper than 3 cm in a wall                   45 drives   seeds 1012 1022 1149 1222 1277 1299 1447 1482
drive_fixed.py: 2000 drives of 30 s, seeds 1000 to 2999, 8 with a fault
  deeper than 3 cm in a wall                    8 drives   seeds 1498 1502 1592 1618 1893 2140 2494 2557
```
(all other fault lines: 0 drives)

## The three causes, each with a short drive

Walls are (x cm, y cm, angle rad, half length, half thickness). Car starts at 0, 0 heading along x. Exact frame times come from the seed: `fuzz.shrink(seed, 'wall')`. These are the shortest my shrinker found, not proven shortest.

1. **A dab on the brake counts as "tried backwards".** W, S, W into a wall and the car is called wedged: its box shrinks although reverse never engaged. Seed 2512: estate, wet, hill; wall (947.8, -375.3, 2.436, 852.7, 13.39); W 0.86 s, S 0.43 s, W 1.57 s. 3.3 cm then; 30.1 cm over the whole drive.
2. **The box keeps shrinking while the car moves** (seen down to 0.68, 61.6 cm deep, with only cure 1 applied). Seed 1592: mpv, hill; wall (149.8, -363.2, 0.0715, 1140, 19.98); W+A 0.89, W 0.72, W 0.52, W+D 1.21, S 1.38, S+D 0.74, S 1.02, S+D 1.30 s.
3. **One corner moves out, another swings in.** Touching a wall, a move is allowed if the contact point moves away. Seed 1277: hatch, flat; wall (-1327, -1861, 0.174, 807.9, 10.03); A 0.83, W+A 3.67, S+D 0.28, D 1.33 s (3.6 cm).

## The fix (`drive_fixed.py`, compare with `diff drive_r1.py drive_fixed.py`)

1. "Wedged" needs the throttle or reverse really pushing (over half).
2. While moving, the shrunk box may only grow back.
3. After a wall contact, a new position more than 1% of the box into the wall is refused (new `_digs`).

## What is left, and a choice for you

The 8 remaining: the game shrinks the box on purpose when wedged, which lets the body up to 32.6 cm into a wall (seed 2140). Shortest found, seed 1893: panelvan, flat, wet; walls (-708.3, -554.7, 3.12, 474.4, 24.89) (-392.9, -43.14, 1.823, 604, 10.09) (-544.8, -300.8, 2.022, 998.8, 23.8); W+A 1.45, W 0.57, S+Space 0.66, S 0.43, S 3.16, D 0.97, W+A 3.12, W 1.16, W+A 1.16, W+D 0.68, S+D 0.80 s.

A trial with that rescue removed (causes 1 and 2 gone, before cure 3) had 6 faults instead of 14 and no stuck cars. I kept the rescue, because real town collision may wedge a car in ways my flat walls can't.

## Limits

- Run on stand-in geometry, **not in Unreal**. Cure 3 relies on Unreal's zero-length box trace reporting an overlap: **not sure**, check in the editor.
- Depth is measured against the box the game itself checks (length/2-5, width/2-4 cm for walls), leaning with the ground. The full body can be about 5 cm deeper.
- "Cannot get away" was tested when stood against something for over 1 s, and at the end of each drive.

## Test output, drive_r1.py (before)

`python3 dt.py new flat hatch`

```
hatch 0-60 mph 10.8 s (class 10.8), top 112 mph (class 112), backwards 12 mph | braking m: {20: '6.8 (Code 6)', 30: '14.7 (Code 14)', 40: '25.5 (Code 24)', 50: '39.2 (Code 38)', 60: '55.7 (Code 55)', 70: '74.8 (Code 75)'} | dip -1.4 deg | circle between kerbs 10.2 m (class 10.2) | turn at 20 mph: 112 deg in 2.5 s, sideways 7.3 m/s2, lean -3.1 deg, steering 13.8 deg
   per tick: 0.21 ms of Python here
```

`python3 crash.py new`

```
hatch at 60 pictures a second: 0.3 km in ten minutes, most 22 mph, touching 47 % of the time, deepest 2.2 cm inside something, longest in one place 33 s, jumps 0, Python 0.263 ms a picture
panelvan at 45 pictures a second: 0.5 km in ten minutes, most 18 mph, touching 33 % of the time, deepest 2.2 cm inside something, longest in one place 32 s, jumps 0, Python 0.259 ms a picture
saloon at 30 pictures a second: 0.5 km in ten minutes, most 48 mph, touching 44 % of the time, deepest 2.2 cm inside something, longest in one place 36 s, jumps 0, Python 0.276 ms a picture
mini at 110 pictures a second: 0.4 km in ten minutes, most 20 mph, touching 38 % of the time, deepest 2.2 cm inside something, longest in one place 16 s, jumps 0, Python 0.248 ms a picture
```

`python3 misc.py`

```
   25 pictures a second: ends at 100.9, 10.2 m, heading -120.4, -9.2 mph, gear 0
   60 pictures a second: ends at 98.2, 9.8 m, heading -123.7, -8.8 mph, gear 0
  144 pictures a second: ends at 97.6, 9.7 m, heading -124.8, -8.7 mph, gear 0
  gears going up (s, gear, mph, revs): [(0.0, 0, 0, 0.8), (4.3, 1, 28, 5.0), (8.3, 2, 50, 5.2), (17.4, 3, 78, 5.3)]
  and down: [(0.0, 3, 83, 4.2), (0.5, 4, 78, 3.9), (1.0, 5, 77, 3.0), (12.3, 4, 37, 1.2), (14.6, 3, 29, 1.2), (17.1, 2, 22, 1.2), (19.0, 1, 16, 1.2), (20.5, 0, 10, 1.3)]
  backwards with the wheel to the right: -10.1 mph, turns -132.9 deg (left turn of the nose = minus)
  on a hill of 12 %: stands still 0.0 cm away after 3 s, pitch 6.8
     pulls away to 11 mph in 3 s
```

## Test output, drive_fixed.py (after)

The same commands with `DRIVE=drive_fixed.py` (and `dt.py new wall hatch`) print the same, line for line, apart from millisecond timings (checked with `diff`). Timings after: flat 0.21 ms; crash 0.264, 0.260, 0.280, 0.248 ms.

FINISHED: job 3


