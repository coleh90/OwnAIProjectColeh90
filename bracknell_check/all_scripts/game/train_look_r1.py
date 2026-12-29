"""Gives the trains of the timetable another outside: the ready sequences keep every key, only the meshes on their coaches change.     Claude (helper ride_inside), 26 December 2026, for Project Bracknell.
In the hidden editor, nothing playing, nothing unsaved:      import train_look_r1 as L
    L.show()               which look the sequences have now
    L.use('today')         the true class 701 and class 165 (needs ride_inside_import_r1)      L.use('old')   back to the first, simple ones      L.use('today', dry=True)   only counts
It changes and saves the hour sequences LS_Trains..._Hhh in ROOTS (or in the folders given as roots=(...)) and nothing else: v4.3's own trains and the ones at Crowthorne; v4.2 keeps its trains; after the sequences have been made anew (live_trains_...make()) call it again.  The map itself is not touched.   NOT RUN IN UNREAL: rehearsed on the stand-in only."""
import json, os, re, unreal
HOME = '/Game/Bracknell_v3/Vehicles/Ride_20261226'; ROOTS = ('/Game/Bracknell_v3/Town_v4_3/Trains_day', '/Game/Bracknell_v3/Trains/Live_crow_20261226'); EAL = unreal.EditorAssetLibrary; HERE = os.path.dirname(os.path.abspath(__file__)); BASE = os.path.dirname(HERE)
# look -> for each kind of train the folder with its meshes and the paint; meshes that a folder does not have stay as they are
LOOKS = {'today': {'SM_Train701_': ('train701', 'today'), 'SM_Train165_': ('train165', 'today')}, 'old': {}}
S = dict(old=None, kinds=None)
def _sequences(roots=None):
    L = []
    for r in roots or ROOTS:
        if not EAL.does_directory_exist(r): print('train_look: no folder ' + r); continue
        for a in EAL.list_assets(r, recursive=True, include_folder=False):
            a = str(a).split('.')[0]
            if re.search(r'/LS_Trains\w*_H\d\d$', a): L.append(a)
    return sorted(L)
def _kinds():
    """which coach of a train is which kind, from the data beside the scripts (coach 1 and the last one have a cab)"""
    if S['kinds'] is None:
        S['kinds'] = {}
        for d in sorted(os.listdir(BASE)):
            p = os.path.join(BASE, d, 'live', 'live_trains.json')
            if d.startswith('trains_') and os.path.isfile(p): S['kinds'].update({'%s %d' % (v['train'], v['coach']): v['kind'] for v in json.load(open(p, encoding='utf-8'))['vehicles'].values()})
    return S['kinds']
def _old():
    """the first meshes by name: everything called SM_Train... that does not lie in HOME"""
    if S['old'] is None:
        S['old'] = {}
        for a in EAL.list_assets('/Game/Bracknell_v3', recursive=True, include_folder=False):
            a = str(a).split('.')[0]; n = a.split('/')[-1]
            if n.startswith('SM_Train') and not a.startswith(HOME): S['old'].setdefault(n, a)
    return S['old']
def _plain(n): return re.sub(r'_R$', '', n)
def want(look, label, mesh):
    """the mesh that this part of this coach gets: (path or None, True if its side displays are turned round)"""
    n = _plain(mesh); q = label.split(); kind = _kinds().get('%s %s' % (q[1], q[3]) if len(q) > 3 else '', ''); role = q[4] if len(q) > 4 else ''; last = 'turned' in kind; K = LOOKS[look]; f = next((v for k, v in K.items() if n.startswith(k)), None)
    if f is None and n == 'SM_Train701_Wheelset' and look != 'old': f = K.get('SM_Train701_')
    if look == 'old' or f is None: return _old().get(n), False
    far = ('DM' in n) and '_Doors' in n and ((role == 'door_right') if not last else role.startswith('door_left')); m = n + ('_R' if far and n.startswith('SM_Train701_') else ''); p = next((q for q in ['%s/%s_r%d/%s' % (HOME, f[0], k, m) for k in range(30, 1, -1)] + ['%s/%s/%s' % (HOME, f[0], m)] if EAL.does_asset_exist(q)), None)          # the newest version that has been brought in
    return (p or _old().get(n)), last and n.endswith('_DM')
def _each(path):
    seq = unreal.load_asset(path)
    for b in seq.get_spawnables():
        t = b.get_object_template(); c = getattr(t, 'static_mesh_component', None) if t else None; m = c.get_editor_property('static_mesh') if c else None
        if m and m.get_name().startswith('SM_Train'): yield str(b.get_display_name()), t, c, m
def show(roots=None):
    for a in _sequences(roots):
        D = {}
        for l, t, c, m in _each(a): f = m.get_path_name().rsplit('/', 1)[0]; D[f] = D.get(f, 0) + 1
        print(a.split('/')[-2] + '/' + a.split('/')[-1], D)
def use(look='today', dry=False, roots=None):
    if look not in LOOKS: raise RuntimeError('train_look: there are the looks %s' % ', '.join(LOOKS))
    LS = unreal.EditorLoadingAndSavingUtils; d = [str(p.get_name()) for p in list(LS.get_dirty_map_packages()) + list(LS.get_dirty_content_packages())]
    if d and not dry: raise RuntimeError('train_look: stopped, nothing was done. Unsaved: %s' % d[:8])
    S.update(old=None, kinds=None); total = 0; lack = set()
    for a in _sequences(roots):
        n = 0
        for l, t, c, m in _each(a):
            p, turned = want(look, l, m.get_name())
            if not p: lack.add(m.get_name()); continue
            if m.get_path_name().split('.')[0] == p: continue
            n += 1
            if dry: continue
            new = unreal.load_asset(p); t.modify(); c.modify(); c.set_static_mesh(new)
            for i, q in enumerate(new.get_editor_property('static_materials')):          # the last coach looks backwards: its side displays must name the same place as the others
                s = str(q.get_editor_property('material_slot_name')); k = unreal.load_asset(HOME + '/Materials/MI_Ride_%s_turned' % s) if turned and s.startswith('tr_led') else None; c.set_material(i, k)          # None = the mesh's own
        total += n; print('%s: %d parts %s' % (a.split('/')[-1], n, 'would change' if dry else 'changed'))
        if n and not dry: EAL.save_asset(a, only_if_is_dirty=False)
    print('train_look %s: %d parts in all; not found: %s' % (look, total, sorted(lack) or 'nothing')); return total
