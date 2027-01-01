# Job 19: a sat-nav that guides (`nav_r2.py`, `test_nav.py`)

`nav_r2.py` takes the place of nav_r1 and drive_r1 needs no change: `tick` and `forget` keep the same signatures. It adds `go_to(name, east, north)`, `stop()`, `guiding()` -> (name, metres left, minutes left) or None, and `nav_r2.speak = f`.
Without a destination it calls `nav_r1.draw`, and the test checks that the picture is byte-for-byte nav_r1's.

`python3 test_nav.py` (30 drives, seed 1, 1/60 s pictures; the "worst" times are with a canvas that records but doesn't draw):

```
drives 0-9: each took a wrong turn on purpose, each got 1 new way and arrived
drives 10-29: all arrived; 0 turns missing from the screen; 0 overlapping announcements (in all 30)
route.bin + voice loaded in 0.139 s (once)
drawings: 26100, average 0.613 ms, worst of 95 in 100 0.948 ms, worst 10.613 ms
other pictures: 495425, average 0.0014 ms, worst 10.687 ms
all pictures: worst of 95 in 100 0.353 ms; over 4 ms: 30
text over text or outside: 0 drawings;  warnings: 0 []
no destination = nav_r1 picture: True
OK
```

Goals: three drawings a second (as before); average drawing 0.61 ms, under the 3 ms goal; other pictures 0.0014 ms on average, under the 0.05 ms goal; route.bin is loaded once (with the voice's road grid it takes 0.14 s, under the 0.3 s goal); 95 in 100 pictures under 4 ms. **Not met:** 30 single pictures (about one for each new way) take 4 to 11 ms. These are the pictures that run `voice_r1._prepare` for a new way (about 5 ms for 3 km), plus a few drawings. find_steps itself stays at one slice (under 1 ms) per picture. To get rid of these slow pictures, `_prepare` would have to be split into slices in voice_r1.
These times come from Python with a stand-in canvas. The time Unreal spends drawing lines isn't included.

Pictures: `look_1..6_*.png`. I looked at all six: guiding, off the way (the old way stays on the screen while the new one is found), roundabouts, and no destination. No text lies over other text or outside the screen; the test also checks every drawing for this using text boxes.

Choices:
- `go_to` loads route.bin and voice_r1's limit grid the first time it is called, so that work happens when a destination is chosen and not during play. route.bin is built into `bench/nav/route.bin` with `route_r1.build` (0.46 s, 1.75 MB). The modules are imported from this folder or, failing that, from `../satnav`.
- The position on the way, the off-the-way check (25 m for 2 s), the voice and the arrival check run only on the three drawing pictures a second. Every other picture only counts down the clock and does one slice of a running search.
- The voice gets nav_r2's own clock (the sum of dt). A new sentence never starts before the last one has finished, including across a new way.
- The car's yaw becomes a compass heading as yaw + 90.
- Speed limit in the ring: voice_r1.limit_at, rounded to 5 mph. Distances: yards (in steps of 10, or 50 above 200 yd) below a quarter mile, after that miles with one decimal.
- If a search finds no way, it logs one warning and tries again after 3 s. Any other error logs one warning, stops guiding, and draws nav_r1's picture.
- The test car: when it takes a wrong turn, it leaves at the next turn and drives along a real road towards some other place until the new way is there.

FINISHED: job 19
