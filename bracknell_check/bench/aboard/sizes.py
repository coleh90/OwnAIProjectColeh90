"""The rooms inside the ten kinds of bus, worked out once (job 22).     python3 sizes.py          writes bus_rooms.json (aboard_bus_r3.py reads only that)
                                                                     python3 sizes.py table    writes TABLE_2.md: what aboard_bus_r2 assumed and what is true
From bus_sizes/bus_numbers.json (all numbers of the bodies, metres, x to the back) and bus_sizes/inside_b43f.json (43 seats, cm), put together as bus_insides/inbus.py builds the insides: what stands in brackets below is its function.
Frame of everything written: cm, origin on the road under the middle of the back axle, x forward, y to the RIGHT (the door is on the left, y < 0), z up.  inbus.py has y to the left, so signs turn round here.
What the files don't say is chosen here and in capitals: how far a body stays from walls and seats, and how the eye ducks under a low ceiling."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); NUM = os.path.join(HERE, 'bus_sizes', 'bus_numbers.json'); B43 = os.path.join(HERE, 'bus_sizes', 'inside_b43f.json'); OUT = os.path.join(HERE, 'bus_rooms.json')
KINDS = ('lion', 'flight', 'redd', 'plaind', 'south', 'plain', 'red', 'brack', 'brackl', 'x94')
T = .055; WIDE = .44; LONG = .62; LEAN = .104          # lining inside the skin [T_]; a seat's width (two stand .43 to .44 apart), its length from the upper rear edge of the back to the front of the cushion [inside_b43f: x1 - x0], and how far the back leans [plan43: x0 + .104 is its foot]
WALL, BOARD, SEAT, KNEE, HEAD, EYE = 25.0, 12.0, 15.0, 3.0, 14.0, 165.0          # CHOSEN, cm: the eye stays so far from the outer walls (as in r2), from boards, cab and wheel boxes, from the seats' sides and backs, from their front edge, from what is overhead; the eye over the floor (the game's)
def at(P, z):
    """a line of points (z, x) at height z, straight between them (busbody.py rounds the corners: a few mm)"""
    for (a, u), (b, v) in zip(P, P[1:]):
        if z <= b: return u + (v - u) * max(0.0, z - a) / (b - a)
    return P[-1][1]
class Body:
    """what busbody.BusBody says about the skin, and inbus.Bus about the lining: metres, x forward from the back axle, y > 0 left"""
    def __init__(s, k): s.k = k; s.e = k['L'] / 2; s.hw = k['W'] / 2; s.xb = k['xb']
    def side(s, z):          # [S, yi]
        q = s.k; y = s.hw - q['lean'] * max(0.0, z - q['zl']) - q['tuck'][1] * max(0.0, q['tuck'][0] - z)
        if q.get('lean2'): y -= q['lean2'][1] * max(0.0, z - q['lean2'][0])
        return y - T
    def front(s, z): return s.xb + s.e - at(s.k['nz'][0], z) - T          # [Xf, x1] in the middle of the bus
    def back(s, z): return s.xb - s.e - at(s.k['tz'][0], z) + T          # [Xr, x0]
    def X(s, x): return s.xb - x
def seats(kind, k, b, low, high, up):
    """every seat: [foot of the back x, y (left +), height of the floor under it, deck, looks (degrees from the bus's front, to the right +), what]   all metres"""
    L = []
    def pair(x, side, z, ya, yw, deck, what): L.extend([[x, side * y, z, deck, 0, what] for y in (ya, yw)])          # [pair]
    if k['decks'] == 2:          # [double, upper]
        a, c, ys = k['stair']; xa, xe = b.X(c), b.X(a)
        for side, rows in ((1, k['rows_n']), (-1, k['rows_o'])):
            for xo, lv in rows:
                x = b.X(xo) + .004
                if side < 0 and xa - .75 < x < xe + .1: continue
                pair(x, side, high if lv else low, .54, .98, 0, 'high' if lv else 'low')
        L += [[b.X(k['back']) + .02, -.98 + .49 * i, high + .12, 0, 0, 'back'] for i in range(5)]
        for side, rows in ((1, k['up']['rows_n']), (-1, k['up']['rows_o'])):
            for xo, _ in rows: pair(b.X(xo) + .004, side, up, .515, .955, 1, 'up')
        L += [[b.X(k['up']['back']) + .02, -.935 + .4675 * i, up + .02, 1, 0, 'back'] for i in range(5)]
    elif kind in ('south', 'plain', 'red', 'brack'):          # [plan43]
        J = (k.get('inside') or {}).get('seats') or json.load(open(B43, encoding='utf-8'))['seats']; last = min(a['x0'] for a in J)
        for a in J:
            y, z, x = a['y'] / 100, a['z'] / 100, a['x0'] / 100 + LEAN; side = 1 if y > 0 else -1
            if a['tip']: L.append([(a['x0'] + a['x1']) / 200, side * (b.side(1.0) - .02), z, 0, 90 * side, 'tip-up']); continue          # folded against the wall; who sits on it looks across
            L.append([x, y if a['x0'] == last else side * (.525 if abs(y) < .6 else .955), z, 0, 0, 'back' if a['x0'] == last else 'raised' if a['z'] > 66 else 'high' if a['z'] > 60 else 'low'])
    else:          # [single]
        yw = .96 if b.hw > 1.23 else .945; wx = k['xb'] - k['xa']
        for side, rows in ((1, k['rows_n']), (-1, k['rows_o'])):
            for xo, lv in rows: pair(b.X(xo) + .004, side, high if lv else low, .53, yw, 0, 'high' if lv else 'low')
        L += [[b.X(k['back']) + .02, -yw + yw / 2 * i, high + .12, 0, 0, 'back'] for i in range(5)]; pair(wx - .50, -1, .70, .53, yw, 0, 'raised')
    return L
def eye(q):
    """where the eye of somebody is who sits there: [eye_low, eye_up: .20 before the foot of the back, 1.24 over the floor, 1.265 upstairs]; the raised ones of the plan of 43 sit .276 before it"""
    x, y, z, deck, look, what = q
    if what == 'tip-up': return x, y - math.copysign(.30, y), z + 1.24          # CHOSEN: his head 30 cm from the wall
    return x + (.276 if what == 'raised' and abs(y) != .53 and abs(y) not in (.96, .945) else .20 - .004 * (what in ('low', 'high', 'up') and True)), y, z + (1.265 if deck else 1.24)
def room(kind, k):
    b = Body(k); two = k['decks'] == 2; low, high = k['floor'], k['step'][1]; edge = b.X(k['step'][0]); ax = k['xb'] - k['xa']; up = k['up']['floor'] if two else None; zc = k['ceil']; zu = k['up']['ceil'] if two else None; R = k['arch'] + .05; cm = lambda *v: [round(100.0 * a, 1) for a in v]; Q = seats(kind, k, b, low, high, up)
    ex, eo, eb = [min(z + EYE / 100, c - HEAD / 100) for z, c in ((low, zc), (high, zc), (up or low, zu or zc))]          # heights of the eye: low floor, high floor, upstairs
    d1, d0, sill, top = b.X(k['door'][0]), b.X(k['door'][1]), k['door'][2], k['door'][3]; yd = k.get('ycab') or .215
    P = dict(two=two, axle=cm(ax)[0], floor=cm(low)[0], high=cm(high)[0], edge=cm(edge)[0], tread=30.0, up=cm(up)[0] if two else None, ceil=cm(zc)[0], ceil_up=cm(zu)[0] if two else None, door=cm(d0, d1), sill=cm(sill)[0], door_top=cm(top)[0], cab=cm(d0 + .02, yd), wall=cm(b.side(ex))[0], wall_up=cm(b.side(eb))[0] if two else None)
    # how far one gets to the front: the dashboard below [cab: back], the windscreen and the glass panel over it upstairs [screens_up]
    P['front'] = cm(d1 - .02)[0] - WALL; P['front_up'] = round(min(100 * b.front(eb) - WALL, 100 * (b.front(zu - .03) - .115) - BOARD), 1) if two else None
    # what stands in the way: [x from, x to, y from, y to, deck, what] with y to the right, already grown by the distance the eye keeps
    W = [[], []]; w0, w1 = 100 * b.side(ex), 100 * b.side(eb)
    def block(x0, x1, y0, y1, deck, what, m=BOARD):          # y left +, metres
        a, c = sorted((-100 * y0, -100 * y1)); W[deck].append([round(100 * x0 - m, 1), round(100 * x1 + m, 1), round(a - m if a > -90 else -200, 1), round(c + m if c < 90 else 200, 1), what])
    def hang(x0, x1, y0, y1, z, what, mx=.52, my=.25): return [*cm(x0 - mx, x1 + mx, y0 - my, y1 + my, z), what]          # what hangs so low that one ducks, and from where on (CHOSEN: 52 cm before a big thing, or who runs is too late; 15 before a small one)
    rows = {}
    for x, y, z, deck, look, what in Q:
        if what == 'tip-up': continue
        rows.setdefault((round(x, 3), deck, 0 if what == 'back' else 1 if y > 0 else -1), []).append(abs(y))
    for (x, deck, side), ys in sorted(rows.items()):
        x0, x1 = round(100 * (x - LEAN) - SEAT, 1), round(100 * (x - LEAN + LONG) + KNEE, 1); y0 = 100 * (min(ys) - WIDE / 2) - SEAT
        W[deck].append([-900.0, x1, -200.0, 200.0, 'back row'] if side == 0 else [x0, x1, *((-200.0, round(-y0, 1)) if side > 0 else (round(y0, 1), 200.0)), 'seats'])
    block(d0 + .02, d1 + .5, -yd, -3, 0, 'cab')
    if two:
        a, c, ys = k['stair']; xa, xe = b.X(c), b.X(a); fwd = bool(k.get('stairfwd')); st = dict(forward=fwd, well=cm(xa, xe), side=cm(ys)[0])
        if fwd:          # [stairs, fwd]: 8 risers from the low floor, rising to the front
            n = 8; h = (up - low) / n; d = (xe - xa) / (n - 1); st.update(steps=n, rise=cm(h)[0], tread=cm(d)[0], flights=[dict(axis='x', x=cm(xa, xe), y=[cm(ys)[0] + BOARD, w0 - WALL], z=[[cm(xa - d / 2)[0], cm(low)[0]], [cm(xe + d / 2)[0], cm(up)[0]]])])
        else:          # [stairs]: three steps to the right on to the box over the wheel, then 6 risers up to the back
            zp = low + .71; h2 = (zp - low) / 3; n = 6; h = (up - zp) / n; d = (xe - xa) / (n - 1); x0, x1 = xe + .04, d0 - .10; y3 = (.26, .50, .74)
            st.update(steps=3 + n, rise=cm(h)[0], tread=cm(d)[0], landing=cm(zp)[0], flights=[dict(axis='y', x=cm(xe + .12, x1), y=[cm(y3[0])[0], w0 - WALL], z=[[cm(y3[0] - .12)[0], cm(low)[0]], [cm(y3[2] + .12)[0], cm(zp)[0]]]), dict(axis='x', x=cm(xa, xe + .12), y=[cm(ys)[0] + BOARD, w0 - WALL], z=[[cm(xe + d / 2)[0], cm(zp)[0]], [cm(xa - d / 2)[0], cm(up)[0]]])])
        for F in st['flights']: F['y'][1] = round(F['y'][1], 1)
        P['stairs'] = st
        block(xa, xe if fwd else d0 - .10, -(ys if fwd else .26), -3, 0, 'stairs', 0.0); block(xa, xe, -ys, -3, 1, 'stairs', 0.0)          # nobody walks into them but at their ends: aboard_bus_r3 knows how
        block(xa, xe, -ys, -ys, 0, 'board beside the stairs'); block(xa + (0 if fwd else .10), xe - (.10 if fwd else 0), -ys, -ys, 1, 'guard round the stairs'); block(xa if fwd else xe, xa if fwd else xe + .05, -ys, -3, 1, 'guard round the stairs')
        block(ax - R, ax + R, .60, 3, 0, 'wheel box and rack')
        if fwd: block(ax - R, ax + R, -.60, -3, 0, 'wheel box (assumed)')
        block(*((xe, xe) if fwd else (xa, xa)), -ys, -3, 0, 'wall under the stairs')
        c = d0 - .35; P['duck'] = [hang(c - .06, c + .06, -.56, -.04, zc - .20 - .14, 'next-stop screen'), hang(c - .08, c - .02, .07, .63, zc - .09 - .06, 'stop bell', .15, .12)]          # [screen_box, bell]
    else:
        P['stairs'] = None; raised = kind in ('south', 'plain', 'red', 'brack')
        if raised:          # [podium]
            block(ax - .625, ax + .575, .58, 3, 0, 'raised place and wheel box'); block(ax - .625, ax + .775, -.26, -3, 0, 'raised places')
            I = k.get('inside') or {}; ch = I.get('chair', (445, 575)); block(ch[0] / 100 + .01, ch[0] / 100 + .07, -.40, -3, 0, 'back rest for a wheelchair'); P['bay'] = [float(ch[0] + 6), float(ch[1] - 2), 1]          # [bay]; 1: on the right
        else: block(ax - R, ax + R, .56, 3, 0, 'wheel box'); block(ax - .625, ax + .42, -.28, -3, 0, 'raised places'); block(ax + .42, ax + R + .04, -.50, -3, 0, 'wheel box'); P['bay'] = cm(b.X(k['rows_n'][0][0]) + .55, ax - R - .08) + [-1]
        c = d0 - .55; P['duck'] = [hang(c - .06, c + .06, -.28, .24, zc - .21 - .14, 'next-stop screen')]
    if two: P['bay'] = cm(b.X(k['rows_n'][0][0]) + .55, ax - R - .06) + [-1]
    P['gangway'] = round(100 * (min(abs(q[1]) for q in Q if q[5] in ('low', 'high')) - WIDE / 2), 1); P['gangway_up'] = round(100 * (.515 - WIDE / 2), 1) if two else None
    P['blocks'] = W; P['seats'] = [[*(round(v * 100, 1) for v in (e[0], -e[1], e[2])), q[3], q[4], q[5]] for q in Q for e in [eye(q)]]
    return P
def main():
    N = json.load(open(NUM, encoding='utf-8')); rooms, same = {}, {}
    for kind in KINDS:
        r = json.loads(json.dumps(room(kind, N[kind]))); twin = next((q for q, v in rooms.items() if v == r), None)
        if twin: same[kind] = twin
        else: rooms[kind] = r
    import aboard_bus_r3 as AB          # where one stands when one gets up from each seat: the nearest place to stand that is free, found with the game's own rules
    for kind, r in rooms.items(): P = AB.ready(json.loads(json.dumps(r))); r['stand'] = [AB.near(P, *q[:2], q[3], along=q[5] != 'tip-up') for q in r['seats']]
    json.dump(dict(what='made by sizes.py: cm, origin on the road under the back axle, x forward, y to the right, z up; seats: eye x, y, z, deck, looks (degrees), kind; blocks: x from, to, y from, to (grown by the distance kept), what; duck: the same, and the height that is free', rooms=rooms, same=same), open(OUT, 'w'), separators=(',', ':')); print('%s: %d rooms, %s; %.0f kB' % (os.path.basename(OUT), len(rooms), ', '.join('%s = %s' % z for z in same.items()), os.path.getsize(OUT) / 1e3))
    for kind in KINDS: r = rooms[same.get(kind, kind)]; print('  %-7s seats %d + %d, floor %.1f and %.1f from x %.1f back, door %.0f..%.0f, wall %.1f, gangway +-%.1f' % (kind, sum(q[3] == 0 for q in r['seats']), sum(q[3] == 1 for q in r['seats']), r['floor'], r['high'], r['edge'], *r['door'], r['wall'], r['gangway']))
if __name__ == '__main__': main() if sys.argv[1:2] != ['table'] else __import__('sizes_table').main()
