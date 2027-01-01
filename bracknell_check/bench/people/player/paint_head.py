"""The player's head picture, from one of Rocketbox' (Construction_Male_08, MIT licence): darker skin, his hairline, his brows, a smooth forehead, cropped curls painted on the scalp, two patches for the glasses.
No photo is used.     python paint_head.py      -> WORK/head_colour.png, head_normal.png (green up), head_rough.png"""
import os, sys
import bpy, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter, map_coordinates, binary_dilation, zoom, distance_transform_edt
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.environ.get('ROCKETBOX', '/home/claude/rocketbox/repo'); WORK = os.environ.get('WORK', '/tmp/player'); os.makedirs(WORK, exist_ok=True)
sys.path[:0] = [os.path.join(HERE, '..', 'r2'), os.path.join(HERE, '..')]
T = LIB + '/Assets/Avatars/Professions/Construction_Male_08/Textures/m108_head_'; 
def places():
    """where every dot of the picture lies on the head, metres from between the eyes; nan off the skin"""
    Z = np.load(os.path.join(HERE, 'face.npz')); V, F, U, eye = Z['V'].astype(float), Z['F'].astype(int), Z['U'], Z['eye']; px = np.c_[U[:, 0] * 2048, (1 - U[:, 1]) * 2048] - .5; F = F[(~eye[F]).all(1)]; P = np.full((2048, 2048, 3), np.nan, np.float32)
    for t in F:
        a, b, c = px[t]; x0, y0 = np.floor(px[t].min(0) - 1).astype(int); x1, y1 = np.ceil(px[t].max(0) + 1).astype(int); d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-6: continue
        yy, xx = np.mgrid[max(y0, 0):min(y1, 2047) + 1, max(x0, 0):min(x1, 2047) + 1]; p = ((xx - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (yy - a[1])) / d; q = ((b[0] - a[0]) * (yy - a[1]) - (xx - a[0]) * (b[1] - a[1])) / d; ok = (p >= -.02) & (q >= -.02) & (p + q <= 1.02); P[yy[ok], xx[ok]] = (1 - p[ok] - q[ok])[:, None] * V[t[0]] + p[ok][:, None] * V[t[1]] + q[ok][:, None] * V[t[2]]
    return P
I = lambda n: np.asarray(Image.open(T + n + '.tga').convert('RGB')).astype(np.float32)
C, N, S = I('color'), I('normal'), I('specular')[..., :1]; P = places(); rng = np.random.default_rng(11); H = 2048
step = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); yy, xx = np.mgrid[0:H, 0:H].astype(np.float32); skin = np.isfinite(P[..., 0]) & (yy < 1400); R = np.where(skin[..., None], P, 0); ang = np.arctan2(np.abs(R[..., 1]), R[..., 0] + .035)
NEW = ([0, .6, 1.0, 1.17, 1.31, 1.45, 1.56, 1.61, 1.66, 1.71, 1.76, 1.81, 3.2], [.0915, .0900, .0865, .0830, .0775, .0700, .0580, .0390, .0160, -.0060, -.0200, -.0270, -.2]); OLD = ([0, .55, .83, 1.18, 1.43, 1.47, 1.50, 1.56, 1.64, 1.68, 1.72, 1.80, 3.2], [.088, .086, .080, .0715, .0675, .0575, .0465, .032, .027, .018, .004, -.003, -.2])
def noise(s, seed): g = np.random.default_rng(seed).normal(size=(H // s + 2, H // s + 2)).astype(np.float32); return zoom(g, s, order=1)[:H, :H]
new, old = (R[..., 2] - np.interp(ang, *q) for q in (NEW, OLD)); front = (ang < 1.81) & skin & (R[..., 2] > -.034)
pg = Image.new('L', (H, H), 0); L_ = [(0, 0), (700, 0), (700, 596), (430, 596), (392, 630), (362, 700), (345, 860), (335, 960), (0, 990)]; [ImageDraw.Draw(pg).polygon([(x if k else 2047 - x, y) for x, y in L_], fill=255) for k in (0, 1)]; SIDE = gaussian_filter(np.asarray(pg).astype(np.float32) / 255, 5) * ~front          # where his hair lies behind the temples
CLEAN = skin & (old < -.007) & (yy < 470) & (np.abs(xx - 1023) < 300)          # where the library's man has plain skin
def fill(A, M, deep=6, far=((0, 90), (90, 70), (-90, 70), (150, 100), (-150, 100), (230, 60), (-230, 60), (0, 160)), rounds=900, k=4):
    """dots in M take the soft colour of what is round them, and the fine grain of skin further down"""
    soft = np.stack([gaussian_filter(A[..., i], deep) for i in range(A.shape[2])], -1); fine = A - soft; y0, y1 = np.flatnonzero(M.any(1))[[0, -1]]; x0, x1 = np.flatnonzero(M.any(0))[[0, -1]]; y0, x0, y1, x1 = max(y0 - 2 * k, 0), max(x0 - 2 * k, 0), min(y1 + 2 * k, H), min(x1 + 2 * k, H); y1 -= (y1 - y0) % k; x1 -= (x1 - x0) % k; m = M[y0:y1, x0:x1]; a = A[y0:y1, x0:x1]; h, w = m.shape; w_ = (~m).astype(np.float32); cell = lambda q: q.reshape(h // k, k, w // k, k).sum((1, 3)); cw = cell(w_); g = np.stack([cell(a[..., i] * w_) / np.maximum(cw, 1) for i in range(a.shape[2])], -1); hole = cw < k * k * .5; g[hole] = g[~hole].mean(0)
    for _ in range(rounds): q = np.pad(g, ((1, 1), (1, 1), (0, 0)), 'edge'); q = (q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]) / 4; g[hole] = q[hole]
    low = np.stack([gaussian_filter(zoom(g[..., i], k, order=1), k) for i in range(a.shape[2])], -1); out = A.copy(); ys, xs = np.nonzero(M); gr = np.zeros((len(ys), A.shape[2]), np.float32); todo = np.ones(len(ys), bool)
    for dx, dy in far: u, v = np.clip(ys + dy, 0, H - 1), np.clip(xs + dx, 0, H - 1); ok = todo & ~M[u, v] & skin[u, v] & CLEAN[u, v]; gr[ok] = fine[u[ok], v[ok]]; todo &= ~ok
    out[ys, xs] = low[ys - y0, xs - x0] + gr; e = gaussian_filter(M.astype(np.float32), 2.)[..., None]; return A * (1 - np.clip(e * 2, 0, 1)) + out * np.clip(e * 2, 0, 1) if A.shape[2] > 1 else out
# ---- 1. skin where the library's man has hair and the player has none
gap = front & (old > -.0062) & (new < .0012) & (yy > 150); gap = (binary_dilation(gap, iterations=34) & front & (new < .0012) & (yy > 150) & (yy < 640)) | gap; gap &= ~((xx > 940) & (xx < 1106) & (yy < 236)); C = fill(C, gap); N = fill(N, gap); S = fill(S, gap)
# ---- 2. no lines on the forehead
line = skin & (yy > 372) & (yy < 476) & (np.abs(xx - 1023.5) < 262 - .35 * np.maximum(yy - 420, 0) * 2) & (new < -.004); q = gaussian_filter(line.astype(np.float32), 9)[..., None]
for A, d in ((C, 7), (N, 5)): L = np.stack([gaussian_filter(A[..., i], d) for i in range(3)], -1); flat = np.stack([gaussian_filter(A[..., i], 34) for i in range(3)], -1); fine = A - L; fine = np.where(yy[..., None] < 440, np.roll(fine, 68, axis=0), np.roll(fine, 108, axis=0)); A[:] = A * (1 - q) + (flat + np.clip(fine, -14, 14)) * q
# ---- 3. brows a little higher, as he has them
up = 12 * np.exp(-((np.abs(xx - 1023.5) - 135) / 118) ** 4) * np.exp(-((yy - 492) / 62) ** 4); src = yy + up
for A in (C, N, S):
    for i in range(A.shape[2]): z = map_coordinates(A[380:640, 700:1350, i], [src[380:640, 700:1350] - 380, xx[380:640, 700:1350] - 700], order=1, mode='nearest'); A[380:640, 700:1350, i] = z
# ---- 4. tone: skin, lips
Cs = np.stack([gaussian_filter(C[..., i], 3) for i in range(3)], -1); TONE = np.array([.835, .800, .800]); keep = (yy > 1180) & (xx < 760) & ~skin          # mouth, teeth, eyes
T_ = C * TONE; T_ = T_.mean(-1, keepdims=True) + (T_ - T_.mean(-1, keepdims=True)) * 1.04; C = np.where(keep[..., None], C, T_)
ly, lx = (yy - 828) / 31., (xx - 1023.5) / 108.; lip = np.clip(1.25 - (np.abs(lx) ** 2.2 + np.abs(ly) ** 2), 0, 1) ** .7 * (np.abs(lx) < 1.05); red = C[..., 0] - C[..., 1]; C = C * (1 + lip[..., None] * np.where(yy[..., None] < 827, np.array([-.13, -.13, -.07]), np.array([.03, -.05, .02])))
# ---- 5. hair: nearly black, short
thin = 1 - .80 * step(-R[..., 2], -.014, .020) * (ang < 1.9); soft = step(new + .0011 * noise(9, 1) + .0008 * noise(23, 2), -.0008, .0020) * front * np.clip(thin + .30 * noise(3, 4) * (thin < .99), 0, 1) + SIDE * np.clip(step(122 - Cs.mean(-1), -4, 22), 0, 1); g = C.mean(-1, keepdims=True); 
def pelt():
    import player; ends = []
    for _ in range(12): l, a = player.rings(128, 128, rng, int(rng.integers(20, 28))); ends.append(Image.fromarray((np.dstack([l / np.maximum(a, .35), np.clip(a * 1.25, 0, 1)]) * 255).clip(0, 255).astype('uint8'), 'LA'))
    cap = Image.new('L', (H // 2, 1100), 14)
    for j in range(5200): q = int(rng.uniform(34, 58)); t = ends[int(rng.integers(0, 12))].rotate(float(rng.uniform(0, 360)), Image.BICUBIC).resize((q, q), Image.LANCZOS); l, m = t.split(); l = l.point(lambda v: int(v * (.35 + .55 * j / 5200))); cap.paste(l, (int(rng.uniform(-q / 2, H // 2 - q / 2)), int(rng.uniform(-q / 2, 1100 - q / 2))), m)
    k = np.zeros((H, H), np.float32); c = np.asarray(cap).astype(np.float32) / 255; k[:1100, :H // 2] = c; k[:1100, H // 2:] = c[:, ::-1]; return k
K = pelt(); dark = np.array([27, 20, 16.]) + np.clip(K * 1.15, 0, 1)[..., None] * (np.array([112, 84, 66.]) - [27, 20, 16]); C = C * (1 - soft[..., None]) + dark * soft[..., None]
Kh = gaussian_filter(K, 1.1); ky, kx = np.gradient(Kh); nk = np.dstack([-kx * 5., ky * 5., np.ones_like(kx)]); nk = nk / np.linalg.norm(nk, axis=2)[..., None]; N = N * (1 - soft[..., None]) + (nk * .5 + .5) * 255 * soft[..., None]
im = Image.fromarray(np.clip(C, 0, 255).astype(np.uint8)); k = 2; big = Image.new('L', (H, 1000), 0); d = ImageDraw.Draw(big)
gy, gx = np.gradient(gaussian_filter(np.where(skin, new, 0), 5)); cand = np.argwhere(front & (new > -.0016) & (new < .0035) & (yy < 640) & (yy > 130)); 
for y, x in cand[rng.choice(len(cand), 5200)]:          # single short hairs over the line
    v = np.array([gx[y, x], gy[y, x]]); v = v / (np.linalg.norm(v) + 1e-9); a = rng.normal() * .75; v = np.array([v[0] * np.cos(a) - v[1] * np.sin(a), v[0] * np.sin(a) + v[1] * np.cos(a)]); l = rng.uniform(7, 17); m = v * l / 2 + np.array([-v[1], v[0]]) * rng.normal() * 3; d.line([(x, y), (x + m[0], y + m[1]), (x + v[0] * l, y + v[1] * l)], fill=int(rng.uniform(110, 235)), width=1)
a = np.zeros((H, H), np.float32); a[:1000] = np.asarray(big).astype(np.float32) / 255; a = gaussian_filter(a, .55) * 1.25; C = C * (1 - np.clip(a, 0, .9)[..., None]) + np.array([30, 23, 20.]) * np.clip(a, 0, .9)[..., None]
# ---- 6. brows: fuller and darker: the library's hairs, and strokes over them
BY = [11, 14, 20, 30, 39, 47, 53]; zc = [15.4, 16.5, 19.0, 21.0, 21.2, 19.4, 17.0]; hh = [1.0, 2.7, 3.8, 4.0, 3.5, 2.5, .6]; yr, zr = np.abs(R[..., 1]) * 1e3, R[..., 2] * 1e3; inn = np.abs(zr - np.interp(yr, BY, zc)) / np.maximum(np.interp(yr, BY, hh), .3); B = skin & (yr > 11) & (yr < 53) & (R[..., 0] > 0); band = step(1.35 - inn, 0, .9) * B; C = C * (1 - .38 * band[..., None] * step(150 - C.mean(-1), 0, 70)[..., None]); C = C * (1 - .30 * band[..., None])
big = Image.new('L', (H, H), 0); d = ImageDraw.Draw(big); cand = np.argwhere(B & (inn < 1.05))
for y, x in cand[rng.choice(len(cand), 1900, p=np.clip(1.15 - inn[tuple(cand.T)] * .75, .12, 1) / np.clip(1.15 - inn[tuple(cand.T)] * .75, .12, 1).sum())]:
    s = 1 if x > 1023 else -1; u = yr[y, x]; rise = np.radians(np.interp(u, [11, 16, 26, 36, 50], [80, 62, 32, 6, -24]) + 9 * np.sign(np.interp(u, BY, zc) - zr[y, x]) + rng.normal() * 11); v = np.array([s * np.cos(rise), -np.sin(rise)]); l = rng.uniform(13, 27) * (.75 if u < 15 or u > 46 else 1); d.line([(x - v[0] * l / 2, y - v[1] * l / 2), (x + v[0] * l / 2, y + v[1] * l / 2)], fill=int(rng.uniform(80, 190)), width=1)
a = np.clip(gaussian_filter(np.asarray(big).astype(np.float32) / 255, .7) * 1.3, 0, .90) * step(1.45 - inn, 0, .5); C = C * (1 - a[..., None]) + np.array([30, 22, 19.]) * a[..., None]
# ---- 7. stubble a little denser, eyes dark brown, two patches for the glasses
beard = step(-R[..., 2], .058, .085) * skin * step(.155 + R[..., 2], .0, .03) * step(R[..., 0], -.085, -.045); lowc = np.stack([gaussian_filter(C[..., i], 5) for i in range(3)], -1); C = np.where(beard[..., None] > 0, lowc * (1 - .07 * beard[..., None]) + (C - lowc) * (1 + .35 * beard[..., None]), C)
e = np.hypot(xx - 540, yy - 1908); iris = step(62 - e, 0, 8) * (yy > 1700); gI = C.mean(-1, keepdims=True); C = C * (1 - iris[..., None]) + gI * np.array([.74, .50, .36]) * iris[..., None]; 
C[1500:1620, 1560:1700] = (17, 17, 19); C[1500:1620, 1740:1880] = (178, 176, 170); N[1480:1640, 1540:1900] = (128, 128, 255); S[1480:1640, 1540:1900] = 150; S = np.where(soft[..., None] > .5, S * .5, S)
off = ~np.isfinite(P[..., 0]) & ((yy < 1240) | (yy < 1470) & (xx > 310)); ds, (iy, ix) = distance_transform_edt(~np.isfinite(P[..., 0]), return_indices=True); pad = off & (ds < 420)
nk_ = skin & (R[..., 2] < -.090) & (R[..., 0] < -.056); qn = gaussian_filter(nk_.astype(np.float32), 14)[..., None] * (1 - soft[..., None]); flat = np.stack([gaussian_filter(np.where(skin, C[..., i], 0), 22) / np.maximum(gaussian_filter(skin.astype(np.float32), 22), .05) for i in range(3)], -1); grain = np.roll(C - np.stack([gaussian_filter(C[..., i], 4) for i in range(3)], -1), (330, 420), (0, 1)); C = C * (1 - qn) + (flat + np.clip(grain, -12, 12) * .8) * qn          # no streaks on the nape
neck = skin & (yy > 1010) & (yy < 1150) & (np.abs(xx - 1023) > 420) & (np.abs(xx - 1023) < 700); nc = np.median(C[neck], axis=0)
for A in (C, N, S): A[pad] = A[iy[pad], ix[pad]]
far_ = pad & (yy > 760); w_ = np.clip(ds / 30., 0, 1)[..., None] * far_[..., None]; C = C * (1 - w_) + nc * w_; N = N * (1 - w_) + np.array([128, 128, 255.]) * w_;           # past the edge of the net the edge goes on
Q = (.78 - .5 * S[..., 0] / 255) * 255; Q = np.where(np.hypot(xx - 540, yy - 1908) < 118, 32, Q); Q[1480:1640, 1540:1900] = 82          # eyes are wet, the glasses' frame shines
for A, n in ((C, 'colour'), (N, 'normal'), (np.repeat(Q[..., None], 3, 2), 'rough')): Image.fromarray(np.clip(A, 0, 255).astype(np.uint8)).save(os.path.join(WORK, 'head_%s.png' % n))
