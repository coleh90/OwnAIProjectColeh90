"""The screen in the dashboard that guides, third version: nav_r2 with the faults mended that job 21 found (round2/CHECK.md).   Claude, 29 December 2026, for Project Bracknell
Takes nav_r1's place without a change in drive_r1:  drive_r1.NAV = nav_r3.   From outside: warm(), go_to(name, east, north, place), stop(), guiding(), nav_r3.speak = f to hear f(pieces).
East and north are where the car shall stop; place, if given, is where the thing itself lies (east, north): then the last sentence says on which side.  choose_r1.py knows both.
Needs beside it (or in ../satnav): nav_r1.py + satnav.bin, route_r1.py + route.bin, voice_r1.py, voice_r2.py, roads.json.gz.
Changed since nav_r2, each for a fault that was seen:
  he drives back along the way: a new way after 40 m (nav_r2 never noticed, he stayed within 25 m of the line)
  the arrow at a roundabout points where the road really goes, not where the number of the exit made it guess; it stays until he has left the roundabout
  "Turn round" is on the screen as long as he faces the wrong way (it was only said)
  no way there, no route.bin, a place that is no place, a voice that fails: one warning and no exception; the screen says "No way there by car" for 6 s, then it is nav_r1's again
  a place that no road leads to isn't searched for again and again; a car that stands in a field doesn't search every 2 s
  a second Play begins without the last one's destination, and its screen is painted again
  5 and 15 mph are shown as 5 and 15; "you have arrived" is always said; the voice is prepared in slices (voice_r2)"""
import bisect, math, os, sys, time
import unreal
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (HERE, os.path.join(HERE, '..', 'satnav')):
    if os.path.exists(os.path.join(_p, 'route_r1.py')): sys.path.append(_p); break
import nav_r1 as N1
import route_r1 as RT, voice_r2 as VO
ROUTE_FILE = os.path.join(HERE, 'route.bin'); W, H = N1.W, N1.H; MY = H * .68
OFF_M, OFF_S, RETRY, BACK_M, AGAIN_M, NONE_S, HERE_M = 25.0, 2.0, 3.0, 40.0, 50.0, 6.0, 15.0          # off the way so far for so long: a new way; so far back along it: too; a new search only so far from the last one
LINE = ((.20, .62, 1.0), 11.0); PANEL = (.022, .027, .036); WHITE = (.80, .84, .90); GREY = (.55, .60, .68); TOP_H, BOT_H = 64.0, 46.0
speak = None
G = dict(dest=None, place=None, route=None, search=None, prep=None, ask=False, off=0.0, wait=0.0, clock=0.0, seen=0.0, busy=0.0, warned=False, loaded=False, top=None, along=0.0, most=0.0, begun=None, none=0.0, there=0.0, game=0.0, round=-99.0, arrived=False, n_new=0)
RING = {}          # points of all roundabouts (in cm) -> the middle of theirs, in metres

def ce(x, y): return x / 100.0 + 488000.0, 168000.0 - y / 100.0          # game cm -> east, north
def compass(yaw): return (yaw + 90.0) % 360.0
def _warn(e):
    if not G['warned']: G['warned'] = True; unreal.log_warning('nav_r3: %r' % (e,))

def warm():
    """reads route.bin and the speed limits, about 0.15 s once; best called while the game still loads.  False if it can't be read"""
    if G['loaded']: return True
    try: RT.load(ROUTE_FILE); VO._load(); _rings(); G['loaded'] = True
    except Exception as e: _warn(e)
    return G['loaded']
def go_to(name, east, north, place=None):
    """starts guiding; False if it can't"""
    stop()
    try: d = (name, float(east), float(north)); pl = place and (float(place[0]), float(place[1])); ok = all(math.isfinite(q) for q in d[1:] + (pl or ()))
    except (TypeError, ValueError, IndexError): ok = False
    if not ok: _warn('no place: %r' % ((name, east, north, place),)); return False
    if not warm(): return False
    G.update(dest=d, place=pl, ask=True, none=0.0, arrived=False); return True
def _side(r):
    """on which side of the car the place lies when it has arrived: 'left', 'right', or None if it lies ahead, behind or right here"""
    if not G['place'] or len(r['points']) < 2: return None
    end = r['points'][-1]; a = RT._point_at(r['points'], r['_dist'], max(0.0, r['metres'] - 12.0)); way = math.dist(end, G['place'])
    if way < 3.0 or math.dist(a, end) < .5: return None
    t = RT.turn_angle(RT.bearing(end[0] - a[0], end[1] - a[1]), RT.bearing(G['place'][0] - end[0], G['place'][1] - end[1])); return None if abs(t) < 25.0 or abs(t) > 155.0 else 'right' if t > 0.0 else 'left'
def stop(): G.update(dest=None, route=None, search=None, prep=None, ask=False, top=None, off=0.0, wait=0.0, along=0.0, most=0.0, begun=None, there=0.0)
def guiding():
    """(name, metres left, minutes left) or None"""
    d, r = G['dest'], G['route']
    if d is None: return None
    if r is None: return (d[0], None, None)
    left = max(0.0, r['metres'] - G['along']); return (d[0], left, r['seconds'] * left / max(r['metres'], 1.0) / 60.0)
def forget(): N1.forget(); stop(); G.update(clock=0.0, seen=0.0, busy=0.0, none=0.0, round=-99.0, warned=False)

# ------------------------------------------------------------------ roundabouts
def _rings():
    """which points of the road net lie on a roundabout, and where its middle is"""
    nav = RT._nav; RING.clear(); up = {}; seg = []
    def root(a):
        while up[a] != a: up[a] = up[up[a]]; a = up[a]
        return a
    for e in range(len(nav.e_a)):
        if not nav.e_flags[e] & RT.F_RING: continue
        p0 = nav.e_p0[e]; pts = [(nav.px[i], nav.py[i]) for i in range(p0, p0 + nav.e_n[e])]
        for a in pts: up.setdefault(a, a)
        for a, b in zip(pts, pts[1:]): up[root(a)] = root(b); seg.append((a, b))
    mid = {}
    for a, b in seg: m = mid.setdefault(root(a), [0.0, 0.0, 0.0]); l = math.dist(a, b); m[0] += (a[0] + b[0]) / 2 * l; m[1] += (a[1] + b[1]) / 2 * l; m[2] += l
    for a in up: m = mid[root(a)]; RING[a] = (m[0] / m[2] / 100.0, m[1] / m[2] / 100.0)
def _round_turns(r):
    """for each roundabout of the way: 'leave' = metres at which he leaves it, 'angle' = the way out seen from the way in, right is positive"""
    pts, dist = r['points'], r['_dist']; r['_ring'] = []
    for t in r['turns']:
        if t['kind'] != 'roundabout': continue
        i = bisect.bisect_left(dist, t['at'] - .02); k = lambda j: (round(pts[j][0] * 100), round(pts[j][1] * 100))
        if k(min(i, len(pts) - 1)) not in RING: i += 1          # he starts on it
        if i >= len(pts) or k(i) not in RING: continue
        c = RING[k(i)]; j = i; swept = 0.0; b = RT.bearing(pts[i][0] - c[0], pts[i][1] - c[1])
        while j + 1 < len(pts) and RING.get(k(j + 1)) == c: j += 1; n = RT.bearing(pts[j][0] - c[0], pts[j][1] - c[1]); swept += RT.turn_angle(b, n); b = n
        t['leave'] = dist[j]; r['_ring'].append(t); at = lambda m: RT._point_at(pts, dist, max(0.0, min(dist[-1], m))); a, z = at(dist[i] - 40.0), at(dist[j] + 40.0); to = lambda p, q: RT.bearing(q[0] - p[0], q[1] - p[1])
        way = RT.turn_angle(to(a, c), to(c, z)); a2, z2 = at(dist[i] - 60.0), at(dist[j] + 60.0)          # seen over the middle, and by the way the two roads run: the arrow lies between the two
        if math.dist(a2, pts[i]) > 20.0 and math.dist(z2, pts[j]) > 20.0: way += RT.turn_angle(way, RT.turn_angle(to(a2, pts[i]), to(pts[j], z2))) / 2.0
        way = RT.turn_angle(0.0, way)
        t['angle'] = math.copysign(way, swept - 180.0) if abs(way) > 130.0 else way          # nearly straight back: how far he goes round tells the first arm on the left from the last one on the right

# ------------------------------------------------------------------ every picture
def _step(x, y, yaw):
    """at most one slice (under 1 ms) of work for the way a picture"""
    if G['search'] is None and G['ask']:
        e, n = ce(x, y); d = G['dest']; G['ask'] = False
        if G['route'] is None and math.dist((e, n), d[1:]) < HERE_M: stop(); G['arrived'] = True; _say([VO.ARRIVED]); return          # he stands there already; on a one-way street the way would lead once round the town
        G['search'] = RT.find_steps(e, n, compass(yaw), d[1], d[2]); G['begun'] = (e, n)
    if G['search'] is not None:
        try: next(G['search'])
        except StopIteration as done:
            G['search'] = None; r = done.value
            if r is not None: G['prep'] = [r, VO.prepare_steps(r)]
            else:
                _warn('no way to %s' % G['dest'][0])
                if G['route'] is None and RT._snap(RT._nav, G['dest'][1], G['dest'][2], RT.DST_OK) is None: stop(); G['none'] = NONE_S          # no road leads there: no use asking again
                else: G['wait'] = RETRY
    elif G['prep'] is not None:          # the voice's timing and the roundabouts, sliced too
        r, steps = G['prep']
        try: next(steps)
        except StopIteration as done:
            r['_voice'] = done.value; r['side'] = _side(r); _round_turns(r); G.update(prep=None, route=r, off=0.0, along=0.0, most=0.0, top=None, there=0.0); G['n_new'] += 1

def _new_game(w):
    """a second Play has the same name as the first one; only its time begins anew (as in drive_r1._same_game)"""
    t = unreal.GameplayStatics.get_time_seconds(w)
    if t < G['game'] - .5 or N1.S['w'] not in (None, w.get_path_name()): forget()
    G['game'] = t

def tick(w, comp, x, y, yaw, v, dt):
    """comp: the screen; None while nobody sees it (from outside the car): then it only guides"""
    if N1.S['bad'] > 2: return
    G['clock'] += dt
    if G['dest'] is not None:
        try:
            if G['wait'] > 0.0:
                G['wait'] -= dt
                if G['wait'] <= 0.0: G['ask'] = True
            if G['search'] is not None or G['prep'] is not None or G['ask']: _step(x, y, yaw)
        except Exception as e: _warn(e); stop()
    elif G['none'] > 0.0: G['none'] -= dt
    N1.S['t'] -= dt
    if N1.S['t'] > 0.0: return
    N1.S['t'] = N1.EVERY
    if comp is None:
        try: _new_game(w); G['dest'] is not None and _guide(x, y, yaw, v)
        except Exception as e: _warn(e); stop()
        return
    try:
        _new_game(w); n = w.get_path_name()
        if N1.S['w'] != n: N1.S.update(w=n, rt=unreal.RenderingLibrary.create_render_target2d(w, W, H, unreal.TextureRenderTargetFormat.RTF_RGBA8), mid={}, t=N1.EVERY)
        k = comp.get_path_name()
        if k not in N1.S['mid']:
            m = comp.create_dynamic_material_instance(0, unreal.load_object(None, N1.PAINT + '.' + N1.PAINT.rsplit('/', 1)[1])); m.set_texture_parameter_value('Screen', N1.S['rt']); N1.S['mid'][k] = m
    except Exception as e: N1.S['bad'] += 1; unreal.log_warning('nav_r1: %r' % e); return
    try:
        if G['dest'] is not None: _guide(x, y, yaw, v)
        if G['dest'] is None and G['none'] <= 0.0: N1.draw(w, x, y, yaw, v)
        else: _draw(w, x, y, yaw, v)
        N1.S['n'] += 1
    except Exception as e:
        _warn(e); stop(); G['none'] = 0.0
        try: N1.draw(w, x, y, yaw, v)
        except Exception as e2: N1.S['bad'] += 1; unreal.log_warning('nav_r1: %r' % e2)

def _say(p):
    G['busy'] = G['clock'] + VO.seconds_to_play(p)
    if callable(speak):
        try: speak(p)
        except Exception as e: _warn(e)          # without a voice it still guides
def _guide(x, y, yaw, v):
    """three times a second: where on the way, off it?, arrived?, anything to say?"""
    since = min(1.0, G['clock'] - G['seen']); G['seen'] = G['clock']; r = G['route']
    if r is None: return
    e, n = ce(x, y); along, away, turn = RT.where(r, e, n); G['along'] = along; free = G['clock'] >= G['busy']; left = r['metres'] - along
    if G['there'] > 0.0 or (away <= OFF_M and left < 5.0):          # he is there: the last word may still have to wait for the one before
        G['there'] += since; said = r['_voice']['arrived']
        if free and not said: r['_voice']['arrived'] = True; _say(VO.arrived(r))
        if said or free or G['there'] > 8.0: stop(); G['arrived'] = True
        return
    if away <= OFF_M:
        a, b = RT._point_at(r['points'], r['_dist'], along), RT._point_at(r['points'], r['_dist'], min(r['metres'], along + 8.0)); wrong = math.dist(a, b) > 1.0 and abs(RT.turn_angle(compass(yaw), RT.bearing(b[0] - a[0], b[1] - a[1]))) > 120.0
        turn = dict(kind='turn round', at=along, exit=None, road='') if wrong else next((t for t in r['_ring'] if t['at'] <= along < t['leave']), turn)          # on the roundabout its arrow stays until the way out
        G['off'] = 0.0; G['most'] = max(G['most'], along); lost = G['most'] - along > BACK_M; said = r['_voice']; g = said['groups'][said['next']] if said['next'] < len(said['groups']) else ()
        if g and r['turns'][g[0]]['kind'] == 'turn round' and r['turns'][g[0]]['at'] <= 0.0:
            if not wrong:          # he has turned already: only what comes after it
                if len(g) > 1: said['groups'][said['next']] = g[1:]
                else: said['next'] += 1
            elif free and G['clock'] - G['round'] < 20.0: free = False          # one that goes on the wrong way isn't told so every four seconds
            elif free: G['round'] = G['clock']
    else: G['off'] += since; lost = G['off'] >= OFF_S
    G['top'] = turn
    if lost and G['search'] is None and G['prep'] is None and not G['ask'] and G['wait'] <= 0.0 and (G['begun'] is None or math.dist(G['begun'], (e, n)) > AGAIN_M): G['ask'] = True
    if free and away <= OFF_M:
        p = VO.say(r, along, abs(v) * 2.236936, G['clock'])
        if p: _say(p)

def far(m):
    yd = m / .9144
    if yd < 440: return '%d yards' % (max(10, round(yd / 10) * 10) if yd < 200 else round(yd / 50) * 50)
    mi = m / 1609.344; return ('%.1f miles' % mi) if mi < 10 else ('%d miles' % round(mi))

def _icon(cv, V, C, t, cx, cy):
    """the arrow for the next turn, in a box of about 44 points"""
    col = C(*WHITE, 1.0); L = lambda a, b, wd=5.0: cv.draw_line(V(*a), V(*b), wd, col)
    k = t['kind'] if t else 'straight on'
    if k == 'arrive':
        L((cx - 2, cy + 20), (cx - 2, cy - 20), 4.0); L((cx - 2, cy - 18), (cx + 16, cy - 11), 12.0); return
    if k == 'roundabout':
        for i in range(12): a, b = math.radians(i * 30), math.radians(i * 30 + 30); L((cx + 9 * math.cos(a), cy + 4 + 9 * math.sin(a)), (cx + 9 * math.cos(b), cy + 4 + 9 * math.sin(b)), 3.0)
        L((cx, cy + 22), (cx, cy + 13)); a = math.radians(max(-140.0, min(140.0, t.get('angle', 0.0)))); ex, ey = cx + 9 * math.sin(a), cy + 4 - 9 * math.cos(a); tx, ty = cx + 20 * math.sin(a), cy + 4 - 20 * math.cos(a); L((ex, ey), (tx, ty))
    else:
        ang = {'left': -90, 'right': 90, 'slight left': -45, 'slight right': 45, 'sharp left': -135, 'sharp right': 135, 'straight on': 0, 'turn round': 180}.get(k, 0)
        if ang == 180:
            L((cx + 8, cy + 20), (cx + 8, cy - 8)); L((cx + 8, cy - 8), (cx - 8, cy - 8)); L((cx - 8, cy - 8), (cx - 8, cy + 12)); a = math.radians(180); tx, ty = cx - 8, cy + 14
        else:
            L((cx, cy + 22), (cx, cy)); a = math.radians(ang); tx, ty = cx + 20 * math.sin(a), cy - 20 * math.cos(a); L((cx, cy), (tx, ty))
    for s in (-1, 1):          # the arrow's head
        b = a + math.pi + s * .6; L((tx, ty), (tx + 10 * math.sin(b), ty - 10 * math.cos(b)), 4.0)

def _draw(w, x, y, yaw, v):
    V, C = unreal.Vector2D, unreal.LinearColor; R = unreal.RenderingLibrary; R.clear_render_target2d(w, N1.S['rt'], C(*N1.BACK, 1.0)); cv, size, ctx = R.begin_draw_canvas_to_render_target(w, N1.S['rt'])
    try:
        for u1, v1, u2, v2, kk in N1.lines(x, y, yaw): col, wide = N1.ROAD[kk]; cv.draw_line(V(u1, v1), V(u2, v2), wide, C(*col, 1.0))
        r = G['route']; e0, n0 = ce(x, y)
        if r:          # the way, from a little behind to the edge of the picture
            k = W / N1.AHEAD; c, s = math.cos(math.radians(yaw)) * k, math.sin(math.radians(yaw)) * k; pts, dist = r['points'], r['_dist']; a = G['along']
            i0, i1 = max(0, bisect.bisect_left(dist, a - 120.0) - 1), min(len(pts), bisect.bisect_right(dist, a + 450.0) + 1); col = C(*LINE[0], 1.0); last = None
            for i in range(i0, i1):
                gx, gy = pts[i][0] - e0, n0 - pts[i][1]
                q = (W / 2 - gx * s + gy * c, MY - gx * c - gy * s)
                if last: cv.draw_line(V(*last), V(*q), LINE[1], col)
                last = q
        mx, my = W / 2, MY
        for i in range(-5, 6): cv.draw_line(V(mx, my - 15.0), V(mx + i * 2.2, my + 11.0 - (5 - abs(i)) * .9), 2.4, C(.10, .42, .95, 1.0))
        cv.draw_line(V(0.0, TOP_H / 2), V(float(W), TOP_H / 2), TOP_H, C(*PANEL, 1.0)); cv.draw_line(V(0.0, H - BOT_H / 2), V(float(W), H - BOT_H / 2), BOT_H, C(*PANEL, 1.0))
        if N1.S['font'] is None: N1.S['font'] = unreal.load_object(None, N1.FONT) or False
        f = N1.S['font']; t = G['top'] if r else None
        if r: _icon(cv, V, C, t, 34.0, TOP_H / 2)
        if f:
            if N1.S['k'] is None: N1.S['k'] = 24.0 / max(4.0, cv.clipped_text_size(f, 'Ag', V(1.0, 1.0)).y)
            q = N1.S['k']; dark = C(0.0, 0.0, 0.0, 0.0)
            def wid(s, m): return cv.clipped_text_size(f, s, V(q * m, q * m)).x
            def put(s, px, py, m, col=WHITE, right=False, room=None):
                if room is not None:
                    while s and wid(s, m) > room: s = s[:-2].rstrip() + '…' if len(s) > 2 else ''
                if right: px -= wid(s, m)
                cv.draw_text(f, s, V(px, py), V(q * m, q * m), C(*col, 1.0), 0.0, dark, V(0.0, 0.0), False, False, False, dark)
            clock = N1._clock(w); cw = wid(clock, .9) if clock else 0.0
            if clock: put(clock, W - 12.0, 6.0, .9, GREY, True)
            if r is None: put('No way there by car' if G['dest'] is None else 'Finding the way…', 24.0, 18.0, 1.1, WHITE, room=W - 44.0 - cw)
            else:
                kind = t['kind'] if t else 'arrive'; onring = kind == 'roundabout' and t['at'] <= G['along']
                if kind == 'turn round' and t['at'] <= G['along']: put('Turn round', 70.0, 4.0, 1.3, WHITE, room=W - 90.0 - cw)
                else: put(far(max(0.0, (t['leave'] if onring else t['at'] if t else r['metres']) - G['along'])), 70.0, 4.0, 1.3, WHITE, room=W - 90.0 - cw)
                put('when you can' if kind == 'turn round' else 'your destination' + (', on the ' + r['side'] if r.get('side') else '') if kind == 'arrive' else t['road'], 70.0, 36.0, .95, GREY, room=W - 82.0)
                left = max(0.0, r['metres'] - G['along']); mins = r['seconds'] * left / max(r['metres'], 1.0) / 60.0
                mi = left / 1609.344; put('%d min   %s mi' % (max(1, round(mins)), ('%.1f' % mi) if mi < 10 else '%d' % round(mi)), W - 70.0, H - 37.0, 1.05, WHITE, True)
                lim = max(5, int(round(VO.limit_at(e0, n0, compass(yaw)) / 5.0)) * 5); rx, ry, rr = W - 34.0, H - BOT_H / 2, 18.0
                for i in range(16): a1, a2 = math.radians(i * 22.5), math.radians(i * 22.5 + 23.0); cv.draw_line(V(rx + rr * math.cos(a1), ry + rr * math.sin(a1)), V(rx + rr * math.cos(a2), ry + rr * math.sin(a2)), 4.5, C(.85, .08, .06, 1.0))
                [cv.draw_line(V(rx - math.sqrt(256.0 - h * h), ry + h), V(rx + math.sqrt(256.0 - h * h), ry + h), 2.2, C(.95, .95, .95, 1.0)) for h in range(-15, 16, 2)]; put(str(lim), rx + wid(str(lim), .75) / 2, ry - 10.0, .75, (0.0, 0.0, 0.0), True)
            put('%d mph' % round(abs(v) * 2.236936), 14.0, H - 38.0, 1.1)
    finally: R.end_draw_canvas_to_render_target(w, ctx)
