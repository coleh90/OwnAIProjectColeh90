"""Somebody with Rocketbox' bones at the wheel: eyes, wrists and ankles where the first drivers have them (../body.py sitting), the legs and arms bend to reach them, and the fingers close joint by joint until they lie on the rim.
0 is the middle of the steering wheel, metres, x forward, y left, z up; the rim: 36 cm across, 3.3 cm thick, leaning by 26.05 degrees, as in all ten kinds of cars.
    python seat.py <out/drivers.json.gz> ...      measures such files again"""
import gzip, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'r2'), os.path.join(HERE, '..')]
import body, people2
from rig import two, frame, shortest, part, twist, rot, ry, rz, unit
A_ = np.radians(26.05); U_, Y_, F_ = np.array([np.sin(A_), 0, np.cos(A_)]), np.array([0, 1., 0]), np.array([np.cos(A_), 0, -np.sin(A_)])
def to_rim(X): c = X @ np.array([U_, Y_, F_]).T; return np.hypot(np.hypot(c[:, 0], c[:, 1]) - .180, c[:, 2]) - .0165
def drive(d, p, lean=21., nod=2., say=print):
    """d: dict(V, N corners and normals at rest, W weights, names the bones of W, B rest places, up, order); p: who he is for body.sitting (tall, shoulder, hold, hand, ...) -> corners, normals at the wheel, the bones' places and turns"""
    J = body.sitting(p); B = {n: np.array(M) for n, M in d['B'].items()}; up, order = d['up'], d['order']; at = lambda n: B[n][:3, 3]; b = lambda s, q: 'Bip01 %s %s' % (s, q); turn = {}
    for n, a in (('Bip01 Pelvis', -lean - 7), ('Bip01 Spine', -lean - 3), ('Bip01 Spine1', -lean + 1), ('Bip01 Spine2', -lean + 7), ('Bip01 Neck', -5), ('Bip01 Head', nod)): turn[n] = ry(a)
    def go(shift):
        O, R = {}, {}
        for n in order: u = up[n]; R[n] = turn.get(n, R[u] if u else np.eye(3)); O[n] = at(n) + shift if u is None else O[u] + R[u] @ (at(n) - at(u))
        return O, R
    O, R = go(np.zeros(3)); shift = J['eye'] - (O['Bip01 LEye'] + O['Bip01 REye']) / 2; O, R = go(shift); y = np.array([0, 1., 0]); names = d['names']; W, V = d['W'], d['V']; main = W.argmax(1)
    for s, q in (('L', 1), ('R', -1)):          # legs
        a, k, f, t = (b(s, z) for z in ('Thigh', 'Calf', 'Foot', 'Toe0')); la, lb = np.linalg.norm(at(k) - at(a)), np.linalg.norm(at(f) - at(k)); kn, an = two(O[a], J['an' + s], la, lb, (.35, q * (.30 if q > 0 else .16), 1.)); ax = np.cross(kn - O[a], an - kn); ax = ax * np.sign(ax @ y or 1.); turn[a] = frame(kn - O[a], ax) @ frame(at(k) - at(a), y).T; turn[k] = frame(an - kn, ax) @ frame(at(f) - at(k), y).T; toe = at(t) - at(f); yaw = np.degrees(np.arctan2(toe[1], toe[0])); z = J['toe' + s] - J['an' + s]; turn[f] = rz(np.degrees(np.arctan2(z[1], z[0]))) @ ry(-np.degrees(np.arctan2(z[2], np.hypot(z[0], z[1]))) - 8) @ rz(-yaw); O, R = go(shift)
    def posed(sel): out = np.zeros((len(sel), 3)); [out.__iadd__(W[sel, i:i + 1] * ((V[sel] - at(n)) @ R[n].T + O[n])) for i, n in enumerate(names) if W[sel, i].any()]; return out / W[sel].sum(1, keepdims=True)
    for s, q in (('L', 1), ('R', -1)):          # arms and hands
        cl, a, f, h = (b(s, z) for z in ('Clavicle', 'UpperArm', 'Forearm', 'Hand')); fi = lambda i, j='': b(s, 'Finger%d%s' % (i, j)); x = unit(at(fi(2)) - at(h)); y_ = at(fi(1)) - at(fi(4)); y_ = unit(y_ - x * (y_ @ x)); rest = np.array([x, y_, np.cross(x, y_) * (-1 if s == 'L' else 1)]); H = J['hand' + s]; hand = H.T @ rest; la, lb = np.linalg.norm(at(f) - at(a)), np.linalg.norm(at(h) - at(f)); pole = (0, q * (.50 if q > 0 else .30), -1.); base = R[up[cl]]; bend0 = np.cross(at(f) - at(a), at(h) - at(f)); palm = [i for i in np.flatnonzero(main == names.index(h))]; wr = J['wr' + s].copy(); fingers = [i for i in range(len(names)) if names[i].startswith(b(s, 'Finger'))]
        def place(wr):
            turn.pop(cl, None); O, R = go(shift); sh = O[a].copy()
            for _ in range(4): el, w_ = two(sh, wr, la, lb, pole); c = part(shortest(base @ (at(f) - at(a)), el - sh), .22); turn[cl] = c @ base; sh = O[cl] + turn[cl] @ (at(a) - at(cl))
            el, w_ = two(sh, wr, la, lb, pole); ax = np.cross(el - sh, w_ - el); U = frame(el - sh, ax) @ frame(at(f) - at(a), bend0).T; L = frame(w_ - el, ax) @ frame(at(h) - at(f), bend0).T; turn[a] = part(twist(U @ (turn[cl]).T, unit(el - sh)), -.35) @ U; turn[f] = part(twist(hand @ L.T, unit(w_ - el)), .50) @ L; turn[h] = hand
        back = H[2]
        for _ in range(7): place(wr); O, R = go(shift); gap = to_rim(posed(np.array(palm))).min(); wr = wr - back * (gap - .0008)          # the palm comes down on the rim
        place(wr); O, R = go(shift); ax = np.cross(H[0], -back); far = {}
        def close(n, axis, most, seg, step=2.):
            base_ = R[n].copy(); a_ = 0.
            while a_ < most:
                turn[n] = rot(axis, a_ + step) @ base_; O2, R2 = go(shift); O.update(O2); R.update(R2)
                if to_rim(posed(seg)).min() < .0006: turn[n] = rot(axis, a_) @ base_; O2, R2 = go(shift); O.update(O2); R.update(R2); break
                a_ += step
            return a_
        for i in range(1, 5):
            seg = [np.flatnonzero(W[:, names.index(fi(i, j))] > .45) for j in ('', '1', '2')]; far[i] = [close(fi(i), ax, 78, np.concatenate(seg)), close(fi(i, '1'), ax, 96, np.concatenate(seg[1:])), close(fi(i, '2'), ax, 62, seg[2])]
        th = unit(at(fi(0, '2')) - at(fi(0))); td = R[fi(0)] @ th; ta = unit(np.cross(td, -back)); seg = [np.flatnonzero(W[:, names.index(fi(0, j))] > .45) for j in ('', '1', '2')]; base_ = R[fi(0)].copy(); al = np.concatenate(seg); best = None
        for o_ in range(0, 64, 2):          # first the thumb gives way: back, and a little along the rim, until it is free
            for v_ in (0, 12, -12, 24, -24):
                turn[fi(0)] = rot(back, v_) @ rot(-ta, o_) @ base_; O2, R2 = go(shift)
                R_, O_ = R.copy(), O.copy(); O.update(O2); R.update(R2); free = to_rim(posed(al)).min()
                if free > .0008: best = (o_, v_); break
                O.clear(); O.update(O_); R.clear(); R.update(R_)
            if best: break
        far[0] = [-best[0] if best else 99, close(fi(0), ta, 30, al), close(fi(0, '1'), ta, 45, np.concatenate(seg[1:])), close(fi(0, '2'), ta, 40, seg[2])]; say('   %s hand: joints closed by %s degrees' % (s, {k: [int(z) for z in v] for k, v in far.items()}))
    X = posed(np.arange(len(V))); N = np.zeros_like(X); [N.__iadd__(W[:, i:i + 1] * (d['N'] @ R[n].T)) for i, n in enumerate(names) if W[:, i].any()]; return X, N / np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None], O, R
def split(X, N, T, q, mi, mats, hand):
    """-> {material: corners, triangles, one place in the picture a corner, normals, which corners are hands}, as in the other files of shapes"""
    out = {}
    for i, m in enumerate(mats):
        t = T[mi == i]
        if not len(t): continue
        u = np.round(q[mi == i], 5).reshape(-1, 2); key = np.c_[t.ravel(), u]; _, one, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); v = t.ravel()[one]; out[m] = dict(v=np.round(X[v], 4).tolist(), f=inv.reshape(-1, 3).tolist(), uv=u[one].tolist(), n=np.round(N[v], 3).tolist(), hand=np.flatnonzero(hand[v]).tolist())
    return out
def save(path, pieces): json.dump(dict(origin=[0, 0, 0], frame='metres, x forward, y to the left, z up; 0 is the middle of the steering wheel; hand: corners that belong to the hands (for the test)', pieces=pieces), gzip.open(path, 'wt', compresslevel=9))
def measure(path):
    """the same questions as ../r2/test2.py drivers: hands on the rim and not in it, nothing else near it, roof, door"""
    K = json.load(open(os.path.join(HERE, '..', '..', 'cars', 'unreal_drive', 'drive_kinds.json')))['kinds']; room = min(k['box']['width'] / 2 - k['eye'][1] for k in K.values()) / 100 - .15; roof = min((k['box']['height'] - k['steering']['middle'][2], n) for n, k in K.items()); J = json.load(gzip.open(path, 'rt')); bad = []
    def must(ok, t): bad.append(t) if not ok else None
    for n, P in J['pieces'].items():
        V = np.concatenate([np.array(q['v']) for q in P.values()]); h = np.concatenate([np.isin(np.arange(len(q['v'])), q['hand']) for q in P.values()]); r = to_rim(V); c = V @ np.array([U_, Y_, F_]).T; side = (V[:, 1] < 0); touch = [np.sort(r[h & s])[:12].mean() * 1e3 for s in (~side, side)]; disc = (np.hypot(c[:, 0], c[:, 1]) < .165) & (np.abs(c[:, 2]) < .035) & ~h; up = roof[0] / 100 - .045 - V[:, 2].max(); door = room + V[:, 1].min(); tr = sum(len(q['f']) for q in P.values())
        must(r[h].min() > -.001, n + ': a hand in the rim'); must(max(touch) < 6, n + ': a hand does not lie on the rim'); must(r[~h].min() > .008, n + ': something but the hands touches the wheel'); must(not disc.any(), n + ': something stands in the wheel'); must(up > .03, n + ': roof'); must(door > 0, n + ': door')
        print('   %-24s %5d triangles; hands %.1f and %.1f mm off the rim, the deepest %.1f; everything else at least %.0f mm from it; to the door %.0f cm, to the lowest roof (%s) %.0f; behind the wheel %.0f cm, under it %.0f' % (n, tr, *touch, r[h].min() * 1e3, r[~h].min() * 1e3, door * 100, roof[1], up * 100, -V[:, 0].min() * 100, -V[:, 2].min() * 100))
    print('ALL RIGHT' if not bad else 'NOT RIGHT: ' + '; '.join(bad)); return not bad
if __name__ == '__main__': sys.exit(not all([measure(p) for p in sys.argv[1:]]))
