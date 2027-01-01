"""Walk, run, drive and fly over made-up lawns.   python3 bench.py [grass_r1 | grass_fast]"""
import gc
import importlib.util
import json
import math
import os
import random
import struct
import sys
import tempfile
import time
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import unreal

# name, cell (cm), cells a side, reach (cm), kind.  Made up: the real rings.json is not in the repo.
RINGS = (('A1', 390.625, 24, 4400.0, 'lawn'), ('B1', 781.25, 24, 8800.0, 'lawn'),
         ('C1', 1562.5, 24, 17500.0, 'long'), ('C2', 6250.0, 16, 45000.0, 'lawn'),
         ('F1', 390.625, 16, 2800.0, 'flowers'))
SIZES_M = (3.90625, 7.8125, 15.625, 62.5)
DATA = os.path.join(tempfile.gettempdir(), 'grass_bench_data')
FPS = 60
# name, m/s, height of the eye (cm), seconds
WAYS = (('walk', 1.7, 170, 60), ('run', 6.0, 170, 60), ('drive 30 mph', 13.4, 140, 60), ('fly', 60.0, 3500, 60))


def make_data():
    """four squares of 1 km with patches of grass, long grass and flowers, and some bare ground"""
    os.makedirs(os.path.join(DATA, 'fbx'), exist_ok=True)
    r = random.Random(7)
    squares = {}
    for e in (488, 489):
        for n in (166, 167):
            name = '%d_%d' % (e, n)
            squares[name] = dict(e_km=e, n_km=n, x_ue_cm=(e - 488) * 1e5, y_ue_cm=(167 - n) * 1e5,
                                 over_cm=200, side_cm=100400, lo_cm=5000, hi_cm=8000)
            raw = bytearray()
            for m in SIZES_M:
                side = int(round(1000.0 / m))
                for j in range(side):
                    for i in range(side):
                        f = r.choice((1, 1, 1, 3, 5, 0)) if (i // 4 + j // 4) % 7 else 0
                        raw += struct.pack('<HBB', 1000 + int(200 * math.sin(i * m / 80) + 150 * math.cos(j * m / 110)), r.randint(1, 20), f)
            open(os.path.join(DATA, 'cells_%s.bin' % name), 'wb').write(zlib.compress(bytes(raw), 1))
    json.dump(dict(squares=squares, sizes_m=SIZES_M), open(os.path.join(DATA, 'grass_squares.json'), 'w'))
    json.dump(dict(rings=[dict(name=n, cell_cm=s, cells=c, reach_cm=reach, kind=k) for n, s, c, reach, k in RINGS]),
              open(os.path.join(DATA, 'fbx', 'rings.json'), 'w'))


class World:
    def get_path_name(s): return '/w'


class PC:
    cam = None
    def is_input_key_down(s, k): return False
    def get_editor_property(s, n): return s
    def get_camera_location(s): return s.cam


def load(name):
    """the module `name` afresh, pointed at the made-up data"""
    path = os.path.join(HERE, '..', '..', '9_grass_r1.py') if name == 'grass_r1' else os.path.join(HERE, name + '.py')
    spec = importlib.util.spec_from_file_location(name, path)
    G = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(G)
    G.SRC = DATA
    G._J.clear()
    G.S.clear()
    G.S.update(world=None)
    return G


def game(G, w):
    """actors for every waiting cell"""
    unreal.ACTORS[:] = [unreal.StaticMeshActor('T4 grass %s %d' % (n, i), w) for n, s, c, reach, k in RINGS for i in range(c * c)]
    G.reset()


def path(speed, height, seconds):
    """places of the eye, frame by frame: it curves about over the four squares"""
    x, y, a = 60000.0, 70000.0, 0.3
    for f in range(int(seconds * FPS)):
        a += 0.25 / FPS * math.sin(f / FPS / 7.0) + 0.02 / FPS
        x += speed * 100.0 / FPS * math.cos(a)
        y += speed * 100.0 / FPS * math.sin(a)
        if not 20000 < x < 180000:
            a = math.pi - a
        if not 20000 < y < 180000:
            a = -a
        yield unreal.Vector(x, y, 6300.0 + height)


def run(G, speed, height, seconds):
    """seconds spent in tick per frame, after the grass of the start is laid"""
    w, pc = World(), PC()
    game(G, w)
    total, n = 0.0, 0
    for f, c in enumerate(path(speed, height, seconds + 5)):
        pc.cam = c
        t = time.perf_counter()
        G.tick(w, pc, None, 1.0 / FPS)
        if f >= 5 * FPS:
            total += time.perf_counter() - t
            n += 1
    return total / n


if __name__ == '__main__':
    name = sys.argv[1] if len(sys.argv) > 1 else 'grass_r1'
    make_data()
    gc.disable()
    print(name, '(ms a frame, best of 3)')
    for way, speed, height, seconds in WAYS:
        ms = min(run(load(name), speed, height, seconds) for _ in range(3)) * 1000
        print('  %-14s %.4f' % (way, ms))
    if unreal.WARN:
        print(unreal.WARN[:3])
