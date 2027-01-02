# Job 47: people on the pavements

*1 January 2027. The script shows nobody until somebody writes `show('two')` or `show('all')`. All tests pass with the stand-in. Nothing has run in Unreal.*

**When they go in.** The owner left it to us (1 January, evening). I say: yes, but last, in two parts.
1. **The two at the bus stop in Crown Wood,** once everything else on Sunday's list is in and there is an hour left. One sees at once whether the figures are good enough: their materials, their feet on the ground, which way they look.
2. **Everybody,** only when these two look right, and after the three car parks stand. The car parks change the ground and what is in the way, so `look_over()` would have to be done twice otherwise (five people walk through The Avenue's hall).

![where they walk at two o'clock](look/plan_1400.jpg)

| file | what |
|---|---|
| `walkers_0800.bin`, `_1400`, `_1730`, `_2135` | one hour each: where everybody is at every second, in step with the cars of the same hour |
| `walkers_r1.py` | the game's side: plays them, shows at most 60 within 150 m. Python 3.11, standard library only |
| `make_walkers.py`, `ways.py`, `clear.py` | made the files: who goes where, where one may walk, when a road is free |
| `check_walkers.py`, `test_walkers.py`, `unreal.py` | the tests, and the stand-in for Unreal |
| `draw_walkers.py`, `film.py`, `look/` | the four hours as plans; `film_1400.mp4`: ten seconds in Union Square as the script would show them, on an empty ground |

The figures are the eleven of job 42: `../people/rocketbox` (three, they come most often) and `../people/r2` (eight). They have new movements: `stop`, `halt` and `go`, so that nobody freezes in the middle of a step.

## Putting it in
`install_r4.py G T do 13` brings the script, the files and three places in `walk_r7.py` (the third since 2 January: `WALKERS.reset()` when a game begins; without it nobody was there from the second Play on, 43 people in the first game and 0 in the second, now 43 in both). Then once in the editor, the whole town loaded as for `walk_all.py`, not while playing:
```
import walkers_r1 as W
W.bring_in(r'...\bracknell_check\bench\people')      the eleven figures with their movements
                                                     now their materials, as for the drivers of job 42; they need the tick "used with skeletal mesh"
W.prepare()                                          68 hidden actors; save the map
W.look_over()                                        how high the ground is on all their ways, and what stands there: 2 million places an hour, some minutes
```
**First show him the two at the bus stop:** play, `W.show('two')`, then P (Crown Wood). They stand 3.5 and 4.5 m in front of him with their feet to the kerb, blink, and look round for the bus. This needs no `look_over()`.

![the two at the stop, on an empty ground](look/two_at_the_bus_stop.jpg)

Then `W.show('all')` at 8:00, 14:00, 17:30 or 21:35, in Union Square. `W.share(.3)` shows fewer, `W.show(None)` nobody, `W.status()` says what it sees. For good: `SHOW` at the top of the script.

**What to look at first:** do they look where they go? If they walk sideways, the import has turned them: `FRONT` at the top, 90 or -90. Do their feet slide? Then the import has changed how long a step lasts; `bring_in()` says so.

`look_over()` writes `walkers_blocked.json`: every place where a wall, a lamp or a bush of yours stands in somebody's way. Who can goes round it, up to a metre to the side. Who can't is left out. **Push that file, please:** then I make the ways anew around those places.

## How many, and where the numbers come from
| | 8:00 | 14:00 | 17:30 | 21:35 |
|---|---|---|---|---|
| people in the file | 591 | 664 | 683 | 205 |
| out at one time | 460 | 532 | 548 | 173 |
| within 150 m of Union Square, on average (most) | 53 (69) | 121 (141) | 101 (124) | 47 (58) |
| The Avenue | 41 (53) | 78 (97) | 67 (86) | 30 (43) |
| Princess Square | 15 (26) | 33 (42) | 31 (49) | 15 (25) |
| bus station | 9 (18) | 13 (20) | 17 (31) | 9 (17) |
| railway station | 5 (14) | 6 (15) | 11 (18) | 5 (13) |
| a street with houses (Ringwood) | 0 (2) | 0 (2) | 1 (3) | 0 (3) |
| get on or off a bus | 157 | 174 | 178 | 24 |
| come or leave by train | 37 | 31 | 35 | 27 |

That is what the files hold. The game shows half of it (`SHARE = .5`), because the job says "few".

**What I could look up**
- People in England walk on 325 stages of their trips a year and about 80 minutes a week ([National Travel Survey 2023](https://www.gov.uk/government/statistics/walking-and-cycling-statistics-england-2023/walking-and-cycling-statistics-england-introduction-and-main-findings-national-travel-survey)). Some 80,000 people live in the drawn part of the town. That makes about 1,400 on foot at once at eight, 1,100 at two and at half past five, 300 at 21:35. The files hold a third to a good half of that.
- Bracknell station: 1,490,668 in and out in 2022/23, so some 4,800 on a working day ([RailwayData](https://railwaydata.co.uk/stations/overview/?TLC=BCE)).
- Buses: 1.8 million journeys a year in Bracknell (Bracknell News, for 2017). The Lexicon: 13.6 million visitors in 2023 (Retail Times), 37,000 a day.

**What is my guess:** how those numbers fall on the four hours, and where people go: to school, the station, the shops, a bus stop, home, or round the block (`GOALS` in `make_walkers.py`).

## What they do
- **They keep to the map's pavements, paths, squares and underpasses,** and cross a road only at a crossing, or the short way over a side street. Before a road they go a little slower or faster, so that they come when no recorded car or bus is near. If that isn't enough, they wait at the kerb. At crossings with lights they wait for the green man.
- **At bus stops** they wait for the buses of the recorded Monday, get in at the door and come out of it. **At the station** they come and go with the trains.
- **Nobody walks through anybody:** the nearest that two come is 0.55 m from middle to middle.
- **They step aside for the player,** 75 cm, and never come nearer than 64 cm. They have no collision: he can't get stuck on them.
- **Nobody appears or goes in his sight.** Somebody is shown when he comes within 150 m and is behind the player or behind a wall. He goes again beyond 170 m, unseen. So who stands in plain sight when the player comes round a corner isn't there until he has looked away once. In the second after a jump (1 to 0, P, T) all come at once, as the cars do.

## What I don't know, and what isn't good
- **Many streets with houses have no pavement in OpenStreetMap,** so hardly anybody walks in them, and the plan above has large empty parts. 87 of the 168 bus stops have no mapped pavement either: nobody waits there. Lines of your own pavements would help.
- **Where the station's doors are.** They are under the office block over it, and I don't have their place. People come and go in the open on the forecourt: E 486872, N 168985. With the place of the doors I can move them (`STATION`).
- **No children,** because there are none among the figures. So at 8:00 only grown-ups go to the schools' gates and home again. No bags, prams or dogs, nobody runs, nobody goes into a shop.
- Eleven figures for 60 people: one sees the same coat twice.
- Nobody at the other six times of day.
- **Playing a movement backwards** is untested in Unreal. Who stands does it in the second half of his last round, so that he ends in the pose in which he sets off. If it looks wrong, take the line with `m.back` out of `_tick`; then he twitches a little when he sets off.

## Tests
`python check_walkers.py 1400` (the file against the roads, the recorded cars and buses, and each other)
```
14:00   664 people: talk 22, bus 174, train 31, centre 107, town 330
1. 3638 times somebody crosses a road, at most 16 s on it; 7 times somebody touches a road without crossing it, 1 of them more than 25 cm: [(0.94, 512, 3599.0, -677.4, -2759.7, 2.4)]; stands on a road: 0 s []
2. nearer than 30 cm to a car: 0 times, to a bus: 0; the worst: []
3. the nearest that two come: 0.56 m; nearer than 50 cm: 0 pairs
4. 169 times over a crossing with a green man, 0 of them while he is red []
5. pace against his figure's own: half the time 0.98, 1 in 100 under 0.77, 1 in 100 over 1.11; length of a step against the figure's: 0.99 to 1.00 (98 in 100); turns: 1 in 100 faster than 39 degrees a second, the fastest 245
   faster than 2.2 m/s for a moment: 0 times, []
6. beside every path and square: 0.007 % of the time (people at bus stops: 46): [(24, 3419.5, -107.4, 489.1), (24, 3420.0, -107.7, 488.4), (24, 3420.5, -107.9, 487.7)]
   28 % of the time in the shopping streets
7. begins or ends at a door of a bus: 174, all of them inside one: True []
   begins or ends in the open in the middle of the hour: 31
8. at one time 532 on average (0 to 589); within 150 m, of all that the file holds: Union Square 121 (most 141); The Avenue, The Lexicon 78 (most 97); Princess Square 33 (most 42); Bracknell station 6 (most 15); Bus station 13 (most 20); Crown Wood shops 1 (most 3); Ringwood (a quiet street) 0 (most 2)
all right   (135 s)
```
`python test_walkers.py 1400` (the script in a made-up town with hills, 2,355 houses and hedges, 218 bridges, and a lamp post in the way of 245 people)
```
2. look_over: a town with 2355 houses and hedges, 218 bridges over paths, 25 lamp posts in the way: 39 s
   ground: 0.0002 of the keys more than 3 cm off, the most 6 cm
   245 people would walk into a post: 2 of them are left out, 243 go round it, 0 still touch it; left out without a post near them: 0 (walkers_blocked.json names: [('SM_Lamp', 65)])
3. the two at the bus stop
   rb_woman_40 and rb_man_60, 4.3 m and 5.2 m from the player, a shelter stood where the first one wanted to stand; moved 0 times each; 0.0011 ms a picture
4. the game
   standing in Union Square, looking round slowly  60 shown at most,  429 came,  370 went, before his eyes 0 and 0; 0.01 m from the file on average, 0.05 at most; feet 0.0 cm off the ground (1 in 100 over 0); steps 0.99 to 1.01 of his pace; wrong movement 0; nobody faster than 2.9 m/s; 0.15 ms
      nobody who walks came nearer to him than 66 cm
   standing there, always looking the same way     60 shown at most,  102 came,   42 went, before his eyes 0 and 0; 0.01 m from the file on average, 0.05 at most; feet 0.0 cm off the ground (1 in 100 over 0); steps 0.99 to 1.01 of his pace; wrong movement 0; nobody faster than 2.4 m/s; 0.18 ms
      nobody who walks came nearer to him than 75 cm
   along The Avenue on foot                        60 shown at most,  598 came,  538 went, before his eyes 0 and 0; 0.01 m from the file on average, 0.05 at most; feet 0.0 cm off the ground (1 in 100 over 0); steps 0.99 to 1.01 of his pace; wrong movement 0; nobody faster than 1.7 m/s; 0.13 ms
   down to Princess Square, running                60 shown at most,  267 came,  237 went, before his eyes 0 and 0; 0.01 m from the file on average, 0.05 at most; feet 0.0 cm off the ground (1 in 100 over 0); steps 0.99 to 1.01 of his pace; wrong movement 0; nobody faster than 2.1 m/s; 0.10 ms
   round the bus station                           14 shown at most,   16 came,    5 went, before his eyes 0 and 0; 0.01 m from the file on average, 0.05 at most; feet 0.0 cm off the ground (1 in 100 over 0); steps 0.99 to 1.01 of his pace; wrong movement 0; nobody faster than 1.5 m/s; 0.04 ms
   by car through the town at 30 mph               44 shown at most,   74 came,   74 went, before his eyes 0 and 0; 0.01 m from the file on average, 0.05 at most; feet 0.0 cm off the ground (1 in 100 over 0); steps 0.99 to 1.01 of his pace; wrong movement 0; nobody faster than 1.5 m/s; 0.04 ms
   jumps across the town                           60 shown at most,  101 came,  101 went, before his eyes 0 and 0; 0.01 m from the file on average, 0.05 at most; feet 0.0 cm off the ground (1 in 100 over 1); steps 0.99 to 1.02 of his pace; wrong movement 0; nobody faster than 2.1 m/s; 0.05 ms
   the hour ends and begins again                  60 shown at most,  481 came,  422 went, before his eyes 0 and 0; 0.01 m from the file on average, 0.05 at most; feet 0.0 cm off the ground (1 in 100 over 0); steps 0.99 to 1.01 of his pace; wrong movement 0; nobody faster than 2.2 m/s; 0.13 ms
   the buses are out of step: nobody gets on       19 shown at most,   25 came,    7 went, before his eyes 0 and 0; 0.01 m from the file on average, 0.05 at most; feet 0.0 cm off the ground (1 in 100 over 0); steps 0.99 to 1.01 of his pace; wrong movement 0; nobody faster than 1.6 m/s; 0.05 ms
   from one movement to the next, seconds of film between the two poses: walk to stop 33 times, half under 0.01, 9 in 10 under 0.01; stop to stand 34 times, half under 0.02, 9 in 10 under 0.02; stand to go 42 times, half under 0.02, 9 in 10 under 0.02; go to walk 40 times, half under 0.01, 9 in 10 under 0.01
   half of them                                    60 shown at most,   61 came,    1 went, before his eyes 0 and 0; 0.01 m from the file on average, 0.06 at most; feet 0.0 cm off the ground (1 in 100 over 0); steps 0.99 to 1.01 of his pace; wrong movement 0; nobody faster than 2.7 m/s; 0.10 ms
   the cars are switched off: people walk on (11898 moves), nobody by more than 7 cm from one picture to the next
   a time without a file, show(None): nobody; free actors 68 of 68
5. the time in Python, ms a picture (this machine; what Unreal needs for its own calls is not in it)
   all of the file        Union Square             60 shown: 0.089 on average, 0.119 in 95 of 100 at most, 0.26 the slowest
   all of the file        The Avenue, walking      50 shown: 0.059 on average, 0.090 in 95 of 100 at most, 0.15 the slowest
   all of the file        bus station              18 shown: 0.033 on average, 0.053 in 95 of 100 at most, 0.08 the slowest
   all of the file        by car past the centre   47 shown: 0.061 on average, 0.101 in 95 of 100 at most, 0.15 the slowest
   all of the file        a quiet street            1 shown: 0.017 on average, 0.023 in 95 of 100 at most, 0.07 the slowest
   half of them, as set   Union Square             59 shown: 0.061 on average, 0.088 in 95 of 100 at most, 0.13 the slowest
   half of them, as set   The Avenue, walking      30 shown: 0.037 on average, 0.058 in 95 of 100 at most, 0.10 the slowest
   half of them, as set   bus station               6 shown: 0.017 on average, 0.027 in 95 of 100 at most, 0.06 the slowest
   half of them, as set   by car past the centre   35 shown: 0.042 on average, 0.072 in 95 of 100 at most, 0.19 the slowest
   half of them, as set   a quiet street            1 shown: 0.011 on average, 0.016 in 95 of 100 at most, 0.05 the slowest
   reading the file, once: 114 ms
all right   (75 s)
```
The other hours:
```
check_walkers.py 0800: all right   (131 s)
check_walkers.py 1730: all right   (93 s)
check_walkers.py 2135: all right   (34 s)
test_walkers.py 0800: all right   (60 s)
test_walkers.py 1730: all right   (62 s)
test_walkers.py 2135: all right   (42 s)
```
What Unreal itself needs for moving 60 components and their skeletons isn't in these numbers. I can't measure it here.

FINISHED: job 47
