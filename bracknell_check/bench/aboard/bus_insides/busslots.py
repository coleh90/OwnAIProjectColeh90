"""Which slots of the present bus bodies are inside, which outside?  (how far each triangle lies under the smooth outer surface)"""
import sys, json, numpy as np; sys.path.insert(0, '/not/here/next/cars/scripts'); from busbody import BusBody; W = '/not/here/next/cars/work/'
for k in sys.argv[1].split(','):
    z = np.load(W + 'bus_%s.npz' % k, allow_pickle=True); s = BusBody(k); v, f, m = z['v'], z['f'], z['m'].astype(int); mats = [str(x) for x in z['mats']]; c = v[f].mean(1); d = s.F(c); a = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) / 2; print(k, z.files, 'xb', s.k['xb'], 'e', s.e, 'hw', s.hw)
    for i, n in enumerate(mats):
        q = m == i
        if q.any(): inn = q & (d < -.075) & (c[:, 2] > .30); print('  %-18s %6d tris, inside share of area %.2f  | y %.2f..%.2f x %.2f..%.2f z %.2f..%.2f' % (n, q.sum(), a[inn].sum() / a[q].sum(), *[g(c[q][:, j]) for j in (1, 0, 2) for g in (np.min, np.max)]))
