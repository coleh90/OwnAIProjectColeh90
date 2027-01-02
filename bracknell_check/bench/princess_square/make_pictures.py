"""The pictures for Princess Square's inside, every one reckoned here; no photo goes in.     Claude, 1 January 2027, for Project Bracknell (job 51).
    python make_pictures.py [names]          needs numpy and Pillow; writes pictures/*.jpg
In every picture v runs upwards (v = 0 is its lower edge), reliefs have green down, as in the car parks."""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'pictures'); os.makedirs(OUT, exist_ok=True)
def save(n, a, q=90): a = a if isinstance(a, Image.Image) else Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); a.convert('RGB').save(os.path.join(OUT, n), quality=q, optimize=True); print('%-22s %s %d kB' % (n, a.size, os.path.getsize(os.path.join(OUT, n)) // 1024))
def relief(h, tile, size, strong=1.0):
    """heights in metres -> a picture of slopes, green down; it repeats"""
    k = size / tile * strong; gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k / 2; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k / 2; n = np.stack([-gx, -gy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); return (n * .5 + .5) * 255
def noise(shape, step, q, loops=3):
    """soft noise that repeats at the edges, about 0 with a spread of 1"""
    a = np.zeros(shape)
    for i in range(loops):
        g = q.normal(size=(max(2, shape[0] // (step >> i) or 2), max(2, shape[1] // (step >> i) or 2))); y, x = np.arange(shape[0]) * g.shape[0] / shape[0], np.arange(shape[1]) * g.shape[1] / shape[1]; i0, j0 = y.astype(int), x.astype(int); fy, fx = (y - i0)[:, None], (x - j0)[None]; fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx); i1, j1 = (i0 + 1) % g.shape[0], (j0 + 1) % g.shape[1]; a += ((g[i0][:, j0] * (1 - fx) + g[i0][:, j1] * fx) * (1 - fy) + (g[i1][:, j0] * (1 - fx) + g[i1][:, j1] * fx) * fy) / 2 ** i
    return a / a.std()
# ---------------------------------------------------------------- the floor: 7.2 x 7.2 m, tiles of 0.6 x 0.3 m in rows, every second row shifted by half a tile; grey ones lie closer together in some places
def floor(W=2048):
    q = np.random.default_rng(11); a = np.zeros((W, W, 3)); rows = 24; h = W / rows; L = W / 12; white, light, mid, dark = np.array([236, 234, 229.]), np.array([207, 204, 198.]), np.array([170, 168, 164.]), np.array([143, 141, 139.]); rough = noise((W, W), 96, q); thick = noise((rows, 12), 6, q, 1)
    for r in range(rows):
        y0, y1 = round(r * h), round((r + 1) * h); off = (r % 2) * L / 2
        for c in range(12):
            t = q.random() / max(.25, 1 + .75 * thick[r, c]); col = light if t < .11 else mid if t < .21 else dark if t < .24 else white; col = col + q.normal(0, 2.2); xs = np.arange(round(off + c * L), round(off + (c + 1) * L)) % W; a[y0:y1, xs] = col; a[y0:y1, xs[:1]] = 188
        a[y0:y0 + 1] = 188
    save('floor_colour.jpg', a * (1 + .012 * rough[..., None]))
# ---------------------------------------------------------------- the slatted ceiling: 0.4 x 0.4 m, four slats along v
def slats(W=512):
    x = np.arange(W) / W * 4 % 1; on = (x < .62); edge = np.minimum(np.abs(x - .0), np.abs(x - .62)); col = np.where(on, 236 - 26 * np.exp(-edge * 26), 74 + 40 * np.exp(-np.abs(x - .81) * 14)); a = np.repeat(np.repeat(col[None, :, None], W, 0), 3, 2); save('slats_colour.jpg', a); h = np.where(on, .012, 0.0); h = np.convolve(np.r_[h[-4:], h, h[:4]], np.ones(5) / 5, 'same')[4:-4]; save('slats_normal.jpg', relief(np.repeat(h[None], W, 0), .4, W, .8))
# ---------------------------------------------------------------- timber: 1 x 2 m, warm brown, the grain along v
def timber(W=512, H=1024):
    q = np.random.default_rng(5); x = np.arange(W) / W; g = noise((H, W), 256, q); fine = noise((8, W), 8, q)[np.zeros(H, int)] + .5 * noise((16, W), 16, q)[(np.arange(H) * 16 // H)]; ring = np.sin((x[None] * 34 + g * .9) * 2 * np.pi / 2); col = np.array([172, 127, 74.])[None, None] * (1 + .035 * ring + .065 * fine + .05 * g)[..., None]; save('timber_colour.jpg', col)
# ---------------------------------------------------------------- the lanterns' sheets: 8.6 x 6.6 m, white metal with holes; where trees are, the holes are missing.  My own trees
def leaves(W=2048, H=1572, tile=(8.6, 6.6)):
    q = random.Random(51); m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m); k = W / tile[0]
    def dot(f):          # everything is drawn three times, so that it repeats sideways
        for s in (-W, 0, W): f(s)
    def leaf(x, y, a, L):
        """a leaf with five blunt lobes on each side"""
        R = []
        for side in (1, -1):
            S = []
            for i in range(15): t = i / 14; w = L * (.015 if t < .14 else .05 + .25 * math.sin(math.pi * (t - .14) / .86) ** .75 * (1 + .62 * math.sin((t - .14) / .86 * math.pi * 7 - .6))) * (0 if i in (0, 14) else 1); S.append((t * L, side * w))
            R += S if side == 1 else S[::-1]
        P = [(x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)) for u, v in R]; dot(lambda s: d.polygon([(px + s, H - py) for px, py in P], fill=255))
    def twig(x, y, a, L, w, n):
        """a branch of n more forks, grown from (x, y) in direction a"""
        m_ = 7; P = [(x, y)]; b = a
        for i in range(m_): b += q.uniform(-.17, .17) + (math.pi / 2 - b) * .035; x += math.cos(b) * L / m_; y += math.sin(b) * L / m_; P.append((x, y))
        for i, ((x0, y0), (x1, y1)) in enumerate(zip(P, P[1:])): v = max(2, int(w * (1 - .45 * i / m_))); dot(lambda s: (d.line([(x0 + s, H - y0), (x1 + s, H - y1)], fill=255, width=v), d.ellipse([x1 + s - v / 2, H - y1 - v / 2, x1 + s + v / 2, H - y1 + v / 2], fill=255)))
        if n == 0:
            for i in range(q.randint(2, 4)): t = q.choice(P[3:]); leaf(*t, b + q.choice((-1, 1)) * q.uniform(.5, 1.5), q.uniform(.20, .32) * k)
            leaf(x, y, b, .30 * k); return
        s0 = q.choice((-1, 1)); twig(*P[-1], b + s0 * q.uniform(.12, .42), L * q.uniform(.74, .92), w * .74, n - 1); twig(*P[m_ - q.randint(0, 3)], b - s0 * q.uniform(.45, .95), L * q.uniform(.60, .84), w * .56, n - 1)
        if n < 4 and q.random() < .35: twig(*P[q.randint(2, 4)], b + q.choice((-1, 1)) * q.uniform(.8, 1.3), L * .42, w * .40, 0)
    for x, a, L, w in ((1.2, 1.42, 1.62, .13), (4.3, 1.74, 1.40, .11), (6.9, 1.50, 1.70, .14)): twig(x * k, -.1 * k, a, L * k, w * k, 5)
    M = np.asarray(m.filter(ImageFilter.GaussianBlur(1.2)), float) / 255; y, x = np.mgrid[0:H, 0:W]; p = tile[0] * 1000 / W; c = 43.0; n = round(tile[0] * 1000 / c); c = tile[0] * 1000 / n; row = (y * p // (c * .866)).astype(int); cx = ((x * p + (row % 2) * c / 2) % c) - c / 2; cy = (y * p % (c * .866)) - c * .433; r = np.hypot(cx, cy); hole = np.clip((14.5 - r) / 2.5 + .5, 0, 1) * (1 - .93 * M); joint = (np.minimum(x * p % 2150, 2150 - x * p % 2150) < 7) | (np.abs(y * p - 3300) < 7)
    base = 240 - 172 * hole; base = np.where(joint, 120, base); save('sheets_colour.jpg', np.repeat(base[..., None], 3, 2), 86)
# ---------------------------------------------------------------- goods on shelves, 2 x 2 m each; words on them are only strokes
def goods(W=1024):
    for name, rows, fill in (('goods', 5, 'box'), ('clothes', 2, 'hang'), ('books', 6, 'book'), ('cards', 9, 'card')):
        q = random.Random(name); im = Image.new('RGB', (W, W), (226, 226, 222) if fill != 'book' else (196, 164, 122)); d = ImageDraw.Draw(im); h = W / rows
        for r in range(rows):
            y1 = (r + 1) * h - h * .07; x = 0.0; d.rectangle([0, r * h, W, y1], fill=(150, 150, 148) if fill in ('box', 'card') else (92, 84, 74) if fill == 'book' else (214, 213, 208))
            while x < W - 4:
                tone = q.choice([(196, 42, 38), (228, 176, 32), (34, 92, 158), (38, 130, 84), (236, 236, 232), (232, 118, 34), (120, 60, 130), (64, 64, 70), (222, 150, 168), (90, 170, 190), (146, 112, 74), (236, 224, 190)]); tone = tuple(int(c * q.uniform(.72, 1.05)) for c in tone)
                if fill == 'box':
                    w = q.uniform(.045, .16) * W / 2; n = q.randint(2, 6); t = h * q.uniform(.45, .84)
                    for i in range(n):
                        if x > W: break
                        d.rectangle([x + 1, y1 - t, x + w - 1, y1], fill=tone); d.rectangle([x + w * .15, y1 - t * .74, x + w * .85, y1 - t * .5], fill=tuple(min(255, c + 70) for c in tone)); d.line([(x + w * .2, y1 - t * .3), (x + w * .8, y1 - t * .3)], fill=(240, 240, 236), width=2); x += w
                elif fill == 'hang':
                    for i in range(q.randint(3, 8)):
                        w = q.uniform(.030, .062) * W / 2; t = h * q.uniform(.62, .86); tt = tuple(int(c * q.uniform(.9, 1.06)) for c in tone); d.polygon([(x, r * h + h * .11), (x + w * 1.5, r * h + h * .13), (x + w * 1.6, r * h + t), (x - w * .1, r * h + t + q.uniform(-6, 6))], fill=tuple(min(255, c) for c in tt), outline=tuple(int(c * .6) for c in tone)); x += w
                elif fill == 'book':
                    w = q.uniform(.016, .045) * W / 2; t = h * q.uniform(.55, .86); d.rectangle([x, y1 - t, x + w, y1], fill=tone, outline=tuple(int(c * .55) for c in tone)); d.line([(x + w / 2, y1 - t * .8), (x + w / 2, y1 - t * .45)], fill=(236, 226, 196), width=max(1, int(w / 4))); x += w
                else: w = .13 * W / 2; d.rectangle([x + 3, y1 - h * .8, x + w - 3, y1], fill=tone); d.ellipse([x + w * .25, y1 - h * .62, x + w * .75, y1 - h * .3], fill=tuple(min(255, c + 60) for c in tone)); x += w
            d.rectangle([0, y1, W, (r + 1) * h], fill=(232, 232, 228) if fill != 'book' else (176, 142, 100))
            if fill == 'hang': d.rectangle([0, r * h + h * .07, W, r * h + h * .095], fill=(120, 122, 124))
        save('%s_colour.jpg' % name, im)
# ---------------------------------------------------------------- roller shutters 0.3 x 0.3 m; the screen for the buses; a board with keys
def shutter(W=256): y = np.arange(W) / W * 4 % 1; h = .006 * np.sin(np.pi * np.clip(y / .86, 0, 1)) ** .6 * (y < .86); save('shutter_normal.jpg', relief(np.repeat(h[:, None], W, 1), .3, W))
def screen(W=768, H=432):
    q = random.Random(8); im = Image.new('RGB', (W, H), (18, 92, 158)); d = ImageDraw.Draw(im); d.rectangle([0, 0, W, 54], fill=(230, 236, 240)); d.rectangle([24, 18, 330, 36], fill=(20, 60, 110)); d.rectangle([W - 120, 16, W - 24, 38], fill=(20, 60, 110))
    for i in range(8): y = 70 + i * 44; d.rectangle([0, y - 6, W, y + 32], fill=(24, 112, 182) if i % 2 else (18, 92, 158)); [d.rectangle([x, y + 4, x + w, y + 20], fill=(222, 240, 250)) for x, w in ((28, 62), (130, q.randint(150, 330)), (W - 130, 84))]
    save('screen_colour.jpg', im)
def keys(W=512):
    q = random.Random(3); im = Image.new('RGB', (W, W), (206, 178, 34)); d = ImageDraw.Draw(im)
    for r in range(9):
        for c in range(22): x, y = 12 + c * 23, 14 + r * 56; t = q.choice([(196, 196, 198), (172, 150, 84), (210, 210, 212), (150, 152, 156)]); d.ellipse([x, y, x + 13, y + 13], fill=t, outline=(90, 84, 40)); d.rectangle([x + 4, y + 12, x + 9, y + 38], fill=t)
    save('keys_colour.jpg', im)
if __name__ == '__main__':
    for n in sys.argv[1:] or ['floor', 'slats', 'timber', 'leaves', 'goods', 'shutter', 'screen', 'keys']: globals()[n]()
