"""P: the bus stop at the Crown Wood shops, with the 172 to Bracknell Bus Station just coming: the way into town that the owner knows.     Claude, 26 December 2026, for Project Bracknell.
The bus is the real one of the recorded Monday (172, bus 686): it stands at the stop from 11:27:38 to 11:28:00 and is at the bus station at 11:35:42.
walk_r7 calls press() for the key P and tick() in every picture.  Buses, trains and cars are only put to that time when the picture is there (after a jump it stays black for a while).
The cars have a file of their own for this ride (traffic_1127.bin): those that would stand in a bus's way at that time are left out."""
import os, unreal
SPOT = ('Crown Wood shops, the bus stop', 8890.0, 83380.0, 8852.0, 106.0, 1.0)          # on the pavement between the shelter and the pole, a step back from the kerb, looking back along the road (27 Dec: the old spot is inside the new shelter)
START = 11.0 + (27.0 + 8.0 / 60.0) / 60.0          # 11:27:08, the first second of traffic_1127.bin
CAR_FILE = '1127'
S = globals().get('S') or dict(wait=False, t=0.0, hour=None)
def _say(w, s, secs, name): unreal.SystemLibrary.print_string(w, s, True, False, unreal.LinearColor(1.0, .95, .75, 1.0), secs, name)
def press(): S.update(wait=True, t=0.0)
def reset(): S.update(wait=False, t=0.0, hour=None)
def hour(): return S['hour']          # the time the cars keep while this ride goes on; None: the time of the T key
def tick(w, dt, busy, clock, traffic=None):
    """once the picture is there: buses, trains and cars start together at 11:27:08"""
    if not S['wait']: return
    S['t'] += dt
    if S['t'] < .7 or (busy and S['t'] < 45.0): return
    S['wait'] = False; n = clock(w, START)
    if traffic is not None and os.path.isfile(os.path.join(traffic.DATA, 'traffic_%s.bin' % CAR_FILE)):
        if CAR_FILE not in traffic.TIMES: traffic.TIMES = tuple(traffic.TIMES) + (CAR_FILE,)
        traffic.S['label'] = None; S['hour'] = START          # read afresh: its first second is this one
    _say(w, 'The 172 to Bracknell Bus Station is half a minute away.  Press B when it stands here to get on' if n else 'the buses do not follow the clock just now', 20.0, 'walkcw')
