# Job 33: the sat-nav in the west (31 December 2026)

**The car now drives to the door in the west, too.** Coppid Beech Hotel, the ski slope, Jennett's Park, Easthampstead Park, London Road at Amen Corner and the Jack o'Newbury were 330 to 1,090 m on foot from where it stopped; now it is 8 to 35 m. Ways in the rest of the town are the same as before, all 2,000 of 2,000.

| file here | takes the place of | |
|---|---|---|
| `route.bin` | `route.bin` | the roads for the car, 7,271 and 871; loads in 0.04 s |
| `roads.json.gz` | `roads.json.gz` | the same roads as text; the voice takes its speed limits from it |
| `car_stops.json` | `car_stops.json` | where the car stops for each place |
| `walk_r2.bin` | `walk_r2.bin` | the walkers' map |
| `place_facts_r3.json` | `place_facts_r2.json` | facts about the 249 places; 19 have changed, all in the west |
| `sentences_r3.json` | `sentences_r2.json` | the 1,366 pieces of the voice |
| `new_names.txt` | | the 135 street names among them that are new; none has gone |
| `paths.json.gz` | | only for making it all again: `make_west.py` |

No script changes: `route_r1.py`, `walk_route_r2.py`, `choose_r1.py`, `nav_r3.py` and `voice_r2.py` stay as they are, with the same calls. Copy the files over, all of them together, because the stops in `car_stops.json` lie on roads that only the new `route.bin` knows.

## Still further than 60 m
- **King's Academy Easthampstead Park:** its drive is private, and the car doesn't stop on private roads. 210 m on foot to the drive and 69 m across the grounds.
- **Newbold College:** all its roads are private; 372 m from Popeswood Road.
- **Cain Road, Amen Corner:** Cain Road is a 40 mph road, where the car doesn't stop; 173 m from the nearest car park.

## Where the two halves meet
- 75 roads of the west join an old one, at 81 points. No road ends less than 8 m from one of the other half without joining it, but for one pair: Grouse Meadows and Capercaillie Close end 6 m apart. OpenStreetMap still had that gap on 31 December, and no path across it, so I left it.
- 609 of the 638 roads that cars may use in the west can be reached and left again. The other 29 are nearly all service roads behind private ones, or without a join in the data. In the old half it is the same with 5 in 100 service roads.

## `python3 test_west.py`
```
1. from Bracknell station to the 20 places in the west and back
| place | by car there | back | the car stops | before | on foot from the station |
|---|---|---|---|---|---|
| John Nike ski slope | 4.0 km, 5 min | 3.7 km, 5 min | John Nike Way, 22 m on foot | 649 m | 3.5 km |
| Coppid Beech Hotel | 3.9 km, 5 min | 3.9 km, 5 min | car park, 12 m on foot | 810 m | 3.8 km |
| John Nike Way | 3.9 km, 5 min | 3.9 km, 5 min | John Nike Way, 7 m on foot | 751 m | 3.6 km |
| Cain Road, Amen Corner | 3.1 km, 4 min | 3.2 km, 4 min | service road, 173 m on foot | 173 m | 3.0 km |
| London Road, Amen Corner | 3.4 km, 5 min | 3.4 km, 4 min | Mutton Oaks, 22 m on foot | 327 m | 3.1 km |
| Jennett's Park, Sparrowhawk Way | 4.0 km, 5 min | 4.0 km, 5 min | car park, 35 m on foot | 785 m | 3.2 km |
| Jennett's Park, the shop and school | 4.1 km, 5 min | 4.1 km, 5 min | Tawny Owl Square, 21 m on foot | 613 m | 3.4 km |
| Peacock Farm | 3.4 km, 5 min | 3.0 km, 4 min | Grouse Meadows, 35 m on foot | 116 m | 2.9 km |
| Jennett's Park, Webster Close | 3.5 km, 4 min | 3.2 km, 4 min | service road, 44 m on foot | 258 m | 3.1 km |
| Binfield village, the shops | 4.1 km, 6 min | 4.1 km, 5 min | service road, 1 m on foot | 141 m | 3.9 km |
| Binfield library and Memorial Hall | 4.2 km, 6 min | 4.2 km, 5 min | service road, 73 m on foot | 120 m | 4.4 km |
| The Victoria Arms | 4.6 km, 6 min | 4.5 km, 6 min | Red Rose, 68 m on foot | 162 m | 4.5 km |
| The Jack o'Newbury | 5.1 km, 6 min | 4.9 km, 5 min | Terrace Road North, 22 m on foot | 1092 m | 5.1 km |
| Binfield, Stevenson Drive | 4.9 km, 7 min | 4.8 km, 6 min | Stevenson Drive, 4 m on foot | 248 m | 4.8 km |
| Binfield, Red Rose | 4.4 km, 6 min | 4.3 km, 6 min | Red Rose, 4 m on foot | 131 m | 4.3 km |
| St Mark's Church, Popeswood | 3.2 km, 5 min | 3.2 km, 4 min | service road, 6 m on foot | 61 m | 3.0 km |
| Newbold College | 3.3 km, 5 min | 3.3 km, 4 min | Popeswood Road, 372 m on foot | 372 m | 3.2 km |
| Popeswood Road | 3.0 km, 4 min | 3.0 km, 4 min | Popeswood Road, 7 m on foot | 7 m | 2.8 km |
| King's Academy Easthampstead Park | 5.1 km, 6 min | 4.6 km, 6 min | Penwood Gardens, 620 m on foot | 451 m | 3.7 km |
| Easthampstead Park | 5.3 km, 7 min | 5.2 km, 6 min | car park, 8 m on foot | 845 m | 4.0 km |

2. the places that were too far on foot (RESULTS_23.md), and all others in the west
   Coppid Beech Hotel                      810 m before, now  12 m (car park)
   John Nike ski slope                     649 m before, now  22 m (John Nike Way)
   Jennett's Park, Sparrowhawk Way         785 m before, now  35 m (car park)
   Jennett's Park, the shop and school     613 m before, now  21 m (Tawny Owl Square)
   Easthampstead Park                      845 m before, now   8 m (car park)
   King's Academy Easthampstead Park       451 m before, now 620 m (Penwood Gardens): its drive is private, and no car stops there.  Really it is nearer than before: 210 m on foot to the drive and 69 m across the grounds (from the old spot 375 and 69 m); car_stops.py counts metres beside the paths and on private ways several times over
   Newbold College                         372 m before, now 372 m (Popeswood Road): all roads of the college are private
   Cain Road, Amen Corner                  173 m before, now 173 m (service road): Cain Road is a 40 mph road, where no car stops; this is the nearest car park
   London Road, Amen Corner                327 m before, now  22 m (Mutton Oaks)
   The Jack o'Newbury                     1092 m before, now  22 m (Terrace Road North)
   all 248 places: on foot half within 25 m (before 33), 9 in 10 within 184 m (before 231); further than before: ["King's Academy Easthampstead Park"]

3. 2000 ways between places outside the west: the same 2000

4. 81 points lie in both halves; 75 roads of the west meet an old one there
   638 roads of the west that cars may use: 609 can be reached from the station and left again.  The other 29: service 26, London Road 1, Muir Gate 1, residential 1 (in the old half 5 in 100 service roads are cut off in the same way: by private roads, or because they touch no other road in the data)
   184 roads end near the seam; 0 of them less than 8 m from a road of the other half without joining it
   known: Capercaillie Close and Grouse Meadows: two streets that end 6 m apart; OpenStreetMap had the same gap on 31 December 2026, and no path across
   other ends there that are no close, court or service road (streets shut at one end since the bypass was built, or parts of an estate): Alben Road [484302, 171080], Arthurstone Birches [484915, 171154], Bayden Square [484992, 168724], Bayden Square [485023, 168737], Beehive Road [484748, 168847], Broadhaven [484759, 169808], Bunce View [484966,  ...

5. the tests that were there, in the working copy with the new files
   test_route.py: exit 0, 202 s; 0 lines with a fault; last line: start 59 done
   test_walk.py: exit 0, 82 s; 0 lines with a fault; last line: OK
   test_choose.py: exit 0, 15 s; 0 lines with a fault; last line: all right
   t_nav.py nav_r3 calls drives: exit 0, 63 s; 0 lines with a fault; last line: nav_r3: 24 of 24 attacks held

all right
```
The check of the second round (`round2/t_facts.py`) on the facts of all 249 places, old and new: 4 doubtful streets before, 1 now; 2 places without a street before, 1 now; 26 without a bus stop in reach before, 22 now; by car the same. One street is worse: for "London Road, Amen Corner" it is now Mutton Oaks, the nearest road with a name.

FINISHED: job 33
