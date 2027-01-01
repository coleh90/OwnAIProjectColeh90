"""Draws the patterns of the 458's inside (job 41): cloth, floor, line map, notices.  All of them are our own drawings: nothing is traced, no names, no marks.     python pictures_r2.py          needs numpy and Pillow"""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pictures'); os.makedirs(O, exist_ok=True); q = np.random.default_rng(458)
def save(a, n): Image.fromarray(np.clip(a, 0, 255).astype('uint8')).save(os.path.join(O, n), optimize=True)
def weave(a, k=9.0):          # threads: a fine up and down
    h, w = a.shape[:2]; y, x = np.mgrid[:h, :w]; return a * (1 + .045 * np.sin(x * np.pi / 2) * np.cos(y * np.pi / 2))[..., None] + q.normal(0, k * .45, (h, w, 1))
def cloth(n, base, dark, bright, small):
    """a check of 64 mm: broad dark lines, thin bright ones between them, a small square where they cross.  512 pixels = 256 mm, it repeats"""
    a = np.zeros((512, 512, 3)) + base; y, x = np.mgrid[:512, :512]
    for u in (x, y): k = u % 128; a[(k >= 8) & (k < 26)] = a[(k >= 8) & (k < 26)] * .55 + np.array(dark) * .45
    for u in (x, y): k = u % 128; a[(k >= 74) & (k < 79)] = a[(k >= 74) & (k < 79)] * .35 + np.array(bright) * .65
    a[(x % 128 >= 8) & (x % 128 < 26) & (y % 128 >= 8) & (y % 128 < 26)] = dark; a[(abs(x % 128 - 76) < 8) & (abs(y % 128 - 76) < 8)] = small; save(weave(a), n)
cloth('cloth_red.png', (164, 28, 34), (84, 16, 38), (216, 116, 38), (226, 146, 52)); cloth('cloth_blue.png', (34, 42, 92), (18, 20, 50), (92, 118, 176), (128, 150, 196))
a = np.zeros((512, 512, 3)) + (70, 78, 92); a += q.normal(0, 4, (512, 512, 1))          # floor: blue-grey with small flecks, 1 m
for c, n, r in (((116, 124, 138), 2600, 1), ((38, 42, 54), 2600, 1), ((150, 154, 160), 420, 1)):
    for y, x in q.integers(0, 512, (n, 2)): a[np.ix_(np.arange(y, y + 1 + r) % 512, np.arange(x, x + 1 + r) % 512)] = c
save(a, 'floor.png')
# the line map over the doors: a line with stops and one branch, no names (900 x 113 mm)
m = Image.new('RGB', (1440, 180), (244, 246, 247)); d = ImageDraw.Draw(m); d.rectangle((0, 0, 1440, 22), fill=(92, 58, 120)); Y = 104; d.line((70, Y, 1370, Y), fill=(200, 42, 40), width=12); d.line((560, Y, 640, 150, 1050, 150), fill=(34, 72, 142), width=10, joint='curve')
for x in range(70, 1371, 65): d.ellipse((x - 9, Y - 9, x + 9, Y + 9), fill=(255, 255, 255), outline=(40, 40, 46), width=4); w = int(q.integers(22, 46)); d.line((x + 4, Y - 18, x + 4 + w, Y - 18 - w // 2), fill=(70, 72, 80), width=5)
for x in range(690, 1051, 72): d.ellipse((x - 8, 142, x + 8, 158), fill=(255, 255, 255), outline=(40, 40, 46), width=4)
m.save(os.path.join(O, 'line_map.png'), optimize=True)
# the framed board at the end wall: a net of lines, some text as grey bars (0.60 x 0.80 m)
m = Image.new('RGB', (600, 800), (246, 247, 248)); d = ImageDraw.Draw(m); d.rectangle((0, 0, 600, 84), fill=(88, 54, 118)); d.rectangle((30, 30, 330, 52), fill=(236, 232, 240)); C = [(200, 42, 40), (34, 72, 142), (40, 128, 80), (222, 140, 34), (90, 92, 100)]; c0 = np.array([392, 250])
for i, ang in enumerate((205, 180, 232, 262, 160, 288)):
    p = c0.astype(float); L = [tuple(p)]
    for k in range(6): t = np.radians(ang + (k % 3 - 1) * 24); p = p + np.array([np.cos(t), -np.sin(t)]) * q.integers(46, 74); L.append(tuple(np.clip(p, 34, 566)))
    d.line(L, fill=C[i % 5], width=8, joint='curve'); [d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(255, 255, 255), outline=(50, 50, 56), width=3) for x, y in L[1:]]
d.ellipse((c0[0] - 13, c0[1] - 13, c0[0] + 13, c0[1] + 13), fill=(30, 30, 34))
for k in range(9): d.rectangle((40, 610 + k * 18, 40 + int(q.integers(180, 500)), 617 + k * 18), fill=(150, 152, 158))
m.save(os.path.join(O, 'board.png'), optimize=True)
# a notice: a window with a hammer, as a plain figure on green (0.15 x 0.15 m)
m = Image.new('RGB', (240, 240), (28, 128, 74)); d = ImageDraw.Draw(m); d.rectangle((36, 44, 204, 170), outline=(255, 255, 255), width=10); d.line((96, 74, 150, 142), fill=(255, 255, 255), width=12); d.rectangle((70, 52, 112, 82), fill=(255, 255, 255)); d.rectangle((36, 192, 204, 206), fill=(255, 255, 255)); m.save(os.path.join(O, 'notice.png'), optimize=True)
# the display over the end doors: amber dots, a time and an arrow, no names (0.90 x 0.12 m)
m = Image.new('RGB', (90, 12), (10, 9, 8)); d = ImageDraw.Draw(m)
F = {'1': '010110010010111', '7': '111001010010010', ':': '000010000010000', '3': '111001011001111', '0': '111101101101111'}
def word(x, s):
    for c in s:
        for i, b in enumerate(F[c]):
            if b == '1': m.putpixel((x + i % 3, 3 + i // 3), (255, 150, 30))
        x += 4
word(6, '17:30'); [m.putpixel((34 + i, 5), (255, 150, 30)) for i in range(14)]; [m.putpixel((44 + abs(i) * -1 + 3, 5 + i), (255, 150, 30)) for i in range(-3, 4)]; [m.putpixel((56 + k, 3 + (k * 7 % 5)), (255, 150, 30)) for k in range(0, 28, 2)]
m = m.resize((1440, 192), Image.NEAREST); a = np.asarray(m, float); y, x = np.mgrid[:192, :1440]; a = a * np.clip(1.25 - (((x % 16 - 7.5) ** 2 + (y % 16 - 7.5) ** 2) / 42.0), 0, 1)[..., None]; save(a, 'display.png')
print({f: Image.open(os.path.join(O, f)).size for f in sorted(os.listdir(O))}, sum(os.path.getsize(os.path.join(O, f)) for f in os.listdir(O)) // 1024, 'kB')
