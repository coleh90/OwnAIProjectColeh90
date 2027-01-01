"""Bends one piece of ground so that it meets its neighbour along x = 0.  Python 3.11, standard library only.

bend(verts, edge, width) gives the new heights, in the order of verts.  All in cm.
The shift depends on the place in plan only, so points above one another (kerb, step) keep their height apart.
"""
from bisect import bisect_left, bisect_right

ON = 0.5          # a vertex this near x = 0 lies on the border


def _targets(ys, zs, y, old):
    """{old height: wanted height} for the border heights at y.  Where the edge has a step there (two heights at
    one y) they are matched in order, lowest to lowest, however far the step has to move"""
    old = sorted(set(old))
    i, j = bisect_left(ys, y - ON), bisect_right(ys, y + ON)
    if j > i:
        near = min(abs(ys[k] - y) for k in range(i, j))
        new = sorted({zs[k] for k in range(i, j) if abs(ys[k] - y) <= near + 1e-6})
        if len(new) == len(old):
            return dict(zip(old, new))
        off = sum(new) / len(new) - sum(old) / len(old)
        return {z: min(new, key=lambda q: abs(q - z - off)) for z in old}
    q = _between(ys, zs, y, i)
    return {z: q for z in old}


def _between(ys, zs, y, i):
    if i == 0:
        return zs[0]
    if i == len(ys):
        return zs[-1]
    t = (y - ys[i - 1]) / (ys[i] - ys[i - 1])
    return zs[i - 1] + t * (zs[i] - zs[i - 1])


def bend(verts, edge, width=1500.0):
    if not edge or width <= 0:
        raise ValueError('bend: an edge and a width above 0 are needed')
    E = sorted(edge)
    ys, zs = [p[0] for p in E], [p[1] for p in E]
    at = {}          # y on the border -> old heights there
    for x, y, z in verts:
        if -ON <= x <= ON:
            at.setdefault(y, []).append(z)
    if not at:
        raise ValueError('bend: no vertex on the border x = 0, so its old height is unknown')
    want = {y: _targets(ys, zs, y, old) for y, old in at.items()}
    by = sorted(at)
    bd = [sum(q - z for z, q in want[y].items()) / len(want[y]) for y in by]
    lo, hi, n = ys[0], ys[-1], len(by)
    out = []
    add = out.append
    for x, y, z in verts:
        if -ON <= x <= ON:
            add(want[y][z])
            continue
        past = lo - y if y < lo else (y - hi if y > hi else 0.0)          # beyond an end of the border
        d = (x * x + past * past) ** 0.5
        if d >= width:
            add(z)
            continue
        i = bisect_left(by, y)
        if i == 0:
            s = bd[0]
        elif i == n:
            s = bd[-1]
        else:
            s = bd[i - 1] + (y - by[i - 1]) / (by[i] - by[i - 1]) * (bd[i] - bd[i - 1])
        t = d / width
        add(z + s * (1.0 - t * t * (3.0 - 2.0 * t)))
    return out
