"""equal_r1 for Crowthorne (set town_c...): its homes, ground pieces and walking meshes, one portion (see there), then walls one cannot walk through.   Claude, 26 December 2026"""
import importlib, equal_r1 as q; importlib.reload(q); r3 = q.r3
def job(): q.pieces(('crow',))
def walls(): q.solid()
def run(): r3.run([job, walls])
def state(): r3.state(); print('LEFT %d' % q.S['left'])
