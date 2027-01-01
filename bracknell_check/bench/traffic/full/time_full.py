"""What the cars cost the game, at the three places of ../bench.py (job 32).   python3 time_full.py name=recording.bin[@share] ...      ms a picture, 20 s each after 6 s, the middle one of three runs; the cars' script is traffic_r4.py with all cars

@0.5: only the half of the cars with the lowest rank is shown, as traffic_r4.share(0.5) does it in the game.  bench.py begins at the first second of the recording; here also in the middle of the hour, when the queues are longest.  'within 450 m' is how many cars drive or stand there: the script shows the 160 nearest at most (NEAR)."""
import importlib.util, os, statistics, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); TR = os.environ.get('TRAFFIC') or os.path.join(HERE, '..'); sys.path[:0] = [os.path.join(TR, d) for d in ('odd', 'lights', '')]
import numpy as np, recording as RC, unreal as U, play as PL; U.log_warning = lambda *a: None
NET = os.path.join(TR, 'now', 'traffic_net.bin'); FPS = 60; PLACES = (('Bagshot Road by the Sports Centre roundabout', (2330, 2640)), ('Twin Bridges roundabout', (1265, 3935)), ('a quiet street (Ringwood)', (700, 1400)))
def one(path, place, t0, which, secs=20, near=None):
    path, share = (path.split('@') + ['1'])[:2]; share = float(share)
    T, lab = PL.cars(which, path, NET); hour = int(lab[:2]) + int(lab[2:]) / 60.0; w = PL.world(T); p = U.Actor('player'); p.loc = U.Vector((place[0] - 3000.0) * 100.0, (3000.0 - place[1]) * 100.0, 7000.0); ms = []; n = []
    if near: T.NEAR = near
    if hasattr(T, 'share'): T.share(share)
    T.tick(w, p, 1 / FPS, hour, 0.0); T.S['t'] = t0; T._clear()
    for k in range((6 + secs) * FPS):
        a = time.process_time(); T.tick(w, p, 1 / FPS, hour, 0.0); b = (time.process_time() - a) * 1000.0
        if k >= 6 * FPS: ms.append(b); n.append(len(T.S['shown']))
    assert T.S['fail'] == 0; return statistics.mean(ms), sorted(ms)[int(len(ms) * .95)], statistics.mean(n), T
def around(path, place, t0, N):
    path = path.split('@')[0]
    F, _ = RC.film(RC.Rec(path, N), t0 + 6.0, t0 + 26.0, 5.0); x, y = (place[0] - 3000.0) * 100.0, (3000.0 - place[1]) * 100.0; return (np.hypot(F[:, 2] - x, F[:, 3] - y) < 45000.0).sum() / len(np.unique(F[:, 1]))
def main(files, which=None, near=None):
    N = RC.Net(NET); which = which or os.path.join(HERE, 'traffic_r4.py'); R = {}; print('| | | %s |\n|---|---|%s' % (' | '.join(n for n, _ in files), '---|' * len(files)))
    for name, place in PLACES:
        for t0, when in ((0.0, 'first half minute'), (1800.0, 'after half an hour')):
            C = []
            for n, f in files: r = sorted((one(f, place, t0, which, near=near) for _ in range(3)), key=lambda q: q[0])[1]; R[name, t0, n] = r[:3]; C.append('%.2f / %.2f (%d; within 450 m %d)' % (*r[:3], around(f, place, t0, N)))
            print('| %s | %s | %s |' % (name, when, ' | '.join(C)), flush=True)
    for n, _ in files: v = [r[0] for (a, b, c), r in R.items() if c == n]; print('%s: %.2f ms on average, at most %.2f%s' % (n, statistics.mean(v), max(v), '' if max(v) <= 2.0 else '   MORE THAN 2 ms'))
    return R
if __name__ == '__main__': main([a.split('=', 1) for a in sys.argv[1:] if '=' in a], near=int(os.environ.get('NEAR', 0)) or None)
