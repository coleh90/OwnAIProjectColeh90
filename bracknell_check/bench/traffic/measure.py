"""What each change in traffic_fast.py saves: put one change back at a time and time the three places again.
python3 measure.py          (5 rounds; medians; about six minutes)"""
import os
import re
import statistics
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OLD_WHERE = '''
def _where(p, i, u, A):
    v = _new(i); s, q = _s_at(v, u); return _at(v, s)
'''
CHANGES = {
    'straight stretch remembered (_place)': [('if not c[0] <= sf < c[1]: c = v.fc = _stretch(v, sf)', 'c = NONE'), ('if not c[0] <= sr < c[1]: c = v.rc = _stretch(v, sr)', 'c = NONE')],
    'recorded speed not looked up twice': [('r = _place(v, u, sq)', 'r = _place(v, u)'), ('if t0 <= u < t1: s0', 'if False: s0')],
    '_gap leaves out steps that cannot touch': [('for _ in range(int(free / (step * 200.0))): d += step', 'pass'), ('if not c[0] <= at < c[1]: c = _stretch(v, at)', 'pass')],
    'candidates found by halving (_where)': [('\nclass _V:', OLD_WHERE + 'class _V:')],
    'only queuing cars near by looked at': [('odd[bisect_left(oddx, vx - reach - 500.0):bisect_right(oddx, vx + reach + 500.0)]', 'odd')],
    'beyond 61 m redrawn every second picture': [('if d2 > HALF * HALF and', 'if False and')],
    'comparisons instead of min/max': [('x = v.v - (BRAKE * 1.6) * step; v.v = x if x > want else want', 'v.v = max(want, v.v - (BRAKE * 1.6) * step)'), ('x = v.v + PULL * step; v.v = x if x < want else want', 'v.v = min(want, v.v + PULL * step)'),
                                       ('if u < t0: u = t0\n    elif u > t1: u = t1\n    return s0 + q * (u - t0)', 'return s0 + q * (min(max(u, t0), t1) - t0)')],
}
TIME_ONLY = """import sys
src = open('bench.py', encoding='utf-8').read().split('# ---- 2. no jumps')[0]
sys.argv = ['bench.py', sys.argv[1], 'fast']
exec(compile(src, 'bench.py', 'exec'), dict(__name__='x', __file__='bench.py'))
"""


def timings(name):
    out = subprocess.run([sys.executable, '-c', TIME_ONLY, name], cwd=HERE, capture_output=True, text=True, check=True).stdout
    found = re.findall(r'([\d.]+) ms a picture on average, ([\d.]+) worst of 95', out)
    assert len(found) == 3, out
    return [(float(a), float(b)) for a, b in found]


def main():
    source = open(os.path.join(HERE, 'traffic_fast.py'), encoding='utf-8').read()
    versions = {'traffic_r1.py (before)': 'traffic_r1.py', 'traffic_fast.py (all changes)': 'traffic_fast.py'}
    made = []
    try:
        for n, (label, swaps) in enumerate(CHANGES.items()):
            text = source
            for old, new in swaps:
                assert text.count(old) == 1, (label, old)
                text = text.replace(old, new)
            name = '_measure_%d.py' % n
            with open(os.path.join(HERE, name), 'w', encoding='utf-8') as f:
                f.write(text)
            made.append(name)
            versions['without: ' + label] = name
        runs = {label: [] for label in versions}
        for _ in range(5):
            for label, name in versions.items():
                runs[label].append(timings(name))
    finally:
        for name in made:
            os.remove(os.path.join(HERE, name))
    print('median of 5 rounds, ms a picture (average / worst of 95 in 100):  Bagshot Road | Twin Bridges | Ringwood')
    for label, r in runs.items():
        cells = ['%.2f / %.2f' % (statistics.median(x[i][0] for x in r), statistics.median(x[i][1] for x in r)) for i in range(3)]
        print('%-52s %s' % (label, ' | '.join(cells)))


if __name__ == '__main__':
    main()
