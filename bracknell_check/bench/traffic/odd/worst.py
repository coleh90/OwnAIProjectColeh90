"""The worst places of every kind, what causes them, and what is left of them (job 29).   python3 worst.py before.json net.json after.json "title" [how many, 20] >> ODD_worst.md

The three files are odd.py's (--out): the recording on the old net, the same recording on the new net, and the mended recording on the new net.
Cause: an event that the same car (or pair) doesn't have on the new net came from the net; if it is still there it is in the recording.  Events within 15 m of each other are one place; its worst event stands for it."""
import collections, gzip, json, math, os, sys
import numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); UNIT = dict(one_place='s in each other', in_bus='s in a bus', close='m apart', crossing='s apart', brake='m/s2', pull='m/s2', sideways='m/s to the side', spin='degrees a second', crab='degrees askew', idle='s', waits='s', pop='', bump='m/s2 up or down', wrong_way='m the wrong way')
class Roads:
    def __init__(s):
        P, s.name = [], []
        for w in json.load(gzip.open(os.path.join(HERE, '..', '..', 'satnav', 'roads.json.gz')))['ways']:
            t = w['tags']; n = t.get('name') or t.get('ref')
            if not n or t.get('highway') in ('footway', 'cycleway', 'path', 'bridleway', 'steps'): continue
            q = np.array(w['points'], float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; k = np.arange(0, d[-1] + 5, 5.0); P.append(np.c_[np.interp(k, d, q[:, 0]), np.interp(k, d, q[:, 1])]); s.name += [n] * len(k)
        s.tree = cKDTree(np.vstack(P))
    def at(s, e, n): d, i = s.tree.query((e, n)); return s.name[i] if d < 40 else ''
def main():
    (o, i), (net, _), (aft, j) = (json.load(open(f))[0] for f in sys.argv[1:4]); title = sys.argv[4]; most = int(sys.argv[5]) if len(sys.argv) > 5 else 20; R = Roads(); h, h2 = 3600 / i['seconds'], 3600 / j['seconds']; print('\n# %s\n' % title)
    for kind, L in o.items():
        low = kind in ('close', 'crossing'); bad = lambda e: -e['size'] if low else e['size']; L = sorted(L, key=bad, reverse=True); taken = []; A = [e['at'] for e in aft[kind]]; tree = cKDTree(np.array([e['at'] for e in L], float)) if L else None; same = collections.defaultdict(list)
        for e in net[kind]: same[tuple(sorted(e['who']))].append(e)
        print('## %s: %.0f an hour, %.0f after' % (kind, len(L) * h, len(A) * h2))
        if not L: print(); continue
        print('| second | east, north | road | %s | an hour here | cause | after, an hour |\n|---|---|---|---|---|---|---|' % UNIT.get(kind, ''))
        for e in L:
            if any(math.dist(e['at'], q) < 15 for q in taken): continue
            taken.append(e['at']); n = len(tree.query_ball_point(e['at'], 15)); left = sum(math.dist(e['at'], q) < 15 for q in A); S = [q for q in same[tuple(sorted(e['who']))] if abs(q['t'] - e['t']) <= 3 + (e['size'] if kind in ('one_place', 'in_bus', 'idle', 'waits') else 0)]; still = any(q['size'] <= 1.5 * e['size'] + .1 if low else q['size'] >= .6 * e['size'] for q in S)
            print('| %.1f | %d, %d | %s | %.4g%s | %.0f | %s | %.0f |' % (e['t'], *e['at'], R.at(*e['at']), e['size'], ' ' + e['what'] if 'what' in e else '', n * h, 'recording' if still or kind in ('idle', 'waits', 'pop') else 'net', left * h2))
            if len(taken) >= most: break
        print()
if __name__ == '__main__': main()
