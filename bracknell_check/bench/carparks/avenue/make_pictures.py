"""Two pictures for the planted walls and hedges of The Avenue car park: ivy, leaf by leaf, reckoned here and nowhere copied from (job 50).     python make_pictures.py          needs numpy, pillow          -> pictures/ivy_colour.jpg, ivy_normal.jpg (green down, as Unreal wants it)
A tile of 1.60 x 1.60 m that goes on at every edge; u to the right, v up, in metres."""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); N, TILE = 1536, 1.60; PX = N / TILE; r = random.Random(5); C = np.zeros((N, N, 3)); H = np.zeros((N, N)); C[:] = (18, 24, 12)
LEAF = [(0, -.50), (.16, -.46), (.34, -.50), (.50, -.30), (.36, -.14), (.52, .04), (.48, .22), (.24, .18), (.14, .44), (0, .62)]; LEAF = LEAF + [(-x, y) for x, y in LEAF[-2:0:-1]]          # five soft points, stalk at the foot, tip up
n = 5200
for i in range(n):
    f = i / n; size = r.uniform(.055, .095) * (1.05 - .25 * f) * PX; a = math.pi + r.gauss(0, .55); x0, y0 = r.uniform(0, N), r.uniform(0, N); w = int(size * .75) + 3; yy, xx = np.mgrid[-w:w + 1, -w:w + 1]; c, s = math.cos(a), math.sin(a)
    im = Image.new('L', (2 * (2 * w + 1),) * 2); d = ImageDraw.Draw(im); d.polygon([((c * x - s * y) * size * 2 + 2 * w + 1, -(s * x + c * y) * size * 2 + 2 * w + 1) for x, y in LEAF], fill=255); m = np.asarray(im.resize((2 * w + 1,) * 2, Image.BOX), float) / 255
    lx, ly = (c * xx - s * yy * 1) / size, (-s * xx - c * yy) / size; lx, ly = (c * xx + s * -yy) / size, (-s * xx + c * -yy) / size; rib = np.minimum(1, np.minimum(np.abs(lx), np.minimum(np.abs(ly + .1 - .75 * np.abs(lx)), np.abs(ly + .42 + .15 * np.abs(lx)))) * 26)          # the leaf's own axes; its ribs are a little lighter
    gx, gy = r.gauss(0, .5), r.gauss(.45, .4); lift = f * 1.5 + .22 * (gx * lx + gy * ly) - .18 * lx * lx - .1 * ly * ly; tone = min(1.16, (.42 + .62 * f) * (1 + .30 * gy * .6 + .18 * gx) * r.uniform(.82, 1.14))
    col = np.array(r.choices(((74, 112, 42), (88, 124, 48), (60, 98, 40), (98, 126, 54), (112, 108, 54), (52, 84, 38)), (30, 24, 24, 11, 1, 8))[0], float) * tone; shade = (1 + .34 * (gy * -ly * .5 + gx * lx * .5)) * (1 + .20 * (1 - rib)); X, Y = (int(x0) + xx) % N, (int(y0) + yy) % N; edge = np.clip(m * 1.0, 0, 1)
    fall = (int(x0) + xx + int(.006 * PX)) % N, (int(y0) + yy + int(.010 * PX)) % N; C[fall[1], fall[0]] *= (1 - .38 * m)[..., None]          # its shadow on the leaves behind
    C[Y, X] = C[Y, X] * (1 - edge[..., None]) + (col[None, None] * shade[..., None]) * edge[..., None]; H[Y, X] = np.where(m > .5, lift, H[Y, X])
K = (np.roll(H, 1, 0) + np.roll(H, -1, 0) + np.roll(H, 1, 1) + np.roll(H, -1, 1) + 4 * H) / 8; s = .030 * PX; dx = (np.roll(K, -1, 1) - np.roll(K, 1, 1)) / 2 * s; dy = (np.roll(K, -1, 0) - np.roll(K, 1, 0)) / 2 * s; q = 1 / np.sqrt(1 + np.clip(dx, -2, 2) ** 2 + np.clip(dy, -2, 2) ** 2); nx, ny = -np.clip(dx, -2, 2) * q, -np.clip(dy, -2, 2) * q          # dy goes down in the picture, and green is down
os.makedirs(os.path.join(HERE, 'pictures'), exist_ok=True); Image.fromarray(np.clip(C, 0, 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS).save(os.path.join(HERE, 'pictures', 'ivy_colour.jpg'), quality=88); Image.fromarray(np.clip(np.stack([nx, ny, q], -1) * 127.5 + 127.5, 0, 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS).save(os.path.join(HERE, 'pictures', 'ivy_normal.jpg'), quality=88); print('middle colour', C.mean((0, 1)).round())
