# Notes

## Parking bays beside New Forest Ride (reported by coleh90; not fixed)

Reported: beside New Forest Ride there are parking bays, some with cars, where there should be grass, trees, fencing or wall.

So this is in the built town (ground and placed cars), not the moving traffic.

- The script that builds the ground, bays and parked cars is not in this repository. `bench/cars/world.py` (line 2) only says parked cars are instances in the PCG volumes' placement tables.
- `all_scripts/imports/w9_move_poles.py` (line 66) speaks of "our made-up bays": the town build invents some bays. That script also removes single parked cars from the placement tables, which could serve as a pattern for removing these. The bay surface is the ground layer `g_parking` (`all_scripts/game/ground_r1.py`, line 13).
- `bench/satnav/roads.json.gz` has no `service=parking_aisle` within 20 m of New Forest Ride (one driveway, about 16 m away near east 488745, north 167384). So the road data here gives no reason for bays along it. Other data the builder may use (for example car-park outlines) is not here.

To fix it: in the builder, find what makes bays there, remove both the bay surface and its cars, and put back verge, trees, fence or wall. Needed: that script and which stretch (a screenshot or place name).
