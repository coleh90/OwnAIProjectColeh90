"""Do two versions show the same traffic?      python3 compare.py traffic_r1.py traffic_fast.py
Each runs for 40 s at three places in a process of its own; every tenth picture the places of all shown vehicles are compared.
Allowed: 1 cm and 0.2 degrees within 60 m of the player, 30 cm within 200 m, 150 cm beyond; the same vehicles within 150 m."""
import sys, os, json, math, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); SPOTS = ((2330, 2640), (1265, 3935), (700, 1400))
if len(sys.argv) > 3 and sys.argv[1] == '--one':
    which, dst = sys.argv[2:4]; src = open(os.path.join(HERE, 'bench.py'), encoding='utf-8').read().split('# ---- 1. time per picture')[0]; sys.argv = [os.path.join(HERE, 'bench.py'), which, 'fast']
    G = dict(__name__='x', __file__=os.path.join(HERE, 'bench.py')); exec(compile(src, 'bench.py', 'exec'), G); R = []
    for x, y in SPOTS:
        w, act = G['world'](); p = G['U'].Actor('player'); px, py = G['ue'](x, y); p.loc = G['U'].Vector(px, py, 7000.0); F = []
        def each(i):
            if i % 10 == 0: F.append({str(b[0].i): (round(b[1] - px, 2), round(b[2] - py, 2), round(math.degrees(math.atan2(b[4], b[3])), 3)) for b in G['body_boxes']()})
        G['run'](w, p, 40.0, each=each); R.append(F)
    json.dump(R, open(dst, 'w')); sys.exit()
a, b = sys.argv[1:3]; T = []
for v in (a, b):
    f = tempfile.mktemp('.json'); subprocess.run([sys.executable, os.path.abspath(__file__), '--one', v, f], check=True); T.append(json.load(open(f))); os.remove(f)
bad = 0
for spot, A, B in zip(SPOTS, *T):
    worst = {60: 0., 200: 0., 1e9: 0.}; turn = 0.; miss = n = 0
    for P, Q in zip(A, B):
        for k, (x, y, d) in P.items():
            r = math.hypot(x, y) / 100.; q = Q.get(k)
            if q is None: miss += r < 150.; continue
            n += 1; band = next(m for m in worst if r <= m); worst[band] = max(worst[band], math.hypot(x - q[0], y - q[1]))
            if r <= 60.: turn = max(turn, abs((d - q[2] + 180.) % 360. - 180.))
        miss += sum(1 for k, (x, y, d) in Q.items() if k not in P and math.hypot(x, y) < 15000.)
    ok = worst[60] <= 1. and worst[200] <= 30. and worst[1e9] <= 150. and turn <= .2 and miss == 0; bad += not ok
    print(spot, 'OK' if ok else 'DIFFERENT', 'compared %d; furthest apart %.2f cm within 60 m, %.1f cm within 200 m, %.1f cm beyond; turned %.2f degrees; %d times a vehicle within 150 m only in one' % (n, worst[60], worst[200], worst[1e9], turn, miss))
print('OK' if not bad else 'NOT THE SAME')
