"""Rooms behind the windows of the homes, by paint alone (27 December 2026).   Claude, for Project Bracknell.   NOT RUN IN UNREAL YET (tried with a pretend editor and drawn without Unreal: next/window_rooms/NOTES.md).
Why:  behind every pane there is only a dim plain box; at night a share of them glows evenly like a lampshade.  the owner: "Don't know why the doors and windows have no view".
What: one new paint M_T43_WinRoom (unlit, ONE Custom node) that draws on the box's own five faces what the eye would see in a real room behind them: sixteen ordinary rooms from the picture
      T_WindowRooms_atlas (day and evening, with depth), found by a ray from the eye in the window piece's own space.  By day a share of the outdoor light that follows the sun's height, at night
      sky_r1's own switch (collection MPC_Town_Night, 'Night') and its own 36 % chance, so curtains and room agree and nothing gets brighter on average.  T_WindowRooms_ground (the town's ground
      height, 4.5 m a point) tells a ground-floor window from one upstairs.  One child per kind of window: MI_T43_WinRoom_<kind>.   All in /Game/Bracknell_v3/Town_v4_3/Window_rooms_20261227.
      go() sets the children as OVERRIDES on the three room slots (k_room, k_room_back, k_room_ceil) of the window pieces in v4.3's own kit volumes.  No mesh, no old paint, no graph is touched:
      the meshes (Houses_town7/8/10t/c3 ... /Kit) and their MI_House_k_room* are shared with v4_0 to v4_2, which stay as they are.  Curtains, blinds, nets, frames and panes keep their paints.
How:  windowless:   run this file as it is (log workers\\w9wr.txt, last line DONE): pictures, paint and children are made and saved.  Then in the open editor: scan the folder.
      open editor, map v4.3, no game running:
          import w9_window_rooms as r;  r.check()            must end with "missing: []"
          r.go(0, 40)  r.go(40, 80) ...                      forty kit volumes a job (r.check() prints how many there are); after each: r.save(), then r.let_go(0, 40).   The driver: g.run('rooms') (rooms_stage.py)
          r.whole()                                          or everything in one call: forty at a time, saved and let go by itself (several minutes; the editor waits)
          r.back(0, 40) ... / r.whole(undo=True)              takes the overrides off again: the old dim boxes are back.  The new files may stay; nothing else knows them.
          r.turn('DayGain', 0.5)                             a number of the look on all children (NOTES.md lists them)
          r.make(again=True)                                 after a change to the paint's text, the pictures or the kinds' numbers (window_rooms.json): in the OPEN editor, then save
      A kit volume that is generated anew later has lost its overrides: run go() over it again (it only adds what is missing)."""
import unreal, json, os, sys, re, time, traceback, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(HERE); LOG = r'C:\Town\Saved\Claude_2026-12-24\workers\w9wr.txt'
for p in (B + r'\unreal_scripts_r16', B + r'\render_jobs', B + r'\w1', B + r'\w2', HERE):
    if p not in sys.path: sys.path.insert(0, p)
E = unreal.EditorAssetLibrary; ML = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); WP = unreal.WorldPartitionBlueprintLibrary; ISM = unreal.InstancedStaticMeshComponent
H = '/Game/Bracknell_v3/Town_v4_3/Window_rooms_20261227'; MPC = '/Game/Bracknell_v3/Town_v4_0/Night/MPC_Town_Night'; MAP = 'Bracknell_v4_3_Landscape2m'
MASTER = 'M_T43_WinRoom'; ATLAS = 'T_WindowRooms_atlas'; GROUND = 'T_WindowRooms_ground'; ROOM = ('k_room', 'k_room_back', 'k_room_ceil'); WORD = ' kit E'
BYKIND = ('FloorZ', 'WinW', 'Front', 'Obscure', 'Storey', 'PicsG', 'PicsU')          # numbers each kind of window sets for itself
def say(*a):
    s = ' '.join(str(x) for x in a); print(s)
    try: open(LOG, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + s + '\n')
    except Exception: pass
def J(): return json.load(open(os.path.join(HERE, 'window_rooms.json'), encoding='utf-8'))
def ea(): return unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
def have(n): return E.does_asset_exist(H + '/' + n)
def same(a, b): return a is not None and b is not None and a.get_path_name() == b.get_path_name()          # two handles of one thing
def newest(name):
    """the paint under its newest name: M_T43_WinRoom, then M_T43_WinRoom_v2, _v3 ... (a paint that is in use is never deleted: make(again=True) lays a new one beside it)"""
    p = H + '/' + name; i = 2
    if not E.does_asset_exist(p): return None
    while E.does_asset_exist(H + '/%s_v%d' % (name, i)): p = H + '/%s_v%d' % (name, i); i += 1
    return unreal.load_asset(p)


# ---------------------------------------------------------------- making (windowless, or in the open editor)
def picture(name, grey):
    """a picture that the paint reads point by point (Load): never streamed, no size taken off by a quality setting"""
    f = os.path.join(HERE, name + '.png')
    if not os.path.exists(f): raise RuntimeError('missing ' + f)
    k = unreal.AssetImportTask()
    for a_, b_ in dict(filename=f, destination_path=H, destination_name=name, automated=True, save=False, replace_existing=True).items(): k.set_editor_property(a_, b_)
    AT.import_asset_tasks([k]); x = unreal.load_asset(H + '/' + name)
    if x is None: raise RuntimeError('the picture did not come in: ' + name)
    C, G, F, A, M_ = unreal.TextureCompressionSettings, unreal.TextureGroup, unreal.TextureFilter, unreal.TextureAddress, unreal.TextureMipGenSettings
    P = dict(compression_settings=C.TC_GRAYSCALE, srgb=False, mip_gen_settings=M_.TMGS_NO_MIPMAPS, filter=F.TF_NEAREST) if grey else dict(compression_settings=C.TC_BC7, srgb=True, mip_gen_settings=M_.TMGS_SIMPLE_AVERAGE, filter=F.TF_BILINEAR)
    P.update(address_x=A.TA_CLAMP, address_y=A.TA_CLAMP, never_stream=True, lod_group=G.TEXTUREGROUP_UI)
    for a_, b_ in P.items(): x.set_editor_property(a_, b_)
    E.save_asset(H + '/' + name, only_if_is_dirty=False); say('picture', name, x.blueprint_get_size_x(), 'x', x.blueprint_get_size_y()); return x
def master(D, atlas, ground, name):
    t = importlib.import_module('import_town_into_unreal_2026-12-25_r10'); n, s, w, cu, prop = t.node, t.scalar, t.wire, t.custom, t.to_property; T = unreal.MaterialPositionTransformSource
    M = AT.create_asset(name, H, unreal.Material, unreal.MaterialFactoryNew()); M.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
    def moved(src, a, b, y):          # a point from one space into another
        q = n(M, 'MaterialExpressionTransformPosition', -1500, y); q.set_editor_property('transform_source_type', a); q.set_editor_property('transform_type', b); ok = [k for k in ('', 'Input', 'VectorInput', 'Position') if ML.connect_material_expressions(src, '', q, k)][:1]          # 28 Dec: 'Input' alone was not taken by 5.8 and nothing told of it
        if not ok: raise RuntimeError('the point is not wired to its new space')
        return q
    def point(x_, y_, z_, y): q = n(M, 'MaterialExpressionConstant3Vector', -1900, y); q.set_editor_property('constant', unreal.LinearColor(x_, y_, z_, 0.0)); return q
    ins = dict(LocPos=moved(n(M, 'MaterialExpressionWorldPosition', -1900, 0), T.TRANSFORMPOSSOURCE_WORLD, T.TRANSFORMPOSSOURCE_INSTANCE, 0),
               LocEye=moved(n(M, 'MaterialExpressionCameraPositionWS', -1900, 150), T.TRANSFORMPOSSOURCE_WORLD, T.TRANSFORMPOSSOURCE_INSTANCE, 150),
               Org=moved(point(0.0, 0.0, 0.0, 300), T.TRANSFORMPOSSOURCE_INSTANCE, T.TRANSFORMPOSSOURCE_WORLD, 300),
               OutPt=moved(point(0.0, 100.0, 0.0, 450), T.TRANSFORMPOSSOURCE_INSTANCE, T.TRANSFORMPOSSOURCE_WORLD, 450))
    sun = n(M, 'MaterialExpressionSkyAtmosphereLightDirection', -1500, 600); sun.set_editor_property('light_index', 0); ins['Sun'] = sun
    ins['Rnd'] = n(M, 'MaterialExpressionPerInstanceRandom', -1500, 700)
    N = n(M, 'MaterialExpressionCollectionParameter', -1500, 800); N.set_editor_property('collection', unreal.load_asset(MPC)); N.set_editor_property('parameter_name', 'Night'); ins['Night'] = N
    ins['Secs'] = n(M, 'MaterialExpressionTime', -1500, 900)
    for k, tex, st, y in (('Atlas', atlas, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR, 1000), ('Ground', ground, unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE, 1150)):
        q = n(M, 'MaterialExpressionTextureObjectParameter', -1500, y); q.set_editor_property('parameter_name', k); q.set_editor_property('texture', tex); q.set_editor_property('sampler_type', st); ins[k] = q
    first = D['kinds']['W12']; y = 1300
    for k in D['pins']:
        if k in ins: continue
        v = first[k] if k in BYKIND else D['look'][k] if k in D['look'] else D['ground'][k]; ins[k] = s(M, k, float(v), -1500, y); y += 90
    c = cu(M, D['code'], 'CMOT_FLOAT3', list(D['pins']), -900, 300, 'the room behind the glass (next/window_rooms/shader/window_room.hlsl)')
    for k in D['pins']: w(ins[k], c, k)
    prop(c, 'MP_EMISSIVE_COLOR'); t.finish_material(M, H + '/' + name, ('MATUSAGE_NANITE', 'MATUSAGE_INSTANCED_STATIC_MESHES'))
    try: q = ML.get_statistics(M); say(name, 'pixel instructions', q.get_editor_property('num_pixel_shader_instructions'), '(0 in a windowless Unreal means nothing: check() in the open editor counts again)')
    except Exception as e: say(name, 'statistics', str(e)[:120])
    return M
def child(kind, q, parent, renew=False):
    """one paint per kind of window.  One that is there already is left alone (the open editor may hold it: a windowless Unreal must not save over it); renew=True sets parent and numbers anew"""
    nm = 'MI_T43_WinRoom_' + kind; p = H + '/' + nm; there = E.does_asset_exist(p)
    if there and not renew: return unreal.load_asset(p)
    m = unreal.load_asset(p) if there else AT.create_asset(nm, H, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    if not same(m.get_editor_property('parent'), parent): ML.set_material_instance_parent(m, parent)
    for k in BYKIND: ML.set_material_instance_scalar_parameter_value(m, k, float(q[k]))
    ML.update_material_instance(m); E.save_asset(p, only_if_is_dirty=False); return m
def make(again=False):
    """pictures, paint, children.  What is there already stays untouched, so the windowless run may be repeated while the editor is open.
    again=True (in the OPEN editor only, it holds the children): the pictures are read in anew, a new paint is laid beside the old one, the children move to it and take the json's numbers"""
    D = J(); new = []
    if not E.does_directory_exist(H): E.make_directory(H)
    if unreal.load_asset(MPC) is None: raise RuntimeError('the night switch is missing: ' + MPC)
    atlas = unreal.load_asset(H + '/' + ATLAS) if have(ATLAS) and not again else picture(ATLAS, False); ground = unreal.load_asset(H + '/' + GROUND) if have(GROUND) and not again else picture(GROUND, True)
    M = newest(MASTER)
    if M is None or again:
        i = 1
        while have(MASTER + ('' if i == 1 else '_v%d' % i)): i += 1
        M = master(D, atlas, ground, MASTER + ('' if i == 1 else '_v%d' % i)); new.append(M.get_name())
    for kind, q in sorted(D['kinds'].items()): child(kind, q, M, renew=again)
    say('made: paint', M.get_name(), '| new', new, '| children', len(D['kinds']), sorted(D['kinds'])); return True


# ---------------------------------------------------------------- which piece gets which child
def kind_of(name):
    """SM_House_Window_W12_casement_c__3 -> W12;  ..._Patio_P18_c -> P18;  ..._Bay_c__2 -> Bay;  a known front's Win_3_178x120_w_t_c or Room_120x105_c -> ('F', width, height)"""
    p = name.split('__')[0].split('_')
    if len(p) > 3 and p[:2] == ['SM', 'House']:
        if p[2] in ('Window', 'Patio'): return p[3]
        if p[2] == 'Bay': return 'Bay'
    r = re.search(r'(?:^|_)(?:Win_\d+|Room)_(\d+)x(\d+)(?:_|$)', name)
    if r: return ('F', int(r.group(1)), int(r.group(2)))
    return None
def numbers(kind, D):
    """the child's name and numbers.  A known front's window takes the pictures of the kit size next to its own width; its floor lies 2.10 m under its head, as in the kit"""
    if not isinstance(kind, tuple): return (kind, D['kinds'][kind]) if kind in D['kinds'] else (None, None)
    _, w_, h_ = kind; like = 'W06' if w_ < 76 else 'W09' if w_ < 105 else 'W12' if w_ < 148 else 'W18' if w_ < 205 else 'W24'
    if h_ >= 190: like = 'P18' if w_ < 210 else 'P24'
    q = dict(D['kinds'][like]); q['WinW'] = w_; q['FloorZ'] = -5 if h_ >= 190 else -max(0, min(140, 210 - h_)); return 'F%s_%d_%d' % (like, 10 * round(w_ / 10), -q['FloorZ']), q
_C = {}
def paint_for(sm, D, parent):
    nm, q = numbers(kind_of(sm.get_name()), D)
    if nm is None: return None
    if nm not in _C: _C[nm] = child(nm, q, parent) if (isinstance(kind_of(sm.get_name()), tuple) or not have('MI_T43_WinRoom_' + nm)) else unreal.load_asset(H + '/MI_T43_WinRoom_' + nm)
    return _C[nm]
def slots(sm): return [i for i, q in enumerate(sm.get_editor_property('static_materials')) if str(q.get_editor_property('material_slot_name')) in ROOM]
def descs():
    r = WP.get_actor_descs(); r = r[1] if isinstance(r, tuple) else r          # (some builds answer (True, list))
    return sorted((d for d in (r or []) if WORD in str(d.label)), key=lambda d: str(d.label))
def volumes(i0, i1, load=True):
    """the kit volumes number i0 to i1 (by name), brought into the editor"""
    D_ = descs(); L = D_[i0:i1]
    if L and load: WP.load_actors([d.guid for d in L])
    W = {str(d.label) for d in L}; return [a for a in ea().get_all_level_actors() if isinstance(a, unreal.PCGVolume) and a.get_actor_label() in W], len(L), len(D_)
def pieces(V):
    """[(volume, component, mesh, slot numbers)] of every window piece with a room behind it"""
    out = []
    for a in V:
        for c in a.get_components_by_class(ISM):
            sm = c.get_editor_property('static_mesh')
            if sm is None or not c.get_instance_count(): continue
            sl = slots(sm)
            if sl: out.append((a, c, sm, sl))
    return out
def world_ok():
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name(); ok = w == MAP
    if not ok: say('this is not map v4.3 but', w, ': nothing is changed in other maps')
    return ok
def playing(): return bool(unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())


# ---------------------------------------------------------------- in the open editor
def check():
    """says what is there and what is missing; changes nothing"""
    unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous([H], True); D = J(); miss = []; M = newest(MASTER)
    for n_ in (ATLAS, GROUND):
        x = unreal.load_asset(H + '/' + n_) if have(n_) else None
        if x is None or x.blueprint_get_size_x() != 2048 or x.blueprint_get_size_y() != 2048: miss.append(n_)
    if M is None: miss.append(MASTER)
    else:
        k = ML.get_statistics(M).get_editor_property('num_pixel_shader_instructions'); say('paint', M.get_name(), 'pixel instructions', k)
        if not k: miss.append(M.get_name() + ' is not compiled (wait and ask again; if it stays 0 the Custom node has a fault: Output Log)')
    for kind in sorted(D['kinds']):
        m = unreal.load_asset(H + '/MI_T43_WinRoom_' + kind) if have('MI_T43_WinRoom_' + kind) else None
        if m is None or (M is not None and not same(m.get_editor_property('parent'), M)): miss.append('MI_T43_WinRoom_' + kind)
    if unreal.load_asset(MPC) is None: miss.append('MPC_Town_Night')
    suns = [a for a in ea().get_all_level_actors() if isinstance(a, unreal.DirectionalLight) and a.get_actor_label() == 'Sun']
    if suns:
        c = suns[0].light_component; say('sun: lights the sky', c.get_editor_property('atmosphere_sun_light'), 'as number', c.get_editor_property('atmosphere_sun_light_index'), '(the paint reads the direction of number 0)')
        if not c.get_editor_property('atmosphere_sun_light') or c.get_editor_property('atmosphere_sun_light_index') != 0: miss.append('the Sun is not sky light number 0')
    else: say('no light called Sun is loaded here (the paint reads the sky\'s light number 0)')
    V, n, tot = volumes(0, 100000, load=False); P = pieces(V); mine = sum(1 for a, c, sm, sl in P if all(wears(c, i) for i in sl)); un = sorted({sm.get_name() for a, c, sm, sl in P if numbers(kind_of(sm.get_name()), D)[0] is None})
    say('kit volumes', tot, '| in the editor now', len(V), '| window pieces with a room there', len(P), 'of them with the new paint', mine, '| pieces with room slots and a name I do not know', un[:8])
    say('map v4.3 open:', world_ok(), '| somebody playing:', playing(), '| missing:', miss); return not miss
def wears(c, i):
    m = c.get_material(i); return bool(m) and m.get_name().startswith('MI_T43_WinRoom_')
def go(i0=0, i1=40):
    """overrides on the window pieces of the kit volumes i0 to i1; saves nothing"""
    if not world_ok() or playing(): say('stopped: nothing changed'); return False
    D = J(); M = newest(MASTER)
    if M is None: say('stopped: the paint is not made yet (windowless run first)'); return False
    V, n, tot = volumes(i0, i1); K = {}; done = had = 0; un = set()
    for a, c, sm, sl in pieces(V):
        mi = paint_for(sm, D, M)
        if mi is None: un.add(sm.get_name()); continue
        if all(same(c.get_material(i), mi) for i in sl): had += 1; continue
        a.modify(); c.modify()
        for i in sl: c.set_material(i, mi)
        if not all(same(c.get_material(i), mi) for i in sl): say('NOT set on', a.get_actor_label(), sm.get_name()); continue
        done += 1; K[mi.get_name()[15:]] = K.get(mi.get_name()[15:], 0) + c.get_instance_count()
    say('volumes', len(V), 'of', n, '(all %d)' % tot, '| pieces: windows set', done, 'had it already', had, '| windows by kind', dict(sorted(K.items())), '| names I do not know', sorted(un)[:6]); return True
def back(i0=0, i1=40):
    """takes the overrides off again (only these paints; any other override stays)"""
    if not world_ok() or playing(): say('stopped: nothing changed'); return False
    V, n, tot = volumes(i0, i1); done = 0
    for a, c, sm, sl in pieces(V):
        if not any(wears(c, i) for i in sl): continue
        ov = [None if (m and m.get_name().startswith('MI_T43_WinRoom_')) else m for m in list(c.get_editor_property('override_materials'))]
        while ov and ov[-1] is None: ov.pop()
        a.modify(); c.modify(); c.set_editor_property('override_materials', ov)
        if any(wears(c, i) for i in sl): say('NOT taken off', a.get_actor_label(), sm.get_name()); continue
        done += 1
    say('volumes', len(V), 'of', n, '(all %d)' % tot, '| pieces: overrides taken off', done); return True
def save():
    """saves what is unsaved if all of it belongs to v4.3 (the same rule as damp_r1.save)"""
    X = unreal.EditorLoadingAndSavingUtils; Dp = list(X.get_dirty_map_packages()) + list(X.get_dirty_content_packages()); bad = [q.get_name() for q in Dp if 'v4_3' not in q.get_name()]
    if bad: say('NOT saved: other things are unsaved too:', bad[:4]); return False
    ok = X.save_packages(Dp, False) if Dp else True; left = len(list(X.get_dirty_map_packages()) + list(X.get_dirty_content_packages())); say('saved', ok, 'left', left); return bool(ok) and not left
def let_go(i0, i1):
    """the volumes leave this editor's memory again (they stay in the map); only when nothing is unsaved"""
    X = unreal.EditorLoadingAndSavingUtils; Dp = list(X.get_dirty_map_packages()) + list(X.get_dirty_content_packages())
    if Dp: say('NOT let go: %d things are unsaved' % len(Dp)); return False
    L = descs()[i0:i1]
    if L: WP.unload_actors([d.guid for d in L]); unreal.SystemLibrary.collect_garbage()
    say('let go', len(L), 'volumes'); return True
def whole(step=40, undo=False):
    """every kit volume, forty at a time: set (or take off), save, let go.  Stops at the first thing that is not as expected"""
    tot = len(descs()); say('kit volumes', tot)
    for i in range(0, tot, step):
        if not (back(i, i + step) if undo else go(i, i + step)): return False
        if not save(): return False
        let_go(i, i + step)
    say('all', tot, 'kit volumes done'); return True
def turn(name, value):
    """one number of the look on every child, e.g. turn('DayGain', 0.5): seen at once, saved with the children"""
    n = 0
    for a in unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_path(H, True) or []:
        if not str(a.asset_name).startswith('MI_T43_WinRoom_'): continue
        m = unreal.load_asset(str(a.package_name)); ML.set_material_instance_scalar_parameter_value(m, name, float(value)); ML.update_material_instance(m); E.save_asset(str(a.package_name), only_if_is_dirty=False); n += 1
    say(name, '=', value, 'on', n, 'children')
if __name__ == '__main__':
    if os.path.exists(LOG): os.remove(LOG)
    try: say('DONE' if make() else 'STOPPED')
    except Exception: say('STOPPED', traceback.format_exc()[-1800:])
