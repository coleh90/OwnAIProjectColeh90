import sys; sys.argv = [__file__, 'new']; exec(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'dt.py')).read().split("if __name__ == '__main__':")[0])
# the same drive at 25, 60 and 144 pictures a second: does it end in the same place?
for v in (0,):
    for fps in (25, 60, 144):
        g, c = fresh('family'); dt = 1 / fps
        for keys, s in ((('W',), 4.), (('W', 'D'), 1.2), (('W',), 1.), (('A',), 1.), (('S',), 1.), (('W', 'A'), 1.5), (('S',), 4.)):
            for _ in range(int(round(s * fps))): g.step(*keys, dt=dt)
        print('  %3d pictures a second: ends at %.1f, %.1f m, heading %.1f, %.1f mph, gear %d' % (fps, c['x'] / 100, c['y'] / 100, c['yaw'], c['v'] * MPH, c['gear']))
g, c = fresh('hatch'); L = []
for i in range(60 * 20):
    g.step('W'); 
    if not L or L[-1][1] != c['gear']: L.append((round(i / 60, 1), c['gear'], round(c['v'] * MPH), round(c['revs'], 1)))
print('  gears going up (s, gear, mph, revs):', L); L = []
for i in range(60 * 30):
    g.step(*(['S'] if i % 120 < 20 else []))
    if not L or L[-1][1] != c['gear']: L.append((round(i / 60, 1), c['gear'], round(c['v'] * MPH), round(c['revs'], 1)))
print('  and down:', L)
g, c = fresh('hatch'); g.run(3., 'S'); a = c['yaw']; g.run(2., 'S', 'D'); print('  backwards with the wheel to the right: %.1f mph, turns %.1f deg (left turn of the nose = minus)' % (c['v'] * MPH, D.norm(c['yaw'] - a)))
class Hill(W.Flat): pass
g, c = fresh('hatch'); old = D.feel; D.feel = lambda w, x, y, z, up=45., down=170.: x * .12; c['w'] = [D.at(D.axes(0, 0, 0), (0, 0, 0), (c['K']['wheels'][n][0], 0, 0))[0] * .12 for n in ('fl', 'fr', 'rl', 'rr')]; c['ws'] = list(c['w']); c['hz'], c['gp'], c['gr'] = D.plane(c, c['w'])
g.run(3.); print('  on a hill of 12 %%: stands still %.1f cm away after 3 s, pitch %.1f' % (abs(c['x']), c['gp'])); g.run(3., 'W'); print('     pulls away to %.0f mph in 3 s' % (c['v'] * MPH)); D.feel = old
