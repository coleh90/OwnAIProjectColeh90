"""Heads (job 42): an average face as a free net of 468 points (base/average_face.obj: the canonical face model of Google's MediaPipe, Apache License 2.0), pulled into eight different faces, with skull, ears, lids, neck of our own.  Nobody real."""
import os, numpy as np
from kit import *
HERE = os.path.dirname(os.path.abspath(__file__))
def average():
    V, T, U = [], [], []
    for l in open(os.path.join(HERE, 'base', 'average_face.obj')):
        p = l.split()
        if p and p[0] == 'v': V.append([float(q) for q in p[1:4]])
        if p and p[0] == 'f': T.append([int(q.split('/')[0]) - 1 for q in p[1:4]])
    V = np.array(V) / 100; return np.c_[V[:, 2], V[:, 0], V[:, 1]], np.array(T)          # x forward, y to the person's left, z up (0: a little below the middle of the face)
EYE_L = [263, 466, 388, 387, 386, 385, 384, 398, 362, 382, 381, 380, 374, 373, 390, 249]; EYE_R = [33, 246, 161, 160, 159, 158, 157, 173, 133, 155, 154, 153, 145, 144, 163, 7]
LIP_IN = [78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308, 415, 310, 311, 312, 13, 82, 81, 80, 191]; LIP_OUT = [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 409, 270, 269, 267, 0, 37, 39, 40, 185]
BROW_L = [336, 296, 334, 293, 300, 276, 283, 282, 295, 285]; BROW_R = [107, 66, 105, 63, 70, 46, 53, 52, 65, 55]
def near(V, c, r): return np.exp(-(((V - np.asarray(c, float)) / np.asarray(r, float)) ** 2).sum(1))
def shape(k):
    """the average face pulled about.  k: numbers around 0 (1 = as strong as one meets it), see people.py"""
    V, T = average(); g = lambda n: float(k.get(n, 0.)); x, y, z = V.T.copy(); s = np.sign(y); W = V.copy(); both_ = lambda c, r: near(V, c, r) + near(V, (c[0], -c[1], c[2]), r)
    low = step(-z, .015, .075); W[:, 1] *= 1 + .05 * g('wide') + .085 * g('jaw') * low - .06 * g('narrow') * step(z, .02, .08); W[:, 2] += -.007 * g('long') * step(-z, .02, .09) + .004 * g('long') * step(z, .03, .08)
    q = near(V, (.0426, 0, -.090), (.03, .022, .02)); W[:, 0] += .0055 * g('chin') * q; W[:, 2] -= .0045 * g('chin_long') * near(V, (.043, 0, -.094), (.04, .05, .026)); W[:, 1] *= 1 + .12 * g('chin_wide') * near(V, (.042, 0, -.088), (.03, .05, .018))
    n = near(V, (.07, 0, -.008), (.03, .016, .014)); r_ = near(V, (.06, 0, .018), (.03, .010, .022)); W[:, 0] += .0055 * g('nose_out') * n + .0045 * g('bridge') * r_; W[:, 2] += -.005 * g('nose_long') * near(V, (.07, 0, -.012), (.03, .02, .013)) + .004 * g('nose_up') * near(V, (.075, 0, -.006), (.02, .012, .010)); W[:, 1] *= 1 + .30 * g('nose_wide') * near(V, (.055, 0, -.011), (.03, .022, .010)); W[:, 1] *= 1 + .22 * g('bridge_wide') * near(V, (.055, 0, .02), (.02, .015, .022))
    W[:, 0] += .0045 * g('brow') * (near(V, (.045, .028, .045), (.03, .022, .010)) + near(V, (.045, -.028, .045), (.03, .022, .010))) + .003 * g('brow') * near(V, (.054, 0, .043), (.03, .012, .010)); W[:, 2] += .004 * g('brow_high') * both_((.045, .03, .05), (.03, .03, .012))
    W[:, 0] += .004 * g('cheek') * both_((.036, .045, .002), (.03, .02, .02)); W[:, 1] += s * (.0045 * g('cheek') * both_((.03, .055, .004), (.03, .02, .02)) + .007 * g('full') * both_((.02, .055, -.035), (.035, .025, .028)) - .006 * g('gaunt') * both_((.022, .052, -.028), (.03, .02, .022))); W[:, 0] += .004 * g('full') * both_((.034, .035, -.035), (.03, .025, .025)) - .003 * g('gaunt') * both_((.034, .038, -.026), (.03, .018, .02))
    # mouth: first closed, then its size and shape
    up, lo = V[LIP_IN[11:20] + [LIP_IN[10], LIP_IN[0]]], V[LIP_IN[:11]]; shut = -.0418
    for j in range(1, 10):          # lower and upper inner points lie on one line, a little curved, from corner to corner
        a, b = LIP_IN[j], LIP_IN[20 - j]; q = (V[a, 1] / V[LIP_IN[10], 1]) ** 2; m_ = max(V[a, 0], V[b, 0]) - .0006; z_ = shut + (V[LIP_IN[10], 2] - shut) * q; W[a, 2] = W[b, 2] = z_; W[a, 1] = W[b, 1] = (V[a, 1] + V[b, 1]) / 2; W[a, 0] = W[b, 0] = m_ * (1 - q * .15) + V[LIP_IN[10], 0] * q * .15
    m = near(V, (.055, 0, -.0355), (.02, .03, .0055)); w = near(V, (.055, 0, -.050), (.02, .028, .0065)); W[:, 0] += .0034 * g('lips') * (m + 1.15 * w); W[:, 2] += .0022 * g('lips') * m - .0026 * g('lips') * w; W[:, 1] *= 1 + .13 * g('mouth_wide') * near(V, (.045, 0, -.043), (.04, .045, .014)); W[:, 2] += .0022 * g('smile') * both_((.043, .0246, -.0434), (.02, .010, .012))
    # eyes: how far open, how they stand
    for E, sg in ((EYE_L, 1), (EYE_R, -1)):
        c = V[E].mean(0); a = near(V, c, (.03, .019, .0085)); W[:, 2] += (V[:, 2] - c[2]) * (.34 + .30 * g('eyes')) * a + .0028 * g('slant') * (sg * V[:, 1] - sg * c[1]) / .013 * a; W[:, 1] += sg * .0015 * g('apart') * near(V, c, (.03, .02, .02))
    W[:, 0] += -.0022 * g('fold') * both_((.040, .031, .0375), (.02, .016, .005)) * -1          # the skin over the upper lid hangs a little further forward
    # age: cheeks sink, furrows from the nose to the mouth, bags
    a = g('age'); W[:, 2] -= .0035 * a * both_((.03, .045, -.045), (.03, .022, .02)); W[:, 1] += s * .0022 * a * both_((.02, .048, -.062), (.03, .02, .016)); W[:, 0] -= .0016 * a * both_((.036, .034, .012), (.02, .012, .007)); return W, T
def edge_of(T):
    E = {}
    for t in np.asarray(T).tolist():
        for a, b in zip(t, t[1:] + t[:1]): k = (min(a, b), max(a, b)); E[k] = E.get(k, 0) + 1
    out = np.zeros(int(np.max(T)) + 1, bool); out[[i for k, n in E.items() if n == 1 for i in k]] = True; return out
def skull(P, c, r, n=2.45):
    """the brain case: a ball below, broader above, as heads are: wide to well above the forehead, then flat"""
    q = (P - c) / r; w = np.maximum(np.hypot(q[:, 0], q[:, 1]), 1e-6); z = np.maximum(np.abs(q[:, 2]), 1e-6); m = np.where(q[:, 2] > 0, n, 2.); S = w ** m + z ** m; e = S ** (1 / m); k = S ** (1 / m - 1); gw = k * w ** (m - 1); G = np.sqrt((gw * q[:, 0] / w / r[0]) ** 2 + (gw * q[:, 1] / w / r[1]) ** 2 + (k * z ** (m - 1) / r[2]) ** 2); return (e - 1) / np.maximum(G, 6.)
def head(k, h=.0016, say=print):
    """the bare head with its neck -> (Field, marks): marks holds places for the paint (eyes, lips ...)"""
    V, T = shape(k); g = lambda n: float(k.get(n, 0.)); S, ST = V, T
    for _ in range(3): S, ST = finer(S, ST)
    B = Field((-.165, -.105, -.200), (.095, .105, .165), h); W = 1 + .05 * g('wide'); L = 1 + .03 * g('skull'); neck = .0545 + .006 * g('neck'); tilt = .030
    B.do(lambda P: skull(P, (-.048, 0, .046), (.095 * L, .0752 * W, .0955)), None, None, 'join', .01); B.egg((-.082, 0, .034), (.066 * L, .069 * W, .074), .03)          # brain case, back of the head
    B.rod((-.052, 0, -.020), (-.052 - tilt, 0, -.21), neck * .98, neck * 1.08, .030); B.rod((.012, 0, -.068), (-.045, 0, -.088), .020 + .004 * g('full'), .036 + .004 * g('full'), .020)          # neck, floor of the mouth
    if g('adam'): B.egg((-.006, 0, -.118), (.012, .010, .014), .014)
    for s in (1, -1): B.rod((-.052, s * .060, -.012), (-.030, s * .018, -.200), .012, .010, .016)          # the muscle from behind the ear to the breastbone
    # the face: brain case, chin and neck swell towards its edge, so that no step is left there; close to its edge it fades into them
    e_ = edge_of(ST); bx = S[e_]; tb = cKDTree(bx); gap = B.at(bx); skin = Skin(S, ST); n = B.d.size; ax = [(B.lo[i] + B.h * np.arange(B.n[i])).astype(F) for i in range(3)]
    for a in range(0, B.n[0], 16):
        sl = slice(a, min(a + 16, B.n[0])); P = np.stack(np.meshgrid(ax[0][sl], ax[1], ax[2], indexing='ij'), -1).reshape(-1, 3); d = B.d[sl].ravel(); q = np.abs(d) < .06; r, i = tb.query(P[q], k=10); w = 1 / np.maximum(r, .0008) ** 2; m = (gap[i] * w).sum(1) / w.sum(1); u = (d[q] - m * np.exp(-(r[:, 0] / (.020 + 1.1 * np.clip(m, 0, .03))) ** 2)).astype(F); f, inner = skin(P[q], say=True); v = join(u, f, .005); t = np.where(inner, step(r[:, 0], .0, .016), 0.); d[q] = u * (1 - t) + v * t; B.d[sl] = d.reshape(B.d[sl].shape)
    wide = .0240 * (1 + .13 * g('mouth_wide')); yc, zc, zm = abs(V[LIP_IN[10], 1]), V[LIP_IN[10], 2], V[LIP_IN[5], 2]; line = lambda y: zm + (zc - zm) * np.clip(y / yc, -1.3, 1.3) ** 2
    B.push(lambda P: -.0018 * np.exp(-((P[:, 2] - line(P[:, 1])) / .0012) ** 2) * step(-np.abs(P[:, 1]), -wide * 1.08, -wide * .8), (.03, -.032, -.055), (.075, .032, -.03))          # between the lips
    al = 1 + .30 * g('nose_wide'); sub = V[2]
    for s in (1, -1): B.egg((sub[0] + .0035, s * .0072 * al, sub[2] + .0022), (.0055, .0036 * al, .0046), .0014, None, 'cut')          # nostrils
    bald = B.copy()
    for s in (1, -1):          # ears.  q: along the ear backwards, upwards, outwards
        c = np.array([-.046, s * .0745 * W, .014]); back = unit((-.90, s * .42, 0)); tl = np.radians(10); up = np.array([-np.sin(tl), 0, np.cos(tl)]); up = unit(up - back * (up @ back)); out_ = np.cross(back, up); out_ = out_ * np.sign(out_[1]) * s; R = np.array([back, up, out_]).astype(F); E = 1 + .08 * g('ears'); th = np.linspace(-2.2, 2.75, 90); rim = cKDTree(np.c_[.010 + .0165 * np.cos(th + .25), .002 + .0300 * np.sin(th + .25), .0020 + 0 * th])
        def ear(P):
            q = (P - c.astype(F)) @ R.T / E; e = egg(q, (.010, .0, -.001), (.0175, .0315, .0050)); e = join(e, egg(q, (.004, -.026, -.0005), (.0090, .0110, .0042)), .006); e = join(e, rim.query(q)[0] - .0027, .0025); e = cut(e, egg(q, (.0045, -.004, .0062), (.0082, .0120, .0062)), .003); e = cut(e, egg(q, (.0115, .0185, .0052), (.0095, .0070, .0036)), .003); e = join(e, limb(q, (.0135, .012, .0015), (.0105, -.016, .0022), .0024, .0026), .003); return join(e, egg(q, (-.0045, -.0055, .0022), (.0036, .0056, .0042)), .003) * E
        B.do(ear, c - .05, c + .05, 'join', .005)
    plain = B.copy()          # the thin net is laid over this one: its eyes and its mouth are closed, they are painted on
    r_ = V[LIP_IN]; m_ = [(r_[i] + r_[-i % len(r_)]) / 2 - [.0030, 0, 0] for i in range(len(r_) // 2 + 1)]; [plain.rod(a, b, .0034, .0034, .0015) for a, b in zip(m_, m_[1:])]
    lid = []
    for E, s in ((EYE_L, 1), (EYE_R, -1)):
        c = V[E].mean(0); o_ = S[E]; ec = np.array([V[E][3][0] * .5 + V[E][13][0] * .5 - .0131, c[1] + s * .0003, c[2]]); y, z = o_[:, 1] - c[1], o_[:, 2] - c[2]; a = np.arctan2(z, y); o = np.argsort(a); A, Q = a[o], np.hypot(y, z)[o]; gapf = lambda P: np.hypot(P[:, 1] - c[1], P[:, 2] - c[2]) - np.interp(np.arctan2(P[:, 2] - c[2], P[:, 1] - c[1]), A, Q, period=2 * np.pi)
        B.do(lambda P: np.maximum(np.maximum(gapf(P), .0122 - np.linalg.norm(P - ec, axis=1)), ec[0] - P[:, 0] + .002), ec - .02, ec + .024, 'cut', .0008); lid.append(dict(ball=ec, r=.0122, mid=c, ang=A, rad=Q, side=s))
        o_ = V[E[1:8]]; crease = cKDTree(np.r_[[o_[i] * (1 - f) + o_[i + 1] * f for i in range(6) for f in np.linspace(0, 1, 8)]] + [.0004, 0, .0050 + .001 * g('brow_high')]); B.push(lambda P: -.0011 * np.exp(-(crease.query(P)[0] / .0016) ** 2), c - .03, c + .03)
    return B, dict(plain=plain, V=V, S=S, ST=ST, lid=lid, bald=bald, k=k, wide=wide, line=line, ears=[np.array([-.046, s * .0745 * W, .014]) for s in (1, -1)])
