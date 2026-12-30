"""The cars and the lights together, as the game runs them (job 30).   python3 test_both.py [traffic_r2.py|traffic_fast.py] [0800 1400 1730] [way]
A player beside the road at three big junctions, three minutes each; the cars come from the script of the cars itself (through the stand-in), the lights from lights_r1.py, and in_step() keeps them on a pretend clock of the buses that
begins a second late.  For every car shown: what does its light show in the picture in which it passes the stop line?
With 'way' he stands on the busiest lane there for the first half minute."""
import math, os, statistics, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE); sys.path[:0] = [HERE, os.path.join(UP, 'odd'), UP]
import numpy as np, unreal as U, lights_r1 as L, play as PL, recording as RC, json, test_lights as TL, check_lights as CL
def main():
    which = next((a for a in sys.argv[1:] if a.endswith('.py')), 'traffic_r2.py'); labels = [a for a in sys.argv[1:] if a.isdigit()] or ['0800', '1400', '1730']; way = 'way' in sys.argv; H = json.load(open(os.path.join(HERE, 'heads.json'), encoding='utf-8')); lines = json.load(open(os.path.join(HERE, 'lines.json'))); wrong = 0
    TL.say = lambda *a: None; lamps, _ = TL.editor(L, CL.Shown(os.path.join(HERE, 'lights_0800.bin')).head); U.CHECK = False; net = os.path.join(UP, 'now', 'traffic_net.bin'); N = RC.Net(net); mid = np.array([N.pts[(N.start[l] + N.start[l + 1]) // 2, :2] for l in range(len(N.start) - 1)])
    print('%s and lights_r1.py together%s; what the light shows when a car passes the line' % (which, ', the player on the road for the first 30 s' if way else ''))
    for lab in labels:
        rec = os.path.join(HERE, 'traffic_%s.bin' % lab); T, _ = PL.cars(which, rec, net, True); D = L.load(lab); hour = int(lab[:2]) + int(lab[2:]) / 60.0; h, A = RC.read(os.path.join(HERE, 'lights_%s.bin' % lab)); K = np.bincount(RC.read(rec)[1]['pl'], minlength=len(mid)); first = {}
        for i, g in enumerate(D['of']): first.setdefault(h['groups'][g]['id'], i)
        for site in ('twin_bridges', 'sports_centre', 'met_office'):
            X = np.array([q['at'][:2] for q in H if q['site'] == site]).mean(0); at = PL.stand(N, *X); busy = mid[int(np.argmax(np.where(np.hypot(*(mid - X).T) < 15000.0, K, -1)))]; w = PL.world(T); U.ACTORS.append(lamps); p = U.Actor('player'); p.loc = U.Vector(*map(float, at), 7000.0); bus = [D['start'] - 1.0 + 600.0]; near = [(first[g['id']], *q[1:]) for g in lines for q in g['at'] if g['id'] in first and math.hypot(q[1] - at[0], q[2] - at[1]) < 25000.0]
            T.tick(w, p, 1 / 60, hour, 0.0); T.S['t'] = 600.0; T._clear(); last = {}; n = {0: [0] * 5, 1: [0] * 5}; ms = []; ms2 = []
            for k in range(180 * 60):
                q = busy if way and k < 1800 else at; p.loc = U.Vector(*map(float, q), 7000.0); bus[0] += 1 / 60; a = time.perf_counter(); T.tick(w, p, 1 / 60, hour, 0.0); b = time.perf_counter(); off = L.in_step(w, T, lambda w_: bus[0], 1 / 60); L.tick(w, p, T.S['t'], lab); c = time.perf_counter(); ms.append((b - a) * 1000); ms2.append((c - b) * 1000); now = {}
                for v in T.S['shown'].values():
                    t = v.slot[0].c.inst[v.slot[1]]
                    if t is not None and t.translation.z > -1e5: now[v.i] = (t.translation.x + v.cy * v.K['_hl'], t.translation.y + v.sy * v.K['_hl'], v.cy, v.sy, v.lag)
                for i, (qx, qy, cy, sy, lag) in now.items() if k > 60 else ():
                    if i not in last or abs(qx - last[i][0]) + abs(qy - last[i][1]) > 400.0: continue
                    for hd, lx, ly, c_, s_ in near:
                        if (qx - lx) * c_ + (qy - ly) * s_ >= PL.OVER > (last[i][0] - lx) * c_ + (last[i][1] - ly) * s_ and abs((qy - ly) * c_ - (qx - lx) * s_) < 160.0 and cy * c_ + sy * s_ > .7: n[lag > .3][L.state(lab, hd, T.S['t'])] += 1
                last = now
            must = abs(off) < .05 and not T.S['fail'] and not L.S['fail']; wrong += sum(q[1] + q[2] for q in n.values()) + (not must)
            print('   %s %-14s %4d cars passed a line in time: %d at green, %d at amber, %d at red%s; cars %.2f ms and lights %.3f ms a picture%s' % (lab, site, sum(n[0]), n[0][3], n[0][4], n[0][1] + n[0][2], '; %d late: %d, %d, %d' % (sum(n[1]), n[1][3], n[1][4], n[1][1] + n[1][2]) if any(n[1]) else '', statistics.mean(ms), statistics.mean(ms2), '' if must else '; %.2f s apart, faults %d and %d' % (off, T.S['fail'], L.S['fail'])), flush=True)
    if os.path.exists(os.path.join(HERE, 'lights_men.json')): os.remove(os.path.join(HERE, 'lights_men.json'))
    print('all right' if not wrong else '%d wrong' % wrong); return wrong
if __name__ == '__main__': sys.exit(bool(main()))
