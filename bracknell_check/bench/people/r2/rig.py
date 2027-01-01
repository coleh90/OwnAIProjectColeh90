"""MakeHuman's skeleton (CC0) in our hands (job 42, second round): every bone turned as we like, the skin and the clothes follow, and bends are smoothed without losing any form.
A pose is {bone: turn}, turns are of the whole room (3 x 3), a bone that isn't named goes with its parent."""
import json, os
import numpy as np
import scipy.sparse as sp
import mh
def unit(a): a = np.asarray(a, float); return a / max(np.linalg.norm(a), 1e-12)
def rot(ax, deg):
    """a turn about an axis"""
    k = unit(ax); a = np.radians(deg); K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K
def part(R, w):
    """a part w (0 to 1) of a turn"""
    c = np.clip((np.trace(R) - 1) / 2, -1, 1); a = np.arccos(c)
    if a < 1e-6: return np.eye(3)
    ax = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]])
    if np.linalg.norm(ax) < 1e-9: w_, v = np.linalg.eigh((R + R.T) / 2); ax = v[:, -1]
    return rot(ax, np.degrees(a) * w)
def frame(x, n):
    """x: along a bone, n: the axis its joint bends about -> a frame"""
    x = unit(x); n = np.asarray(n, float); n = unit(n - x * (n @ x)); return np.array([x, n, np.cross(x, n)]).T
def two(a, b, la, lb, pole):
    """where the joint between two bones lies"""
    d = b - a; l = np.linalg.norm(d); l = min(l, (la + lb) * .9985); u = unit(d); k = (la * la - lb * lb + l * l) / (2 * l); h = np.sqrt(max(la * la - k * k, 0.)); p = np.asarray(pole, float); p = unit(p - u * (p @ u)); return a + u * k + p * h, a + u * l
class Rig:
    def __init__(s, H):
        S = json.load(open(os.path.join(mh.SRC, 'rigs', 'default.mhskel'))); B = S['bones']; at = lambda j: H.V[S['joints'][j]].mean(0); s.parent = {b: q['parent'] for b, q in B.items()}; s.order = []
        while len(s.order) < len(B): s.order += [b for b in B if b not in s.order and (not s.parent[b] or s.parent[b] in s.order)]
        s.head = {b: at(q['head']) for b, q in B.items()}; s.tail = {b: at(q['tail']) for b, q in B.items()}; s.H = H; s.names, s.W = H.weights(); s.id = {n: i for i, n in enumerate(s.names)}; s.stand = H.V[:H.b.nbody, 2].min()
    def go(s, turn, shift=(0, 0, 0), fix=None):
        """-> (bones, 3, 3), (bones, 3): each corner v goes to R v + t; fix: {bone: (R, t)} as they are"""
        R, O = {}, {}
        for b in s.order:
            p = s.parent[b]; R[b] = np.asarray(turn[b], float) if b in turn else (R[p] if p else np.eye(3)); O[b] = s.head[b] + np.asarray(shift, float) if not p else O[p] + R[p] @ (s.head[b] - s.head[p])
        A = np.array([R.get(n, np.eye(3)) for n in s.names]); t = np.array([O[n] - R[n] @ s.head[n] if n in R else np.zeros(3) for n in s.names])
        for b, (r, q) in (fix or {}).items():
            if b in s.id: A[s.id[b]], t[s.id[b]] = r, q
        return A, t, O, R
def skin(V, W, A, t):
    """linear blend: every corner with its bones"""
    out = np.zeros_like(V, float); use = np.flatnonzero(W.sum(0) > 1e-6)
    for b in use: w = W[:, b:b + 1]; out += w * (V @ A[b].T + t[b])
    return out / np.maximum(W.sum(1, keepdims=True), 1e-9)
# ---------------------------------------------------------------- bends without losing form
def near(F, n):
    """who is joined with whom by an edge: each row adds up to 1"""
    e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], np.where(F[:, 3:] >= 0, F[:, [2, 3]], F[:, [2, 0]]), np.where(F[:, 3:] >= 0, F[:, [3, 0]], F[:, [2, 0]])]); M = sp.coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n)).tocsr(); M.data[:] = 1; d = np.maximum(np.asarray(M.sum(1)).ravel(), 1); return sp.diags(1 / d) @ M
def normals4(V, F):
    """normals of a net of fours and threes"""
    q = F[:, 3] >= 0; n = np.zeros_like(V); a = np.where(q[:, None], V[F[:, 2]] - V[F[:, 0]], V[F[:, 1]] - V[F[:, 0]]); b = np.where(q[:, None], V[np.where(q, F[:, 3], 0)] - V[F[:, 1]], V[F[:, 2]] - V[F[:, 0]]); c = np.cross(a, b)
    for k in range(4): m = F[:, k] >= 0; np.add.at(n, F[m, k], c[m])
    return n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
def mush(V0, V1, F, rounds=14, hold=None):
    """V0: the net at rest, V1: the same bent -> bent, smoothed, and with every small form of V0 put back on (known as delta mush).  hold: 0 to 1, how far a corner stays as it is in V1"""
    M = near(F, len(V0)); S0, S1 = V0.copy(), V1.copy(); lone = np.asarray(M.sum(1)).ravel() < .5
    for _ in range(rounds): S0 = .5 * S0 + .5 * (M @ S0); S1 = .5 * S1 + .5 * (M @ S1)
    S0[lone], S1[lone] = V0[lone], V1[lone]; C = M.tocoo(); to = np.zeros(len(V0), int); far = np.zeros(len(V0)); l = np.linalg.norm(S0[C.row] - S0[C.col], axis=1); o = np.argsort(l); to[C.row[o]] = C.col[o]
    def frames(S): n = normals4(S, F); e = S[to] - S; e = e - n * (e * n).sum(1)[:, None]; e /= np.maximum(np.linalg.norm(e, axis=1), 1e-12)[:, None]; return np.stack([n, e, np.cross(n, e)], 1)
    A, B = frames(S0), frames(S1); d = np.einsum('nij,nj->ni', A, V0 - S0); out = S1 + np.einsum('nij,ni->nj', B, d); out[lone] = V1[lone]
    if hold is not None: out = out * (1 - hold[:, None]) + V1 * hold[:, None]
    return out
# ---------------------------------------------------------------- poses
SPINE = ['spine05', 'spine04', 'spine03', 'spine02', 'spine01', 'neck01', 'neck02', 'neck03', 'head']
def ry(a): return rot((0, 1, 0), a)          # + : bows forward
def rz(a): return rot((0, 0, 1), a)
def arm(s, turn, O, R, n, wrist, hand, pole, lift=.30):
    """one arm to a place for the wrist; hand: the turn of the whole hand; lift: how much of the upper arm's turn the shoulder already makes -> turns"""
    k = '.' + n; h = s.head; up, fo, wr = 'upperarm01' + k, 'lowerarm01' + k, 'wrist' + k; la, lb = np.linalg.norm(h[fo] - h[up]), np.linalg.norm(h[wr] - h[fo]); base = R[s.parent['clavicle' + k]]; bend0 = np.cross(h[fo] - h[up], h[wr] - h[fo]); side = 1 if n == 'L' else -1
    if np.linalg.norm(bend0) < 1e-5: bend0 = np.array([0, 0, side])
    def solve(sh): el, w = two(sh, wrist, la, lb, pole); ax = np.cross(el - sh, w - el); ax = ax if np.linalg.norm(ax) > 1e-5 else np.cross(el - sh, pole); return el, w, ax
    sh = O[up].copy(); el, w, ax = solve(sh)
    for _ in range(3):          # the shoulder goes along, so the arm begins somewhere else
        swing = shortest(base @ (h[fo] - h[up]), el - sh); c = part(swing, lift * .45); sb = part(swing, lift); cl = 'clavicle' + k; sb_ = 'shoulder01' + k; o = O[cl]; a = o + (c @ base) @ (h[sb_] - h[cl]); sh = a + (sb @ base) @ (h[up] - h[sb_]); el, w, ax = solve(sh)
    turn[cl], turn[sb_] = c @ base, sb @ base; U = frame(el - sh, ax) @ frame(h[fo] - h[up], bend0).T; L = frame(w - el, ax) @ frame(h[wr] - h[fo], bend0).T; mid = sb @ base
    # the turn of the arm about itself is shared out, or the sleeve would be wrung at one place
    d = unit(el - sh); tw = twist(U @ mid.T, d); turn[up] = part(tw, -.5) @ U; turn['upperarm02' + k] = U; turn[fo] = L; d = unit(w - el); tw = twist(hand @ L.T, d); turn['lowerarm02' + k] = part(tw, .55) @ L; turn[wr] = hand; return el, w
def shortest(a, b): a, b = unit(a), unit(b); v = np.cross(a, b); return rot(v, np.degrees(np.arctan2(np.linalg.norm(v), a @ b))) if np.linalg.norm(v) > 1e-9 else np.eye(3)
def twist(R, d):
    """how much of a turn is about the axis d"""
    q = np.array([1 + np.trace(R), R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]); a = 2 * np.arctan2(q[1:] @ d, q[0]); a = (a + np.pi) % (2 * np.pi) - np.pi; return rot(d, np.degrees(a))
def leg(s, turn, O, R, n, ankle, pole, foot):
    """one leg to a place for the ankle; foot: the turn of the foot"""
    k = '.' + n; h = s.head; a, b, c = 'upperleg01' + k, 'lowerleg01' + k, 'foot' + k; la, lb = np.linalg.norm(h[b] - h[a]), np.linalg.norm(h[c] - h[b]); hp = O[a]; kn, an = two(hp, ankle, la, lb, pole); y = np.array([0, 1., 0]); ax = np.cross(kn - hp, an - kn); ax = ax if np.linalg.norm(ax) > 1e-4 else np.cross(pole, kn - hp); ax = ax * np.sign(ax @ y or 1.)
    U = frame(kn - hp, ax) @ frame(h[b] - h[a], y).T; L = frame(an - kn, ax) @ frame(h[c] - h[b], y).T; base = R['pelvis' + k]; tw = twist(U @ base.T, unit(kn - hp)); turn[a] = part(tw, -.5) @ U; turn['upperleg02' + k] = U; turn[b] = L; tw = twist(foot @ L.T, unit(an - kn)); turn['lowerleg02' + k] = part(tw, .4) @ L; turn[c] = foot; return kn, an
def hanging(s, turn, O, R, J, out, bend=8.):
    """the arms, held so many degrees out (left, right), the elbows bent"""
    h = s.head
    for (n, q), o, b in zip((('L', 1), ('R', -1)), out if np.ndim(out) else (out, out), bend if np.ndim(bend) else (bend, bend)):
        a, f = np.radians(o), np.radians(b); la = np.linalg.norm(h['lowerarm01.' + n] - h['upperarm01.' + n]); lb = np.linalg.norm(h['wrist.' + n] - h['lowerarm01.' + n]); sh = O['upperarm01.' + n]; u = unit((-.02, q * np.sin(a), -np.cos(a))); v = unit((np.sin(f), q * np.sin(a) * .90, -np.cos(a) * np.cos(f))); wr = sh + u * la + v * lb; x = unit((np.sin(f) * .95, q * np.sin(a) - q * .03, -np.cos(a))); y = np.array([.94, -q * .34, 0]); y = unit(y - x * (y @ x)); H_ = np.array([x, y, np.cross(x, y) * -q]); J['frame' + n] = H_; J['el' + n], J['wr' + n] = arm(s, turn, O, R, n, wr, H_.T @ palm(s, n), (-1., q * .35, 0), .55)
def idle(s, side=1, look=7., out=(7., 9.), bend=(16., 11.)):
    """at ease: the weight on one leg (side 1: the left one), the other a little ahead, hips and shoulders tilted against each other, the head turned -> turns, shift, hands' frames"""
    h = s.head; x = lambda a: rot((1, 0, 0), a * side); turn = {'root': x(3.6), 'pelvis.L': x(3.6), 'pelvis.R': x(3.6)}; J = {}
    for b, a in zip(SPINE, (3., 1.6, .2, -1.2, -2.2, -1.4, -.6, 0, 0)): turn[b] = x(a)
    turn['neck02'] = rz(look * .3) @ turn['neck02']; turn['neck03'] = rz(look * .6) @ turn['neck03']; turn['head'] = rz(look) @ ry(1.5); A, t, O, R = s.go(turn); yaw = {n: np.degrees(np.arctan2(*(s.tail['foot.' + n] - h['foot.' + n])[[1, 0]])) for n in 'LR'}; on, off = ('L', 'R') if side > 0 else ('R', 'L'); L = np.linalg.norm(h['lowerleg01.L'] - h['upperleg01.L']) + np.linalg.norm(h['foot.L'] - h['lowerleg01.L']); an0 = (h['foot.L'][2] + h['foot.R'][2]) / 2; w = abs(h['upperleg01.L'][1])
    a = np.array([-.015, side * (w - .030), an0]); hp = np.array([.006, side * (w + .004), 0]); hp[2] = an0 + np.sqrt((L * .9975) ** 2 - (hp[0] - a[0]) ** 2 - (hp[1] - a[1]) ** 2); shift = hp - O['upperleg01.' + on]; A, t, O, R = s.go(turn, shift)
    for n, q, an, out_ in ((on, side, a, 9.), (off, -side, np.array([.062, -side * (w + .038), an0]), 20.)): J['kn' + n], J['an' + n] = leg(s, turn, O, R, n, an, (1, q * (.10 if n == on else .28), 0), rz(q * out_ - yaw[n]))
    hanging(s, turn, O, R, J, out, bend); return turn, shift, J
def standing(s, out=22.):
    """on both feet, legs straight down, arms held so many degrees out -> turns, shift, hands' frames"""
    h = s.head; turn = {}; A, t, O, R = s.go(turn); J = {}; yaw = {n: np.degrees(np.arctan2(*(s.tail['foot.' + n] - h['foot.' + n])[[1, 0]])) for n in 'LR'}; hip = (h['upperleg01.L'] + h['upperleg01.R']) / 2; an0 = (h['foot.L'][2] + h['foot.R'][2]) / 2
    L = np.linalg.norm(h['lowerleg01.L'] - h['upperleg01.L']) + np.linalg.norm(h['foot.L'] - h['lowerleg01.L']); w = abs(h['upperleg01.L'][1]); ya = min(.094, w * .98); dx = .022; z = an0 + np.sqrt((L * .9965) ** 2 - dx ** 2 - (w - ya) ** 2); shift = np.array([-hip[0], 0, z - hip[2]])
    A, t, O, R = s.go(turn, shift)
    for n, q in (('L', 1), ('R', -1)):
        J['kn' + n], J['an' + n] = leg(s, turn, O, R, n, np.array([-dx, q * ya, an0]), (1, q * .12, 0), rz(q * 7 - yaw[n]))
    hanging(s, turn, O, R, J, out); return turn, shift, J
def palm(s, n):
    """the hand at rest: rows x along the fingers, y to the thumb, z out of its back (the same frame as in make2.fingers)"""
    h = s.head; k = '.' + n; o = h['wrist' + k]; x = unit(h['finger3-1' + k] - o); y = h['finger2-1' + k] - h['finger5-1' + k]; y = unit(y - x * (y @ x)); return np.array([x, y, np.cross(x, y) * (-1 if n == 'L' else 1)])
def seated(s, J, lean=21., nod=3.):
    """at the wheel.  J from ../body.py sitting(): eye, wrists, the hands' frames, ankles -> turns, shift"""
    h = s.head; turn = {'root': ry(-lean - 6), 'pelvis.L': ry(-lean - 6), 'pelvis.R': ry(-lean - 6)}
    for b, a in zip(SPINE, (-lean - 4, -lean - 2, -lean + .5, -lean + 3.5, -lean + 7, -9, -3, 1, nod)): turn[b] = ry(a)
    E = (s.H.J['l-eye'] + s.H.J['r-eye']) / 2; A, t, O, R = s.go(turn); i = s.id['head']; shift = J['eye'] - (A[i] @ E + t[i]); A, t, O, R = s.go(turn, shift); out = {}
    for n, q in (('L', 1), ('R', -1)):
        k = '.' + n; toe = s.tail['foot' + k] - h['foot' + k]; yaw = np.degrees(np.arctan2(toe[1], toe[0])); d = J['toe' + n] - J['an' + n]; foot = rz(np.degrees(np.arctan2(d[1], d[0]))) @ ry(-np.degrees(np.arctan2(d[2], np.hypot(d[0], d[1]))) - 12) @ rz(-yaw); out['kn' + n], out['an' + n] = leg(s, turn, O, R, n, J['an' + n], (.35, q * (.30 if q > 0 else .16), 1.), foot)
        out['el' + n], out['wr' + n] = arm(s, turn, O, R, n, J['wr' + n], J['hand' + n].T @ palm(s, n), (0, q * (.50 if q > 0 else J.get('elbow', .30)), -1.), .42)
    return turn, shift, out
