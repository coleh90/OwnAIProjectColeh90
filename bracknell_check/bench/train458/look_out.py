"""Quick look at an older train from outside, coaches on a track beside a platform.   ./run.sh look_out.py train=458 cars=DM,M cams=photo,front when=day size=960x640 tag=a [baked=1]  (baked=1 takes work/<train>_<piece>.npz with light and inside, else fresh shapes without)"""
import sys, time, math, importlib, os, numpy as np
import r_core as R, r_view as RV, mats_old as MO
K = dict(a.split('=') for a in sys.argv[1:]); W = '/home/claude/bracknell/next/trains_old/'; TR = K.get('train', '458'); TT = importlib.import_module('t' + TR); CAR = TT.CAR; BK = K.get('baked') == '1'; Z = {}; SCH = K.get('paint', 'white2008' if TR == '458' else 'blue2008')
def raw(g):
    V, U, M, G = g.arrays(); N = R.normals(V, G, 38.); N = CAR.skin_normals(V, G, N, g.sk) if hasattr(g, 'sk') else N; return dict(V=V, N=N, UV=U, M=np.array(M, dtype=str), L=np.stack([np.zeros(N.shape[:2]), .30 + .50 * np.clip(N[..., 2] * .5 + .5, 0, 1)], -1))
def piece(n):
    if n in Z: return Z[n]
    f = W + 'work/%s_%s.npz' % (TR, n)
    if BK and os.path.exists(f): Z[n] = dict(np.load(f)); Z[n] = __import__('insides').tops(Z[n], TR) if n in ('M', 'DM') else Z[n]; return Z[n]
    if n in ('M', 'DM'): a, b = TT.body(n); q = dict(V=a[0], UV=a[1], M=np.array(a[2], dtype=str), N=a[4], L=np.stack([np.zeros(a[4].shape[:2]), .30 + .50 * np.clip(a[4][..., 2] * .5 + .5, 0, 1)], -1), gV=b[0], gUV=b[1], gM=np.array(b[2], dtype=str), gN=b[4])
    elif n.startswith('Doors'): g, gl = TT.doors(1 if n.endswith('A') else -1); q = raw(g); V, U, M, G = gl.arrays(); q.update(gV=V, gUV=U, gM=np.array(M, dtype=str), gN=R.normals(V, G, 30.))
    elif n == 'wheelset': q = raw(CAR.wheelset())
    elif n == 'gangway': q = raw(CAR.gangway())
    else: q = raw(TT.lamps(n[-1].lower()))
    Z[n] = q; return q
S = dict(V=[], N=[], UV=[], M=[], L=[]); GL = dict(V=[], N=[], tint=[])
def put(n, x, y=0., z=0., yaw=0., turn=0.):
    q = piece(n); A = R.rot('z', yaw) @ R.rot('y', turn); S['V'].append(q['V'] @ A.T + [x, y, z]); S['N'].append(q['N'] @ A.T); S['UV'].append(q['UV']); S['M'].append(q['M']); S['L'].append(q['L'])
    if 'gV' in q: GL['V'].append(q['gV'] @ A.T + [x, y, z]); GL['N'].append(q['gN'] @ A.T); GL['tint'].append(np.array([MO.GLASS[m] for m in q['gM']]))
op = float(K.get('open', 0)); x = 0.; half = CAR.LM / 2; prev = None
for i, k in enumerate(K.get('cars', 'DM,M').split(',')):          # first coach's origin at x = 0; DMr = turned round
    t = k.endswith('r'); kk = k.rstrip('r'); fwd = CAR.LD - half if (kk == 'DM' and not t) else half; back = CAR.LD - half if (kk == 'DM' and t) else half
    if i: x -= prev + fwd
    prev = back; yw = 180. if t else 0.; put(kk, x, yaw=yw)
    for w, s in (('DoorsA', 1), ('DoorsB', -1)): put(w, x + (s * CAR.SLIDE * op if K.get('side', 'r') == 'l' else 0), (.07 * op if K.get('side', 'r') == 'l' else 0)); put(w, x - (s * CAR.SLIDE * op if K.get('side', 'r') == 'r' else 0), (-.07 * op if K.get('side', 'r') == 'r' else 0), 0, 180)
    for b in (-1, 1):
        for a in (-1, 1): put('wheelset', x + b * CAR.BC / 2 + a * CAR.WB / 2, 0, CAR.WR, 0, 17 * a + 40 * b)
    if kk == 'DM': put('LampsW' if not t else 'LampsR', x, yaw=yw)
    if not (kk == 'DM' and t): put('gangway', x - half)
def add(g, L=(0., 1.)): V, U, M, G = g.arrays(); S['V'].append(V); S['N'].append(R.normals(V, G, 40.)); S['UV'].append(U); S['M'].append(M); S['L'].append(np.tile(np.array(L, float), (len(V), 3, 1)))
g = R.Geo(); g.quad((-90, -30, -.55), (40, -30, -.55), (40, 30, -.55), (-90, 30, -.55), 'x_grass', (0, 0, 1)); g.new(); g.sweep([(-3.2, -.55), (-2.2, -.17), (2.2, -.17), (3.2, -.55)], [-90, 40], 'x_ballast', (0, 0, 1))
for s in (1, -1): g.new(); g.box(-90, 40, s * .7175, s * .7875, -.16, 0, 'x_rail', b=.008, skip='xX')
for xx in np.arange(-89, 40, .65): g.new(); g.box(xx - .12, xx + .12, -1.25, 1.25, -.25, -.145, 'x_sleeper', b=.01, skip='z')
p = {'r': -1, 'l': 1, '0': 0}[K.get('plat', 'l')]
if p: a = lambda y0, y1: sorted((p * y0, p * y1)); g.new(); g.box(-90, 40, *a(1.45, 6.5), -.55, .915, 'x_plat', b=.01, skip='xXz'); g.new(); y = a(1.46, 1.76); g.quad((-90, y[0], .917), (40, y[0], .917), (40, y[1], .917), (-90, y[1], .917), 'x_white', (0, 0, 1)); y = a(2.3, 2.7); g.new(); g.quad((-90, y[0], .917), (40, y[0], .917), (40, y[1], .917), (-90, y[1], .917), 'tr_yellow', (0, 0, 1))
add(g); m = {k: np.concatenate(v) for k, v in S.items()}; m['glass'] = {k: np.concatenate(v) for k, v in GL.items()}; T = MO.table(SCH); L = R.lin; T.update(x_grass=dict(col=L(96, 110, 62)), x_ballast=dict(col=L(128, 118, 108)), x_rail=dict(col=L(120, 92, 74), rough=.4, metal=.5), x_sleeper=dict(col=L(168, 164, 156)), x_plat=dict(col=L(150, 148, 144)), x_white=dict(col=L(226, 226, 222)))
if os.path.exists(os.path.join(W, 'scripts', 'pics_old.py')): import pics_old; T = pics_old.with_pictures(T, outside=True)
CAMS = dict(bridge=((-17., 1.1, 8.3), (5., .0, 3.4), 58), photo=((22.49, -7.01, 2.62), None, 55.1), front=((26., -1.2, 2.6), (10, 0, 2.05), 17), nose=((14.6, -3.4, 2.565), (10.0, -.3, 2.0), 52), nosel=((14.6, 3.4, 2.565), (10.0, .3, 2.0), 52), cab=((11.8, -4.4, 2.565), (8.9, -1.2, 2.0), 62), side=((0, -9.5, 2.6), (0, 0, 2.1), 92), sidef=((6.0, -7.5, 2.6), (6.0, 0, 2.0), 72), middle=((-19.9, -4.4, 2.565), (-21.2, 0, 2.1), 78), door=((-4.72, -3.6, 2.565), (-4.72, 0, 2.05), 62), joint=((-8.2, -3.8, 2.565), (-10.2, -.9, 1.9), 66), high=((17, 8, 8.5), (-2, 0, 2.6), 46), low=((3.5, -5.0, 1.3), (-5.5, -.6, .9), 66), whole=((21, 7.5, 3.2), (0, 0, 2.0), 50), bogie=((8.0, -4.2, 1.2), (7.0, -1.0, .75), 48), roof=((9., 3.5, 7.5), (-2, 0, 3.6), 60), cabs=((float(K.get('mx', -30.8)), -6.5, 2.565), (float(K.get('mx', -30.8)), 0, 2.0), 66))
if os.path.exists(W + 'work/cam_reigate.npy'): c_ = np.load(W + 'work/cam_reigate.npy'); CAMS['reigate'] = (tuple(c_[:3]), tuple(c_[:3] + c_[3:6] * 10), 2 * math.degrees(math.atan(320 / c_[6])))          # the very camera of geograph 4964062 (m165.py)
WHEN = dict(day=dict(lamp=.42, day=dict(world=1., **{'in': .62}), sun=((.35, -.62, .62), 1.25), own=0.), dull=dict(lamp=.5, day=dict(world=.8, **{'in': .95}), sun=None, own=0.), night=dict(lamp=1.0, day=dict(world=0., **{'in': .012}), sun=None, own=0.))
vw = RV.View(m, T); print(len(m['V']), 'triangles in the picture', flush=True); size = tuple(int(q) for q in K.get('size', '960x640').split('x'))
for c in K.get('cams', 'photo,front').split(','):
    for w in K.get('when', 'day').split(','):
        t = time.time(); f = W + 'look/%s_%s_%s_%s.jpg' % (K.get('tag', 'a'), TR, c, w); e, tg, fv = CAMS[c]
        if tg is None: tg = tuple(np.load(W + 'work/photo_dir.npy') * 10 + np.array(e))          # the very camera of the photo (m458.py)
        vw.shot(f, e, tg, fv, size=size, spp=int(K.get('spp', 4)), **WHEN[w]); print(f, '%.1f s' % (time.time() - t), flush=True)
import resource; print('most memory %d MB' % (resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024))
