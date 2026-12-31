# Job 32: roads as full by day as counted (31 December 2026)

Three new hours for 08:00, 14:00 and 17:30, with **about twice as many cars** as job 30's: 54, 72 and 61 % of the counted ones instead of 30, 47 and 32 (at the 40 places that `compare_counts.py` looks at). No car and no bus passes at red, two cars in one place are no more often than before, and the cars cost the game 0.6 to 0.7 ms a picture. The count itself can't be reached: Twin Bridges is full at 59 % of it, whatever the lights do.

**Into the game:** step 2 of `round4/install/` puts them in. By hand: `traffic_*.bin` and `lights_*.bin` of this folder instead of job 30's, and `traffic_r4.py` instead of `pc/traffic_r3.py` (the same script, and it can leave cars out). They need step 1, the smooth lanes. Not in Unreal yet.

## The steps
Of the count, so many journeys start. Through a junction that is full only as many go as it can pass (`cap` in `settings.json`); the rest of the town gets its full share. So 90 % means: 90 % on every road that doesn't lead through a full junction.

| time | step | cars in the hour | given up | standing after 5, 15, 25, 35, 45, 55 minutes | through Twin Bridges |
|---|---|---|---|---|---|
| 17:30 | 45 % | 9,784 | 0 | 118, 124, 105, 109, 115, 106 | 2,859 |
| | 60 % | 13,127 | 0 | 322, 354, 368, 289, 367, 377 | 3,511 |
| | 75 % | 15,220 | 1 | 430, 454, 485, 483, 591, 617 | 3,513 |
| | 90 % | 16,950 | 6 | 558, 636, 738, 731, 828, 917 | 3,471 |
| | **90 %, more junctions with a cap: taken** | 16,917 | 14 (0.1 %) | 537, 607, 719, 793, 652, 798 | 3,438 |
| 08:00 | 45 % | 10,304 | 0 | 152, 144, 141, 153, 132, 152 | 2,822 |
| | 60 % | 13,512 | 10 | 329, 372, 370, 492, 496, 378 | 3,276 |
| | 75 % | 15,249 | 19 | 387, 458, 377, 547, 681, 562 | 3,231 |
| | 90 % | 16,753 | 28 | 486, 554, 580, 573, 671, 699 | 3,132 |
| | **90 %, more caps: taken** | 16,769 | 22 (0.1 %) | 487, 502, 514, 473, 598, 603 | 3,194 |
| 14:00 | 45 % | 7,194 | 0 | 76, 84, 76, 78, 68, 65 | 2,182 |
| | 60 % | 9,585 | 0 | 127, 131, 127, 122, 136, 132 | 2,930 |
| | 75 % | 11,700 | 1 | 226, 237, 238, 276, 268, 288 | 3,318 |
| | **95 %: taken** | 13,779 | 1 | 304, 364, 414, 457, 369, 386 | 3,297 |

The files hold a few less (see below), because whoever stands in a bus or brushes against others is left out: 15,590, 14,976 and 12,677.

## What sets the limit
So much of its own count each junction can pass in an hour; with a little more, queues grow without end:

| junction | 17:30 | 08:00 | 14:00 |
|---|---|---|---|
| Twin Bridges | 59 % | 54 % | 69 % |
| Martins Heron | 61 % | 60 % | 90 % |
| Hanworth | 76 % | 60 % | all |
| Met Office | 79 % | 61 % | all |
| Coral Reef | 76 % | 92 % | all |
| Horse and Groom | 87 % | 80 % | all |
| Reeds Hill 78 %, Hanworth by the Ringmead 78 %, Crowthorne Ringmead 84 % at 17:30; the last two 80 and 82 % at 08:00 | | | |

Nobody could reach the whole count at Twin Bridges with these lanes: the green times that its count needs add up to more than the round has, even without any loss (at 17:30 they are used up at 74 %, at 08:00 at 64 %). Probably the real entries are wider than OpenStreetMap has them.

**How the worst ones were lifted.** Job 30's scripts jam at 60 % (3.1 % of the cars given up, 575 standing cars grow to 2,570, and Twin Bridges passes fewer cars than at 45 %: 1,834 instead of 2,505). Now it passes 3,511.
- Two mistakes of my own scripts: drivers in the wrong lane were sent round and round in the middle of a crossroads, and overloaded junctions got the shortest round of lights instead of the longest.
- **Lanes:** 31 exits are two lanes wide but were fed by one; they have both now, and at Twin Bridges the lanes lead outwards after each exit, as the arrows there do. 13 junctions had turns that the net had left out; at Martins Heron nobody could turn right from the east to the north, drove round the middle of the crossroads instead and locked it.
- **Greens and offsets:** searched for Twin Bridges (a round of 52 s), Hanworth (70 s), the Met Office (60 s) and the Horse and Groom (52 s), one set for each time of day; Martins Heron and Coral Reef go by the length of the queues. At Twin Bridges nobody is let in while the ring is more than 55 % full.
- Never by cars passing at red or through each other.

## Before and after
`compare_counts.py`, `check_lights.py` and `odd.py`, run on both by `check_full.py`. The game uses the smooth lanes as soon as step 1 is in.

| before (job 30) -> now | 08:00 | 14:00 | 17:30 |
|---|---|---|---|
| cars in the hour | 6,991 -> 14,976 | 6,738 -> 12,677 | 6,644 -> 15,590 |
| **of the counted cars, 40 places** | **30 %** -> **54 %** | **47 %** -> **72 %** | **32 %** -> **61 %** |
| on A roads | 33 % -> 51 % | 47 % -> 70 % | 34 % -> 59 % |
| on other roads | 25 % -> 60 % | 46 % -> 81 % | 26 % -> 65 % |
| cars over a stop line | 42,788 -> 67,767 | 41,866 -> 62,109 | 41,889 -> 70,432 |
| **cars at red; buses at red** | **0; 0** -> **0; 0** | **0; 0** -> **0; 0** | **0; 0** -> **0; 0** |
| **two cars in one place**, for every 1,000 cars, on December's lanes | **171** -> **166** | **173** -> **155** | **154** -> **149** |
| the same on the smooth lanes of job 29 | **37** -> **34** | **32** -> **31** | **37** -> **35** |
| a car in a bus | 0 -> 0 | 0 -> 0 | 0 -> 0 |
| less than 1 m behind somebody at speed, for every 1,000 cars, smooth lanes | 20 -> 20 | 18 -> 19 | 17 -> 19 |
| crosses less than 1 s behind another, for every 1,000 cars, smooth lanes | 42 -> 37 | 45 -> 35 | 40 -> 38 |
| brakes harder than 4 m/s2, for every 1,000 cars, smooth lanes | 52 -> 64 | 52 -> 71 | 53 -> 58 |
| jumps or slides to the side, for every 1,000 cars, smooth lanes | 3 -> 0 | 1 -> 0 | 2 -> 0 |
| points away from where it goes, for every 1,000 cars, smooth lanes | 7 -> 1 | 5 -> 3 | 5 -> 2 |
| turns very fast, for every 1,000 cars, smooth lanes | 846 -> 968 | 878 -> 1003 | 873 -> 962 |
| stands 40 s for no reason, for every 1,000 cars, smooth lanes | 3 -> 25 | 7 -> 18 | 8 -> 30 |
| waits at a free junction, for every 1,000 cars, smooth lanes | 49 -> 114 | 55 -> 92 | 54 -> 108 |
| waiting at lights, s a car | 49 -> 96 | 55 -> 88 | 58 -> 132 |
| stands of more than 90 s | 2 -> 472 | 21 -> 846 | 24 -> 899 |
| longest queue | 203 m -> 386 m | 144 m -> 398 m | 216 m -> 398 m |
| given up in the simulation | 0 -> 22 | 0 -> 1 | 0 -> 14 |
| file, MB | 14.0 -> 27.6 | 13.7 -> 23.4 | 13.7 -> 29.9 |

- **Two things were mended in the finished files.** At three junctions the new way is drawn with two lanes of the game, and cars jumped aside there: 1,004 slides, none left over 2.5 m/s (`smooth_links.py`). And whoever brushed against others most often was left out, 1.5 to 2.5 % of the cars, until there were no more such moments than in job 30 (`thin_out.py`).
- **What is worse than before is the waiting,** and that is what full roads are like: queues up to 400 m at Twin Bridges, Hanworth and Nine Mile Ride. 18 to 30 of 1,000 cars stand 40 s for no reason that the check can see; I didn't look into each of them.

## Time
`time_full.py`, ms a picture, on average / the slowest twentieth (cars shown), with this machine's Python; half past five. The steps below 90 % are the 90 % file with the cars of the lowest ranks left out, down to the number of cars of that step:

| place | when | job 30 | 45 % | 60 % | 75 % | 90 % |
|---|---|---|---|---|---|---|
| Bagshot Road by the Sports Centre roundabout | first half minute | 0.45 / 0.55 (61) | 0.35 / 0.41 (47) | 0.50 / 0.56 (69) | 0.69 / 0.82 (91) | 0.73 / 0.87 (106) |
| Bagshot Road by the Sports Centre roundabout | after half an hour | 0.27 / 0.34 (40) | 0.40 / 0.54 (77) | 0.61 / 0.75 (105) | 0.70 / 0.84 (118) | 0.77 / 0.94 (128) |
| Twin Bridges roundabout | first half minute | 0.84 / 0.90 (138) | 0.63 / 0.71 (112) | 0.91 / 1.04 (160) | 1.02 / 1.20 (160) | 1.04 / 1.19 (160) |
| Twin Bridges roundabout | after half an hour | 0.73 / 0.79 (124) | 0.80 / 0.88 (160) | 1.06 / 1.27 (160) | 1.48 / 1.66 (160) | 1.05 / 1.44 (160) |
| a quiet street (Ringwood) | first half minute | 0.23 / 0.32 (35) | 0.34 / 0.52 (79) | 0.38 / 0.45 (91) | 0.37 / 0.43 (93) | 0.41 / 0.47 (100) |
| a quiet street (Ringwood) | after half an hour | 0.18 / 0.23 (23) | 0.34 / 0.43 (80) | 0.39 / 0.48 (96) | 0.41 / 0.52 (100) | 0.40 / 0.52 (106) |

- job 30: 0.45 ms on average, at most 0.84
- 45 %: 0.48 ms on average, at most 0.80
- 60 %: 0.64 ms on average, at most 1.06
- 75 %: 0.78 ms on average, at most 1.48
- 90 %: 0.73 ms on average, at most 1.05

So every step stays under 2 ms. The script never shows more than the 160 nearest cars, so more cars in the town hardly cost more. Two o'clock: 0.63 ms on average, 08:00: 0.73.

**If the PC can't keep up:** every car has a rank from 0 to 255. `traffic_r4.py` leaves out the lowest ranks when its own time goes over 2 ms, or `T.share(.6)` does it by hand. `test_share.py`: with half of the cars left out, 46 to 60 % are missing in every part of the town, 47 to 51 % in every ten minutes, 1.9 to 2.5 % of the cars in queues have a hole before them, and nobody comes or goes before his eyes.

## What isn't good yet
- 54 to 72 % is not 100 %. More would take the true width of the entries at Twin Bridges, Martins Heron and Hanworth.
- The journeys are fitted to 50 of the 66 counted places; the other 16 lie outside the town that is drawn.
- As before: after an hour the cars begin again while the buses drive on.

## Making them again
`python3 make_full.py 1730 0800 1400`, with `settings.json` and the journeys `base_*.rou.xml.gz` (`f0_demand.py` made them). It needs numpy, scipy and eclipse-sumo from pip, 4 GB of memory and about 22 minutes for each time of day. Tried once more from the beginning for two o'clock in an empty folder: both files came out the same, byte for byte.

FINISHED: job 32
