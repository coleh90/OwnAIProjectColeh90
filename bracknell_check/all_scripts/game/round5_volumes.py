"""Round five, the volumes (windows, doors, fences, plants, cars, trees) and the buses of the whole town: homes and ground are parked meanwhile.   Claude, 25 December 2026"""
import importlib, re, equal_r1 as q, round5; importlib.reload(q); importlib.reload(round5); r3 = q.r3; m = q.m
def side(i):
    def f():
        tag, U = q.volumes()[i]; m.S['tag'] = tag; there = m.names(); done = {l for l in U if l in there and m.EAL.does_asset_exist(m.HOME + '/Kit/G_' + re.sub(r'[^A-Za-z0-9_]', '_', l) + '_' + tag)}; U -= done; m.say('made in an earlier session: %d' % len(done))
        m.S['tag'] = tag; m.S['anew_of'] = tag; m.S['anew'] = U; m.say('volumes to make anew for %s: %d' % (tag, len(U)))
    f.__name__ = 'volumes_' + ('south', 'north')[i]; return f
def run(): r3.run([side(0), (q.SETS['south'], ('drop', 'save', 'trees', 'kit', 'buses', 'save')), side(1), (q.SETS['north'], ('drop', 'save', 'trees', 'kit', 'save')), round5.buses])
state = r3.state
