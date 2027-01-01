# Job 23: telling the sat-nav where to go

In a car, Tab now opens the list of places with the heading "WHERE TO?". A number, or a few letters and Enter, and the screen in the dashboard guides him there. On foot nothing changes: 60 sessions with random keys gave the same texts, jumps and keys as the untouched `places_r1.py`.

What he sees:
- The first time he sits in a car: "Tab: where to? The sat-nav shows the way".
- After choosing: "Guiding to Coral Reef". If the place is more than 80 m from where the car stops, he is told: "Guiding to The Look Out, the boardwalk     you stop in the car park, from there it is 3 min on foot".
- While it guides, the first line of the list is "Stop guiding (The Look Out)".
- At the end the screen and the voice say on which side the place lies: "your destination is on the right".
- If no road leads there: "No way there by car".
- From outside the car nobody sees the screen. Then the next turn stands in a line at the top: "0.3 miles: at the roundabout, take the second exit onto the A322      1.1 miles to go".
- While the list is open in the car, its keys belong to the list: typing W or F doesn't steer or open the door. The car rolls on meanwhile. If he gets out, the list closes.

## Into the game
1. These files go beside `walk_r7.py`: `choose_r1.py`, `car_stops.json`, `nav_r3.py`, `route_r1.py`, `route.bin`, `voice_r1.py`, `voice_r2.py`, and `roads.json.gz` (from `../satnav`, for the speed limits). `nav_r1.py`, `satnav.bin`, `places_r1.py` and `drive_r1.py` are there and stay as they are.
2. In `walk_r7.py` after the lines that import `places_r1` as PLACES:
```python
try:          # in the car the list of places tells the sat-nav where to go
    if PLACES and CAR: import choose_r1; choose_r1.wrap(PLACES, CAR)
except Exception as e: unreal.log_warning('no choosing in the car: %r' % e)
```
   `wrap` also puts `nav_r3` into `drive_r1` and loads the road map (0.14 s, once, while the game loads).
3. Nobody has recorded the voice yet. `nav_r3.speak` is None until somebody sets it; `../satnav/sentences_r2.json` lists the 1,231 pieces. Without it the screen guides silently.

If something fails, one warning is written and the old list comes back.

## Where the car stops
Many places lie away from the road. `car_stops.py` looked for the best spot for each of the 249 places and wrote `car_stops.json`: the shortest way on foot from any spot where a car may stop. Not on a trunk road or one with 40 mph and more, not on a roundabout or bridge, not within 10 m of a junction or 13 m of a bus stop, not on private roads or drives; rather a car park than a main road.
- 248 of 249 have a spot. Half of them are within 33 m on foot, 9 in 10 within 231 m. 61 are in car parks.
- None: "The sawmill, Blane's Farm", in the forest, with only private tracks. Wellington College's spot is on the college's own road, because there is no other.
- For a place that has been moved by more than 40 m since, or is new, the nearest slow road is taken while playing.

## The voice, spread out
`voice_r2.py` (made for job 21) prepares the sentences of a new way in slices. `voice_r1._prepare` cost single pictures of 4 to 11 ms. Goal: none over 2 ms. In the run below 1 of 3,494 pictures between choosing and the first sentence took 2.7 ms, the others at most 0.9 (999 in 1,000). The same choices three times more gave 8,804 pictures and none over 1.3 ms, so that one was the machine, not the script.

## `python3 test_choose.py`
```
on foot: 60 sessions with random keys, both copies the same        ok    60 the same; 24000 pictures, the list open in 13864 of them, 178 jumps 
248 spots: a car may stop at every one                             ok    none wrong; 1 on a private road, because there is nothing else; straight line to the place: half 19 m, 9 in 10 154 m
200 choices (156 in the car, 44 on foot), typed in every way       ok    0 wrong []; {'by group': 34, 'a word from the middle': 43, 'half-typed': 87, 'whole name': 36}; no way there 1
   the side in the last sentence                                   ok    {None: 39, 'left': 61, 'right': 55}; 0 wrong []
14 drives to the end, half seen from outside                       ok    66 km, the last sentence names a side in 12; nothing wrong
      from outside: "0.3 miles: at the roundabout, take the second exit onto the A322      1.1 miles to go" ... "10 yards: Sainsbury's petrol station, inside, on the right"; the voice at the end: ['you have arrived', 'your destination is on the right']
      from outside: "0.3 miles: at the roundabout, take the first exit onto Western Road      0.9 miles to go" ... "10 yards: John Nike ski slope, on the right"; the voice at the end: ['you have arrived', 'your destination is on the right']
      from outside: "0.6 miles: at the roundabout, take the second exit onto Mill Lane      2.9 miles to go" ... "10 yards: Co-op, Buckler's Park, on the right"; the voice at the end: ['you have arrived', 'your destination is on the right']
in the car: a hint once                                            ok    'Tab: where to?  The sat-nav shows the way'
Tab twice                                                          ok    WHERE TO?      press a number, or type the beginning of a name
Tab twice while it guides: it goes on guiding                      ok    The Look Out; first line "1   Stop guiding   (The Look Out)"
"Stop guiding" stops it                                            ok    'Guiding stopped'
   .. and then the line is gone                                    ok    
eleven groups while it guides: two pages, every number right       ok    3   Group 11   (22) -> WHERE TO?      Group 11      page 1 of 3
typing W and F does not steer or open the door                     ok    while open set(), W still held after closing set(), pressed anew {'W'}
Alt + Tab does not open it                                         ok    
out of the car with the list open: closed, and on foot it is the old list ok    PLACES      press a number, or type the beginning of a name; then a jump to The Golden Retriever
   .. and the sat-nav has kept its destination                     ok    Coral Reef
no way there: the sawmill in the forest                            ok    ['No way there by car']; warnings 1
   .. and the next choice works                                    ok    ('Coral Reef', 3781.3133574400767, 5.099754533581627)
no way there: a place far outside the town                         ok    ['No way there by car']; warnings ["nav_r3: 'no way to Nowhere at all'"]
a place that car_stops.json does not know: the nearest road will do ok    A place built yesterday, 5 m from it
nothing by that name: Enter and 1 do nothing                       ok    WHERE TO?      Looking for "qqqq":  nothing by that name
Play is stopped with the list open and started again               ok    PLACES      press a number, or type the beginning of a name
a fault inside: one warning, the list closes, the keys are free    ok    ["list of places, fault 1: ZeroDivisionError('division by zero')"]
   .. and next time it works                                       ok    ('Coral Reef', None, None)
a fault while drawing: on foot the old list still opens            ok    warnings 1
times (ms a picture):  in the car, nothing pressed 0.0028 on average, 99 in 100 under 0.0074;  on foot 0.0022, 0.0062
   the picture in which he chooses: 0.11 on average, worst 0.30;  the pictures after it, until the way and the voice are ready: 0.57 on average, 999 in 1000 under 0.90, worst 2.70, over 2 ms 1 of 3494
no picture over 2 ms while it finds the way and prepares the voice ok    

all right
```

## `nav_r3.py` once more
It got two small additions: `go_to(name, east, north, place)` knows where the place lies and says the side, and `tick` guides without a screen. So job 21's attacks again (`python3 ../../round2/t_nav.py nav_r3 calls drives back arrows`):
```
destination changed during the search (40 times)           ok    0 wrong
stop() during the search (40 times)                        ok    0 wrong
destination where the car stands (60 places)               ok    0 still guide or warn []; 0 of those at 0 m never say "you have arrived"
destination out of reach                                   ok    after a minute: guiding() None, screen ['Some Street', '14:05', '0 mph'], warnings 1, slowest picture 1.13 ms
destination: not a number                                  ok    guiding() None, warnings ['nav_r3: "no place: (\'not a number\', nan, 168000.0, None)"']
destination: infinite                                      ok    guiding() None, warnings ['nav_r3: "no place: (\'infinite\', inf, 168000.0, None)"']
destination: no place at all                               ok    guiding() None, warnings ['nav_r3: "no place: (\'no place at all\', None, None, None)"']
the voice raises: guides on without it                     ok    guiding() ('Crowthorne station, the platform', 8952.96755079398, 10.393040988990697), warnings ["nav_r3: RuntimeError('no sound')"]
stop() called from inside speak                            ok    warnings []
go_to called from inside speak                             ok    ("Swinley Forest, the Devil's Highway", 6189.080534397308, 6.396115669292948), warnings []
Unreal fails for 3 s in draw_line                          ok     warnings 4 ["nav_r3: RuntimeError('stand-in: draw_line fails')"]
Unreal fails for 3 s in draw_text                          ok     warnings 4 ["nav_r3: RuntimeError('stand-in: draw_text fails')"]
Unreal fails for 3 s in begin                              ok     warnings 4 ["nav_r3: RuntimeError('stand-in: begin fails')"]
Unreal fails for 3 s in clipped_text_size                  ok     warnings 4 ["nav_r3: RuntimeError('stand-in: clipped_text_size fails')"]
Unreal fails for 3 s in get_path_name                      ok     warnings 3 ["nav_r1: RuntimeError('stand-in: get_path_name fails')"]
Unreal fails for 3 s in set_texture                        ok     warnings 0 []
route.bin missing                                          ok     warnings 1, guiding() None, screen ['Some Street', '14:05', '0 mph']
route.bin cut short                                        ok     warnings 1, guiding() None, screen ['Some Street', '14:05', '0 mph']
route.bin empty                                            ok     warnings 1, guiding() None, screen ['Some Street', '14:05', '0 mph']
into another car 2 km away                                 ok    the way now starts 3 m from the new car
a second Play: the old destination is forgotten            ok    guiding() None
a second Play: the new screen gets its paint               ok    1 paints made for the new screen (nav_r1 has the same)
no destination: nav_r1 line by line (200 places)           ok    0 differ

nav_r3: 1316 roundabouts; arrow off by 5 degrees in the middle, 19 in 9 of 10; over 60 off: 0; points to the other side: 0
the arrow at a roundabout points where the road goes       ok    0 of 1316 point to the other side

nav_r3: 105 wayward drives, 92 s of computing
  arrived 105 of 105  (by length of picture: 5 ms 15 of 15, 17 ms 15 of 15, 33 ms 15 of 15, 100 ms 15 of 15, 250 ms 15 of 15, 5-250 ms 15 of 15, 60 a second with long ones ms 15 of 15)
  869 turns passed: never said 0 (and 2 within 10 s of a new way), said under 4 s before 3; 1929 sentences, with a piece nobody recorded 0, overlapping 0, twice within 12 s 0; drawings with bad text 0; drives with a warning 0; never a new way when driving back 0
  driving back along the way: a new way after 10 s on average, 17 s at worst (19 times)
  pictures with a slice of search      3135: average 0.5541 ms, 99 in 100 0.704, worst 3.04, over 2 ms 1
  pictures with nothing to do       1753801: average 0.0007 ms, 99 in 100 0.002, worst 0.56, over 2 ms 0
  drawings                           101346: average 0.7305 ms, 99 in 100 1.450, worst 7.53, over 2 ms 47
  not said, but within 10 s of a new way (2):
      (25, '250', 1.0, 485518, 166077, 'straight on', '', '123 m, 0.0 s after the way began')
      (72, '33', 1.6, 489680, 171226, 'right', 'Chavey Down Road (B3017)', '8 m, 0.1 s after the way began')
  late (3):
      (25, '250', 1.0, 488626, 170012, 'right', 'Juliet Gardens', 'said 3.2 s before')
      (88, '250', 1.6, 487806, 166202, 'right', '', 'said 3.5 s before')
      (101, '100', 1.2, 487435, 169404, 'roundabout', 'Millennium Way (A329)', 'said 3.6 s before')
drives                                                     ok    see above

nav_r3: 35 drives that turn back on the way, 28 s of computing
  arrived 35 of 35  (by length of picture: 5 ms 5 of 5, 17 ms 5 of 5, 33 ms 5 of 5, 100 ms 5 of 5, 250 ms 5 of 5, 5-250 ms 5 of 5, 60 a second with long ones ms 5 of 5)
  291 turns passed: never said 0 (and 1 within 10 s of a new way), said under 4 s before 1; 655 sentences, with a piece nobody recorded 0, overlapping 0, twice within 12 s 0; drawings with bad text 0; drives with a warning 0; never a new way when driving back 0
  driving back along the way: a new way after 10 s on average, 14 s at worst (35 times)
  pictures with a slice of search      1093: average 0.5270 ms, 99 in 100 0.681, worst 2.87, over 2 ms 1
  pictures with nothing to do        680707: average 0.0006 ms, 99 in 100 0.001, worst 0.13, over 2 ms 0
  drawings                            36848: average 0.6109 ms, 99 in 100 1.243, worst 2.49, over 2 ms 5
  not said, but within 10 s of a new way (1):
      (25, '250', 1.0, 485518, 166077, 'straight on', '', '123 m, 0.0 s after the way began')
  late (1):
      (25, '250', 1.0, 488626, 170013, 'right', 'Juliet Gardens', 'said 2.5 s before')
drives that turn back                                      ok    see above

nav_r3: 26 of 26 attacks held
```

## What isn't good enough
- Only tried against stand-ins, never in Unreal.
- **In the west the car stops too early.** The road data of the sat-nav end at about E 484,900. So the Coppid Beech Hotel, the ski slope, Jennett's Park, Easthampstead Park, Newbold College and Amen Corner are 330 to 850 m on foot from where it stops, and the Jack o'Newbury a kilometre. With roads up to E 482,000 in `roads.json.gz`, `car_stops.py` and `route_r1.build` would put it right.
- "M&S" can't be typed, neither here nor on foot, because `places_r1.py` doesn't know the key for "&". Another word of the name, or the groups, lead there.
- He can't choose with a gamepad, as on foot.

FINISHED: job 23
