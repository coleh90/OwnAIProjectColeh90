"""An older train for Unreal, in the very form of ../ride_inside (its importer takes it unchanged): out/ride_inside/<set>/fbx/*.fbx + parts.json.     ./run.sh export_old.py train=458      then once: ./run.sh export_old.py mats=1  -> out/ride_inside/common/materials.json (the present table plus ours) + our new pictures
Paint lies in the corners of the mesh (slots to_paint, to_matt), road dirt mixed in; names of the meshes: SM_Train458_..., SM_Train165B_...; the inside for him who rides: SM_In_train458, SM_In_train165b"""
import sys, os, json, importlib, shutil, numpy as np
import r_core as R, mats_old as MO
K = dict(a.split('=') for a in sys.argv[1:]); W = '/home/claude/bracknell/next/trains_old/'; OLD = '/home/claude/bracknell/next/ride_inside/'; OUT = W + 'out/ride_inside/'
SETS = {'458': ('train458', 'SM_Train458_', 'white2008'), '165': ('train165b', 'SM_Train165B_', 'blue2008')}
PLAIN = 'tr_rubber tr_dark tr_joint tr_joint2 tr_yellow tr_white tr_slot tr_sole tr_under tr_boxdark tr_boxpale tr_beam tr_wheel tr_bellow tr_skirt tr_cabwall tr_desk tr_seat tr_frame tr_black tr_lining2 tr_exhaust'.split(); SHINE = 'tr_gloss tr_house tr_amber tr_ring tr_lamp_off tr_lamp_roff'.split(); METAL = 'tr_seal tr_metal tr_tread tr_disc'.split(); MATT = ('tz_roof', 'tz_end', 'tz_module', 'tz_foot'); KEEP = ('ri_signs', 'ri_light', 'ri_glass', 'tr_led', 'tr_led5', 'ro_line')
PICS = dict(ro_red='T_RO_red', ro_blue='T_RO_blue', ro_floor='T_RO_floor', ro_floor2='T_RO_floorgrey'); SIZE = dict(ro_red=.24, ro_blue=.24, ro_floor=.60, ro_floor2=.60)
def slot(m, inside):
    b = m.split(':')[0]
    if b.startswith('tz_'): return 'to_matt' if b in MATT else 'to_paint'
    if b in KEEP: return b
    if b.startswith('tr_'): return 'tr_plain' if b in PLAIN else 'tr_shine' if b in SHINE else 'tr_metals' if b in METAL else b
    return b if inside and (b in PICS or b in ('ri_metalgrey', 'ri_alu', 'ro_pole', 'ro_pole2', 'ri_gloss')) else 'rl_plain'          # everything plain inside goes into one slot
def main(TR):
    import bpy, r_fbx as F, importlib.util; s = importlib.util.spec_from_file_location('pics701', OLD + 'scripts/pics701.py'); PI = importlib.util.module_from_spec(s); s.loader.exec_module(PI); TT = importlib.import_module('t' + TR); name, pre, sch = SETS[TR]; T = MO.table(sch); O = OUT + name + '/'; os.makedirs(O + 'fbx', exist_ok=True); P = {}
    def uv0(M, U):
        U = U.copy()
        for m in np.unique(M):
            k = M == m; b = m.split(':')[0]
            if b == 'ri_signs': U[k] = PI.cell_uv(m.split(':')[1], U[k])
            elif b in ('tr_led', 'tr_led5', 'ro_line'): pass
            else: U[k] = F.near_zero(U[k] / SIZE.get(b, 1.))
        return U
    def colours(M, V):
        c = {m: np.array((T.get(m) or T.get(m.split(':')[0]) or dict(col=(1., 1., 1.)))['col'], float) for m in np.unique(M)}; C = np.repeat(np.array([c[m] for m in M])[:, None], 3, 1); z = V[..., 2]; d = .50 * np.clip((1.50 - z) / .75, 0, 1) ** 1.5 + .20 * np.clip((z - 3.40) / .3, 0, 1); k = np.char.startswith(M, 'tz_') & ~np.isin(M, ['tz_front', 'tz_lampb', 'tz_cap']); w = np.where(k[:, None], d, 0.)[..., None]; return C * (1 - w) + w * np.array([.150, .128, .100])
    def put(n, V, N, U, L, M, nanite, what, lods=()):
        M = np.asarray(M, dtype=str); L = L.copy(); S = np.array([slot(m, what == 'inside') for m in M]); q = F.write(O + 'fbx/%s.fbx' % n, n, V, N, uv0(M, U), np.clip(L, 0, 4), S, colours(M, V) if what != 'glass' else None); q.update(file='fbx/%s.fbx' % n, nanite=bool(nanite), lods=list(lods), what=what, paint=sch); P[n] = q; print('%-26s %7d triangles %5.1f MB  %d slots %s' % (n, q['triangles'], q['MB'], len(q['slots']), q['slots']), flush=True)
    bpy.ops.wm.read_factory_settings(use_empty=True); g = lambda q: (q['gV'], q['gN'], q['gUV'], np.zeros(q['gV'].shape[:2] + (2,)) + [0., 1.], q['gM']); IN_ = importlib.import_module('insides'); pc = lambda n: (lambda q: IN_.tops(q, TR) if n in ('in', 'M', 'DM') else q)(dict(np.load(W + 'work/%s_%s.npz' % (TR, n))))
    ONLY = K['parts'].split(',') if 'parts' in K else None          # parts=DM or parts=in: only these meshes are written anew, the list of parts keeps the rest
    if ONLY: P.update(json.load(open(O + 'parts.json')))
    if (not ONLY or 'in' in ONLY) and os.path.exists(W + 'work/%s_in.npz' % TR): z = pc('in'); put('SM_In_' + name, z['V'], z['N'], z['UV'], z['L'], z['M'], True, 'inside'); put('SM_In_%s_glass' % name, *g(z), False, 'glass')
    for n, f in (('M', 'M'), ('DM', 'DM'), ('DoorsA', 'DoorsA'), ('DoorsB', 'DoorsB'), ('Wheelset', 'wheelset'), ('Gangway', 'gangway')):
        if ONLY and n not in ONLY: continue
        if not os.path.exists(W + 'work/%s_%s.npz' % (TR, f)): print('not there yet:', f); continue
        q = pc(f); a = [q[k] for k in ('V', 'N', 'UV', 'L', 'M')]
        if 'gV' in q: a = [np.concatenate([x, y]) for x, y in zip(a, g(q))]
        put(pre + n, *a, 'gV' not in q, 'outside', lods=((.40, .30), (.14, .09), (.045, .025)) if n in ('M', 'DM') else ((.25, .35), (.08, .10)) if 'gV' in q else ())
    for n, c in (('LampsW', 'w'), ('LampsR', 'r')) if not ONLY else (): V, U, M, G = TT.lamps(c).arrays(); put(pre + n, V, R.normals(V, G, 40.), U, np.zeros(V.shape[:2] + (2,)) + [0., 1.], M, False, 'outside')
    json.dump(P, open(O + 'parts.json', 'w'), indent=1); print('all: %.1f MB' % sum(q['MB'] for q in P.values())); import resource; print('most memory %d MB' % (resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024))
def mats():
    """the present table, untouched, plus our new entries"""
    J = json.load(open(OLD + 'out/ride_inside/common/materials.json')); O = OUT + 'common/'; os.makedirs(O + 'textures', exist_ok=True); f3 = lambda c: [round(float(v), 5) for v in c]; n0 = len(J['materials']); A = J['materials']
    for n, q in MO.INSIDE.items():
        if not n.startswith('ro_'): continue
        A[n] = dict(kind='plain', colour=f3(q['col']), rough=q.get('rough', .6), metal=q.get('metal', 0.), inside=1.)
        if n in PICS: A[n].update(kind='picture', colour=[1., 1., 1.], pic=PICS[n] + '_Color', normal=PICS[n] + '_Normal'); [shutil.copy2(W + 'work/pics/%s_%s.png' % (PICS[n], k), O + 'textures/') for k in ('Color', 'Normal')]
    A['ro_line'] = dict(kind='picture', colour=[1., 1., 1.], rough=.6, metal=0., inside=1., pic='T_RO_line_Color'); shutil.copy2(W + 'work/pics/T_RO_line_Color.png', O + 'textures/')
    A['to_paint'] = dict(kind='corners', rough=.24, metal=0., inside=0.); A['to_matt'] = dict(kind='corners', rough=.62, metal=0., inside=0.); A['tr_led5'] = dict(kind='led', pic='T_RI_led_Color', columns=1, rows=4, glow=1.6, axis=[.7, .7], page_ahead=3, page_back=1)
    json.dump(J, open(O + 'materials.json', 'w'), indent=1); print(n0, 'materials before,', len(A), 'now; new pictures', sorted(os.listdir(O + 'textures')))
if __name__ == '__main__':
    if 'mats' in K: mats()
    else: main(K.get('train', '458'))
