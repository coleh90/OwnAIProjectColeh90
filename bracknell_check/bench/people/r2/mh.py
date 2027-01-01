"""MakeHuman's body, its shapes, hair, brows and eyes (all CC0), read and shaped by our own code (job 42, second round).
MH_SRC: a copy of github.com/makehumancommunity/makehuman;  MH_ASSETS: the folder assets/1.2/base of the server that MakeHuman's own download script uses.     Nothing of MakeHuman's program is used or copied.
Everything leaves here in metres, x forward, y to the left, z up, 0 between the soles."""
import json, os
import numpy as np
SRC = os.environ.get('MH_SRC', '/home/claude/mh/src/makehuman/data'); ASSETS = os.environ.get('MH_ASSETS', '/home/claude/mh/assets'); SAVE = os.environ.get('MH_SAVE', '/home/claude/mh/cache'); os.makedirs(SAVE, exist_ok=True)
def ours(V): V = np.asarray(V, float); return np.stack([V[..., 2], V[..., 0], V[..., 1]], -1) * .1          # decimetres, y up, z forward -> ours
def obj(path):
    """corners, places on the picture, faces (-1 where there are only three corners), their picture corners, the group of each face"""
    V, T, F, FT, G, g, names = [], [], [], [], [], 0, {}
    for l in open(path, encoding='utf-8', errors='ignore'):
        if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('vt '): T.append([float(x) for x in l.split()[1:3]])
        elif l.startswith('g '): n = l[2:].strip(); g = names.setdefault(n, len(names))
        elif l.startswith('f '):
            q = [c.split('/') for c in l.split()[1:]]; a = [int(c[0]) - 1 for c in q]; b = [int(c[1]) - 1 if len(c) > 1 and c[1] else 0 for c in q]
            F.append((a + [-1])[:4] if len(a) == 3 else a[:4]); FT.append((b + [-1])[:4] if len(b) == 3 else b[:4]); G.append(g)
    return np.array(V), np.array(T), np.array(F), np.array(FT), np.array(G), {v: k for k, v in names.items()}
class Base:
    def __init__(s):
        f = os.path.join(SAVE, 'base.npz')
        if not os.path.isfile(f): V, T, F, FT, G, n = obj(os.path.join(SRC, '3dobjs', 'base.obj')); np.savez(f, V=V, T=T, F=F, FT=FT, G=G, n=json.dumps(n))
        Z = np.load(f); s.V, s.T, s.F, s.FT, s.G = (Z[k] for k in ('V', 'T', 'F', 'FT', 'G')); s.names = {int(k): v for k, v in json.loads(str(Z['n'])).items()}; g = {v: k for k, v in s.names.items()}; s.body = s.G == g['body']; s.joint = {n[6:]: np.unique(s.F[s.G == k]) for n, k in g.items() if n.startswith('joint-')}; s.nbody = int(s.F[s.body].max()) + 1; s.seen = {}
    def target(s, name):
        if name not in s.seen:
            f = os.path.join(SAVE, name.replace('/', '_') + '.npy')
            if not os.path.isfile(f): np.save(f, np.array([[float(x) for x in l.split()] for l in open(os.path.join(SRC, 'targets', name + '.target')) if l.strip() and not l.startswith('#')]).reshape(-1, 4))
            s.seen[name] = np.load(f)
        return s.seen[name]
    def shape(s, parts):
        V = s.V.copy()
        for name, w in parts:
            if abs(w) < 1e-4: continue
            t = s.target(name); V[t[:, 0].astype(int)] += w * t[:, 1:]
        return V
def three(x): return dict(min=max(0., 1 - 2 * x), average=1 - abs(2 * x - 1), max=max(0., 2 * x - 1))
def macro(sex, years, races, muscle=.5, weight=.5, height=.5, proportions=.5):
    """sex: 0 woman, 1 man; years from 25 on; races: {african, asian, caucasian} adding up to 1; the rest 0 to 1, .5 is the middle -> the shapes and how much of each"""
    old = np.clip((years - 25) / 65., 0, 1); A = dict(young=1 - old, old=old); S = dict(female=1 - sex, male=float(sex)); L = []
    for g, a in S.items():
        for y, b in A.items():
            if a * b == 0: continue
            L += [('macrodetails/%s-%s-%s' % (r, g, y), a * b * c) for r, c in races.items() if c]
            for m, c in three(muscle).items():
                for w, d in three(weight).items():
                    q = a * b * c * d
                    if q == 0: continue
                    k = '%s-%s-%smuscle-%sweight' % (g, y, m, w); L.append(('macrodetails/universal-' + k, q)); h = three(height); L += [('macrodetails/height/%s-%sheight' % (k, n), q * h[n]) for n in ('min', 'max') if h[n]]; z = np.clip(2 * proportions - 1, -1, 1); L += [('macrodetails/proportions/%s-%sproportions' % (k, 'ideal' if z > 0 else 'uncommon'), q * abs(z))] if z else []
    return L
def both(d):
    """{'eyes/eye-scale-incr': .3} holds for the left and the right one"""
    out = []
    for k, w in d.items():
        a, n = k.rsplit('/', 1); w = float(w)
        if w < 0:          # the other way round has a shape of its own
            for x, y in (('incr', 'decr'), ('up', 'down'), ('out', 'in'), ('forward', 'backward'), ('convex', 'concave')):
                if n.endswith('-' + x): n = n[:-len(x)] + y; w = -w; break
        out += [('%s/%s-%s' % (a, s, n), w) for s in 'lr'] if a in ('eyes', 'cheek', 'ears') else [('%s/%s' % (a, n), w)]
    return out
class Human:
    """p['mh']: sex, years, races, muscle, weight, proportions, shape = {shape: how much}; p['tall']: metres"""
    def __init__(s, p, base=None):
        s.b = b = base or Base(); q = p['mh']; lo, hi = 0., 1.; more = both(q.get('shape', {})); mix = q['races'] if 'races' in q else dict(zip(('african', 'asian', 'caucasian'), q['mix'])); g = lambda h: b.shape(macro(1. if p['sex'] == 'm' else 0., q['years'], mix, q.get('muscle', .5), q.get('weight', .5), h, q.get('proportions', .5)) + more)
        for _ in range(12):          # as tall as he should be
            m = (lo + hi) / 2; V = g(m); t = np.ptp(V[:b.nbody, 1]) * .1; lo, hi = (m, hi) if t < p['tall'] else (lo, m)
        s.raw = V; s.height = m; s.low = V[:b.nbody, 1].min(); s.V = ours(V - [0, s.low, 0]); s.J = {k: s.V[i].mean(0) for k, i in b.joint.items()}
    def read(s, path):
        """a .mhclo: which three corners of the body each of its corners follows, how much, how far off; the size it was made for; its net's file"""
        if path in s.b.seen: return s.b.seen[path]
        R, W, D, sc, of, on = [], [], [], [], None, False
        for l in open(path, encoding='utf-8', errors='ignore'):
            w = l.split()
            if not w or w[0].startswith('#'): continue
            if w[0] in ('x_scale', 'y_scale', 'z_scale'): sc.append(('xyz'.index(w[0][0]), int(w[1]), int(w[2]), float(w[3]))); continue
            if w[0] == 'obj_file': of = w[1]; continue
            if w[0] == 'verts': on = True; continue
            if on:
                if w[0].lstrip('-').isdigit() and len(w) == 1: R.append([int(w[0])] * 3); W.append([1, 0, 0]); D.append([0, 0, 0])
                elif w[0].isdigit() and len(w) >= 6: R.append([int(x) for x in w[:3]]); W.append([float(x) for x in w[3:6]]); D.append([float(x) for x in w[6:9]] if len(w) >= 9 else [0, 0, 0])
                elif w[0] in ('delete_verts', 'faces', 'weights'): on = False
        s.b.seen[path] = np.array(R), np.array(W), np.array(D), sc, os.path.join(os.path.dirname(path), of); return s.b.seen[path]
    def put_on(s, path):
        """a thing that is made for the body (clothes, hair, brows, eyes: .mhclo), on this body -> corners, its picture places, faces, face picture corners"""
        R, W, D, sc, of = s.read(path); k = np.ones(3)
        for i, a, b, l in sc: k[i] = abs(s.raw[a, i] - s.raw[b, i]) / l
        X = (s.raw[R] * W[..., None]).sum(1) + D * k; _, T, F, FT, _, _ = obj(of); return ours(X - [0, s.low, 0]), T, F, FT
    def follow(s, path):
        """how much each corner of such a thing follows each bone"""
        R, W, _, _, _ = s.read(path); _, B = s.weights(); w = np.clip(W, 0, None).astype(float); w /= np.maximum(w.sum(1, keepdims=True), 1e-9); return np.einsum('nk,nkb->nb', w, B[R])
    def weights(s):
        """MakeHuman's skeleton: how much each corner follows each bone -> names, (corners, bones)"""
        f = os.path.join(SAVE, 'weights.npz')
        if not os.path.isfile(f):
            J = json.load(open(os.path.join(SRC, 'rigs', 'default_weights.mhw')))['weights']; n = sorted(J); W = np.zeros((len(s.raw), len(n)), np.float32)
            for i, k in enumerate(n): a = np.array(J[k]); W[a[:, 0].astype(int), i] = a[:, 1] if len(a) else 0
            np.savez_compressed(f, n=np.array(n), W=W)
        Z = np.load(f); return Z['n'].tolist(), Z['W']
def colour_of(path):
    """the picture that belongs to a .mhclo"""
    d = os.path.dirname(path); m = next(l.split()[1] for l in open(path, encoding='utf-8', errors='ignore') if l.startswith('material ')); return os.path.join(d, next(l.split()[1] for l in open(os.path.join(d, m), encoding='utf-8', errors='ignore') if l.startswith('diffuseTexture')))
def quads(F):
    """faces with three or four corners -> triangles, the face each came from, which corners"""
    a = np.flatnonzero(F[:, 3] >= 0); K = np.concatenate([np.tile([0, 1, 2], (len(F), 1)), np.tile([0, 2, 3], (len(a), 1))]); f = np.r_[np.arange(len(F)), a]; return F[f[:, None], K], f, K
