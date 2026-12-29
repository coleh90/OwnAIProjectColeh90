"""grass_r1 and grass_fast side by side: no cell within 40 m may be missing at any moment.   python3 compare.py"""
import random
import sys

import bench as B
import unreal

NEAR = 4000.0


def near(G, c):
    """(ring, cell) of everything shown within 40 m of the eye"""
    out = set()
    for r in G.S['rings']:
        s = r['S']
        for k, shown in enumerate(r['shown']):
            if shown:
                i, j = r['at'][k]
                dx = max(i * s - c.x, 0.0, c.x - (i + 1) * s)
                dy = max(j * s - c.y, 0.0, c.y - (j + 1) * s)
                if dx * dx + dy * dy <= NEAR * NEAR:
                    out.add((r['name'], i, j, r['acts'][k].at[2]))
    return out


def everything(G):
    return {(r['name'], k, r['at'][k]) for r in G.S['rings'] for k, shown in enumerate(r['shown']) if shown}


def side_by_side(places, rng=None, every=1):
    A, F = B.load('grass_r1'), B.load('grass_fast')
    worlds = []
    for G in (A, F):
        w = B.World()
        B.game(G, w)
        worlds.append((G, w, list(unreal.ACTORS), B.PC()))
    frames = missing = different = 0
    for f, c in enumerate(places):
        press = bool(rng) and rng.random() < 0.002          # grass off and on again
        for G, w, actors, pc in worlds:
            unreal.ACTORS[:] = actors
            pc.cam = c
            G.tick(w, pc, None, 1.0 / B.FPS, press)
        frames += 1
        if f % every == 0:
            missing += len(near(A, c) - near(F, c))
            different += everything(A) != everything(F)
    return frames, missing, different


def jumping(rng, n):
    """walking and flying with jumps to other places and changes of height"""
    x, y, z, vx, vy = 60000.0, 60000.0, 6470.0, 2.0, 1.0
    for f in range(n):
        if rng.random() < 0.004:
            x, y = rng.uniform(20000, 180000), rng.uniform(20000, 180000)
        if rng.random() < 0.01:
            vx, vy = rng.uniform(-250, 250), rng.uniform(-250, 250)
            z = rng.choice((6470.0, 6440.0, 9000.0, 30000.0))
        x += vx
        y += vy
        yield unreal.Vector(x, y, z)


if __name__ == '__main__':
    B.make_data()
    bad = 0
    tests = [(name, lambda s=s, h=h, t=t: B.path(s, h, t), None) for name, s, h, t in B.WAYS]
    tests += [('jumps %d' % k, lambda k=k: jumping(random.Random(k), 3000), random.Random(100 + k)) for k in range(4)]
    for name, places, rng in tests:
        frames, missing, different = side_by_side(places(), rng)
        print('%-14s %5d frames: %d near cells missing, %d frames where anything differs' % (name, frames, missing, different))
        bad += missing
    sys.exit(1 if bad else 0)
