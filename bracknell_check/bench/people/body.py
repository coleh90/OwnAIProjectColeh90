"""Bodies in clothes, and hands (job 42).  A pose is a table of joints; round it stand simple round forms, blended; the cloth lies a finger further out and has folds where joints bend."""
import numpy as np
from kit import *
UP = np.array([0, 0, 1.])
def two(a, b, la, lb, pole):
    """elbow or knee: a and b are given, the two bones too; it bends towards pole -> the joint, and b as far as it can be reached"""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.linalg.norm(d); m = (la + lb) * .995; b = a + d * min(1, m / L); L = min(L, m); d = unit(d); c = (la * la - lb * lb + L * L) / (2 * L); h = np.sqrt(max(la * la - c * c, 0)); p = np.asarray(pole, float); p = unit(p - d * (p @ d)); return a + d * c + p * h, b
# ---------------------------------------------------------------- hands: x along the fingers, y to the thumb's side, z the back of the hand (a right hand); the wrist is 0
FING = [((.0935, .0290, .000), (.0415, .0240, .0190), (.0098, .0088, .0080, .0068)), ((.0960, .0092, .0015), (.0455, .0275, .0195), (.0100, .0090, .0082, .0070)), ((.0905, -.0105, .0008), (.0420, .0260, .0190), (.0095, .0086, .0078, .0066)), ((.0815, -.0285, -.0020), (.0325, .0190, .0170), (.0084, .0075, .0068, .0058))]
def round_rim(p, L, r, most=(75, 100, 62), C=(.083, -.0315), Rr=.0165):
    """how far each joint of a finger bends until it lies on the rim"""
    out = []; a = 0.; p = np.array([p[0], p[2]]); c = np.array(C)
    for i, l in enumerate(L):
        for deg in np.arange(most[i], 2, -1.):
            b = a + np.radians(deg); d = np.array([np.cos(b), -np.sin(b)]); s = np.clip((c - p) @ d, 0, l)
            if all(np.linalg.norm(p + d * u - c) >= Rr + (r[i] + (r[i + 1] - r[i]) * u / l) - .0004 for u in (s, l * .5, l)): break
        out.append(np.radians(deg)); a = b; p = p + d * l
    return out
def rim_at(size): r = .0165 / size + .0006; return r, (.083, -(.0184 + r))          # a wheel's rim in the frame of a hand that is made this much smaller or bigger afterwards
def hand(size=1., grip=1., slim=0., old=0., h=.0015, fore=(-1., 0., 0.)):
    """size: how much bigger or smaller it is made afterwards.  grip 1: round a rim of 16.5 mm that lies along y at rim_at(size); 0: hanging, a little curled -> (Field in the hand's own frame and size 1, places of the nails)"""
    Rr, C = rim_at(size); B = Field((-.090, -.085, -.085), (.175, .118, .085), h); k = 1 - .10 * slim; nails = []; joints = []
    bend = (np.radians([58, 84, 42]) if grip else np.radians([24, 34, 20]))
    B.do(lambda P: slab(P, (.046, .001, -.003), (.050, .0385 * k, .0135), .0125), None, None, 'join', .006); B.rod((.088, .031 * k, -.001), (.076, -.031 * k, -.004), .0135 * k, .0115 * k, .012); fore = unit(fore); B.rod(fore * .075, (.004, 0, -.001), .0270 * k, .0225 * k, .016, .78, (0, 0, 1)); B.egg((.034, .022 * k, -.0135), (.030, .0165, .0125), .012); B.egg((.030, -.024 * k, -.0120), (.034, .0130, .0110), .012)
    for n, (m, L, r) in enumerate(FING):
        p = np.array(m) * [1, k, 1]; a = 0.; fan = np.radians((5.5, 1.0, -3.0, -8.0)[n]) * (.5 if grip else 1); P = [p]; ex = (0, .02, .06, .12)[n] if not grip else (0, 0, .02, .05)[n]
        for l, b in zip(L, round_rim(p, L, np.array(r) * k * (1.07 + .05 * old), C=C, Rr=Rr) if grip else bend): a += b * (1 + (0 if grip else ex)); d = np.array([np.cos(a) * np.cos(fan), np.cos(a) * np.sin(fan), -np.sin(a)]); P.append(P[-1] + d * l)
        r = np.array(r) * k; sl = [np.min(P, 0) - .03, np.max(P, 0) + .03]; f = lambda Q, P=P, r=r: _finger(Q, P, r, old); B.do(f, sl[0], sl[1], 'join', .0035); joints.append(P); d = unit(P[-1] - P[-2]); up = unit(np.cross(d, np.cross(UP, d) if abs(d[2]) < .99 else (0, 1, 0))); up = unit(np.cross(np.cross(d, (0, 1., 0)), d)) if False else unit(np.cross((0, 1., 0), d) * -1); nails.append((P[-1] - d * .004 + up * r[3] * .9, d, up, r[3] * .80))
    T = [(.014, .021, -.007), (.047, .0445, -.021), (.0550, .0715, -.0305), (.0590, .0945, -.0385)] if grip else [(.014, .021, -.007), (.053, .042, -.022), (.083, .050, -.034), (.107, .052, -.043)]; T = np.array(T) * [1, k, 1]; T = T - np.array([[0, 0, 0], [.5, 0, 0], [1, 0, 0], [1, 0, 0]]) * (Rr - .0165) * bool(grip); r = np.array([.0165, .0118, .0104, .0084]) * k; B.do(lambda Q: _finger(Q, list(T), r, old), T.min(0) - .035, T.max(0) + .03, 'join', .009); d = unit(T[3] - T[2]); up = unit(np.cross(d, (-.55, 0, -.83))) if grip else unit(np.cross(d, (.25, 0, -.97))); up = up * (1 if up @ (np.array([.02, 0, 1.]) if not grip else np.array([-1., 0, .15])) > 0 else -1); nails.append((T[3] - d * .003 + up * r[3] * .9, d, up, r[3] * .85))
    B.do(lambda P: ball(P, (0, 0, 0), 9.), None, None, lambda a, b: a)
    for n in range(4):          # sinews and knuckles on the back
        m = np.array(FING[n][0]) * [1, k, 1]; B.rod(m + [0, 0, .0065], (.022, m[1] * .45, .0085), .0032, .0016, .006 - .002 * old); B.egg(m + [0, 0, .0045], (.0085, .0072 * k, .0072), .006)
    return B, dict(nails=nails, joints=joints)
def _finger(Q, P, r, old):
    d = chain(Q, P, list(r), .002)
    for i in (1, 2): d = join(d, ball(Q, P[i], r[i] * (1.06 + .05 * old)), .002)
    return d


# ---------------------------------------------------------------- the pose
def sitting(p, S=(0., 0., 0.), pitch=26.05, rim=.180):
    """p: a person of people.py.  0 is the middle of the steering wheel; the eyes where the cars' eye is (drive_kinds.json), a little lower and nearer for a small person"""
    H = p['tall']; f = H / 1.75; big = (H - 1.72); eye = np.array([-.490 - .25 * big + p.get('fore', 0.), p.get('lean', 0) * .012, .268 + .42 * big - p.get('low', 0.)]); J = dict(eye=eye, H=H); hx = eye + np.array([.074, 0, -.660 * f + .0]); J['hip'] = hx; st = unit((-np.sin(np.radians(21)), 0, np.cos(np.radians(21)))); J['spine'] = st; sw = p['shoulder']; J['chest'] = hx + st * .335 * f; J['neck'] = eye + np.array([-.112, 0, -.205 * f])
    for s, n in ((1, 'L'), (-1, 'R')):
        J['sh' + n] = J['neck'] + np.array([.020, s * sw * .935, -.034 * f]); J['hj' + n] = hx + np.array([.0, s * .086, 0]); a = np.radians(p['hold'][0 if s > 0 else 1]); u = np.array([np.sin(np.radians(pitch)), 0, np.cos(np.radians(pitch))]); y = np.array([0, 1., 0]); q = rim * (s * np.cos(a) * y + np.sin(a) * u); tan = -s * np.sin(a) * y + np.cos(a) * u; J['rim' + n] = q; J['tan' + n] = tan
        z = p['hand']; el0 = J['sh' + n] + np.array([.20, s * .10, -.24]); x = unit(q - el0); x = unit(x - tan * (x @ tan)); x = unit(x * .93 + np.array([.10, -s * .22, .02])); x = unit(x - tan * (x @ tan)); back = np.cross(x, tan) * -s; back = unit(back); R = np.array([x, tan, back]); ti = p.get('tilt', 0.); R = np.array([[np.cos(ti), np.sin(ti), 0], [-np.sin(ti), np.cos(ti), 0], [0, 0, 1]]) @ R; w = q - (R.T @ np.array(p['grip']) if 'grip' in p else z * (R.T @ np.array([.083, .004, rim_at(z)[1][1]]))); J['wr' + n] = w; J['hand' + n] = R; la, lb = .186 * H * .97, .148 * H; J['el' + n], _ = two(J['sh' + n], w, la, lb, (0, s * (.55 if s > 0 else p.get('elbow', .38)), -1.))
        foot = np.array([.375 + .20 * big, s * (.13 if s > 0 else .055) + (0 if s > 0 else -.03), hx[2] - .205 * f - .005]); foot = foot if s < 0 else foot + [-.05, .02, 0]; kn, an = two(J['hj' + n], foot, .243 * H, .236 * H, (.35, s * (.30 if s > 0 else .16), 1.)); J['kn' + n] = kn; J['an' + n] = an; J['toe' + n] = an + np.array([.155 * f, s * .02, .055 if s < 0 else .02])
    J['sit'] = True; return J
def standing(p, up=0.):
    """0 is the ground between the feet; at ease, the arms hang beside whatever is worn.  up: held so many degrees further out, which is how he is made (nothing sticks to anything), walk.ease lets them down"""
    H = p['tall']; f = H / 1.75; hz = .522 * H; J = dict(H=H); hx = np.array([0, 0, hz]); J['hip'] = hx; J['spine'] = unit((-.03, 0, 1)); J['eye'] = np.array([.090, 0, .936 * H]); J['neck'] = J['eye'] + np.array([-.112, 0, -.205 * f]); J['chest'] = hx + np.array([-.005, 0, .335 * f]); b, be, fem = p['build'], p.get('belly', 0), p['sex'] == 'f'; arm = (.92 if fem else 1.04) * (.55 + .45 * b); fat = dict(coat=.012, jacket=.010, puffer=.026).get(p['top'][0], .003)
    for s, n in ((1, 'L'), (-1, 'R')):
        J['sh' + n] = sh = J['neck'] + np.array([.012, s * p['shoulder'] * .935, -.054 * f]); J['hj' + n] = hx + [0, s * .086, 0]; y0 = abs(sh[1]); ye = max(y0 + .020, (.128 + .016 * be) * b + .043 * arm + .026 + 1.6 * fat); L = .186 * H; J['el' + n] = el = sh + np.array([-.018, s * (ye - y0), -np.sqrt(L * L - .018 ** 2 - (ye - y0) ** 2)]); yw = max(ye - .010, (.168 if fem else .158) * b + .052 + fat); L = .146 * H; J['wr' + n] = el + np.array([.034, s * (yw - ye), -np.sqrt(L * L - .034 ** 2 - (yw - ye) ** 2)])
        x = unit((.12, -s * .03, -1)); y = unit(np.array([.92, -s * .38, 0])); y = unit(y - x * (y @ x)); J['hand' + n] = np.array([x, y, np.cross(x, y) * -s]); J['kn' + n] = np.array([.010, s * .090, .285 * H]); J['an' + n] = np.array([-.026, s * .094, .0822 * f * (.96 if fem else 1.03)]); J['toe' + n] = J['an' + n] + np.array([.150 * f, s * .030, 0.])
    J['sit'] = False; J['up'] = up; a = np.radians(up)
    for s, n in ((1, 'L'), (-1, 'R')):
        R = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a) * s], [0, np.sin(a) * s, np.cos(a)]])
        for k in ('el', 'wr'): J[k + n] = J['sh' + n] + R @ (J[k + n] - J['sh' + n])
        J['hand' + n] = J['hand' + n] @ R.T
    return J
