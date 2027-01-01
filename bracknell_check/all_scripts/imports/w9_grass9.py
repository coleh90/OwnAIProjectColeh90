"""Grass kept off the playgrounds' soft surfacing (_w9): Warfield Park's homes.   Claude, 27 December 2026"""
import json, os, glob, sys, math, numpy as np
from PIL import Image, ImageDraw
B = r'C:\Town\Data\Incoming\Claude_2026-12-24'; O = B + r'\w3\grass9'; os.makedirs(O, exist_ok=True); s = open(B + r'\w3\w9_grass.py', encoding='utf-8').read(); G = dict(__name__='g', B=B); exec(compile(s[:s.index('P = {}')], 'g', 'exec'), G); J = json.load(open(B + r'\w3\homes.json')); P = {}; k = 8; from scipy import ndimage as ndi
for p in J['soft']:
    c, s_ = math.cos(p['a']), math.sin(p['a']); w, h = p['w'] / 2 + .12, p['h'] / 2 + .12; b = [(p['c'][0] + c * x - s_ * y - 488000, 168000 - p['c'][1] - s_ * x - c * y) for x, y in ((-w, -h), (w, -h), (w, h), (-w, h))]
    for e in {int((q[0] + 488000) // 1000) for q in b}:
        for n in {int((168000 - q[1]) // 1000) for q in b}: P.setdefault('E%d_N%d' % (e, n), []).append(b)
todo = sorted(P); a, z = (int(v) for v in sys.argv[1:3]) if len(sys.argv) > 2 else (0, 99)
for sq in todo[a:z]:
    f = next((f for f in (B + r'\w3\grass8\T_Grass_D_%s_w8.png' % sq, B + r'\w3\T_Grass_D_%s_w7.png' % sq, B + r'\w3\grass6\T_Grass_D_%s_w6.png' % sq) if os.path.exists(f)), None); D = np.array(Image.open(f)) if f else G['newest'](sq)
    if D is None: print(sq, 'NO PICTURE'); continue
    e, n = int(sq[1:4]) * 1000, int(sq[6:9]) * 1000; x0, y0 = e - 488000 - 12, 168000 - n - 1000 - 12; was = int((D > 127).sum())
    for b in P[sq]:
        xs, ys = [p[0] - x0 for p in b], [p[1] - y0 for p in b]; c0, c1, r0, r1 = max(0, int(min(xs)) - 2), min(1024, int(max(xs)) + 3), max(0, int(min(ys)) - 2), min(1024, int(max(ys)) + 3)
        if c1 <= c0 or r1 <= r0: continue
        im = Image.new('L', ((c1 - c0) * k, (r1 - r0) * k), 0); ImageDraw.Draw(im).polygon([((x - c0) * k, (y - r0) * k) for x, y in zip(xs, ys)], fill=1, outline=1); m = np.array(im) > 0; sd = np.where(m, -ndi.distance_transform_edt(m) + .5, ndi.distance_transform_edt(~m) - .5) / k; v = sd.reshape(sd.shape[0] // 2, 2, sd.shape[1] // 2, 2).mean((1, 3)); w = np.clip((np.clip(v, -.5, .5) + .5) * 255, 0, 255).round().astype(np.uint8); q = D[r0 * 4:r1 * 4, c0 * 4:c1 * 4]; np.minimum(q, w, out=q)
    Image.fromarray(D).save(O + r'\T_Grass_D_%s_w9.png' % sq, compress_level=1); print(sq, len(P[sq]), was, '->', int((D > 127).sum()), 'from', os.path.basename(f) if f else 'older', flush=True)
print('of', len(todo))
