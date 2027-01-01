"""The screen in the dashboard, now able to guide: nav_r1's map, plus a way to a destination, the next turn, minutes and miles left, the speed limit and the voice.   Claude, 29 December 2026, for Project Bracknell
Drop-in for nav_r1: drive_r1 calls tick() and forget() exactly as before.  From outside: go_to(name, east, north), stop(), guiding(), and set nav_r2.speak = f to hear f(pieces).
Ways: route_r1 (route.bin, made once with route_r1.build); words and timing: voice_r1.  If anything fails: nav_r1's picture and one warning in the log."""
import bisect, math, os, sys
import unreal
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (HERE, os.path.join(HERE, '..', 'satnav')):
    if os.path.exists(os.path.join(_p, 'route_r1.py')): sys.path.append(_p); break
import nav_r1 as N1
import route_r1 as RT, voice_r1 as VO
ROUTE_FILE = os.path.join(HERE, 'route.bin'); W, H = N1.W, N1.H; MY = H * .68
OFF_M, OFF_S, RETRY = 25.0, 2.0, 3.0          # off the way this far for so long: a new way; after a failed search wait so long
LINE = ((.20, .62, 1.0), 11.0); PANEL = (.022, .027, .036); WHITE = (.80, .84, .90); GREY = (.55, .60, .68); TOP_H, BOT_H = 64.0, 46.0
speak = None
G = dict(dest=None, route=None, search=None, off=0.0, wait=0.0, clock=0.0, busy=0.0, warned=False, loaded=False, top=None, prep=None, n_new=0)

def ce(x, y): return x / 100.0 + 488000.0, 168000.0 - y / 100.0          # game cm -> east, north
def compass(yaw): return (yaw + 90.0) % 360.0
def _warn(e):
    if not G['warned']: G['warned'] = True; unreal.log_warning('nav_r2: %r' % (e,))

def go_to(name, east, north):
    """start guiding; loads route.bin the first time"""
    if not G['loaded']: RT.load(ROUTE_FILE); VO._load(); G['loaded'] = True
    G.update(dest=(name, float(east), float(north)), route=None, search=None, off=0.0, wait=0.0, top=None, prep=None, ask=True)
def stop(): G.update(dest=None, route=None, search=None, top=None, prep=None)
def guiding():
    """(name, metres left, minutes left) or None"""
    d, r = G['dest'], G['route']
    if d is None: return None
    if r is None: return (d[0], None, None)
    left = max(0.0, r['metres'] - G.get('along', 0.0)); return (d[0], left, r['seconds'] * left / max(r['metres'], 1.0) / 60.0)

def _step(x, y, yaw):
    """at most one slice (under 1 ms) of route work a picture"""
    if G['search'] is None and G.get('ask'):
        e, n = ce(x, y); d = G['dest']; G['search'] = RT.find_steps(e, n, compass(yaw), d[1], d[2]); G['ask'] = False
    if G['search'] is not None:
        try: next(G['search'])
        except StopIteration as done:
            G['search'] = None; r = done.value
            if r is None: G['wait'] = RETRY; _warn('no way to %s' % G['dest'][0])
            else: G['prep'] = r
    elif G['prep'] is not None:          # the voice's timing, in a picture of its own
        r = G['prep']; G['prep'] = None; r['_voice'] = VO._prepare(r); G.update(route=r, off=0.0, along=0.0, top=None); G['n_new'] += 1

def tick(w, comp, x, y, yaw, v, dt):
    if N1.S['bad'] > 2: return
    G['clock'] += dt
    if G['dest'] is not None:
        try:
            if G['wait'] > 0.0:
                G['wait'] -= dt
                if G['wait'] <= 0.0: G['ask'] = True
            if G['search'] is not None or G['prep'] is not None or G.get('ask'): _step(x, y, yaw)
        except Exception as e: _warn(e); stop()
    N1.S['t'] -= dt
    if N1.S['t'] > 0.0: return
    N1.S['t'] = N1.EVERY
    try:
        n = w.get_path_name()
        if N1.S['w'] != n: N1.S.update(w=n, rt=unreal.RenderingLibrary.create_render_target2d(w, W, H, unreal.TextureRenderTargetFormat.RTF_RGBA8), mid={})
        k = comp.get_path_name()
        if k not in N1.S['mid']:
            m = comp.create_dynamic_material_instance(0, unreal.load_object(None, N1.PAINT + '.' + N1.PAINT.rsplit('/', 1)[1])); m.set_texture_parameter_value('Screen', N1.S['rt']); N1.S['mid'][k] = m
    except Exception as e: N1.S['bad'] += 1; unreal.log_warning('nav_r1: %r' % e); return
    try:
        if G['dest'] is None: N1.draw(w, x, y, yaw, v)
        else: _guide(x, y, yaw, v); _draw(w, x, y, yaw, v)
        N1.S['n'] += 1
    except Exception as e:
        _warn(e); stop()
        try: N1.draw(w, x, y, yaw, v)
        except Exception as e2: N1.S['bad'] += 1; unreal.log_warning('nav_r1: %r' % e2)
def forget(): N1.forget(); stop(); G.update(clock=0.0, busy=0.0)

def _guide(x, y, yaw, v):
    """three times a second: where on the way, off it?, arrived?, anything to say?"""
    r = G['route']
    if r is None: return
    e, n = ce(x, y); along, away, turn = RT.where(r, e, n); G['along'], G['top'] = along, turn
    G['off'] = G['off'] + N1.EVERY if away > OFF_M else 0.0
    if G['off'] >= OFF_S and G['search'] is None and G['prep'] is None: G['ask'] = True; G['off'] = -1e9          # once until the new way is there
    if G['clock'] >= G['busy'] and away <= OFF_M:
        p = VO.say(r, along, abs(v) * 2.236936, G['clock'])
        if p:
            G['busy'] = G['clock'] + VO.seconds_to_play(p)
            if callable(speak): speak(p)
    if away <= OFF_M and r['metres'] - along < 12.0 and (r['_voice']['arrived'] or r['metres'] - along < 5.0): stop(); G['arrived'] = True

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
        L((cx, cy + 22), (cx, cy + 13)); ang = {1: -90, 2: -30, 3: 30, 4: 90}.get(t['exit'] or 0, 0) if (t['exit'] or 0) <= 4 else 150
        a = math.radians(ang); ex, ey = cx + 9 * math.sin(a), cy + 4 - 9 * math.cos(a); tx, ty = cx + 20 * math.sin(a), cy + 4 - 20 * math.cos(a); L((ex, ey), (tx, ty))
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
            k = W / N1.AHEAD; c, s = math.cos(math.radians(yaw)) * k, math.sin(math.radians(yaw)) * k; pts, dist = r['points'], r['_dist']; a = G.get('along', 0.0)
            i0, i1 = max(0, bisect.bisect_left(dist, a - 120.0) - 1), min(len(pts), bisect.bisect_right(dist, a + 450.0) + 1); col = C(*LINE[0], 1.0); last = None
            for i in range(i0, i1):
                gx, gy = (pts[i][0] - e0) * 100.0, (n0 - pts[i][1]) * 100.0; gx, gy = gx / 100.0, gy / 100.0
                q = (W / 2 - gx * s + gy * c, MY - gx * c - gy * s)
                if last: cv.draw_line(V(*last), V(*q), LINE[1], col)
                last = q
        mx, my = W / 2, MY
        for i in range(-5, 6): cv.draw_line(V(mx, my - 15.0), V(mx + i * 2.2, my + 11.0 - (5 - abs(i)) * .9), 2.4, C(.10, .42, .95, 1.0))
        cv.draw_line(V(0.0, TOP_H / 2), V(float(W), TOP_H / 2), TOP_H, C(*PANEL, 1.0)); cv.draw_line(V(0.0, H - BOT_H / 2), V(float(W), H - BOT_H / 2), BOT_H, C(*PANEL, 1.0))
        if N1.S['font'] is None: N1.S['font'] = unreal.load_object(None, N1.FONT) or False
        f = N1.S['font']; t = G['top'] if r else None
        _icon(cv, V, C, t, 34.0, TOP_H / 2)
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
            if r is None: put('Finding the way…', 70.0, 18.0, 1.1, WHITE, room=W - 90.0 - cw)
            else:
                d = max(0.0, (t['at'] if t else r['metres']) - G.get('along', 0.0)); put(far(d), 70.0, 4.0, 1.3, WHITE, room=W - 90.0 - cw)
                name = 'your destination' if t and t['kind'] == 'arrive' else (t and t['road']) or ''
                put(name, 70.0, 36.0, .95, GREY, room=W - 82.0)
                left = max(0.0, r['metres'] - G.get('along', 0.0)); mins = r['seconds'] * left / max(r['metres'], 1.0) / 60.0
                mi = left / 1609.344; put('%d min   %s mi' % (max(1, round(mins)), ('%.1f' % mi) if mi < 10 else '%d' % round(mi)), W - 70.0, H - 37.0, 1.05, WHITE, True)
                lim = int(round(VO.limit_at(e0, n0, compass(yaw)) / 10.0) * 10) or 10; rx, ry, rr = W - 34.0, H - BOT_H / 2, 18.0
                for i in range(16): a1, a2 = math.radians(i * 22.5), math.radians(i * 22.5 + 23.0); cv.draw_line(V(rx + rr * math.cos(a1), ry + rr * math.sin(a1)), V(rx + rr * math.cos(a2), ry + rr * math.sin(a2)), 4.5, C(.85, .08, .06, 1.0))
                [cv.draw_line(V(rx - math.sqrt(256.0 - h * h), ry + h), V(rx + math.sqrt(256.0 - h * h), ry + h), 2.2, C(.95, .95, .95, 1.0)) for h in range(-15, 16, 2)]; put(str(lim), rx + wid(str(lim), .75) / 2, ry - 10.0, .75, (0.0, 0.0, 0.0), True)
            put('%d mph' % round(abs(v) * 2.236936), 14.0, H - 38.0, 1.1)
    finally: R.end_draw_canvas_to_render_target(w, ctx)
