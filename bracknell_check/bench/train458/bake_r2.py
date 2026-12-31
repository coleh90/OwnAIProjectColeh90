"""Puts the light into the corners of the new inside of the 458 and writes it a second time in the very form of today's train458 (FBX, parts.json, entries for materials.json), so that ride_inside_import_r1 takes it unchanged (job 41).     Claude, 31 December 2026, for Project Bracknell.
    gcc -O3 -march=native -shared -fPIC -o rt.so rt.c -lm          once: the small ray tracer that has lit today's insides
    python insides_r2.py; python pictures_r2.py; python bake_r2.py [rays=48]          needs numpy, scipy, Pillow, mapbox-earcut, bpy
In: the shapes from insides_r2.py, today's outside and its doors from t458.py.  Out: out/train458_in.json.gz (now with "light" for every corner), out/ride_inside/train458/fbx/*.fbx + parts.json, out/ride_inside/common/materials_r2.json + textures.
light = [lamplight, 1 = white paper on the tables; daylight, 1 = white paper under the open sky], as in make_old.py.  In the FBX: second UV channel, u = lamplight, v = 1 - daylight, as r_fbx.py writes it."""
import gzip, json, os, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SCR = os.environ.get('SCRIPTS', HERE); sys.path[:0] = [SCR, HERE]
import r_core as R, t458 as TT, mats_old as MO, insides as IN0, insides_r2 as I
K = dict(a.split('=') for a in sys.argv[1:]); RAYS = int(K.get('rays', 48)); SKY = (.82, .30, .32); CAR = TT.CAR; T = MO.table('white2008'); t0 = time.time(); say = lambda *a: print('%5.0f s ' % (time.time() - t0), *a, flush=True)
LIM = dict(ro_gold=.6); EVEN = dict(ri_ceil=(.55, .05, .05), ro_cream=(.16, .05, .06), ro_floor=(.12, .12, .05), ro_dado=(.12, .05, .06), ro_shell=(.04, .04, .05), ro_gold=(.05, .16, .06))
lin = lambda c: np.array([v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in np.array(c, float) / 255]); COL = {k: lin(v[0]) for k, v in I.STUFF.items()}; grey_ = lambda c: .2126 * c[0] + .7152 * c[1] + .0722 * c[2]
def soup(P):
    """triangles with corner normals: round where faces share their corners; a corner whose mean direction does not suit its face takes the face's own"""
    V, N, U, M = [], [], [], []
    for m, d in P.items():
        v = np.array(d['v'], float); f = np.array(d['f'], int); u = np.array(d['uv'], float); t = v[f]; q = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n = np.zeros_like(v)
        for i in range(3): a, b = t[:, (i + 1) % 3] - t[:, i], t[:, (i + 2) % 3] - t[:, i]; w = np.arccos(np.clip(np.einsum('ij,ij->i', a, b) / np.maximum(np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1), 1e-12), -1, 1)); np.add.at(n, f[:, i], q / np.maximum(np.linalg.norm(q, axis=1), 1e-12)[:, None] * w[:, None])
        n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; k = np.linalg.norm(q, axis=1) > 2e-8; c = n[f]; u_ = q / np.maximum(np.linalg.norm(q, axis=1), 1e-12)[:, None]; hard = np.einsum('ijk,ik->ij', c, u_) < .30; c = np.where(hard[..., None], np.repeat(u_[:, None], 3, 1), c); V.append(t[k]); N.append(c[k]); U.append(u[f][k]); M += [m] * int(k.sum())
    return np.concatenate(V), np.concatenate(N), np.concatenate(U), np.array(M)
def split(V, N, U, M):
    W = np.concatenate([U, N], 2); V, W, M, _ = R.tess(V, W, M, np.zeros(len(V), int), {m: LIM.get(m, 1e9) for m in set(M)}); N = W[..., 2:]; return V, N / np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-12), W[..., :2], M
def lamps(V, M):
    """the panes that glow, as rectangles"""
    v = V[M == 'ri_light']; c = v.mean(1); L = []; left = np.ones(len(v), bool)
    while left.any(): i = np.flatnonzero(left)[0]; k = left & (np.abs(c[:, 0] - c[i, 0]) < 1.2) & (np.sign(c[:, 1]) == np.sign(c[i, 1])); q = v[k].reshape(-1, 3); grow = left & (np.sign(c[:, 1]) == np.sign(c[i, 1])) & (c[:, 0] > q[:, 0].min() - .01) & (c[:, 0] < q[:, 0].min() + 1.16); q = v[grow].reshape(-1, 3); lo, hi = q.min(0), q.max(0); L.append(((lo[0], lo[1], lo[2] - .001), (hi[0] - lo[0], 0, 0), (0, hi[1] - lo[1], 0), (0, 0, -1), 1.)); left &= ~grow
    return L
def leaves(): P = [TT.doors(w)[0].arrays()[0] for w in (1, -1)]; A = R.rot('z', 180); V = np.concatenate(P + [p @ A.T for p in P]); return V, np.full(len(V), .5)
def lift(V, N, M, L):
    """the light that the lamps' hanging frames throw along the ceiling: the same two rules as today (make_old.lift, insides.tops)"""
    L = L.copy(); k = np.isin(M, ['ri_ceil', 'ri_slot']) & (V[..., 2].min(1) > 3.25); L[k, :, 0] = np.maximum(L[k, :, 0], .10) + .24; w = np.clip(-N[..., 2], 0, 1) ** .7 * np.clip((V[..., 2] - 2.84) / .30, 0, 1) * (M == 'ro_cream')[:, None]; L[..., 0] += .27 * w; L[..., 1] += .09 * w; return L
def inside(kind, P, u=None):
    V, N, U, M = split(*soup(P)); a = TT.body(kind)[0]; q = leaves(); g = {m: MO.grey(m, T) for m in np.unique(np.array(a[2], dtype=str))}; blk = (np.concatenate([a[0], q[0]]), np.concatenate([np.array([g[str(m)] for m in a[2]]), q[1]])); L = lamps(V, M); alb = np.array([grey_(COL[m]) for m in M]); say(kind, len(V), 'triangles,', len(L), 'lamps')
    B, n = R.bake(V, N.astype(np.float32), alb, M == 'ri_light', L, SKY, RAYS, 3, blk); say('   lit at', n, 'points')
    if 'check' in K:          # where the corners are dark and the middle is not: a corner lies hidden behind something
        c = V.mean(1)[:, None]; W = c + (V - c) * .02; C, _ = R.bake(W, N.astype(np.float32), alb, np.zeros(len(V), bool), L, SKY, RAYS, 3, (np.concatenate([V, blk[0]]), np.concatenate([alb, blk[1]]))); a = np.linalg.norm(np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]), axis=1) / 2; x, y = C[..., 0].mean(1), B[..., 0].mean(1); k = (a > 8e-4) & (x > .05) & (y < .62 * x); say('   %d faces (%.2f m2 of %.0f) whose corners are darker than their middle' % (k.sum(), a[k].sum(), a.sum()))
        for m in sorted(set(M[k]), key=lambda m: -a[k & (M == m)].sum())[:12]: q = k & (M == m); i = np.flatnonzero(q)[np.argsort(-a[q])[:3]]; say('      %-14s %.3f m2, e.g. %s: %s not %s' % (m, a[q].sum(), [np.round(c[j, 0], 2).tolist() for j in i], np.round(y[i], 2).tolist(), np.round(x[i], 2).tolist()))
    B = R.even_bake(V, N, B, M, {m: r for m, r in EVEN.items() if (M == m).any()}); B = R.smooth_bake(V, N, B, M, 2); up = (M == 'ro_table') & (N[:, :, 2].mean(1) > .9); u = float(B[up][..., 0].mean()) if u is None else u; B[..., 0] /= u; B = np.clip(lift(V, N, M, B), 0, 4)
    say('   light on the tables %.3f (lamps) %.3f (sky); floor %.2f %.2f, seats %.2f %.2f, ceiling %.2f %.2f, walls %.2f %.2f' % ((*B[up].mean((0, 1)),) + tuple(float(B[M == m][..., i].mean()) for m in ('ro_floor', 'ro_red', 'ri_ceil', 'ro_cream') for i in (0, 1)))); return V, N, U, M, B, u


# ---------------------------------------------------------------- the two forms
def as_json(V, N, U, M, L):
    out = {}
    for m in sorted(set(M.tolist())):
        k = M == m; q = np.concatenate([np.round(V[k].reshape(-1, 3), 4), np.round(U[k].reshape(-1, 2), 4), np.round(N[k].reshape(-1, 3), 2), np.round(L[k].reshape(-1, 2), 3)], 1) + 0.; w, inv = np.unique(q, axis=0, return_inverse=True); f = inv.reshape(-1, 3); out[m] = dict(v=w[:, :3].tolist(), f=f.tolist(), uv=w[:, 3:5].tolist(), light=w[:, 8:].tolist())
    return out
NEW = dict(ro_red='r2_red', ro_blue='r2_blue', ro_floor='r2_floor', ri_signs_line='r2_line', ri_signs_board='r2_board', ri_signs_notice='r2_notice'); OWN = ('ri_alu', 'ri_metalgrey', 'ro_pole', 'ri_gloss', 'ri_light', 'ri_glass', 'tr_led')          # slots with pictures of ours; slots the game's table has already; all the rest: rl_plain, colour in the corners
PLAIN = 'tr_rubber tr_dark tr_joint tr_joint2 tr_yellow tr_white tr_slot tr_sole tr_under tr_boxdark tr_boxpale tr_beam tr_wheel tr_bellow tr_skirt tr_cabwall tr_desk tr_seat tr_frame tr_black tr_lining2 tr_exhaust'.split(); SHINE = 'tr_gloss tr_house tr_amber tr_ring tr_lamp_off tr_lamp_roff'.split(); METAL = 'tr_seal tr_metal tr_tread tr_disc'.split(); MATT = ('tz_roof', 'tz_end', 'tz_module', 'tz_foot')          # as in export_old.py
def slot(m): return NEW.get(m) or (m if m in OWN else ('to_matt' if m in MATT else 'to_paint') if m.startswith('tz_') else 'tr_plain' if m in PLAIN else 'tr_shine' if m in SHINE else 'tr_metals' if m in METAL else m if m.startswith('tr_') else 'rl_plain')
def write(name, V, N, U, M, L, what, nanite, lods=(), old=None):
    import r_fbx as F
    size = {k: v[3]['size'] for k, v in I.STUFF.items() if 'size' in v[3]}; U = U.copy()
    for m in np.unique(M):
        k = M == m
        if m in ('ri_signs_line', 'ri_signs_board', 'ri_signs_notice', 'tr_led'): continue          # 0 to 1 over the picture
        U[k] = F.near_zero(U[k] / size.get(m, 1.))
    c = {m: np.array((T.get(m) or dict(col=(1., 1., 1.)))['col'], float) if old is not None and m.startswith(('tz_', 'tr_', 'ri_cream', 'ri_black')) else COL.get(m, np.ones(3)) for m in np.unique(M)}; C = np.repeat(np.array([c[m] for m in M])[:, None], 3, 1)
    if old is not None: z = V[..., 2]; d = .50 * np.clip((1.50 - z) / .75, 0, 1) ** 1.5 + .20 * np.clip((z - 3.40) / .3, 0, 1); w = np.where(np.char.startswith(M, 'tz_')[:, None], d, 0.)[..., None]; C = C * (1 - w) + w * np.array([.150, .128, .100])          # rail dirt on the outside, as today
    path = os.path.join(HERE, 'out', 'ride_inside', 'train458', 'fbx', name + '.fbx'); q = F.write(path, name, V, N, U, L, np.array([slot(m) for m in M]), C if what != 'glass' else None); q.update(file='fbx/%s.fbx' % name, nanite=bool(nanite), lods=list(lods), what=what, paint='white2008'); say('%-24s %6d triangles %5.2f MB, slots %s' % (name, q['triangles'], q['MB'], ' '.join(q['slots']))); return q
def materials():
    """our entries for the game's common/materials.json, and the pictures"""
    from PIL import Image
    D = os.path.join(HERE, 'out', 'ride_inside', 'common'); os.makedirs(os.path.join(D, 'textures'), exist_ok=True); A = {}; S = dict(r2_red='cloth_red', r2_blue='cloth_blue', r2_floor='floor', r2_line='line_map', r2_board='board', r2_notice='notice')
    for n, p in S.items():
        A[n] = dict(kind='picture', colour=[1., 1., 1.], rough=dict(r2_red=.92, r2_blue=.92, r2_floor=.62).get(n, .38), metal=0., inside=1., pic='T_%s_Color' % n.upper().replace('R2_', 'R2_')); Image.open(os.path.join(HERE, 'pictures', p + '.png')).convert('RGB').save(os.path.join(D, 'textures', A[n]['pic'] + '.png'), optimize=True)
        if n in ('r2_red', 'r2_blue', 'r2_floor'):          # the weave as a picture of slopes (green down, as Unreal expects); it repeats like the colour
            y, x = np.mgrid[:512, :512]; r = np.random.default_rng(5)
            if n == 'r2_floor': h = r.normal(0, .5, (512, 512)); h = (h + np.roll(h, 1, 0) + np.roll(h, 1, 1) + np.roll(np.roll(h, 1, 0), 1, 1)) / 2
            else: h = 1.1 * np.abs(np.sin(x * np.pi / 4)) * (np.floor(x / 4) + np.floor(y / 4)) % 2 * .5 + .9 * np.abs(np.sin(y * np.pi / 4)); h += r.normal(0, .12, h.shape)
            gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .22, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .22; q = np.stack([-gx, -gy, np.ones_like(gx)], -1); q /= np.linalg.norm(q, axis=2, keepdims=True); A[n].update(normal=A[n]['pic'].replace('_Color', '_Normal'), bump=.6); Image.fromarray(((q * .5 + .5) * 255).round().astype('uint8')).save(os.path.join(D, 'textures', A[n]['normal'] + '.png'), optimize=True)
    json.dump(dict(materials=A), open(os.path.join(D, 'materials_r2.json'), 'w'), indent=1); say('materials', sorted(A), 'pictures', sorted(os.listdir(os.path.join(D, 'textures'))))
def main():
    J = json.load(gzip.open(os.path.join(HERE, 'out', 'train458_in.json.gz'), 'rt')); m = I.Mesh(); I.coach(m, 'M'); I.coach(m, 'DM'); I.doors(m); parts = json.load(open(os.path.join(HERE, 'today_parts.json'))); u = None; Z = {}
    import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
    for kind, name in (('M', 'SM_In_train458'), ('DM', 'SM_In_train458_DM')):
        V, N, U, M, L, u = inside(kind, m.P[name], u); Z[kind] = (V, M); J['pieces'][name] = as_json(V, N, U, M, L); parts[name] = write(name, V, N, U, M, L, 'inside', True)
        V, N, U, M = soup(m.P[name + '_glass']); parts[name + '_glass'] = write(name + '_glass', V, N, U, M, np.zeros(V.shape[:2] + (2,)) + [0., 1.], 'glass', False)
    LM = lamps(*Z['M']); inner = (Z['M'][0], np.array([grey_(COL[k]) for k in Z['M'][1]]))
    for w, n in ((1, 'DoorsA'), (-1, 'DoorsB')):          # the outside of the leaves as it is; its inner side has our seals, plates and buttons on it
        g, gl = TT.doors(w); V, U, M, G = g.arrays(); M = np.array(M, dtype=str); N = R.normals(V, G, 38.); N = CAR.skin_normals(V, G, N, g.sk) if hasattr(g, 'sk') else N; P = {k: q for k, q in m.P['SM_Train458_' + n].items() if not k.startswith('old_') and k != 'ri_glass'}; v, nn, uu, mm = soup(P); V, N, U, M = np.concatenate([V, v]), np.concatenate([N, nn]), np.concatenate([U, uu]), np.r_[M, mm]
        alb = np.array([MO.grey(k, T) if k.startswith(('tz_', 'tr_')) or k not in COL else grey_(COL[k]) for k in M]); L, _ = R.bake(V, N.astype(np.float32), alb, np.zeros(len(V), bool), LM, SKY, RAYS, 2, inner); L[..., 0] /= u; L = R.smooth_bake(V, N, L, M, 2); k = np.char.startswith(M, 'tz_') | np.char.startswith(M, 'tr_'); L[k, :, 0] = 0; gV, gU, gM, gG = gl.arrays(); q = len(gV); gN = R.normals(gV, gG, 30.); nold = len(V) - len(v); J['pieces']['SM_Train458_' + n] = as_json(np.concatenate([V, gV]), np.concatenate([N, gN]), np.concatenate([U, gU]), np.array(['old_' + k for k in M[:nold]] + list(M[nold:]) + ['ri_glass'] * q), np.concatenate([L, np.zeros((q, 3, 2)) + [0., 1.]]))
        parts['SM_Train458_' + n] = write('SM_Train458_' + n, np.concatenate([V, gV]), np.concatenate([N, gN]), np.concatenate([U, gU]), np.r_[M, np.array(gM, dtype=str)], np.concatenate([L, np.zeros((q, 3, 2)) + [0., 1.]]), 'outside', False, ((.25, .35), (.08, .10)), old=True)
    J['light'] = 'for every corner: lamplight (1 = white paper on the tables), daylight (1 = white paper under the open sky)'
    with open(os.path.join(HERE, 'out', 'train458_in.json.gz'), 'wb') as f: f.write(gzip.compress(json.dumps(J, separators=(',', ':')).encode(), 9, mtime=0))
    json.dump(parts, open(os.path.join(HERE, 'out', 'ride_inside', 'train458', 'parts.json'), 'w'), indent=1); materials(); say('done')
if __name__ == '__main__': main()
