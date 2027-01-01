"""How many vehicles there should be at any hour of any day, from what the Department for Transport counted.   Claude, 30 December 2026, for Project Bracknell (job 26)
Python 3.11, standard library only.  Reads flow_hours.json beside it at the first question (10 ms: ask once while the game loads).

    share(hour, weekday)              for the whole town: how many vehicles against Monday between eight and nine, the day and the hour of the recording '0800'
    share(hour, weekday, point)       the same for one place: the number of a count point (one of the "ids" in flow_hours.json)
    flow(hour, weekday, point=None)   vehicles an hour, both ways; without a point: all the places in the town together
    points()                          the numbers of all places

hour: 0 to 24, with a fraction or without: the clock hour it lies in (17.5 is five to six).  weekday: 0 is Monday, 6 Sunday; a bank holiday is best taken as a Sunday.
All motor vehicles but the buses, which the timetable knows.
Monday to Friday from 7 to 19: what was counted there, brought from the weekday of the count to the one asked for with the department's national table.
All other hours, and Saturday and Sunday: estimated, the shape of that table, as high as the twelve counted hours make it."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); TOWN = (485000, 165000, 490000, 172000)          # the ground the game's traffic drives on (E, N, E, N)
X = {}

def _load():
    with open(os.path.join(HERE, 'flow_hours.json'), encoding='utf-8') as f: J = json.load(f)
    N, H = J['national'], J['counted_hours']; town = [[0.0] * 24 for _ in range(7)]; X['week'] = {}
    for p in J['points']:
        w = p['weekday']; W = [[0.0] * 24 for _ in range(7)]; X['week'].update(dict.fromkeys(p['ids'], W))
        for k in ('cars', 'vans', 'lorries', 'motorcycles'):
            t = N.get(k, N['all']); L = dict(zip(H, map(sum, zip(*(d[k] for d in p['counted'].values()))))); high = sum(L.values()) / sum(t[h][w] for h in H)
            for d in range(7):
                for h in range(24): W[d][h] += L[h] * t[h][d] / t[h][w] if d < 5 and h in L else high * t[h][d]
        if TOWN[0] <= p['east'] <= TOWN[2] and TOWN[1] <= p['north'] <= TOWN[3]: town = [[a + b for a, b in zip(u, v)] for u, v in zip(town, W)]
    X['town'] = town
def points():
    X or _load(); return list(X['week'])
def flow(hour, weekday, point=None):
    X or _load(); return (X['town'] if point is None else X['week'][point])[weekday % 7][int(hour) % 24]
def share(hour, weekday, point=None):
    return flow(hour, weekday, point) / flow(8, 0, point)
