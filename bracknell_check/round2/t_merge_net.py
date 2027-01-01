"""Two changes to one road net: job 29's (smooth lanes) and somebody else's (new heights, such as the step 'evelevel' on the game's PC).
    python3 t_merge_net.py                    the trial: pretends to be evelevel at Twin Bridges, runs mend_net.py on that net and compares with traffic_net_r2.bin (needs numpy, scipy; 40 s)
    python3 t_merge_net.py A.bin B.bin        compares any two nets: lanes, their lengths, heights and sides
Writes only into a temporary folder."""
import json, os, struct, sys, tempfile, zlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ODD = os.path.join(HERE, '..', 'bench', 'traffic', 'odd'); sys.path.insert(0, ODD); sys.dont_write_bytecode = True
import recording as RC
TB = np.array([(486265 - 488000) * 100.0, (168000 - 168935) * 100.0])          # Twin Bridges in Unreal's centimetres


def compare(a, b, zones=((0, 1e9, 'everywhere'),)):
    A, B = RC.Net(a), RC.Net(b); n = len(A.len)
    if n != len(B.len): print('NOT the same net: %d and %d lanes. No recording made for one plays on the other' % (n, len(B.len))); return False
    far = float(np.abs(A.len - B.len).max()); print('%d lanes in both, the same length to %.1f cm' % (n, far)); L = np.repeat(np.arange(n), 40); D = np.random.default_rng(1).random(len(L)) * np.minimum(A.len[L], B.len[L])
    p, q = A.at(L, D), B.at(L, D); r = np.hypot(*(p[:, :2] - TB).T) / 100; z = q[:, 2] - p[:, 2]; s = np.hypot(*(q - p)[:, :2].T)
    for lo, hi, name in zones:
        k = (r >= lo) & (r < hi); print('%-34s %8d places: %5.1f cm higher in the middle, 98 in 100 from %.1f to %.1f; to the side 99 in 100 under %.1f cm, at most %.1f' % (name, k.sum(), np.median(z[k]), *np.percentile(z[k], (1, 99)), np.percentile(s[k], 99), s[k].max()))
    return far < 1.0


def level(old, smooth, out, lift=7.0):
    """what evelevel might do: the dips within 150 m of Twin Bridges are filled, the road there is lifted, fading out over 30 m; nothing else is touched"""
    h, A = RC.read(old); N, R = RC.Net(old), RC.Net(smooth); P = N.pts.copy(); f = np.clip((150 - np.hypot(*(P[:, :2] - TB).T) / 100) / 30, 0, 1); P[:, 2] += (R.at(N.of, N.cum)[:, 2] + lift - P[:, 2]) * f; blob = b''; lst = []
    for name, code, _ in h['arrays']: a = np.asarray(P.ravel() if name == 'pts' else A[name]).astype(RC.CODE[code]); lst.append([name, code, int(a.size)]); blob += a.tobytes()
    b = json.dumps(dict({k: v for k, v in h.items() if k != 'arrays'}, arrays=lst)).encode()
    with open(out, 'wb') as g: g.write(b'BRKTNET1' + struct.pack('<I', len(b)) + b + zlib.compress(blob, 6))


if __name__ == '__main__':
    if len(sys.argv) == 3: sys.exit(0 if compare(*sys.argv[1:]) else 1)
    import mend_net as M
    old, new = os.path.join(ODD, '..', 'now', 'traffic_net.bin'), os.path.join(ODD, 'traffic_net_r2.bin')
    with tempfile.TemporaryDirectory() as t:
        a, b = os.path.join(t, 'evelevel.bin'), os.path.join(t, 'both.bin'); level(old, new, a); M.main(a, b, lambda *x: None); print("traffic_net_r2.bin, and mend_net.py's net made from the one with new heights:")
        ok = compare(new, b, ((0, 115, 'where the road was lifted by 7 cm'), (115, 160, 'where that fades out'), (160, 1e9, 'the rest of the town')))
    print('all right' if ok else 'WRONG'); sys.exit(not ok)
