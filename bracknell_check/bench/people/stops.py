"""Coming to a stand and setting off (job 47): two short movements for a figure that can walk and stand, made out of those two.   Used by r2/make_fbx2.py and rocketbox/make_rb.py.

  stop   he walks at his usual pace v and comes to a stand in SECONDS, evenly (v * SECONDS / 2 metres of way).  One foot lands where it will stand, the other one closes up to it.
  halt   the same with the other foot first, half a step earlier or later: so he can stop after a short way, too, without changing the length of his steps much.
  go     he stands and is at his usual pace after SECONDS.  One foot goes ahead, the other one stays where it is until its heel has come up.
Both begin and end exactly in a pose of `walk` and the first pose of `stand`, so nothing jumps: 'stop' and 'halt' take over at a certain moment of a whole step (0 to 1, as `walk` counts), 'go' hands over at another one: told().
The game moves him along; here he walks on the spot, as in `walk`.  A foot that stands keeps its ball on one spot of the ground; hip and knee follow from that.

A pose is a dict: bone -> 4 x 4 (metres, z up, he looks along +x, the spot where the game has him is 0, 0, 0)."""
import numpy as np
from scipy.spatial.transform import Rotation as Q
SECONDS = .8; EX = np.array([1., 0, 0])
def rot(M): return Q.from_matrix(M[:3, :3])
def mat(q, p): M = np.eye(4); M[:3, :3] = q.as_matrix(); M[:3, 3] = p; return M
def turn(a, b, w): return a * Q.from_rotvec((a.inv() * b).as_rotvec() * w)
def mix(A, B, w): return mat(turn(rot(A), rot(B), w), A[:3, 3] * (1 - w) + B[:3, 3] * w)
def ease(u): u = min(1., max(0., u)); return u * u * (3 - 2 * u)
def run(u, a, b):
    """from 0 to 1, setting out at speed a and arriving at speed b"""
    u = min(1., max(0., u)); return a * (u ** 3 - 2 * u * u + u) + (3 * u * u - 2 * u ** 3) + b * (u ** 3 - u * u)
def told(t, info, kind, v, n, fps):
    """what walk.json says of it"""
    return {'to' if kind == 'go' else 'from': round(t, 3), 'seconds': round(n / fps, 3), 'pace': round(v, 3)}
class Steps:
    """order: bones, parents first; up: bone -> parent or None; legs: {'L': (thigh, shin, foot, toes), 'R': ...}; walk: N + 1 poses on the spot, the last one the first again; stand: the first pose of `stand`; stride m and seconds of a whole step; pace m/s"""
    def __init__(s, order, up, legs, walk, stand, stride, seconds, pace=None):
        s.order, s.up, s.legs, s.walk, s.stand, s.S, s.T = order, up, legs, walk, stand, stride, seconds; s.N = len(walk) - 1; s.v = pace or stride / seconds; s.D = s.v * SECONDS / 2; s.long = {k: (np.linalg.norm(stand[l[0]][:3, 3] - stand[l[1]][:3, 3]), np.linalg.norm(stand[l[1]][:3, 3] - stand[l[2]][:3, 3])) for k, l in legs.items()}
        s.ball = {k: (np.linalg.inv(stand[l[2]]) @ stand[l[3]])[:3, 3] for k, l in legs.items()}          # the ball of the foot, seen from the ankle
        # when each foot stands: the ball is low and keeps its spot
        M = 240; t = np.arange(2 * M) / M; s.down = {}; s.flat = {}
        for k in legs:
            P = np.array([s.at(k, q)[0] for q in t]); v = np.linalg.norm(np.diff(P, axis=0, append=P[-1:] + [[0, 0, 0]]), axis=1) * M; low = (P[:, 2] < P[:, 2].min() + .02) & (v < .35 * s.S); g = np.r_[low[:M], low[:M]]; a = next(i for i in range(1, M + 1) if g[i] and not g[i - 1]); n = next(i for i in range(1, M) if not g[(a + i) % M]); s.down[k] = (a / M, (a + n) / M); s.flat[k] = np.median(np.array([s.at(k, (a + j) / M)[0] for j in range(int(n * .2), int(n * .7))]), axis=0)          # flat: where the ball stands, on the ground over which he goes
    def pose(s, t):
        """the walk at the moment t of a step"""
        f = (t % 1.) * s.N; i = int(f); w = f - i; A, B = s.walk[i], s.walk[min(i + 1, s.N)]; return {n: mix(A[n], B[n], w) for n in s.order}
    def at(s, k, t):
        """foot k at the moment t (which may go on over 1), seen from the ground: where its ball is, how the foot is turned, how the toes are bent"""
        P = s.pose(t); _, _, foot, toes = s.legs[k]; return (P[foot] @ np.r_[s.ball[k], 1])[:3] + EX * s.S * t, rot(P[foot]), rot(np.linalg.inv(P[foot]) @ P[toes])
    def still(s, k): _, _, foot, toes = s.legs[k]; P = s.stand; return (P[foot] @ np.r_[s.ball[k], 1])[:3], rot(P[foot]), rot(np.linalg.inv(P[foot]) @ P[toes])
    def build(s, x, A, B, w, feet, sway):
        """one picture: body between poses A and B, legs to the feet.  x: metres from where it began; feet: {k: (ball, turn, toes)} seen from the ground; sway: m to the left"""
        loc = lambda P, n: np.linalg.inv(P[s.up[n]]) @ P[n] if s.up[n] else P[n]; rest = {n: mix(loc(A, n), loc(B, n), w) for n in s.order}; root = next(n for n in s.order if s.up[n] is None); ground = {k: (f[0] - EX * x - f[1].apply(s.ball[k])) for k, f in feet.items()}
        def body(dz):
            P = {}
            for n in s.order:
                M = P[s.up[n]] @ rest[n] if s.up[n] else rest[n].copy()
                if s.up[n] is None: M[:3, 3] += [0, sway, dz]
                P[n] = M
            return P
        P = body(0.); dz = 0.; straight = lambda q, l, k: np.linalg.norm(q[l[0]][:3, 3] - q[l[2]][:3, 3]) / sum(s.long[k]); lim = {k: min(.9999999, max(.9985, straight(A, l, k)) * (1 - w) + max(.9985, straight(B, l, k)) * w) for k, l in s.legs.items()}          # a leg is hardly ever quite straight, unless it is so in one of the two poses
        for k, l in s.legs.items():          # no higher than both legs reach
            H = P[l[0]][:3, 3]; d = H - ground[k]; far = sum(s.long[k]) * lim[k]; dz = min(dz, ground[k][2] + np.sqrt(max(far * far - d[0] ** 2 - d[1] ** 2, .01)) - H[2])
        if dz < 0: P = body(dz)
        miss = 0.
        for k, (hip, knee, foot, toes) in s.legs.items():
            H, K, A_ = (P[n][:3, 3].copy() for n in (hip, knee, foot)); a, b = s.long[k]; c = ground[k] - H; L = min(np.linalg.norm(c), (a + b) * max(.9999, lim[k])); miss = max(miss, np.linalg.norm(c) - L); c = c / np.linalg.norm(c); A1 = H + c * L; q = (a * a - b * b + L * L) / (2 * L); y = np.sqrt(max(a * a - q * q, 0)); e = (K - H) - c * ((K - H) @ c); e = e / max(np.linalg.norm(e), 1e-9) if np.linalg.norm(e) > .004 else None
            if e is None: f = P[foot][:3, :3] @ np.linalg.inv(s.stand[foot][:3, :3]) @ EX; e = f - c * (f @ c); e /= np.linalg.norm(e)          # a straight leg: the knee bends the way the foot points
            K1 = H + c * q + e * y; r1 = Q.align_vectors([K1 - H], [K - H])[0] if np.linalg.norm(K1 - K) > 1e-9 else Q.identity(); r2 = Q.align_vectors([A1 - K1], [A_ - K])[0]; P[hip] = mat(r1 * rot(P[hip]), H); P[knee] = mat(r2 * rot(P[knee]), K1); P[foot] = mat(feet[k][1], A1); P[toes] = P[foot] @ mat(feet[k][2], (np.linalg.inv(s.stand[foot]) @ s.stand[toes])[:3, 3])
        return P, dz, miss
    # ------------------------------------------------
    def halt(s, n=24): return s.stop(n, 'R' if s.stop(1)[2]['first'] == 'L' else 'L')
    def stop(s, n=24, first=None):
        """-> n + 1 poses, the moment of a step where it begins, what the check wants to know"""
        best = None
        for a, b in (('L', 'R'), ('R', 'L')):          # a lands first, b closes up
            if first not in (None, a): continue
            t0 = (s.flat[a][0] - s.D - s.still(a)[0][0]) / s.S; t1 = s.down[a][0]
            while t0 > t1: t1 += 1
            while t1 - t0 > 1: t1 -= 1
            e = abs((t1 - t0) - .2)
            if best is None or e < best[0]: best = e, a, b, t0, t1
        _, a, b, t0, t1 = best; off = s.down[b][1]
        while off < t0: off += 1
        while off - t0 > 1: off -= 1
        go = lambda u: t0 + s.D / s.S * (2 * u - u * u); u_off = 1 - np.sqrt(max(0., 1 - (off - t0) * s.S / s.D)) if off - t0 < s.D / s.S * .96 else .8; u_off = min(u_off, .55); land = s.down[b][0]
        while land < off: land += 1
        while land - off > 1: land -= 1
        ua = min(.55, max(.2, 1.2 * (t1 - t0) * s.T / SECONDS)); A0, AR, AT = s.still(a); B0, BR, BT = s.still(b); A0 = A0 + EX * s.D; B0 = B0 + EX * s.D; g = EX * s.S * t0; out = []; info = dict(dip=0., miss=0., first=a); b0 = s.at(b, t0)[0] - g; b1 = s.at(b, land)[0] - g; k = (B0[0] - b0[0]) / (b1[0] - b0[0]); a1 = s.at(a, t1)[0] - g; feet_ = []
        for i in range(n + 1):
            u = i / n; x = s.D * (2 * u - u * u); w = ease(u * 1.05)
            if u < ua: q = run(u / ua, ua * SECONDS / s.T / (t1 - t0), .7); p, r, z = s.at(a, t0 + (t1 - t0) * q); m = ease(u / ua); fa = (p - g + (A0 - a1) * m, turn(r, AR, m), turn(z, AT, m))
            else: fa = (A0, AR, AT)
            if u <= u_off: q = t0 + (off - t0) * (go(u) - t0) / max(go(u_off) - t0, 1e-9); m = 0.
            else: m = (u - u_off) / (1 - u_off); q = off + (land - off) * run(m, min(1.6, (1 - u_off) * SECONDS / s.T / (land - off)), .5)
            p, r, z = s.at(b, q); d = p - g - b0; near = ease(m); low = 1 - .35 * ease(u / max(u_off, .01)); p = b0 + [d[0] * k, d[1] * (1 - near), d[2] * (low if d[2] > 0 else 1)]; p = p + (B0 - b0 - (b1 - b0) * [k, 0, low if b1[2] > b0[2] else 1]) * near; r = turn(r, BR, max(near, .25 * ease(u / max(u_off, .01)))); fb = (p, r, turn(z, BT, near))
            P, dz, miss = s.build(x, s.pose(go(u)), s.stand, w, {a: fa, b: fb}, (1 if a == 'L' else -1) * .012 * np.sin(np.pi * ease((u - .15) / .85))); info['dip'] = min(info['dip'], dz); info['miss'] = max(info['miss'], miss); out.append(P); feet_.append({a: fa[0], b: fb[0]})
        info['feet'] = feet_; info['lands'], info['lifts'] = ua, u_off; return out, t0 % 1., info
    def go(s, n=24):
        """-> n + 1 poses, go_to, what the check wants to know"""
        best = None
        for a, b in (('L', 'R'), ('R', 'L')):          # a goes ahead, b stays behind until its heel is up
            t1 = (s.flat[b][0] - s.still(b)[0][0] + s.D) / s.S; off = s.down[b][1]
            while off < t1 - .5: off += 1
            while off > t1 + .5: off -= 1
            e = abs(off - t1) + .05 * (s.still(a)[0][0] < s.still(b)[0][0])
            if best is None or e < best[0]: best = e, a, b, t1, off
        _, a, b, t1, off = best; lift = s.down[a][1]
        while lift > t1 - .3: lift -= 1
        while lift < t1 - 1.3: lift += 1
        t0 = lift - .13; A0, AR, AT = s.still(a); B0, BR, BT = s.still(b); g = EX * (s.S * t1 - s.D); a1 = s.at(a, t1)[0] - g; a0 = s.at(a, t0)[0] - g; k = (a1[0] - A0[0]) / (a1[0] - a0[0]); back = lambda u: t1 - s.D / s.S * (1 - u * u); out = []; info = dict(dip=0., miss=0., first=a); feet_ = []; b1 = s.at(b, t1)[0] - g
        for i in range(n + 1):
            u = i / n; x = s.D * u * u; w = ease(u * 1.05 - .05); q = t0 + (t1 - t0) * run(u, .55, min(1.6, SECONDS / s.T / (t1 - t0))); p, r, z = s.at(a, q); m = ease(u / .45); d = p - g - a0; low = .65 + .35 * ease((u - .6) / .4); e = ease(u); p = A0 + [d[0] * k, d[1], d[2] * low] + (a0 - A0) * [0, e, e]; fa = (p, turn(AR, r, m), turn(AT, z, m))
            p, r, z = s.at(b, back(u)); m = ease((u - .74) / .26); fb = (B0 + (b1 - B0) * m + [0, 0, .014 * np.sin(np.pi * m) * min(1., abs(b1[1] - B0[1]) / .04)], turn(BR, r, ease(u / .8)), turn(BT, z, ease(u / .8)))          # those who stand with their feet wide apart lift it a little and bring it nearer, once the other foot is down
            P, dz, miss = s.build(x, s.stand, s.pose(back(u)), w, {a: fa, b: fb}, (1 if b == 'L' else -1) * .018 * np.sin(np.pi * ease(u))); info['dip'] = min(info['dip'], dz); info['miss'] = max(info['miss'], miss); out.append(P); feet_.append({a: fa[0], b: fb[0]})
        info['feet'] = feet_; info['lifts'] = 0.; return out, t1 % 1., info
    def check(s, P, t, kind, info):
        """-> how far the two ends are from the poses they have to meet (mm), how far a standing ball slides (mm), how quickly knees and hips turn against the walk (times)"""
        e = lambda A, B: max(np.linalg.norm(A[n][:3, 3] - B[n][:3, 3]) for n in s.order) * 1e3; n = len(P) - 1; W = s.pose(t); gaps = (e(P[0], W), e(P[-1], s.stand)) if kind != 'go' else (e(P[0], s.stand), e(P[-1], W)); ang = lambda A, B: max((rot(A[l[i]]).inv() * rot(B[l[i]])).magnitude() for l in s.legs.values() for i in (0, 1)); fast = max(ang(P[i], P[i + 1]) for i in range(n)) / (SECONDS / n); usual = max(ang(s.walk[i], s.walk[i + 1]) for i in range(s.N)) / (s.T / s.N); F = info['feet']; a = info['first']; b = 'R' if a == 'L' else 'L'; slide = lambda k, i, j: max([np.linalg.norm((F[q][k] - F[i][k])[:2]) for q in range(i, j + 1)] or [0.]) * 1e3
        return dict(begin=gaps[0], end=gaps[1], slide=max(slide(a, int(np.ceil(info['lands'] * n)), n), slide(b, 0, int(info['lifts'] * n))) if kind != 'go' else slide(b, 0, int(.74 * n)), moves=0. if kind != 'go' else slide(b, 0, n), quick=fast / usual, dip=-info['dip'] * 1e3, miss=info['miss'] * 1e3, lowest=min(f[k][2] for f in F for k in f) * 1e3)
