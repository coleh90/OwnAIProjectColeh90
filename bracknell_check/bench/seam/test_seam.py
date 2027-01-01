"""python3 test_seam.py : made-up pieces, the job's demands checked one by one"""
import math, random, time
from seam import bend

W = 1500.0


def piece(name, h, lift, kerb=None):
    """a piece 20 m x 30 m; its neighbour lies lift(y) higher.  kerb = y of a step that runs into the border"""
    xs, ys = range(0, 2001, 25), range(0, 3001, 25)
    V = [(float(x), float(y), h(x, y)) for x in xs for y in ys if y != kerb]
    if kerb is not None:
        for x in xs:
            V += [(float(x), float(kerb), h(x, kerb - 1)), (float(x), float(kerb), h(x, kerb + 1))]
    E = [(y, z + lift(y)) for x, y, z in V if x == 0.0]
    return name, V, E


def check(name, V, E):
    Z = bend(V, E, W)
    move = [b - v[2] for b, v in zip(Z, V)]
    want = {}
    for y, z in E:
        want.setdefault(y, []).append(z)
    border = max(min(abs(Z[i] - q) for q in want[v[1]]) for i, v in enumerate(V) if v[0] == 0.0)
    far = max((abs(m) for m, v in zip(move, V) if v[0] >= W), default=0.0)
    cells = {}
    for i, v in enumerate(V):
        cells.setdefault((int(v[0] // 30), int(v[1] // 30)), []).append(i)
    stacked = close = 0.0
    for (a, b), L in cells.items():
        M = [j for p in (-1, 0, 1) for q in (-1, 0, 1) for j in cells.get((a + p, b + q), ())]
        for i in L:
            for j in M:
                if j != i and math.dist(V[i], V[j]) < 30.0:
                    diff = abs(move[i] - move[j])
                    close = max(close, diff)
                    if V[i][:2] == V[j][:2]:
                        stacked = max(stacked, diff)
    print('%-15s %5d vertices | border off %.2g cm | moved beyond width %.2g | above one another differ %.3f cm | any two < 30 cm differ %.3f cm | largest move %.1f'
          % (name, len(V), border, far, stacked, close, max(map(abs, move))))
    assert border < 1e-9 and far == 0.0 and stacked <= 0.1


random.seed(1)
check(*piece('flat, 18 cm', lambda x, y: 100.0, lambda y: 18.0))
check(*piece('flat, 3 cm', lambda x, y: 100.0, lambda y: 3.0))
check(*piece('sloping', lambda x, y: 0.05 * x + 0.03 * y, lambda y: 3.0 + 15.0 * y / 3000))
check(*piece('with a kerb', lambda x, y: 112.0 if y > 1500 else 100.0, lambda y: 10.0, kerb=1500))
check(*piece('road and verge', lambda x, y: (12.0 if y > 2000 else 0.0) - 0.025 * abs(y - 1000), lambda y: 9.0 + 6.0 * math.sin(y / 700.0), kerb=2000))

E = [(0.0, 18.0), (100.0, 18.0)]
Z = bend([(0, 0, 0), (1, 0, 0), (W - 1, 0, 0), (W, 0, 0)], E, W)
print('slope of the shift: at the start %.6f, at the end %.6f cm per cm (half way, the steepest: %.4f)' % (abs(Z[1] - Z[0]), abs(Z[3] - Z[2]), 1.5 * 18 / W))

Z = bend([(0, 0, 0), (0, 100, 0), (900, 1400, 0), (10, 1700, 0)], E, W)          # past the end of the border
assert Z[2] == 0.0 and Z[3] == 0.0

big = [(0.0, y * 10.0, 0.0) for y in range(500)] + [(random.uniform(1, 2000), random.uniform(0, 4990), random.uniform(0, 50)) for _ in range(199500)]
E = [(y * 10.0, 10.0) for y in range(500)]
t = time.perf_counter()
bend(big, E, W)
t = time.perf_counter() - t
print('big one: %d vertices in %.2f s (goal under 2)' % (len(big), t))
assert t < 2.0
