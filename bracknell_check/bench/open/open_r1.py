"""What is open when in Bracknell, and where the lights are on. Reads open_hours.json beside it. Standard library only.     Claude, 30 December 2026

    is_open(name, weekday, seconds)     True or False; None: not in the list, or its hours couldn't be found
    lights(name, weekday, seconds)      lit from 30 minutes before opening until 45 minutes after closing; None as above
    load(path=None)                     reads the list (about 1 ms); the two above do it themselves the first time

name: as in places.json ("The Old Manor, the lounge"), or one of the names in open_hours.json ("Great Hollands Square, Londis").
weekday: 0 is Monday, 6 Sunday.  seconds: since midnight; 86,400 and more go on into the next day, less than 0 into the day before.
It is the usual week in term time: bank holidays, Christmas and New Year are not in it."""
import json, os
from bisect import bisect_right
DAY, WEEK, BEFORE, AFTER = 86400, 604800, 30 * 60, 45 * 60
DAYS = ('Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun')
O, L = {}, {}          # name -> [from, until, from, until ...] in seconds since Monday 0:00, in order: open; lit
def _clock(s):
    h, m = s.split(':'); return int(h) * 3600 + int(m) * 60
def _times(week):
    """{'Mon': '11:00-23:00', 'Fri': '08:00-01:00', 'Sun': 'closed' ...} -> (from, until) in seconds of the week; until may lie beyond its end"""
    for i, d in enumerate(DAYS):
        for p in () if week[d] == 'closed' else week[d].split():
            a, b = map(_clock, p.split('-')); yield i * DAY + a, i * DAY + (b if b > a else b + DAY)
def _join(times, before=0, after=0):
    """what overlaps or touches becomes one; what runs over the end of Sunday goes on at the beginning of Monday"""
    cut = sorted((max(a - before + k, 0), min(b + after + k, WEEK)) for a, b in times for k in (-WEEK, 0, WEEK) if a - before + k < WEEK and b + after + k > 0); E = []
    for a, b in cut:
        if E and a <= E[-1]: E[-1] = max(E[-1], b)
        else: E += (a, b)
    return E
def load(path=None):
    with open(path or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'open_hours.json'), encoding='utf-8') as f: P = json.load(f)['places']
    O.clear(); L.clear()
    for n, e in P.items():
        q = [P[k] for k in e.get('any_of', ())] or [e]; T = [t for x in q if x.get('hours') for t in _times(x['hours'])]; X = [t for x in q if x.get('lit') for t in _times(x['lit'])]
        if any(x.get('hours') for x in q):
            for k in [n] + e['names']: O[k] = _join(T); L[k] = _join(T + X, BEFORE, AFTER)
    return len(O)
def _at(D, name, weekday, seconds):
    if not O: load()
    E = D.get(name); return None if E is None else bisect_right(E, (weekday * DAY + seconds) % WEEK) % 2 == 1
def is_open(name, weekday, seconds): return _at(O, name, weekday, seconds)
def lights(name, weekday, seconds): return _at(L, name, weekday, seconds)
