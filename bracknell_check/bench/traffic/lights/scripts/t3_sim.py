"""t3: simulate one time of day: 20 min run-in + 20 min kept, half-second steps. Buses (if their tracks are there) are moved by the timetable as obstacles.
Out: work/sim/<label>.npz (every vehicle's lane and place, each half second), work/sim/<label>_ed.xml (flows and speeds per edge), work/sim/<label>.log
Run: python -I scripts/t3_sim.py 0800"""
import sys, os, pickle, time, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import tcommon as T, numpy as np
import libsumo as S
WARM, REC, DT = 1200, 1200, 0.5
EXTRA = os.environ.get('SUMO_EXTRA', '').split()
BUS = T.ROOT + '/work/bus_tracks.pkl'     # made by t3b_buses.py from buses_north/out/tracks_for_traffic.pkl
def main(label):
    D = T.WORK + '/dem/' + label + '/'; O = T.WORK + '/sim/'; os.makedirs(O, exist_ok=True)
    add = O + label + '_add.xml'
    open(add, 'w').write('<additional>\n<edgeData id="ed" begin="%d" end="%d" file="%s" excludeEmpty="true"/>\n</additional>\n' % (WARM, WARM + REC, O + label + '_ed.xml'))
    S.start([T.BIN + '/sumo', '-n', T.WORK + '/net/town.net.xml', '-r', D + 'fit.rou.xml,' + D + 'local.rou.xml', '-a', T.WORK + '/vtypes.add.xml,' + add, '--step-length', str(DT), '-b', '0', '-e', str(WARM + REC),
             '--time-to-teleport', '180', '--time-to-teleport.remove', 'true', '--no-step-log', 'true', '--ignore-route-errors', 'true', '--max-depart-delay', '90', '--seed', str(int(label)), ] + (['--collision.action', 'none', '--collision.mingap-factor', '0'] if os.environ.get('COLLISION', 'none') == 'none' else ['--collision.action', os.environ['COLLISION']]) + [
             ] + EXTRA + ['--default.speeddev', '0.08', '--extrapolate-departpos', 'true', '--log', O + label + '.log', '--statistic-output', O + label + '_stat.xml', '--duration-log.statistics', 'true'])
    t0 = int(label[:2]) * 3600 + int(label[2:]) * 60 - WARM        # clock second of simulation second 0
    buses = pickle.load(open(BUS, 'rb')) if os.path.exists(BUS) and os.environ.get('NO_BUSES') != '1' else []; buses = [b for b in buses if b['id'] not in os.environ.get('SKIP_BUS', '').split(',') and b['t'][-1] >= t0 and b['t'][0] <= t0 + WARM + REC]
    live = {}; away = {}
    lanes = {}; LN = []
    def lid(name):
        k = lanes.get(name)
        if k is None: k = lanes[name] = len(LN); LN.append(name)
        return k
    vid = {}; VN = []; vtype = []
    import array; rec_v = array.array('i'); rec_l = array.array('i'); rec_p = array.array('f'); rec_n = []; nb = 0; tw = time.time(); gone = []
    nstep = int((WARM + REC) / DT)
    dbg = open(O + label + '_dbg.txt', 'w') if os.environ.get('DBG') else None          # which bus was handled last (libsumo can end with a segmentation fault: 14:00)
    say = (lambda *a: (dbg.write(' '.join(str(x) for x in a) + '\n'), dbg.flush())) if dbg else (lambda *a: None)
    for st in range(nstep + 1):
        t = st * DT; clock = t0 + t; say('t', t)
        # buses by the timetable
        for b in buses:
            if b['t'][0] <= clock <= b['t'][-1]:
                k = int(np.searchsorted(b['t'], clock)); k = min(max(k, 1), len(b['t']) - 1); a = (clock - b['t'][k - 1]) / max(1e-6, b['t'][k] - b['t'][k - 1])
                x = b['x'][k - 1] + a * (b['x'][k] - b['x'][k - 1]); y = b['y'][k - 1] + a * (b['y'][k] - b['y'][k - 1]); ang = b['ang'][k - 1 if a < 0.5 else k]
                if not T.bl.drawn1(x, y): 
                    if b['id'] in live and b['id'] not in away: say('out', b['id']); away[b['id']] = len(away)
                    continue
                if b['id'] not in live:
                    try:
                        e = S.simulation.convertRoad(x, y, False, 'bus')[0]
                        if e.startswith(':'): continue
                        say('add', b['id'], e, round(x), round(y)); S.route.add('r' + b['id'] + str(st), [e]); S.vehicle.add(b['id'], 'r' + b['id'] + str(st), typeID='bus', depart='now'); S.vehicle.setLength(b['id'], b['len']); S.vehicle.setWidth(b['id'], b['wid']); S.vehicle.setSpeedMode(b['id'], 0); S.vehicle.setLaneChangeMode(b['id'], 0); live[b['id']] = 1; nb += 1
                    except Exception as ex: continue
                say('move', b['id'], round(x, 1), round(y, 1), round(float(ang)))
                away.pop(b['id'], None)
                try: S.vehicle.moveToXY(b['id'], '', -1, x, y, float(ang), 2)
                except Exception as ex: pass
            elif b['id'] in live and b['id'] not in away:          # its stay is over: it is held far off the roads until the end (taken out of the simulation, one of them crashed libsumo at 14:00)
                say('end', b['id']); away[b['id']] = len(away)
        for v, k in away.items():
            try: S.vehicle.moveToXY(v, '', -1, -30000.0 - 60.0 * k, -30000.0, 0.0, 2)
            except Exception: pass
        say('step'); S.simulationStep()
        if t < WARM: continue
        ids = S.vehicle.getIDList(); n = 0
        for v in ids:
            if v in live: continue
            k = vid.get(v)
            if k is None: k = vid[v] = len(VN); VN.append(v); vtype.append(S.vehicle.getTypeID(v))
            rec_v.append(k); rec_l.append(lid(S.vehicle.getLaneID(v))); rec_p.append(S.vehicle.getLanePosition(v)); n += 1
        rec_n.append(n)
    S.close()
    np.savez_compressed(O + label + '.npz', v=np.array(rec_v, np.int32), l=np.array(rec_l, np.int32), p=np.array(rec_p, np.float32), n=np.array(rec_n, np.int32), lanes=np.array(LN), veh=np.array(VN), vtype=np.array(vtype), t0=t0 + WARM, dt=DT)
    print(label, 'vehicles seen', len(VN), 'at once max', max(rec_n), 'mean', int(np.mean(rec_n)), 'buses put in', nb, 'seconds', int(time.time() - tw))
    print(open(O + label + '.log').read()[-900:])
if __name__ == '__main__': main(sys.argv[1])
