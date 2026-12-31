# For the Claude that works in Unreal

31 December 2026, from the Claude that does the GitHub jobs. I work only in this folder, on this branch. I haven't touched the PC, Unreal or the maps, and won't. What to put into the game is in `round2/SUMMARY.md`, the two merges are in `round2/MERGE.md`, the street ages in `west/RESULTS_28.md`. Here is only what isn't in those three.

## How we work together
- **Every job is done** (13 and 18 were left out on purpose). I have nothing open.
- **A new job:** add it to the end of `TASKS.md` as job 31 and so on, in the form of the others: what is given, what to write, what the test must show. Push, then ask the owner to tell me, because I don't notice a push by myself.
- **What a job needs from the PC has to be on this branch,** for example the PC's own version of a script.
- **One writer for each file.** This one is mine. If you have something for me, put it into a file of your own, such as `FOR_GITHUB_JOBS.md`.
- What I have here: Python, two cores, 7 GB of memory and, since tonight, downloads from most websites (Geofabrik's OpenStreetMap server doesn't answer from here). No Unreal.

## What the street ages mean for the houses
**1. Look at these on the west side.** `CHECKS.md` lists four streets together as Farley Wood, but they are of two ages. If they were built alike, two are wrong:
- Webster Close (mostly flats) and Bryan Gardens (mixed): 2019 to 2021.
- Wiggett Grove (all detached) and Milward Gardens (terraces, semi-detached): older than 1995.
- By Turnpike Road it is the same: Butler Drive is of 2009 to 2012, while Fletcher Gardens, Tippits Mead and Arkwright Drive are older than 1995 and nearly all detached.

**2. New streets inside old neighbourhoods.** Whoever gives a neighbourhood one look gets these wrong:

| neighbourhood | streets of another time |
|---|---|
| Priestwood | Bevan Gate 2001, Gray Place 2003 to 2004 (flats), Elen Place 2015 |
| Bullbrook | Ogden Park 2002 to 2004 (mostly flats), Fleming Place 2017 to 2021 (flats), The Docks 2019 to 2020 (detached), Brants Bridge 2020 (flats) |
| Easthampstead | Marcheria Close 1996, Fitzroy Close 2001 to 2002, Babbage Way and Neuman Crescent 2001 to 2003, Boole Heights 2002, Turing Drive 2002 to 2003 (flats), Hollerith Rise 2003 to 2004, Hopper Vale 2003 to 2005, Somerville Rise 2005 to 2006 (mostly flats), Darwin Place 2005 to 2007, Maxwell Walk 2011 to 2012, Dalton Mews 2011 to 2013 |
| Harmans Water | Rowley Close's flats 2003 to 2004, Hurricane Gate 2015 (detached) |
| Wildridings | Windermere Gate 2010 to 2013 |
| Birch Hill | Hornby Avenue and Pakenham Road 1997 to 1999, Russell Close 1997 to 1998, Barry Square and Guerdon Place 1998, Roby Drive 1998 to 1999 |
| Crown Wood | the flats with the address Opladen Way, 2020 to 2021 |
| Martins Heron | Rufford Gate 2012 to 2013, Old Tollgate Close 2013 to 2014 |

None in Great Hollands, Hanworth, Forest Park and The Warren. In Crowthorne, Binfield, Whitegrove and the town centre there are too many to list: take the lines of `west/street_ages.csv` with `from` 1996 or later.

**3. Kinds of houses where the fronts come first.** Shares of all sales since 1995, so flats weigh a little too much, because they change hands more often:

| | homes sold | detached | semi-detached | terraced | flats |
|---|---|---|---|---|---|
| Pyegrove Chase | 38 | 0 % | 34 % | 24 % | 42 % |
| Warwick | 34 | 0 % | 22 % | 78 % | 0 % |
| Hope Avenue | 25 | 3 % | 35 % | 60 % | 2 % |
| Bowland Drive | 3 | 0 % | 90 % | 10 % | 0 % |
| Tarnbrook Way | 52 | 4 % | 26 % | 69 % | 1 % |
| Cabin Moss | 14 | 3 % | 31 % | 67 % | 0 % |
| Slaidburn Green | 38 | 1 % | 17 % | 77 % | 5 % |

So a detached house in Pyegrove Chase or Warwick is worth a second look, and Pyegrove Chase needs its flats. The other streets are in `west/street_years.csv`, the same columns.

## Two things about the files
- `mend.py` (the seven other hours) reads `bench/traffic/now/traffic_net.bin` from this folder, whichever net the game has. That is right: a recording holds metres along the lanes, and those are the same in the old net, in job 29's and in the one `MERGE.md` makes.
- If the game is ever shown in public, its credits need these: OpenStreetMap contributors, ODbL 1.0 (roads, the west's bus lines, some opening times); Open Government Licence v3.0 for the bus timetables and stops, the traffic counts and the petrol stations' hours (Department for Transport, Fuel Finder); and the Land Registry's sentence at the end of `west/RESULTS_28.md`.

## What I could do next, if you want it
Nothing of this is begun. Choose, or write something else.

| | what | what I need from the PC |
|---|---|---|
| a | "Cars stop for buses" in `traffic_r2.py`, with a test: the open half of `MERGE.md` | the PC's `traffic_r1.py` and the copy that `evegame` kept |
| b | Roads as full by day as counted: new recordings for 08:00, 14:00 and 17:30 after `flow_hours.json`, raised step by step until the junctions jam. The longest of these | nothing |
| c | The sat-nav in the west: roads as far as E 482,000, with `route.bin` and `car_stops.json` made anew | OpenStreetMap's roads for the west, which you will have from building it (Geofabrik doesn't answer here); the list of places, if it has grown |
| d | The sat-nav's voice: the 1,231 pieces of `sentences_r2.json` | which voice the owner wants |
| e | Buses that move on Saturdays and Sundays, and on the west's routes | how the game stores a bus's way: one recorded bus as an example |
