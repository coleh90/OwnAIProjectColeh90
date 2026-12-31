"""Quick look-pictures of an older train's inside.   ./run.sh look_in.py train=458 tag=a cams=seat,aisle when=day,night size=960x600"""
import sys, time, importlib, os, numpy as np
import r_core as R, r_view as RV, mats_old as MO
K = dict(a.split('=') for a in sys.argv[1:]); TR = K.get('train', '458'); W = '/home/claude/bracknell/next/trains_old/'; T = MO.table('white2008' if TR == '458' else 'blue2008')
if os.path.exists(W + 'scripts/pics_old.py'): import pics_old; T = pics_old.with_pictures(T)
S = {k: [] for k in ('V', 'N', 'UV', 'M', 'L')}; GS = {k: [] for k in ('V', 'N', 'tint')}; kind = K.get('kind', 'M')
def put(n, yaw=0, skip=None):
    q = dict(np.load(W + 'work/%s_%s.npz' % (TR, n))); q = __import__('insides').tops(q, TR) if n in ('in', 'inDM', 'M', 'DM') else q; A = R.rot('z', yaw); k = np.ones(len(q['V']), bool) if skip is None else ~skip(q['M']); [S[c].append(q[c][k] @ A.T if c in ('V', 'N') else q[c][k]) for c in S]
    if 'gV' in q: GS['V'].append(q['gV'] @ A.T); GS['N'].append(q['gN'] @ A.T); GS['tint'].append(np.array([MO.GLASS[m] for m in q['gM']]))
put('in' if kind == 'M' else 'inDM'); put(kind, 0, lambda M: ~(np.char.startswith(M, 'tz_') | np.char.startswith(M, 'tr_'))); [put('Doors' + w, y) for w in 'AB' for y in (0, 180)]
m = {k: np.concatenate(v) for k, v in S.items()}; m['glass'] = {k: np.concatenate(v) for k, v in GS.items()}
CAMS = dict(map=((-5.3, -.55, 2.60), (-4.6, 1.2, 3.02), 62), seat=((-2.05, .62, 2.36), (2.0, -.6, 2.15), 78), window=((-2.05, 1.02, 2.36), (1.2, 2.6, 2.15), 78), two=((-2.0, -.85, 2.36), (1.6, -1.6, 2.1), 78), aisle=((-3.7, -.22, 2.72), (4, -.22, 2.25), 74), aisle2=((3.7, -.22, 2.72), (-4, -.22, 2.25), 74), door=((-2.9, -.15, 2.70), (-6.6, .5, 2.15), 78), end=((6.1, -.2, 2.70), (9.4, -.2, 2.4), 78), stand=((-4.72, -.2, 2.75), (0, .1, 2.2), 74), seatback=((-3.2, -.25, 2.2), (-2.0, .6, 1.8), 60), ceil=((0, -.2, 2.5), (3.2, .3, 3.3), 80), table=((1.6, -.2, 2.62), (-.5, -1.0, 1.9), 66))
WHEN = dict(day=dict(lamp=.34, day=dict(world=1., **{'in': 1.35}), sun=((-.35, .75, .55), 1.5), own=.02), dull=dict(lamp=.42, day=dict(world=.75, **{'in': 1.2}), sun=None, own=.02), night=dict(lamp=.80, day=dict(world=0., **{'in': 0.}), sun=None, own=0.))
vw = RV.View(m, T); size = tuple(int(q) for q in K.get('size', '960x600').split('x')); print(len(m['V']), 'triangles', flush=True)
for c in K.get('cams', 'seat,aisle').split(','):
    for w in K.get('when', 'day').split(','): t = time.time(); f = W + 'look/%s_%s_in_%s_%s.jpg' % (K.get('tag', 'a'), TR, c, w); vw.shot(f, *CAMS[c], size=size, spp=int(K.get('spp', 4)), **WHEN[w]); print(f, '%.1f s' % (time.time() - t), flush=True)
import resource; print('most memory %d MB' % (resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024))
