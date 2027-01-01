"""All pictures in look/ (job 42, second round), from what make2.py left in WORK and from out/walkers.json.gz.     python looks.py [names]     10 minutes          python looks.py player player_hoodie: player.jpg and player_in_a_car.jpg"""
import os, subprocess, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.environ.get('WORK', '/tmp/people2'); TMP = '/tmp/looks2'; OUT = os.path.join(HERE, 'look'); os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True)
N = sys.argv[1:] or 'woman_30 man_36 man_55 woman_62 man_28 woman_42 man_71 woman_25'.split()
def shots(n, src, how, views, *more):
    subprocess.run([sys.executable, '-W', 'ignore', os.path.join(HERE, 'look2.py'), os.path.join(WORK, src), n, how, TMP, *views, '--samples', '20', *more], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); return [Image.open(os.path.join(TMP, '%s_%s_%s.jpg' % (n, how, v))).copy() for v in views]
def sheet(rows, name, wide=1900, crop=None):
    """rows of pictures, all of one size -> one picture"""
    rows = [[i.crop([int(a * b) for a, b in zip(crop, i.size * 2)]) if crop else i for i in r] for r in rows]; w, h = rows[0][0].size; S = Image.new('RGB', (w * max(map(len, rows)), h * len(rows)))
    for y, r in enumerate(rows):
        for x, i in enumerate(r): S.paste(i, (x * w, y * h))
    f = min(1, wide / S.size[0]); S.resize((int(S.size[0] * f), int(S.size[1] * f)), Image.LANCZOS).save(os.path.join(OUT, name), quality=90)
cut = lambda L, k: [L[i:i + k] for i in range(0, len(L), k)]
subprocess.run([sys.executable, '-W', 'ignore', os.path.join(HERE, 'make2.py'), 'ease', *N], check=True)
if N[0].startswith('player'):          # python looks.py player player_hoodie
    sheet([shots(n, n + '_ease.npz', 'stand', ['selfie', 'three', 'behind', 'whole'], '--size', '620') + shots(n, n + '_sit.npz', 'sit', ['upper'], '--size', '620') for n in N], 'player.jpg', wide=2000); sheet([[shots(n, n + '_sit.npz', 'sit', ['pavement'], '--car', '--size', '900')[0] for n in N]], 'player_in_a_car.jpg', crop=(0, .05, 1, .85)); sys.exit()
A = [shots(n, n + '_sit.npz', 'sit', ['face', 'three', 'behind', 'upper'], '--size', '560') for n in N]; sheet(cut([i for a in A for i in a[:3]], 6), 'faces.jpg'); sheet(cut([a[3] for a in A], 4), 'drivers.jpg', crop=(.10, .05, .97, .99))
sheet(cut([shots(n, n + '_sit.npz', 'sit', ['pavement'], '--car', '--size', '640')[0] for n in N], 4), 'through_a_car.jpg', crop=(0, .05, 1, .85))
B = [shots(n, n + '_ease.npz', 'stand', ['whole', 'back'], '--size', '620') for n in N]; sheet([[b[0] for b in B], [b[1] for b in B]], 'standing.jpg', crop=(.24, .04, .76, .97))
for v in ('side', 'front', 'behind'): subprocess.run([sys.executable, '-W', 'ignore', os.path.join(HERE, 'look_walk2.py'), os.path.join(HERE, 'out', 'walkers.json.gz'), ','.join(N), os.path.join(OUT, 'walk_%s.jpg' % v), '--from', v, '--size', '1800'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
subprocess.run([sys.executable, '-W', 'ignore', os.path.join(HERE, 'look_walk2.py'), os.path.join(HERE, 'out', 'walkers.json.gz'), N[0], os.path.join(OUT, 'one_step.jpg'), '--from', 'side', '--size', '1800'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print('look/:', sorted(os.listdir(OUT)))
