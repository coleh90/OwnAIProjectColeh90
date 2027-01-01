"""Writes one mesh as FBX the way the town's importer wants it (metres, x forward, y left, z up -> Unreal cm, x forward, y right), with two UV channels and vertex colours, and says what the importer should find.
UV0 picture coordinates (already in repeats), UV1 = the light baked into the corners: u = lamplight, v = 1 - daylight (Unreal turns v round, so there U1.y = daylight); colour = square root of the plain colour (linear), only for the slots that carry their colour in the corners"""
import os, numpy as np, bpy
def near_zero(U):
    """whole repeats taken off, so that Unreal's short numbers stay exact"""
    return U - np.floor(U.min(1, keepdims=True) + 1e-4)
def write(path, name, V, N, U, L, M, C=None, first=()):
    V, N, U, L = (np.asarray(q, float) for q in (V, N, U, L)); M = np.asarray(M, dtype=str); a = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); k = np.linalg.norm(a, axis=1) > 2e-9; V, N, U, L, M, a = V[k], N[k], U[k], L[k], M[k], a[k]; C = None if C is None else np.asarray(C, float)[k]
    bad = (a * N.mean(1)).sum(1) < 0; [q.__setitem__(bad, q[bad][:, ::-1]) for q in (V, N, U, L)]; C is not None and C.ndim == 3 and C.__setitem__(bad, C[bad][:, ::-1]); N = N / (np.linalg.norm(N, axis=2, keepdims=True) + 1e-12)
    P = V.reshape(-1, 3); _, f, inv = np.unique(np.round(P * 2e4).astype(np.int64), axis=0, return_index=True, return_inverse=True); v = P[f]; F = inv.reshape(-1, 3).astype(np.int32); k = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2]); F, N, U, L, M = F[k], N[k], U[k], L[k], M[k]; C = None if C is None else C[k]; u, inv = np.unique(F, return_inverse=True); v = v[u]; F = inv.reshape(-1, 3).astype(np.int32); n = len(F)
    mats = sorted(set(M), key=lambda m: (m not in first, m)); r = {m: i for i, m in enumerate(mats)}; me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype(np.float32).ravel()); me.loops.add(n * 3); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(0, n * 3, 3, dtype=np.int32)); me.polygons.foreach_set('material_index', np.array([r[m] for m in M], np.int32)); me.polygons.foreach_set('use_smooth', np.ones(n, bool))
    for m in mats: me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
    a = me.uv_layers.new(name='UVMap'); a.data.foreach_set('uv', U.astype(np.float32).ravel()); b = me.uv_layers.new(name='Light'); q = np.stack([L[..., 0], 1. - L[..., 1]], -1); b.data.foreach_set('uv', q.astype(np.float32).ravel())
    if C is not None: c = me.color_attributes.new(name='Col', type='FLOAT_COLOR', domain='CORNER'); C = C if C.ndim == 3 else np.repeat(C[:, None], 3, 1); c.data.foreach_set('color', np.concatenate([np.sqrt(np.clip(C, 0, 1)), np.ones(C.shape[:2] + (1,))], 2).astype(np.float32).ravel())
    me.update(calc_edges=True); me.normals_split_custom_set(N.reshape(-1, 3).astype(np.float32)); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    for x in bpy.context.scene.objects: x.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o; os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={'MESH'}, apply_scale_options='FBX_SCALE_UNITS', axis_forward='-Z', axis_up='Y', mesh_smooth_type='FACE', use_tspace=False, colors_type='LINEAR', use_mesh_modifiers=False, add_leaf_bones=False, bake_anim=False, path_mode='AUTO')
    bpy.data.objects.remove(o); bpy.data.meshes.remove(me); lo, hi = v.min(0), v.max(0); return dict(triangles=int(n), slots=mats, MB=round(os.path.getsize(path) / 1e6, 2), box_cm=[round(float(x) * 100, 1) for x in (lo[0], -hi[1], lo[2], hi[0], -lo[1], hi[2])])
