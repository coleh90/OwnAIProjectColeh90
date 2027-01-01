"""Four pictures for The Avenue car park's outside, reckoned here and nowhere copied from (job 50): ivy, leaf by leaf, and weathered planks with moss at their feet.
    python make_pictures.py          needs numpy, pillow          -> pictures/ivy_colour.jpg, ivy_normal.jpg, timber_colour.jpg, timber_normal.jpg (normals with green down, as Unreal wants them)
Ivy: a tile of 1.60 x 1.60 m that goes on at every edge.  Planks: a tile of 3.50 x 3.50 m with 14 planks side by side, each 0.25 m wide, its foot at v = 0; goes on sideways only, no plank is longer."""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'pictures')
def save(name, A, size): os.makedirs(OUT, exist_ok=True); Image.fromarray(np.clip(A, 0, 255).astype(np.uint8)).resize((size, size), Image.LANCZOS).save(os.path.join(OUT, name), quality=88)
def normal(H, strong):
    dx = np.clip((np.roll(H, -1, 1) - np.roll(H, 1, 1)) / 2 * strong, -2, 2); dy = np.clip((np.roll(H, -1, 0) - np.roll(H, 1, 0)) / 2 * strong, -2, 2); q = 1 / np.sqrt(1 + dx ** 2 + dy ** 2); return np.stack([-dx * q, -dy * q, q], -1) * 127.5 + 127.5          # dy goes down in the picture, and green is down
def ivy():
    N, TILE = 1536, 1.60; PX = N / TILE; r = random.Random(5); C = np.zeros((N, N, 3)); H = np.zeros((N, N)); C[:] = (22, 30, 14); n = 5200
    LEAF = [(0, -.50), (.16, -.46), (.34, -.50), (.50, -.30), (.36, -.14), (.52, .04), (.48, .22), (.24, .18), (.14, .44), (0, .62)]; LEAF = LEAF + [(-x, y) for x, y in LEAF[-2:0:-1]]          # five soft points, stalk at the foot, tip up
    for i in range(n):
        f = i / n; size = r.uniform(.055, .095) * (1.05 - .25 * f) * PX; a = math.pi + r.gauss(0, .55); x0, y0 = r.uniform(0, N), r.uniform(0, N); w = int(size * .75) + 3; yy, xx = np.mgrid[-w:w + 1, -w:w + 1]; c, s = math.cos(a), math.sin(a)
        im = Image.new('L', (2 * (2 * w + 1),) * 2); ImageDraw.Draw(im).polygon([((c * x - s * y) * size * 2 + 2 * w + 1, -(s * x + c * y) * size * 2 + 2 * w + 1) for x, y in LEAF], fill=255); m = np.asarray(im.resize((2 * w + 1,) * 2, Image.BOX), float) / 255
        lx, ly = (c * xx - s * yy) / size, (-s * xx - c * yy) / size; rib = np.minimum(1, np.minimum(np.abs(lx), np.minimum(np.abs(ly + .1 - .75 * np.abs(lx)), np.abs(ly + .42 + .15 * np.abs(lx)))) * 26)          # the leaf's own axes; its ribs are a little lighter
        gx, gy = r.gauss(0, .5), r.gauss(.45, .4); lift = f * 1.5 + .22 * (gx * lx + gy * ly) - .18 * lx * lx - .1 * ly * ly; tone = min(1.16, (.46 + .58 * f) * (1 + .18 * gy + .18 * gx) * r.uniform(.84, 1.14))
        col = np.array(r.choices(((88, 128, 48), (104, 142, 54), (74, 114, 44), (116, 146, 60), (122, 118, 58), (64, 100, 42)), (30, 24, 24, 11, 1, 8))[0], float) * tone; shade = (1 + .17 * (gx * lx - gy * ly)) * (1 + .20 * (1 - rib)); X, Y = (int(x0) + xx) % N, (int(y0) + yy) % N
        C[(Y + int(.010 * PX)) % N, (X + int(.006 * PX)) % N] *= (1 - .36 * m)[..., None]; C[Y, X] = C[Y, X] * (1 - m[..., None]) + (col[None, None] * shade[..., None]) * m[..., None]; H[Y, X] = np.where(m > .5, lift, H[Y, X])          # first its shadow on the leaves behind
    K = (np.roll(H, 1, 0) + np.roll(H, -1, 0) + np.roll(H, 1, 1) + np.roll(H, -1, 1) + 4 * H) / 8; save('ivy_colour.jpg', C, 1024); save('ivy_normal.jpg', normal(K, .030 * PX), 1024); return C.mean((0, 1)).round()
def timber():
    N, TILE, M = 2048, 3.50, 14; PX = N / TILE; g = np.random.default_rng(14); C = np.zeros((N, N, 3)); H = np.zeros((N, N)); v = (N - .5 - np.arange(N)) / PX          # v: metres over the foot
    def noise(h, w, a, b):          # soft noise, a metres long and b metres wide
        y, x = max(4, int(h / PX / a) + 3), max(4, int(w / PX / b) + 3); Z = Image.fromarray(g.normal(size=(y, x)).astype(np.float32)); return np.asarray(Z.resize((w, h), Image.BICUBIC))
    for i in range(M):
        x0, x1 = round(i * N / M), round((i + 1) * N / M); w = x1 - x0; u = (np.arange(w) + .5) / w; base = np.array([(156, 124, 97), (148, 126, 105), (166, 130, 99), (138, 110, 88), (152, 133, 114), (160, 121, 92), (144, 116, 92)][i % 7], float) * g.uniform(.94, 1.06)
        bend = noise(N, w, .9, .5) * .018; U = (u[None] + bend) * .25; fine = np.zeros((N, w))
        for b, k in ((.030, .55), (.012, .40), (.0045, .35)): Z = noise(64, 4 * w, 99, b).mean(0); s = np.clip((U / .25 * .5 + .25) * 4 * w, 0, 4 * w - 1); fine += k * Z[s.astype(int)]          # the grain follows a slow bend
        fine += .35 * noise(N, w, .35, .006); long = noise(N, w, 1.6, .05); wash = np.clip(.5 + .5 * noise(N, w, .8, .25), 0, 1)[..., None]; tone = 1 + .085 * fine + .05 * long; col = base[None, None] * tone[..., None]; grey = col.mean(-1, keepdims=True) * np.array([1.04, 1.0, .95]); col = col * (1 - .42 * wash) + grey * .42 * wash          # gone grey where the rain runs
        for _ in range(g.integers(1, 4)): ku, kv, q = g.uniform(.15, .85), g.uniform(.3, 3.2), g.uniform(.006, .013); d = np.hypot((u[None] - ku) * .25, (v[:, None] - kv) * .6) / q; col *= (1 - .45 * np.exp(-d ** 2))[..., None]          # a knot
        foot = np.exp(-np.maximum(v, 0) / g.uniform(.10, .20))[:, None] * np.clip(.75 + .55 * noise(N, w, .12, .04), 0, 1.25); damp = np.exp(-np.maximum(v, 0) / .45)[:, None]; col *= (1 - .22 * damp)[..., None]; moss = np.array([82, 98, 46], float) * (1 + .16 * noise(N, w, .02, .012))[..., None]; m = np.clip(foot, 0, .88)[..., None]; col = col * (1 - m) + moss * m
        e = np.minimum(u, 1 - u) * .25; col *= (1 - .16 * np.exp(-e / .004))[None, :, None]; C[:, x0:x1] = col; H[:, x0:x1] = .55 * fine + 1.2 * m[..., 0] * noise(N, w, .02, .012)
    save('timber_colour.jpg', C, 2048); save('timber_normal.jpg', normal(H, .55), 1024); return C.mean((0, 1)).round()
if __name__ == '__main__': print('middle colours: ivy', ivy(), ' planks', timber())
