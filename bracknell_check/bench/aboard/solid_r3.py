"""What is solid in each bus, for the tests of aboard_bus_r3 (job 22): boxes in cm built straight from bus_sizes/*.json after bus_insides/inbus.py, without looking at sizes.py or bus_rooms.json.
Frame as in the game: x forward from the back axle, y to the right, z up from the road.   python3 solid_r3.py draws nothing, it only lists what it has built."""
import json, math, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); N = json.load(open(os.path.join(HERE, 'bus_sizes', 'bus_numbers.json'), encoding='utf-8')); B43 = json.load(open(os.path.join(HERE, 'bus_sizes', 'inside_b43f.json'), encoding='utf-8'))['seats']
KINDS = ('lion', 'flight', 'redd', 'plaind', 'south', 'plain', 'red', 'brack', 'brackl', 'x94')
class Solid:
    def __init__(s, kind):
        q = s.q = N[kind]; s.kind = kind; s.two = q['decks'] == 2; s.xb = q['xb']; s.wx = q['xb'] - q['xa']; s.B, s.what, s.body = [], [], []; low, high = q['floor'], q['step'][1]; zc = q['ceil']; hw = q['W'] / 2; s.low, s.high, s.edge = low * 100, high * 100, (q['xb'] - q['step'][0]) * 100; F = lambda xo: s.xb - xo
        def box(what, x0, x1, l0, l1, z0, z1, body=True):          # metres, l = to the left as in inbus.py
            s.B.append([100 * x0, 100 * x1, -100 * max(l0, l1), -100 * min(l0, l1), 100 * z0, 100 * z1]); s.what.append(what); s.body.append(body)
        d0, d1 = F(q['door'][1]), F(q['door'][0]); yd = q.get('ycab') or .215; s.door = (100 * d0, 100 * d1); Rr = q['arch'] + .05; zb = q['r'] + q['arch'] + .055; ys = q.get('ydrv') or .66
        # the driver's place: half-height door with a glass screen, the wall behind him, the dashboard
        box('door of the cab', d0 + .08, d1 - .20, -yd - .035, -yd, low, low + .98 + .86); box('wall behind the driver', d0 + .005, d0 + .035, -9, -yd - .02, low, min(zc - .02, low + 2.05)); box('dashboard', d1 - .02 - .22, d1 + 1, -9, -ys + .46, low, (q.get('dash') or .965) + .05); box('dashboard', d1 - .02, d1 + 1, -ys + .46, .15, low, (q.get('dash') or .965) + .05); box('dashboard', d1 + .08, d1 + 1, .15, 9, low, (q.get('dash') or .965) + .05)
        def pair(x, side, z, ya, yw):
            for y in (ya, yw): seat(x, side * y, z)
        def seat(x, y, z): box('seat', x - .104, x + .516, y - .22, y + .22, z, z + .46); box('back of a seat', x - .13, x + .05, y - .22, y + .22, z + .40, z + 1.02)
        if s.two:
            up = q['up']['floor']; zu = q['up']['ceil']; a, b, y = q['stair']; xa, xe = F(b), F(a); fwd = bool(q.get('stairfwd')); s.up, s.zc, s.zu = up * 100, zc * 100, zu * 100; s.well = (100 * xa, 100 * xe, 100 * y); s.fwd = fwd
            for x0, x1, l0, l1 in ((-9, xa, -9, 9), (xe, 99, -9, 9), (xa, xe, -y, 9)): box('floor between the decks', x0, x1, l0, l1, zc, up)
            box('ceiling upstairs', -9, 99, -9, 9, zu, zu + 9); box('board beside the stairs', xa, xe, -y - .02, -y, low, zc); box('guard round the stairs', *((xa, xe - .10) if fwd else (xa + .10, xe)), -y, -y + .03, up, up + .80)
            e = xa if fwd else xe; box('guard round the stairs', e - .015, e + .015, -9, -y, up, up + .80)
            e = xe if fwd else xa; box('wall under the stairs', e - .01, e + .01, -9, -y - .02, low, zc)
            if fwd: n, h, d = 8, (up - low) / 8, (xe - xa) / 7; [box('step', xa + d * i, xa + d * (i + 1), -9, -y, low, low + h * (i + 1), False) for i in range(7)]; s.steps = [(100 * (xa + d * i), 100 * (xa + d * (i + 1)), 100 * y, 999, 100 * (low + h * (i + 1))) for i in range(7)]
            else:
                zp = low + .71; h2 = (zp - low) / 3; L = (.26, .50, .74, 9.99); s.steps = [(100 * (xe + .04), 100 * (d0 - .10), 100 * L[i], 100 * L[i + 1], 100 * (low + h2 * (i + 1))) for i in range(3)]; h = (up - zp) / 6; d = (xe - xa) / 5; s.steps += [(100 * (xe - d * (i + 1)), 100 * (xe - d * i), 100 * y, 999, 100 * (zp + h * (i + 1))) for i in range(5)]
            box('wheel box', s.wx - Rr, s.wx + Rr, .60, 9, low, zb); box('luggage rack', s.wx - Rr + .06, s.wx + Rr - .06, .62, 9, zb, zc); [box('wheel box', -Rr, Rr, *w, high, zb + .02) for w in ((.52, 9), (-9, -.52))]
            for side, rows in ((1, q['rows_n']), (-1, q['rows_o'])):
                for xo, lv in rows:
                    x = F(xo) + .004
                    if side < 0 and x > xa - .75 and x < xe + .1: continue
                    pair(x, side, high if lv else low, .54, .98)
            for l in np.linspace(-.98, .98, 5): seat(F(q['back']) + .02, l, high + .12)
            for side, rows in ((1, q['up']['rows_n']), (-1, q['up']['rows_o'])): [pair(F(xo) + .004, side, up, .515, .955) for xo, _ in rows]
            for l in np.linspace(-.935, .935, 5): seat(F(q['up']['back']) + .02, l, up + .02)
            c = d0 - .35; box('next-stop screen', c - .055, c + .055, .30 - .28, .30 + .28, zc - .20 - .16, zc - .04, False); box('stop bell', c - .08, c - .02, -.35 - .28, -.35 + .28, zc - .09 - .06, zc - .03, False)
            box('screen over the windscreen upstairs', *sorted((s.front(zu - .03) - .115, s.front(zu - .265) - .165)), -.60, .60, zu - .265, zu - .03, False)
        else:
            s.up = None; s.zc = zc * 100; s.zu = None; s.steps = []; box('ceiling', -9, 99, -9, 9, zc, zc + 9); [box('wheel box', -Rr, Rr, *w, high, max(zb, .95)) for w in ((.55, 9), (-9, -.55))]
            if kind in ('south', 'plain', 'red', 'brack'):
                J = (q.get('inside') or {}).get('seats') or B43; last = min(a['x0'] for a in J); ch = (q.get('inside') or {}).get('chair', (445, 575))
                for a in J:
                    if a['tip']: box('folded seat', a['x0'] / 100, a['x1'] / 100, *sorted(((1 if a['y'] > 0 else -1) * v for v in (hw - .055 - .13, 9))), a['z'] / 100 + .36, a['z'] / 100 + 1.20); continue
                    side = 1 if a['y'] > 0 else -1; seat(a['x0'] / 100 + .104, a['y'] / 100 if a['x0'] == last else side * (.525 if abs(a['y']) < 60 else .955), a['z'] / 100)
                box('raised place', s.wx - .625, s.wx + .575, .58, 9, low, .70); box('raised place', s.wx - .625, s.wx + .775, -9, -.26, low, .70); [box('wheel box', s.wx - Rr, s.wx + Rr, *w, .70, zb + .02) for w in ((.60, 9), (-9, -.60))]; box('board by the door', s.wx + .545, s.wx + .575, .58, 9, .70, 1.72); box('back rest', ch[0] / 100 + .02, ch[0] / 100 + .09, -9, -.40, low + .45, low + 1.20)
            else:
                yw = .96 if hw > 1.23 else .945; [box('wheel box', s.wx - Rr, s.wx + Rr, *w, low, zb) for w in ((.56, 9), (-9, -.56))]; box('luggage rack', s.wx - Rr + .08, s.wx + Rr - .08, .60, 9, zb, zc); box('raised place', s.wx - .625, s.wx + .42, -9, -.28, low, .70); pair(s.wx - .50, -1, .70, .53, yw)
                for side, rows in ((1, q['rows_n']), (-1, q['rows_o'])): [pair(F(xo) + .004, side, high if lv else low, .53, yw) for xo, lv in rows]
                for l in np.linspace(-yw, yw, 5): seat(F(q['back']) + .02, l, high + .12)
            c = d0 - .55; box('next-stop screen', c - .055, c + .055, .02 - .28, .02 + .28, zc - .21 - .16, zc - .05, False); box('stop bell', c - .07, c - .01, -.52 - .25, -.52 + .25, zc - .08 - .06, zc - .02, False)
        s.B = np.array(s.B); s.body = np.array(s.body)
    def side(s, z):          # the lining's half width at height z (cm)
        q = s.q; z = z / 100; y = q['W'] / 2 - q['lean'] * max(0, z - q['zl']) - q['tuck'][1] * max(0, q['tuck'][0] - z) - (q['lean2'][1] * max(0, z - q['lean2'][0]) if q.get('lean2') else 0); return 100 * (y - .055)
    def front(s, z): P = s.q['nz'][0]; return s.xb + s.q['L'] / 2 - float(np.interp(z, [p[0] for p in P], [p[1] for p in P])) - .055          # metres, the windscreen in the middle
    def rear(s, z): P = s.q['tz'][0]; return s.xb - s.q['L'] / 2 - float(np.interp(z, [p[0] for p in P], [p[1] for p in P])) + .055
    def ground(s, x, y, z, foot=5.0):
        """the highest floor under somebody whose eye is at (x, y, z), foot cm before or behind him"""
        G = [s.low if x > s.edge else (s.low + s.high) / 2 if x > s.edge - 30 and abs(y) < 32 else s.high]
        if s.up and not (s.well[0] < x < s.well[1] and y > s.well[2]) and z > s.up + 60: G.append(s.up)
        G += [h for x0, x1, y0, y1, h in s.steps if x0 - foot <= x <= x1 + foot and y0 <= y <= y1 and h < z - 50]; return max(G)
    def foot(s, x, y, z):
        """the lowest and the highest floor under his feet: 12 cm before and behind him, 8 to the sides"""
        G = [s.ground(x + a, y + b, z, 2.1) for a in (-12, 0, 12) for b in (-8, 0, 8)]; return min(G), max(G)
    def near(s, x, y, z, door=False):
        """what the eye comes nearest to: (cm, what); door: he is in the doorway, where there is no outer wall"""
        B = s.B; d = np.sqrt(np.maximum(0, np.maximum(B[:, 0] - x, x - B[:, 1])) ** 2 + np.maximum(0, np.maximum(B[:, 2] - y, y - B[:, 3])) ** 2 + np.maximum(0, np.maximum(B[:, 4] - z, z - B[:, 5])) ** 2); i = int(d.argmin()); return min((float(d[i]), s.what[i]), (99.0 if door else s.side(z) - abs(y), 'outer wall'), (100 * s.front(z / 100) - x, 'windscreen'), (x - 100 * s.rear(z / 100), 'back wall'))
    def feet(s, x, y, floor, eye):
        """what his body comes nearest to, seen from above, of all that stands between his shins and his shoulders: (cm, what)"""
        B = s.B; k = s.body & (B[:, 4] < eye - 25) & (B[:, 5] > floor + 40); B = B[k]; d = np.hypot(np.maximum(0, np.maximum(B[:, 0] - x, x - B[:, 1])), np.maximum(0, np.maximum(B[:, 2] - y, y - B[:, 3]))); i = int(d.argmin()); return float(d[i]), s.what[np.flatnonzero(k)[i]]
if __name__ == '__main__':
    import collections
    for k in KINDS: S = Solid(k); print(k, len(S.B), dict(collections.Counter(S.what)))
