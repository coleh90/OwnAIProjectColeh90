# Job 32: roads as full by day as counted (31 December 2026)

**Work in progress.** What is known so far, for half past five:
- `f0_demand.py` makes journeys that give 50 of the 66 counted places their number of that hour in both directions (0.9 % off on average); the other 16 places lie outside the drawn town.
- The old scripts jam at 60 % of the count (3.1 % of the cars given up). Two mistakes in them caused most of it: drivers in the wrong lane were sent round and round in the middle of crossroads, and overloaded junctions got the shortest round of lights instead of the longest. Both are mended.
- Many exits are two lanes wide but were fed by one. 31 of them have both lanes now, and at Twin Bridges the lanes lead outwards after each exit, as the arrows there do. The Horse and Groom, full at 62 % before, no longer sets the limit.
- Until 08:50 my trial runs used a net without job 30's speeds in bends and without its shorter road at Martins Heron, so they came out a little too good. They are being made again with the right one.
- What the four fullest junctions can pass, with the right net (97 % of those who set out arrive within the hour): Twin Bridges 56 % of the count at 17:30, Hanworth 60 %, Martins Heron about 60 %, Coral Reef about 72 %.
- Every car has a rank in the new files. `traffic_r4.py` (`pc/traffic_r3.py` with 12 changed lines) can leave out a share of the cars by it.
- Next: the settings of these four, then the steps for the whole town, the files, the checks.
