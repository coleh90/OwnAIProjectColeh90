"""What is open when in Bracknell, and where the lights are on. Reads open_hours.json beside it. Standard library only.     Claude, 30 December 2026; 1 January 2027: most lights stay on while a shop is shut

    is_open(name, weekday, seconds)     True or False; None: not in the list, or its hours couldn't be found
    glow(name, weekday, seconds)        how much of its light is on, 0.0 to 1.0: all of it from 30 minutes before opening until 45 minutes after closing, then what "night" in the list says for its kind; None as above
    lights(name, weekday, seconds)      is it lit, at least half of it?  True, False or None
    shop_lamps(SKY, weekday, seconds)   in the game, once a picture after SKY.tick(): the lamps inside The Lexicon's shops.  While the shops are shut most rooms stay lit, some at a third, a few are dark
    load(path=None)                     reads the list (about 1 ms); the others do it themselves the first time

name: as in places.json ("The Old Manor, the lounge"), or one of the names in open_hours.json ("Great Hollands Square, Londis").
weekday: 0 is Monday, 6 Sunday.  seconds: since midnight; 86,400 and more go on into the next day, less than 0 into the day before.
It is the usual week in term time: bank holidays, Christmas and New Year are not in it."""
import json, os
from bisect import bisect_right
DAY, WEEK, BEFORE, AFTER = 86400, 604800, 30 * 60, 45 * 60
DAYS = ('Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun')
DARK, DIM, LEFT, ROOM = .17, .42, .33, 1100.0          # shop_lamps: so many rooms in a hundred go dark after closing; from there up to DIM they are turned down to LEFT; the rest stay as they are.  Lamps in the same field of ROOM cm belong to one room
O, L, G = {}, {}, {}          # name -> [from, until, from, until ...] in seconds since Monday 0:00, in order: open; fully lit.  G: name -> what is left of its light at night
R = dict(list=None, base=None, minute=None, off=0)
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
    with open(path or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'open_hours.json'), encoding='utf-8') as f: J = json.load(f)
    P = J['places']; night = J['night']; O.clear(); L.clear(); G.clear()
    for n, e in P.items():
        q = [P[k] for k in e.get('any_of', ())] or [e]; T = [t for x in q if x.get('hours') for t in _times(x['hours'])]; X = [t for x in q if x.get('lit') for t in _times(x['lit'])]
        if any(x.get('hours') for x in q):
            for k in [n] + e['names']: O[k] = _join(T); L[k] = _join(T + X, BEFORE, AFTER); G[k] = night[e['kind']] if T else 0.0          # (closed for good: no light at all)
    return len(O)
def _at(D, name, weekday, seconds):
    if not O: load()
    E = D.get(name); return None if E is None else bisect_right(E, (weekday * DAY + seconds) % WEEK) % 2 == 1
def is_open(name, weekday, seconds): return _at(O, name, weekday, seconds)
def glow(name, weekday, seconds):
    full = _at(L, name, weekday, seconds); return None if full is None else 1.0 if full else G[name]
def lights(name, weekday, seconds):
    g = glow(name, weekday, seconds); return None if g is None else g >= .5


# ---------------------------------------------------------------- in the game: the lamps inside the shops of The Lexicon (T4_Shop_..., sky_r1._shops)
def _chance(x, y, z, k):
    """a number from 0 to 1 that belongs to this room and never changes"""
    h = (int(x // ROOM) * 73856093 ^ int(y // ROOM) * 19349663 ^ int(z // 400.0) * 83492791 ^ k * 2654435761) & 0xffffffff
    for _ in range(3): h = (h ^ h >> 15) * 0x2c1b3c6d & 0xffffffff; h ^= h >> 12
    return h / 4294967296.0
def left(x, y, z, weekday, seconds, name='The Lexicon'):
    """how much of its light a lamp at this place gives: the staff of each room leave, and come, at a time of their own"""
    q = _chance(x, y, z, 1)
    if q >= DIM: return 1.0
    w = _chance(x, y, z, 2); gone, back = 15 * 60 + 55 * 60 * w, 15 * 60 + 45 * 60 * w          # s after closing, s before opening
    for d in (0.0, -gone, back):          # open now, or not long ago, or soon?
        if is_open(name, weekday, seconds + d): return 1.0
    return 0.0 if q < DARK else LEFT
def shop_lamps(sky, weekday, seconds):
    """sky: the module sky_r1.  It makes its list of lamps anew every few seconds after dark and sets them all alike; this puts each room's share in before the picture is drawn"""
    S = sky.S; A = S.get('shops')
    if not A or R['off'] > 3: return 0
    new = A is not R['list']; m = int(seconds // 60)
    if not new and m == R['minute']: return 0
    try:
        if new: R['base'] = [(c, q, (lambda p: (p.x, p.y, p.z))(c.get_world_location())) for c, q in A] if not _quiet(weekday, seconds) else None
        elif R['base'] is None and not _quiet(weekday, seconds): R['base'] = [(c, q, (lambda p: (p.x, p.y, p.z))(c.get_world_location())) for c, q in A]
        R['minute'] = m; R['list'] = A
        if R['base'] is None: return 0          # the shops are open: nothing to do
        B = [(c, q * left(*p, weekday, seconds)) for c, q, p in R['base']]
        if [q for _, q in B] != [q for _, q in A]: S['shops'] = R['list'] = B; sky._shops(None)
        if _quiet(weekday, seconds): R['base'] = None
        R['off'] = 0; return sum(q > 0.0 for _, q in B)
    except Exception:          # a lamp has just been unloaded: with the next list (four times running: something else is wrong, and they all stay lit)
        R['off'] += 1; R['list'] = R['base'] = None; S['shops'] = None; return 0
def _quiet(weekday, seconds, name='The Lexicon'):
    """every room is fully lit: the shops are open, or were so 15 minutes ago, or will be in 15 minutes"""
    return bool(is_open(name, weekday, seconds) or is_open(name, weekday, seconds - 15 * 60) or is_open(name, weekday, seconds + 15 * 60))
