"""The screen in the middle of the dashboard: a small map that turns with the car, the street's name, the time of the buses and trains, and the speed.   Claude, 28 December 2026, for Project Bracknell
drive_r1 calls tick() while he sits in the driver's seat; three times a second about a hundred short lines are drawn on a picture of 640 by 370, nothing in between.  Roads: satnav.bin (OpenStreetMap contributors' data, make_nav.py).  Street names: places_r1.  If anything fails the screen stays dark and the car drives on."""
import array, json, math, os, struct, sys, zlib
import unreal
HERE = os.path.dirname(os.path.abspath(__file__)); FILE = os.path.join(HERE, 'satnav.bin'); PAINT = '/Game/Bracknell_v3/Town_v4_3/Drive_20261228/M_T43_drive_screen'; FONT = '/Engine/EngineFonts/Roboto.Roboto'
W, H, AHEAD, EVERY = 640, 370, 430.0, .33          # picture in points; so many metres from side to side; seconds between two drawings
BACK = (.010, .013, .018); ROAD = {0: ((.050, .056, .066), 2.0), 1: ((.115, .125, .145), 4.0), 2: ((.21, .22, .24), 5.5), 3: ((.42, .36, .16), 7.0), 4: ((.52, .29, .08), 9.0)}
S = dict(d=None, rt=None, w=None, mid={}, t=0.0, bad=0, font=None, k=None, n=0)
def _data():
    b = open(FILE, 'rb').read(); n = struct.unpack('<I', b[8:12])[0]; h = json.loads(b[12:12 + n].decode()); a = array.array('h'); a.frombytes(zlib.decompress(b[12 + n:]))
    if sys.byteorder != 'little': a.byteswap()
    h['a'] = a; return h
def lines(x, y, yaw):
    """roads round a place as lines on the picture, car in the middle a third from the bottom, looking up: [(x1, y1, x2, y2, class)]"""
    D = S['d'] = S['d'] or _data(); k = W / (AHEAD * 100.0); c, s = math.cos(math.radians(yaw)) * k, math.sin(math.radians(yaw)) * k; my = H * .68; cx, cy = int((x - D['x0']) // D['cell']), int((y - D['y0']) // D['cell']); out = []; a = D['a']
    for j in range(max(0, cy - 1), min(D['ny'], cy + 2)):
        for i in range(max(0, cx - 1), min(D['nx'], cx + 2)):
            o, n = D['at'][j * D['nx'] + i]; ox, oy = D['x0'] + i * D['cell'] - x, D['y0'] + j * D['cell'] - y
            for q in range(o * 5, (o + n) * 5, 5):
                x1, y1, x2, y2 = ox + a[q] * 10.0, oy + a[q + 1] * 10.0, ox + a[q + 2] * 10.0, oy + a[q + 3] * 10.0; u1, v1, u2, v2 = W / 2 - x1 * s + y1 * c, my - x1 * c - y1 * s, W / 2 - x2 * s + y2 * c, my - x2 * c - y2 * s
                if max(u1, u2) < -8 or min(u1, u2) > W + 8 or max(v1, v2) < 34 or min(v1, v2) > H + 8: continue
                out.append((u1, v1, u2, v2, a[q + 4]))
    out.sort(key=lambda q: q[4]); return out
def _clock(w):
    R = sys.modules.get('ride_r2')
    try: t = R._clock(w) if R else None
    except Exception: t = None
    return '' if t is None else '%02d:%02d' % (int(t) // 3600 % 24, int(t) // 60 % 60)
def _street(x, y):
    P = sys.modules.get('places_r1')
    try: return (P.street(x, y) or '').split(', ')[0] if P else ''
    except Exception: return ''
def draw(w, x, y, yaw, v):
    V, C = unreal.Vector2D, unreal.LinearColor; R = unreal.RenderingLibrary; R.clear_render_target2d(w, S['rt'], C(*BACK, 1.0)); cv, size, ctx = R.begin_draw_canvas_to_render_target(w, S['rt'])
    try:
        for u1, v1, u2, v2, k in lines(x, y, yaw): col, wide = ROAD[k]; cv.draw_line(V(u1, v1), V(u2, v2), wide, C(*col, 1.0))
        mx, my = W / 2, H * .68
        for i in range(-5, 6): cv.draw_line(V(mx, my - 15.0), V(mx + i * 2.2, my + 11.0 - (5 - abs(i)) * .9), 2.4, C(.10, .42, .95, 1.0))          # the car: a blue arrow
        cv.draw_line(V(0.0, 17.0), V(float(W), 17.0), 34.0, C(.022, .027, .036, 1.0))
        if S['font'] is None: S['font'] = unreal.load_object(None, FONT) or False
        f = S['font']
        if f:
            if S['k'] is None: S['k'] = 24.0 / max(4.0, cv.clipped_text_size(f, 'Ag', V(1.0, 1.0)).y)
            q = S['k']; white = C(.80, .84, .90, 1.0); dark = C(0.0, 0.0, 0.0, 0.0)
            def put(s, px, py, m, col=white, right=False):
                if right: px -= cv.clipped_text_size(f, s, V(q * m, q * m)).x
                cv.draw_text(f, s, V(px, py), V(q * m, q * m), col, 0.0, dark, V(0.0, 0.0), False, False, False, dark)
            put(_street(x, y)[:34], 14.0, 5.0, 1.0); put(_clock(w), W - 14.0, 5.0, 1.0, white, True); put('%d mph' % round(abs(v) * 2.236936), 14.0, H - 44.0, 1.35)
    finally: R.end_draw_canvas_to_render_target(w, ctx)
def tick(w, comp, x, y, yaw, v, dt):
    """comp: the mesh of the screen in the car he drives"""
    if S['bad'] > 2: return
    S['t'] -= dt
    if S['t'] > 0.0: return
    S['t'] = EVERY
    try:
        n = w.get_path_name()
        if S['w'] != n: S.update(w=n, rt=unreal.RenderingLibrary.create_render_target2d(w, W, H, unreal.TextureRenderTargetFormat.RTF_RGBA8), mid={})
        k = comp.get_path_name()
        if k not in S['mid']:
            m = comp.create_dynamic_material_instance(0, unreal.load_object(None, PAINT + '.' + PAINT.rsplit('/', 1)[1])); m.set_texture_parameter_value('Screen', S['rt']); S['mid'][k] = m
        draw(w, x, y, yaw, v); S['n'] += 1
    except Exception as e: S['bad'] += 1; unreal.log_warning('nav_r1: %r' % e)
def forget(): S.update(w=None, rt=None, mid={}, t=0.0)
