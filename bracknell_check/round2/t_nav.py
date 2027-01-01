"""python3 t_nav.py nav_r2 [calls] [arrows 500] [drives 105] [back 35] [hours 3]     attacks on the sat-nav, written for job 21 without looking at test_nav.py

calls   go_to in the middle of a search, a destination where the car stands or out of reach, getting out and into another car, a voice that fails, a second Play ...
arrows  the arrow for a roundabout against the way the road goes
drives  a wayward driver: misses turns, turns round and drives back along the way, gets out; pictures of 5 to 250 ms; 0.6 to 1.6 times the speed limit
hours   so many hours at the wheel without a stop, one destination after the other
"""
import gc, importlib, json, math, os, random, sys, time, types
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(HERE, '..', 'bench'); sys.path[:0] = [HERE, os.path.join(B, 'nav'), os.path.join(B, 'satnav')]
import ue_nav as UE, raw
NAME = sys.argv[1] if len(sys.argv) > 1 else 'nav_r2'; N = importlib.import_module(NAME); RT, VO = N.RT, N.VO
W = UE.World('/Game/Town.Town'); PL = raw.places(); RES = []; clock = time.perf_counter
SEGS = [None]; NET = [None]; PIECES = set(json.load(open(os.path.join(raw.SAT, 'sentences.json' if VO.__name__ == 'voice_r1' else 'sentences_r2.json')))['pieces'])
def cm(e, n): return (e - 488000) * 100, (168000 - n) * 100
def warm():
    """everything read once, so that the times below are those of driving"""
    N.go_to('warm', 487010.0, 168940.0); run(486000.0, 168000.0, 0, 0, 2); N.stop()
def segs():
    if SEGS[0] is None: SEGS[0] = raw.Segs([w for w in raw.ways('roads') if not raw.car_closed(w['tags'])])
    return SEGS[0]
def net():
    if NET[0] is None: NET[0] = raw.CarNet(raw.ways('roads'))
    return NET[0]
def put(name, ok, what): RES.append((name, ok)); print('%-58s %-5s %s' % (name, 'ok' if ok else 'FAULT', what)); sys.stdout.flush()
def fresh():
    """as after a new start of the editor"""
    N.stop(); N.forget(); N.speak = None; N.G['warned'] = False; UE.WARN.clear(); UE.FAIL.update(what=None, left=0); N.N1.S['bad'] = 0; UE.TIME[0] += 1000.0
def run(e, n, yaw, v, secs, dt=1 / 60, scr=None, until=None):
    """so many seconds in one place; returns the slowest picture in ms"""
    x, y = cm(e, n); scr = scr or UE.Screen('car1'); worst = 0.0
    for i in range(int(secs / dt)):
        UE.TIME[0] += dt; t = clock(); N.tick(W, scr, x, y, yaw, v, dt); worst = max(worst, clock() - t)
        if until and until(): break
    return worst * 1000
def words(): return [t[0] for t in UE.TEXTS]

# ------------------------------------------------------------------ calls
def calls():
    A, B_, C_ = PL[10], PL[60], PL[120]; e, n = 487010.0, 168940.0; said = []; hear = lambda p: said.append(list(p))
    N.go_to('warm', A['east'], A['north']); run(e, n, 0, 0, 3)          # loads everything once
    # the destination changes while a search runs, at every slice of it
    bad = 0; tried = 0
    for k in range(0, 40):
        fresh(); N.go_to(A['name'], A['east'], A['north']); run(e, n, 0, 0, (k + .5) / 60); N.go_to(B_['name'], B_['east'], B_['north']); run(e, n, 0, 0, 3.0); g = N.guiding(); r = N.G['route']; tried += 1
        if not g or g[0] != B_['name'] or r is None or math.dist(r['points'][-1], (B_['east'], B_['north'])) > 300: bad += 1
    put('destination changed during the search (%d times)' % tried, not bad, '%d wrong' % bad)
    bad = 0
    for k in range(0, 40):
        fresh(); N.go_to(A['name'], A['east'], A['north']); run(e, n, 0, 0, (k + .5) / 60); N.stop(); run(e, n, 0, 0, 2.0)
        if N.guiding() is not None or N.G['route'] is not None or 'Finding the way…' in words(): bad += 1
    put('stop() during the search (40 times)', not bad, '%d wrong' % bad)
    # where the car stands, on a plain road
    s = segs(); q = random.Random(3); bad = []; miss = 0
    for k in range(60):
        while True:
            w = q.choice(s.ws)
            if w['tags'].get('highway') in ('residential', 'tertiary') and not raw.car_private(w['tags']) and w['tags'].get('junction') is None: break
        L = raw.Line(w['points']); m = q.uniform(0, L.m); pe, pn, h = L.at(m); d = raw.way_dir(w['tags']); h = (h + 180) % 360 if d < 0 else h; ahead = q.choice((0.0, 0.0, 3.0, 8.0, -3.0, -8.0)); a = math.radians(h); fresh(); said.clear(); N.speak = hear
        N.go_to('here', pe + ahead * math.sin(a), pn + ahead * math.cos(a)); run(pe, pn, h - 90, 0.0, 20); flat = [p for l in said for p in l]
        if ahead == 0.0 and VO.ARRIVED not in flat: miss += 1
        if N.guiding() is not None and abs(ahead) < 1.0: bad.append((round(pe), round(pn), N.guiding()))
        if UE.WARN: bad.append(UE.WARN[-1])
    put('destination where the car stands (60 places)', not bad and not miss, '%d still guide or warn %s; %d of those at 0 m never say "you have arrived"' % (len(bad), bad[:1], miss))
    # out of reach
    fresh(); N.speak = hear; said.clear(); N.go_to('Reading', 471500.0, 173300.0); calls0 = dict(UE.CALLS); w = run(e, n, 0, 0, 60); g = N.guiding(); put('destination out of reach', 'Finding the way…' not in words() and len(UE.WARN) == 1, 'after a minute: guiding() %s, screen %s, warnings %d, slowest picture %.2f ms' % (g, words(), len(UE.WARN), w))
    # numbers that are none, and None
    for nm, a in (('not a number', (float('nan'), 168000.0)), ('infinite', (float('inf'), 168000.0)), ('no place at all', (None, None))):
        fresh(); ok = True; what = ''
        try: N.go_to(nm, *a); run(e, n, 0, 0, 2); what = 'guiding() %s, warnings %s' % (N.guiding(), UE.WARN)
        except Exception as x: ok = False; what = 'go_to raises %r' % x
        put('destination: ' + nm, ok and N.guiding() is None and N.N1.S['bad'] == 0, what)
    # the voice
    def broken(p): raise RuntimeError('no sound')
    fresh(); N.speak = broken; N.go_to(B_['name'], B_['east'], B_['north']); run(e, n, 0, 0, 5); put('the voice raises: guides on without it', N.guiding() is not None and len(UE.WARN) <= 1, 'guiding() %s, warnings %s' % (N.guiding(), UE.WARN[:2]))
    fresh(); N.speak = lambda p: N.stop(); N.go_to(B_['name'], B_['east'], B_['north']); ok = True
    try: run(e, n, 0, 0, 5)
    except Exception as x: ok = False
    put('stop() called from inside speak', ok and N.guiding() is None and not UE.WARN, 'warnings %s' % UE.WARN)
    fresh(); once = [0]
    def again(p):
        if not once[0]: once[0] = 1; N.go_to(C_['name'], C_['east'], C_['north'])
    N.speak = again; N.go_to(B_['name'], B_['east'], B_['north']); run(e, n, 0, 0, 5); g = N.guiding(); put('go_to called from inside speak', bool(g) and g[0] == C_['name'] and g[1] is not None and not UE.WARN, '%s, warnings %s' % (g, UE.WARN))
    # the drawing fails
    for what in ('draw_line', 'draw_text', 'begin', 'clipped_text_size', 'get_path_name', 'set_texture'):
        fresh(); N.go_to(B_['name'], B_['east'], B_['north']); run(e, n, 0, 0, 2); UE.FAIL.update(what=what, left=3); err = ''
        try: run(e, n, 0, 0, 3)
        except Exception as x: err = repr(x)
        UE.FAIL.update(what=None); warned = len(UE.WARN); run(e, n, 0, 0, 1); put('Unreal fails for 3 s in %s' % what, not err and warned <= 4, '%s warnings %d %s' % (err, warned, UE.WARN[:1]))
    # files
    for nm, make in (('missing', None), ('cut short', lambda b: b[:len(b) // 2]), ('empty', lambda b: b'')):
        fresh(); keep = N.ROUTE_FILE; loaded = N.G.get('loaded'); nav = RT._nav; tmp = '/tmp/t_nav_route.bin'
        if make: open(tmp, 'wb').write(make(open(keep, 'rb').read()))
        elif os.path.exists(tmp): os.remove(tmp)
        N.ROUTE_FILE = tmp; N.G['loaded'] = False; err = ''
        try: N.go_to(B_['name'], B_['east'], B_['north']); run(e, n, 0, 0, 5)
        except Exception as x: err = 'raises %s' % type(x).__name__
        put('route.bin %s' % nm, not err and len(UE.WARN) == 1 and N.guiding() is None and words()[:1] == ['Some Street'], '%s warnings %d, guiding() %s, screen %s' % (err, len(UE.WARN), N.guiding(), words()))
        N.ROUTE_FILE = keep; N.G['loaded'] = loaded; RT._nav = nav
    # out of the car, into another one 2 km away
    fresh(); said.clear(); N.speak = hear; N.go_to(B_['name'], B_['east'], B_['north']); run(e, n, 0, 0, 3); UE.TIME[0] += 60; P2 = PL[33]; run(P2['east'], P2['north'], 90, 0, 6, scr=UE.Screen('car2')); g, r = N.guiding(), N.G['route']; p = r['points'][0] if r else (0, 0)
    put('into another car 2 km away', bool(g) and bool(r) and math.dist(p, (P2['east'], P2['north'])) < 600, 'the way now starts %.0f m from the new car' % math.dist(p, (P2['east'], P2['north'])))
    # Play is stopped and started again: the same name of the world, the time begins anew
    fresh(); N.go_to(B_['name'], B_['east'], B_['north']); s1 = UE.Screen('car1'); run(e, n, 0, 0, 3, scr=s1); UE.TIME[0] = 0.0; s2 = UE.Screen('car1'); run(e, n, 0, 0, 3, scr=s2)
    put('a second Play: the old destination is forgotten', N.guiding() is None, 'guiding() %s' % (N.guiding(),)); put('a second Play: the new screen gets its paint', s2.mids > 0, '%d paints made for the new screen (nav_r1 has the same)' % s2.mids)
    # without a destination it is nav_r1
    fresh(); N.forget(); diff = 0; q = random.Random(8)
    for k in range(200):
        pe, pn, yaw, v = q.uniform(484000, 490000), q.uniform(165500, 170500), q.uniform(-180, 180), q.uniform(-5, 30); x, y = cm(pe, pn); N.N1.S['t'] = 0.0; N.tick(W, UE.Screen('car1'), x, y, yaw, v, .001); a = (list(UE.TEXTS), list(UE.LINES)); N.N1.draw(W, x, y, yaw, v); diff += a != (list(UE.TEXTS), list(UE.LINES))
    put('no destination: nav_r1 line by line (200 places)', not diff, '%d differ' % diff)

# ------------------------------------------------------------------ drives
class Driver:
    """keeps 1.6 m left of a line of points, at `pace` times the posted limit, slower round corners"""
    def __init__(s, q, pace): s.q, s.pace, s.v, s.L, s.a, s.r, s.spin = q, pace, 0.0, None, 0.0, None, 0.0
    def on(s, pts, a=0.0): s.L = raw.Line(pts); s.a = a
    def limit(s): return (s.lim or 30.0) * .44704
    def move(s, dt):
        if s.spin > 0.0: s.spin -= dt; s.v = 0.0; return
        e, n, h = s.L.at(s.a); e2, n2, h2 = s.L.at(s.a + max(6.0, s.v * 2.0)); bend = abs(raw.turned(h, h2)); want = min(s.pace * s.limit(), 6.0 if bend > 60 else 10.0 if bend > 30 else 99.0)
        s.v = min(want, s.v + 3.0 * dt) if s.v < want else max(want, s.v - 5.0 * dt); s.a += max(s.v, .5) * dt
    def pos(s): e, n, h = s.L.at(s.a); a = math.radians(h - 90); return e + 1.6 * math.sin(a), n + 1.6 * math.cos(a), h
def wander(q, e, n, h, metres):
    """a random legal drive along the raw roads from the nearest junction ahead"""
    O = net().out; best = None
    for p, arms in O.items():
        d = math.dist(p, (e, n))
        if d < 160 and abs(raw.turned(h, raw.bearing((e, n), p))) < 60 and (best is None or d < best[0]): best = (d, p)
    if best is None: return None
    pts, p, m, came = [(e, n)], best[1], best[0], None
    while m < metres:
        arms = [a for a in O.get(p, ()) if a[0] != came and not raw.car_private(net().ws[a[2]]['tags'])] or O.get(p, ())
        if not arms: break
        a = q.choice(arms); pts += a[3]; m += a[1]; came, p = p, a[0]
    return pts if m > 250 else None
def inside(p, s): return any(s[i:i + len(p)] == p for i in range(len(s) - len(p) + 1))
def drives(count, back=False, seed=5, only=None):
    q = random.Random(seed); t0 = clock(); S = segs(); net(); gc.collect(); gc.freeze(); tot = dict(odd=0, arrived=0, unsaid=0, soon=0, late=0, turns=0, overlap=0, text=0, drops=0, said=0, twice=0, after=0, warn=0, hopeless=0); step_ms, idle_ms, draw_ms = [], [], []; ex = {}; notes = []
    dts = [('5', lambda: .005), ('17', lambda: 1 / 60), ('33', lambda: 1 / 30), ('100', lambda: .1), ('250', lambda: .25), ('5-250', lambda: q.uniform(.005, .25)), ('60 a second with long ones', lambda: .25 if q.random() < .03 else 1 / 60)]; by = {}; backs = []
    for k in (range(count) if only is None else (only,)):
        q.seed(seed * 1000 + k); dn, dt_ = dts[k % len(dts)]; pace = q.choice((.6, .8, 1.0, 1.0, 1.2, 1.6)); fresh(); said = []; now = [0.0]; N.speak = lambda p: said.append((now[0], list(p), id(N.G['route'])))
        while True:
            a, b = q.sample(PL, 2)
            if math.dist((a['east'], a['north']), (b['east'], b['north'])) < 900: continue
            m, way, e, n, h = S.nearest(a['east'], a['north'])
            r0 = RT.find(e, n, h, b['east'], b['north'])
            if r0 and r0['metres'] > 900: break
        D = Driver(q, pace); D.lim = 30; D.on(r0['points']); N.go_to(b['name'], b['east'], b['north']); cur = None; mode = 'way'; plan = q.uniform(.15, .7) if q.random() < .5 or back else None; ends = 0.0; lastlim = 0; passed = {}; off_m = 0.0; arrived = False; turned_at = None; last_search = 0; pts_r = None; scr = UE.Screen('car%d' % (k % 3)); back_from = None; bearing_now = h
        while now[0] < 2400:
            dt = dt_(); now[0] += dt; UE.TIME[0] += dt; r = N.G['route']
            if r is not None and r is not cur:          # a new way: the driver takes it from where he is
                e, n, h = D.pos(); L = raw.Line(r['points']); a, d = L.near(e, n, 0.0, 120.0); same = abs(raw.turned(h, L.at(a)[2])) < 90
                if mode != 'back' or back_from is not None and now[0] > back_from + 1.0:
                    D.L, D.a = L, a; mode = 'way'; cur = r; passed = {}; since = now[0]
                    if not same: D.spin = 3.0
                    if back_from is not None: backs.append(now[0] - back_from); back_from = None
            old = D.a
            if now[0] > lastlim: lastlim = now[0] + 1.0; e, n, h = D.pos(); D.lim = VO.limit_at(e, n, h)
            D.move(dt); e, n, h = D.pos(); x, y = cm(e, n)
            if mode == 'way' and r is not None and cur is r:
                for i, t in enumerate(r['turns']):
                    if t['kind'] != 'arrive' and old < t['at'] <= D.a and i not in passed:
                        passed[i] = 1; tot['turns'] += 1; mine = [l for l in r['_voice']['log'] if i in l[3]]          # (time, metres, kind, which turns, pieces)
                        if not mine: tot['unsaid' if now[0] - since > 10.0 else 'soon'] += 1; ex.setdefault('unsaid' if now[0] - since > 10.0 else 'not said, but within 10 s of a new way', []).append((k, dn, pace, round(e), round(n), t['kind'], t['road'], '%.0f m, %.1f s after the way began' % (t['at'], now[0] - since)))
                        elif now[0] - mine[0][0] < 4.0 and now[0] - since > 8.0: tot['late'] += 1; ex.setdefault('late', []).append((k, dn, pace, round(e), round(n), t['kind'], t['road'], 'said %.1f s before' % (now[0] - mine[0][0])))
                if plan is not None and D.a > plan * D.L.m and D.L.m - D.a > 400:
                    plan = None
                    if back or q.random() < .3: P = D.L.p; i = max(j for j in range(len(P)) if D.L.d[j] <= D.a); D.L = raw.Line([(e, n)] + P[:i + 1][::-1]); D.a = 0.0; mode = 'back'; back_from = now[0]; D.spin = 3.0
                    else:
                        g = wander(q, e, n, h, 900.0)
                        if g: D.on(g); mode = 'lost'
            if mode == 'lost' and D.a >= D.L.m and r is not None and cur is r: D.L = raw.Line(r['points']); D.a = D.L.near(e, n)[0]; mode = 'way'; plan = None          # the detour is over and there was no new way: he was back on the old one
            if mode == 'back' and D.a >= D.L.m - 5: tot['hopeless'] += 1; ex.setdefault('hopeless', []).append((k, dn, 'drove %.0f m back along the way: no new way' % D.L.m)); break
            t = clock(); w0 = N.N1.S['t'] - dt <= 0.0; busy = N.G['search'] is not None or N.G.get('ask') or N.G['prep'] is not None; N.tick(W, scr, x, y, h - 90.0, D.v, dt); ms = (clock() - t) * 1000; (draw_ms if w0 else step_ms if busy else idle_ms).append(ms)
            if w0 and UE.cross_texts(): tot['text'] += 1; ex.setdefault('text', []).append((k, UE.cross_texts()[:1]))
            if N.guiding() is None: arrived = True; break
            if D.a >= D.L.m and mode == 'way' and cur is r: off_m += dt
            if off_m > 30: break
        tot['arrived'] += arrived; tot['said'] += len(said); by.setdefault(dn, [0, 0]); by[dn][0] += 1; by[dn][1] += arrived
        if not arrived and mode != 'back': ex.setdefault('not arrived', []).append((k, dn, pace, mode, N.guiding(), 'at %d %d' % (e, n)))
        for s in said: tot['odd'] += any(p not in PIECES for p in s[1])
        for u, w in zip(said, said[1:]):
            if w[0] < u[0] + VO.seconds_to_play(u[1]) - 1e-6: tot['overlap'] += 1
            if w[1] == u[1] and w[0] - u[0] < 12 and w[2] != u[2]: tot['twice'] += 1; ex.setdefault('twice', []).append((k, dn, w[1]))          # on the same way it is the next turn with the same words
        if UE.WARN: tot['warn'] += 1; ex.setdefault('warn', []).append((k, UE.WARN[:1]))
    p = lambda l, f: sorted(l)[min(len(l) - 1, int(len(l) * f))] if l else 0
    print('\n%s: %d %s, %.0f s of computing' % (NAME, count, 'drives that turn back on the way' if back else 'wayward drives', clock() - t0)); print('  arrived %d of %d  (by length of picture: %s)' % (tot['arrived'], count, ', '.join('%s ms %d of %d' % (k_, v[1], v[0]) for k_, v in by.items())))
    print('  %(turns)d turns passed: never said %(unsaid)d (and %(soon)d within 10 s of a new way), said under 4 s before %(late)d; %(said)d sentences, with a piece nobody recorded %(odd)d, overlapping %(overlap)d, twice within 12 s %(twice)d; drawings with bad text %(text)d; drives with a warning %(warn)d; never a new way when driving back %(hopeless)d' % tot)
    if backs: print('  driving back along the way: a new way after %.0f s on average, %.0f s at worst (%d times)' % (sum(backs) / len(backs), max(backs), len(backs)))
    for nm, l in (('pictures with a slice of search', step_ms), ('pictures with nothing to do', idle_ms), ('drawings', draw_ms)): print('  %-32s %8d: average %.4f ms, 99 in 100 %.3f, worst %.2f, over 2 ms %d' % (nm, len(l), sum(l) / max(1, len(l)), p(l, .99), max(l or [0]), sum(m > 2 for m in l)))
    for kk, l in ex.items(): print('  %s (%d):' % (kk, len(l))); [print('     ', z) for z in l[:6]]
    put('drives%s' % (' that turn back' if back else ''), tot['arrived'] == count and not (tot['unsaid'] or tot['overlap'] or tot['text'] or tot['warn'] or tot['odd']), 'see above')

# ------------------------------------------------------------------ arrows
def arrows(count):
    """where does the arrow for a roundabout point, and where does the road go?  The road: the line 60 to 20 m before it against the line 20 to 60 m after it, from the points alone"""
    q = random.Random(4); R = [w for w in raw.ways('roads') if w['tags'].get('junction') in ('roundabout', 'circular')]; ring = {tuple(p) for w in R for p in w['points']}; off = []; side = 0; ex = []
    for k in range(count):
        a, b = q.sample(PL, 2); r = RT.find(a['east'], a['north'], q.uniform(0, 360), b['east'], b['north'])
        if not r: continue
        if hasattr(N, '_round_turns'): N._round_turns(r)
        L = raw.Line(r['points']); on = [(round(x, 2), round(y, 2)) in ring for x, y in r['points']]
        for t in r['turns']:
            if t['kind'] != 'roundabout' or t['at'] < 60 or not t['exit']: continue
            i = min(range(len(on)), key=lambda i: abs(r['_dist'][i] - t['at'])); j = i
            while j + 1 < len(on) and on[j + 1]: j += 1
            out = r['_dist'][j]
            if not on[i] or out + 60 > L.m or any(on[k_] for k_ in range(len(on)) if t['at'] - 60 < r['_dist'][k_] < t['at'] - .5 or out + .5 < r['_dist'][k_] < out + 60): continue          # another roundabout close by
            A, B, C_, D = (L.at(m)[:2] for m in (t['at'] - 60, t['at'] - 20, out + 20, out + 60)); true = raw.turned(raw.bearing(A, B), raw.bearing(C_, D)); straight = lambda m1, m2: abs(raw.turned(L.at(m1)[2], L.at(m2)[2])) < 25
            if not (straight(t['at'] - 60, t['at'] - 20) and straight(out + 20, out + 60)): continue          # the road itself bends there: no one direction to compare with
            UE.LINES.clear(); N._icon(UE.Canvas(), UE.Vector2D, UE.LinearColor, t, 100.0, 100.0); x1, y1, x2, y2, _ = UE.LINES[13]; shown = math.degrees(math.atan2(x2 - x1, y1 - y2)); d = abs(raw.turned(shown, true)); off.append(d); other = abs(true) > 45 and abs(shown) > 20 and (true > 0) != (shown > 0) and abs(true) < 150; side += other
            if d > 60: ex.append((round(d), 'shown %d' % shown, 'road %d' % true, 'exit %d' % t['exit'], [round(v) for v in A], t['road']))
    off.sort(); print('\n%s: %d roundabouts; arrow off by %.0f degrees in the middle, %.0f in 9 of 10; over 60 off: %d; points to the other side: %d' % (NAME, len(off), off[len(off) // 2], off[len(off) * 9 // 10], sum(o > 60 for o in off), side)); [print('  ', e) for e in sorted({str(e) for e in ex})[:6]]
    put('the arrow at a roundabout points where the road goes', side < len(off) / 100, '%d of %d point to the other side' % (side, len(off)))

# ------------------------------------------------------------------ three hours
def hours(h):
    """one destination after the other without a stop: does anything grow, does anything get slower?"""
    import resource
    rss = lambda: resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0; objs = []
    q = random.Random(17); fresh(); now = 0.0; dt = 1 / 60; scr = UE.Screen('car1'); said = [0]; talk = []; N.speak = lambda p: (said.__setitem__(0, said[0] + 1), talk.append(VO.seconds_to_play(p))); D = Driver(q, 1.0); D.lim = 30; dest = 0; lastlim = 0.0; per = []; part = []; stuck = 0; e, n = 487010.0, 168940.0; h0 = 0.0; mem = []; cur = None; begun = 0.0; mark = 0.0; ways_ = 0
    while now < h * 3600:
        if N.guiding() is None:
            b = q.choice(PL)
            if math.dist((e, n), (b['east'], b['north'])) < 500: continue
            N.go_to(b['name'], b['east'], b['north']); dest += 1; begun = now; cur = None
        r = N.G['route']
        if r is not None and r is not cur: L = raw.Line(r['points']); a, d = L.near(e, n, 0.0, 120.0); D.L, D.a, cur = L, a, r; ways_ += 1
        if cur is not None:
            if now > lastlim: lastlim = now + 1.0; D.lim = VO.limit_at(e, n, h0)
            D.move(dt); e, n, h0 = D.pos()
        x, y = cm(e, n); now += dt; UE.TIME[0] += dt; t = clock(); N.tick(W, scr, x, y, h0 - 90, D.v, dt); part.append(clock() - t)
        if now - begun > 2400: stuck += 1; N.stop()
        if now >= mark: mark += 1800.0; gc.collect(); mem.append(rss()); objs.append(len(gc.get_objects())); per.append(sum(part) / len(part) * 1e6); part = []
    print('\n%s: %.1f hours without a stop: %d destinations, %d ways, %d stuck, %d sentences, %d warnings' % (NAME, h, dest, ways_, stuck, said[0], len(UE.WARN))); print('  every half hour: memory of the process MB %s; Python objects %s; average picture in us %s' % (' '.join('%.0f' % m for m in mem[1:]), ' '.join('%d' % o for o in objs[1:]), ' '.join('%.0f' % p for p in per[1:])))
    put('%g hours at the wheel' % h, not stuck and not UE.WARN and mem[-1] < mem[1] + 5.0 and objs[-1] < objs[1] * 1.05, 'memory %.0f -> %.0f MB, objects %d -> %d' % (mem[1], mem[-1], objs[1], objs[-1]))

if __name__ == '__main__':
    a = sys.argv[2:] or ['calls', 'arrows', '500', 'drives', '105', 'back', '35', 'hours', '3']; i = 0; warm()
    while i < len(a):
        num = float(a[i + 1]) if i + 1 < len(a) and a[i + 1].replace('.', '').isdigit() else None
        {'calls': lambda: calls(), 'arrows': lambda: arrows(int(num or 500)), 'drives': lambda: drives(int(num or 105)), 'back': lambda: drives(int(num or 35), True), 'hours': lambda: hours(num or 3.0)}[a[i]](); i += 1 if num is None else 2
    print('\n%s: %d of %d attacks held' % (NAME, sum(o for _, o in RES), len(RES)))
