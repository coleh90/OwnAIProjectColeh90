"""The new car bodies of next/cars3 in map v4.3 (open editor).   Claude, 27 December 2026, for Project Bracknell.   NOT RUN YET in Unreal.
Before it: w9_cars3_import.py windowless (new meshes under the old names in /Game/Bracknell_v3/Town_v4_3/Cars_20261227), then scan that folder.
check()        new meshes there?  how many kit volumes?
go(i0, i1)     kit volumes i0 to i1 (by label): every car piece shows the new mesh of the same name. No piece is moved, added or taken out; what the old mesh was stands in cars3\\was.json.  Then save.
count(i0, i1)  in the NEXT job: how many car pieces of these volumes show new and old meshes
back(i0, i1)   the old meshes again; back() = all volumes
One thing I could not try: whether set_static_mesh keeps the pieces of an instanced component of a kit volume in 5.8 (it keeps them in the engine's own code; cuts_r1.py uses the call on single meshes). go() counts the pieces before and after and says NOT replaced if the number changed."""
import json, os, sys, unreal
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import w9_put as wp
E = unreal.EditorAssetLibrary; ISM = wp.ISM; H = '/Game/Bracknell_v3/Town_v4_3/Cars_20261227'; WAS = os.path.join(HERE, 'cars3', 'was.json'); ea = wp.ea; _N = {}
def names():
    if 'set' not in _N: _N['set'] = set(json.load(open(os.path.join(HERE, 'cars3', 'set.json')))['meshes'])
    return _N['set']
def was(): return json.load(open(WAS)) if os.path.exists(WAS) else {}
def new(n):
    if n not in _N: _N[n] = unreal.load_asset(H + '/' + n) if E.does_asset_exist(H + '/' + n) else None
    return _N[n]
def vols(i0=0, i1=None):
    D = wp.descs(' kit E'); L = D[i0:i1]; unreal.WorldPartitionBlueprintLibrary.load_actors([d.guid for d in L]); W = {str(d.label) for d in L}
    return [a for a in ea().get_all_level_actors() if isinstance(a, unreal.PCGVolume) and a.get_actor_label() in W], len(D)
def cars(V):
    for a in V:
        for c in a.get_components_by_class(ISM):
            m = c.get_editor_property('static_mesh')
            if m and m.get_name().split('__')[0] in names() and c.get_instance_count(): yield a, c, m          # only our twelve kinds and their colours (other meshes begin with SM_Car_ too: car parks)
def check():
    J = json.load(open(os.path.join(HERE, 'cars3', 'set.json'))); miss = [n for n in J['meshes'] if not E.does_asset_exist(H + '/' + n)]; print('new meshes missing:', miss, '| kit volumes', len(wp.descs(' kit E')), '| noted old meshes', len(was()))
def go(i0=0, i1=None):
    V, n = vols(i0, i1); W = was(); done = lack = 0; bad = []
    for a, c, m in cars(V):
        nm = m.get_name(); p = m.get_path_name().split('.')[0]
        if p.startswith(H + '/'): continue
        k = new(nm)
        if k is None: lack += c.get_instance_count(); continue
        W[nm] = p; q = c.get_instance_count(); a.modify(); c.modify(); c.set_static_mesh(k)
        if c.get_instance_count() != q: bad.append((a.get_actor_label(), nm, q, c.get_instance_count()))
        done += q
    json.dump(W, open(WAS, 'w'), indent=1); print('volumes', len(V), 'of', n, '| car pieces with the new body', done, '| no new mesh for', lack, '| NOT replaced: %s' % bad[:6] if bad else '| piece counts kept'); return n
def count(i0=0, i1=None):
    V, n = vols(i0, i1); a_ = b_ = 0
    for a, c, m in cars(V):
        if m.get_path_name().startswith(H + '/'): a_ += c.get_instance_count()
        else: b_ += c.get_instance_count()
    print('car pieces new', a_, 'old', b_)
def back(i0=0, i1=None):
    V, n = vols(i0, i1); W = was(); k = 0
    for a, c, m in cars(V):
        if m.get_path_name().startswith(H + '/') and m.get_name() in W: a.modify(); c.modify(); c.set_static_mesh(unreal.load_asset(W[m.get_name()])); k += c.get_instance_count()
    print('volumes', len(V), '| car pieces with the old body again', k)
