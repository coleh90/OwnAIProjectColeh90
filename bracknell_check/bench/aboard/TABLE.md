# Inside the buses, as aboard_bus_r1.plan() uses it

All numbers are in cm, measured from the middle of the back axle on the road: x forward, y to the right (the door is on the left), z up. Seat heights are cushion heights. The eye is 78 cm above the cushion when sitting and 165 cm above the floor when standing.

| kind | decks | lower floor | upper floor | door (x) | gangway (y, half width) | cab | stairs x (right side, y from) | rear / front wall x | seats lower / upper |
|---|---|---|---|---|---|---|---|---|---|
| lion | 2 | 34 | 238 | 710..830 | 0, 24 | x>700, y>40 | 400..600, 30 | -255 / 870 | 37 / 49 |
| flight | 2 | 34 | 238 | 710..830 | 0, 24 | x>700, y>40 | 400..600, 30 | -255 / 870 | 37 / 49 |
| redd | 2 | 34 | 238 | 650..770 | 0, 24 | x>640, y>40 | 340..540, 30 | -255 / 810 | 33 / 45 |
| plaind | 2 | 34 | 238 | 650..770 | 0, 24 | x>640, y>40 | 340..540, 30 | -255 / 810 | 33 / 45 |
| south | 1 | 34 | - | 717..837 | 0, 24 | x>707, y>40 | - | -265 / 877 | 43 / 0 |
| plain | 1 | 34 | - | 717..837 | 0, 24 | x>707, y>40 | - | -265 / 877 | 43 / 0 |
| red | 1 | 34 | - | 717..837 | 0, 24 | x>707, y>40 | - | -265 / 877 | 43 / 0 |
| brack | 1 | 34 | - | 460..580 | 0, 24 | x>450, y>40 | - | -265 / 620 | 31 / 0 |
| brackl | 1 | 34 | - | 648..768 | 0, 24 | x>638, y>40 | - | -265 / 808 | 37 / 0 |
| x94 | 1 | 34 | - | 660..780 | 0, 24 | x>650, y>40 | - | -265 / 820 | 37 / 0 |

Where each number comes from:
- **Known:** the front axle (ride_r1 `AXLE`). The door lies ahead of it on the left (comment in ride_r1, and `_off` puts him out at axle + 130, y -235). The seats ride_r1 and ride_r2 already give (they replace any made-up seat within 40 cm). The seat centres in a pair, 54 and 98 cm from the middle, come from inbus.py `ya, yw = .54, .98`. inbus.py also gives: the stairs on the right (offside) between the gangway and the wall, 8 steps when they rise to the front; a back row of 5 seats; a wheelchair bay on the left behind the door of single-deckers; the cab on the right in front.
- **Derived:** the upper floor is 238. ride_r1's upstairs eye is at 360; take away 78 to the cushion and 44 for the seat height.
- **Assumed**, because `busbody.py` and `inside_b43f.json` (in next/cars/scripts, which inbus.py reads) are not in this repository: the lower floor (34), the inner wall (113), the gangway half-width (24), the door width (120), the front and rear walls, the cab outline, the stair position (200 cm long, ending 40 cm behind the front axle), the row pitch (78 below, 75 above) and the back-row heights. When busbody.py is available, `plan()` is the one place to change.
