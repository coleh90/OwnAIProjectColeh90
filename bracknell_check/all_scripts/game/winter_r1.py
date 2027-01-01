"""Summer and winter while you walk round Bracknell: L takes the leaves off the trees and puts the sun where it stands on 14 December (the day of the bus and train timetable), L again brings the summer back.     Claude, 26 December 2026, for Project Bracknell.
walk_r7 calls tick().  Every broadleaf has a bare twin (street_trees_r1.py brings them in): the same trunk, limbs and twigs without the leaves; pines, yews, cedar, holm oak and cypresses stay green.  Only the game's own copy of the world changes: when you stop, the map is as it was."""
import json, os, unreal
HOME = '/Game/Bracknell_v3/Trees/Trees_v4_street_20261226/Meshes/'; DAY = 348          # 14 December; Greenwich time
TIMES = (('12:00, midday in December', 12.0), ('14:00', 14.0), ('15:15, low sun', 15.25), ('15:55, sunset', 15.92), ('16:25, dusk', 16.42), ('18:00, evening', 18.0), ('23:00, night', 23.0), ('07:25, first light', 7.42), ('08:20, sunrise', 8.33), ('10:00', 10.0))
EVER = ('Pine', 'Fir', 'Yew', 'Cedar', 'HolmOak', 'Cypress'); STREET = {'LX_r2_leaf', 'LX_r2_leafbright', 'LX_r2_leafcore', 'LX_aw_leaf_a', 'LX_aw_leaf_b', 'LX_aw_leaf_c'}          # the leaves of The Lexicon's own trees are things of their own
EACH = 24; XMAS = '/Game/Bracknell_v3/Landmarks/Christmas_Lexicon_20261226/MPC_Christmas'; WHITE = 3.2          # The Lexicon's Christmas tree and lights (christmas_r1.py put them into the map, hidden)
GROUND, LITTER = '/Game/Bracknell_v3/Town_v4_3/Ground/MPC_Ground.MPC_Ground', (.45, 1.0)          # leaves along the kerbs and under the trees: summer, winter (ground_r3.py)
S = globals().get('S') or dict(on=False, todo=[], was={}, summer=None, miss=0, done=0, hid=[])
def bare(name): return name.startswith('SM_Tree_') and not name.endswith('_W') and not any(k in name for k in EVER)
def _season(SKY, on):
    if not SKY: return
    if S['summer'] is None: S['summer'] = (SKY.TIMES, SKY.sun.__defaults__, SKY.SUMMER)
    h = SKY.TIMES[SKY.S['i']][1] or 14.0; SKY.TIMES, d, SKY.SUMMER = (TIMES, (DAY,), 0.0) if on else S['summer']; SKY.sun.__defaults__ = d
    SKY.go(min(range(len(SKY.TIMES)), key=lambda i: abs(((SKY.TIMES[i][1] or 14.0) - h + 12) % 24 - 12)) if on or abs(h - 14.0) > 2.1 else 0)
FAR_N = ('SM_Tree_Broadleaf_v1',); FAR_M = '/Game/Bracknell_v3/Trees/Trees_v4_street_20261226/Materials/MI_Tree_Far_Winter'          # the older trees beyond the new town: no bare twin, their leaves turn to the grey-brown of bare twigs
def _far(c, on):
    i = next((k for k, q in enumerate(c.get_editor_property('static_mesh').get_editor_property('static_materials')) if 'oliage' in str(q.get_editor_property('material_slot_name'))), None); t = unreal.load_asset(FAR_M + '.' + FAR_M.split('/')[-1]) if on else c.get_editor_property('static_mesh').get_material(i)
    if i is not None and t: c.set_material(i, t); S['done'] += 1
def reset(SKY):
    """a new game: the world is a fresh copy with leaves on"""
    if S['on'] and S['summer'] and SKY: SKY.TIMES, SKY.sun.__defaults__, SKY.SUMMER = S['summer'][0], S['summer'][1], S['summer'][2]
    S.update(on=False, todo=[], was={}, hid=[], miss=0, done=0, lamps=[], b=None)
def toggle(w, SKY):
    S['on'] = not S['on']; _season(SKY, S['on']); S.update(todo=[], miss=0, done=0); g = unreal.load_asset(GROUND)
    if g: unreal.MaterialLibrary.set_scalar_parameter_value(w, g, 'Leaves', LITTER[1 if S['on'] else 0])
    for v in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.PCGVolume):
        if ' trees ' not in v.get_actor_label(): continue
        S['todo'] += [c for c in v.get_components_by_class(unreal.InstancedStaticMeshComponent)]
    if S['on']:
        for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor):
            if not a.get_actor_label().startswith('T4_Place_lexicon'): continue
            m = a.static_mesh_component.get_editor_property('static_mesh'); L = {str(q.get_editor_property('material_slot_name')) for q in m.get_editor_property('static_materials')} if m else set()
            if L and L <= STREET: a.set_actor_hidden_in_game(True); S['hid'].append(a)
    else:
        for a in S['hid']: a.set_actor_hidden_in_game(False)
        S['hid'] = []
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor):          # the tree on Union Square, the lights over Braccan Walk, the cabins
        if a.get_actor_label().startswith('T4_Xmas_'): a.set_actor_hidden_in_game(not S['on']); a.set_actor_enable_collision(S['on'])
    CD = S.setdefault('cd', {}); S['b'] = None; S['lamps'] = [(a.light_component, CD.setdefault(a.get_actor_label(), a.light_component.get_editor_property('intensity') * (.07 if 'tree' in a.get_actor_label() else .6))) for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.PointLight) if a.get_actor_label().startswith('T4_Xmas_light')]
    for l, k in S['lamps']: l.set_visibility(S['on'])
    unreal.SystemLibrary.print_string(w, 'Winter: 14 December' if S['on'] else 'Summer', True, False, unreal.LinearColor(1.0, .95, .75, 1.0), 4.0, 'walkseason')
def _glow(w, SKY):
    """what glows looks equally bright at noon and at night: the eye opens, so the lamps are turned down by as much; the four soft lamps in the tree come on with the street lights"""
    b, n = (SKY.S['bias'], SKY.S['night']) if SKY else (.35, 0.0)
    if S.get('b') == (b, n): return
    S['b'] = (b, n); c = unreal.load_asset(XMAS)
    if c: unreal.MaterialLibrary.set_scalar_parameter_value(w, c, 'White', WHITE * 2.0 ** -b); unreal.MaterialLibrary.set_scalar_parameter_value(w, c, 'Dark', min(1.0, n))
    for l, k in S.get('lamps') or (): l.set_intensity(k * min(1.0, n * 1.6) * 2.0 ** (6.0 - b))
def tick(w, SKY, pressed):
    if pressed: toggle(w, SKY)
    if S['on']: _glow(w, SKY)
    if not S['todo']: return
    L, S['todo'] = S['todo'][:EACH], S['todo'][EACH:]
    for c in L:
        m = c.get_editor_property('static_mesh')
        if not m: continue
        n = m.get_name(); t = None
        if n.startswith(FAR_N): _far(c, S['on']); continue
        if S['on'] and bare(n): S['was'][n + '_W'] = m; t = unreal.load_asset(HOME + n + '_W.' + n + '_W')
        elif not S['on'] and n.endswith('_W'): t = S['was'].get(n)
        else: continue
        if t is None: S['miss'] += 1; continue
        if c.get_editor_property('mobility') == unreal.ComponentMobility.STATIC: c.set_mobility(unreal.ComponentMobility.STATIONARY)          # a static part of the running game keeps its mesh whatever one says (26 Dec, 05:03)
        S['done'] += bool(c.set_static_mesh(t))
    if not S['todo']: print('trees changed: %d groups, %d without a bare twin' % (S['done'], S['miss']))
