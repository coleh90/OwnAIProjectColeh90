# The buses with their true sizes (job 22)

Made by `python3 sizes.py table`. All numbers in cm: x from the middle of the back axle, forward; y from the middle of the bus, to the right (the door is on the left); heights over the road.
**Old** is what `aboard_bus_r2.plan()` assumed or derived (TABLE.md), **new** is `bus_rooms.json`. **From** names the field of `bus_sizes/bus_numbers.json` (`b43f`: `inside_b43f.json`) and, in brackets, the function of `bus_insides/inbus.py` that builds the inside with it.
What is still assumed stands at the end.

## lion, flight

| what | old | new | difference | from |
|---|---|---|---|---|
| floor by the door | 34 | 33.5 | -0.5 | `floor` |
| floor in the back | 34 | 56 | +22.0 | `step` |
| two steps up to it, the first at x | - | 135.3 | new | `step` [lower] |
| ceiling | - | 221.5 | new | `ceil` |
| floor upstairs | 238 | 233.5 | -4.5 | `up.floor` |
| ceiling upstairs | - | 408 | new | `up.ceil` |
| inner wall, y, at the height of the eye | 113 | 120.8 | +7.8 | `W`, `lean`, `tuck` |
| inner wall upstairs, y | 113 | 112.8 | -0.2 | `W`, `lean`, `lean2` |
| door, back edge x | 710 | 723.2 | +13.2 | `door` |
| door, front edge x | 830 | 845.2 | +15.2 | `door` |
| door, sill | - | 30 | new | `door` |
| driver's cab from x | 700 | 725.2 | +25.2 | `door` [cab] |
| driver's cab from y | 40 | 21 | -19.0 | `ycab`, else 21.5 [cab] |
| between the seats, half the width | 24 | 32 | +8.0 | `rows` [double] |
| the same upstairs | 24 | 29.5 | +5.5 | [upper] |
| how far forward one gets, x | 845 | 818.3 | -26.7 | `door` [cab: dashboard] |
| how far back one gets in the gangway, x | -171 | -63 | +108.0 | `back` |
| how far forward upstairs, x | 810 | 807 | -3.0 | `nz` [screens_up] |
| how far back upstairs, x | -171 | -101 | +70.0 | `up.back` |
| stairs: which way they rise | to the front | to the front | same | `stairfwd` [stairs] |
| stairs: steps | 8 | 8 | +0.0 | [stairs] |
| stairs from x | 400 | 420.3 | +20.3 | `stair` |
| stairs to x | 600 | 605.2 | +5.2 | `stair` |
| stairs: the board beside them, y | 30 | 44 | +14.0 | `stair` |
| stairs: rise of a step | 25.5 | 25 | -0.5 | [stairs] |
| seats below | 37 | 31 | -6.0 | `rows_n`, `rows_o`, `back` |
| from each true seat to the nearest old one | | half within 13, the worst 54 | | |
| the eye of who sits there, against the old one | | from -0 to +34, half within 22 | | |
| seats upstairs | 49 | 47 | -2.0 | `rows_n`, `rows_o`, `back` |
| from each true seat to the nearest old one | | half within 3, the worst 58 | | |
| the eye of who sits there, against the old one | | from +0 to +2, half within 0 | | |

## redd, plaind

| what | old | new | difference | from |
|---|---|---|---|---|
| floor by the door | 34 | 33.5 | -0.5 | `floor` |
| floor in the back | 34 | 56 | +22.0 | `step` |
| two steps up to it, the first at x | - | 120.2 | new | `step` [lower] |
| ceiling | - | 221.5 | new | `ceil` |
| floor upstairs | 238 | 233.5 | -4.5 | `up.floor` |
| ceiling upstairs | - | 408 | new | `up.ceil` |
| inner wall, y, at the height of the eye | 113 | 120.8 | +7.8 | `W`, `lean`, `tuck` |
| inner wall upstairs, y | 113 | 112.8 | -0.2 | `W`, `lean`, `lean2` |
| door, back edge x | 650 | 648.2 | -1.8 | `door` |
| door, front edge x | 770 | 770.2 | +0.2 | `door` |
| door, sill | - | 30 | new | `door` |
| driver's cab from x | 640 | 650.2 | +10.2 | `door` [cab] |
| driver's cab from y | 40 | 21 | -19.0 | `ycab`, else 21.5 [cab] |
| between the seats, half the width | 24 | 32 | +8.0 | `rows` [double] |
| the same upstairs | 24 | 29.5 | +5.5 | [upper] |
| how far forward one gets, x | 785 | 743.3 | -41.7 | `door` [cab: dashboard] |
| how far back one gets in the gangway, x | -171 | -61 | +110.0 | `back` |
| how far forward upstairs, x | 750 | 779 | +29.0 | `nz` [screens_up] |
| how far back upstairs, x | -171 | -109 | +62.0 | `up.back` |
| stairs: which way they rise | to the front | three steps to the right, then to the back | differs | `stairfwd` [stairs] |
| stairs: steps | 8 | 9 | +1.0 | [stairs] |
| stairs from x | 340 | 428.2 | +88.2 | `stair` |
| stairs to x | 540 | 638.2 | +98.2 | `stair`, `door` |
| stairs: the board beside them, y | 30 | 44 | +14.0 | `stair` |
| stairs: rise of a step | 25.5 | 21.5 | -4.0 | [stairs] |
| stairs: landing over the wheel | - | 104.5 | new | [stairs] |
| seats below | 33 | 29 | -4.0 | `rows_n`, `rows_o`, `back` |
| from each true seat to the nearest old one | | half within 19, the worst 75 | | |
| the eye of who sits there, against the old one | | from -0 to +34, half within 22 | | |
| seats upstairs | 45 | 45 | +0.0 | `rows_n`, `rows_o`, `back` |
| from each true seat to the nearest old one | | half within 4, the worst 113 | | |
| the eye of who sits there, against the old one | | from +0 to +2, half within 0 | | |

## south, plain, red

| what | old | new | difference | from |
|---|---|---|---|---|
| floor by the door | 34 | 32.5 | -1.5 | `floor` |
| floor in the back | 34 | 61 | +27.0 | `step` |
| two steps up to it, the first at x | - | 119 | new | `step` [lower] |
| ceiling | - | 242 | new | `ceil` |
| inner wall, y, at the height of the eye | 113 | 115.8 | +2.8 | `W`, `lean`, `tuck` |
| door, back edge x | 717 | 713.4 | -3.6 | `door` |
| door, front edge x | 837 | 833.4 | -3.6 | `door` |
| door, sill | - | 29 | new | `door` |
| driver's cab from x | 707 | 715.4 | +8.4 | `door` [cab] |
| driver's cab from y | 40 | 20 | -20.0 | `ycab`, else 21.5 [cab] |
| between the seats, half the width | 24 | 30.5 | +6.5 | `b43f` [plan43] |
| how far forward one gets, x | 852 | 806.4 | -45.6 | `door` [cab: dashboard] |
| how far back one gets in the gangway, x | -181 | -208 | -27.0 | `back` |
| seats | 42 | 43 | +1.0 | `b43f` |
| from each true seat to the nearest old one | | half within 28, the worst 50 | | |
| the eye of who sits there, against the old one | | from -14 to +36, half within 14 | | |

## brack

| what | old | new | difference | from |
|---|---|---|---|---|
| floor by the door | 34 | 32.5 | -1.5 | `floor` |
| floor in the back | 34 | 61 | +27.0 | `step` |
| two steps up to it, the first at x | - | 2.3 | new | `step` [lower] |
| ceiling | - | 242 | new | `ceil` |
| inner wall, y, at the height of the eye | 113 | 115.8 | +2.8 | `W`, `lean`, `tuck` |
| door, back edge x | 460 | 455.9 | -4.1 | `door` |
| door, front edge x | 580 | 575.9 | -4.1 | `door` |
| door, sill | - | 29 | new | `door` |
| driver's cab from x | 450 | 457.9 | +7.9 | `door` [cab] |
| driver's cab from y | 40 | 20 | -20.0 | `ycab`, else 21.5 [cab] |
| between the seats, half the width | 24 | 30.5 | +6.5 | `b43f` [plan43] |
| how far forward one gets, x | 595 | 548.9 | -46.1 | `door` [cab: dashboard] |
| how far back one gets in the gangway, x | -181 | -184 | -3.0 | `back` |
| seats | 31 | 31 | +0.0 | `inside.seats` |
| from each true seat to the nearest old one | | half within 12, the worst 41 | | |
| the eye of who sits there, against the old one | | from -14 to +36, half within 32 | | |

## brackl

| what | old | new | difference | from |
|---|---|---|---|---|
| floor by the door | 34 | 32.5 | -1.5 | `floor` |
| floor in the back | 34 | 58 | +24.0 | `step` |
| two steps up to it, the first at x | - | 105.5 | new | `step` [lower] |
| ceiling | - | 240 | new | `ceil` |
| inner wall, y, at the height of the eye | 113 | 114 | +1.0 | `W`, `lean`, `tuck` |
| door, back edge x | 648 | 640.5 | -7.5 | `door` |
| door, front edge x | 768 | 757.5 | -10.5 | `door` |
| door, sill | - | 29 | new | `door` |
| driver's cab from x | 638 | 642.5 | +4.5 | `door` [cab] |
| driver's cab from y | 40 | 19 | -21.0 | `ycab`, else 21.5 [cab] |
| between the seats, half the width | 24 | 31 | +7.0 | `rows` [single] |
| how far forward one gets, x | 783 | 730.5 | -52.5 | `door` [cab: dashboard] |
| how far back one gets in the gangway, x | -181 | -110 | +71.0 | `back` |
| seats | 37 | 31 | -6.0 | `rows_n`, `rows_o`, `back` |
| from each true seat to the nearest old one | | half within 34, the worst 67 | | |
| the eye of who sits there, against the old one | | from -4 to +36, half within 24 | | |

## x94

| what | old | new | difference | from |
|---|---|---|---|---|
| floor by the door | 34 | 33.5 | -0.5 | `floor` |
| floor in the back | 34 | 62 | +28.0 | `step` |
| two steps up to it, the first at x | - | 110 | new | `step` [lower] |
| ceiling | - | 248 | new | `ceil` |
| inner wall, y, at the height of the eye | 113 | 119.5 | +6.5 | `W`, `lean`, `tuck` |
| door, back edge x | 660 | 658 | -2.0 | `door` |
| door, front edge x | 780 | 786 | +6.0 | `door` |
| door, sill | - | 30 | new | `door` |
| driver's cab from x | 650 | 660 | +10.0 | `door` [cab] |
| driver's cab from y | 40 | 21.5 | -18.5 | `ycab`, else 21.5 [cab] |
| between the seats, half the width | 24 | 31 | +7.0 | `rows` [single] |
| how far forward one gets, x | 795 | 759 | -36.0 | `door` [cab: dashboard] |
| how far back one gets in the gangway, x | -181 | -183 | -2.0 | `back` |
| seats | 37 | 37 | +0.0 | `rows_n`, `rows_o`, `back` |
| from each true seat to the nearest old one | | half within 24, the worst 51 | | |
| the eye of who sits there, against the old one | | from -5 to +36, half within 5 | | |

## Still assumed, or chosen

- **The cushions' heights** aren't in the files: `inbus.py` puts the seats of `seatbus.py` in, and that isn't here. Known is where the eye of somebody is who sits there (1.24 m over the floor under the seat, 1.265 m upstairs [`eye_low`, `eye_up`], the same as in `ride_r2.py`), and the game needs only that.
- **The tip-up seats:** the plan has them folded against the wall. Who sits on one looks across the bus; that his eye is then 30 cm from the wall is chosen.
- **How near the eye gets to things** is chosen: 25 cm to the outer wall as before, 15 to the sides and backs of seats, 12 to boards, cab and wheel boxes, 14 to what is overhead. `t_bus_r3.py` measures what comes of it.
- **lion and flight have no box over the right front wheel** in `inbus.py` (only the left one is built). Here nobody can stand there; that is assumed.
- **Eyes 165 cm over the floor** is the game's own number.
- Not from the files and not needed: the rounding of the body's corners (a few millimetres), poles, straps and tables. One walks through poles.
