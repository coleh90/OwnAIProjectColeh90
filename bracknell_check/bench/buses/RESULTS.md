# Job 7: which bus to take (`bus_r1.py`, `test_bus.py`, `EXAMPLES_BUS.md`)

`python3 test_bus.py` (400 random trips between the 249 places, seed 1, leaving at random times between 06:00 and 21:00):

```
400 trips: by bus 109 (with a change 33), walking is quicker 291
trip: average 7.9 ms, worst of 95 in 100 16.5 ms, worst 26.8 ms  (goal: average under 60 ms)
faults: 0 []
timetable stops: 188, joined 185, not joined 3 [('Bracknell Fowlers Lane (NW-bound)', 0), ('Bracknell Fowlers Lane (SE-bound)', 0), ('Forest Park Mendip Road', 2)]
OK
```

What the test checks for every trip by bus:
- each bus is boarded at least 30 s before it leaves;
- times never run backwards, through walk, bus, change, bus, walk;
- the stops are on that journey and in that order;
- the legs add up to the arrival time;
- no trip arrives later than walking would.

**Joining the stops by name:** 185 of the 188 timetable stops join. The rules, tried in order after lower-casing and treating adj/adjacent and opp/opposite as the same:
- "Locality, indicator Name"
- "Locality Name (indicator)"
- "Name (indicator)"
- "Locality, Name"

If one name matches several NaPTAN stops more than 60 m apart, it doesn't count as joined. Not joined:
- Bracknell Fowlers Lane (NW-bound) and (SE-bound): no stop of that name in stops.json.
- Forest Park Mendip Road: matches two stops that are far apart.

Buses can't be boarded or left at these three stops.

Choices:
- **Times:** the recorded `arrives`/`leaves` columns, what the buses actually did that day, not the published times. Buses are boarded and left only where `stops_here` = 1.
- **Walking:** job 6's network at 1.35 m/s. At most 15 minutes to the first stop and from the last one.
- **Changing:** at the same stop, or at one within 150 m (walked at 1.3 × the straight line), with 1 minute to spare.
- **Search:** at most 3 hours ahead.
- **Arguments:** `trip(from, to, time)` takes (east, north) pairs and seconds after midnight. `next_buses` takes a timetable stop name, or a dict from `stops_near`.
- **Speed:** one search on the walking network from each end gives the walking time to every stop. The direct walk is a separate `walk_route_r1.find`.

FINISHED: job 7
