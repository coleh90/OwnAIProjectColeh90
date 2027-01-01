# Job 2: faster traffic

`traffic_fast.py` is `traffic_r1.py` with the changes below. Run with the stand-in only, on Python 3.12
(not 3.11), with the 0800 data (the only time of day in `traffic/`). Not run in the real editor or game.

## Result

| median of 5 rounds, ms a picture (average / worst 95 in 100) | Bagshot Road | Twin Bridges | Ringwood |
|---|---|---|---|
| traffic_r1.py | 0.38 / 0.52 | 0.94 / 1.29 | 0.26 / 0.36 |
| traffic_fast.py | 0.23 / 0.28 | 0.56 / 0.74 | 0.14 / 0.18 |

**Goal met, but only just:** Twin Bridges is 40% lower on average here (other sets of runs gave 39.6% and 42%,
so expect "about 40%"). The worst 95 in 100 is better at all three places.

## Each change, measured by putting that one back (`python3 measure.py`)

Twin Bridges average / worst 95 in 100; all changes together: 0.56 / 0.74. The savings overlap, so they do not add up exactly.

| change | without it | it saves |
|---|---|---|
| 1. `_gap` (looking for something in the way) leaves out steps too far off to touch, and reuses the straight stretch | 0.70 / 1.04 | 0.14 |
| 2. a car's straight stretch of road is remembered between pictures | 0.66 / 0.83 | 0.10 |
| 3. new candidate cars are found by halving the record, not walking it from the start | 0.61 / 0.82 | 0.05 |
| 4. only queuing cars close by are compared, not every one with every one | 0.60 / 0.80 | 0.04 |
| 5. cars beyond 61 m are still driven as before but **redrawn** every second picture (if under 16 m/s) | 0.60 / 0.78 | 0.04 |
| 6. the recorded speed is not looked up twice | 0.59 / 0.78 | 0.03 |
| 7. plain comparisons instead of `min`/`max` | 0.56 / 0.74 | nothing measurable |

Only change 5 alters what is drawn: a car 61-200 m away, moving, is up to 27 cm behind on every other picture
(30 pictures a second for it instead of 60). Without it the goal is not met. Look for judder there in the real game.

## `python3 compare.py traffic_r1.py traffic_fast.py`

```
(2330, 2640) OK compared 10074; furthest apart 0.00 cm within 60 m, 26.5 cm within 200 m, 0.0 cm beyond; turned 0.00 degrees; 0 times a vehicle within 150 m only in one
(1265, 3935) OK compared 17364; furthest apart 0.00 cm within 60 m, 26.7 cm within 200 m, 19.0 cm beyond; turned 0.00 degrees; 0 times a vehicle within 150 m only in one
(700, 1400) OK compared 6197; furthest apart 0.00 cm within 60 m, 26.6 cm within 200 m, 0.0 cm beyond; turned 0.00 degrees; 0 times a vehicle within 150 m only in one
OK
```

## `python3 bench.py traffic_fast.py`

```
Bagshot Road by the Sports Centre roundabout, 0800: 47 vehicles shown; 0.24 ms a picture on average, 0.29 worst of 95 in 100, 0.78 worst; 152 transforms and 42 batch calls a picture
Twin Bridges roundabout, 0800: 78 vehicles shown; 0.57 ms a picture on average, 0.76 worst of 95 in 100, 1.25 worst; 319 transforms and 67 batch calls a picture
a quiet street (Ringwood), 0800: 28 vehicles shown; 0.14 ms a picture on average, 0.18 worst of 95 in 100, 0.30 worst; 89 transforms and 35 batch calls a picture
appearing and vanishing in 2 minutes (he stands and looks east): 52 cars appeared, 1 of them within 150 m in front of him; 6 vanished, 0 of them within 150 m in front of him; standing parked after their record ended: 0
no jumps (120 s, cars within 200 m move every picture, others every second one): largest move in one picture 113 cm (30 mph = 22 cm, 70 mph = 52 cm, doubled when far), largest turn in one picture 32.6 degrees, moves over 120 cm: 0
the walker stands in the way of a car doing 32 mph, 38 m ahead: it stops after 4.6 s; nearest any car came to him in 25 s: 3.60 m; cars waiting behind it: 8
   he steps off: 8 s later the car has driven 64 m on and does 36 mph; it runs 25.2 s behind its clock
his car (across the lane) stands in the way of a car doing 32 mph, 38 m ahead: it stops after 4.5 s; nearest any car came to him in 25 s: 3.08 m; cars waiting behind it: 8
   he steps off: 8 s later the car has driven 64 m on and does 36 mph; it runs 25.2 s behind its clock
after dark: 10 spot lights lit, 31 cars with glowing lamps of 40 shown, 0.25 ms a picture
day again: 0 spot lights lit, 0 glowing
C (off): 0 instances still in use; faults: 0; warnings: 0
done
```

Every line other than the times is the same as `traffic_r1.py`'s on this machine.

## Limits

- The single slowest picture varies a lot from run to run in both versions (0.3 to 18 ms seen), so it says little.
- The stand-in does not charge what Unreal charges to receive transforms. The game still sends nearly as many
  (319 against 331 a picture at Twin Bridges), so the saving in the real game will probably be smaller than 40%.

FINISHED: job 2
