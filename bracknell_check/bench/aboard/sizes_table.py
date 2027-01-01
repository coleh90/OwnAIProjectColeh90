"""python3 sizes.py table  (or this file itself)     writes TABLE_2.md: the numbers aboard_bus_r2.plan() used, those of bus_rooms.json, and the difference, for every kind of bus (job 22)"""
import json, math, os, statistics, sys, types
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.modules.setdefault('walk_r7', types.ModuleType('walk_r7'))
KINDS = (('lion', 'flight'), ('redd', 'plaind'), ('south', 'plain', 'red'), ('brack',), ('brackl',), ('x94',))
def main():
    import aboard_bus_r2 as OLD, aboard_bus_r3 as NEW
    num = json.load(open(os.path.join(HERE, 'bus_sizes', 'bus_numbers.json'), encoding='utf-8')); f = lambda v: '-' if v is None else v if isinstance(v, str) else '%.1f' % v if abs(v - round(v)) > .04 else '%d' % round(v)
    out = ['# The buses with their true sizes (job 22)', '', 'Made by `python3 sizes.py table`. All numbers in cm: x from the middle of the back axle, forward; y from the middle of the bus, to the right (the door is on the left); heights over the road.', '**Old** is what `aboard_bus_r2.plan()` assumed or derived (TABLE.md), **new** is `bus_rooms.json`. **From** names the field of `bus_sizes/bus_numbers.json` (`b43f`: `inside_b43f.json`) and, in brackets, the function of `bus_insides/inbus.py` that builds the inside with it.', 'What is still assumed stands at the end.', '']
    for G in KINDS:
        k = G[0]; o, n, q = OLD.plan(k), NEW.plan(k), num[k]; R = []; st, so = n['stairs'], o['stairs']
        def row(what, a, b, src): R.append('| %s | %s | %s | %s | %s |' % (what, f(a), f(b), '%+.1f' % (b - a) if not isinstance(a, (str, type(None))) and not isinstance(b, (str, type(None))) else 'new' if a is None else '-' if b is None else 'differs' if a != b else 'same', src))
        back = lambda d: next(x for x in range(-400, 400) if NEW.free(n, float(x), 0.0, d)); old = lambda d: next(x for x in range(-400, 400) if OLD.free(o, float(x), 0.0, d, (float(x), 0.0)))
        row('floor by the door', o['floor'], n['floor'], '`floor`'); row('floor in the back', o['floor'], n['high'], '`step`'); row('two steps up to it, the first at x', None, n['edge'], '`step` [lower]'); row('ceiling', None, n['ceil'], '`ceil`')
        if n['two']: row('floor upstairs', o['up'], n['up'], '`up.floor`'); row('ceiling upstairs', None, n['ceil_up'], '`up.ceil`')
        row('inner wall, y, at the height of the eye', o['wall'], n['wall'], '`W`, `lean`, `tuck`')
        if n['two']: row('inner wall upstairs, y', o['wall'], n['wall_up'], '`W`, `lean`, `lean2`')
        row('door, back edge x', o['door'][0], n['door'][0], '`door`'); row('door, front edge x', o['door'][1], n['door'][1], '`door`'); row('door, sill', None, n['sill'], '`door`'); row('driver\'s cab from x', o['cab'][0], n['cab'][0], '`door` [cab]'); row('driver\'s cab from y', o['cab'][1], n['cab'][1], '`ycab`, else 21.5 [cab]')
        row('between the seats, half the width', o['aisle'][1], n['gangway'], ('`rows`' if q.get('rows_n') and not (k in ('south', 'brack')) else '`b43f`') + ' [' + ('double' if n['two'] else 'plan43' if k in ('south', 'brack') else 'single') + ']'); n['two'] and row('the same upstairs', o['aisle'][1], n['gangway_up'], '[upper]')
        row('how far forward one gets, x', o['front'] - 25.0, n['front'], '`door` [cab: dashboard]'); row('how far back one gets in the gangway, x', old(0), back(0), '`back`')
        if n['two']: row('how far forward upstairs, x', o['front'] - 60.0, n['front_up'], '`nz` [screens_up]'); row('how far back upstairs, x', old(1), back(1), '`up.back`')
        if st:
            row('stairs: which way they rise', 'to the front', 'to the front' if st['forward'] else 'three steps to the right, then to the back', '`stairfwd` [stairs]'); row('stairs: steps', 8, st['steps'], '[stairs]'); row('stairs from x', so[0], st['well'][0], '`stair`'); row('stairs to x', so[1], st['well'][1] if st['forward'] else st['flights'][0]['x'][1], '`stair`' + ('' if st['forward'] else ', `door`')); row('stairs: the board beside them, y', so[2], st['side'], '`stair`'); row('stairs: rise of a step', (o['up'] - o['floor']) / 8, st['rise'], '[stairs]')
            if not st['forward']: row('stairs: landing over the wheel', None, st['landing'], '[stairs]')
        for d, name in ((0, 'seats' + (' below' if n['two'] else '')), (1, 'seats upstairs')):
            a, b = [s for s in o['seats'] if s[3] == d], [s for s in n['seats'] if s[3] == d]
            if not b: continue
            row(name, len(a), len(b), '`rows_n`, `rows_o`, `back`' if k not in ('south', 'brack') else '`b43f`' if k == 'south' else '`inside.seats`'); D = [min(math.hypot(s[0] - u[0], s[1] - u[1]) for u in a) for s in b]; H = [s[2] - (min(a, key=lambda u: math.hypot(s[0] - u[0], s[1] - u[1]))[2] + 78.0) for s in b]
            R.append('| from each true seat to the nearest old one | | half within %.0f, the worst %.0f | | |' % (statistics.median(D), max(D))); R.append('| the eye of who sits there, against the old one | | from %+.0f to %+.0f, half within %.0f | | |' % (min(H), max(H), statistics.median(abs(h) for h in H)))
        out += ['## ' + ', '.join(G), '', '| what | old | new | difference | from |', '|---|---|---|---|---|', *R, '']
    out += ['## Still assumed, or chosen', '',
        '- **The cushions\' heights** aren\'t in the files: `inbus.py` puts the seats of `seatbus.py` in, and that isn\'t here. Known is where the eye of somebody is who sits there (1.24 m over the floor under the seat, 1.265 m upstairs [`eye_low`, `eye_up`], the same as in `ride_r2.py`), and the game needs only that.',
        '- **The tip-up seats:** the plan has them folded against the wall. Who sits on one looks across the bus; that his eye is then 30 cm from the wall is chosen.',
        '- **How near the eye gets to things** is chosen: 25 cm to the outer wall as before, 15 to the sides and backs of seats, 12 to boards, cab and wheel boxes, 14 to what is overhead. `t_bus_r3.py` measures what comes of it.',
        '- **lion and flight have no box over the right front wheel** in `inbus.py` (only the left one is built). Here nobody can stand there; that is assumed.',
        '- **Eyes 165 cm over the floor** is the game\'s own number.',
        '- Not from the files and not needed: the rounding of the body\'s corners (a few millimetres), poles, straps and tables. One walks through poles.', '']
    open(os.path.join(HERE, 'TABLE_2.md'), 'w', encoding='utf-8').write('\n'.join(out)); print('TABLE_2.md: %d lines' % len(out))
if __name__ == '__main__': main()
