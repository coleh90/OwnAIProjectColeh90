# Job 29: what looks odd in the traffic

`odd.py` follows every car and bus as the game shows them, ten times a second, and looks for 14 kinds of oddness. It found three causes, and each has its cure:

1. **The way it is played back.** `traffic_r1.py` and `traffic_fast.py` let no car pull away faster than 2 m/s2, but the recorded cars do. So at every start a car falls behind its record and never catches up. The late ones then drive through each other, and with lights through red. At Twin Bridges two cars stood in each other for up to 46 seconds of every minute. `traffic_r2.py` does exactly what is recorded; who was held up keeps his distance, stops at red and makes up for it.
2. **The lines the cars drive on.** At 1 joint in 30 they fold back or jump to the side. They are led round every parked car, so that on 36 km of lane the oncoming one is less than 1 m away (10 km on the new net). At Twin Bridges they dip by 66 cm and come up again. `traffic_net_r2.bin` has the same lanes with the same numbers and metres, and moves the points.
3. **The recordings.** SUMO's drivers changed their speed from one half second to the next (70,000 jolts an hour), took bends too fast and slid into the next lane beside somebody. `mend.py` drives every recorded car once more along its way. The new recordings with lights (job 30) are made with the same tools and need no mending.

What stays: in the two old recordings cars wait at give-way lines for up to 3½ minutes, and appear and vanish in the streets. Only a new simulation mends that. Job 30's three have next to none of it.

## Before and after
What `odd.py` counts in an hour in the whole town (bold: what the game would have):

| an hour, in the whole town | 14:00 now | + new net | + mended | 17:30 now | + new net | + mended | new 8:00 | new 14:00 | new 17:30 |
|---|---|---|---|---|---|---|---|---|---|
| cars in the file | 2,773 | 2,773 | 2,725 | 2,794 | 2,794 | 2,730 | 6,991 | 6,738 | 6,644 |
| two in one place (`one_place`) | 996 | 495 | **180** | 1,230 | 753 | **246** | **258** | **217** | **247** |
| a car in a bus (`in_bus`) | 3 | 3 | **0** | 3 | 3 | **0** | **0** | **0** | **0** |
| under 1 m behind at speed (`close`) | 63 | 60 | **117** | 57 | 51 | **120** | **141** | **119** | **113** |
| crossing with less than 1 s between (`crossing`) | 552 | 480 | **237** | 573 | 450 | **312** | **323** | **328** | **300** |
| braking over 4 m/s2 (`brake`) | 70,656 | 71,967 | **1,119** | 71,949 | 73,491 | **1,086** | **366** | **347** | **353** |
| pulling away over 4 m/s2 (`pull`) | 18,198 | 17,901 | **573** | 18,978 | 18,609 | **549** | **87** | **77** | **84** |
| sideways (`sideways`) | 2,871 | 2,424 | **111** | 2,730 | 2,295 | **69** | **18** | **8** | **10** |
| turning on the spot (`spin`) | 113,670 | 80,685 | **18,327** | 115,350 | 80,934 | **18,126** | **5,911** | **5,915** | **5,794** |
| nose askew (`crab`) | 468 | 366 | **153** | 345 | 276 | **93** | **48** | **37** | **31** |
| standing over 40 s with a free road (`idle`) | 471 | 471 | **462** | 447 | 447 | **456** | **28** | **59** | **70** |
| giving way to nobody (`waits`) | 396 | 396 | **342** | 372 | 375 | **345** | **341** | **355** | **351** |
| wrong way round a roundabout (`wrong_way`) | 0 | 0 | **0** | 0 | 0 | **0** | **0** | **0** | **0** |
| appearing, vanishing on an open road (`pop`) | 3,750 | 3,750 | **3,774** | 3,870 | 3,870 | **3,897** | **24** | **15** | **16** |
| bumps (`bump`) | 1,455 | 0 | **0** | 1,716 | 0 | **0** | **0** | **0** | **0** |
| seconds that a pair is in one place | 1,188 | 762 | **126** | 1,736 | 1,371 | **176** | **179** | **159** | **176** |
| hours driven | 752 | 752 | 734 | 772 | 772 | 746 | 1000 | 993 | 989 |

"+ new net" is the recording of now on `traffic_net_r2.bin`: what goes away there came from the lines. "+ mended" is `mended/traffic_1400.bin` and `mended/traffic_1730.bin` on it: that share came from the recording. The last three columns are job 30's recordings on the new net; their numbers on the old one stand in `../lights/RESULTS.md`.

**The 20 worst places of each kind**, with second, east, north, road, size, how often there, cause and what is left, are in [ODD_worst.md](ODD_worst.md), for both recordings of now, and the 10 worst of the new 17:30.

At **Twin Bridges** alone (150 m round E 486265, N 168935): two in one place 252 times an hour before and 69 after at 14:00, 477 and 75 at 17:30, 31 to 52 in the new recordings. Bumps: 1,026 before, none after.

## What causes each kind
| kind | cause | cure |
|---|---|---|
| two in one place | half net (4 in 10 at 17:30): folds, and lanes less than 1 m apart where both are led round parked cars; half recording: changes of lane into somebody. The longest was 80 s on the A322 at the Hanworth roundabout | net and `mend.py` |
| a car in a bus | recording | who would stand in a bus is left out |
| under 1 m behind at speed | recording. More than before, because the mended cars brake gently and so come closer; 4 of 5 last half a second, most of them at 5 to 8 m/s | - |
| crossing with less than 1 s between | mostly recording: SUMO's drivers cut in that close | `pace.py`: who came first over a spot comes first again, 1 s apart |
| braking, pulling away | recording: steps of half a second | `pace.py`: up with 2.4, down with 2.8, at most 3.5 m/s2 |
| sideways | net: a lane begins beside the end of the one before | net, and smooth ways at the joints (`joints.py`) |
| turning on the spot | net: folds and corners; recording: changes of lane 12 m long at any speed | both. What is left are tight corners at small junctions: 70 degrees a second, 13 degrees in all |
| nose askew | net and changes of lane | both |
| standing with a free road, giving way to nobody | recording: most junctions with lights were driven as give-way junctions, so cars at the Hanworth roundabout stood for up to 209 s | only the new recordings |
| wrong way round a roundabout | never found | - |
| appearing, vanishing | recording: residents' trips begin and end in the street. The playback hides most: nobody appears within 150 m in front of the player | only the new recordings |
| bumps | net: heights taken from the road's triangles under both wheels, and the drawn road has gaps | net |

Known before and not counted here: the lights never changed (job 30); the recording begins again after 20 minutes and every car changes place; at the peaks half as many cars as counted (job 26).

## Playing it back
`play.py` runs the script of the cars for three minutes at three junctions, 60 pictures a second, a player beside the road, and once with him in the middle of the busiest lane for the first 30 s. "Together" is how many seconds a minute two cars stand in each other. On the left the files as they are, on the net of now; on the right with `traffic_r2.py` and the new net, the old recordings mended.

| recording, place | `traffic_fast.py`: s behind, 95 in 100 and most | together, s a minute | at red | `traffic_r2.py`: s behind | together | at red | he in the way: s behind | together | at red |
|---|---|---|---|---|---|---|---|---|---|
| now 14:00, Twin Bridges | 17, 63 | 45.7 | - | 0, 0 | 1.5 | - | 0, 30 | 1.5 | - |
| now 14:00, Met Office | 2, 2 | 0.0 | - | 0, 0 | 0.0 | - | 0, 14 | 0.0 | - |
| now 14:00, Sports Centre | 4, 6 | 7.9 | - | 0, 0 | 0.4 | - | 0, 9 | 0.4 | - |
| now 17:30, Twin Bridges | 5, 34 | 16.6 | - | 0, 0 | 0.5 | - | 0, 34 | 0.5 | - |
| now 17:30, Met Office | 2, 3 | 1.3 | - | 0, 0 | 0.0 | - | 0, 32 | 0.0 | - |
| now 17:30, Sports Centre | 4, 9 | 25.8 | - | 0, 0 | 0.1 | - | 0, 0 | 0.1 | - |
| new 8:00, Twin Bridges | 36, 118 | 307.2 | 31 | 0, 0 | 0.5 | 0 | 0, 29 | 0.5 | 0 |
| new 8:00, Met Office | 26, 72 | 35.6 | 10 | 0, 0 | 0.6 | 0 | 16, 56 | 0.8 | 0 |
| new 8:00, Sports Centre | 2, 3 | 4.4 | 0 | 0, 0 | 0.0 | 0 | 0, 7 | 0.0 | 0 |
| new 14:00, Twin Bridges | 23, 115 | 111.4 | 23 | 0, 0 | 1.8 | 0 | 0, 29 | 1.8 | 0 |
| new 14:00, Met Office | 3, 20 | 5.1 | 0 | 0, 0 | 0.6 | 0 | 0, 0 | 0.6 | 0 |
| new 14:00, Sports Centre | 4, 12 | 31.1 | 0 | 0, 0 | 0.0 | 0 | 0, 27 | 0.1 | 0 |
| new 17:30, Twin Bridges | 11, 81 | 116.7 | 12 | 0, 0 | 1.2 | 0 | 0, 20 | 1.2 | 0 |
| new 17:30, Met Office | 28, 98 | 70.6 | 17 | 0, 0 | 0.5 | 0 | 0, 30 | 0.5 | 0 |
| new 17:30, Sports Centre | 2, 4 | 8.4 | 0 | 0, 0 | 1.7 | 0 | 0, 31 | 1.4 | 0 |

"He in the way" is the same with `traffic_r2.py` while he stands in the road for the first 30 s; "0, 30" means 95 in 100 are in time and one car is 30 s late. With the old playback that made up to 99 s a minute together at Twin Bridges. What is left with `traffic_r2.py` are cars side by side in lanes that lie too close (see the end). When he steps aside, the car before him pulls away at once (5 m after 2 s, 20 m after 4 s) and drives a tenth faster until it is back in time; a late car that he can't see goes back to its place in the recording. (`bench.py` says "8 s later the car has driven 0 m" for `traffic_r2.py`: there he jumps away, and the car he no longer sees has been put back in time.)

## Into the game
1. `traffic_r2.py` takes the place of `traffic_r1.py`, under that name. Nothing else changes: same functions, same key, same `S`.
2. `traffic_net_r2.bin` takes the place of `traffic/traffic_net.bin`, under that name. Every recording plays on it, old or new. It is 2 MB smaller. The import script `w9_buses3.py` reads the net too; it finds the same lanes.
3. For 0800, 1400 and 1730 the recordings of `../lights/` with their lights. If the lights must wait: `mended/traffic_1400.bin` and `mended/traffic_1730.bin`.
4. For the other times of day, whose files aren't in the repository: `python3 mend.py old.bin new.bin [old.bin new.bin ...]` in this folder (`pip install numpy scipy`). Here it took 4 minutes and 3 GB each. It stops with a message if a recording was made for another net.

Steps 1 and 2 help at once and at every time of day. No editor work is needed.

## What it costs
`python3 bench.py` at Twin Bridges, ms a picture, average / worst of 95 in 100, the middle of three runs:

| | vehicles near | `traffic_r1.py` (game now) | `traffic_fast.py` | `traffic_r2.py` |
|---|---|---|---|---|
| recording of now, 14:00 | 82 (r2: 65) | 0.90 / 1.12 | 0.62 / 0.97 | 0.40 / 0.68 |
| recording of now, 17:30 | 82 (72) | 1.12 / 1.49 | 0.79 / 1.24 | 0.44 / 0.52 |
| mended, new net, 14:00 | 69 | | | 0.50 / 0.84 |
| mended, new net, 17:30 | 72 | | | 0.45 / 0.57 |
| new with lights, 8:00 | 132 (146) | 1.44 / 1.84 | 1.01 / 1.26 | 1.03 / 1.18 |
| new with lights, 14:00 | 123 (150) | 1.42 / 1.85 | 1.06 / 1.25 | 1.11 / 1.19 |
| new with lights, 17:30 | 127 (137) | 1.42 / 1.77 | 1.07 / 1.33 | 1.02 / 1.12 |

(The recordings of now on the net of now, the others on the new net.)

`bench.py` mustn't get slower. On the recordings of now it takes a third less than `traffic_fast.py` and less than half of what the game takes now: nobody has to look for late cars any more, and they don't pile up. With the new recordings it takes as long as `traffic_fast.py`, because more cars wait at the lights near him.

## Strained
```
1. 60 scenes, 123146 pictures, 0.37 ms a picture on average; faults 0; longest behind 39 s, cars late 0.5 at a time; nobody moved more than 0.83 of what is allowed; a moving car touched him in 0 pictures
2. a minute in the way, then how many cars are more than half a second late, and the latest
   Twin Bridges: 0 s: 22, 58 s;  30 s: 24, 71 s;  60 s: 18, 75 s;  90 s: 6, 83 s;  120 s: 0, 0 s;  150 s: 0, 0 s;  180 s: 0, 0 s;  210 s: 0, 0 s;  240 s: 0, 0 s;  270 s: 0, 0 s;  300 s: 0, 0 s;  330 s: 0, 0 s
   the busiest lane of the town: 0 s: 9, 48 s;  30 s: 0, 0 s;  60 s: 0, 0 s;  90 s: 0, 0 s;  120 s: 0, 0 s;  150 s: 0, 0 s;  180 s: 0, 0 s;  210 s: 0, 0 s;  240 s: 0, 0 s;  270 s: 0, 0 s;  300 s: 0, 0 s;  330 s: 0, 0 s
all right
```

## What isn't good enough
- **Twin Bridges:** its lanes lie 1.7 to 2.4 m apart, and a car is 1.7 to 2 m wide (on the east side four lanes share 7.6 m of road). Two cars side by side still touch there, 30 to 75 times an hour, for a second at most. That needs a wider road or a lane less.
- At narrow places in streets with parked cars the two lanes are still too close for two cars. Real drivers wait there for each other; these touch. The net knows nothing of the parked cars, so no lane was moved by more than 35 cm.
- 120 to 150 times an hour a car of the old recordings still flips round (over 600 degrees a second; 340 before), mostly in estate streets, where the lane itself is folded. In the new ones it is 4 to 12 times.
- In the old recordings about 460 cars an hour still stand for over 40 s with a free road.
- "Giving way to nobody" counts some who do right: at Twin Bridges' north side up to 46 an hour wait for the red light 30 m ahead and leave the exit before it free. `odd.py` only sees a light within 26 m.
- The mended cars come 0.6 to 0.8 s later than recorded on average, 1 in 100 by more than 8 to 9 s.

## Files
`odd.py` looks, `worst.py` lists the worst places, `play.py` plays. `recording.py` reads net and recording and places cars as `traffic_r1.py` does (`python3 recording.py` compares the two: 0.000 cm). `mend_net.py` makes the net, `mend.py` the recordings, with `joints.py` (joints between lanes), `pace.py` (driving once more) and parts of `../lights/l5_export.py`. `known_ways.npz`: where the smooth ways of the net begin and end. `test_r2.py` strains the playback.

FINISHED: job 29
