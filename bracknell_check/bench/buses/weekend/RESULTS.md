# Job 25: Saturday, Sunday and the west side's buses (30 December 2026)

**The proof: all 486 journeys of the game's Monday agree with the published Monday at every stop to the minute** (7,641 of 7,641 times). So Saturday and Sunday, cut out in the same way, can be trusted as far as the operators' own data can.

| file | what it is |
|---|---|
| `times_saturday.csv.gz`, `times_sunday.csv.gz` | the two days, with the columns of `times_at_stops.csv.gz` |
| `times_monday.csv.gz` | the Monday made in the same way: it also has the west side, which the game's table lacks |
| `west_routes.json` | the 12 routes that stop west of E 485000: their stops in order and their line along the roads |
| `stops_r2.json` | `../stops.json` and 33 stops more; needed with the three tables |
| `heads.json` | number and words on the front of each bus |
| `workings.json` | which bus does which journeys, and a bus of the recorded Monday to take its body from |
| `gtfs.py`, `weekend.py`, `west_lines.py` | make all this from the sources below |
| `test_weekend.py` | the check |

## Where it comes from
Read on 30 December 2026. bustimes.org was not read.
- **Timetables:** Bus Open Data Service (Department for Transport), GTFS for the South East, version 20261230_044514, <https://data.bus-data.dft.gov.uk/timetable/download/gtfs-file/south_east/>. Open Government Licence v3.0.
- **Bus stops:** NaPTAN (Department for Transport), <https://naptan.api.dft.gov.uk/v1/access-nodes?dataFormat=csv&atcoAreaCodes=035,036,038>. Open Government Licence v3.0.
- **Roads for the lines:** OpenStreetMap, state of 29 December 2026, from Geofabrik, <https://download.geofabrik.de/europe/united-kingdom/england/berkshire-latest.osm.pbf>. © OpenStreetMap contributors, ODbL 1.0; that belongs in the game's credits if the lines are used.

## The three days
Monday 11, Saturday 16 and Sunday 17 January 2027. Every week of that month from the 4th on is the same.

| | Monday | Saturday | Sunday |
|---|---|---|---|
| journeys | 540 | 448 | 232 |
| stops with a bus | 303 | 289 | 235 |
| buses needed | 53 | 42 | 24 |
| most out at once | 39 (11:06) | 38 (10:55) | 20 (10:16) |
| 703 / 194 / 4 / 4a | 70 / 76 / 65 / 55 | 70 / 66 / 59 / 45 | 70 / 47 / 26 / 23 |
| 171 / 172 | 31 / 30 | 28 / 28 | 11 / 11 |
| 108 / 150 | 28 / 28 | 27 / 27 | 10 / 10 |
| 156 / 157 / 158 | 13 / 14 / 14 | 12 / 12 / 13 | 10 / - / 10 |
| 53 / X94 / 701 | 27 / 21 / 16 | 26 / - / 14 | - / - / 4 |
| 121 / 124 / 125, 125A, 125B / 151, 151A | 25 / 2 / 13 / 12 | 4 / - / 4 / 13 | - |

The first bus leaves the bus station at 02:50 and the last one comes in at 00:40 on all three days (the 703 to and from Heathrow).

## The proof, and what it found
    the proof: of the 486 journeys of the game's Monday {'at every stop to the minute': 486}; 7641 of 7641 times at stops the same; not in the game: {'121': 25, '124': 2, '125': 6, '125A': 3, '125B': 4, '151': 12, '4': 2}
        with the older edition instead: {'one minute off at small stops': 152, 'at every stop to the minute': 334}

- **The data hold Thames Valley Buses' January twice:** an older edition and one that begins on 2 January. Who takes both has every bus twice; who takes the older has 152 journeys one minute off at small stops. The newer one is used, 383 journeys of the older are left out on the Monday (330 on Saturday, 179 on Sunday).
- **The 54 journeys the game lacks** are all in the west: the Wokingham routes 121, 124, 125, 125A, 125B and 151, and the two journeys of route 4 that begin at Keephatch Gardens.
- The game's table writes **4 for the 4a as well**; the new ones keep them apart, as the front of the bus does.

## The west side's lines
`west_routes.json` has 32 ways of 12 routes (4, 4a, 108, 121, 124, 125, 125A, 125B, 150, 151, 151A, 194): `stops` with name, code, place and `at`, metres along the line; `line` in metres east and north; `journeys` a day. A bus that comes from outside begins at the edge of the area.

The timetable data hold no lines, only stops. So the way between two stops was worked out on OpenStreetMap's roads: only those buses may use, in the permitted direction, no banned turns, and every stop on the bus's left and in the direction its sign has in NaPTAN. One place was set by hand: from Doncastle Road southwards the recorded buses turn at the Berkshire Way roundabout, not at the small one before it.

## Using a day in the game
- `bus_r2.load(table='weekend/times_saturday.csv.gz', stops='weekend/stops_r2.json')` answers for that day.
- `python3 make_next.py ../buses/weekend/times_saturday.csv.gz` (job 24) writes `next_times.json` for that day.
- **The moving buses are still those of the recorded Monday.** For another day somebody has to make them anew: the times are in these tables, the ways of the town's routes in the recording, those of the west in `west_routes.json`. The trains, and the lights of job 30, know only the Monday as well.
- With `times_monday.csv.gz` and `west_routes.json` the west could get its buses on the Monday, too: 7 buses more for the Wokingham routes.

## What was tested
`python3 test_weekend.py cut.json.gz nodes.csv berkshire.osm.pbf`; without the three files it tests everything but the last line.

    the same columns, in the same order  ok    route, table, journey, vehicle, stop, timing_point, published_arrive, published_leave, arrives, leaves, leaves_minus_published_s, stops_here
    no bus goes back in time; arrives and leaves as published  ok    1220 journeys []
    nothing of ../stops.json is lost in stops_r2.json  ok    515 + 33
    monday: bus_r2 knows every stop, its next buses are the table's ok    303 stops, 299 questions, 0 wrong []; stops without a place: []
    monday: no bus does two journeys at once, no body is used twice ok    53 buses, 43 with a body of the game; without: {'701': 2, 'X94': 1, 'wokingham': 7}
    saturday: bus_r2 knows every stop, its next buses are the table's ok    289 stops, 300 questions, 0 wrong []; stops without a place: []
    saturday: no bus does two journeys at once, no body is used twice ok    42 buses, 38 with a body of the game; without: {'wokingham': 4}
    sunday: bus_r2 knows every stop, its next buses are the table's ok    235 stops, 299 questions, 0 wrong []; stops without a place: []
    sunday: no bus does two journeys at once, no body is used twice ok    24 buses, 24 with a body of the game; without: {}
    the chains of journeys                                           350 of 440 times the next journey of a bus was done by the same bus on the recorded Monday; 46 buses here, 64 recorded
    west_routes.json: every stop beside its line, on the left  ok    32 ways of 12 routes, 305 stops: half within 5.6 m, the farthest 13.0 (Bracknell Bus Station (Bay 4)); outside the bus station 11.2 (Wildridings, adj Ingleton); 1 on the right
    the lines and the ways of the recorded buses  ok    37092 seconds of driving on 4, 4a, 108, 150, 194: half within 2.0 m of the line (the lane is that far from the middle of the road), 95 in 100 within 4.9; more than 12 m off 383 s in the bus station, 12 s elsewhere
    every metre of the lines is road that buses may use that way ok    0 of 161467 m not; in the bus routes that OpenStreetMap has itself (some are older than the timetable): 4 75 %, 4a 98 %, 108 91 %, 194 98 %

    all right

The lines were checked against something nobody made from the same data: where the recorded buses really drove, second by second, on the five routes that have a recording.

## Not good enough, or worth knowing
- **Whole minutes.** At small stops several stops in a row have the same minute, as published. The game's own table has seconds, from the recording.
- **`vehicle` is no real number.** Nobody knows beforehand which bus comes. The journeys are chained so that each bus goes on from where it has arrived, on the routes that share their buses on the recorded Monday; 350 of 440 times this gives the bus that really did the next journey; it needs 46 buses where the recording has 64. Some find no recorded bus on their routes any more to take the body from: 10 on Monday (seven of them on the Wokingham routes), 4 on Saturday.
- **The line is the middle of the road,** not the lane, and not the bays of the bus station (up to 13 m off there).
- The lines of the routes without a recording (121, 124, 125, 151 and their variants) are the shortest permitted way, checked by nobody.
- Buses of the evening before that still drive after midnight are not in a day's table; they stand in the day before with 24:10 and so on, as in the game's own.
- Monday stands for Monday only: from Tuesday to Friday four journeys of the 703 differ.
- From 2 February 2027 the data of the 4, 4a and 701 end: take them anew then.
- "New Forest Ride" is two poles ten metres apart with one name, as in the game's table.

## Changed elsewhere
- My `../bus_r2.py`: `load()` takes another table and other stops; and where a name fits two poles, the one without "adj" or "opp" is meant. The recorded Monday gives the same 188 stops as before.
- My `../../next/make_next.py`, `heads.json`, `next_times.json` (job 24): **Q now says "4a" where it is the 4a** (310 of 6,296 buses at stops); nothing else in the data changed. `test_next.py` checks the number against `times_monday.csv.gz`; all right again.

FINISHED: job 25
