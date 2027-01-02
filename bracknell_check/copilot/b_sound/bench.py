"""Five reproducible 120-second sound scenes. Run: python bench.py [original|fast] [profile]."""
import array
import cProfile
import importlib
import importlib.util
import math
import os
from pathlib import Path
import pstats
import random
import statistics
import sys
import time
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / 'all_scripts/game')]
import unreal

FPS, SECONDS = 60, 120
SCENES = ('road', 'train', 'car', 'bus', 'room')
_PLACES = {}


class World:
    def get_path_name(self): return '/w'


class Pawn:
    def __init__(self): self.at, self.yaw = unreal.Vector(), 0.0
    def get_actor_location(self): unreal.count('actor_location'); return self.at
    def get_control_rotation(self): unreal.count('control_rotation'); return unreal.Rotator(yaw=self.yaw)


class Car:
    def __init__(self, i, x, y, z, v, yaw):
        self.i, self.x, self.y, self.z, self.v = i, x, y, z, v
        self.cy, self.sy, self.d2 = math.cos(yaw), math.sin(yaw), 0.0


def module(which):
    for name in ('sound_r1', 'sound_r2', 'sound_fast', 'ride_r1', 'ride_r2',
                 'drive_r1', 'traffic_r1', 'arrive_r1', 'trains_old_r1'):
        sys.modules.pop(name, None)
    r1 = importlib.import_module('sound_r1')
    r1.S['map'] = array.array('B', bytes((i % 7) * 30 for i in range(200 * 280 * 2)))
    path = ROOT / 'round4/pc_now/sound_r2.py' if which == 'original' else HERE / 'sound_fast.py'
    spec = importlib.util.spec_from_file_location('sound_r2' if which == 'original' else 'sound_fast', path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = m
    spec.loader.exec_module(m)
    m.FILES = str(ROOT / 'bench/sound/sound2')
    return m


def fake(name, **values):
    m = types.ModuleType(name)
    m.__dict__.update(values)
    sys.modules[name] = m
    return m


def places():
    if _PLACES:
        return _PLACES
    s = module('original')
    s._data()
    s._hour(8)
    s._unpack(10 ** 6)
    u = 1200
    buses = [b for b in s.S['bus'] if b['t0'] <= u and u + SECONDS < b['t0'] + b['n']]
    here = [s._at(b, u) for b in buses]
    road = max(here, key=lambda a: sum(math.dist(a[:2], q[:2]) < 8000 for q in here))
    _PLACES['road'] = dict(t=8 * 3600 + u, at=(road[0] + 500, road[1], road[2] + 170))
    bus = max(buses, key=lambda b: math.dist(s._at(b, u)[:2], s._at(b, u + 100)[:2]))
    bp = s._at(bus, u)
    _PLACES['bus'] = dict(t=8 * 3600 + u, at=(bp[0], bp[1], bp[2] + 170), bus=bus)
    for q in s.S['data']['trn']:
        for a, b in q['stops']:
            if 8 * 3600 < a < 9 * 3600 and 5 < b - a < 90 and q['typ'] != '165':
                x, y, z = s._at(q, a + 5, q['W'][1])
                _PLACES['train'] = dict(t=a - 20, at=(x, y + 400, z + 270), stop=(a, b))
                break
        if 'train' in _PLACES: break
    shop = max(s.S['data']['p']['shops'].values(), key=lambda q: q['units'] if q['till'] else 0)
    x0, y0, x1, y1 = shop['box']
    x, y = next((x, y) for k in range(1, 400)
                for x, y in [(x0 + (x1 - x0) * (k * .618 % 1), y0 + (y1 - y0) * (k * .414 % 1))]
                if s._inside(shop['foot'], x, y))
    _PLACES['room'] = dict(t=14 * 3600, at=(x, y, shop['floor'] + 170))
    _PLACES['car'] = dict(t=8 * 3600 + u, at=_PLACES['road']['at'])
    return _PLACES


def run(which, scene, seed=1):
    where = places()[scene]
    random.seed(seed)
    rng = random.Random(99)
    unreal.LOG.clear()
    unreal.WARN.clear()
    unreal.CALLS.clear()
    unreal.NOW[0] = 0.0
    s = module(which)
    clock = [float(where['t'])]
    fake('ride_r2', _clock=lambda w: clock[0])
    ride = dict(bus=object() if scene == 'bus' else None, kind='bus', seat=0, v=8.0, bell=False)
    fake('ride_r1', S=ride, _seats=lambda: [(0, 0, 0, 'front')], OUTSIDE=(0, 0, 0, 'outside'))
    x0, y0, z0 = where['at']
    cars = [Car(i, x0 + rng.uniform(-9000, 9000), y0 + rng.choice((-600, -250, 250, 600)) + rng.uniform(-80, 80),
                z0 - 170, rng.uniform(3, 14), rng.choice((0.0, math.pi)))
            for i in range(0 if scene == 'room' else 40)]
    fake('traffic_r1', S=dict(on=True, shown={c.i: c for c in cars}))
    car = dict(v=12.0, gear=3, revs=2.0, thr=.5, cut=0.0, bang=0.0) if scene == 'car' else None
    fake('drive_r1', S=dict(car=car))
    unreal.TRACE[0] = scene == 'room'
    w, p = World(), Pawn()
    times = []
    for frame in range(SECONDS * FPS):
        dt = 1.0 / FPS
        unreal.NOW[0] = (frame + 1) * dt
        clock[0] = where['t'] + unreal.NOW[0]
        for c in cars:
            c.x += c.cy * c.v * 100 * dt
            c.y += c.sy * c.v * 100 * dt
            if abs(c.x - x0) > 9000: c.x = 2 * x0 - c.x
        if scene == 'bus':
            x, y, z = s._at(where['bus'], clock[0] - 8 * 3600)
            p.at = unreal.Vector(x, y, z + 170)
        else:
            x = x0 + (frame * 1200.0 * dt if car else math.sin(frame / 300.0) * 300.0)
            p.at = unreal.Vector(x, y0 + math.sin(frame / 170.0) * 100.0, z0)
        for c in cars: c.d2 = (c.x - p.at.x) ** 2 + (c.y - p.at.y) ** 2
        p.yaw = 40.0 * math.sin(frame / 250.0)
        if car:
            car.update(v=8.0 + 6.0 * math.sin(frame / 400.0), revs=2.0 + math.sin(frame / 90.0),
                       bang=2.0 if frame % 900 == 450 else 0.0)
        t = time.perf_counter_ns()
        s.tick(w, p, dt, 0.0, scene == 'room', where['t'] / 3600.0, car['v'] if car else None)
        times.append((time.perf_counter_ns() - t) / 1e6)
    if unreal.WARN or s.S['fail']:
        raise RuntimeError('sound fault: %r' % unreal.WARN[:3])
    return times, sum(unreal.CALLS.values()), list(unreal.LOG)


if __name__ == '__main__':
    which = sys.argv[1] if len(sys.argv) > 1 else 'original'
    if which not in ('original', 'fast'): raise SystemExit('choose original or fast')
    places()
    print(which, '120 s at 60 fps: mean / p99 / worst ms, engine calls')
    for scene in SCENES:
        if 'profile' in sys.argv:
            pr = cProfile.Profile()
            pr.enable()
            times, calls, _ = run(which, scene)
            pr.disable()
        else:
            times, calls, _ = run(which, scene)
        print('%-6s %8.4f %8.4f %8.3f %8d' %
              (scene, statistics.mean(times), sorted(times)[int(.99 * len(times)) - 1], max(times), calls), flush=True)
        if 'profile' in sys.argv:
            pstats.Stats(pr).strip_dirs().sort_stats('tottime').print_stats(12)
