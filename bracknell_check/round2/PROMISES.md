# Job 21: what each module promises, and how I would break it

Written from `TASKS.md` alone, before opening any `RESULTS.md` or the code (29 December, 22:20).
What came out of it is in `CHECK.md`.

## 1. `bench/nav/nav_r2.py` (job 19)
Promises
1. Takes the place of nav_r1 with no change in drive_r1: same `tick` and `forget`.
2. `go_to(name, east, north)`, `stop()`, `guiding()` = name, metres, minutes left, or `None`.
3. While it guides: thick line, arrow, distance and road name on top; minutes, miles and limit below. Without a destination exactly nav_r1's picture.
4. Over 25 m off the way for 2 s: a new way, at most 1 ms of search a picture, the old way stays meanwhile.
5. `speak` gets the list of pieces. 6. A fault gives nav_r1's picture and one warning.
7. Three drawings a second under 3 ms, other pictures under 0.05 ms on average, `route.bin` once in under 0.3 s.

How I would break it
- `go_to(B)` while the search for A runs; `stop()` in the middle of a search; `go_to` twice with the same place; `go_to` from inside `speak`.
- The destination is where the car stands; 5 m behind it; on a road no car can reach; in a field; outside the map; not a number.
- No way at all: does it search again in every picture for ever? Does anybody learn of it?
- The driver gets out (`forget`), walks, takes another car somewhere else: is the old way still drawn, does it speak for a car that nobody sits in, does it find a new way?
- Pictures of 5 to 250 ms, also mixed: is a turn left out, are two sentences on top of each other, is the 1 ms kept?
- A turn for which `say` gives nothing, or a road name without a piece. `speak` not set, or `speak` that raises.
- Driving the way backwards: he stays within 25 m of the line, so "off the way" never fires.
- A way that passes the same spot twice (a loop, a dead end): does `where` jump to the later part?
- Three hours without a stop: lists that grow, pictures that get slower, sentences that stop coming.
- `route.bin` missing or cut short: nav_r1's picture, one warning, not one a picture.

## 2. `bench/aboard/aboard_bus_r1.py` (job 10)
Promises: walk about in a bus, up the stairs of a double-decker, sit on any seat, get off only where the bus stands. All kinds of bus.

How I would break it
- 2,000 random scenes and more: random keys, 5 to 250 ms a picture, bends, braking, slopes.
- In the doorway as the doors close or as it moves off. Walking against the door while it drives.
- On the stairs while it brakes or turns; half way up when it vanishes; sitting upstairs when it vanishes.
- The bus vanishes at the end of its run, is put somewhere else (a jump over 50 m), or another bus takes its place in the list.
- Standing up from every single seat: does he end up in a wall, in another seat, stuck?
- Can every seat, and the stairs, be reached on foot from the door? Can he come back to the door from each?
- Two buses at one stop: into the right one. A bus of a kind the script doesn't know.

## 3. `bench/satnav/walk_route_r1.py` (job 6)
Promises: job 1's functions on foot at 1.35 m/s, an option without steps, underpasses rather than crossing big roads, never along trunk roads, directions one can follow.

How I would break it
- My own network straight from the raw files, my own shortest way: does it miss ways, or take worse ones than its own rules allow?
- Count crossings at road level with and without its liking for underpasses, over many trips. List those over a main road with an underpass within 150 m.
- Steps in a "no steps" way; trunk roads; closed paths (`access=no`, `foot=no`, `private`); railway lines crossed without a bridge.
- "Left" and "right" against the points; "through the underpass" against `tunnel=yes`; the length against the points.
- Start and end in the same place, 1 m apart, in a lake, outside the map.

## 4. `bench/buses/bus_r1.py` (job 7)
Promises: `stops_near`, `next_buses(stop, time, n)`, `trip(from, to, time)` with at most one change or "walking is quicker"; no bus missed, no time backwards, never slower than walking.

How I would break it
- 23:50 with a bus at 00:10; after the last bus; 03:00; times over 24:00; a stop with one bus a day, a minute before and after it.
- Five trips worked out by hand from the csv. A search of my own over the whole csv: is there an earlier arrival with at most one change that it misses?
- Getting on at the last stop of a journey (nobody can ride on); getting off before getting on; a journey that calls at a stop twice.
- The three stops that didn't join by name: find them by their place.

## 5. `bench/satnav/place_facts.json` (job 8) and `SCRIPTS.md` (job 15)
- 20 places drawn at random: street, nearest stop, minutes on foot and by car, side of the town, each worked out again from the raw data without the modules it was made with.
- 10 lines of `SCRIPTS.md` drawn at random and held against the code: keys, files, who calls it, what it changes.

## 6. `west/ANSWERS.csv`, rows 13 to 24 (job 20)
- Open every source. Does the page say it, for that street and not for a neighbour? "holds", "partly" or "doesn't hold".

## 7. `bench/grass/grass_fast.py` (job 12)
Promises: the same cells in view for at least 30 % less time; no cell within 40 m missing at any moment.

How I would break it
- 200 places it was never tested at, jumps between them, turning on the spot, flying up and down, driving through the edge of a square, long pictures: every cell, its place, its look and its picture compared with grass_r1's, picture by picture.
- A square whose picture is missing or late; the ground under a cell changes; switched off and on.

## 8. `bench/satnav/voice_r1.py` (job 5)
Promises: `limit_at`, `sentences.json`, `say(route, metres, mph)` early enough, no overlap, British wording.

How I would break it
- Read 100 sentences drawn at random aloud: would a person say them like that? Wrong exit, wrong side, "in 0 yards", a name twice, a road number read as a word.
- Does every piece that is played exist in `sentences.json`? Does the last sentence come before the turn and not after it?
- `limit_at` against `maxspeed` of the nearest road that runs the way the car faces, at random points.
