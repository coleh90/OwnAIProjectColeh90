"""What only the player has (job 42, second round): short dark curls, half-rim glasses, a hood on the back, a white T-shirt at the neck.  All drawn here; the face is shaped by eye in people2.py with MakeHuman's sliders.
No photograph is used by any of these files."""
import numpy as np
from PIL import Image
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from kit import Field, step, normals
from paint import N1, N2
from rig import unit
def unit_(q): return q / np.maximum(np.linalg.norm(q, axis=1), 1e-12)[:, None]
# ---------------------------------------------------------------- curls
LINE = ([0, .60, 1.00, 1.17, 1.45, 1.56, 1.63, 1.70, 2.00, 2.08, 2.30, 2.38, 2.56, np.pi], [.0955, .0945, .0925, .0885, .0770, .0610, .0280, -.0260, -.0240, -.0120, -.0130, -.0420, -.0620, -.0660])          # the hairline: the angle round the head from the front, the height over the eyes' middle
DEEP = ([-.07, -.02, .03, .07, .11, .16], [.012, .021, .033, .041, .046, .049])          # how far the curls stand off, by height
def round_(r): return np.abs(np.arctan2(r[:, 1], r[:, 0] + .035))
def inside(r): a = round_(r); return r[:, 2] - np.interp(a, *LINE) + .0030 * N1(r, .013) + .0016 * N2(r, .0055)          # metres above the hairline, which isn't drawn with a ruler
TILES = 4, 8          # pictures of tufts: across, up, in the right half of the hair's picture
def curls(V, T, N, E0, seed=5, every=.0057, thick=1.):
    """V, T, N: the head at rest, E0: what to take off for the eyes' frame -> a closed, lumpy cap (corners, triangles, UV) and some hundred small cards with painted ringlets on each (the same, and normals)"""
    from scipy.spatial import cKDTree
    rng = np.random.default_rng(seed); r = V - E0; d = inside(r); ears = (np.abs(r[:, 1]) > .070) & (r[:, 2] < -.007) & (r[:, 2] > -.058) & (r[:, 0] > -.116) & (r[:, 0] < -.058); on = (d > -.001) & ~ears; f = T[on[T].all(1)]; c0 = np.array([-.065, 0, .030]); bare = cKDTree(V[~on & (r[:, 2] > -.11)]); gone_ = lambda X: bare.query(X)[0]; fc = T[(on & (gone_(V) > np.where((round_(r) < 2.05) & (r[:, 2] < .012), .020, np.where((round_(r) < 1.75) & (r[:, 2] > .02), .017, .006))))[T].all(1)]          # how far the hair's edge is
    far = lambda q, D: np.interp(q[:, 2], *DEEP) * (.17 + .83 * step(D, .000, np.where(round_(q) < 1.5, .044, .028))) * (1 - .62 * step(-q[:, 2], -.022, .004) * (round_(q) < 2.05)) * thick
    u = np.unique(fc); m = np.full(len(V), -1); m[u] = np.arange(len(u)); cv, cf = V[u], m[fc];          # the cap ends a little inside the hairline, the curls don't
    cn = N[u]; cr = r[u]; D = gone_(V[u]); h = far(cr, D) * step(D, .004, .022) * np.clip(.50 + .16 * N1(cr, .012) + .12 * N2(cr, .006), .15, .85); cv = cv + cn * np.maximum(h, .0008)[:, None]; a = np.arctan2(cr[:, 1], cr[:, 0] + .035) / np.pi; cu = np.c_[.01 + .47 * (a + 1) / 2, .02 + .96 * (np.clip(cr[:, 2], -.08, .17) + .08) / .25]; jump = np.ptp(a[cf], axis=1) > 1; cu_ = cu[cf].copy(); cu_[jump] = np.where(cu_[jump][..., :1] < .25, cu_[jump] * [0, 1] + [.48, 0], cu_[jump])
    A = V[f]; ar = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1); n = 16000; i = rng.choice(len(f), n, p=ar / ar.sum()); w = rng.dirichlet([1, 1, 1], n); P = (A[i] * w[..., None]).sum(1); Q = (N[f[i]] * w[..., None]).sum(1); keep = []; t = cKDTree(P); gone = np.zeros(n, bool); edge = gone_(P) < .018
    for j in rng.permutation(n):
        if not gone[j]: keep.append(j); gone[t.query_ball_point(P[j], every * (.62 if edge[j] else 1.))] = True          # closer together along the hairline
    P, Q = P[keep], unit_(Q[keep]); rp = P - E0; dp = gone_(P); L = far(rp, dp); vs, fs, us, ns, k0 = [], [], [], [], 0; nx, ny = TILES
    for p, n_, l, r_, d_ in zip(P, Q, L, rp, dp):
        if l < .002 or (r_[2] < -.006 and np.arctan2(abs(r_[1]), r_[0] + .035) < 2.05): continue          # before the ears hair is short: painted, no curls
        ro = unit(r_ - c0); rim = d_ < .016; stand = not rim and rng.random() < .26; size = rng.uniform(.018, .026) * np.clip(l / .026, .45, 1.1) if stand else rng.uniform(.019, .026) * np.clip(l / .022, .55 if not rim else .55, 1.1 if not rim else .72); side = unit(np.cross(n_, rng.normal(size=3)))
        if stand: up = unit(n_ * .9 + ro * .3 + side * rng.normal() * .35); x = unit(np.cross(up, n_ + side * .2)); o = p + n_ * l * rng.uniform(.25, .50)          # some stand out of the cap
        else: lean = n_ + side * rng.normal() * (.60 if rim else .42); up = unit(np.cross(side, lean)); x = unit(np.cross(up, lean)); o = p + n_ * (max(l, .006) * (rng.uniform(.20, .95) if rim else rng.uniform(.52, .92))) - up * size * .5 + (np.array([0, 0, .0035]) if rim else 0)          # the others lie on it like tiles, curls seen from their ends
        x = -x if rng.random() < .5 else x; q = []; bow = .16 * size * (0 if stand else 1)
        for v_ in (0, .5, 1.):
            for u_ in (-.5, .5): q.append(o + x * u_ * size + up * v_ * size - ro * bow * ((2 * v_ - 1) ** 2 + .6))
        ti, tj = rng.integers(0, nx), rng.integers(0, ny // 2) + (0 if stand else ny // 2); uv = np.array([[.5 + (ti + .02 + .96 * (u_ + .5)) * .5 / nx, 1 - (tj + .98 - .96 * v_) / ny] for v_ in (0, .5, 1.) for u_ in (-.5, .5)]); g = np.array([[0, 1, 3], [0, 3, 2], [2, 3, 5], [2, 5, 4]]); nn = np.array([unit(.85 * ro + .30 * x * (1 if u_ > 0 else -1) + .30 * up * (2 * v_ - 1)) for v_ in (0, .5, 1.) for u_ in (-.5, .5)]); vs.append(np.array(q)); fs.append(g + k0); us.append(uv[g]); ns.append(nn); k0 += 6
    return (cv, cf, cu_), (np.concatenate(vs), np.concatenate(fs), np.concatenate(us), np.concatenate(ns)), c0, len(vs)
def ringlets(W, H, rng, many, wide=(.105, .16), bundle=5):
    """a tuft of ringlets, seen from the side -> light (0 to 1) and where there is hair, both H x W.  Every ringlet is a spiral of a few hairs; what runs in front is light, what runs behind dark"""
    from PIL import ImageDraw
    k = 2; L = Image.new('L', (W * k, H * k), 0); A = Image.new('L', (W * k, H * k), 0); dl, da = ImageDraw.Draw(L), ImageDraw.Draw(A)
    for _ in range(many):
        x0, y0, an = W * rng.uniform(.30, .70), H * rng.uniform(.86, .99), rng.normal() * .42; R = W * rng.uniform(*wide); pitch = R * rng.uniform(.9, 1.4); ln = H * rng.uniform(.40, .76); tu = ln / pitch; way = rng.choice([-1, 1]); s = np.linspace(0, 1, int(tu * 22) + 8); ph = way * 2 * np.pi * tu * s + rng.uniform(0, 6.28); bow = rng.normal() * .5; ca, sa = np.cos(an + bow * s), np.sin(an + bow * s); ax = np.cumsum(np.r_[0, sa[1:] * np.diff(s)]) * ln; ay = -np.cumsum(np.r_[0, ca[1:] * np.diff(s)]) * ln; grow = np.clip(.45 + 1.0 * s, 0, 1) * np.clip((1.06 - s) * 5, .25, 1); strands = [(rng.normal() * R * .15, rng.uniform(.88, 1.1), rng.normal() * .16) for _ in range(bundle)]; seg = []
        for off, rr, dp in strands:
            a = np.cos(ph + dp) * R * rr * grow; b = np.sin(ph + dp) * R * .45 * rr * grow + off; x = x0 + ax + a * ca - b * sa; y = y0 + ay + a * sa + b * ca; z = np.sin(ph + dp); seg += [(z[i], x[i], y[i], x[i + 1], y[i + 1], s[i]) for i in range(len(s) - 1)]
        for z, x1, y1, x2, y2, si in sorted(seg): c = int(np.clip(60 + 95 * max(z, -.5) + 70 * np.exp(-((z - .75) / .22) ** 2) + rng.normal() * 12, 6, 240)); w = max(1, int(round(k * W * .0125))); dl.line([(x1 * k, y1 * k), (x2 * k, y2 * k)], fill=c, width=w); da.line([(x1 * k, y1 * k), (x2 * k, y2 * k)], fill=255, width=w)
    f = lambda q: np.asarray(q.resize((W, H), Image.LANCZOS), np.float32) / 255; return f(L), f(A)
def rings(W, H, rng, many, wide=(.055, .165), bundle=4):
    """the same curls seen from their ends: rings, hooks and spirals one over the other, the lower ones darker"""
    from PIL import ImageDraw
    k = 2; L = Image.new('L', (W * k, H * k), 0); A = Image.new('L', (W * k, H * k), 0); dl, da = ImageDraw.Draw(L), ImageDraw.Draw(A)
    for j in range(many):
        an, far = rng.uniform(0, 6.28), .34 * np.sqrt(rng.random()); cx, cy, R = W * (.5 + far * np.cos(an)), H * (.5 + far * np.sin(an)), W * rng.uniform(*wide); tu = rng.uniform(.55, 1.7); way = rng.choice([-1, 1]); s = np.linspace(0, 1, int(tu * 30)); th = way * 2 * np.pi * tu * s + rng.uniform(0, 6.28); sq, tilt = rng.uniform(.62, 1.), rng.uniform(0, 3.14); a0 = rng.uniform(0, 6.28); deep = .30 + .70 * (j + 1) / many
        for _ in range(bundle):
            rr = R * (1 - .50 * s * rng.uniform(.8, 1.2)) * rng.uniform(.90, 1.10); ox, oy = rng.normal(size=2) * R * .09; a, b = rr * np.cos(th), rr * np.sin(th) * sq; x = cx + ox + a * np.cos(tilt) - b * np.sin(tilt); y = cy + oy + a * np.sin(tilt) + b * np.cos(tilt); g = np.cos(th - a0); w = max(1, int(round(k * W * .0100)))
            for i in range(len(s) - 1): c = int(np.clip(deep * (70 + 45 * g[i] + 110 * max(g[i], 0) ** 6) + rng.normal() * 9, 6, 245)); q = [(x[i] * k, y[i] * k), (x[i + 1] * k, y[i + 1] * k)]; dl.line(q, fill=c, width=w); da.line(q, fill=255, width=w)
    f = lambda q: np.asarray(q.resize((W, H), Image.LANCZOS), np.float32) / 255; return f(L), f(A)
def curl_picture(path, dark=(20, 14, 11), light=(150, 106, 80), size=2048, seed=3):
    """left half: the cap, closed: the same curls, small and dark; right half: 32 pictures of curls, the upper 16 from the side, the lower 16 from their ends"""
    from scipy.ndimage import distance_transform_edt
    rng = np.random.default_rng(seed); K, A = np.zeros((size, size), np.float32), np.zeros((size, size), np.float32); nx, ny = TILES; w, h = size // 2 // nx, size // ny; ends = []
    for j in range(ny):
        for i in range(nx):
            l, a = ringlets(w, h, rng, int(rng.integers(5, 8))) if j < ny // 2 else rings(w, h, rng, int(rng.integers(20, 28))); e = np.minimum(np.minimum(np.arange(w), np.arange(w)[::-1])[None, :], np.minimum(np.arange(h), np.arange(h)[::-1])[:, None]); l = l / np.maximum(a, .35) * (.72 if j < ny // 2 else 1.); a = np.clip(a * 1.25, 0, 1) * np.clip(e / 5., 0, 1); K[j * h:(j + 1) * h, size // 2 + i * w:size // 2 + (i + 1) * w] = l; A[j * h:(j + 1) * h, size // 2 + i * w:size // 2 + (i + 1) * w] = a
            if j >= ny // 2: ends.append(Image.fromarray((np.dstack([l, a]) * 255).clip(0, 255).astype('uint8'), 'LA'))
    cap = Image.new('L', (size // 2, size), 8); sx, sy = .47 * size / .58 * .024, .96 * size / .25 * .024          # one picture is 24 mm wide on the head: so many pixels across and up
    for j in range(1500): t = ends[int(rng.integers(0, len(ends)))].rotate(float(rng.uniform(0, 360)), Image.BICUBIC).resize((int(sx), int(sy)), Image.LANCZOS); g, m = t.split(); g = g.point(lambda v: int(v * (.30 + .45 * j / 1500))); cap.paste(g, (int(rng.uniform(-sx / 2, size // 2 - sx / 2)), int(rng.uniform(-sy / 2, size - sy / 2))), m)
    K[:, :size // 2] = np.asarray(cap, np.float32) / 255; A[:, :size // 2] = 1; o = distance_transform_edt(A < .45, return_distances=False, return_indices=True); K = np.where(A < .45, K[o[0], o[1]], K); C = np.array(dark) / 255 + np.clip(K, 0, 1)[..., None] * (np.array(light) - np.array(dark)) / 255; Image.fromarray((np.dstack([C, A]) * 255).round().astype('uint8'), 'RGBA').save(path, optimize=True); return C[A > .5].mean(0)
def brow(r):
    """r: places from the eyes' middle -> how much of a brow's hair lies there (0 to 1): a band that rises to three fifths and falls, short strokes that begin upright and lie down"""
    y, z = np.abs(r[:, 1]) * 1e3, r[:, 2] * 1e3; Y = [10.5, 14, 20, 28, 36, 43, 50]; zc = np.interp(y, Y, [17.4, 18.3, 20.2, 21.6, 21.4, 19.8, 16.9]); h = np.interp(y, [9, 11.5, 14, 20, 28, 36, 43, 51], [.2, 2.8, 3.9, 4.6, 4.8, 4.1, 2.9, .5]); a = np.radians(np.interp(y, [10, 16, 26, 36, 50], [78, 62, 34, 8, -22])); u, v = (y * np.cos(a) + z * np.sin(a)) * 1e-3, (-y * np.sin(a) + z * np.cos(a)) * 1e-3; side = np.where(r[:, 1] > 0, .31, 0)
    hair = N2(np.c_[u * .16 + side, v, v * 0], .00062) * .5 + N1(np.c_[u * .25 + side, v, v * 0 + .2], .0011) * .5; d = np.abs(z - zc + 1.3 * N1(np.c_[u + side, v, v * 0], .0045)) / np.maximum(h, .2); k = step(1.22 - d, 0, .60) * (r[:, 0] > -.02) * (y > 8.5) * (y < 53); return np.clip(k * (.95 + .38 * hair), 0, .95)
# ---------------------------------------------------------------- half-rim glasses
def halfrim(V0, ze, front, side):
    """V0: the bridge of the nose; ze: the height of the eyes; front(y, z): how far forward the face is there; side(x, z): how wide the head is there -> corners, triangles, which are light (the thin lower rim)"""
    V, T, light = [], [], []
    def bar(pts, rz, ry, pale=False, flat=None):
        pts = np.asarray(pts, float); tn = unit_(np.gradient(pts, axis=0)); a = np.cross(tn, (1., 0, 0)); a = np.where(np.linalg.norm(a, axis=1)[:, None] < 1e-6, (0, 0, 1.), a); a = unit_(a); b = unit_(np.cross(tn, a)); base = len(V); n = len(pts)
        for p, u, w in zip(pts, a, b): V.extend([p + rz * u + ry * w, p - rz * u + ry * w, p - rz * u - ry * w, p + rz * u - ry * w])
        for i in range(n - 1):
            for k in range(4): x, y, z, w = base + 4 * i + k, base + 4 * i + (k + 1) % 4, base + 4 * i + 4 + (k + 1) % 4, base + 4 * i + 4 + k; T.extend([(x, y, z), (x, z, w)]); light.extend([pale] * 2)
        T.extend([(base, base + 2, base + 1), (base, base + 3, base + 2)]); e = base + 4 * (n - 1); T.extend([(e, e + 1, e + 2), (e, e + 2, e + 3)]); light.extend([pale] * 4)
    x0 = V0[0] + .0045; back = lambda y: x0 - 1.1 * np.maximum(np.abs(y) - .012, 0) ** 1.35; top = ze + .0138; low = ze - .0236; yi, yo = .0094, .0672; x0 += max([0] + [front(s * y, z) + .0034 - back(y) for s in (1, -1) for y in np.linspace(yi, yo, 12) for z in (top, top - .006, low)])
    for s in (1, -1):
        y = np.linspace(yi, yo, 9); z = top + .0012 * np.sin(np.pi * (y - yi) / (yo - yi)) - .0010 * ((y - yi) / (yo - yi)) ** 2; bar(np.c_[back(y), s * y, z], .0015, .0012)
        t = np.linspace(np.pi, 2 * np.pi, 21); my, hy = (yi + yo) / 2, (yo - yi) / 2 - .0012; py = my + hy * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .42; pz = top - .001 + (top - .001 - low) * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** .42; py = np.where(py < my, py + .0035 * (top - pz) / (top - low), py); bar(np.c_[back(py), s * py, pz], .00035, .0005, True)
        xh = back(np.array([yo]))[0]; xe = ze * 0 - .088; zs = lambda x: top - .0008 - .0085 * np.clip((xh - x) / (xh - xe), 0, 1) ** 1.6; xs = np.linspace(xh - .006, xe, 12); ys = np.array([max(side(s, x, zs(x)) + .0020, yo + .0045) for x in xs]); ys = np.maximum.accumulate(ys); ys[1:-1] = np.maximum(ys[1:-1], (ys[:-2] + ys[2:]) / 2); bar(np.r_[[(xh + .0004, s * (yo - .0010), top - .0003), (xh - .0015, s * (yo + .0030), top - .0005)], np.c_[xs, s * ys, [zs(x) for x in xs]]], .0016, .0007)
    bar([(x0 - .0003, -yi, top), (x0 + .0018, -.004, top + .0012), (x0 + .0018, .004, top + .0012), (x0 - .0003, yi, top)], .0013, .0011); return np.array(V), np.array(T), np.array(light)
# ---------------------------------------------------------------- the hood
def hood(nk, ax, shoulders, seed=4, h=.0030):
    """nk: the foot of the neck, ax: up the neck, shoulders: the cloth it lies on (tree) -> corners, triangles: a hood that lies on the back, open at the top"""
    F = Field(nk + [-.20, -.19, -.20], nk + [.11, .19, .14], h)
    for s in (1, -1): F.rod(nk + [.073, s * .004, -.046], nk + [.062, s * .040, -.014], .0060, .0085, .010); F.rod(nk + [.062, s * .040, -.014], nk + [.030, s * .078, .022], .0085, .0135, .016); F.rod(nk + [.030, s * .078, .022], nk + [-.040, s * .090, .036], .0135, .0180, .020); F.rod(nk + [-.040, s * .090, .036], nk + [-.105, s * .050, .028], .0180, .0230, .022)
    F.rod(nk + [-.105, .050, .030], nk + [-.105, -.050, .030], .025, .025, .02); F.egg(nk + [-.098, 0, -.030], (.040, .092, .080), .035)
    F.do(lambda P: 0 - (np.linalg.norm((P - nk - [-.052, 0, .066]) / [.050, .062, .074], axis=1) - 1) * .060, None, None, 'both', .012)          # one looks into it from above
    def folds(P): q = P - nk; a = np.arctan2(q[:, 1], -q[:, 0] + .02); u = np.linalg.norm(q * [1, 1, .6], axis=1); w = a * 3.1 + 2.4 * N1(P + seed, .07) + u * 13; r = (1 - np.abs(((w + .5) % 1 - .5) * 2)) ** 2; return .0062 * r * step(-q[:, 0], -.02, .05) + .0030 * N1(P - seed, .035) + .0012 * N2(P, .012)
    F.push(folds)
    def lie(P):          # it lies on the shoulders, not in them
        out = np.zeros(len(P))
        for j, p in enumerate(P):
            z = shoulders.find_nearest(Vector(p), .08); out[j] = (Vector(p) - z[0]).dot(z[1]) if z[0] is not None else .08
        return .003 - out
    F.do(lie, None, None, 'both', .004); V, T = F.mesh(); return V, T
def ring_uv(V, T, nk, ax):
    """what lies round the neck, laid flat: along it round the neck, across it round its own thickness -> places for every corner of every triangle"""
    q = V - nk; z = q @ ax; r = q - np.outer(z, ax); f = np.arctan2(r[:, 1], -r[:, 0]); R = np.hypot(r[:, 0], r[:, 1]); rc = np.interp(np.abs(f), [0, 1.2, 2.2, np.pi], [.098, .092, .084, .066]); zc = np.interp(np.abs(f), [0, .6, 1.2, 2.2, np.pi], [-.010, .010, .036, .016, -.010]); s = np.arctan2(R - rc, z - zc); u, v = f / (2 * np.pi) + .5, s / (2 * np.pi) + .5; u, v = u[T].copy(), v[T].copy()          # cut in front and underneath
    for a in (u, v): j = np.ptp(a, axis=1) > .5; a[j] = np.where(a[j] < .5, a[j] + 1, a[j])
    return np.stack([u * .62, v * .30], -1)
def band(loop, ax, nk, up=.009, down=.012, inward=.0035):
    """a white T-shirt's edge inside the collar.  loop: the edge of what is worn over it, in order"""
    c = loop.mean(0); r = loop - c; r = r - np.outer(r @ ax, ax); d = unit_(r); a = loop - d * inward - ax * down; b = loop - d * (inward + .0015) + ax * up; n = len(loop); V = np.concatenate([a, b]); i = np.arange(n); j = (i + 1) % n; i, j = (k[np.abs(np.arctan2(r[i, 1], r[i, 0])) < .80] for k in (i, j)); return V, np.concatenate([np.c_[i, j, j + n], np.c_[i, j + n, i + n]])          # only in front, where one sees it
