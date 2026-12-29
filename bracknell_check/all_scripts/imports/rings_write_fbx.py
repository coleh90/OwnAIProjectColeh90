"""The packs of houses_export.py (pack=1) and of forest_export.py as FBX files.
blender -b --factory-startup --python write_fbx.py -- <set folder> <pack> [<pack> ...]
Runs in Blender alone (numpy only): made for many at once on the owner's PC.  25 December 2026
This is next/pcfbx/write_fbx.py with optional fields more, for the forest's meshes: uv (per corner), col (four vertex colours per corner, 0..255), sm (smooth or flat per face), nor (a direction per point).
A mesh without them comes out exactly as before, so this file can take the other's place."""
import bpy, sys, os, pickle, zlib, math, json, time, numpy as np


def uvs(V, ls, li):
    """metres: walls along the wall and up, slopes along and up the slope, flat things east and north (the same rule as houses_export.uvs, all faces at once).
    The direction of a face comes from its whole outline (Newell): the first three corners alone may lie on one line, and then walls got streaks instead of courses (found 26 Dec 2026, 11:12)"""
    st = np.cumsum(ls) - ls; P = V.astype(np.float64); fi = np.repeat(np.arange(len(ls)), ls); p = P[li]; nx = np.arange(len(li)) + 1; nx[st + ls - 1] = st; o = p[st][fi]; w = np.cross(p - o, p[nx] - o); n = np.stack([np.bincount(fi, w[:, k], len(ls)) for k in range(3)], 1); L = np.linalg.norm(n, axis=1)
    n /= np.maximum(L, 1e-12)[:, None]; h = np.hypot(n[:, 0], n[:, 1]); flat = (np.abs(n[:, 2]) > .906) | (h < 1e-9)
    nn = n[fi]; hh = np.maximum(h[fi], 1e-12); fl = flat[fi]
    u = np.where(fl, p[:, 0], (p[:, 1] * nn[:, 0] - p[:, 0] * nn[:, 1]) / hh); sl = np.maximum(np.sqrt(np.maximum(1 - nn[:, 2] ** 2, 0)), 1e-6); v = np.where(fl, p[:, 1], np.where(h[fi] > .5, p[:, 2], p[:, 2] / sl))
    return np.column_stack([u, v]).astype(np.float32)


def obj(r):
    V, ls, li = r['V'], r['ls'], r['li']; me = bpy.data.meshes.new(r['name']); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(int(ls.sum())); me.loops.foreach_set('vertex_index', li)
    me.polygons.add(len(ls)); me.polygons.foreach_set('loop_start', (np.cumsum(ls) - ls).astype(np.int32)); me.polygons.foreach_set('loop_total', ls)
    for m in r['mats']: me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
    me.polygons.foreach_set('material_index', r['mi'].astype(np.int32)); uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', (r['uv'] if r.get('uv') is not None else uvs(V, ls, li)).ravel())
    if r.get('col') is not None:
        c = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); c.data.foreach_set('color', (r['col'].astype(np.float32) / 255).ravel())
    elif r.get('hv') is not None:
        c = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); col = np.ones((int(ls.sum()), 4), np.float32); col[:, 0] = np.repeat(r['hv'], ls); col[:, 1] = col[:, 2] = 0; c.data.foreach_set('color', col.ravel())
    me.polygons.foreach_set('use_smooth', r['sm'] if r.get('sm') is not None else np.zeros(len(ls), bool)); me.update(calc_edges=True); me.validate(); o = bpy.data.objects.new(r['name'], me); bpy.context.scene.collection.objects.link(o)
    if r.get('nor') is not None: me.normals_split_custom_set_from_vertices(r['nor'])
    if r.get('smooth'):
        import bmesh
        b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=.0004); b.to_mesh(me); b.free(); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.set_sharp_from_angle(angle=math.radians(r['smooth'])); me.update()
    return o


def write(r, folder):
    """one mesh of a pack as an FBX file below folder; its size in bytes"""
    f = folder + r['file']; os.makedirs(os.path.dirname(f), exist_ok=True); o = obj(r)
    for x in bpy.context.scene.objects: x.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=f, use_selection=True, object_types={'MESH'}, apply_scale_options='FBX_SCALE_UNITS', axis_forward='-Z', axis_up='Y', mesh_smooth_type='FACE', use_tspace=False, colors_type='LINEAR', use_mesh_modifiers=False, add_leaf_bones=False, bake_anim=False, path_mode='AUTO')
    me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me); return os.path.getsize(f)


if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]; O = A[0].replace('\\', '/').rstrip('/') + '/'; t0 = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True); n = 0; S = {}
    for pk in A[1:]:
        for r in pickle.loads(zlib.decompress(open(pk, 'rb').read())): S[r['file']] = write(r, O); n += 1
        bpy.ops.outliner.orphans_purge(do_recursive=True)
    json.dump(S, open(O + 'packs/done_%d.json' % os.getpid(), 'w')); print('FBXDONE', n, 'files', round(sum(S.values()) / 1e6), 'MB', round(time.time() - t0), 's')
