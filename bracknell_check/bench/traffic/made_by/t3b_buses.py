"""t3b: the timetable buses for the simulation: buses_north/out/tracks_for_traffic.pkl -> work/bus_tracks.pkl
(one entry per stay in view: t seconds after midnight, x, y of the middle of the front BUMPER, SUMO angle, length, width). Run: python -I scripts/t3b_buses.py"""
import sys, os, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import tcommon as T, numpy as np
d = pickle.load(open(T.ROOT + '/../buses_north/out/tracks_for_traffic.pkl', 'rb')); out = []
for b in d['buses']:
    for k, s in enumerate(b['segments']):
        f = np.asarray(s['front'], float); r = np.asarray(s['rear'], float); u = f - r; n = np.hypot(u[:, 0], u[:, 1]); n[n == 0] = 1; u = u / n[:, None]; p = f + u * b['front_overhang']
        out.append(dict(id='bus%s_%d' % (b['vehicle'], k), t=np.asarray(s['t'], float), x=p[:, 0], y=p[:, 1], ang=(90.0 - np.degrees(np.arctan2(u[:, 1], u[:, 0]))) % 360.0, len=float(b['length']), wid=float(b['width']), kind=b['kind']))
pickle.dump(out, open(T.WORK + '/bus_tracks.pkl', 'wb')); print('bus stays in view', len(out), 'buses', len(d['buses']))
