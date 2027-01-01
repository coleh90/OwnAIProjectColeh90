"""Pictures of the player in look/, from the FBX files as a game would read them.     python look_player.py [outfits] [faces] [moves] [car]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'rocketbox'))
import bpy, numpy as np
from PIL import Image
import look_rb as L
OUT = os.path.join(HERE, 'look'); os.makedirs(OUT, exist_ok=True); TMP = os.environ.get('WORK', '/tmp'); SHOT = os.path.join(TMP, 'pl_shot.jpg'); N3 = ('player_short', 'player', 'player_hoodie'); what = sys.argv[1:] or ['outfits', 'faces', 'moves', 'car']
def sheet(rows, name, wide=2000):
    w, h = rows[0][0].size; S = Image.new('RGB', (w * max(map(len, rows)), h * len(rows))); [S.paste(i, (w * x, h * y)) for y, r in enumerate(rows) for x, i in enumerate(r)]; k = min(1, wide / S.size[0]); S.resize((int(S.size[0] * k), int(S.size[1] * k)), Image.LANCZOS).save(os.path.join(OUT, name), quality=91); print(name, flush=True)
def head(p): q = (p.a.matrix_world @ p.a.pose.bones['Bip01 LEye'].matrix).translation + (p.a.matrix_world @ p.a.pose.bones['Bip01 REye'].matrix).translation; e = np.array(q) / 2; n = np.array((p.a.matrix_world @ p.a.pose.bones['Bip01 MNose'].matrix).translation) - np.array((p.a.matrix_world @ p.a.pose.bones['Bip01 Head'].matrix).translation); n[2] = 0; n /= np.linalg.norm(n); return e, n, np.array([-n[1], n[0], 0])
if 'outfits' in what:
    c = L.scene(620, 1000, 28); rows = [[], []]
    for n, t in zip(N3, (5, 640, 400)):
        p = L.One(n, HERE); o = p.at('stand', t); e, f, s = head(p); m = np.array([0, 0, .96]); k = .01 if np.abs(e).max() > 10 else 1.
        rows[0].append(L.shot(c, (3.9, 1.7, 1.45), m, 32, SHOT)); rows[1].append(L.shot(c, (-3.9, -1.5, 1.60), m, 32, SHOT)); bpy.data.objects.remove(o)
    sheet(rows, 'outfits.jpg', 1860)
if 'faces' in what:
    c = L.scene(640, 720, 36); rows = []
    for n, t in zip(N3, (5, 5, 400)):
        p = L.One(n, HERE); o = p.at('stand', t); e, f, s = head(p); e = e + [0, 0, -.02]; rows.append([L.shot(c, e + f * a + s * b + [0, 0, z], e - f * .03, w, SHOT) for a, b, z, w in ((.95, 0, -.02, 22), (.72, .62, .04, 22), (.05, .95, .03, 22), (-.80, .50, .14, 24))]); bpy.data.objects.remove(o)
    sheet(rows, 'faces.jpg')
if 'moves' in what:
    c = L.scene(1900, 500, 20); I = []
    for n, k, gap in (('player', 'walk', .98), ('player_short', 'run', 1.02), ('player_hoodie', 'stand', .98)):
        p = L.One(n, HERE); M = p.long[k]; A = [p.at(k, M * i / 9, ((i - 4) * gap, 0, 0) if k != 'stand' else (0, (i - 4) * gap, 0)) for i in range(9)]; I.append([L.shot(c, (0, -11, 1.25) if k != 'stand' else (11, 0, 1.25), (0, 0, .97), 45, SHOT)]); [bpy.data.objects.remove(o) for o in A]
    sheet(I, 'moves.jpg', 1900)
if 'car' in what: L.in_a_car(HERE, os.path.join(OUT, 'in_a_car.jpg')); print('in_a_car.jpg')
