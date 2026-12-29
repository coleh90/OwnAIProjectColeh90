"""The sums for the traffic lights between dump() and lay(), on the PC, in plain Python with numpy (no Unreal): the flat pieces and the four middle islands were built on the ground of 26 December; here they move onto the ground that w9_signals.dump() has just read out of the map (w9_settle.py).   Called by signals_stage.py.   Claude, 27 December 2026, for Project Bracknell
signals.json + signals_base_road.npy, signals_base_pave.npy + near_a_signals.json -> signals_now.json"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); HERE in sys.path or sys.path.insert(0, HERE)
import w9_settle as st
ROAD = ('g_road', 'g_service', 'g_parking'); PAVE = ('st_tact', 'drop_'); f_ = lambda n: os.path.join(HERE, n)
def settle():
    J = json.load(open(f_('signals.json'))); D = st.read(f_('near_a_signals.json')); road, isl = [np.zeros((0, 3, 3))], [np.zeros((0, 3, 3))]
    for l, v in D.items():
        if not isinstance(v, dict) or not len(v.get('tris', ())): continue
        T = v['tris'] if isinstance(v['tris'], st.Tris) else st.Tris(v['tris'])
        if l.startswith('T4_Islands_'): isl.append(T.p)
        elif 'SM_Streets' in l: road.append(T.p[T.wear(lambda n: n.startswith(ROAD))])
    road = np.concatenate(road); vis = np.concatenate([st.faces({l: v for l, v in D.items() if 'SM_Streets' in l})[0]] + isl); none = np.zeros((0, 3, 3)); say = []; new = {}
    for name, mine, ground in (('road', lambda s: not s.startswith(PAVE), road), ('pave', lambda s: s.startswith(PAVE), vis)):
        P = {'%s %s' % (q, s): t for q, d in J['ground'].items() for s, t in d.items() if mine(s)}; n, rep = st.settle(P, np.load(f_('signals_base_%s.npy' % name)), (ground, none), {k: 'follow' for k in P}); new.update(n); say.append(name + ': ' + st.words(rep))
    G = {q: {s: new['%s %s' % (q, s)] for s in d} for q, d in J['ground'].items()}; p = f_('signals_now.json'); json.dump(dict(stamp=J['stamp'], ground=G), open(p + '.t', 'w'), separators=(',', ':')); os.replace(p + '.t', p); return ' | '.join(say)
def drops():
    """the old ground (and the walking mesh) inside the zones of the dropped kerbs, cut exactly at their outlines (int_rows' carve): near_a_signals_drop.json -> signals_drop_cut.json"""
    import w9_r27_pc as pc; J = json.load(open(f_('signals.json')))['drop']; A, n = ({}, (0, 0)) if not J else pc.carve(st.read(f_('near_a_signals_drop.json')), [z['ring'] for z in J], [t for z in J for t in z['tri']], pc.ground); p = f_('signals_drop_cut.json'); json.dump(A, open(p + '.t', 'w'), separators=(',', ':')); os.replace(p + '.t', p); return 'dropped kerbs: %d zones, faces out %s, cut in two %d' % (len(J), {k[-24:]: len(v['gone']) for k, v in A.items()}, n[1])
