Job 9 (and, below it, job 10)

`python3 fuzz_aboard.py aboard_r1 5000` and `python3 fuzz_aboard.py aboard_fixed 5000`:

```
aboard_r1: 5000 scenes, 282 faults
  carried along outside             21   e.g. seed 643 (keys, t165B) at 3.39 s, 67 pictures a second
  jumps about                       71   e.g. seed 3645 (bend, t458) at 8.38 s, 141 pictures a second 65 cm
  out of a moving train            118   e.g. seed 2562 (keys, t458) at 2.85 s, 81 pictures a second 16 cm/s
  stuck                             72   e.g. seed 455 (bend, t165B) at 13.03 s, 78 pictures a second
aboard_fixed: 5000 scenes, 0 faults
```

`python3 walk_fixed.py <train>` (walk.py with aboard_fixed): FINE t701, FINE t458, FINE t165B, no faults in the ten-minute runs.
The biggest step in one picture for t701 fell from 66 cm to 25 cm.

What was wrong, and the mend (`diff aboard_r1.py aboard_fixed.py`):
1. A train that had just moved off still counted as standing (smoothed speed, a picture late; over 40 m/s counted as 0): one could walk or B out of it. Now any real movement resets "still".
2. In the gangway, walking back inward ran the end-of-coach code and flipped one between two coaches for ever (stuck). It now runs only on the way out.
3. At the gangway in a bend one could be snapped back 65 cm. Now only held, never pulled back.
4. B with the train just started cleared the walking place and put him on the front seat. Line removed.
5. A platform seen at one station was remembered at the next. Forgotten when the train moves.
6. One could be taken aboard from inside the wall beside a door. Away from a door, |y| must now be 104 or less.

Choices and limits:
- Not counted as faults, because ride_r1 means them: B gets one off a standing train anywhere, also between stations; after the bell one is put off where the train stops; standing by a seat up to |y| 106 is inside.
- "Put somewhere else" is modelled as a new game pawn with the ride reset. walk_r7 does not jump him while he is on board.
- Seen but not changed (walk_r7, not aboard): if the ride raises an error, walk_r7 resets it without detaching him from the train.
- The fuzzer runs against stand-ins, not Unreal: walls are only those aboard itself knows about. "Left behind inside" was looked for and not seen in either version.

FINISHED: job 9


## Job 10: walk about in a bus (`aboard_bus_r1.py`, `walk_bus.py`, `TABLE.md`)

`aboard_bus_r1.wrap(tick)` goes round ride_r2's tick, the same way aboard_r1 does for trains. In a bus:
- W A S D gets him up from the seat ride_r1 gave him, and he walks along the gangway. He slides along seats, walls and the cab, and can't pass through them.
- On a double-decker he can go up and down the stairs. He can only get on the stairs at their ends: from the gangway at the bottom, or from the landing at the top.
- V or E sits him down on the nearest seat he looks at. V again moves him one seat over, towards the window. E or a walking key gets him up again.
- He gets off by walking out through the door, but only while the bus stands (ride_r1's `still` > 0.5 s). While it moves, the door holds him back.
- B and V of ride_r1 still work. If anything fails, it logs one warning and switches itself off.

`python3 walk_bus.py KIND` for all ten kinds: **FINE** for lion, flight, redd, plaind, south, plain, red, brack, brackl and x94. Each run walks in at the door and gets up from the seat; on double-deckers it goes down the stairs, up again, and checks that the stairs can't be entered from the side or from under. It then walks to the back and to the door. While the bus drives and turns it checks the door stays shut, then sits on every seat and gets up again (lion 86 of 86, south 43 of 43, brack 31 of 31). When the bus stands, it walks out onto the pavement. In every run: 0 moments in a place where one can't stand, the biggest step in one picture was 5.4 cm, 0 warnings.
After this change, `walk.py t701/t458/t165B` still says FINE.

**Partly blocked:** the job says to take doors, aisle, seats, stairs and heights from `bus_insides/`. inbus.py gets most of those numbers from `busbody.py` and `inside_b43f.json` in next/cars/scripts, and those aren't in this repository. TABLE.md says which numbers are known, which are derived and which are assumed. The bench only tests the logic against those numbers, not against the real meshes.

FINISHED: job 10
