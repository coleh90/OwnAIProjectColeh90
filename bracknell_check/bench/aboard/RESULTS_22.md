# Job 22: the buses with their true sizes

`aboard_bus_r3.py` lets him walk about in every one of the ten kinds of bus as it is really built. `aboard_bus_r2.py` had to assume floors, walls, doors and stairs; now they come from the bodies' own numbers. [TABLE_2.md](TABLE_2.md) has old number, new number, difference and where each comes from. The largest differences:

- **The floor in the back is 22 to 28 cm higher.** Two steps lead up to it. He used to walk through it with his shins.
- **Red double-deckers (redd, plaind) have other stairs:** three steps to the right on to the box over the wheel, then up to the back. The old ones rose to the front, 90 cm further back.
- **The board beside the stairs** stands 14 cm nearer to the outer wall, the driver's cab reaches 19 cm nearer to the middle, and one gets 27 to 53 cm less far forward.
- **The seats:** half of the true ones were more than 12 to 34 cm away from the nearest old one downstairs, the worst 75 cm. In the back row his eye is up to 36 cm higher.
- **Ceilings are new:** in the back of a double-decker's lower deck there are only 1.66 m, so he stoops there, and ducks under the hanging screen that shows the next stop.

## Into the game
1. `aboard_bus_r3.py` and `bus_rooms.json` go beside `ride_r2.py`. The json (22 kB) is read once, when the script is imported; that takes under 1 ms.
2. At the very end of `ride_r2.py`, after the lines with `aboard_r1`:
```python
try:          # walking about in buses
    import aboard_bus_r3 as ABOARD_BUS; tick = ABOARD_BUS.wrap(tick)
except Exception as e: unreal.log_warning('no walking about in buses: %r' % e)
```
3. Someone should look at it once in a real bus: do the feet stand on the floor in the back, on the stairs of a lion and of a redd?

Keys, as before: W A S D gets up and walks, V or E sits down on the nearest seat he looks at, V again one seat over to the window, E up again, out through the door when the bus stands. If anything fails, it logs one warning and switches itself off.

## What was done
- `sizes.py` reads the two json files once and writes `bus_rooms.json`: for each kind floors, walls, door, cab, wheel boxes, raised places, wheelchair bay, stairs, every seat with the eye of who sits there, and the place beside it where one gets up to. Ten kinds, six different rooms (flight = lion, plaind = redd, plain and red = south).
- The seats are where `ride_r2.py` has them (0.2 cm), so nobody jumps when he gets up from the seat that B gave him.
- `solid_r3.py` builds everything solid a second time as boxes, straight from the bodies' numbers and `inbus.py`, without looking at `sizes.py`. The tests judge with it. It found four faults in my own rooms and rules: who ran passed the hanging screen with his eye 5 cm away from it; on the redd's stairs one could go from the second step straight on to the upper flight, 32 cm up in one picture; beside the gangway the edge of the high floor is one tall step, not two; and who came down the stairs quickly had his head in the upper floor for a moment (now the head goes down first, then he goes on). All four are mended.

## `python3 t_bus_r3.py 4000`: random scenes, all ten kinds
The scenes of job 21 (`round2/t_bus.py`): the bus stands, drives, bends, brakes at up to 6 m/s2, vanishes, is changed for the next hour's; he walks in, sits, climbs, wanders with random keys and gets off, at 4 to 200 pictures a second.
```
who gets where, in steps of 5 cm from the door
  lion    seats 78, out of reach 0 []; places to stand 4280 (592 on the stairs, 1212 upstairs), without a way back 0, free but cut off 0
  flight  seats 78, out of reach 0 []; places to stand 4280 (592 on the stairs, 1212 upstairs), without a way back 0, free but cut off 0
  redd    seats 74, out of reach 0 []; places to stand 4299 (780 on the stairs, 1306 upstairs), without a way back 0, free but cut off 0
  plaind  seats 74, out of reach 0 []; places to stand 4299 (780 on the stairs, 1306 upstairs), without a way back 0, free but cut off 0
  south   seats 43, out of reach 0 []; places to stand 2664 (0 on the stairs, 0 upstairs), without a way back 0, free but cut off 0
  plain   seats 43, out of reach 0 []; places to stand 2664 (0 on the stairs, 0 upstairs), without a way back 0, free but cut off 0
  red     seats 43, out of reach 0 []; places to stand 2664 (0 on the stairs, 0 upstairs), without a way back 0, free but cut off 0
  brack   seats 31, out of reach 0 []; places to stand 2132 (0 on the stairs, 0 upstairs), without a way back 0, free but cut off 0
  brackl  seats 31, out of reach 0 []; places to stand 2449 (0 on the stairs, 0 upstairs), without a way back 0, free but cut off 0
  x94     seats 37, out of reach 0 []; places to stand 2546 (0 on the stairs, 0 upstairs), without a way back 0, free but cut off 0
aboard_bus_r3: 4000 scenes (brack 420, brackl 410, flight 393, lion 419, plain 375, plaind 402, red 392, redd 383, south 393, x94 413), 0 with a fault, 347 s
   got off 5537, pictures on foot 9005228, pictures on the stairs 557713, pictures sitting 496455, pictures upstairs 1577832, seconds 176916
   nearest to anything solid, eye: 5.0 cm from: floor between the decks (redd, at x 576 y 94 z 219 deck 0 on the stairs)
   nearest to anything solid, body: 3.0 cm from: seat (brack, at x -184 y -14 z 226 deck 0)
```

## `python3 walk_bus_r3.py`: one long walk through each kind
In at the door, to the back, into the bay, up the stairs, to both ends of the upper deck, not into the stairs from the side and not over the guard, down again, the shut door while it drives, on foot to every seat and up again, out at the stop.
```
lion    FINE: 78 seats, 413 s on board
flight  FINE: 78 seats, 413 s on board
redd    FINE: 74 seats, 395 s on board
plaind  FINE: 74 seats, 395 s on board
south   FINE: 43 seats, 205 s on board
plain   FINE: 43 seats, 205 s on board
red     FINE: 43 seats, 205 s on board
brack   FINE: 31 seats, 156 s on board
brackl  FINE: 31 seats, 166 s on board
x94     FINE: 37 seats, 191 s on board
10 of 10 kinds are fine
```
With `-v` it tells every line. `python3 walk_bus_r3.py cost`:
```
lion   ride_r2 alone, sitting   0.0078 ms a picture, 95 in 100 under 0.0100, the slowest 0.084
lion   walking                  0.0391 ms a picture, 95 in 100 under 0.0700, the slowest 0.218
redd   ride_r2 alone, sitting   0.0079 ms a picture, 95 in 100 under 0.0102, the slowest 0.170
redd   walking                  0.0323 ms a picture, 95 in 100 under 0.0645, the slowest 0.169
south  ride_r2 alone, sitting   0.0079 ms a picture, 95 in 100 under 0.0102, the slowest 0.037
south  walking                  0.0218 ms a picture, 95 in 100 under 0.0291, the slowest 0.089
```

## For whoever builds the insides (`bus_insides/inbus.py`, `busbody.py`)
Found while working out the rooms. Here he walks in them as they are.
1. **brack: the high floor begins 1.17 m too far back.** `step` is taken over from the 11.81 m long bus, and it is measured from the middle of the bus. So the four seats of the first high row stand at 65.5 cm over a floor at 32.5. `step=(.7125, .610)` in `B['brack']` would put it right; then run `sizes.py` again.
2. **redd, plaind: no head room over the landing.** `ceiling_cut` opens the lower ceiling over the upper flight only, so there are 1.17 m between the box over the wheel and the ceiling. He creeps through there at 60 cm/s with his eyes 1.03 m over the step. In real buses the ceiling is open there too.
3. **Double-deckers: the next-stop screen hangs 1.54 m over the floor**, over the left half of the gangway just behind the door.
4. **lion, flight: no box over the right front wheel** (only the left one is built), so between the stairs and the cab the wheel stands in the open. Here nobody can go there.

## What isn't good enough
- Only tried against stand-ins, never in Unreal.
- Poles, straps and tables aren't solid: he walks through them.
- The cushions' heights are in `seatbus.py`, which isn't here. The eye of who sits is known, so nothing depends on it.
- He walks up a slope through the middle of the steps, not step by step.

FINISHED: job 22
