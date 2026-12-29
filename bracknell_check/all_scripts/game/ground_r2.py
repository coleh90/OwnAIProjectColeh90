"""The new surfaces for the new map only.      Claude, 25 December 2026, for Project Bracknell.
ground_r1 has the pictures and the node work.  Here every material that a piece of the new map uses and that can be better gets a COPY under Town_v4_1/Ground/MI, the copy is changed, and the piece in the new map is told to use the copy.
The materials of the earlier maps stay as they are, so v4_0 looks as it did.      In the new map:   import ground_r2 as G; G.remap()"""
import os, re, sys, unreal
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import ground_r1 as R
MEL, E = R.MEL, R.E; D = R.DEST + '/MI'; WALL, LM = R.DEST + '/M_T4_Wall', R.DEST + '/M_T4_Landmark'
def path(o): return unreal.SystemLibrary.get_path_name(o).split('.')[0] if o else ''
def parent_copy(src, dst, work):
    if not E.does_asset_exist(dst):
        if not E.duplicate_asset(src, dst): raise RuntimeError('not copied: ' + src)
        work(dst); E.save_asset(dst, only_if_is_dirty=False)
    return unreal.load_asset(dst)
def pieces():
    L = []
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if isinstance(a, unreal.StaticMeshActor) and str(a.get_folder_path()).startswith('Town v4/') and not str(a.get_folder_path()).endswith('/Walk'): L.append(a)
    return L
def better(m, F):
    """the copy that takes this material's place, or None"""
    p = path(m); q = re.search(r'/Materials/MI_(House|LM)_(\w+)$', p)
    if not q or not isinstance(m, unreal.MaterialInstanceConstant): return None
    kind, k = q.group(1), q.group(2); pa = m.get_editor_property('parent'); pn = pa.get_name() if pa else ''; h = k if kind == 'House' else 'LM_' + k; new = D + '/MI_T4_' + h; brick = h in F
    if kind == 'House':
        if k in R.T: want = R.TARMAC
        elif k in R.CONCRETE and pn not in ('M_House_Textured', 'M_House_Paint', 'M_Car_Paint'): want = R.CONC
        elif pn == 'M_House_Textured' and (brick or R.GRAINY.match(k)): want = WALL
        else: return None
    elif pn == 'M_LM_Baked' and (brick or (R.FLAT.search(k) and 'crossing' not in k)): want = LM
    else: return None
    if E.does_asset_exist(new): return unreal.load_asset(new)
    if want == WALL: P = parent_copy(path(pa), WALL, R.grain)
    elif want == LM: P = parent_copy(path(pa), LM, R.floors)
    else: P = unreal.load_asset(want)
    if not E.duplicate_asset(p, new): raise RuntimeError('not copied: ' + p)
    a = unreal.load_asset(new); MEL.set_material_instance_parent(a, P); num, tex = MEL.set_material_instance_scalar_parameter_value, MEL.set_material_instance_texture_parameter_value
    if want == R.TARMAC:
        f, da, na, cr, we, du, col = R.T[k]
        if col is None: v = MEL.get_material_instance_vector_parameter_value(m, 'Colour'); col = (v.r, v.g, v.b) if v and v.r + v.g + v.b > 0.02 else (.085, .082, .078)
        MEL.set_material_instance_vector_parameter_value(a, 'Colour', unreal.LinearColor(col[0], col[1], col[2], 1.0)); tex(a, 'Detail', unreal.load_asset(R.DEST + '/T_GD_' + f + '_D')); tex(a, 'DetailNormal', unreal.load_asset(R.DEST + '/T_GD_' + f + '_N'))
        for pn_, v in (('DetailAmount', da), ('DetailNormalAmount', na), ('CrackAmount', cr), ('WearAmount', we), ('DustAmount', du), ('Wets', 1.0)): num(a, pn_, float(v))
    elif want == R.CONC: num(a, 'Wets', 1.0 if k.startswith(('g_', 'k_step', 'k_sill')) else 0.0)
    if want == LM and R.FLAT.search(k) and not brick: num(a, 'GroundAmount', 1.0)
    if brick and want in (WALL, LM):
        x = unreal.load_asset(R.DEST + '/Bricks/T_BR_%s_D' % h); r = unreal.load_asset(R.DEST + '/Bricks/' + R.RELIEF.get(k, 'T_BR_Brick_N'))
        if x and r: tex(a, 'Color', x); tex(a, 'Normal', r)
    MEL.update_material_instance(a); E.save_loaded_asset(a, only_if_is_dirty=False); return a
def remap():
    if not E.does_directory_exist(D): E.make_directory(D)
    R.tarmac(); R.concrete(); f = os.path.join(R.TEX, 'bricks'); F = {q[len('T_BR_'):-len('_D.jpg')] for q in os.listdir(f) if q.endswith('_D.jpg')}; M = {}; n = c = 0; L = pieces(); R.say('pieces in the map', len(L))
    for a in L:
        s = a.static_mesh_component; sm = s.get_editor_property('static_mesh'); hit = 0; ov = list(s.get_editor_property('override_materials'))
        if sm is None: continue
        k = sm.get_num_sections(0) if False else len(sm.get_editor_property('static_materials'))
        for i in range(k):          # what the mesh itself wears decides: a piece that got a newer mesh may still carry the old one's covers, slot by slot
            m = sm.get_material(i); p = path(m)
            if p not in M: M[p] = better(m, F) if p else None
            w = M[p]; now = ov[i] if i < len(ov) else None
            if w is None and now is None: continue
            if path(w) == path(now): continue
            if not hit: a.modify(); s.modify()
            s.set_material(i, w); hit += 1
        if len(ov) > k: a.modify(); s.modify(); s.set_editor_property('override_materials', list(s.get_editor_property('override_materials'))[:k]); hit += 1
        if hit: n += 1; c += hit
    R.say('new surfaces', len({path(x) for x in M.values() if x}), 'from', sum(1 for x in M.values() if x), 'of', len(M), 'materials; pieces changed', n, 'places', c)
