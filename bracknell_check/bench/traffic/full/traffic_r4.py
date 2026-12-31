"""Moving traffic on the roads of Bracknell and Crowthorne, played back from files (traffic helper, 25 December 2026; crow_moving helper, 26 December: the drawn area is read from the files, so that x and y below 0 (Crowthorne) work and nothing begins or ends at the old edge between the two).
The cars were driven beforehand by a traffic simulation (Eclipse SUMO) on our own carriageways, as many as the Department for Transport counts.
This script only plays them back: plain Python 3.11, standard library only.

In the game (walk_r5's _tick, once per picture):   TRAFFIC.tick(w, p, dt, hour, night)
    w world, p the player's pawn, dt seconds, hour the game's clock (8.0, 17.5 ...), night 0 day .. 1 night (sky_r1's S['night'])
    toggle() / on() / off()   the key C ('cars');   reset() when a new game starts (as ride_r1.reset)
Once in the editor, town map open, not while playing:
    import traffic_r1 as TR; TR.import_parts(); TR.prepare()     then save the map        (TR.unprepare() takes it all out again)
Nothing here was run in the real editor: the calls marked UNTESTED could only be rehearsed with a stand-in.

traffic_r2 (30 December 2026, job 29): the same as traffic_fast.py, but
  - a car whose way is free does exactly what is recorded.  Before, nobody could pull away faster than 2 m/s2: with every start a car fell up to a second behind its clock and stayed there, was looked upon as an obstacle by the
    others, who then fell behind as well; within minutes half of the cars at a big junction were out of time and stood in each other;
  - who was held up (by the player, or by somebody who was) makes up for it: he drives a tenth faster, and where he stood in the recording he only stands if there is a reason now.  He keeps his distance to every car and
    stops at red (stops.json and lights_0800.bin beside the recording; without them, as before, he can't know).

traffic_r3 (31 December 2026, job 31): the same as traffic_r2.py, and the cars stop for the live buses.  near_buses_r1 says where these are; the game runs it once a picture before this script.  A car that comes up behind a bus, or
that would meet one, waits; who has a bus behind him drives on.  He looks ahead: where will the bus be if it goes on driving and turning as now?  A car in time compares that with his own recorded way, so in step with the recording,
where the buses were in the simulation too, nothing changes.  Without near_buses_r1, or when it fails, everything is as in traffic_r2.py, and the log says so once.

traffic_r4 (31 December 2026, job 32): the same as traffic_r3.py, and it can leave cars out, for the fuller roads of bench/traffic/full.  Every car has a rank in the recording (0 to 255); a share of the cars is left out by
leaving out the lowest ranks: evenly over the town and the hour, and in a queue at a light the last ones first, so that no hole opens in it.
    share(0.8)   four fifths of the cars, until told otherwise;   share()   by itself again, as from the start: all cars, and fewer only while this script takes longer than BUDGET ms a picture
Nobody is taken away or put there where the player looks.  A recording without ranks (the other hours) is played as before."""
import os, sys, math, json, zlib, struct, array, time
from bisect import bisect_left, bisect_right
try: import unreal
except ImportError: unreal = None

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = next((d for d in (os.path.join(HERE, 'traffic'), os.path.join(os.path.dirname(HERE), 'traffic'), HERE) if os.path.isfile(os.path.join(d, 'traffic_net.bin'))), os.path.join(HERE, 'traffic'))
KINDS_FILE = next((f for f in (os.path.join(HERE, 'unreal_drive', 'drive_kinds.json'), os.path.join(DATA, 'drive_kinds.json'), os.path.join(HERE, 'drive_kinds.json')) if os.path.isfile(f)), '')
MESHES = '/Game/Bracknell_v3/Vehicles/Drive_20261225_r2'       # body, glass, wheels of the ten kinds (they are there already)
OWN = '/Game/Bracknell_v3/Vehicles/Traffic_20261225_r1'        # drivers and lamp glow of the traffic (import_parts brings them in)
LABEL = 'Live traffic'; FOLDER = 'Town v4/Traffic'; LIGHT = 'T4 traffic headlight '
NEAR = 160                         # so many vehicles are shown at most
FAR = 45000.0                      # cm: only vehicles this near the player
SLOW = 20000.0                     # cm: beyond this a vehicle moves every second picture
HALF = 6100.0                      # cm: beyond this a car no faster than EASY is driven every picture but redrawn every second one ...
EASY = 16.0                        # m/s: ... so that it is drawn at most 27 cm behind at 60 pictures a second
WHEELS = 30000.0                   # cm: beyond this the wheels are not shown (under a fifth of a degree high there)
DRIVER = 9000.0                    # cm: beyond this nobody can see who sits behind the glass
POOL = 10                          # spot lights for the nearest cars after dark
DARK = 0.3                         # night from which lamps are on (as drive_r1)
COLOURS = ('grey', 'dark_grey', 'black', 'blue', 'white', 'silver', 'red', 'green')          # the parked cars' paints: MI_House_cr_paint_<name>
PER_PAINT = 28; PER_KIND = 72      # hidden instances kept ready: of one kind in one colour / of one kind (glass, glow), wheels twice that
DRIVERS = 3                        # variants of the seated driver
TIMES = ('0430', '0540', '0800', '1400', '1730', '2020', '2135', '2210', '2345')
BRAKE = 3.0; HARD = 9.0; PULL = 2.5          # m/s2: braking in good time, braking at once, pulling away again
WITS = 0.8                         # s that a driver needs to see that the car before him brakes
UNSEEN = 15000.0                  # cm: nearer than this and in front of him no car appears out of nothing, and one whose record ends in mid-town stays standing where it is
VIEW = 0.17                       # cosine of the half angle that counts as 'in front of him' (80 degrees each side of where he looks)
GAP = 2.6                          # m a car keeps to the person or car in its way
HEAD = dict(night=1.1, reach=4200.0, cone=(8.0, 30.0), colour=(1.0, .93, .82), shine=.6)          # one cone for both headlamps of a car, strength as drive_r1's (for exposure 6.0)
HIDE_Z = -200000.0
VERSION = 'traffic_r4 for town and Crowthorne, 31 Dec 2026: as traffic_r3 (cars stop for the live buses), and it can leave out a share of the cars'
FASTER = 1.1; CREEP = 8.0         # who is late drives so much faster than recorded; m/s that he drives at most where he crept or stood in the recording and nothing is in his way now
BEHIND = 0.7                      # m more than the outlines need that a late car keeps to the car before it (about 2 m from bumper to bumper)
LATE = 0.25                       # s: who is less behind than this counts as in time for the others
AWAY = 3.0                        # s: who is later than this and out of sight (60 m behind him, 200 m in front of him) goes back to where he would be in time
PATIENCE = 4.0                    # s that late cars wait for each other in a ring before one of them goes
BUS_R = 105.0; BUS = 1.4          # cm: the discs of a bus are taken so big, so that a car gets past it where it got past in the recording; m more than these need that a car keeps to the bus before it (2.3 m from bumper to bumper)
BUS_FAR = 23000.0                 # cm: cars this near the player mind the buses (near_buses_r1 gives those within 220 m of him)
SOON = 6                          # half seconds that a bus is taken to go on turning as now; after that straight on
TURNS = 10                        # pictures: so often each car looks round for buses and ahead (an even number, because far cars are moved every second picture)
ACROSS = 4; TOWARDS = 3           # half seconds that he looks ahead at a bus that crosses his way or comes towards him: where such a bus will be is not known for longer (behind a bus, or before one that stands, he looks as far as he needs to stop)
BUDGET = 2.0; LEAST = 0.5; SPAN = 4.0          # ms a picture that all cars together may take on average; the smallest share of the cars it goes down to by itself; seconds over which it measures before it changes the share
LET = 3.5                         # m/s slower than a bus beside him drives a car whose way runs together with it
R2D = 57.29577951308232

S = globals().get('S') or dict(on=True, net=None, veh=None, label=None, t=0.0, shown={}, comps=None, world=None, scan=[], scan_i=0, cand={}, frame=0, lights=None, lit=[], kinds=None, fail=0, ms=0.0, glow=None, say=0.0, stats={})


# ------------------------------------------------------------------ files
def _read(path, magic):
    b = open(path, 'rb').read()
    if b[:8] != magic: raise RuntimeError('traffic_r1: %s is not a %s file' % (path, magic.decode()))
    n = struct.unpack('<I', b[8:12])[0]; head = json.loads(b[12:12 + n].decode()); raw = zlib.decompress(b[12 + n:]); o = 0; A = {}
    for name, code, count in head['arrays']:
        a = array.array(code); size = a.itemsize * count; a.frombytes(raw[o:o + size]); o += size
        if sys.byteorder != 'little': a.byteswap()
        A[name] = a
    return head, A
def kinds():
    if S['kinds'] is None:
        K = json.load(open(KINDS_FILE, encoding='utf-8'))['kinds']; S['kinds'] = K
        for k in K.values():
            W = k['wheels']; k['_f'] = (W['fl'][0] + W['fr'][0]) / 2.0; k['_r'] = (W['rl'][0] + W['rr'][0]) / 2.0; k['_wb'] = k['_f'] - k['_r']; k['_nose'] = k['box']['x1']; k['_hl'] = k['box']['length'] / 2.0; k['_hw'] = k['box']['width'] / 2.0
    return S['kinds']
def load_net():
    if S['net'] is None: h, A = _read(os.path.join(DATA, 'traffic_net.bin'), b'BRKTNET1'); S['net'] = (A['start'], A['pts'], A['cum'])
    return S['net']
def share(x=None):
    """x: this share of the cars (0.5 = every second one); without x: by itself (all, and fewer only while the script takes too long)"""
    S['fixed'] = None if x is None else min(1.0, max(0.0, float(x)))
    if x is None: S['share'] = 1.0
    S['spent'] = [0.0, 0.0, 0]; return status()
def _leave(ms, dt):
    """how many ranks are left out from the next picture on"""
    q = S.setdefault('spent', [0.0, 0.0, 0]); f = S.get('fixed'); q[0] += ms; q[1] += dt; q[2] += 1
    if q[1] >= SPAN:
        a = q[0] / q[2]; x = S.get('share', 1.0); S['spent'] = [0.0, 0.0, 0]
        if a > BUDGET: x = max(LEAST, x * max(.85, BUDGET / a) - .01)
        elif a < .8 * BUDGET: x = min(1.0, x + .04)
        S['share'] = x
    S['leave'] = int(round(256.0 * (1.0 - (S.get('share', 1.0) if f is None else f))))
def label_for(hour):
    """the data file for the game's clock: the nearest of the nine times"""
    best = min(TIMES, key=lambda q: min(abs(int(q[:2]) + int(q[2:]) / 60.0 - hour), 24.0 - abs(int(q[:2]) + int(q[2:]) / 60.0 - hour))); return best
def load(label):
    h, A = _read(os.path.join(DATA, 'traffic_%s.bin' % label), b'BRKTVEH1'); K = kinds(); names = h['kinds']
    S['veh'] = dict(h=h, A=A, names=names, K=[K[n] for n in names], dt=h['dt'], T=h['seconds'], D=h['lc_blend_m'], cell=h['cell_m'] * 100.0, bucket=h['bucket_s'], nx=h['nx'], ny=h['ny'], nb=h['buckets'], x0=h.get('x0', 0.0) * 100.0, y0=h.get('y0', 0.0) * 100.0,
                    rects=[(a * 100.0 - 300000.0, 300000.0 - d * 100.0, c * 100.0 - 300000.0, 300000.0 - b * 100.0) for a, b, c, d in h.get('rects', [(0.0, 0.0, 5000.0, 7000.0)])]); S['label'] = label          # rects: the drawn parts, Unreal cm (x0, y0, x1, y1)
    S['stops'] = _stops(label); return S['veh']
def _stops(label):
    """the stop lines and what their lights show while this recording runs: ({lane: [(cm, group)]}, first change of each group, steps, states, length of a step); None without the files"""
    f = os.path.join(DATA, 'lights_%s.bin' % label); g = next((q for q in (os.path.join(d, 'stops.json') for d in (DATA, HERE)) if os.path.isfile(q)), None)
    if not g or not os.path.isfile(f): return None
    h, A = _read(f, b'BRKLITE1'); J = json.load(open(g, encoding='utf-8')); num = {q['id']: i for i, q in enumerate(h['groups'])}; of = [num.get(q) for q in J['groups']]
    return {int(l): [(d, of[k]) for d, k in zip(q[::2], q[1::2]) if of[k] is not None] for l, q in J['lanes'].items()}, A['g0'], A['t'], A['c'], h['dt']
def _light(g, t):
    """what group g shows at second t: 0 off, 1 red, 2 red with amber, 3 green, 4 amber"""
    L, g0, st, c, dt = S['stops']; return c[bisect_right(st, int(t / dt), g0[g], g0[g + 1]) - 1]
def _lines(v):
    """the stop lines on the rest of his way: [(metres driven when his nose is there, group)]"""
    A = S['veh']['A']; L = S['stops'][0]; PL = A['pl']; PS = A['ps']; PO = A['po']; out = []
    for k in range(v.pk, v.p1):
        q = L.get(PL[k])
        if q:
            for d, g in q:
                s = PS[k] + d / 100.0 - PO[k] / 50.0
                if PS[k] - .5 <= s and (k + 1 == v.p1 or s < PS[k + 1]) and (not out or s > out[-1][0] + 6.0 or g != out[-1][1]): out.append((s, g))
    return out


# ------------------------------------------------------------------ where a vehicle is
def _lane_pt(l, d):
    """point d cm along lane l (Unreal cm)"""
    START, PTS, CUM = S['net']; a = START[l]; b = START[l + 1]
    if b - a < 2: j = 3 * a; return PTS[j], PTS[j + 1], PTS[j + 2]
    i = bisect_right(CUM, d, a + 1, b - 1); c0 = CUM[i - 1]; c1 = CUM[i]; f = (d - c0) / (c1 - c0) if c1 > c0 else 0.0
    if f < 0.0: f = 0.0
    elif f > 1.0: f = 1.0
    j = 3 * i - 3; x = PTS[j]; y = PTS[j + 1]; z = PTS[j + 2]
    return x + (PTS[j + 3] - x) * f, y + (PTS[j + 4] - y) * f, z + (PTS[j + 5] - z) * f
def _at(v, s, keep=True):
    """the point of vehicle v's path at s metres driven"""
    A = S['veh']['A']; PS = A['ps']; k = v.pk; p1 = v.p1
    while k + 1 < p1 and PS[k + 1] <= s: k += 1
    while k > v.p0 and PS[k] > s: k -= 1
    if keep: v.pk = k
    PL = A['pl']; PO = A['po']; PF = A['pf']; ds = s - PS[k]; x, y, z = _lane_pt(PL[k], PO[k] * 2.0 + ds * 100.0); D = S['veh']['D']
    if PF[k] and k > v.p0:          # he came over from the lane beside: half of the move lies behind the join, and it is over where this piece of lane ends
        Da = PS[k + 1] - PS[k] if k + 1 < p1 else D
        if Da > D: Da = D
        if ds < Da:
            w = 0.5 + ds / (2.0 * Da); w = w * w * (3.0 - 2.0 * w); x2, y2, z2 = _lane_pt(PL[k - 1], PO[k - 1] * 2.0 + (s - PS[k - 1]) * 100.0); x = x2 + (x - x2) * w; y = y2 + (y - y2) * w; z = z2 + (z - z2) * w
    if k + 1 < p1 and PF[k + 1]:
        Db = PS[k + 1] - PS[k]
        if Db > D: Db = D
        if PS[k + 1] - s < Db:
            w = 0.5 - (PS[k + 1] - s) / (2.0 * Db); w = w * w * (3.0 - 2.0 * w); x2, y2, z2 = _lane_pt(PL[k + 1], max(0.0, PO[k + 1] * 2.0 + (s - PS[k + 1]) * 100.0)); x = x + (x2 - x) * w; y = y + (y2 - y) * w; z = z + (z2 - z) * w
    return x, y, z
def _s_at(v, u):
    """metres driven and recorded speed (m/s) at clock u (in steps of dt)"""
    A = S['veh']['A']; KT = A['kt']; KS = A['ks']; k = v.kk; k1 = v.k1 - 2
    while k < k1 and KT[k + 1] <= u: k += 1
    while k > v.k0 and KT[k] > u: k -= 1
    v.kk = k; t0 = KT[k]; t1 = KT[k + 1]; s0 = KS[k]; q = (KS[k + 1] - s0) / (t1 - t0) if t1 > t0 else 0.0
    if u < t0: u = t0
    elif u > t1: u = t1
    return s0 + q * (u - t0), q / S['veh']['dt']
NONE = (1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)          # a stretch that holds no s
def _stretch(v, s):
    """the straight stretch of v's path round s: (from s, to s, point at s0, change per metre, s0); NONE where the path is not straight (a lane change) or beyond a lane's end"""
    A = S['veh']['A']; PS = A['ps']; PF = A['pf']; START, PTS, CUM = S['net']; k = v.pk; p1 = v.p1
    while k + 1 < p1 and PS[k + 1] <= s: k += 1
    while k > v.p0 and PS[k] > s: k -= 1
    l = A['pl'][k]; a = START[l]; b = START[l + 1]
    if b - a < 2: return NONE
    at = PS[k]; off = A['po'][k] * 2.0; d = off + (s - at) * 100.0; i = bisect_right(CUM, d, a + 1, b - 1); c0 = CUM[i - 1]; c1 = CUM[i]
    if c1 <= c0: return NONE
    lo = at + (c0 - off) / 100.0; hi = at + (c1 - off) / 100.0; D = S['veh']['D']
    if lo < at: lo = at
    if k + 1 < p1:
        end = PS[k + 1]
        if end < hi: hi = end
        if PF[k + 1]:
            t = end - (end - at if end - at < D else D)
            if t < hi: hi = t
    if PF[k] and k > v.p0:
        t = at + (PS[k + 1] - at if k + 1 < p1 and PS[k + 1] - at < D else D)
        if t > lo: lo = t
    if not lo <= s < hi: return NONE
    j = 3 * i - 3; x = PTS[j]; y = PTS[j + 1]; z = PTS[j + 2]; m = 100.0 / (c1 - c0)
    return lo, hi, x, y, z, (PTS[j + 3] - x) * m, (PTS[j + 4] - y) * m, (PTS[j + 5] - z) * m, at + (c0 - off) / 100.0
class _P:
    __slots__ = ('p0', 'p1', 'pk')
def _where(p, i, u, A):
    """(x, y, z) of vehicle i at clock u: its record searched by halving (not walked through from its start), all in one go unless it is changing lane there"""
    KT = A['kt']; PS = A['ps']; PF = A['pf']; K0 = A['key0']; PC = A['pc0']; a = K0[i]; b = K0[i + 1]; p0 = PC[i]; p1 = PC[i + 1]
    k = bisect_right(KT, u, a + 1, b - 1) - 1; t0 = KT[k]; t1 = KT[k + 1]; s0 = A['ks'][k]; q = (A['ks'][k + 1] - s0) / (t1 - t0) if t1 > t0 else 0.0
    if u < t0: u = t0
    elif u > t1: u = t1
    s = s0 + q * (u - t0); j = bisect_right(PS, s, p0 + 1, p1) - 1
    if (PF[j] and j > p0) or (j + 1 < p1 and PF[j + 1]): p.p0 = p0; p.p1 = p1; p.pk = j; return _at(p, s)
    return _lane_pt(A['pl'][j], A['po'][j] * 2.0 + (s - PS[j]) * 100.0)
class _V:
    __slots__ = ('fc', 'rc', 'i', 'K', 'kind', 'col', 'k0', 'k1', 'kk', 'p0', 'p1', 'pk', 'lag', 'v', 's', 'x', 'y', 'z', 'yaw', 'cy', 'sy', 'd2', 'slot', 'ws', 'dr', 'gl', 'odd', 'held', 'gone', 'st', 'ps', 'pyaw', 'par', 'new', 'park', 'fl', 'lines', 'wait', 'u', 'lim', 'at', 'by', 'skip', 'bl', 'meet')
def _new(i):
    V = S['veh']; A = V['A']; v = _V(); v.i = i; v.kind = A['kind'][i]; v.K = V['K'][v.kind]; v.col = A['col'][i]; v.k0 = v.kk = A['key0'][i]; v.k1 = A['key0'][i + 1]; v.p0 = v.pk = A['pc0'][i]; v.p1 = A['pc0'][i + 1]
    v.lag = 0.0; v.v = -1.0; v.s = 0.0; v.x = v.y = v.z = 0.0; v.yaw = 0.0; v.cy = 1.0; v.sy = 0.0; v.d2 = 0.0; v.slot = None; v.ws = None; v.dr = None; v.gl = None; v.odd = False; v.held = 0; v.gone = False; v.st = 0.0; v.ps = None; v.pyaw = 0.0; v.par = i & 1; v.new = True; v.park = False; v.lines = None; v.wait = 0.0; v.u = 0.0; v.lim = 0.0; v.at = -99.0; v.by = v.skip = v.bl = v.meet = None; v.fc = v.rc = NONE; f = A.get('fl'); v.fl = f[i] if f else 0
    return v
def _place(v, u, sq=None):
    """works out where the car is (origin as the parked car's: on the road under its middle); False when its record is over. sq: _s_at(v, u) if the caller has it"""
    A = S['veh']['A']; KT = A['kt']
    if u < KT[v.k0] or u > KT[v.k1 - 1]: return False
    s, q = sq or _s_at(v, u); K = v.K; sf = s - (K['_nose'] - K['_f']) / 100.0; wb = K['_wb']; sr = sf - wb / 100.0
    c = v.fc
    if not c[0] <= sf < c[1]: c = v.fc = _stretch(v, sf)
    if c is NONE: fx, fy, fz = _at(v, sf)
    else: lo, hi, x, y, z, kx, ky, kz, s0 = c; t = sf - s0; fx = x + kx * t; fy = y + ky * t; fz = z + kz * t
    c = v.rc
    if not c[0] <= sr < c[1]: c = v.rc = _stretch(v, sr)
    if c is NONE: rx, ry, rz = _at(v, sr, False)
    else: lo, hi, x, y, z, kx, ky, kz, s0 = c; t = sr - s0; rx = x + kx * t; ry = y + ky * t; rz = z + kz * t
    dx = fx - rx; dy = fy - ry; n = math.hypot(dx, dy)
    if n > 1.0: v.cy = dx / n; v.sy = dy / n; v.yaw = math.atan2(dy, dx) * R2D
    a = -K['_r'] / wb; v.x = rx + dx * a; v.y = ry + dy * a; v.z = rz + (fz - rz) * a; v.s = s
    return fz, rz, q, fx, fy, rx, ry


# ------------------------------------------------------------------ once, in the editor
def _editor_only():
    if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world(): raise RuntimeError('traffic_r1: stop Play first')
def _load(path):
    try: return unreal.load_object(None, '%s.%s' % (path, path.split('/')[-1]))
    except Exception: return None
def comp_names():
    """every instanced component of the actor: name -> (mesh path, paint or None, instances)"""
    K = kinds(); C = {}
    for k in K:
        for c in COLOURS: C['body_%s_%s' % (k, c)] = ('%s/SM_Drive_%s_body' % (MESHES, k), c, PER_PAINT)
        C['glass_%s' % k] = ('%s/SM_Drive_%s_glass' % (MESHES, k), None, PER_KIND)
        C['wheel_l_%s' % k] = ('%s/SM_Drive_%s_wheel_l' % (MESHES, k), None, PER_KIND * 2); C['wheel_r_%s' % k] = ('%s/SM_Drive_%s_wheel_r' % (MESHES, k), None, PER_KIND * 2)
        C['glow_%s' % k] = ('%s/SM_Traffic_glow_%s' % (OWN, k), None, PER_KIND)
        for d in range(DRIVERS): C['driver%d_%s' % (d, k)] = ('%s/SM_Traffic_driver%d_%s' % (OWN, d, k), None, PER_KIND // 2)
    return C
def import_parts(town='import_town_into_unreal_2026-12-25_r10', folder=None):
    """UNTESTED in the real editor. Brings the drivers and the lamp glow in (FBX beside this script in traffic_parts/) with the town's own importer, as drive_r1.import_parts does, and makes their three plain materials."""
    import importlib
    _editor_only(); t = importlib.import_module(town); EAL = unreal.EditorAssetLibrary; folder = folder or os.path.join(HERE, 'traffic_parts'); P = json.load(open(os.path.join(folder, 'traffic_parts.json'), encoding='utf-8')); ui = t.fbx_options(True); made = 0
    mats = {n: _material(n, q) for n, q in P['materials'].items()}
    for name, q in sorted(P['parts'].items()):
        path = OWN + '/' + name
        if not EAL.does_asset_exist(path): t.import_fbx(os.path.join(folder, q['file']), OWN, name, ui); made += 1
        sm = unreal.load_asset(path); L = []
        for s in sm.get_editor_property('static_materials'):
            s = s.copy(); m = mats.get(str(s.get_editor_property('material_slot_name')))
            if m: s.set_editor_property('material_interface', m)
            L.append(s)
        sm.set_editor_property('static_materials', L); EAL.save_asset(path, only_if_is_dirty=False)
    print('traffic_r1: %d parts brought in, %d were there' % (made, len(P['parts']) - made)); return made
def _material(name, q):
    """a plain material: one colour, rough; 'glow' = unlit and shining (lamp glass after dark)"""
    path = OWN + '/M_Traffic_' + name; EAL = unreal.EditorAssetLibrary
    if EAL.does_asset_exist(path): return unreal.load_asset(path)
    m = unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_Traffic_' + name, OWN, unreal.Material, unreal.MaterialFactoryNew()); ME = unreal.MaterialEditingLibrary
    c = ME.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0); c.set_editor_property('constant', unreal.LinearColor(q['colour'][0], q['colour'][1], q['colour'][2], 1.0))
    if q.get('glow'):
        m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT); k = ME.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 200); k.set_editor_property('r', float(q['glow'])); mul = ME.create_material_expression(m, unreal.MaterialExpressionMultiply, -200, 100)
        ME.connect_material_expressions(c, '', mul, 'A'); ME.connect_material_expressions(k, '', mul, 'B'); ME.connect_material_property(mul, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    else:
        ME.connect_material_property(c, '', unreal.MaterialProperty.MP_BASE_COLOR); r = ME.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 200); r.set_editor_property('r', float(q.get('rough', .85))); ME.connect_material_property(r, '', unreal.MaterialProperty.MP_ROUGHNESS)
    ME.recompile_material(m); EAL.save_asset(path, only_if_is_dirty=False); return m
def _paints():
    """the parked cars' paints by colour name, the newest town set's"""
    import re
    age = lambda p: (int((re.findall(r'/Houses_town(\d+)', p) or ['0'])[0]), p); M = {}
    for a in unreal.EditorAssetLibrary.list_assets('/Game/Bracknell_v3/Houses', recursive=True, include_folder=False):
        a = str(a).split('.')[0]; n = a.split('/')[-1]
        if n.startswith('MI_House_cr_paint_') and (n[18:] not in M or age(a) > age(M[n[18:]])): M[n[18:]] = a
    return M
def _hidden(): return unreal.Transform(unreal.Vector(0.0, 0.0, HIDE_Z), unreal.Rotator(0.0, 0.0, 0.0), unreal.Vector(1.0, 1.0, 1.0))
def prepare(again=False):
    """UNTESTED in the real editor. One actor 'Live traffic' with an instanced component for every part, kind and paint, all instances hidden under the ground, and POOL spot lights. Call again after a change: what is there stays (again=True makes it anew). Then save the map."""
    _editor_only(); eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    if again: unprepare()
    if any(a.get_actor_label() == LABEL for a in eas.get_all_level_actors()): print('traffic_r1: "%s" is in the map already (prepare(again=True) makes it anew)' % LABEL); return 0
    paints = _paints(); C = comp_names(); miss = sorted({q[0].split('/')[-1] for q in C.values() if _load(q[0]) is None})
    if miss: raise RuntimeError('traffic_r1: not imported yet: %s ...; drive_r1.import_parts() and traffic_r1.import_parts() first' % miss[:6])
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0)); a.set_actor_label(LABEL); a.set_folder_path(FOLDER); a.set_editor_property('is_spatially_loaded', False)
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); root = sds.k2_gather_subobject_data_for_instance(a)[0]; lib = unreal.SubobjectDataBlueprintFunctionLibrary; n = 0; hid = _hidden(); nopaint = set()
    for name, (path, paint, count) in sorted(C.items()):
        h, why = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None))
        c = lib.get_object(sds.k2_find_subobject_data_from_handle(h))
        try: sds.rename_subobject(h, unreal.Text('TR_' + name))
        except Exception as e: print('traffic_r1: a component kept its own name (%s); it is found by its mesh and paint instead' % str(e)[:80])
        c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_static_mesh(_load(path)); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        for k, val in dict(cast_shadow=not name.startswith(('glow', 'driver')), num_custom_data_floats=0).items():
            try: c.set_editor_property(k, val)
            except Exception as e: print('traffic_r1: could not set %s: %s' % (k, str(e)[:80]))
        if paint:
            m = paints.get(paint)
            if m: c.set_material(0, unreal.load_asset(m))          # slot 0 = cr_paint
            else: nopaint.add(paint)
        c.add_instances([hid] * count, False, True); n += count
    for i in range(POOL):
        l = eas.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(600.0 * i, 0.0, 3000.0)); l.set_actor_label(LIGHT + str(i + 1)); l.set_folder_path(FOLDER); l.set_editor_property('is_spatially_loaded', False); c = l.light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_intensity(0.0); c.set_light_color(unreal.LinearColor(HEAD['colour'][0], HEAD['colour'][1], HEAD['colour'][2], 1.0)); c.set_visibility(False)
        for k, val in dict(use_inverse_squared_falloff=False, light_falloff_exponent=2.0, attenuation_radius=HEAD['reach'], outer_cone_angle=HEAD['cone'][1], inner_cone_angle=HEAD['cone'][0], source_radius=6.0, specular_scale=HEAD['shine'], cast_shadows=False, indirect_lighting_intensity=0.0, volumetric_scattering_intensity=0.0).items():
            try: c.set_editor_property(k, val)
            except Exception as e: print('traffic_r1: could not set %s of a light: %s' % (k, str(e)[:100]))
    print('traffic_r1: "%s" with %d components and %d hidden instances, %d spot lights put ready%s; save the map now' % (LABEL, len(C), n, POOL, '; no paint found for %s (those cars keep the mesh\'s own paint)' % sorted(nopaint) if nopaint else '')); return len(C)
def unprepare():
    _editor_only(); eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); n = 0
    for a in eas.get_all_level_actors():
        if a.get_actor_label() == LABEL or a.get_actor_label().startswith(LIGHT): a.destroy_actor(); n += 1
    print('traffic_r1: %d actors taken out' % n); return n


# ------------------------------------------------------------------ in the game: the ready-made parts
class _C:
    __slots__ = ('c', 'tf', 'own', 'cap', 'dirty', 'name')
def _find(w):
    """the actor's components and the lights in the running game: {name: _C}"""
    act = None; L = {}
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
        try: lab = a.get_actor_label()
        except Exception: continue
        if lab == LABEL: act = a
        elif lab.startswith(LIGHT): L[lab] = a
    if act is None: return None
    want = comp_names(); by_mesh = {}
    for n, (path, paint, count) in want.items(): by_mesh[(path.split('/')[-1], 'cr_paint_' + paint if paint else None)] = n
    C = {}; hid = _hidden()
    for c in act.get_components_by_class(unreal.InstancedStaticMeshComponent):
        n = c.get_name(); n = n[3:] if n.startswith('TR_') else None
        if n not in want:
            m = c.get_editor_property('static_mesh'); mn = m.get_name() if m else ''; p = None
            if mn.endswith('_body'):
                try: p = c.get_material(0).get_name(); p = p[p.index('cr_paint_'):]
                except Exception: p = None
            n = by_mesh.get((mn, p))
        if n is None: continue
        q = _C(); q.c = c; q.tf = []; q.own = []; q.cap = c.get_instance_count(); q.dirty = False; q.name = n; C[n] = q
        if q.cap: c.batch_update_instances_transforms(0, [hid] * q.cap, True, True, True)
    S['lights'] = [L[k] for k in sorted(L)]; S['lit'] = [None] * len(S['lights'])
    for l in S['lights']: l.light_component.set_visibility(False)
    return C
def _take(name, v, tf):
    q = S['comps'].get(name)
    if q is None or len(q.tf) >= q.cap: return None
    q.tf.append(tf); q.own.append(v); q.dirty = True; return q
def _give(q, v, attr):
    """frees v's place in component q: the last one moves into it"""
    i = getattr(v, attr)[1]; last = len(q.tf) - 1
    if i != last:
        o = q.own[last]; q.tf[i] = q.tf[last]; q.own[i] = o
        for a in ('slot', 'gl', 'dr'):
            r = getattr(o, a)
            if r is not None and r[0] is q and r[1] == last: setattr(o, a, (q, i))
        if o.ws is not None:
            for k in range(4):
                if o.ws[k][0] is q and o.ws[k][1] == last: o.ws[k] = (q, i)
    q.tf.pop(); q.own.pop(); q.c.update_instance_transform(last, S['hid'], True, True, True); q.dirty = True
def _show(v):
    """takes hidden instances for a vehicle: body in its colour (another colour if those are all on the road), glass, lamp glow"""
    k = S['veh']['names'][v.kind]; tf = S['hid']; q = None
    for c in range(len(COLOURS)):
        q = _take('body_%s_%s' % (k, COLOURS[(v.col + c) % len(COLOURS)]), v, tf)
        if q: break
    if q is None: return False
    v.slot = (q, len(q.tf) - 1); g = _take('glass_%s' % k, v, tf)
    v.gl = [(g, len(g.tf) - 1) if g else None, None]; return True
def _unshow(v):
    if v.slot: _give(v.slot[0], v, 'slot'); v.slot = None
    if v.gl:
        for j in (0, 1):
            r = v.gl[j]
            if r: _drop(r[0], v, r[1])
        v.gl = None
    _no_wheels(v); _no_driver(v)
def _drop(q, v, i):
    """as _give for places kept in lists"""
    last = len(q.tf) - 1
    if i != last:
        o = q.own[last]; q.tf[i] = q.tf[last]; q.own[i] = o; _moved(o, q, last, i)
    q.tf.pop(); q.own.pop(); q.c.update_instance_transform(last, S['hid'], True, True, True); q.dirty = True
def _moved(o, q, old, new):
    if o.gl:
        for j in (0, 1):
            r = o.gl[j]
            if r and r[0] is q and r[1] == old: o.gl[j] = (q, new)
    if o.dr and o.dr[0] is q and o.dr[1] == old: o.dr = (q, new)
    if o.ws:
        for j in range(4):
            r = o.ws[j]
            if r[0] is q and r[1] == old: o.ws[j] = (q, new)
def _no_wheels(v):
    if v.ws:
        for j in range(4):
            r = v.ws[j]; _drop(r[0], v, r[1])          # (the place numbers of the others in v.ws are put right by _moved)
        v.ws = None
def _no_driver(v):
    if v.dr: _drop(v.dr[0], v, v.dr[1]); v.dr = None
def _glow(v, on):
    if on and v.gl[1] is None:
        g = _take('glow_%s' % S['veh']['names'][v.kind], v, S['hid'])
        if g: v.gl[1] = (g, len(g.tf) - 1)
    elif not on and v.gl[1] is not None: r = v.gl[1]; v.gl[1] = None; _drop(r[0], v, r[1])


# ------------------------------------------------------------------ the player in the way
def _player(p):
    """discs that no car may touch: [(x, y, radius cm)]; the walker, or his car (drive_r1) as three discs; and how fast that car goes east and south (m/s)"""
    car = getattr(sys.modules.get('drive_r1'), 'S', {}).get('car') if 'drive_r1' in sys.modules else None
    if car:
        try:
            K = car['K']; yaw = car['yaw'] / R2D; c, s = math.cos(yaw), math.sin(yaw); h = K['box']['length'] / 2.0 - 70.0; r = K['box']['width'] / 2.0 + 15.0
            return [(car['x'] + c * d, car['y'] + s * d, r) for d in (-h, 0.0, h)], c * car.get('v', 0.0), s * car.get('v', 0.0)
        except Exception: pass
    a = p.get_actor_location(); return [(a.x, a.y, 45.0)], 0.0, 0.0
class _B:
    """a bus as the cars see it: near_buses_r1's own object, place, way it points, m/s, how fast it turns (rad/s), discs, where these begin and end along it (cm), and where it will be (worked out when somebody asks)"""
    __slots__ = ('b', 'x', 'y', 'c', 's', 'v', 'w', 'yaw', 'D', 'a', 'e', 'way')
def _buses(dt):
    """the live buses near him and near_buses_r1's question whether a car has to mind one of them; nothing without that script or after a fault of it, and then the cars play as in traffic_r2"""
    N = sys.modules.get('near_buses_r1')
    if N is None:
        if not S.get('alone'): S['alone'] = True; unreal.log_warning('traffic_r1: there is no near_buses_r1 here, so the cars do not see the buses')
        return [], None
    if not S.get('mind', True): return [], None
    try:
        old = S.get('buses') or {}; L = []; new = {}
        for b in N.near():
            q = old.get(id(b))
            if q is None: q = _B(); q.b = b; q.yaw = b.yaw; q.w = 0.0
            d = (b.yaw - q.yaw + 180.0) % 360.0 - 180.0; d = d / R2D / dt if dt > 0.0 and abs(d) < 15.0 else 0.0; q.w += (max(-1.0, min(1.0, d)) - q.w) * min(1.0, 8.0 * dt)
            q.x = b.x; q.y = b.y; q.c = b.c; q.s = b.s; q.v = b.v / 100.0; q.yaw = b.yaw; q.D = [(o[0], o[1], BUS_R) for o in b.discs]; o = b.discs[0]; q.a = (o[0] - q.x) * q.c + (o[1] - q.y) * q.s; o = b.discs[-1]; q.e = (o[0] - q.x) * q.c + (o[1] - q.y) * q.s; q.way = None
            L.append(q); new[id(b)] = q
        S['buses'] = new; return L, N.in_the_way
    except Exception as e: _blind(e); return [], None
def _blind(e): S['mind'] = False; S['buses'] = None; unreal.log_warning('traffic_r1: near_buses_r1 fails, so the cars do not see the buses until the next game: %r' % (e,))
def _in_bus(L, x, y, tail, nose, wide):
    """is the point in one of these buses, or nearer than so many cm to its tail, its nose or its sides?"""
    for q in L:
        dx = x - q.x; dy = y - q.y; m = dx * q.c + dy * q.s
        if q.a - 128.0 - tail < m < q.e + 128.0 + nose and abs(dy * q.c - dx * q.s) < 128.0 + wide: return True
    return False
def _later(q, n):
    """where the bus is n half seconds from now if it drives on and turns as now: (x, y, cos, sin)"""
    L = q.way
    if L is None: L = q.way = [(q.x, q.y, q.c, q.s)]
    while len(L) <= n:
        x, y, c, s = L[-1]; w = q.w if len(L) <= SOON else 0.0
        if abs(w) > .02: a = math.cos(w * .25); b = math.sin(w * .25); m = c * a - s * b; o = s * a + c * b; c = m * a - o * b; s = o * a + m * b
        else: m = c; o = s
        L.append((x + m * q.v * 50.0, y + o * q.v * 50.0, c, s))
    return L[n]
def _foresee(v, u, late, want, L):
    """does he meet one of the buses L if he drives on, in time as recorded, late as fast as he wants, and the bus goes on as now or pulls away?  Looked at twice a second, as far ahead as he needs to stop, less far with one that crosses or comes towards him.
    -> None, or (the discs of that bus at that moment, how fast it goes his way then, whether he is beside it now and has to fall back, the bus)"""
    per = S['veh']['dt']; k = v.kk; top = int(v.v / BRAKE + 4.0); rr = v.K['_hw'] + BUS_R; rr *= rr; s0 = v.s; hit = None; n = int(max(0.0, min((math.hypot(q.x - v.x, q.y - v.y) - 1400.0) / ((v.v + q.v + 3.0) * 50.0) for q in L)))          # before that they cannot be in one place
    L = [(q, top if q.v < .5 or a > .5 else TOWARDS if a < -.5 else ACROSS) for q, a in [(q, v.cy * q.c + v.sy * q.s) for q in L]]
    while n < top and hit is None:
        n += 1; t = .5 * n
        if late: m = v.v * t + .5 * PULL * t * t; m = s0 + (m if m < want * t else want * t)
        else: m = _s_at(v, u + t / per)[0]
        x, y, z = _at(v, m, False); part = 0.0
        while hit is None:
            for q, far in L:
                if n > far: continue
                px, py, c, s = _later(q, n); dx = x - px; dy = y - py; side = dx * s - dy * c; side *= side
                if side >= rr: continue
                al = dx * c + dy * s; d = al - q.e if al > q.e else al - q.a if al < q.a else 0.0
                if d * d + side >= rr: continue
                al -= 60.0 * t * t; d = al - q.e if al > q.e else al - q.a if al < q.a else 0.0          # it may pull away, with 1.2 m/s2
                if d * d + side >= rr: continue
                hit = (q, px, py, c, s, x, y, m); break
            if hit or part: break
            part = v.K['_hl'] / 100.0          # his nose is clear; and his middle?  It counts if he can still stop before that place: otherwise he had better drive on
            if m - 2.0 * part - s0 < v.v * v.v / (2.0 * BRAKE) + .5: break
            m -= part; x, y, z = _at(v, m, False)
    v.kk = k
    if hit is None: return None
    q, px, py, c, s, x, y, m = hit; x0, y0, z = _at(v, m - 2.0, False); d = math.hypot(x - x0, y - y0); same = ((x - x0) * c + (y - y0) * s) / d if d > 1.0 else v.cy * c + v.sy * s; now = (v.x - q.x) * q.c + (v.y - q.y) * q.s; D = []
    for o in q.D: d = (o[0] - q.x) * q.c + (o[1] - q.y) * q.s; D.append((px + c * d, py + s * d, BUS_R))
    return D, q.v * same if same > 0.0 else 0.0, same > .7 and v.cy * q.c + v.sy * q.s > .7 and q.a - 100.0 < now + v.K['_hl'] and now < q.e, q
def _looks(p):
    """unit vector of where he looks (flat)"""
    try: y = p.get_control_rotation().yaw
    except Exception:
        try: y = p.get_actor_rotation().yaw
        except Exception: return None
    return math.cos(y / R2D), math.sin(y / R2D)
def _in_sight(x, y, px, py, look):
    """is the point nearer than UNSEEN and in front of him"""
    dx = x - px; dy = y - py; d2 = dx * dx + dy * dy
    if d2 > UNSEEN * UNSEEN: return False
    return look is None or d2 < 250000.0 or dx * look[0] + dy * look[1] > VIEW * math.sqrt(d2)
def _well_in(x, y, m):
    """is the place at least m cm inside the outer edge of what is drawn"""
    R = S['veh']['rects']
    for u, w in ((-m, 0.0), (m, 0.0), (0.0, -m), (0.0, m)):
        for a, b, c, d in R:
            if a <= x + u <= c and b <= y + w <= d: break
        else: return False
    return True
def _drive(v, m):
    """m metres on along his recorded way -> (his clock in steps when he was there in the recording, metres, recorded speed there); where he stood he has left again; None: his record ends"""
    A = S['veh']['A']; KT = A['kt']; KS = A['ks']; k = v.kk; end = v.k1 - 2; s = v.s + m
    while k > v.k0 and KS[k] > s: k -= 1
    while k < end and KS[k + 1] <= s: k += 1
    v.kk = k; s0 = KS[k]; s1 = KS[k + 1]
    if s >= s1: return None
    q = (s1 - s0) / (KT[k + 1] - KT[k]); return KT[k] + (s - s0) / q, s, q / S['veh']['dt']
def _limit(v):
    """m/s where he crept or stood in the recording: as fast as he was somewhere on the next 60 m, as the bends of the next 15 m allow (3.5 m/s2), and CREEP at most"""
    A = S['veh']['A']; KT = A['kt']; KS = A['ks']; k = v.kk; end = v.k1 - 1; s = v.s; top = 0.0; far = s + 60.0
    while k < end and KS[k] < far:
        q = (KS[k + 1] - KS[k]) / (KT[k + 1] - KT[k]); k += 1
        if q > top: top = q
    top = min(CREEP, top / S['veh']['dt']); x0, y0, z = _at(v, s, False); a0 = None
    for d in (5.0, 10.0, 15.0):
        x, y, z = _at(v, s + d, False); dx = x - x0; dy = y - y0; x0 = x; y0 = y
        if dx * dx + dy * dy < 40000.0: break
        a = math.atan2(dy, dx)
        if a0 is not None:
            t = abs(a - a0); t = 6.2831853 - t if t > 3.1415927 else t
            if t * top * top > 17.5: top = math.sqrt(17.5 / t)
        a0 = a
    return top if top > 2.5 else 2.5
def _gap(v, O, look):
    """metres of free road ahead of v's nose before one of the discs O, and which one (None: nothing in the way within look metres)"""
    hw = v.K['_hw'] + 25.0; s = v.s; d = 0.0; step = 1.5
    # a disc right at the nose counts at once
    c = NONE
    while d <= look:
        at = s + d
        if not c[0] <= at < c[1]: c = _stretch(v, at)
        if c is NONE: x, y, z = _at(v, at, False)
        else: x = c[2] + c[5] * (at - c[8]); y = c[3] + c[6] * (at - c[8])
        free = 1e9
        for n, (ox, oy, r) in enumerate(O):
            rr = r + hw; q = (x - ox) * (x - ox) + (y - oy) * (y - oy)
            if q < rr * rr:          # a little less than the last step, so that he doesn't come nearer in jumps
                lo = max(0.0, d - step); hi = d
                for _ in range(3 if d > 0.0 else 0):
                    m = (lo + hi) * .5; x, y, z = _at(v, s + m, False)
                    if (x - ox) * (x - ox) + (y - oy) * (y - oy) < rr * rr: hi = m
                    else: lo = m
                return lo, n
            f = math.sqrt(q) - rr
            if f < free: free = f
        # a step of the path cannot bring him nearer than about its own length, so the steps that cannot touch are left out (half, to be safe)
        d += step
        for _ in range(int(free / (step * 200.0))): d += step
    return None


# ------------------------------------------------------------------ the tick
def reset():
    """a new game: forget everything of the last one"""
    S.update(shown={}, comps=None, world=None, scan=[], scan_i=0, cand={}, frame=0, lights=None, lit=[], fail=0, t=0.0, glow=None, mind=True, alone=False, buses=None)
def on(): S['on'] = True
def off():
    S['on'] = False; _clear()
def toggle():
    if S['on']: off()
    else: on()
    return S['on']
def _clear():
    for v in list(S['shown'].values()):
        try: _unshow(v)
        except Exception: pass
    S['shown'] = {}; S['cand'] = {}; S['scan'] = []
    for l in S.get('lights') or []:
        try: l.light_component.set_visibility(False)
        except Exception: pass
    S['lit'] = [None] * len(S.get('lights') or [])
def _cells(V, t, px, py):
    """vehicles that touch the squares within FAR of the player in this stretch of time"""
    A = V['A']; cs = A['cs']; cv = A['cv']; cell = V['cell']; nx = V['nx']; ny = V['ny']; b = int(t // V['bucket']) % V['nb']; x = px + 300000.0 - V['x0']; y = 300000.0 - py - V['y0']          # cm from the corner of the box round everything drawn
    i0 = max(0, int((x - FAR) // cell)); i1 = min(nx - 1, int((x + FAR) // cell)); j0 = max(0, int((y - FAR) // cell)); j1 = min(ny - 1, int((y + FAR) // cell)); out = set()
    for j in range(j0, j1 + 1):
        base = (b * ny + j) * nx
        for i in range(i0, i1 + 1): out.update(cv[cs[base + i]:cs[base + i + 1]])
    return out
def tick(w, p, dt, hour=8.0, night=0.0):
    """once per picture. Returns the number of vehicles shown."""
    if not S['on']: return 0
    if S['fail'] > 3: return 0
    try: return _tick(w, p, dt, hour, night)
    except Exception as e:
        S['fail'] += 1; unreal.log_warning('traffic_r1: %r' % (e,))
        if S['fail'] > 3: unreal.log_warning('traffic_r1: stopped after four faults')
        return 0
def _tick(w, p, dt, hour, night):
    t_in = time.perf_counter(); name = w.get_path_name() if hasattr(w, 'get_path_name') else str(w)
    if S['comps'] is None or S['world'] != name:
        S['world'] = name; load_net(); S['hid'] = _hidden(); S['shown'] = {}; S['cand'] = {}; S['scan'] = []; S['comps'] = _find(w) or {}
        if not S['comps']: S['fail'] = 9; unreal.log_warning('traffic_r1: no actor "%s" in this map: run prepare() in the editor and save' % LABEL); return 0
    lab = label_for(hour)
    if S['label'] != lab or S['veh'] is None: _clear(); load(lab); S['t'] = 0.0
    V = S['veh']; S['t'] += dt; S['frame'] += 1; fr = S['frame']; RK = V['A'].get('rank'); out_ = S.get('leave', 0) if RK else 0          # out_: whose rank is lower isn't shown
    if S['t'] >= V['T']: S['t'] -= V['T']; _clear()          # the recording begins again
    look = _looks(p)
    T = S['t']; idt = 1.0 / V['dt']; a = p.get_actor_location(); px, py = a.x, a.y; shown = S['shown']; O, pvx, pvy = _player(p); BN, minds = _buses(dt); dark = night > DARK
    if BN and len(O) == 1 and _in_bus(BN, px, py, 10.0, 10.0, 10.0): O = []          # he rides in it: the bus is in the way, not he
    q = S.get('at'); S['at'] = (px, py)
    if q and (px - q[0]) ** 2 + (py - q[1]) ** 2 > 16000000.0: S['open'] = 1.0; S['scan'] = []; S['cand'] = {}          # he has jumped (more than 40 m in a picture): for a second cars may appear in front of him too
    elif not shown: S['open'] = 1.0          # as when the recording begins
    elif S['open'] > 0.0: S['open'] -= dt
    # ---- who is near: a few candidates each picture, the list of squares anew twice a second
    if not S['scan']:
        if S['cand'] or not shown:
            edge = 6000.0; near = sorted(((d[0], i) for i, d in S['cand'].items() if d[0] < FAR * FAR and not (S['open'] <= 0.0 and _in_sight(d[1], d[2], px, py, look) and _well_in(d[1], d[2], edge))), key=lambda q: q[0])          # nobody appears out of nothing in front of him (except where the town ends)
            room = NEAR - len(shown)
            if room < len(near):          # full: the furthest of those shown make way for nearer ones
                far = sorted(shown.values(), key=lambda v: -v.d2)
                for v in far:
                    if room >= len(near) or not near or v.d2 <= near[min(len(near), NEAR) - 1][0] or v.lag > 0.0: break
                    _unshow(v); del shown[v.i]; room += 1
            late = [(v.x, v.y) for v in shown.values() if v.lag > LATE]
            for d, i in near[:max(0, room)]:
                x, y, z = _where(_P(), i, T * idt, V['A'])          # where he is now, not when he was found
                if (x - px) ** 2 + (y - py) ** 2 < (640000.0 if S['open'] > 0.0 else 6250000.0) or S['open'] <= 0.0 and _in_sight(x, y, px, py, look) and _well_in(x, y, edge): continue          # nor right beside him
                if late and any((x - a_) ** 2 + (y - b_) ** 2 < 490000.0 for a_, b_ in late): continue          # somebody late stands where he would be now
                if BN and _in_bus(BN, x, y, 230.0, 450.0, 80.0): continue          # or a bus (x, y is his nose)
                v = _new(i)
                if _show(v): shown[i] = v
        S['cand'] = {}; S['scan'] = [i for i in _cells(V, T, px, py) if i not in shown and (not out_ or RK[i] >= out_)]; S['scan_i'] = 0
    sc = S['scan']; k = S['scan_i']; n = min(len(sc), k + (48 if shown else 4000)); A = V['A']; KT = A['kt']; K0 = A['key0']; u = T * idt; scratch = _P()
    while k < n:
        i = sc[k]; k += 1
        if KT[K0[i]] <= u <= KT[K0[i + 1] - 1]:
            x, y, z = _where(scratch, i, u, A); S['cand'][i] = ((x - px) * (x - px) + (y - py) * (y - py), x, y)
    S['scan_i'] = k
    if k >= len(sc): S['scan'] = []
    # ---- things in the way: the player, and every car that is late; who is late himself has to mind all the others as well, for they are not where they were in the recording when he came by
    place = lambda v: v.x
    odd = sorted((v for v in shown.values() if v.lag > LATE and not v.park), key=place); oddx = [v.x for v in odd]; every = sorted((v for v in shown.values() if not v.park), key=place) if odd else odd; everyx = [v.x for v in every]
    V3 = unreal.Vector; R3 = unreal.Rotator; TF = unreal.Transform; one = S.get('one') or V3(1.0, 1.0, 1.0); S['one'] = one; gone = []; par = fr & 1; cos = math.cos; sin = math.sin; KT = V['A']['kt']; KS = V['A']['ks']; per = V['dt']; stops = S.get('stops')
    for v in shown.values():
        if v.park:          # his record is over: he stands where he is until nobody looks
            if not _in_sight(v.x, v.y, px, py, look): gone.append(v)
            continue
        if v.d2 > 1.44 * FAR * FAR: gone.append(v); continue          # he comes again when he is near again
        if (v.lag > AWAY or out_ and RK[v.i] < out_) and v.d2 > 36000000.0 and (v.d2 > SLOW * SLOW or look and (v.x - px) * look[0] + (v.y - py) * look[1] < VIEW * math.sqrt(v.d2)): gone.append(v); continue          # so that no jam grows where nobody sees it; and who is to be left out goes when nobody looks
        if v.d2 > SLOW * SLOW and v.par != par and not v.new: continue
        step = dt * (2.0 if v.d2 > SLOW * SLOW and not v.new else 1.0)
        if v.new:
            r = _place(v, u)
            if r is False: gone.append(v); continue
            v.v = r[2]; dx = v.x - px; dy = v.y - py; v.d2 = dx * dx + dy * dy
        d2 = v.d2; k = v.kk; t0 = KT[k]; t1 = KT[k + 1]; lag = v.lag
        if lag > 0.0:          # late: a tenth faster than he was at this place, and where he crept or stood as fast as the bend allows
            want = (KS[k + 1] - KS[k]) / (t1 - t0) / per * FASTER
            if want < CREEP:
                if abs(v.s - v.at) > 3.0: v.lim = _limit(v); v.at = v.s
                if v.lim > want: want = v.lim
        else:
            if t0 <= u < t1: s0 = KS[k]; q = (KS[k + 1] - s0) / (t1 - t0); sq = (s0 + q * (u - t0), q / per)          # (as _s_at, without the call: nearly always)
            else: sq = _s_at(v, u)
            want = q = sq[1]
        held = 0; by = None
        if BN:          # which buses does he have to mind, and will he meet one?
            if (fr + v.i) % TURNS == 0 or v.new:
                v.bl = v.meet = None
                if d2 < BUS_FAR * BUS_FAR:
                    for b in BN:
                        ddx = b.x - v.x; ddy = b.y - v.y; x = (v.v + b.v) * (v.v / (2.0 * BRAKE) + 2.0) * 100.0 + 1500.0
                        if ddx * ddx + ddy * ddy < x * x:
                            try: x = minds(b.b, v.x, v.y, v.cy, v.sy)
                            except Exception as e: _blind(e); BN = []; v.bl = None; break
                            if x: v.bl = [b] if v.bl is None else v.bl + [b]
                    if v.bl: v.meet = _foresee(v, u, lag > 0.0, want, v.bl)
        elif v.bl is not None: v.bl = v.meet = None
        if odd or d2 < 15000.0 * 15000.0 or v.bl:          # (the gap is looked for from where the car was a picture ago)
            ahead = v.v * v.v / (2.0 * BRAKE) + GAP + 6.0; reach = (ahead + 8.0) * 100.0; vx = v.x; vy = v.y; vc = v.cy; vs = v.sy; r2 = reach * reach          # ('look' is where he looks; the mix-up stopped the cars after eight seconds, 25 Dec, 22:40)
            Os = [] if d2 > 40000.0 * 40000.0 else [o for o in O if (o[0] - vx) ** 2 + (o[1] - vy) ** 2 < r2 and ((o[0] - vx) * vc + (o[1] - vy) * vs > -150.0)]; n0 = len(Os); who = []; fall = None
            if odd:
                L, X = (every, everyx) if lag > LATE else (odd, oddx)
                for o in L[bisect_left(X, vx - reach - 500.0):bisect_right(X, vx + reach + 500.0)]:          # (5 m spare: they move on while this picture is worked out)
                    ddx = o.x - vx; ddy = o.y - vy
                    if ddx * ddx + ddy * ddy >= r2 or o is v or o is v.skip or ddx * vc + ddy * vs <= 0.0: continue
                    same = o.cy * vc + o.sy * vs
                    if same < -.5: continue          # he comes the other way: they pass each other as recorded
                    if same > .5 and ddx * vc + ddy * vs < v.K['_hl'] + o.K['_hl'] - 30.0:          # beside him: where two lanes run together the one whose middle is behind falls back
                        wide = v.K['_hw'] + o.K['_hw'] - 35.0; side = abs(ddy * vc - ddx * vs)
                        if side < wide: fall = o
                        elif side < wide + 150.0:
                            for far in (3.0, 6.0):
                                e = _at(v, v.s + far, False); f = _at(o, o.s + far, False)
                                if abs((f[1] - e[1]) * vc - (f[0] - e[0]) * vs) < wide: fall = o; break
                    hl = o.K['_hl'] - 80.0; Os.append((o.x - o.cy * hl, o.y - o.sy * hl, 95.0)); Os.append((o.x, o.y, 95.0)); same = o.v * same if same > 0.0 else 0.0; who += ((o, same, BEHIND), (o, same, BEHIND))
                    if same < .7 * o.v: Os.append((o.x + o.cy * hl, o.y + o.sy * hl, 95.0)); who.append((o, same, BEHIND))
            m = v.meet
            if m is not None:          # he would meet a bus: he stops before the place where it will be then, or falls back if he is beside it
                if m[2]:
                    w_ = max(0.0, m[1] - LET)
                    if w_ < want: want = w_; held = 1
                else: Os += m[0]; who += [(None, m[1], BUS)] * len(m[0])
            if v.bl and lag > 0.0:          # who is late keeps his distance to where the bus is now, too
                for b in v.bl:
                    same = b.v * (b.c * vc + b.s * vs); same = same if same > 0.0 else 0.0
                    for o in b.D:
                        ddx = o[0] - vx; ddy = o[1] - vy
                        if ddx * ddx + ddy * ddy < r2 and ddx * vc + ddy * vs > -150.0: Os.append(o); who.append((None, same, BUS))
            if Os:
                g = _gap(v, Os, ahead)
                if g is not None:
                    g, n = g; o, fast, keep = who[n - n0] if n >= n0 else (None, max(0.0, pvx * vc + pvy * vs), GAP); hard = math.sqrt(2.0 * HARD * max(0.0, g - .3) + fast * fast); w_ = fast * fast + 2.0 * BRAKE * (g - keep); w_ = math.sqrt(w_ + (BRAKE * WITS) ** 2) - BRAKE * WITS if w_ > 0.0 else 0.0          # fast: how fast what is in the way moves on
                    if w_ < want: want = w_; held = 2 if o else 1; by = o
                    if v.v > hard: v.v = hard          # never into him
            if fall is not None:
                w_ = max(0.0, fall.v - 2.0)
                if w_ < want: want = w_; held = 2; by = fall
            if v.wait < 0.0:
                v.wait += step
                if v.wait >= 0.0: v.wait = 0.0; v.skip = None
            elif by is not None and v.v < .3:
                o = by; ring = v.i
                for _ in range(12):
                    if o is None or o is v: break
                    ring = min(ring, o.i); o = o.by
                if o is not v: v.wait = 0.0
                elif v.i == ring:          # he waits for somebody who waits for him
                    v.wait += step
                    if v.wait > PATIENCE: v.wait = -3.0; v.skip = by; by = None
            else: v.wait = 0.0
            if stops and lag > LATE:
                L = v.lines
                if L is None: L = v.lines = _lines(v)
                while L and L[0][0] < v.s - .3: del L[0]
                if L and L[0][0] - v.s < ahead:
                    g = L[0][0] - v.s; c = _light(L[0][1], T)
                    if c == 1 or c == 2 or c == 4 and g > v.v * v.v / 7.0:
                        w_ = math.sqrt(2.0 * BRAKE * (g - .4)) if g > .4 else 0.0
                        if w_ < want: want = w_; held = 3
        v.held = held; v.by = by
        if lag == 0.0 and not held:          # in time, and nothing in the way: exactly as recorded
            v.v = q
            if d2 > HALF * HALF and v.par != par and q < EASY and not v.new: continue          # redrawn every second picture
            r = _place(v, u, sq)
        else:
            if v.v > want: x = v.v - (BRAKE * 1.6) * step; v.v = x if x > want else want
            else: x = v.v + PULL * step; v.v = x if x < want else want
            if lag > 0.0 and v.v <= 0.0: r = _place(v, v.u, (v.s, 0.0)); v.lag = T - v.u * per          # he stands, and his clock too
            else:
                m = _drive(v, max(0.0, v.v) * step)
                if m is None: r = False
                elif m[0] >= u: v.lag = 0.0; v.wait = 0.0; v.lines = v.skip = None; r = _place(v, u); v.v = r[2] if r else 0.0          # back in time
                else: v.u = m[0]; v.lag = T - v.u * per; r = _place(v, v.u, (m[1], m[2]))
        if r is False:
            if v.fl & 2 and not v.new and _in_sight(v.x, v.y, px, py, look): v.park = True; v.lag = 0.0
            else: gone.append(v)
            continue
        fz, rz, q2, fx, fy, rx, ry = r; dx = v.x - px; dy = v.y - py; v.d2 = d2 = dx * dx + dy * dy
        if d2 > HALF * HALF and v.par != par and v.v < EASY and not v.new: continue          # driven, not redrawn (who is late)
        v.new = False
        # -- the parts
        K = v.K; wb = K['_wb']; pitch = math.atan2(fz - rz, wb) * R2D; tf = TF(V3(v.x, v.y, v.z), R3(0.0, pitch, v.yaw), one); c = v.slot[0]; c.tf[v.slot[1]] = tf; c.dirty = True
        g = v.gl[0]
        if g: g[0].tf[g[1]] = tf; g[0].dirty = True
        if dark != (v.gl[1] is not None): _glow(v, dark)
        g = v.gl[1]
        if g: g[0].tf[g[1]] = tf; g[0].dirty = True
        if d2 < DRIVER * DRIVER:
            if v.dr is None:
                c = _take('driver%d_%s' % (v.i % DRIVERS, V['names'][v.kind]), v, tf)
                if c: v.dr = (c, len(c.tf) - 1)
            if v.dr: v.dr[0].tf[v.dr[1]] = tf; v.dr[0].dirty = True
        elif v.dr is not None: _no_driver(v)
        if d2 < WHEELS * WHEELS:
            kn = V['names'][v.kind]
            if v.ws is None:
                wl = S['comps'].get('wheel_l_' + kn); wr = S['comps'].get('wheel_r_' + kn)
                if wl and wr and len(wl.tf) + 2 <= wl.cap and len(wr.tf) + 2 <= wr.cap:
                    v.ws = []
                    for c in (wl, wr, wl, wr): c.tf.append(tf); c.own.append(v); v.ws.append((c, len(c.tf) - 1))
            if v.ws:
                W = K['wheels']; rad = K['wheel_radius']; spin = -(v.s * 100.0 / rad * R2D) % 360.0
                if spin > 180.0: spin -= 360.0
                st = 0.0
                if d2 < 6000.0 * 6000.0 and v.ps is not None and v.s - v.ps > 0.02:
                    dy_ = (v.yaw - v.pyaw + 180.0) % 360.0 - 180.0; st = max(-35.0, min(35.0, dy_ / (v.s - v.ps) * wb / 100.0)); st = v.st + (st - v.st) * min(1.0, step * 6.0)
                elif d2 < 6000.0 * 6000.0: st = v.st
                v.st = st; v.ps = v.s; v.pyaw = v.yaw; cy = v.cy; sy = v.sy; ht = K['track'][0] / 2.0; zf = fz + W['fl'][2]; zr = rz + W['rl'][2]; rf = R3(0.0, spin, v.yaw + st); rr = R3(0.0, spin, v.yaw); ws = v.ws
                q_ = ws[0]; q_[0].tf[q_[1]] = TF(V3(fx + sy * ht, fy - cy * ht, zf), rf, one); q_[0].dirty = True
                q_ = ws[1]; q_[0].tf[q_[1]] = TF(V3(fx - sy * ht, fy + cy * ht, zf), rf, one); q_[0].dirty = True
                ht = K['track'][1] / 2.0
                q_ = ws[2]; q_[0].tf[q_[1]] = TF(V3(rx + sy * ht, ry - cy * ht, zr), rr, one)
                q_ = ws[3]; q_[0].tf[q_[1]] = TF(V3(rx - sy * ht, ry + cy * ht, zr), rr, one)
        elif v.ws is not None: _no_wheels(v)
    for v in gone: _unshow(v); del shown[v.i]
    for c in S['comps'].values():
        if c.dirty:
            c.dirty = False
            if c.tf: c.c.batch_update_instances_transforms(0, c.tf, True, True, True)
    # ---- real light on the road from the nearest cars after dark
    L = S['lights']
    if L:
        if dark:
            if fr % 8 == 0 or S['glow'] is None: S['glow'] = sorted(shown.values(), key=lambda v: v.d2)[:len(L)]
            sky = getattr(sys.modules.get('sky_r1'), 'S', None) or {}; bias = float(sky.get('bias', 0.35)) if isinstance(sky, dict) else 0.35; val = HEAD['night'] * min(1.0, max(0.0, (night - DARK) / .15)) * 2.0 ** (6.0 - bias)
            for j, l in enumerate(L):
                v = S['glow'][j] if j < len(S['glow']) else None
                if v is None or v.slot is None:
                    if S['lit'][j] is not None: l.light_component.set_visibility(False); S['lit'][j] = None
                    continue
                f = v.K['lamps']['front']; l.set_actor_location_and_rotation(V3(v.x + v.cy * (f[0] - 40.0), v.y + v.sy * (f[0] - 40.0), v.z + f[2] + 4.0), R3(0.0, -9.0, v.yaw), False, True)
                if S['lit'][j] is None or abs(S['lit'][j] - val) > .01 * val: l.light_component.set_intensity(val); l.light_component.set_visibility(True); S['lit'][j] = val
        elif S['glow'] is not None:
            for j, l in enumerate(L): l.light_component.set_visibility(False); S['lit'][j] = None
            S['glow'] = None
    ms = (time.perf_counter() - t_in) * 1000.0; _leave(ms, dt); S['ms'] += (ms - S['ms']) * .05; S['stats'] = dict(shown=len(shown), ms=ms, held=sum(1 for v in shown.values() if v.lag > 0.0))
    return len(shown)
def status(): return 'traffic_r1: %s, %d vehicles shown (%.0f %% of the cars, %s), %.2f ms a picture (average), %d behind their clock' % (S['label'], len(S['shown']), 100.0 - S.get('leave', 0) / 2.56, 'by itself' if S.get('fixed') is None else 'as told', S['ms'], sum(1 for v in S['shown'].values() if v.lag > 0.0))
