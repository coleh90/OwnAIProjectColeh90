"""Trees that stand where none can stand (one on a platform of Bracknell station, four on the ballast) leave the map: their three volumes are made anew without them.   Claude, 26 December 2026"""
import importlib, equal_r1 as q; importlib.reload(q); r3 = q.r3; m = q.m
LABELS = ('T4 trees E486000_N168000', 'T4 trees E486000_N169000', 'T4 trees E488000_N168000')
def which(): m.north(); m.S['tag'] = 'town19'; m.S['again'] = 'b'; m.S['anew_of'] = 'town19'; m.S['anew'] = set(LABELS); m.say('volumes of trees to make anew: %d' % len(LABELS))
def end(): m.S['again'] = ''
def run(): r3.run([which, ('town19', ('drop', 'save', 'trees', 'save')), end])
state = r3.state
