"""Grass kept off the paving and out of the rooms of the medical centre by Sainsbury's (_w11).   Claude, 27 December 2026   (plain Python with numpy, scipy, Pillow; no Unreal)"""
import json, os, math, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
B = r'C:\Town\Data\Incoming\Claude_2026-12-24'; O = B + r'\w3\grass11'; os.makedirs(O, exist_ok=True); sq = 'E487_N166'; k = 8
J = json.load(open(B + r'\w3\forest_end.json')); P = [[(x / 100, y / 100) for x, y in p] for p in [J['foot'], J['ramp'], J['bay'], *J['paving']]]
f = next(f for f in (B + r'\w3\grass10\T_Grass_D_%s_w10.png' % sq, B + r'\w3\grass9\T_Grass_D_%s_w9.png' % sq, B + r'\w3\grass8\T_Grass_D_%s_w8.png' % sq) if os.path.exists(f)); D = np.array(Image.open(f)); e, n = int(sq[1:4]) * 1000, int(sq[6:9]) * 1000; x0, y0 = e - 488000 - 12, 168000 - n - 1000 - 12; was = int((D > 127).sum())
xs, ys = [q[0] - x0 for b in P for q in b], [q[1] - y0 for b in P for q in b]; c0, c1, r0, r1 = max(0, int(min(xs)) - 2), min(1024, int(max(xs)) + 3), max(0, int(min(ys)) - 2), min(1024, int(max(ys)) + 3); im = Image.new('L', ((c1 - c0) * k, (r1 - r0) * k), 0); d = ImageDraw.Draw(im)
for b in P: d.polygon([((x - x0 - c0) * k, (y - y0 - r0) * k) for x, y in b], fill=1, outline=1)
m = np.array(im) > 0; sd = np.where(m, -ndi.distance_transform_edt(m) + .5, ndi.distance_transform_edt(~m) - .5) / k; v = sd.reshape(sd.shape[0] // 2, 2, sd.shape[1] // 2, 2).mean((1, 3)); w = np.clip((np.clip(v, -.5, .5) + .5) * 255, 0, 255).round().astype(np.uint8); q = D[r0 * 4:r1 * 4, c0 * 4:c1 * 4]; np.minimum(q, w, out=q)
Image.fromarray(D).save(O + r'\T_Grass_D_%s_w11.png' % sq, compress_level=1); print(sq, was, '->', int((D > 127).sum()), 'from', os.path.basename(f), D.shape, D.dtype)
