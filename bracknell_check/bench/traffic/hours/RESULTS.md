# Job 26: as much traffic as at that hour (30 December 2026)

**Are the recordings as busy as in real life? No.** At eight in the morning and at half past five less than a third of the counted cars and vans drive by, at two o'clock less than half. All three recordings carry about the same: what the town has on a weekday evening around nine, or on a Sunday between eight and nine.

| file | what it is |
|---|---|
| `flow_hours.json` | vehicles an hour at 66 places (69 count points), by direction and kind: twelve hours as counted, twelve hours of the night estimated |
| `flows_r1.py` | for the game: `share(hour, weekday)` for the whole town, `share(hour, weekday, point)` for one place; `flow(...)` gives vehicles an hour |
| `recorded.csv` | counted and recorded at each of 40 places, by direction, for the three recordings of the game and the three of job 30 |
| `make_hours.py`, `compare_counts.py`, `test_hours.py` | make the two files; the check |

## Counted and recorded
Cars and vans an hour, both directions (the recordings have no lorries and no motorcycles, and their buses come from the timetable). "game" is `../traffic/traffic_0800.bin`, `../now/traffic_1400.bin` and `traffic_1730.bin`; "job 30" are the ones with lights in `../lights/`.

| time | recording | counted, all 40 places | recorded | share | A roads | other roads |
|---|---|---|---|---|---|---|
| 08:00 | game | 39861 | 11202 | **28 %** | 31 % | 22 % |
| 08:00 | job 30 | 39861 | 12120 | **30 %** | 33 % | 25 % |
| 14:00 | game | 25402 | 11574 | **46 %** | 46 % | 44 % |
| 14:00 | job 30 | 25402 | 11847 | **47 %** | 47 % | 46 % |
| 17:30 | game | 40342 | 11934 | **30 %** | 32 % | 23 % |
| 17:30 | job 30 | 37191 | 11847 | **32 %** | 34 % | 27 % |

The 24 busiest places; the others and the directions are in `recorded.csv`. "Counted in" is the year of the count.

| place | counted in | 08:00 counted | game | job 30 | 14:00 counted | game | job 30 | 17:30 counted | game | job 30 |
|---|---|---|---|---|---|---|---|---|---|---|
| A322 (78287) | 2024 | 3568 | 1002 | 1277 | 2640 | 1128 | 1306 | 3818 | 1143 | 1309 |
| A322 Bagshot Road (6910) | 2024 | 3135 | 897 | 1074 | 2216 | 990 | 1104 | 3114 | 996 | 1102 |
| A329 Berkshire Way (78289) | 2022 | 2972 | 1086 | 1064 | 2143 | 1068 | 1017 | 3150 | 1101 | 1039 |
| A322 Downshire Way (93014) | 2022 | 2399 | 831 | 963 | 1869 | 834 | 874 | 2338 | 936 | 966 |
| A3095 Foresters Way (27652) | 2022 | 2351 | 807 | 867 | 1541 | 891 | 854 | 2307 | 846 | 880 |
| A329 Millennium Way (36977) | 2015 | 2196 | 633 | 621 | 1421 | 651 | 601 | 2446 | 642 | 552 |
| A3095 Crowthorne Road (78288) | 2022 | 2193 | 660 | 654 | 1324 | 669 | 678 | 2026 | 663 | 627 |
| A3095 Mill Lane (17564) | 2022 | 1897 | 669 | 691 | 1375 | 645 | 694 | 1919 | 627 | 660 |
| A329 London Road (56922) | 2023 | 1726 | 627 | 570 | 1292 | 633 | 562 | 1527 | 612 | 475 |
| B3408 Wokingham Road (800189) | 2018 | 1704 | 468 | 498 | 893 | 468 | 467 | 1772 | 456 | 490 |
| A3095 Church Road (46940) | 2019 | 1604 | 372 | 394 | 935 | 405 | 405 | 1300 | 450 | 412 |
| A329 Skimped Hill Lane (28099) | 2019 | 1548 | 498 | 483 | 1175 | 501 | 496 | 1807 | 573 | 466 |
| B3408 Wokingham Road (990080) | 2009 | 1429 | 387 | 419 | 726 | 372 | 381 | 1670 | 399 | 393 |
| A3095 Forest Road (57172) | 2018 | 1044 | 96 | 93 | 596 | 84 | 87 | 1094 | 105 | 99 |
| B3430 New Forest Ride (951820) | 2008 | 963 | 153 | 439 | 680 | 399 | 440 | 1458 | 399 | 450 |
| Park Road (801236) | 2018 | 952 | 216 | 282 | 460 | 246 | 237 | 784 | 240 | 280 |
| A3095 Warfield Road (94160) | 2024 | 938 | 285 | 268 | 534 | 270 | 261 | 955 | 315 | 237 |
| Ralphs Ride (930524) | 2009 | 912 | 108 | 168 | 406 | 150 | 145 | 884 | 147 | 120 |
| Hanworth Road (944775) | 2019 | 910 | 204 | 195 | 356 | 177 | 201 | 588 | 195 | 196 |
| Harvest Ride (930525) | 2009 | 793 | 195 | 148 | 358 | 138 | 153 | 573 | 135 | 136 |
| Ringmead (944776) | 2008 | 727 | 90 | 96 | 289 | 84 | 96 | 611 | 84 | 98 |
| Ringmead (930526) | 2009 | 638 | 96 | 88 | 304 | 63 | 69 | 526 | 84 | 78 |
| Opladen Way (944777) | 2019 | 574 | 174 | 152 | 317 | 138 | 145 | 642 | 156 | 169 |
| B3034 Forest Road (944770) | 2019 | 569 | 180 | 162 | 277 | 144 | 159 | 598 | 165 | 149 |

Why so few:
1. **The simulation was asked for no more.** `../made_by/t2_demand.py` allows at most 3.2 % of a day's traffic in an hour, because the junctions jammed; in truth it is 8.2 % at eight, 5.9 % at two, 8.6 % at half past five. Job 30 drove the same cars.
2. **13 places weren't known to it** (Ralphs Ride, New Forest Ride, Harvest Ride, Forest Road and others whose last count is older): there the share is 17, 36 and 19 % instead of 31, 47 and 32 %.
3. The filter took out cars that stood in one another.

Also missing is **the tide**. At eight 58 % of the cars go the busier way at the 21 larger places, in the recording 52 %, and at only 9 of the 21 it is the right way.

The other seven recordings aren't in this folder, so nothing could be counted in them. What the simulation was asked for, against what the counts and the national table give for a Monday (cars it took out afterwards not reckoned):

| 04:30 | 05:40 | 11:27 | 20:20 | 21:35 | 22:10 | 23:45 |
|---|---|---|---|---|---|---|
| 103 % | 84 % | 56 % | 82 % | 88 % | 95 % | 117 % |

So the evening and the night are about right, and only the day is too empty. **To mend it takes new recordings**; nothing can be added while playing. They should take their numbers from `flow_hours.json`, by hour and direction, for all places, and lift the limit step by step, now that the junctions have light programmes (job 30). How much they can take I haven't tried.

## share()
1 is Monday between eight and nine, the day and the hour of the recording 0800. The town (40 places in E 485000 to 490000, N 165000 to 172000):

| | 0 | 4 | 6 | 7 | 8 | 10 | 12 | 14 | 16 | 17 | 18 | 20 | 22 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Monday | 0.06 | 0.06 | 0.42 | 0.81 | 1.00 | 0.61 | 0.68 | 0.67 | 0.90 | 1.00 | 0.83 | 0.34 | 0.16 |
| Friday | 0.07 | 0.06 | 0.38 | 0.75 | 0.97 | 0.66 | 0.78 | 0.78 | 0.95 | 1.02 | 0.94 | 0.40 | 0.24 |
| Saturday | 0.10 | 0.05 | 0.16 | 0.28 | 0.48 | 0.82 | 0.90 | 0.81 | 0.75 | 0.72 | 0.61 | 0.35 | 0.23 |
| Sunday | 0.12 | 0.04 | 0.11 | 0.18 | 0.29 | 0.70 | 0.86 | 0.78 | 0.74 | 0.65 | 0.55 | 0.35 | 0.17 |

What it is good for today: on a Sunday at eight the recording of 0800 fits as it is. At every other hour of the day the recordings have too few cars to take any away. The first question reads the file (about 10 ms): ask once while the game loads.

## Where it comes from
All from the Department for Transport, Open Government Licence v3.0, read on 30 December 2026:
- **Raw counts:** <https://roadtraffic.dft.gov.uk/downloads>, the files `dft_rawcount_local_authority_id_180.csv` (Bracknell Forest), 113 (Wokingham), 179 (Windsor and Maidenhead), 135 (Surrey). People count on one weekday from 7:00 to 19:00, not in winter or in holidays.
- **The national table:** TRA0307 (all motor vehicles) and TRA0308 (cars, vans, lorries) by hour and day of the week, 2025, from <https://www.gov.uk/government/statistical-data-sets/road-traffic-estimates-tra>.

What I decided:
- The same area as in job 25: E 482000 to 491000, N 163000 to 173000.
- For each place **the last day counted**, but no day under the Covid rules (17 March 2020 to 18 July 2021: in April 2020 a third of the traffic).
- **Night, "estimated":** what was counted in the twelve hours, spread over the night as in the national table for that weekday, by kind, for each direction. No estimate for buses, which the timetable knows, and for cycles, for which this table has nothing.
- `share()` brings the count to another weekday with the same table. Saturday and Sunday have wholly the table's shape, only their height is the place's own: nobody counts at the weekend.

## What was tested
`python3 test_hours.py folder`:

    as counted: every number against the raw counts  ok    9432 numbers, 0 wrong; every place is there, with its last day outside the Covid rules
    the estimates: a day of the whole week against the department's ok    1.027 of its yearly averages for the same counts, together; the 66 places from 0.97 to 1.15, half of them within 5 %
    flow() on the day of the count is what the file says  ok    at most 0.25 vehicles an hour off (the estimates are rounded)
    the town is the sum of its places  ok    40 places
    Monday eight to nine is 1, everywhere  ok    the others from 0.010 to 2.98
        the town, the hours from 0 to 23:
        Mon  0.06 0.04 0.03 0.03 0.06 0.19 0.42 0.81 1.00 0.70 0.61 0.65 0.68 0.66 0.67 0.80 0.90 1.00 0.83 0.47 0.34 0.25 0.16 0.09
        Tue  0.05 0.03 0.03 0.03 0.06 0.19 0.45 0.88 1.08 0.72 0.59 0.62 0.65 0.64 0.67 0.82 0.94 1.07 0.90 0.51 0.35 0.26 0.18 0.10
        Wed  0.06 0.04 0.03 0.03 0.06 0.18 0.43 0.85 1.06 0.71 0.59 0.62 0.65 0.65 0.68 0.82 0.94 1.06 0.91 0.52 0.36 0.27 0.19 0.11
        Thu  0.06 0.04 0.03 0.03 0.06 0.18 0.43 0.85 1.06 0.72 0.60 0.64 0.67 0.66 0.68 0.84 0.94 1.07 0.94 0.55 0.39 0.29 0.21 0.12
        Fri  0.07 0.04 0.03 0.04 0.06 0.17 0.38 0.75 0.97 0.72 0.66 0.72 0.78 0.77 0.78 0.91 0.95 1.02 0.94 0.57 0.40 0.30 0.24 0.16
        Sat  0.10 0.06 0.04 0.04 0.05 0.09 0.16 0.28 0.48 0.67 0.82 0.89 0.90 0.86 0.81 0.76 0.75 0.72 0.61 0.47 0.35 0.28 0.23 0.18
        Sun  0.12 0.07 0.05 0.04 0.04 0.07 0.11 0.18 0.29 0.50 0.70 0.80 0.86 0.83 0.78 0.76 0.74 0.65 0.55 0.45 0.35 0.25 0.17 0.10
        the first question 10 ms, every other one 0.00028 ms
    counting at the gates against counting by lanes, now/traffic_1730 ok    at most 6 cars an hour apart at any of the 40 gates (one car in the 20 minutes counts as 3)

    all right

The second line is the real test of the estimates: the department works out a yearly average day from the same counts, nights and weekends included, with factors of its own. Mine agree to 3 % together.

## Not good enough, or worth knowing
- **One day's count.** A road works or a rainy day is in it. 54 % of all vehicles in the file were counted since 2022, 11 % (19 places, mostly small roads) before 2010. Where a place was counted in both times, today's numbers are 3 % lower than those of 2014 to 2019 and 9 % lower than those of 2007 to 2009.
- **The night's shape is the country's, not the town's.** By day the town differs from it: between the peaks it is emptier than Great Britain on average (0.67 of the morning at two o'clock, the country 0.90).
- **The game's day is 14 December.** In December the country drives some 8 % less than in the months in which is counted (TRA0305, 2021 to 2025: 94 against 98 to 106). Nothing is taken off for that.
- `share()` jumps at the full hour. Around six in the morning, when traffic doubles within the hour, take the middle of two hours.
- The A3095 at Newell Green has a gate in job 30's list but was never counted by the hour; the A322 has no name in OpenStreetMap at one place; two small places at the edge have none either.

FINISHED: job 26
