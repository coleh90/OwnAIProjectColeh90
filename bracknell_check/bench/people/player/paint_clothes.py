"""The player's clothes, from two of Rocketbox' bodies (MIT licence): prints, names and stitched signs away, the watch's strap away, skin in the head's tone, cloth dyed.
    python paint_clothes.py      -> WORK/dye_colour.png, gold_colour.png, hoodie_colour.png, tee_normal.png, hoodie_normal.png (green up), tee_rough.png, hoodie_rough.png"""
import bpy, numpy as np
import parts
from parts import LIB, WORK, os
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom, binary_dilation, median_filter
from paint import N1, N2
H = 2048; yy, xx = np.mgrid[0:H, 0:H]; step = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); SKIN = np.array([150, 98, 69.])
def load(d, n): T = LIB + '/Assets/Avatars/Adults/%s/Textures/%s_body_' % (d, n); return [np.asarray(Image.open(T + k + '.tga').convert('RGB')).astype(np.float32) for k in ('color', 'normal', 'specular')]
def fill(A, M, far, deep=6, k=4, rounds=700, only=None):
    """dots in M take the soft colour of their surroundings and the fine grain of a spot `far` away"""
    M = binary_dilation(M, iterations=2); M[:8] = M[-8:] = False; M[:, :8] = M[:, -8:] = False; soft = np.stack([gaussian_filter(A[..., i], deep) for i in range(3)], -1); fine = A - soft; y0, y1 = np.flatnonzero(M.any(1))[[0, -1]]; x0, x1 = np.flatnonzero(M.any(0))[[0, -1]]; y0, x0 = max(y0 - 3 * k, 0), max(x0 - 3 * k, 0); y1, x1 = min(y1 + 3 * k, H), min(x1 + 3 * k, H); y1 -= (y1 - y0) % k; x1 -= (x1 - x0) % k; m = M[y0:y1, x0:x1]; a = A[y0:y1, x0:x1]; h, w = m.shape; f = (~m & (only[y0:y1, x0:x1] if only is not None else True)).astype(np.float32); cell = lambda q: q.reshape(h // k, k, w // k, k).sum((1, 3)); cw = cell(f); g = np.stack([cell(a[..., i] * f) / np.maximum(cw, 1) for i in range(3)], -1); hole = cw < k * k * .6; g[hole] = g[~hole].mean(0)
    for _ in range(rounds): q = np.pad(g, ((1, 1), (1, 1), (0, 0)), 'edge'); q = (q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]) / 4; g[hole] = q[hole]
    low = np.stack([gaussian_filter(zoom(g[..., i], k, order=1), k) for i in range(3)], -1); ys, xs = np.nonzero(M); gr = np.zeros((len(ys), 3), np.float32); todo = np.ones(len(ys), bool)
    for dy, dx in far: u, v = np.clip(ys + dy, 0, H - 1), np.clip(xs + dx, 0, H - 1); ok = todo & ~M[u, v]; gr[ok] = fine[u[ok], v[ok]]; todo &= ~ok
    out = A.copy(); out[ys, xs] = low[ys - y0, xs - x0] + gr; e = np.clip(gaussian_filter(M.astype(np.float32), 1.6)[..., None] * 1.6, 0, 1); return A * (1 - e) + out * e
def box(x0, y0, x1, y1): return (xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1)
def skinned(C, where):
    """the library's skin in the player's tone; the soft differences stay, a little stronger"""
    s = where * step(C[..., 0] - C[..., 2], 34, 62) * step(C[..., 0], 92, 128); s = gaussian_filter(s, 1.)[..., None]; m = np.median(C[s[..., 0] > .9], axis=0); print('   skin there', m.round(), 'share', (s[..., 0] > .5).mean().round(3)); return C * (1 - s) + np.clip(SKIN * (C / m) ** 1.12, 0, 255) * s
def save(n, A): Image.fromarray(np.clip(A if A.ndim == 3 else np.repeat(A[..., None], 3, 2), 0, 255).astype(np.uint8)).save(os.path.join(WORK, n + '.png'))
rough = lambda S: (.78 - .5 * S[..., 0] / 255) * 255
BODY = dict(tee=parts.body('Male_Adult_16'), hoodie=parts.body('Male_Adult_20'))
def places(which, y_lo, y_hi):          # where the dots of the picture lie on the body, metres
    z = BODY[which]; V, T, L, mi, uv, h = z['V'], z['T'], z['L'], z['mi'], z['uv'], int(z['h']); P = np.full((H, H, 3), np.nan, np.float32); px = np.c_[uv[:, 0] * H, (1 - uv[:, 1]) * H] - .5
    for t, l in zip(T[mi != h], L[mi != h]):
        q = px[l]
        if q[:, 1].max() < y_lo or q[:, 1].min() > y_hi: continue
        a, b, c = q; x0, y0 = np.floor(q.min(0) - 1).astype(int); x1, y1 = np.ceil(q.max(0) + 1).astype(int); d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-6: continue
        Y, X = np.mgrid[max(y0, 0):min(y1, H - 1) + 1, max(x0, 0):min(x1, H - 1) + 1]; p = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / d; r = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / d; ok = (p >= -.05) & (r >= -.05) & (p + r <= 1.05); P[Y[ok], X[ok]] = (1 - p[ok] - r[ok])[:, None] * V[t[0]] + p[ok][:, None] * V[t[1]] + r[ok][:, None] * V[t[2]]
    return P
from scipy.ndimage import distance_transform_edt
def round_about(which, *A):
    """past the edges of the net the edge goes on, so that no black creeps in"""
    ok = np.isfinite(places(which, 0, H)[..., 0]); d, (iy, ix) = distance_transform_edt(~ok, return_indices=True); m = (~ok) & (d < 60)
    for a in A: a[m] = a[iy[m], ix[m]]
# ---------------------------------------------------------------- T-shirt, jeans, shoes
C, N, S = load('Male_Adult_16', 'm019'); round_about('tee', C, N, S); shirt = box(655, 60, 1395, 1765) | box(0, 880, 640, 1180) | box(1405, 880, 2048, 1180)
C = fill(C, box(868, 1078, 1176, 1510), ((-690, 0),)); C = fill(C, box(996, 856, 1054, 910), ((0, 90), (0, -90)))          # the print on the chest, the sign at the neck
for b in ((140, 132, 262, 226), (1814, 140, 1944, 226)):          # an R in brown thread on the back pockets
    q = C[..., 0] - C[..., 2]; m = box(*b) & (q > np.median(q[box(*b)]) + 11); C = fill(C, m, ((14, 0), (-14, 0), (0, 16), (0, -16), (24, 12), (-24, 12), (30, -20)), deep=3)
arm = box(1425, 1172, 2048, 2048); Pw = places('tee', 1500, 1900); wrist = np.isfinite(Pw[..., 0]) & (np.abs(Pw[..., 1]) > .40) & (xx > 1480); strap = wrist & (yy > 1634) & (yy < 1756); print('strap', strap.sum())
far = ((-130, 0), (-180, 40), (120, 0)); C, N, S = fill(C, strap, far, only=wrist), fill(N, strap, far, deep=8, only=wrist), fill(S, strap, far, only=wrist)
for b in ((652, 1838, 712, 1916), (1334, 1838, 1394, 1916)): yq = (yy - 1770) * 1.125; C = fill(C, box(*b) & (gaussian_filter(C.mean(-1), 1) > 44) & ((xx < 420 + (305 + (yq - 75) * .53) / 1.125 - 7) | (xx > 900)) & ((xx > 1190 + (195 - (yq - 75) * .53) / 1.125 + 7) | (xx < 900)), ((0, -46), (0, 46), (40, 0)), deep=3)          # a name on the shoes
for b in ((505, 1570, 650, 1690), (1420, 1570, 1560, 1690)): q = box(*b) & (C.min(-1) > 120) & (C[..., 0] - C[..., 2] < 34); C[q] = np.median(C[q], axis=0)          # and under them
round_about('tee', C, N, S); C = skinned(C, (box(0, 1165, 625, 2048) | arm).astype(np.float32)); g = C[..., 1]; isblue = shirt & (C[..., 2] - C[..., 0] > 14); ref = np.median(g[isblue]); shade = np.clip(g / ref, .2, 1.7); soft = gaussian_filter((shirt & (C[..., 2] > C[..., 0] + 4)).astype(np.float32), .8)[..., None]; print('shirt share', (soft > .5).mean().round(3), 'ref', ref)
gold = np.array([205, 138, 52.]) * (shade[..., None] ** np.array([.85, 1.05, 1.35])); G = C * (1 - soft) + gold * soft; save('gold_colour', G); save('tee_normal', N); save('tee_rough', rough(S))
P = places('tee', 40, 1800); ok = np.isfinite(P[..., 0]); q = P[ok].astype(float); w = np.stack([N1(q + i * 3.1, .060) for i in range(3)], 1) * .030 + np.stack([N2(q + i * 1.7, .024) for i in range(3)], 1) * .012; v = .55 * N1(q + w, .095) + .34 * N2(q + w, .042) + .20 * N1(q + w * 1.5, .019) + .13 * N2(q + w * 1.5, .0085) + .05 * N1(q, .0032); crease = np.exp(-(np.abs(N1(q + w * 1.6 + 5., .046)) / .07) ** 2) * np.clip(.4 + N2(q, .07), 0, 1); v = v + .16 * crease; print('dye', np.percentile(v, [5, 25, 50, 75, 95]).round(2))
K = np.array([(70, 40, 62), (92, 54, 82), (122, 80, 110), (160, 122, 148), (206, 184, 198), (222, 206, 214)], float); at = np.array([-.50, -.16, .06, .17, .30, .60]); dye = np.stack([np.interp(v, at, K[:, i]) for i in range(3)], 1); D = np.zeros((H, H, 3), np.float32); D[ok] = dye; from scipy.ndimage import distance_transform_edt; iy, ix = distance_transform_edt(~ok, return_distances=False, return_indices=True); D = D[iy, ix]; T_ = C * (1 - soft) + D * (shade[..., None] ** 1.0) * soft; save('dye_colour', T_)
# ---------------------------------------------------------------- hoodie
C, N, S = load('Male_Adult_20', 'm027'); round_about('hoodie', C, N, S)
for b in ((134, 122, 250, 164), (1812, 122, 1950, 164)): C = fill(C, box(*b), ((44, 0), (50, 10), (-44, 0)), deep=4)          # the stitched arcs on the back pockets
C = skinned(C, ((yy > 1400) & ((xx < 560) | (xx > 1488))).astype(np.float32)); br = step(C[..., 0] - C[..., 2], 8, 20) * (C[..., 0] < 118) * ((xx > 560) & (xx < 1500) | (yy > 880) & (yy < 1440)); s = gaussian_filter(br.astype(np.float32), 1.)[..., None]; g = C.mean(-1); ref = np.median(g[s[..., 0] > .9]); print('hoodie share', (s > .5).mean().round(3), 'ref', ref); C = C * (1 - s) + np.array([47, 48, 55.]) * np.clip(g / ref, .15, 2.2)[..., None] ** 1.05 * s; save('hoodie_colour', C); save('hoodie_normal', N); save('hoodie_rough', rough(S))
