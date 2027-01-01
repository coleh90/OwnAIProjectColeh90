"""Builds the pieces of an older train, bakes the light into their corners and keeps them as work/<train>_<piece>.npz.     ./run.sh make_old.py train=458 [pieces=in,M,DM,doors,wheelset,gangway] [rays=40]
As ../ride_inside/scripts/make701in.py and make701out.py: L = (lamplight, 1 = white paper on the tables; daylight, 1 = white paper under the open sky)"""
import sys, os, time, importlib, numpy as np
import r_core as R, mats_old as MO, insides as IN
K = dict(a.split('=') for a in sys.argv[1:]); TR = K.get('train', '458'); TT = importlib.import_module('t' + TR); CAR = TT.CAR; W = '/home/claude/bracknell/next/trains_old/work/'; T = MO.table('white2008' if TR == '458' else 'blue2008'); RAYS = int(K.get('rays', 40)); SKY = (.82, .30, .32)
LIM = dict(ro_cream=.21, ro_white=.21, ro_dado=.26, ri_ceil=.34, ro_floor=.27, ro_floor2=.27, ro_mat=.27, ri_shell=.5); EVEN = {m: r for m, r in dict(ri_ceil=(.55, .05, .05), ro_cream=(.16, .05, .06), ro_white=(.16, .05, .06), ro_floor=(.12, .12, .05), ro_floor2=(.12, .12, .05), ro_dado=(.12, .05, .06), ro_shell=(.04, .04, .05)).items()}
def grey(M): u = {m: MO.grey(m, T) for m in np.unique(np.asarray(M, dtype=str))}; return np.array([u[str(m)] for m in M])
def keep(n, a, b=None):
    V, U, M, N, L = a; d = dict(V=V.astype(np.float32), UV=U.astype(np.float32), M=np.array(M, dtype=str), N=N.astype(np.float32), L=L.astype(np.float32))
    if b is not None: d.update(gV=b[0].astype(np.float32), gUV=b[1].astype(np.float32), gM=np.array(b[2], dtype=str), gN=b[3].astype(np.float32))
    f = W + '%s_%s.npz' % (TR, n); np.savez(f + '.tmp.npz', **d); os.replace(f + '.tmp.npz', f); print(n, len(V), 'triangles, glass', len(b[0]) if b is not None else 0, 'light', np.round(L.mean((0, 1)), 3), flush=True)
def arr(g): V, U, M, G = g.arrays(); N = R.normals(V, G, 38.); N = CAR.skin_normals(V, G, N, g.sk) if hasattr(g, 'sk') else N; return V, U, np.array(M, dtype=str), G, N
def garr(g): V, U, M, G = g.arrays(); return V, U, np.array(M, dtype=str), R.normals(V, G, 30.)
def leaves_block():
    P = [TT.doors(w)[0].arrays()[0] for w in (1, -1)]; A = R.rot('z', 180); V = np.concatenate(P + [p @ A.T for p in P]); return V, np.full(len(V), .5)
def dark(L, V, M):
    """no lamplight on what belongs to the outside: else light lines shine through the seams at night"""
    k = np.array([str(m).startswith(('tz_', 'tr_')) and str(m) != 'tr_led' for m in M]); L[k, :, 0] = 0; return L
def _ground(): g = R.Geo(); g.quad((-40, -30, -.25), (40, -30, -.25), (40, 30, -.25), (-40, 30, -.25), 'g', (0, 0, 1)); return g.arrays()[0], np.array([.15, .15])
def lift(L, M):
    """the ceiling beside the lamp panels: their hanging frames send light up to it, which flat panels cannot do"""
    k = np.isin(np.asarray(M, dtype=str), ['ri_ceil', 'ri_slot']); L[k, :, 0] = np.maximum(L[k, :, 0], .10) + .24; return L
UF = W + 'unit_%s.txt' % TR
if __name__ == '__main__':
    t0 = time.time(); BODY = {}
    def body(k):
        if k not in BODY: BODY[k] = TT.body(k)
        return BODY[k]
    for p in K.get('pieces', 'in,M,DM,doors,wheelset,gangway').split(','):
        if p == 'in' or p == 'inDM':
            kind = 'DM' if p == 'inDM' else 'M'; g, gl, lamps = IN.inside(CAR, kind, 1); V, U, M, G = g.arrays(); V, U, M, G = R.tess(V, U, M, G, {m: LIM.get(m, 1e9) for m in set(M)}); N = R.normals(V, G, 40.); a = body(kind)[0]; q = leaves_block(); blk = (np.concatenate([a[0], q[0]]), np.concatenate([grey(a[2]), q[1]]))
            B, n = R.bake(V, N, grey(M), np.asarray(M) == 'ri_light', lamps, SKY, RAYS, 3, blk); B = R.even_bake(V, N, B, M, {m: r for m, r in EVEN.items() if (M == m).any()}); B = R.smooth_bake(V, N, B, M, 3); up = (M == 'ro_table') & (N[:, :, 2].mean(1) > .9); u = float(B[up][..., 0].mean()); open(UF, 'w').write('%.6f' % u); B[..., 0] /= u; B = lift(B, M); keep(p, (V, U, M, N, B), garr(gl))
        elif p in ('M', 'DM'):
            a, b = body(p); u = float(open(UF).read()); g, gl, lamps = IN.inside(CAR, p, 0); V, U, M, G = g.arrays(); V, U, M, G = R.tess(V, U, M, G, {m: .7 for m in set(M)}); N = R.normals(V, G, 40.); q = leaves_block(); blk = (np.concatenate([a[0], q[0]]), np.concatenate([grey(a[2]), q[1]])); Li, _ = R.bake(V, N, grey(M), np.asarray(M) == 'ri_light', lamps, SKY, max(24, RAYS // 2), 3, blk); Li = R.smooth_bake(V, N, Li, M, 1); Li[..., 0] /= u; Li = lift(Li, M)
            gr = _ground(); Lo, _ = R.bake(a[0], a[4], grey(a[2]), np.zeros(len(a[0]), bool), [], (.82, .30, .30), 25, 1, (np.concatenate([V, gr[0]]), np.concatenate([grey(M), gr[1]]))); Lo = R.smooth_bake(a[0], a[4], Lo, np.array(a[2], dtype=str), 1); Lo[..., 0] = 0; j = lambda x, y: np.concatenate([x, y]); vg = garr(gl)
            keep(p, (j(a[0], V), j(a[1], U), j(np.array(a[2], dtype=object), np.array(M, dtype=object)), j(a[4], N), dark(j(Lo, Li), None, j(np.array(a[2], dtype=str), np.array(M, dtype=str)))), (j(b[0], vg[0]), j(b[1], vg[1]), j(np.array(b[2], dtype=object), np.array(vg[2], dtype=object)), j(b[4], vg[3])))
        elif p == 'doors':
            i = IN.inside(CAR, 'M', 0); Vi, Ui, Mi, Gi = i[0].arrays(); u = float(open(UF).read())
            for w, n in ((1, 'DoorsA'), (-1, 'DoorsB')): g, gl = TT.doors(w); V, U, M, G, N = arr(g); L, _ = R.bake(V, N, grey(M), np.zeros(len(V), bool), i[2], SKY, 30, 2, (Vi, grey(Mi))); L[..., 0] /= u; L = R.smooth_bake(V, N, L, M, 2); k = np.char.startswith(M, 'tz_') | np.char.startswith(M, 'tr_'); L[k, :, 0] = 0; keep(n, (V, U, M, N, L), garr(gl))
        else:
            g = getattr(CAR, p)(); V, U, M, G, N = arr(g); L, _ = R.bake(V, N, np.full(len(V), .08), np.zeros(len(V), bool), [], (.82, .3, .3), 25, 1); L[..., 0] = 0; keep(p, (V, U, M, N, L))
        print('%.0f s' % (time.time() - t0), flush=True)
