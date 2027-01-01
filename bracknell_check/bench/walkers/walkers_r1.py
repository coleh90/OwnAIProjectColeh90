"""People on the pavements: plays walkers_0800.bin and the others in step with the recorded cars (job 47).   1 January 2027, for Project Bracknell.
READY, BUT HELD BACK: nobody is in the game until somebody writes   show('two')   or   show('all')   or sets SHOW below.  The owner wants to say when.
Plain Python 3.11, standard library only.

Once in the editor, the town's map open, not while playing:
    import walkers_r1 as W
    W.bring_in(r'...\\bracknell_check\\bench\\people')     the figures: skeletal meshes with their movements, out of the FBX files (materials: as for the drivers of job 42, by name)
    W.prepare()                                            68 hidden actors, one skeletal mesh component each; then save the map                (W.unprepare() takes them out again)
    W.look_over()                                          only for 'all': looks at every place where somebody will walk: how high the ground is, and whether something stands there.  Runs in slices, some minutes, writes walkers_<time>.ground
In the game, once a picture, after the cars and the lights:
    WALKERS.tick(w, p, TRAFFIC.S['t'] if TRAFFIC else None, TRAFFIC.S['label'] if TRAFFIC else None, dt)
    WALKERS.show('two')   two people at the bus stop of the Crown Wood shops, looking up the road: the first thing to show him.   WALKERS.show('all')   everybody.   WALKERS.show(None)   nobody.
    WALKERS.share(.5)     so many of those in the file.   WALKERS.status()

How it works.  The file says where everybody is at every second, so nothing is decided here but who is shown.  Each actor is moved by this script; its skeleton is moved by Unreal, on its own threads ('walk' or 'stand', looped).
Nobody appears or disappears where the player can see it: somebody is shown when he comes within NEAR while he is behind the player or something stands between them, and goes when he is further than AWAY and can't be seen either.
Whoever is in plain sight the whole time is not there until the player looks away, or for good.  Who gets on a bus goes in at its door, and comes out of it, if the buses keep the same second as the cars.
bring_in(), prepare() and look_over() have only been rehearsed with a stand-in (test_walkers.py): UNTESTED in the real editor."""
import array, bisect, itertools, json, math, os, struct, sys, time, zlib
try: import unreal
except ImportError: unreal = None

SHOW = None                       # None, 'two' or 'all'
SHARE = .5                        # of the people in the file; who goes first stands in the file (rank)
MOST = 60                         # people shown at once
NEAR = 15000.0                    # cm: within this somebody is shown
AWAY = 17000.0                    # cm: beyond this he goes, as soon as nobody sees it
TINY = 30000.0                    # cm: beyond this nobody can make him out any more (1.75 m are 5 points of a screen 1,080 points high): he may go in plain sight
SEEN = .17                        # cosine of the half angle that counts as in front of the player (80 degrees each side), as for the cars
EVERY = ((2500.0, 1), (6000.0, 2), (1e9, 3))          # cm: nearer than this he is moved every picture, every second, every third
LOOK = 16                         # people looked at in one picture: is he near?  (900 are through in a second)
RAYS = 3                          # looks for the ground in one picture at most
STRIDE = 70.0                     # cm of way between two looks for the ground
ROOM = 75.0                       # cm a walker leaves between his middle and the player, when he goes past him
CLOSE = 64.0                      # cm: nobody who walks comes nearer, whatever his way does there
ASIDE = 170.0                     # cm a second: no faster does he step aside
FRONT = 0.0                       # degrees: the figures look along +X in their files.  If they walk sideways after the import: 90.0 or -90.0
RAMP = 1.6                        # s before something in his way that he begins to go round it, and after it to come back
HIDE_Z = -200000.0
CROWN = dict(spot=(8890.0, 83380.0), up=106.0, z=8687.0)          # the stop at the Crown Wood shops: where the player is put by the key P (crownwood_r1.SPOT, its eye height taken off) and the way he looks there, back along the road
TWO = ((340.0, -20.0, -62.0), (430.0, 45.0, -96.0), (520.0, -30.0, -75.0), (260.0, 120.0, -60.0), (600.0, 40.0, -90.0), (380.0, 150.0, -70.0), (690.0, 0.0, -80.0), (780.0, 60.0, -60.0))          # where the two may stand: cm up the road from there, cm away from the road, degrees that he is turned from looking up it (-90: he faces the road; one waits with the feet to the kerb and looks up the road now and then); the first two that are free
TWO_FIGURES = ('rb_woman_40', 'rb_man_60')
FIGURES = dict(rb_woman_40=12, rb_man_60=12, rb_man_35=12, woman_30=4, man_36=4, man_55=4, woman_62=4, man_28=4, woman_42=4, man_71=4, woman_25=4)          # how many actors of each
LABEL = 'Live walker'; TAG = 'T5_walkers'; FOLDER = 'Town v4/People'; OWN = '/Game/Bracknell_v3/Town_v4_3/Walkers_20270101'
WALK, STAND, STOPS, SETS_OFF, HALTS = 0, 1, 2, 3, 4; NAMES = ('walk', 'stand', 'stop', 'go', 'halt')
HERE = os.path.dirname(os.path.abspath(__file__)); R2D = 57.29577951308232; YAW = 360.0 / 256.0
VERSION = 'walkers_r1, 1 January 2027'
S = globals().get('S') or dict(show=SHOW, share=SHARE, world=None, pool=None, rec={}, now=None, shown={}, t=0.0, own=0.0, label=None, fail=0, at=None, open=0.0, i=0, wait=[], frame=0, ms=[0.0, 0], two=None, rays=0, told=set(), g=None, stats={})


# ------------------------------------------------------------------ files
def _find_file(name): return next((f for f in (os.path.join(d, name) for d in (os.path.join(HERE, 'traffic'), os.path.join(os.path.dirname(HERE), 'traffic'), HERE)) if os.path.isfile(f)), None)
def _tell(key, text):
    if key not in S['told']: S['told'].add(key); unreal.log_warning('walkers_r1: ' + text)
def _unpack(path, magic):
    with open(path, 'rb') as f: b = f.read()
    if b[:8] != magic: raise RuntimeError('walkers_r1: %s is no %s' % (path, magic.decode()))
    n = struct.unpack('<I', b[8:12])[0]; head = json.loads(b[12:12 + n].decode()); raw = zlib.decompress(b[12 + n:]); o = 0; A = {}
    for name, code, count in head['arrays']:
        a = array.array(code); size = a.itemsize * count; a.frombytes(raw[o:o + size]); o += size
        if sys.byteorder != 'little': a.byteswap()
        A[name] = a
    return head, A
def load(label):
    """the people of this time of day, or None: everywhere where they are at their keys, in cm"""
    if label not in S['rec']:
        f = _find_file('walkers_%s.bin' % label) if label else None; R = None
        if f:
            h, A = _unpack(f, b'BRKTWLK1'); X, Y = array.array('i'), array.array('i'); K = A['k0']
            for i in range(h['people']): a, b = K[i], K[i + 1]; X.extend(itertools.accumulate(A['dx'][a + 1:b], initial=A['x0'][i])); Y.extend(itertools.accumulate(A['dy'][a + 1:b], initial=A['y0'][i]))
            R = dict(A, head=h, X=X, Y=Y, n=h['people'], T=h['seconds'], ki=array.array('I', K[:-1]), Z=None, out=bytes(h['people'])); g = _find_file('walkers_%s.ground' % label)
            if g:
                h2, G = _unpack(g, b'BRKTGRD1')
                if h2['keys'] == K[h['people']]: R['Z'] = G['z']; R['out'] = bytes(G['out']); R['round'] = (G['b0'], G['bt'], G['bh'])
                else: _tell('old' + label, 'walkers_%s.ground belongs to another file: look_over() once more' % label)
        S['rec'][label] = R
    return S['rec'][label]
def _place(R, i, t):
    """(x, y) of person i at second t, None if he isn't there"""
    u = t * 16.0; T = R['t']; a = R['k0'][i]; b = R['k0'][i + 1] - 1
    if u < T[a] or u > T[b]: return None
    k = R['ki'][i]
    if k < a or k >= b or T[k] > u or T[k + 1] <= u: k = R['ki'][i] = min(b - 1, bisect.bisect_right(T, u, a, b + 1) - 1)
    X = R['X']; Y = R['Y']; f = (u - T[k]) / (T[k + 1] - T[k]); return X[k] + (X[k + 1] - X[k]) * f, Y[k] + (Y[k + 1] - Y[k]) * f


# ------------------------------------------------------------------ one person who is shown
class Man:
    __slots__ = ('i', 'a', 'c', 'fig', 'an', 'k', 'last', 't0', 't1', 'x', 'y', 'vx', 'vy', 'yaw', 'va', 'st', 'rate', 'z', 'vz', 'tz', 'next', 'd2', 'every', 'n', 'px', 'py', 'pz', 'side', 'ox', 'oy', 'tm', 'done', 'own', 'sc', 'ra', 'rb', 'r0', 'r1', 'back', 'ends', 'wx', 'wy')
def _film(m, st, pos, rate):
    """another movement"""
    an = m.an.get(NAMES[st]); loop = st in (WALK, STAND)
    if an is None: an = m.an['walk']; loop = True          # no movement of its own for coming to a stand: the last steps get slower
    m.c.play_animation(an[0], loop); m.c.set_position(pos % an[1] if loop else min(pos, an[1]), False); m.c.set_play_rate(rate); m.st = st; m.rate = rate
def _piece(m, R, k, t):
    """his way from key k to the next"""
    T = R['t']; X = R['X']; Y = R['Y']; A = R['yaw']; m.k = k; m.t0 = t0 = T[k] / 16.0; m.t1 = T[k + 1] / 16.0; d = m.t1 - t0; x = X[k]; y = Y[k]; m.x = x; m.y = y; m.vx = (X[k + 1] - x) / d; m.vy = (Y[k + 1] - y) / d; a = A[k] * YAW; m.yaw = a; m.va = ((A[k + 1] * YAW - a + 180.0) % 360.0 - 180.0) / d; st = R['st'][k]; w = m.an['walk']
    if st == STAND:
        if m.st != STAND: _wait(m, R, k, t)
        return
    if st == WALK and m.own: rate = min(2.5, ((R['ph'][k + 1] - R['ph'][k]) & 65535) / 256.0 / d * w[1])
    else: rate = math.sqrt(m.vx * m.vx + m.vy * m.vy) / w[2] * w[1]
    if st == WALK:
        want = R['ph'][k] / 256.0 + (t - t0) * rate / w[1]
        if m.st != WALK: _film(m, WALK, want % 1.0 * w[1], rate)
        elif m.own:          # his steps keep to the file's, so that he comes to a stand with the right foot: what he is off is made up on this piece of way
            e = (want - m.c.get_position() / w[1] + .5) % 1.0 - .5; rate = max(.85 * rate, min(1.18 * rate, rate + e * w[1] / max(.5, m.t1 - t)))
            if abs(rate - m.rate) > .002: m.c.set_play_rate(rate); m.rate = rate
            return
    elif m.an.get(NAMES[st]):          # one movement over several keys
        if m.st != st:
            e = k + 1
            while e < m.last and R['st'][e] == st: e += 1
            L = m.an[NAMES[st]][1]; f = L / max(T[e] / 16.0 - t0, .1); _film(m, st, (t - t0) * f, f)
        return
    elif m.st != st: _film(m, st, (R['ph'][k] / 256.0) % 1.0 * w[1] if m.st == STAND or m.st is None else m.c.get_position(), rate)
    if abs(rate - m.rate) > .03 * max(m.rate, .1): m.c.set_play_rate(rate); m.rate = rate
def _wait(m, R, k, t):
    """he stands.  'stop' ends and 'go' begins with the first picture of 'stand', so that is where he has to be again when he sets off: halfway through the last round of his waiting the film turns back (one breathes and looks round the same way backwards)"""
    T = R['t']; W = R['st']; a = k; e = k + 1; L = m.an['stand'][1]; first = R['k0'][m.i if m.i >= 0 else -1 - m.i]
    while a > first and W[a - 1] == STAND: a -= 1
    while e < m.last and W[e] == STAND: e += 1
    a_ = T[a] / 16.0; m.ends = T[e] / 16.0 if e < m.last else 1e9; m.back = 1e9
    if m.ends > 1e8: _film(m, STAND, t - a_ if a_ > 0.1 else t + m.i * 7.31 % L, 1.0); return          # to the end of his hour
    if a_ <= 0.1: _film(m, STAND, (t - m.ends) % L, 1.0); return          # since the beginning of the hour
    u = t - a_; d = m.ends - a_; n = d // L * L; half = n + (d - n) / 2.0
    if u < half: m.back = a_ + half; _film(m, STAND, u, 1.0)
    else: _film(m, STAND, max(0.0, m.ends - t), -1.0)
def _ground(w, p, x, y, z, up=60.0, down=250.0):
    """how high the ground is under x, y, near z; None: nothing there"""
    S['rays'] += 1; h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, z + up), unreal.Vector(x, y, z - down), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [p] if p else [], unreal.DrawDebugTrace.NONE, True); return h.to_tuple()[5].z if h else None
def _look_ahead(m, w, p, t):
    """the ground a step further on"""
    dt = min(STRIDE / max(50.0, math.sqrt(m.vx * m.vx + m.vy * m.vy)), 1.2); u = min(t + dt, m.t1) - m.t0; z = m.z + m.vz * (t - m.tz); g = _ground(w, p, m.x + m.vx * u, m.y + m.vy * u, z); m.z = z; m.tz = t; d = max(m.t0 + u - t, .05); m.vz = 0.0 if g is None or abs(g - z) > 45.0 else (g - z) / d; m.next = t + d
def _move(m, t):
    u = t - m.t0; x = m.x + m.vx * u; y = m.y + m.vy * u; yaw = m.yaw + m.va * u; dx = m.px = S['px'] - x; dy = m.py = S['py'] - y; m.d2 = d2 = dx * dx + dy * dy
    if d2 < 90000.0 or m.ox or m.oy:          # the player is in his way: he steps aside, as much as he needs to, and comes back behind him.  Who has stepped aside and stands stays there
        if m.st != STAND:
            a = yaw / R2D; c = math.cos(a); s = math.sin(a); al = abs(dx * c + dy * s); la = dy * c - dx * s; o = 0.0
            if d2 > 90000.0: m.side = 0.0
            elif al < 250.0 and abs(la) < ROOM:
                if not m.side: m.side = -1.0 if la > 0.0 else 1.0
                f = min(1.0, (250.0 - al) / 130.0); o = m.side * max(0.0, ROOM + m.side * la) * f * f * (3.0 - 2.0 * f)
            ex = -s * o - m.ox; ey = c * o - m.oy; q = math.sqrt(ex * ex + ey * ey); far = 1e3 if m.tm is None else ASIDE * min(.1, max(0.0, t - m.tm))
            if q > far: ex *= far / q; ey *= far / q
            m.ox += ex; m.oy += ey
            if d2 < 62500.0:
                ex = m.ox - dx; ey = m.oy - dy; q = math.sqrt(ex * ex + ey * ey)
                if 1.0 < q < CLOSE: q = min(CLOSE - q, 1.4 * far) / q; m.ox += ex * q; m.oy += ey * q
            if -.01 < m.ox < .01 and -.01 < m.oy < .01: m.ox = m.oy = 0.0
        x += m.ox; y += m.oy
    m.tm = t
    if t > m.ra:          # something stands in his way: he goes round it
        if t > m.rb: _round(m, S['now'], t)
        if t > m.ra: f = (t - m.ra) / (m.rb - m.ra); f = m.r0 + (m.r1 - m.r0) * f * f * (3.0 - 2.0 * f); a = yaw / R2D; x -= math.sin(a) * f; y += math.cos(a) * f
    m.wx = x; m.wy = y; m.c.set_world_location_and_rotation(unreal.Vector(x, y, m.z + m.vz * (t - m.tz)), unreal.Rotator(0.0, 0.0, yaw + FRONT), False, True)
def _round(m, R, t):
    """how he goes round the next thing in his way: from second ra to rb he moves from r0 to r1 cm to the right"""
    m.ra = m.rb = 1e9
    if R is None or 'round' not in R or m.i < 0: return
    b0, bt, bh = R['round']; a = b0[m.i]; e = b0[m.i + 1]
    if e - a < 2 or t * 16.0 >= bt[e - 1]: return
    j = bisect.bisect_right(bt, t * 16.0, a, e)
    if j == a: m.ra = bt[a] / 16.0; m.rb = m.ra + 1e-3; m.r0 = m.r1 = 0.0; return          # not yet
    m.ra = bt[j - 1] / 16.0; m.rb = bt[j] / 16.0; m.r0 = float(bh[j - 1]); m.r1 = float(bh[j])


# ------------------------------------------------------------------ who can be seen
def _front(x, y):
    """is it in front of the player?"""
    g = S['g']
    if g is None: return True
    dx = x - S['px']; dy = y - S['py']; return dx * g[0] + dy * g[1] > SEEN * math.sqrt(dx * dx + dy * dy) or dx * dx + dy * dy < 40000.0
def _covered(w, p, x, y, z):
    """stands something between the player's eyes and him: his head, his hips, both shoulders and his feet?"""
    e = unreal.Vector(S['px'], S['py'], S['pz']); dx = x - S['px']; dy = y - S['py']; d = 28.0 / max(1.0, math.sqrt(dx * dx + dy * dy)); dx, dy = -dy * d, dx * d
    for o, h in ((0.0, 165.0), (0.0, 100.0), (1.0, 140.0), (-1.0, 140.0), (0.0, 40.0)):          # mostly the first one says no
        S['rays'] += 1; q = unreal.SystemLibrary.line_trace_single(w, e, unreal.Vector(x + dx * o, y + dy * o, z + h), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [p], unreal.DrawDebugTrace.NONE, True)
        if not q: return False
        c = q.to_tuple()[10]
        try: n = c.get_editor_property('static_mesh').get_name().lower() if c else ''
        except Exception: n = ''
        if 'glass' in n or 'window' in n: return False          # one sees through it
    return True
def _unseen(w, p, x, y, z): return not _front(x, y) or _covered(w, p, x, y, z)


# ------------------------------------------------------------------ the actors
def _pool(w):
    """{figure: [actor, component]} of those that stand ready, and their movements"""
    f = _find_file('walkers_assets.json'); J = json.load(open(f, encoding='utf-8')) if f else {}; P = {}; An = {}
    for a in unreal.GameplayStatics.get_all_actors_of_class_with_tag(w, unreal.SkeletalMeshActor, TAG):
        n = next((str(t) for t in a.get_editor_property('tags') if str(t) in FIGURES), None)
        if n and n in J: c = a.get_editor_property('skeletal_mesh_component'); P.setdefault(n, []).append((a, c))
    for n in P: An[n] = {k: (unreal.load_asset(v['path']), v['seconds'], v.get('metres', 0.0) * 100.0) for k, v in J[n]['moves'].items()}
    bad = [n for n in An if any(v[0] is None for v in An[n].values()) or not {'walk', 'stand'} <= set(An[n])]
    for n in bad: P.pop(n); An.pop(n)
    if bad: _tell('moves', 'movements missing for %s' % ', '.join(bad))
    return dict(free=P, moves=An, all=sum(map(len, P.values())))
def _take(fig):
    """a free actor: of this figure, else of the one that walks most like it -> (figure, actor, component) or None"""
    F = S['pool']['free']
    if F.get(fig): return (fig, *F[fig].pop())
    M = S['pool']['moves']; w = M.get(fig, {}).get('walk'); v = w[2] / w[1] if w else 130.0; n = min((q for q in F if F[q]), key=lambda q: abs(M[q]['walk'][2] / M[q]['walk'][1] - v), default=None); return (n, *F[n].pop()) if n else None
def _hide(m):
    m.a.set_actor_hidden_in_game(True); m.c.set_component_tick_enabled(False); m.c.set_world_location_and_rotation(unreal.Vector(0.0, 0.0, HIDE_Z), unreal.Rotator(0.0, 0.0, 0.0), False, True); S['pool']['free'][m.fig].append((m.a, m.c))
def _new(i, fig, sc):
    q = _take(fig)
    if q is None: return None
    m = Man(); m.i = i; m.fig, m.a, m.c = q; m.an = S['pool']['moves'][m.fig]; m.own = m.fig == fig; m.st = None; m.rate = 1.0; m.side = m.ox = m.oy = 0.0; m.tm = None; m.done = False; m.n = S['frame'] + i; m.every = 1; m.d2 = 0.0; m.vz = 0.0; m.sc = sc; m.last = 0; m.ra = m.rb = m.back = m.ends = 1e9; m.a.set_actor_scale3d(unreal.Vector(sc, sc, sc)); return m
def _show(R, i, t, w, p, sure=True):
    """person i is in the picture from now on.  not sure: looks once more from where he really stands whether the player can see him; if so, not yet"""
    k = R['ki'][i]; m = _new(i, R['head']['figures'][R['fig'][i]], R['tall'][i] / 100.0)
    if m is None: return None
    m.last = R['k0'][i + 1] - 1; S['now'] = R; _round(m, R, t); Z = R['Z']; _piece(m, R, k, t); u = t - m.t0; f = u / (m.t1 - m.t0); z = Z[k] + (Z[k + 1] - Z[k]) * f if Z else 0.0; g = _ground(w, p, m.x + m.vx * u, m.y + m.vy * u, z, 100.0); m.z = g if g is not None and abs(g - z) < 120.0 else z; m.tz = t; m.next = t; _move(m, t)
    if not sure and not _unseen(w, p, m.wx, m.wy, m.z): _hide(m); return None
    m.c.set_component_tick_enabled(True); m.a.set_actor_hidden_in_game(False); S['shown'][i] = m; return m
def _end(m, R, t, w, p, doors):
    """his way is over: in at the door of a bus, or he stands there until nobody sees him"""
    if doors and R['door'][m.i] & 2 and not m.done: return True
    if not m.done:
        m.done = True; u = m.t1 - m.t0; m.x += m.vx * u; m.y += m.vy * u; m.yaw += m.va * u; m.vx = m.vy = m.va = 0.0; m.t0 = t; m.t1 = 1e9; m.z += m.vz * (t - m.tz); m.vz = 0.0; m.tz = t; m.next = 1e9
        if m.st != STAND: _film(m, STAND, 0.0, 1.0)
    return False


# ------------------------------------------------------------------ once a picture
def show(what):
    """None: nobody; 'two': two at the bus stop of the Crown Wood shops; 'all': everybody"""
    if what not in (None, 'two', 'all'): raise ValueError("None, 'two' or 'all'")
    S['show'] = what; S['fail'] = 0; S['told'] = set(); _clear(); return what
def share(x): S['share'] = min(1.0, max(0.0, float(x))); return S['share']
def reset(): S.update(world=None, pool=None, shown={}, now=None, label=None, two=None, wait=[], at=None, fail=0, told=set())
def _clear():
    if S['pool']:
        for m in S['shown'].values(): _hide(m)
        for m in S['two'] or (): _hide(m)
    S['shown'] = {}; S['two'] = None; S['wait'] = []; S['open'] = 1.0; S['i'] = 0
def tick(w, p, t=None, label=None, dt=1 / 60, in_step=True):
    """once a picture -> how many people are shown.  in_step: the buses are at the same second as the cars, so that people may get on and off"""
    if S['show'] is None and not S['shown'] and not S['two'] or S['fail'] > 3: return 0
    a = time.perf_counter()
    try: n = _tick(w, p, t, label, dt, in_step)
    except Exception as e:
        S['fail'] += 1; unreal.log_warning('walkers_r1: %r' % (e,)); n = 0
        if S['fail'] > 3: unreal.log_warning('walkers_r1: stopped after four faults')
    q = S['ms']; q[0] += (time.perf_counter() - a) * 1000.0; q[1] += 1; return n
def _tick(w, p, t, label, dt, in_step):
    name = w.get_path_name()
    if S['world'] != name or S['pool'] is None:
        reset(); S['world'] = name; S['pool'] = _pool(w)
        if not S['pool']['all']: S['fail'] = 9; unreal.log_warning('walkers_r1: no "%s" in this map, or walkers_assets.json is missing: bring_in() and prepare() in the editor, then save the map' % LABEL); return 0
    S['frame'] += 1; S['rays'] = 0; q = p.get_actor_location(); S['px'], S['py'], S['pz'] = px, py, _ = q.x, q.y, q.z
    try: y = p.get_control_rotation().yaw / R2D; S['g'] = (math.cos(y), math.sin(y))
    except Exception: S['g'] = None
    at = S['at']; S['at'] = (px, py)
    if at is None or (px - at[0]) ** 2 + (py - at[1]) ** 2 > 16000000.0: S['open'] = 1.0; S['i'] = 0; S['wait'] = []; S['jump'] = True          # he has jumped: for a second people may appear in front of him, too
    elif S['open'] > 0.0: S['open'] -= dt
    if S['show'] == 'two': return _two(w, p)
    R = load(label) if S['show'] == 'all' else None
    if R is not None and R['Z'] is None: _tell('ground' + label, 'nobody at %s: look_over() has to run once in the editor, so that they know where the ground is and who would walk into something' % label); R = None
    T_ = R['T'] if R else 3600.0
    if t is None: S['own'] += dt; t = S['own'] % T_          # without the cars: a clock of its own
    elif t == S.get('given') and S['label'] == label: S['own'] += dt; t = (t + S['own']) % T_          # the cars are switched off (key C) and their clock stands still: people walk on.  When the cars are back, everybody is in step with them again at once
    else: S['given'] = t; S['own'] = 0.0
    jump = S['t'] is not None and not -.5 < t - S['t'] < 3.0; over = jump and R is not None and S['label'] == label and S['t'] > R['T'] - 5.0 and t < 5.0; S['t'] = t
    if S['label'] != label or R is None or jump and not over:          # another time of day, or the clock was moved: as with the cars, all at once
        if S['shown']: _clear()
        S['label'] = label; S['jump'] = True
        if R is None: return 0
    shown = S['shown']
    if over:          # the hour is over and begins again: who can be seen stands still until nobody looks
        for m in list(shown.values()): m.i = -1 - m.i if not m.done else m.i; _end(m, R, t, w, p, False); m.t0 = t; m.tz = t
        S['shown'] = shown = {(j if j < 0 else -1 - j): m for j, m in ((m.i, m) for m in shown.values())}
    gone = []; free = RAYS; S['now'] = R
    for i, m in shown.items():
        if t >= m.t1:
            k = m.k + 1; T = R['t']; u = t * 16.0
            while k < m.last and T[k + 1] <= u: k += 1
            if k >= m.last:
                if _end(m, R, t, w, p, in_step): gone.append(i); continue
            else: R['ki'][i] = k; z = m.z + m.vz * (t - m.tz); m.z = z; m.tz = t; _piece(m, R, k, t)
        m.n += 1
        if m.n % m.every: continue
        if t > m.back: m.back = 1e9; m.c.set_position(min(max(0.0, m.ends - t), m.an['stand'][1]), False); m.c.set_play_rate(-1.0); m.rate = -1.0          # he stands: the film turns back
        if t >= m.next and free > 0: free -= 1; _look_ahead(m, w, p, t)
        elif t > m.next + .5 and m.vz: m.z += m.vz * (t - m.tz); m.tz = t; m.vz = 0.0
        _move(m, t); d = m.d2; m.every = next(e for r, e in EVERY if d < r * r)
    for i in gone: _hide(shown.pop(i))
    # ---- who has gone too far, or has come to the end of his way: one look in a picture
    if S['frame'] % 3 == 0 and shown:
        L = S['far'] = S.get('far') or [i for i, m in shown.items() if m.d2 > AWAY * AWAY or m.done or R['rank'][m.i if m.i >= 0 else -1 - m.i] < int(256 * (1.0 - S['share']))]
        if L:
            i = L.pop(); m = shown.get(i)
            if m is not None and (m.d2 > TINY * TINY or _unseen(w, p, px - m.px, py - m.py, m.z)): _hide(shown.pop(i))
    # ---- who comes near
    _look_round(R, t, w, p, in_step); return len(shown)
def _look_round(R, t, w, p, in_step):
    n = R['n']; rank = R['rank']; out = R['out']; leave = int(256 * (1.0 - S['share'])); shown = S['shown']; px, py = S['px'], S['py']; wait = S['wait']; all_ = S.pop('jump', False); i = S['i']; door = R['door']
    for _ in range(n if all_ else LOOK):
        i = i + 1 if i + 1 < n else 0
        if rank[i] < leave or out[i] or i in shown: continue
        q = _place(R, i, t)
        if q is None: continue
        d = (q[0] - px) ** 2 + (q[1] - py) ** 2
        if d < NEAR * NEAR and len(wait) < 200 and all(j != i for _, j in wait): wait.append((d, i))
    S['i'] = i
    if not wait: return
    if all_: wait.sort()
    tries = len(wait) if all_ or S['open'] > 0.0 else 2
    while tries > 0 and wait:
        tries -= 1; d, i = wait.pop(0)
        if i in shown or rank[i] < leave: continue
        q = _place(R, i, t)
        if q is None or (q[0] - px) ** 2 + (q[1] - py) ** 2 > NEAR * NEAR: continue
        k = R['ki'][i]; z = R['Z'][k]
        if len(shown) >= MOST:
            far = max(shown.values(), key=lambda m: m.d2)
            if far.d2 < d or not _unseen(w, p, px - far.px, py - far.py, far.z): return
            _hide(shown.pop(next(j for j, m in shown.items() if m is far)))
        new = door[i] & 1 and in_step and t * 16.0 - R['t'][R['k0'][i]] < 24.0          # he has just come out of a bus
        if S['open'] > 0.0 or new or _unseen(w, p, q[0], q[1], z): _show(R, i, t, w, p, S['open'] > 0.0 or new)
def _two(w, p):
    """the two at the stop: put there once, and then Unreal does the rest"""
    if S['two'] is None:
        c = CROWN; S['two'] = []; a = c['up'] / R2D; ux, uy = math.cos(a), math.sin(a); figs = list(TWO_FIGURES)
        for along, off, turn in TWO:
            if not figs: break
            x = c['spot'][0] + ux * along - uy * off; y = c['spot'][1] + uy * along + ux * off; z = _ground(w, p, x, y, c['z'], 120.0)          # (up the road he has the carriageway on his left: away from it is to the right)
            if z is None or abs(z - c['z']) > 60.0 or not _free(w, p, x, y, z): continue
            m = _new(len(S['two']), figs.pop(0), 1.0)
            if m is None: continue
            _film(m, STAND, 11.0 * len(S['two']), 1.0); m.c.set_world_location_and_rotation(unreal.Vector(x, y, z), unreal.Rotator(0.0, 0.0, c['up'] + turn + FRONT), False, True); m.c.set_component_tick_enabled(True); m.a.set_actor_hidden_in_game(False); S['two'].append(m)
        if figs: _tell('two', 'only %d of the two found room at the stop: change TWO or CROWN' % len(S['two']))
    return len(S['two'])
def _free(w, p, x, y, z, r=32.0):
    """does nothing stand within r cm of this place?"""
    for h in (45.0, 110.0, 160.0):
        for dx, dy in ((r, 0.0), (0.0, r), (r * .7, r * .7), (r * .7, -r * .7)):
            S['rays'] += 1
            if unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x - dx, y - dy, z + h), unreal.Vector(x + dx, y + dy, z + h), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [p] if p else [], unreal.DrawDebugTrace.NONE, True): return False
    return True
def status():
    R = S['rec'].get(S['label']); n, k = S['ms']; return "walkers_r1: %s%s, %d shown%s, %d actors%s, %.2f ms a picture" % ('off' if S['show'] is None else "show('%s')" % S['show'], ', stopped by faults' if S['fail'] > 3 else '', len(S['shown']) + len(S['two'] or ()), ' of %d at %s (%d left out because something stands in their way)' % (R['n'], S['label'], sum(R['out'])) if R else '', S['pool']['all'] if S['pool'] else 0, '' if not S['told'] else '; ' + '; '.join(sorted(S['told'])), n / max(k, 1))


# ------------------------------------------------------------------ once, in the editor
def _editor():
    if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world(): raise RuntimeError('walkers_r1: stop Play first')
    return unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
def bring_in(people, only=None):
    """UNTESTED in the real editor.  The figures' FBX files as skeletal meshes with their movements, each in a folder of its own under OWN; writes walkers_assets.json beside this script.  people: the folder bench/people of the repository"""
    _editor(); E = unreal.EditorAssetLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); AR = unreal.AssetRegistryHelpers.get_asset_registry(); J = {}; lack = []
    for n in FIGURES:
        if only and n not in only: continue
        src = os.path.join(people, 'rocketbox' if n.startswith('rb_') else 'r2', 'out', 'fbx'); D = '%s/%s' % (OWN, n); f = os.path.join(src, 'SK_Walker_%s.fbx' % n); info = json.load(open(os.path.join(src, 'walk.json')))[n]
        if not E.does_asset_exist('%s/SK_Walker_%s' % (D, n)):
            ui = unreal.FbxImportUI()
            for k, v in (('import_mesh', True), ('import_as_skeletal', True), ('import_materials', False), ('import_textures', False), ('import_animations', True), ('create_physics_asset', False), ('automated_import_should_detect_type', False), ('mesh_type_to_import', unreal.FBXImportType.FBXIT_SKELETAL_MESH)):
                try: ui.set_editor_property(k, v)
                except Exception as e: print('walkers_r1: could not set %s: %s' % (k, str(e)[:80]))
            t = unreal.AssetImportTask(); [t.set_editor_property(k, v) for k, v in (('filename', f), ('destination_path', D), ('destination_name', 'SK_Walker_' + n), ('automated', True), ('save', True), ('replace_existing', False), ('options', ui))]; AT.import_asset_tasks([t])
        M = {}; mesh = None; AR.scan_paths_synchronous([D], True)
        for a in AR.get_assets_by_path(D, True) or []:
            q = str(a.package_name); o = unreal.load_asset(q); last = q.split('/')[-1].lower().rstrip('0123456789_')
            if isinstance(o, unreal.SkeletalMesh): mesh = q
            elif isinstance(o, unreal.AnimSequence):
                k = next((k for k in NAMES if last.endswith(k)), None)
                if k: M[k] = dict(path=q, seconds=round(float(o.get_play_length()), 4))
        want = {'walk', 'stand'} | (set(info.get('moves', ())) & set(NAMES))
        if mesh is None or not want <= set(M): lack.append('%s: %s' % (n, 'no mesh' if mesh is None else 'no ' + ', '.join(sorted(want - set(M))))); continue
        if abs(M['walk']['seconds'] - info['seconds']) > .08: lack.append('%s: one step lasts %.2f s instead of %.2f' % (n, M['walk']['seconds'], info['seconds']))
        M['walk']['metres'] = info['stride']; J[n] = dict(mesh=mesh, moves=M)
    f = os.path.join(HERE, 'walkers_assets.json'); old = json.load(open(f, encoding='utf-8')) if os.path.isfile(f) else {}; old.update(J); json.dump(old, open(f, 'w', encoding='utf-8'), indent=1); print('walkers_r1: %d figures are there, walkers_assets.json is written%s' % (len(J), '; NOT RIGHT: ' + '; '.join(lack) if lack else '')); return not lack
def prepare(again=False):
    """UNTESTED in the real editor.  Puts the hidden actors into the map.  Then save the map"""
    eas = _editor(); there = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(LABEL)]
    if there and not again: print('walkers_r1: %d of them are in the map already (prepare(again=True) makes them anew)' % len(there)); return len(there)
    [eas.destroy_actor(a) for a in there]; J = json.load(open(os.path.join(HERE, 'walkers_assets.json'), encoding='utf-8')); n = 0
    for fig, k in FIGURES.items():
        if fig not in J: print('walkers_r1: %s is missing' % fig); continue
        mesh = unreal.load_asset(J[fig]['mesh']); stand = unreal.load_asset(J[fig]['moves']['stand']['path'])
        for _ in range(k):
            n += 1; a = eas.spawn_actor_from_object(mesh, unreal.Vector(0.0, 0.0, HIDE_Z), unreal.Rotator(0.0, 0.0, 0.0)); a.set_actor_label('%s %02d %s' % (LABEL, n, fig)); a.set_folder_path(FOLDER); a.set_editor_property('is_spatially_loaded', False); a.set_editor_property('tags', [TAG, fig]); a.set_actor_hidden_in_game(True); c = a.get_editor_property('skeletal_mesh_component'); c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); c.play_animation(stand, True)
            for q, v in (('visibility_based_anim_tick_option', unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE), ('enable_update_rate_optimizations', True), ('generate_overlap_events', False), ('can_ever_affect_navigation', False)):
                try: c.set_editor_property(q, v)
                except Exception as e: print('walkers_r1: could not set %s: %s' % (q, str(e)[:80]))
    print('walkers_r1: %d actors stand ready and hidden; save the map now' % n); return n          # (ALWAYS_TICK_POSE: their steps go on while he looks the other way, or their feet would be out of step when he looks back; the bones are only moved for who is in the picture)
def unprepare():
    eas = _editor(); L = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(LABEL)]; [eas.destroy_actor(a) for a in L]; print('walkers_r1: %d actors taken out; save the map' % len(L)); return len(L)


# ------------------------------------------------------------------ once, in the editor: the ground, and what stands in the way
"""After the pattern of walk_all.py, which has walked every path of this map: from step to step, each time a little over the last ground, so that one stays under a bridge.
Every place (25 cm) is looked at only once, however many come by.  Whoever would walk into something goes round it, up to 1 m to the side; who can't, or has no ground under him, is left out of the game.
All such places stand in walkers_blocked.json (push it to GitHub: the ways can then be made anew round them)."""
CELL = 25.0; BODY = 26.0          # cm
ROUND = (30.0, -30.0, 45.0, -45.0, 60.0, -60.0, 75.0, -75.0, 90.0, -90.0, 105.0, -105.0)          # cm to the right or the left that are tried
def _first_grounds(w, x, y, roads):
    """the ground where somebody begins: everything one could stand on at that place (a bridge and what lies under it), the one nearest to the height of the next road first"""
    i, j = int(x // 5000), int(y // 5000); near = [q for a in (-1, 0, 1) for b in (-1, 0, 1) for q in roads.get((i + a, j + b), ())]; z0 = min(near, key=lambda q: (q[0] - x) ** 2 + (q[1] - y) ** 2)[2] if near else 7600.0; L = []; top = z0 + (2500.0 if near else 7000.0)          # (the town lies between 40 and 130 m)
    for _ in range(12):
        h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, top), unreal.Vector(x, y, z0 - 4000.0), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
        if not h: break
        q = h.to_tuple(); g = q[5].z; top = g - 45.0
        if q[7].z > .5 and all(abs(g - p) > 50.0 for p in L): L.append(g)
    return sorted(L, key=lambda g: abs(g - z0))
def _spot(w, x, y, z, done):
    """(height of the ground, what stands there or '') at a place whose neighbour lies at z"""
    c = (int(x // CELL), int(y // CELL)); cells = done['cells']; q = z / 200.0; e = cells.get((*c, int(q))) or cells.get((*c, int(q + .5))) or cells.get((*c, int(q - .5)))
    if e is not None: return e
    g = _ground(w, None, x, y, z, 110.0, 250.0); done['n'] += 1
    if g is None: return None
    x2, y2 = (c[0] + .5) * CELL, (c[1] + .5) * CELL; q = unreal.SystemLibrary.sphere_trace_single(w, unreal.Vector(x2, y2, g + 65.0), unreal.Vector(x2, y2, g + 150.0), BODY, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)          # a ball as wide as he is, from his knees up to his head
    e = cells[(*c, int(g / 200.0))] = (g, _name(q.to_tuple()[10]) if q else ''); return e
def _over(w, label, done, out):
    """a generator: all the places of one recording"""
    R = load(label); n = R['n']; X, Y, T, K = R['X'], R['Y'], R['t'], R['k0']; Z = array.array('f', bytes(4 * K[n])); bad = bytearray(n); net = _find_file('traffic_net.bin'); roads = {}; B0 = array.array('I', [0]); BT, BH = array.array('H'), array.array('b'); rounds = 0          # BT, BH: when (16ths of a second) he is how far to the right of his way (cm)
    if net:
        h, A = _unpack(net, b'BRKTNET1'); P = A['pts']
        for q in range(0, len(P) - 2, 3 * 9): roads.setdefault((int(P[q] // 5000), int(P[q + 1] // 5000)), []).append((P[q], P[q + 1], P[q + 2]))
    def note(x, y, what): q = out.setdefault('%d %d' % (x // 50, y // 50), [round(x), round(y), what, 0]); q[3] += 1
    for i in range(n):
        a, b = K[i], K[i + 1]; seen = done['n']; first = None
        for z in _first_grounds(w, X[a], Y[a], roads) or [None]:          # who begins under a bridge: if he would fall off it, he was under it
            x, y = X[a], Y[a]; L = []; W_ = []; notes = []; c = s = 0.0; fell = z is None          # L: what is in his way: [first sample, last one]; W_: samples (16ths of a second, x, y, cos, sin, ground)
            if fell: notes.append((x, y, 'no ground'))
            for k in range(a, b):
                if fell: break
                x1, y1 = X[k], Y[k]; d = math.hypot(x1 - x, y1 - y); m = max(1, int(d / CELL + .99)); t0 = T[k - 1] if k > a else T[a]; dt = T[k] - t0
                if d > 1.0: c, s = (x1 - x) / d, (y1 - y) / d
                for q in range(1, m + 1):
                    u = x + (x1 - x) * q / m; v = y + (y1 - y) * q / m; e = _spot(w, u, v, z, done)
                    if e is None or abs(e[0] - z) > 60.0: fell = True; notes.append((u, v, 'no ground' if e is None else 'a step of %d cm' % (e[0] - z))); break
                    z = e[0]; W_.append((t0 + dt * q / m, u, v, c, s, z))
                    if e[1]:
                        notes.append((u, v, e[1])); j = len(W_) - 1
                        if L and j - L[-1][1] < 10: L[-1][1] = j
                        else: L.append([j, j])
                    if done['n'] - seen > 60: seen = done['n']; yield
                Z[k] = z; x, y = x1, y1
            first = first or notes
            if not fell: first = notes; break
        bad[i] = fell; [note(*q) for q in first]
        for j0, j1 in L if not bad[i] else ():          # round it: to the side that is free all along
            P = W_[max(0, j0 - 5):j1 + 6]; h = None
            for o in ROUND:
                if all((lambda e, g: e is not None and not e[1] and abs(e[0] - g) < 20.0)(_spot(w, u - s * o, v + c * o, g, done), g) for _, u, v, c, s, g in P): h = o; break
            if h is None: bad[i] = 1; break
            t0, t1 = int(P[0][0]), int(P[-1][0]) + 1; r = int(RAMP * 16); near = len(BT) > B0[-1] and t0 - BT[-2] < 2 * r          # (the next thing comes before he is back: straight from the one side to the other)
            if near: del BT[-1], BH[-1]; t0 = max(t0, BT[-1] + 1); t1 = max(t1, t0 + 1); BT.extend((t0, min(t1, 65534), min(t1 + r, 65535))); BH.extend((int(h), int(h), 0))
            else: BT.extend((max(0, t0 - r), max(1, t0), min(t1, 65534), min(t1 + r, 65535))); BH.extend((0, int(h), int(h), 0))
            rounds += 1
        if bad[i]: del BT[B0[-1]:], BH[B0[-1]:]
        B0.append(len(BT))
        if i % 8 == 0: yield
    A = [['z', 'f', K[n]], ['out', 'B', n], ['b0', 'I', n + 1], ['bt', 'H', len(BT)], ['bh', 'b', len(BH)]]; h = json.dumps(dict(label=label, keys=K[n], people=n, left_out=sum(bad), rounds=rounds, arrays=A)).encode(); f = os.path.join(os.path.dirname(_find_file('walkers_%s.bin' % label)), 'walkers_%s.ground' % label); D = [array.array(q.typecode, q) for q in (Z, B0, BT, BH)]
    if sys.byteorder != 'little': [q.byteswap() for q in D]
    with open(f, 'wb') as q: q.write(b'BRKTGRD1' + struct.pack('<I', len(h)) + h + zlib.compress(D[0].tobytes() + bytes(bad) + b''.join(q.tobytes() for q in D[1:]), 6))
    S['rec'].pop(label, None); done['text'].append('%s: %d of %d people left out, %d times somebody goes round something' % (label, sum(bad), n, rounds))
def _name(c):
    try: return c.get_editor_property('static_mesh').get_name()
    except Exception: return 'something' if c is None else c.get_class().get_name()
def look_over(labels=('0800', '1400', '1730', '2135'), at_once=False):
    """UNTESTED in the real editor.  Looks at every place where somebody will walk.  In slices of .3 s, so that the editor stays alive; progress in the Output Log"""
    _editor(); w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); done = dict(cells={}, n=0, text=[], t=time.time()); out = {}; L = [l for l in labels if _find_file('walkers_%s.bin' % l)]
    def all_():
        for l in L: print('walkers_r1: %s ...' % l); yield from _over(w, l, done, out)
    def end():
        f = os.path.join(HERE, 'walkers_blocked.json'); json.dump(dict(what='places where somebody would have walked into something (Unreal cm: x, y, what, how many people were left out because of it)', places=sorted(out.values(), key=lambda q: -q[3])), open(f, 'w', encoding='utf-8'), indent=0); print('walkers_r1: %d places looked at in %.0f s; %s; %d places with something in the way: %s' % (done['n'], time.time() - done['t'], '; '.join(done['text']), len(out), f))
    G = all_()
    if at_once:
        for _ in G: pass
        end(); return out
    def slice_(dt):
        t = time.time()
        try:
            while time.time() - t < .3: next(G)
        except StopIteration: unreal.unregister_slate_post_tick_callback(S.pop('slate')); end()
        except Exception as e: unreal.unregister_slate_post_tick_callback(S.pop('slate')); print('walkers_r1: look_over stopped: %r' % e)
    S['slate'] = unreal.register_slate_post_tick_callback(slice_); print('walkers_r1: started'); return None
