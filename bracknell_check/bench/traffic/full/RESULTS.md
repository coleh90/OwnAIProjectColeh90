# Job 32: roads as full by day as counted (31 December 2026)

**Work in progress.** What is known so far, for half past five:
- `f0_demand.py` makes journeys that give 50 of the 66 counted places their number of that hour in both directions (0.9 % off on average); the other 16 places lie outside the drawn town.
- The old scripts jam at 60 % of the count (3.1 % of the cars given up). Two mistakes in them caused most of it: drivers in the wrong lane were sent round and round in the middle of crossroads, and overloaded junctions got the shortest round of lights instead of the longest. With both mended, 60 % has 1.6 % given up.
- Next: exits that are two lanes wide but fed by one, light settings at Twin Bridges and the Horse and Groom, then 75 %.
