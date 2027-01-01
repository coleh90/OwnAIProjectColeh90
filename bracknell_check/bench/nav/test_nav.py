"""python3 test_nav.py [drives]   30 drives (seed 1) with a simple car that keeps to the way at the speed limit; 10 take a wrong turn on purpose."""
import os, sys, types, math, random, time, json, bisect
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
from PIL import Image, ImageDraw, ImageFont
U = types.ModuleType('unreal'); IM = [None]; PIL_ON = [False]; BOXES = []; WARN = []
class V2:
    def __init__(s, x=0., y=0.): s.x, s.y = x, y
class Col:
    def __init__(s, *c): s.c = c
g = lambda c: tuple(int(255 * (12.92 * v if v < .0031308 else 1.055 * v ** (1 / 2.4) - .055)) for v in c.c[:3])
FONTS = {}
def F(k):
    n = max(6, int(12 * k * .8))
    if n not in FONTS: FONTS[n] = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', n)
    return FONTS[n]
class Canvas:
    def draw_line(s, a, b, t=1., c=None):
        if PIL_ON[0]: ImageDraw.Draw(IM[0]).line([(a.x, a.y), (b.x, b.y)], fill=g(c), width=max(1, int(round(t))))
    def clipped_text_size(s, f, t, k): b = F(k.x).getbbox(t) if t else (0, 0, 0, 0); return V2(b[2], 14 * k.y)
    def draw_text(s, f, t, p, k, c, *r):
        assert len(r) == 7
        if t: BOXES.append((t, p.x, p.y, p.x + s.clipped_text_size(f, t, k).x, p.y + 14 * k.y))
        if PIL_ON[0]: ImageDraw.Draw(IM[0]).text((p.x, p.y), t, fill=g(c), font=F(k.x))
class RL:
    create_render_target2d = staticmethod(lambda w, a, b, f: 'rt')
    @staticmethod
    def clear_render_target2d(w, rt, c):
        BOXES.clear()
        if PIL_ON[0]: IM[0] = Image.new('RGB', (640, 370), g(c))
    begin_draw_canvas_to_render_target = staticmethod(lambda w, rt: (Canvas(), V2(640, 370), 'ctx')); end_draw_canvas_to_render_target = staticmethod(lambda w, c: None)
class Mid:
    def set_texture_parameter_value(s, a, b): assert a == 'Screen'
class Comp:
    def get_path_name(s): return 'c'
    def create_dynamic_material_instance(s, i, m): return Mid()
U.Vector2D = V2; U.LinearColor = Col; U.RenderingLibrary = RL; U.load_object = lambda o, p: p; U.TextureRenderTargetFormat = types.SimpleNamespace(RTF_RGBA8=1); U.log_warning = lambda s: WARN.append(s); sys.modules['unreal'] = U
sys.modules['ride_r2'] = types.SimpleNamespace(_clock=lambda w: 8 * 3600 + 27 * 60.); sys.modules['places_r1'] = types.SimpleNamespace(street=lambda x, y: 'Some Street, Bracknell')
t0 = time.perf_counter(); import nav_r2 as N; RT, VO = N.RT, N.VO
WORLD = types.SimpleNamespace(get_path_name=lambda: 'w'); COMP = Comp()
PLACES = json.load(open(os.path.join(HERE, '..', 'satnav', 'places.json')))
def gx(e, n): return (e - 488000) * 100, (168000 - n) * 100
def point_at(r, a):
    pts, d = r['points'], r['_dist']; a = max(0.0, min(a, d[-1])); i = max(0, min(bisect.bisect_right(d, a) - 1, len(pts) - 2)); seg = d[i + 1] - d[i]; f = (a - d[i]) / seg if seg else 0.0
    (ax, ay), (bx, by) = pts[i], pts[i + 1]; return ax + (bx - ax) * f, ay + (by - ay) * f, RT.bearing(bx - ax, by - ay)
def overlaps(bx):
    bad = [b for b in bx if b[1] < 0 or b[2] < 0 or b[3] > 640 or b[4] > 370]
    for i in range(len(bx)):
        for j in range(i + 1, len(bx)):
            a, b = bx[i], bx[j]
            if a[1] < b[3] and b[1] < a[3] and a[2] < b[4] and b[2] < a[4]: bad.append((a[0], b[0]))
    return bad

def main(n_drives=30):
    rnd = random.Random(1); spoken = []; N.speak = lambda p: spoken.append((N.G['clock'], VO.seconds_to_play(p), list(p)))
    t = time.perf_counter(); N.go_to('x', 0, 0); load_s = time.perf_counter() - t; N.stop()
    draw_ms, other_ms, problems, results, pics, text_bad = [], [], [], [], [], 0
    want_pics = {(0, 20.0), (3, 60.0), (5, 90.0), (12, 40.0)}; dt = 1 / 60
    for k in range(n_drives):
        while True:
            a, b = rnd.sample(PLACES, 2)
            r0 = RT.find(a['east'], a['north'], 0.0, b['east'], b['north'])
            if r0 and r0['metres'] > 800: break
        wrong = k < 10; N.forget(); spoken.clear(); e, n, hd = point_at(r0, 0.0); N.go_to(b['name'], b['east'], b['north'])
        cur, along, detour, dgo, n_new0, shown, missed, passed, clock, reroutes = None, 0.0, None, 0.0, 0, set(), [], set(), 0.0, 0
        while clock < 1500:
            x, y = gx(e, n); yaw = hd - 90.0; v = 0.0
            r = N.G['route']
            if detour is not None:
                v = max(5.0, VO.limit_at(e, n, hd) * RT.MPH); dgo += v * dt; e, n, hd = point_at(detour, dgo)
                if (N.G['n_new'] > n_new0 and dgo > 120) or dgo > 2500: detour = None
            elif r is not None:
                if r is not cur: cur = r; along = RT.where(r, e, n)[0]; reroutes += 1
                v = max(5.0, VO.limit_at(e, n, hd) * RT.MPH); old = along; along += v * dt
                for t in r['turns']:
                    if old < t['at'] <= along and t['kind'] != 'arrive':
                        passed.add((id(r), t['at']))
                        if (id(r), t['at']) not in shown: missed.append(round(t['at']))
                e, n, hd = point_at(r, along)
                if wrong and detour is None and reroutes == 1 and along > 150:
                    nxt = [t for t in r['turns'] if t['at'] > along + 30 and t['kind'] != 'arrive']
                    if nxt and nxt[0]['at'] < along + 60:          # leave the way at the next turn: drive somewhere else
                        for c in rnd.sample(PLACES, 15):
                            d = RT.find(e, n, hd, c['east'], c['north'])
                            if d and d['metres'] > 600:
                                ex, ey, _ = point_at(d, 200.0)
                                if RT.where(r, ex, ey)[1] > 60: detour, dgo, n_new0 = d, 0.0, N.G['n_new']; break
                        wrong = detour is None
            snap = (k, round(clock, 2)) in want_pics or (k == 1 and detour is not None and dgo > 60 and len(pics) < 6 and not any(p[0] == 'off' for p in pics))
            draws = N.N1.S['t'] - dt <= 0.0
            PIL_ON[0] = snap and draws
            t = time.perf_counter(); N.tick(WORLD, COMP, x, y, yaw, v, dt); ms = (time.perf_counter() - t) * 1000
            if PIL_ON[0]: pics.append(('off' if detour is not None else k, IM[0].copy()))
            elif snap: want_pics.add((k, round(clock + dt, 2)))
            if draws:
                if not PIL_ON[0]: draw_ms.append(ms)
                ov = overlaps(BOXES)
                if ov: text_bad += 1; problems.append('drive %d text: %s' % (k, ov[:2]))
                if N.G['top'] is not None and N.G['route'] is not None: shown.add((id(N.G['route']), N.G['top']['at']))
            else: other_ms.append(ms)
            clock += dt
            if N.G.get('arrived') and N.guiding() is None: break
        arrived = N.guiding() is None and N.G.get('arrived', False); N.G['arrived'] = False
        lap = [i for i in range(1, len(spoken)) if spoken[i][0] < spoken[i - 1][0] + spoken[i - 1][1] - 1e-6]
        results.append(dict(k=k, wrong=k < 10, did_wrong=k < 10 and not wrong, arrived=arrived, secs=round(clock), new_ways=reroutes - 1, turns=len(passed), missed=missed, said=len(spoken), overlap=len(lap)))
    # one picture without a destination: must be nav_r1's
    N.forget(); PIL_ON[0] = True; x, y = gx(487010., 168940.); N.N1.S['t'] = 0; N.tick(WORLD, COMP, x, y, 10.0, 13.0, dt); a = IM[0].copy(); N.N1.S['t'] = 0; N.N1.draw(WORLD, x, y, 10.0, 13.0); same = a.tobytes() == IM[0].tobytes(); pics.append(('nodest', a)); PIL_ON[0] = False
    for i, (tag, im) in enumerate(pics[:6]): im.save(os.path.join(HERE, 'look_%d_%s.png' % (i + 1, tag)))
    q = lambda xs, p: sorted(xs)[int(len(xs) * p) - 1] if xs else 0
    allms = draw_ms + other_ms
    print('drive  wrong  arrived  s  new_ways  turns  missed  said  overlap')
    for r in results: print('%5d  %-5s  %-7s %5d  %8d  %5d  %6s  %4d  %7d' % (r['k'], 'yes' if r['did_wrong'] else ('FAIL' if r['wrong'] else '-'), r['arrived'], r['secs'], r['new_ways'], r['turns'], len(r['missed']), r['said'], r['overlap']))
    print('route.bin + voice loaded in %.3f s (once)' % load_s)
    print('drawings: %d, average %.3f ms, worst of 95 in 100 %.3f ms, worst %.3f ms' % (len(draw_ms), sum(draw_ms) / len(draw_ms), q(draw_ms, .95), max(draw_ms)))
    print('other pictures: %d, average %.4f ms, worst %.3f ms' % (len(other_ms), sum(other_ms) / len(other_ms), max(other_ms)))
    print('all pictures: worst of 95 in 100 %.3f ms; over 4 ms: %d' % (q(allms, .95), sum(1 for m in allms if m > 4)))
    print('text over text or outside: %d drawings;  warnings: %d %s' % (text_bad, len(WARN), WARN[:2]))
    print('no destination = nav_r1 picture: %s' % same)
    ok = all(r['arrived'] and not r['missed'] and not r['overlap'] for r in results) and sum(r['did_wrong'] for r in results) == 10 and q(allms, .95) < 4 and not text_bad and same and not WARN
    for p in problems[:5]: print(p)
    for r in results:
        if r['missed']: print('drive %d: turns not on screen before them at %s m' % (r['k'], r['missed']))
    print('OK' if ok else 'NOT OK')
if __name__ == '__main__': main(int(sys.argv[1]) if len(sys.argv) > 1 else 30)
