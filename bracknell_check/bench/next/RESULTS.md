# Job 24: no more long waits (30 December 2026)

**`next_r1.py`** and its data **`next_times.json`** go into the game. On a platform, or within 8 m of a bus stop, Q says what comes next:

    Next train: Reading, platform 2, 14:50, in 12 minutes.   Q again skips the wait
    Next bus: 172 to Bracknell Bus Station, 10:28, in 28 minutes.   Q again skips the wait

Q again within 6 s moves the whole game to 40 s before the train stands at the platform, or 25 s before the bus is at the stop. Never back, never more than 90 minutes, nothing if nothing comes. Who has stood there for 5 s is told of the key once a game; the list of the key H has a line for it.

It works in the **real `walk_r7.py`** with the real boards, signals, sounds, cars, lights and light of the day; only Unreal itself and the moving players are stand-ins. **It has not run in Unreal.**

## Into the game
1. `next_r1.py` and `next_times.json` beside `walk_r7.py`.
2. In `walk_r7.py`, after the lines that import `places_r1` (and after job 23's line, if that is in; the order does no harm):

       try: import next_r1; next_r1.wrap(PLACES)          # Q on a platform or at a bus stop: what comes next, and no waiting for it
       except Exception as e: unreal.log_warning('no skipping of waits: %r' % e)
3. Worth doing at the same time, one place in `walk_r7.py`: `SOUND.tick(...)` gets the hour of the key T. With `(CW.hour() if CW else None) or` in front of it, as `TRAFFIC.tick` two lines further has it, the town gets quieter at the right hour also after a skip.

`next_r1` has `next_train(station, side, now)` and `next_bus(stop, now)`: a dict with where to, route or platform, when it comes, when it leaves, how long to wait. `now` is the second of the day.

## What it goes by
- **Trains:** the boards' files say when a train *leaves* and where to; when it *comes to a stand* stands in the file that moves the trains (`sound/sound2/trains.bin`), 30 or 40 s earlier. The 40 s count from there. All 154 trains of the boards were found among the moving ones, and the other way round. Crowthorne has no board file: its 48 trains come from the moving ones, "Guildford" and "Reading" as `ride_r2` says it (many of the first go on to Redhill and Gatwick).
- **Buses:** `times_at_stops.csv.gz`, only where `stops_here` is 1; not at the last stop in the town centre, where everybody gets off. 181 stops, 6,296 buses.
- **Where the buses go** isn't in that table. The words come from the operators' own timetable data (Bus Open Data Service, South East, 30 December 2026, Open Government Licence v3.0) for the journey at the same time, and so does the number where it is the **4a**: the table writes 4 for both; on round trips, where the bus only says "Bracknell", the part of the town farthest away as long as it still drives there, then "Bracknell Bus Station".
- **The platform** is found by the track beside it (up to 9 m from its middle, eye 1.5 to 4.2 m above the rails), so not on the footbridge, in the subway or in the car park.

## Every script in `all_scripts/game` that reads the clock, and what a jump of 1 to 90 minutes does to it
"The clock" is the position of the buses' player (`ride_r2._clock`); beside it stands the hour of the key T, which most scripts use.

| script | what it reads | in a jump |
|---|---|---|
| `walk_r7` | `clock()` sets buses and trains; one second after the start it does so once by itself | `next_r1` calls it, once for each way the players count (after midnight the buses have hour 24, the trains 00). In the first second of a game Q does nothing |
| `boards_r1` | `RIDE._clock`, every 0.2 s; looks for the first train anew each time | copes: right within 0.2 s, also over midnight |
| `ride_r2` | `_clock` itself; the next stop on the bus's screen, twice a second, only on board | copes. Q does nothing on board |
| `ride_r1` | no clock, but holds on to one bus; when that bus's hour ends it looks for it within 40 m for 2 s | would lose the bus. Nobody is on board when Q works |
| `sky_r1` | no clock: the light stands still between two presses of T | wouldn't notice. `next_r1` gives it the sun of the new time as its next goal; it moves there in 2.5 s, as after T. Because the light "as built" isn't the true one of two o'clock, the difference fades over two hours; otherwise the first skip would throw the shadows round |
| `winter_r1` | the hour of T | copes, but L sets everything to the entry of its own list nearest to *T's* hour, so after a skip it can go back. Better: in `_season`, `h = getattr(sys.modules.get('crownwood_r1'), 'S', {}).get('hour') or ...` |
| `crownwood_r1` | `hour()`: the hour the cars keep | copes: `next_r1` writes the new hour there; T, L, P and a new game take it out again |
| `sound_r1` | the hour of T, for the quiet of the night | doesn't notice; see 3. above |
| `arrive_r1`, `drive_r1`, `grass_r1`, `look_r1`, `rain_r1`, `tour_r1`, `tour_r2` | no time of day | nothing |
| `live_buses_c1`, `live_buses_c2`, `live_trains_c1`, `train_look_r1` | make the sequences, in the editor | don't run in the game |
| `walk_r5`, `walk_r6`, `game_look`, `pie_test` | older versions and tests | not in the game |

In the game, but kept elsewhere in this folder:

| script | what it reads | in a jump |
|---|---|---|
| `rail_signals_fixed` | `RIDE._clock`, every picture | copes: all signals right in the next picture |
| `sound_r2` | `RIDE._clock` once a second, counts on by itself in between | what lies in the skipped time isn't played. But for up to a second it would count on in the old time, and announcements already in the queue would go on: `next_r1` ends both. The first call, two minutes before the train, is skipped with the wait; "the train now approaching", 26 s before, comes 14 s after the skip |
| `traffic_r1`, `traffic_r2` | `CW.hour()` or T for the choice of the recording, then a second of their own | wouldn't notice. `next_r1` loads the recording of the new time and sets its second to the buses'. All cars are new ones after it; that can be seen |
| `lights_r1` (job 30) | the recording's second; `in_step` asks `RIDE._clock` every 0.5 s | copes. `next_r1` lets it wait half a second, so that it doesn't ask in the very picture of the jump |
| `nav_r1`, `nav_r3` | `RIDE._clock`, for the time on the car's screen | copes. Q does nothing in a car |
| `places_r1` | `after_clock`: hands the hour to the older trains (key U) | is told by `walk_r7.clock`. `trains_old_r1.py` isn't in this folder: **not tested** |

Trains and buses on the way: they are where the timetable has them at the new time, because the players show whatever that second holds. Recordings without lights (all but 08:00, 14:00 and 17:30) fit the buses only in their first 20 minutes, with or without Q.

## What was tested
`python3 test_next.py`: for every train of the day and 300 bus stops he stands there at a random time, presses Q and Q. Then the clock must be right, and one second later the players, four boards, 23 signals, the sounds, the recording of the cars and its second, the light and the older trains must show what they would have shown if the time had simply passed.

    next_train and next_bus at 20000 random seconds  ok    0 wrong []; 6 platforms with 202 trains, 181 stops with 6296 buses
    the 202 trains: Q, Q, and everything that has a clock  ok    0 wrong []; 200 skipped to, 2 after one o'clock at night only told; announced on the right platform 25 of 25; 131 s of computing
    300 stops at random times  ok    0 wrong []; {'skipped': 241, 'too far': 52, 'too soon': 7}; 147 s of computing
    where the platforms are  ok    33000 of 33000 places on them found; on the bridge, under them or 12 m behind: 0 taken for a platform; the five places of the list: right
    a kilometre from any platform or stop: nothing  ok    ''
    8.5 m from a stop: nothing; 7.5 m: the next bus  ok    'Next bus: 172 to Bracknell Bus Station, 10:28, in 28 minutes.   Q again skips the wait'
    the second Q after more than 6 s only asks again, the third one skips ok    10:28
    Q held down for 8 s asks once  ok    
    it comes in 30 s: told, nothing skipped  ok    Next train: London Waterloo, platform 1, 10:00, in less than a minute
    it stands there: told, nothing skipped  ok    Next train: London Waterloo, platform 1, 10:00, it is here
    between the two Q the moment has passed: not back  ok    3.9 s after the first Q
    90 minutes on: yes; 90 minutes and 20 s: no  ok    Bracknell, adj Whistley Close: [('Next bus: 156 to Bracknell Bus Station, 10:33, in 90 minutes.   Q again skips the wait', 0.5499999999883585), ('Next bus: 156 to Bracknell Bus Station, 10:33, in 91 minutes', -5419.166666666679)]
    over midnight: the buses go on with hour 24, the trains with 00  ok    Next train: Reading, platform 2, 00:20, in 29 minutes.   Q again skips the wait | buses 00:18 of hour 24, trains 00:18 []
    the last train at 01:19: no buses at that hour, so the clock cannot go there: told, nothing skipped ok    Next train: Reading, platform 2, 01:19, in 24 minutes
    three o'clock in the morning: told, nothing skipped  ok    Next train: London Waterloo, platform 1, 06:00, in 4 hours
    the light is as built at two, the true one from four, and moves gently ok    at most 15.2 degrees in ten minutes; the true sun 4.4
    in the air Q is "down"  ok    
    in a car: nothing; got out: it works  ok    Next train: London Waterloo, platform 1, 10:30, in 29 minutes.   Q again skips the wait
    on a bus: nothing  ok    
    typing "que" in the list of places is no question  ok    queq
       .. and once it is closed it is  ok    Next train: London Waterloo, platform 1, 10:30, in 29 minutes.   Q again skips the wait
    T after a skip: everything at the time of T  ok    17:30, cars of 1730
    who only stands there is told of Q once a game  ok    ['Q: what comes next, and no waiting for it']
    a map without moving buses: nothing, and no warning  ok    []
    the trains have no hour 10: told, nothing skipped  ok    Next train: London Waterloo, platform 1, 10:30, in 27 minutes
    together with job 23, whichever is put on first: the game asks its own list once a picture, Q works ok    [True, True]
    a fault inside: one warning, then it is off and the game goes on ok    ["no skipping of waits: ZeroDivisionError('division by zero')"]
    the list of the key H names Q  ok    Q  on a platform or at a bus stop: what comes next   (Q again: no waiting for it)
    cost (ms a picture): on a platform 0.0003 on average, 99 in 100 under 0.0006, worst 0.021;  on a platform, before the hint 0.0010 on average, 99 in 100 under 0.0187, worst 0.191;  in the forest 0.0005 on average, 99 in 100 under 0.0046, worst 0.033;  the first Q 0.05, the second 0.03, or 195 if it leads to another recording of the cars (without what Unreal needs to move buses and trains);  reading next_times.json 3.9, once
    
    all right

Two faults came out on the way and are mended: on the outside of a bend of the track there were strips a few centimetres wide where he didn't count as on the platform; and in job 30's recordings the cars were a second or more off after a skip, because their file is half a second longer than the hour.

## Not good enough, or worth knowing
- **After one o'clock at night** the buses' player begins its day again at 02:00, while the trains go on. Boards and signals follow the buses, so they show 02:00 then. The game has that fault without Q too. It also means that the two trains after 01:00 are named, but Q can't go there.
- Q is also Unreal's own key for "down" (`walk_r7.fly` says so): on foot the eye should nod by some 6 cm at a short press before `walk_r7` lifts it again. Reckoned, not seen.
- Bus stops in Crowthorne aren't in the table: Q says nothing there. Buses that only pass aren't named.
- At the bus station each bay is a stop of its own, and he must be within 8 m of it; in the middle between them Q says nothing.
- Pressing Q again leads to the train after that only when the first has left: while it stands there he reads "it is here".
- To look at in Unreal: whether the picture stands still for a moment when buses and trains of another hour are loaded (T does the same), and 0.2 s for another recording of the cars.

## Changed elsewhere
My own `nav/choose_r1.py` (job 23) hands on what others have put on `places_r1.tick` and leaves it in place when it switches itself off, so that both can be put on in either order. Its tests still pass.

## If the timetable changes
`python3 make_next.py [timetable.csv.gz]` writes `next_times.json` anew, also from job 25's Saturday and Sunday (`../buses/weekend/times_saturday.csv.gz`). The trains stay those of the Monday.

FINISHED: job 24
