"""Grass kept off the hard courts, cricket squares and bowling greens, and the ponds' second version joined with the garages' version (_w6).   Claude, 27 December 2026"""
import json, os, glob, sys, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
Image.MAX_IMAGE_PIXELS = None; B = r'C:\Town\Data\Incoming\Claude_2026-12-24'; O = B + r'\w3\grass6'; os.makedirs(O, exist_ok=True); d = json.load(open(B + r'\w3\pitches.json')); k = 8; rd = lambda f: np.array(Image.open(f)); has = os.path.exists
def newest(sq):
    if sq == 'E487_N166': return rd(B + r'\w2\grass4\T_Grass_D_E487_N166_w5.png')
    base = next(iter(glob.glob(B + r'\grass_v1\**\T_Grass_D_%s.png' % sq, recursive=True)), None); w1, w2, w4 = (B + r'\water_v1\tex\T_Grass_D_%s_w1.png' % sq, B + r'\water_v1\tex\T_Grass_D_%s_w2.png' % sq, B + r'\w2\grass4\T_Grass_D_%s_w4.png' % sq); p = w2 if has(w2) else w1 if has(w1) else base
    if not p: return None
    D = rd(p)
    if has(w4): s, g = rd(w1 if has(w1) else base), rd(w4); D = np.minimum(D, np.where(g < s, g, 255).astype(np.uint8))
    return D
P = {}
for s in d['sites']:
    for b in s['blank']:
        xs, ys = [p[0] for p in b], [p[1] for p in b]
        for e in range(int((min(xs) + 488000 - 12) // 1000), int((max(xs) + 488000 + 12) // 1000) + 1):
            for n in range(int((168000 - max(ys) - 12) // 1000), int((168000 - min(ys) + 12) // 1000) + 1): P.setdefault('E%d_N%d' % (e, n), []).append(b)
two = {os.path.basename(f)[10:19] for f in glob.glob(B + r'\water_v1\tex\T_Grass_D_*_w2.png')} & {os.path.basename(f)[10:19] for f in glob.glob(B + r'\w2\grass4\*_w4.png')}; todo = sorted(set(P) | two); a, z = (int(v) for v in sys.argv[1:3]) if len(sys.argv) > 2 else (0, 99)
for sq in todo[a:z]:
    D = newest(sq)
    if D is None: print(sq, 'NO PICTURE'); continue
    e, n = int(sq[1:4]) * 1000, int(sq[6:9]) * 1000; x0, y0 = e - 488000 - 12, 168000 - n - 1000 - 12; was = int((D > 127).sum())
    for b in P.get(sq, ()):
        xs, ys = [p[0] - x0 for p in b], [p[1] - y0 for p in b]; c0, c1, r0, r1 = max(0, int(min(xs)) - 2), min(1024, int(max(xs)) + 3), max(0, int(min(ys)) - 2), min(1024, int(max(ys)) + 3)
        if c1 <= c0 or r1 <= r0: continue
        im = Image.new('L', ((c1 - c0) * k, (r1 - r0) * k), 0); ImageDraw.Draw(im).polygon([((x - c0) * k, (y - r0) * k) for x, y in zip(xs, ys)], fill=1, outline=1); m = np.array(im) > 0; sd = np.where(m, -ndi.distance_transform_edt(m) + .5, ndi.distance_transform_edt(~m) - .5) / k; v = sd.reshape(sd.shape[0] // 2, 2, sd.shape[1] // 2, 2).mean((1, 3)); w = np.clip((np.clip(v, -.5, .5) + .5) * 255, 0, 255).round().astype(np.uint8); q = D[r0 * 4:r1 * 4, c0 * 4:c1 * 4]; np.minimum(q, w, out=q)
    Image.fromarray(D).save(O + r'\T_Grass_D_%s_w6.png' % sq, compress_level=1); print(sq, 'areas', len(P.get(sq, ())), 'grass', was, '->', int((D > 127).sum()), flush=True)
print('of', len(todo))
