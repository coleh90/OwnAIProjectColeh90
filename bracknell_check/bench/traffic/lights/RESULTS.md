# Job 30: traffic lights that change, and cars that obey them

Three new hours of traffic (8:00, 14:00, 17:30), driven anew in SUMO with lights that change; a file for each that says what every one of the 529 lights shows; and `lights_r1.py`, which shows it.

| | 0800 | 1400 | 1730 | the game now (1400 / 1730) |
|---|---|---|---|---|
| cars, minutes, file | 6,991, 60, 14.0 MB | 6,738, 60, 13.8 MB | 6,644, 60, 13.7 MB | 2,773 / 2,794, 20, 4 MB |
| **cars that pass a stop line at red** | **0** of 42,788 | **0** of 41,866 | **0** of 41,889 | 3,268 of 12,966 / 3,499 of 13,510 |
| **buses that pass at red** | **0** of 286 | **0** of 388 | **0** of 325 | 29 of 116 / 29 of 107 |
| seconds in an hour that a car stands in a bus | 0 | 0 | 0 | 3 cars an hour do |
| cars at the 41 places where the DfT counted, against the game now | 1.08 | 1.02 | 0.99 | 1 |
| waiting, a car on average | 49 s | 55 s | 58 s | 24 s (1730) |
| the first at a line stands over 4 s although it is green, an hour | 80 | 93 | 100 | 482 (1730) |
| longest queue | 203 m, Twin Bridges | 144 m, Hanworth | 216 m, Twin Bridges | |
| given up in the simulation | 0 | 0 | 0 | |

Everything `odd.py` (job 29) finds, before and after, stands in the tables at the end of this file.

## Into the game
1. `traffic_0800.bin`, `traffic_1400.bin`, `traffic_1730.bin` take the place of the ones that are there. Beside them go `lights_0800.bin`, `lights_1400.bin`, `lights_1730.bin`, `stops.json` and `heads.json`. The net is `../now/traffic_net.bin` (better: the smoother copy from job 29, `../odd/traffic_net_r2.bin`, which has the same lanes).
2. **`../odd/traffic_r2.py` takes the place of `traffic_r1.py`, under that name. Without it the goal isn't reached in the game**, although the recordings are right: `traffic_r1.py` and `traffic_fast.py` let no car pull away faster than 2 m/s2, so every car falls behind its record at every start and then drives through red and through others. In the same nine scenes `traffic_fast.py` sent 88 cars through red, `traffic_r2.py` none, not even when the player stands in the road and holds everybody up.
3. Once in the editor, the town's map open, not while playing: `import lights_r1 as L; L.prepare()`, then save the map. It needs `w9_signals.py` and its `signals.json`, which made the heads. **UNTESTED in the real editor**, only rehearsed with a stand-in; `L.unprepare()` takes everything out again.
4. In `walk_r7.py`, beside the other imports:
```python
try: import lights_r1 as LIGHTS          # the town's traffic lights change with the cars
except Exception as e: LIGHTS = None; unreal.log_warning('the traffic lights stand still: %r' % e)
```
   and after the line with `TRAFFIC.tick(...)`:
```python
            if LIGHTS:
                if RIDE: LIGHTS.in_step(w, TRAFFIC, RIDE._clock, dt)          # the cars on the second of the moving buses
                LIGHTS.tick(w, p, TRAFFIC.S['t'], TRAFFIC.S['label'])
```
   and, since 2 January, in the block that runs once when a game begins, before `if sp: sp.set_sphere_radius(SLIM, True)`:
```python
            if LIGHTS: LIGHTS.reset()
```
   Without it the lights stand still from the second Play on: every Play has a world of the same name, and the script went on with the lamps of the last one. `round4/install` puts all three places in.

   `in_step` matters: the game sets the buses to their time a second after the cars have begun. Then the buses would come a second too late for their green, and cars would drive through them.

At a time without a file of lights (0430, 0540, 1127, 2020, 2135, 2210, 2345) the lights stand as they were built, as today.

## What was chosen
- **The plans are assumed**: real ones aren't public. `plans.py` has them all: 99 controllers for 72 sites, 45 of them with stages, 54 crossings for walkers. Green, amber 3 s, all red 2 s, red with amber 2 s. At the big roundabouts each entry and the ring before it have green in turn, 60 s a round, in step with each other and with the lights between them on the A322, A329 and A3095. Elsewhere the lights look for cars on the road, as loops in the road do: a stage goes on while cars come, a round takes 60 to 90 s, and the light rests on green for the main road when nobody comes from the side (so one green lasted 17 minutes at 8:00). Crossings turn red for 20 s every two to four minutes, in a gap of the traffic if one comes.
- **Buses first**: the lights know from the timetable when a bus will cross each line. It has green by then, early enough for the cars before it to be gone.
- **All red is shorter than 2 s in a few places** (down to 0 s at 1400 and 1730): only where two buses follow each other from two sides, because a bus can't be made to wait. No two sides are ever open together.
- The two halves of the trips (through traffic and residents) were joined so that hardly anybody appears or vanishes on a main road, and each forty minutes of trips are used twice over, mixed anew.
- Drivers: 1 s behind each other instead of 1.2, braking at 3 m/s2, bends at 3.5 to 4 m/s2 at most. With the old values Twin Bridges filled up and stood.
- Where the lights can't pass everybody, some stay at home: 12 of 100 at Twin Bridges' entry from the west (`s8.0`), 10 of 100 at Martins Heron's from the south (`s4.0`): 87 trips of 5,502 at 8:00.
- Three runs were made for each time of day with other random numbers; the one with the shortest queues is here (`make.py` knows which).
- Left out at the end: 303 to 334 cars in each hour that would have stood in a bus or in another car (looked for on the net of now and on job 29's smoother one), 4 to 6 that would have passed at red after a blocked junction, and 7 to 9 that still stood in somebody for longer than a second.
- `wildridings_rab` (6 lights) is off, as in the town. At `horse_groom/s5.0` the ring has no light on the map; it gives way.

## What isn't good enough
- **As many cars as before, so too few at the peaks**: the old recordings carry about half of what the DfT counts then (`../made_by/NOTES.md`), and these the same. See job 26.
- After the hour the recording begins again at 8:00:00 while the buses are at 9:00. From then on cars and buses don't fit, and the lights don't know about buses.
- Two cars still touch each other now and then: 1,195, 1,167 and 1,024 times an hour in the whole town, for 0.6 s on average and 1 s at most, nearly always where two lanes are drawn less than a car's width apart. That is the net, not the traffic: on `../odd/traffic_net_r2.bin` (job 29) it is 258, 217 and 247 times.
- About 90 times an hour, somewhere in town, the first car at a line stands for more than 4 s although it has green, mostly because the ring or the exit behind it is full.
- The lights only see cars that are in the recording. The player's own car gets no green for itself.
- Loading takes 0.16 s instead of 0.04 s and 31 MB instead of 8 MB, because an hour is three times as long.

## Files
`plans.py` the programmes. `make.py` makes everything again from the trips (`pip install numpy scipy eclipse-sumo`); 0800 came out the same to the byte. In order: `l0_trips` joins trips, `l1_lines` finds the stop lines, `l2_net` puts lights and lines into the net, `l3_plan` and `l3_buses` work out times and buses, `l4_run` drives, `l6_lights` writes the lights, `l5_export` writes the cars, `l7_points` finds the DfT's places. The other seven times of day: put their `..._fit.rou.xml.gz` and `..._local.rou.xml.gz` here, then `python3 make.py 0430` and so on (tried only as far as the three that are here).

## `python3 check_lights.py 0800 1400 1730`
```
traffic_0800.bin with lights_0800.bin: 6991 cars, 60 min
  the lights: colours out of order 0 times; amber 3 to 3 s, half 3 and 3 to 3 s, half 3; red with amber 2 to 2 s, half 2; two sides that cross both open for 0 tenths of a second; from red here to red with amber there at least 2.0 s
     junctions: a round takes 28 to 1039 s, half 60 (1 in 10 under 60, 1 in 10 over 76); green 7 to 1012 s, half 23; crossings: red for 20 to 20 s, half 20, every 121 to 258 s, half 180
  cars passed a line 42788 times: 42060 at green, 728 at amber, 0 at red (0 of them more than half a second after it had come)
  buses passed a line 286 times: 286 at green, 0 at amber, 0 at red (0 of them more than half a second after it had come)
  waiting: 49 s a car on average, 339 s of every hour of driving; 3.1 stops a car; 2 stops of more than 90 s, longest 103 s
  the first at a line stood for more than 4 s although it was green: 80 times an hour (647 s in all, 3 of them over 20 s); most at birch_hill_rab/s8.0 21, twin_bridges/s13.0 8, hanworth/s3.0 7, birch_hill_rab/s1.0 7
  longest queues: twin_bridges/s8.0 203 m (33 cars, second 68), twin_bridges/s7.0 98 m (17 cars, second 834), twin_bridges/s3.0 95 m (12 cars, second 3096), coral_reef/s1.0 90 m (15 cars, second 509), sports_centre/s2.0 88 m (11 cars, second 2375), twin_bridges/s11.0 87 m (13 cars, second 3452)
  given up in the simulation, because they stood for three minutes and could not go on: 0 cars
  cars at the 41 places where the DfT counted, both ways, an hour: 12285, the recording of now 11395 (1.08); on the 28 roads with 60 or more: from 0.76 to 2.87, half of them within 7 %
     A329   Berkshire Way          now  510 +  576   new  484 +  580   0.98
     A322                          now  669 +  333   new  658 +  619   1.27
     A322   Bagshot Road           now  456 +  441   new  562 +  512   1.20
     A322   Downshire Way          now  444 +  387   new  523 +  440   1.16
     A3095  Foresters Way          now  423 +  384   new  403 +  464   1.07
     A3095  Mill Lane              now  324 +  345   new  360 +  331   1.03
     A3095  Crowthorne Road        now  312 +  348   new  305 +  349   0.99
     A329   Millennium Way         now  351 +  282   new  353 +  268   0.98
     A329   London Road            now  360 +  267   new  289 +  281   0.91
     A329   Skimped Hill Lane      now  294 +  204   new  263 +  220   0.97
     B3408  Wokingham Road         now  231 +  237   new  254 +  244   1.06
     B3408  Wokingham Road         now  192 +  195   new  179 +  240   1.08
     A3095  Church Road            now  177 +  195   new  179 +  215   1.06
     A3095  Warfield Road          now  150 +  135   new  129 +  139   0.94

traffic_1400.bin with lights_1400.bin: 6738 cars, 60 min
  the lights: colours out of order 0 times; amber 3 to 3 s, half 3 and 3 to 3 s, half 3; red with amber 2 to 2 s, half 2; two sides that cross both open for 0 tenths of a second; from red here to red with amber there at least 0.0 s
     junctions: a round takes 28 to 866 s, half 60 (1 in 10 under 54, 1 in 10 over 78); green 5 to 839 s, half 22; crossings: red for 20 to 20 s, half 20, every 121 to 251 s, half 180
  cars passed a line 41866 times: 41185 at green, 681 at amber, 0 at red (0 of them more than half a second after it had come)
  buses passed a line 388 times: 387 at green, 1 at amber, 0 at red (0 of them more than half a second after it had come)
  waiting: 55 s a car on average, 373 s of every hour of driving; 3.3 stops a car; 21 stops of more than 90 s, longest 111 s
  the first at a line stood for more than 4 s although it was green: 93 times an hour (826 s in all, 5 of them over 20 s); most at birch_hill_rab/s8.0 13, hanworth_ringmead/n2.0 12, twin_bridges/s13.0 11, twin_bridges/s12.0 7
  longest queues: hanworth/s1.0 144 m (13 cars, second 881), twin_bridges/s11.0 132 m (22 cars, second 1941), twin_bridges/s7.0 111 m (21 cars, second 258), twin_bridges/s0.0 97 m (12 cars, second 1773), twin_bridges/s8.0 97 m (13 cars, second 3145), martins_heron/x1.0 93 m (14 cars, second 3345)
  given up in the simulation, because they stood for three minutes and could not go on: 0 cars
  cars at the 41 places where the DfT counted, both ways, an hour: 12020, the recording of now 11767 (1.02); on the 28 roads with 60 or more: from 0.88 to 1.16, half of them within 6 %
     A322                          now  549 +  579   new  693 +  613   1.16
     A329   Berkshire Way          now  573 +  495   new  462 +  555   0.95
     A322   Bagshot Road           now  507 +  483   new  579 +  525   1.12
     A3095  Foresters Way          now  435 +  456   new  428 +  426   0.96
     A322   Downshire Way          now  381 +  453   new  453 +  421   1.05
     A3095  Crowthorne Road        now  288 +  381   new  313 +  365   1.01
     A329   Millennium Way         now  393 +  258   new  326 +  275   0.92
     A3095  Mill Lane              now  282 +  363   new  374 +  320   1.08
     A329   London Road            now  324 +  309   new  299 +  263   0.89
     A329   Skimped Hill Lane      now  249 +  252   new  270 +  226   0.99
     B3408  Wokingham Road         now  234 +  234   new  240 +  227   1.00
     A3095  Church Road            now  180 +  225   new  179 +  226   1.00
     B3430  New Forest Ride        now  198 +  201   new  222 +  218   1.10
     B3408  Wokingham Road         now  174 +  198   new  170 +  211   1.02

traffic_1730.bin with lights_1730.bin: 6644 cars, 60 min
  the lights: colours out of order 0 times; amber 3 to 3 s, half 3 and 3 to 3 s, half 3; red with amber 2 to 2 s, half 2; two sides that cross both open for 0 tenths of a second; from red here to red with amber there at least 0.0 s
     junctions: a round takes 24 to 418 s, half 60 (1 in 10 under 59, 1 in 10 over 76); green 4 to 393 s, half 22; crossings: red for 20 to 20 s, half 20, every 121 to 249 s, half 187
  cars passed a line 41889 times: 41214 at green, 675 at amber, 0 at red (0 of them more than half a second after it had come)
  buses passed a line 325 times: 324 at green, 1 at amber, 0 at red (0 of them more than half a second after it had come)
  waiting: 58 s a car on average, 387 s of every hour of driving; 3.4 stops a car; 24 stops of more than 90 s, longest 159 s
  the first at a line stood for more than 4 s although it was green: 100 times an hour (828 s in all, 5 of them over 20 s); most at birch_hill_rab/s8.0 16, twin_bridges/s13.0 8, hanworth/s3.0 7, twin_bridges/s4.0 7
  longest queues: twin_bridges/s11.0 216 m (34 cars, second 1425), twin_bridges/s8.0 148 m (26 cars, second 3138), twin_bridges/s7.0 145 m (20 cars, second 990), hanworth/s1.0 96 m (8 cars, second 1433), sports_centre/s2.0 90 m (10 cars, second 2452), twin_bridges/s13.0 90 m (14 cars, second 462)
  given up in the simulation, because they stood for three minutes and could not go on: 0 cars
  cars at the 41 places where the DfT counted, both ways, an hour: 12013, the recording of now 12112 (0.99); on the 28 roads with 60 or more: from 0.75 to 1.22, half of them within 8 %
     A322                          now  585 +  558   new  678 +  631   1.15
     A329   Berkshire Way          now  507 +  594   new  466 +  573   0.94
     A322   Bagshot Road           now  519 +  477   new  586 +  516   1.11
     A322   Downshire Way          now  498 +  438   new  531 +  435   1.03
     A3095  Foresters Way          now  429 +  417   new  427 +  453   1.04
     A3095  Crowthorne Road        now  300 +  363   new  292 +  335   0.95
     A329   Millennium Way         now  345 +  297   new  317 +  235   0.86
     A3095  Mill Lane              now  303 +  324   new  322 +  338   1.05
     A329   London Road            now  291 +  321   new  221 +  254   0.78
     A329   Skimped Hill Lane      now  339 +  234   new  268 +  198   0.81
     B3408  Wokingham Road         now  234 +  222   new  246 +  244   1.07
     A3095  Church Road            now  225 +  225   new  196 +  216   0.92
     B3408  Wokingham Road         now  147 +  252   new  155 +  238   0.99
     B3430  New Forest Ride        now  159 +  240   new  215 +  235   1.13
```
| | now 0800 | new 0800 |
|---|---|---|
| vehicles, vehicle hours, km | 2415, 220, 8730 in 20 min | 6991, 1000, 33936 in 60 min |
| one_place | 357 (0.5) | 1195 (1.2) |
| in_bus | 168 (0.3) | 0 (0.0) |
| close | 72 (0.1) | 150 (0.1) |
| crossing | 339 (0.5) | 535 (0.5) |
| brake | 64152 (97.3) | 397 (0.4) |
| pull | 19767 (30.0) | 87 (0.1) |
| sideways | 10140 (15.4) | 103 (0.1) |
| spin | 140352 (212.8) | 16716 (16.7) |
| crab | 3672 (5.6) | 261 (0.3) |
| idle | 603 (0.9) | 29 (0.0) |
| waits | 627 (1.0) | 357 (0.4) |
| wrong_way | 0 (0.0) | 0 (0.0) |
| pop | 930 (1.4) | 24 (0.0) |
| bump | 23463 (35.6) | 392 (0.4) |
| seconds in one place, a pair | 178 | 720 |

| | now 1400 | new 1400 |
|---|---|---|
| vehicles, vehicle hours, km | 2773, 250, 10666 in 20 min | 6738, 993, 33308 in 60 min |
| one_place | 996 (1.3) | 1167 (1.2) |
| in_bus | 3 (0.0) | 0 (0.0) |
| close | 63 (0.1) | 133 (0.1) |
| crossing | 552 (0.7) | 535 (0.5) |
| brake | 70656 (94.0) | 384 (0.4) |
| pull | 18198 (24.2) | 74 (0.1) |
| sideways | 2871 (3.8) | 84 (0.1) |
| spin | 113670 (151.3) | 16527 (16.6) |
| crab | 468 (0.6) | 203 (0.2) |
| idle | 471 (0.6) | 68 (0.1) |
| waits | 396 (0.5) | 368 (0.4) |
| wrong_way | 0 (0.0) | 0 (0.0) |
| pop | 3750 (5.0) | 15 (0.0) |
| bump | 1455 (1.9) | 336 (0.3) |
| seconds in one place, a pair | 1188 | 697 |

| | now 1730 | new 1730 |
|---|---|---|
| vehicles, vehicle hours, km | 2794, 257, 10850 in 20 min | 6644, 989, 33006 in 60 min |
| one_place | 1230 (1.6) | 1024 (1.0) |
| in_bus | 3 (0.0) | 0 (0.0) |
| close | 57 (0.1) | 127 (0.1) |
| crossing | 573 (0.7) | 493 (0.5) |
| brake | 71949 (93.2) | 356 (0.4) |
| pull | 18978 (24.6) | 80 (0.1) |
| sideways | 2730 (3.5) | 105 (0.1) |
| spin | 115350 (149.4) | 16109 (16.3) |
| crab | 345 (0.4) | 268 (0.3) |
| idle | 447 (0.6) | 73 (0.1) |
| waits | 372 (0.5) | 353 (0.4) |
| wrong_way | 0 (0.0) | 0 (0.0) |
| pop | 3870 (5.0) | 16 (0.0) |
| bump | 1716 (2.2) | 334 (0.3) |
| seconds in one place, a pair | 1736 | 621 |

(In brackets: per hour that a vehicle drives. "now 0800" is `../traffic/traffic_0800.bin`, an older recording on an older net.)

## The game now, with the lights as they stand
```
traffic_1400.bin with the lights as they stand in the town today: 2773 cars, 20 min
  cars passed a line 12966 times: 9698 at green, 0 at amber, 3268 at red (3265 of them more than half a second after it had come)
  buses passed a line 116 times: 87 at green, 0 at amber, 29 at red (29 of them more than half a second after it had come)
traffic_1730.bin with the lights as they stand in the town today: 2794 cars, 20 min
  cars passed a line 13510 times: 10011 at green, 0 at amber, 3499 at red (3497 of them more than half a second after it had come)
  buses passed a line 107 times: 78 at green, 0 at amber, 29 at red (29 of them more than half a second after it had come)
  waiting: 24 s a car on average, 260 s of every hour of driving; 1.1 stops a car; 175 stops of more than 90 s, longest 383 s
  the first at a line stood for more than 4 s although it was green: 482 times an hour (5361 s in all, 78 of them over 20 s); most at birch_hill_rab/s1.0 28, birch_hill_rab/s6.0 26, twin_bridges/s8.0 22, hanworth/s9.0 20
```

## `python3 test_both.py` and `python3 test_both.py way`: the cars and the lights as the game runs them
```
traffic_r2.py and lights_r1.py together; what the light shows when a car passes the line
   0800 twin_bridges    415 cars passed a line in time: 399 at green, 16 at amber, 0 at red; cars 1.13 ms and lights 0.011 ms a picture
   0800 sports_centre    74 cars passed a line in time: 73 at green, 1 at amber, 0 at red; cars 0.41 ms and lights 0.006 ms a picture
   0800 met_office      177 cars passed a line in time: 174 at green, 3 at amber, 0 at red; cars 0.56 ms and lights 0.011 ms a picture
   1400 twin_bridges    348 cars passed a line in time: 332 at green, 16 at amber, 0 at red; cars 1.03 ms and lights 0.012 ms a picture
   1400 sports_centre    79 cars passed a line in time: 78 at green, 1 at amber, 0 at red; cars 0.40 ms and lights 0.006 ms a picture
   1400 met_office      179 cars passed a line in time: 177 at green, 2 at amber, 0 at red; cars 0.43 ms and lights 0.008 ms a picture
   1730 twin_bridges    412 cars passed a line in time: 389 at green, 23 at amber, 0 at red; cars 1.74 ms and lights 0.015 ms a picture
   1730 sports_centre    75 cars passed a line in time: 74 at green, 1 at amber, 0 at red; cars 0.51 ms and lights 0.008 ms a picture
   1730 met_office      195 cars passed a line in time: 195 at green, 0 at amber, 0 at red; cars 0.42 ms and lights 0.008 ms a picture
all right

traffic_r2.py and lights_r1.py together, the player on the road for the first 30 s; what the light shows when a car passes the line
   0800 twin_bridges    412 cars passed a line in time: 395 at green, 17 at amber, 0 at red; 3 late: 3, 0, 0; cars 1.23 ms and lights 0.011 ms a picture
   0800 sports_centre    74 cars passed a line in time: 73 at green, 1 at amber, 0 at red; cars 0.38 ms and lights 0.005 ms a picture
   0800 met_office      148 cars passed a line in time: 145 at green, 3 at amber, 0 at red; 15 late: 15, 0, 0; cars 0.69 ms and lights 0.009 ms a picture
   1400 twin_bridges    344 cars passed a line in time: 329 at green, 15 at amber, 0 at red; 2 late: 2, 0, 0; cars 1.02 ms and lights 0.011 ms a picture
   1400 sports_centre    79 cars passed a line in time: 78 at green, 1 at amber, 0 at red; cars 0.49 ms and lights 0.008 ms a picture
   1400 met_office      179 cars passed a line in time: 177 at green, 2 at amber, 0 at red; cars 0.46 ms and lights 0.009 ms a picture
   1730 twin_bridges    411 cars passed a line in time: 388 at green, 23 at amber, 0 at red; 1 late: 1, 0, 0; cars 1.61 ms and lights 0.013 ms a picture
   1730 sports_centre    75 cars passed a line in time: 74 at green, 1 at amber, 0 at red; cars 0.42 ms and lights 0.006 ms a picture
   1730 met_office      195 cars passed a line in time: 195 at green, 0 at amber, 0 at red; cars 0.55 ms and lights 0.009 ms a picture
all right
```
`python3 test_both.py traffic_fast.py` (what the game would show with today's script): 88 at red.

## `python3 test_lights.py 0800 1400 1730`
```
1. the pretend editor
lights_r1: "Live lights" with 21 parts and 2146 lenses, 54 boxes with a man at crossings; save the map now
lights_r1: "Live lights" is in the map already (prepare(again=True) makes it anew)
   21 parts, lenses shown at first {('red', False): 385, ('amber', False): 523, ('green', True): 385, ('red', True): 138, ('green', False): 138}, 54 boxes with a man
2. the game
   on foot at Twin Bridges, 3 minutes                         387001 looks at lights, 1069 lenses changed, at most 8 in a picture, never later than 5 pictures
   by car from the Met Office roundabout to Coral Reef at 70 mph  22470 looks at lights,   96 lenses changed, at most 6 in a picture, never later than 2 pictures
   a jump across the town (to hanworth)                        15804 looks at lights,  132 lenses changed, at most 8 in a picture, never later than 3 pictures
   a jump across the town (to old_brack_lane)                   3512 looks at lights,   24 lenses changed, at most 6 in a picture, never later than 0 pictures
   a jump across the town (to birch_hill_rab)                  17999 looks at lights,   91 lenses changed, at most 7 in a picture, never later than 4 pictures
   a jump across the town (to met_office)                      17121 looks at lights,   93 lenses changed, at most 7 in a picture, never later than 1 pictures
   a jump across the town (to three_legged)                     3512 looks at lights,   24 lenses changed, at most 6 in a picture, never later than 0 pictures
   the end of the recording                                    12441 looks at lights,   50 lenses changed, at most 7 in a picture, never later than 1 pictures
     .. and it begins again                                    14040 looks at lights,   18 lenses changed, at most 6 in a picture, never later than 1 pictures
   another time of day (1400)                                  46800 looks at lights,  114 lenses changed, at most 7 in a picture, never later than 6 pictures
   another time of day (1730)                                  46800 looks at lights,  120 lenses changed, at most 6 in a picture, never later than 6 pictures
   a time without a file (2345): as they were built             9360 looks at lights,   18 lenses changed, at most 6 in a picture, never later than 2 pictures
   the cars switched off: the lights go on by themselves        9360 looks at lights,   30 lenses changed, at most 6 in a picture, never later than 4 pictures
   the little men at 54 crossings: green when the file says so, 108 looks
3. in step with the buses
   the buses set to their time a second after the cars                -0.00 s apart after 20 s, 0 jumps, cars at 0.90 to 1.10 of their speed
   five minutes with long pictures in between                         -0.00 s apart after 300 s, 0 jumps, cars at 1.00 to 1.10 of their speed
   the clock is moved on by half an hour                              +0.06 s apart after 10 s, 1 jumps, cars at 1.00 to 1.10 of their speed
   the cars are off for a minute                                      +60.07 s apart after 60 s, 0 jumps, cars at 1.00 to 1.00 of their speed
     .. and on again                                                  -0.00 s apart after 10 s, 1 jumps, cars at 1.00 to 1.10 of their speed
   the recording ends and begins again, the buses drive on            -0.00 s apart after 20 s, 0 jumps, cars at 1.00 to 1.10 of their speed
   no clock                                                           +0.90 s apart after 10 s, 0 jumps, cars at 1.00 to 1.00 of their speed
   a clock that stands still                                          -27.03 s apart after 30 s, 0 jumps, cars at 1.00 to 1.10 of their speed
4. the time (this machine, the calls into Unreal are the stand-in's)
   on foot at Twin Bridges      42 lights within reach: 0.0020 ms a picture on average, 0.008 worst of 95 in 100, 0.037 worst of 999 in 1000, 0.051 worst
   by car past the Sports Centre 0 lights within reach: 0.0012 ms a picture on average, 0.001 worst of 95 in 100, 0.025 worst of 999 in 1000, 0.037 worst
   on foot in Crowthorne        8 lights within reach: 0.0012 ms a picture on average, 0.001 worst of 95 in 100, 0.031 worst of 999 in 1000, 0.036 worst
   where most lights stand      41 lights within reach: 0.0018 ms a picture on average, 0.005 worst of 95 in 100, 0.037 worst of 999 in 1000, 0.047 worst
   a quiet street (Ringwood)    8 lights within reach: 0.0012 ms a picture on average, 0.001 worst of 95 in 100, 0.024 worst of 999 in 1000, 0.040 worst

all right
```
Goal: under 0.2 ms a picture. The calls into Unreal come on top; there are 0 in most pictures and never more than 8.

## `python3 bench.py` (middle of three runs; ms a picture, average / worst of 95 in 100)
| Twin Bridges | vehicles | traffic_r1.py | traffic_fast.py | traffic_r2.py |
|---|---|---|---|---|
| new 0800 | 132 (r2: 146) | 1.44 / 1.84 | 1.01 / 1.26 | 1.03 / 1.18 |
| new 1400 | 123 (150) | 1.42 / 1.85 | 1.06 / 1.25 | 1.11 / 1.19 |
| new 1730 | 127 (137) | 1.42 / 1.77 | 1.07 / 1.33 | 1.02 / 1.12 |
| now 1400 | 82 (65) | 0.90 / 1.12 | 0.62 / 0.97 | 0.40 / 0.68 |
| now 1730 | 82 (72) | 1.12 / 1.49 | 0.79 / 1.24 | 0.44 / 0.52 |

At lights cars queue, so more of them are near: the new recordings cost about half a millisecond more at Twin Bridges than the old ones. The largest turn in a picture is 3 to 5 degrees instead of 11 to 14.

FINISHED: job 30
