# Job 32: roads as full by day as counted (31 December 2026)

**Work in progress.** What is known so far, for half past five:
- `f0_demand.py` makes journeys that give 50 of the 66 counted places their number of that hour in both directions (0.9 % off on average); the other 16 places lie outside the drawn town.
- The old scripts jam at 60 % of the count (3.1 % of the cars given up). Two mistakes in them caused most of it: drivers in the wrong lane were sent round and round in the middle of crossroads, and overloaded junctions got the shortest round of lights instead of the longest. Both are mended.
- Many exits are two lanes wide but were fed by one. 31 of them have both lanes now, and at Twin Bridges the lanes lead outwards after each exit, as the arrows there do. The Horse and Groom, full at 62 % before, no longer sets the limit.
- Until 08:50 my trial runs used a net without job 30's speeds in bends, so they came out a little too good. They are being made again. The bends are measured on job 29's smooth lanes now, on which the game will play.
- The net leaves out some turns altogether. At Martins Heron nobody could turn right from the east to the north: they drove once round the middle of the crossroads and locked it. At 13 such places the missing way is in now; the journeys that met one fell from 889 to 32 (17:30).
- What the fullest junctions can pass now (about 97 % of those who set out arrive within the hour), at 17:30 and at 08:00: Twin Bridges 59 and 53 % of the count, Martins Heron 62 and 60 %, Coral Reef 75 and 90 %, Hanworth 70 and 61 %.
- Every car has a rank in the new files. `traffic_r4.py` (`pc/traffic_r3.py` with a few changed lines) can leave out a share of the cars by it, evenly over the town; `test_share.py` checks it.
- Next: the steps for the whole town, the files, the checks.
