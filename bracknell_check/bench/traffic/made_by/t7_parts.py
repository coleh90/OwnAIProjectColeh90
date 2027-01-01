"""t7: the traffic's own parts as FBX, in each kind's own car axes (so an instance takes the body's transform as it is):
   SM_Traffic_driver<0..2>_<kind>: a seated driver on the right-hand seat, quiet and dark (plain clothes, no face), under 3,000 triangles
   SM_Traffic_glow_<kind>: two pale discs on the headlamps and two red ones on the rear lamps (unlit material; shown after dark only)
Out: out/traffic_parts/*.fbx + traffic_parts.json.   Sizes of the figure: ASSUMED (an adult of about 1.75 m seated; no measurement).
Run: /home/claude/bracknell/q.sh 5 trparts /home/claude/westway/venv/bin/python -I scripts/t7_parts.py"""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import tcommon as T
import bpy, bmesh
from mathutils import Vector, Matrix
OUT = T.OUT + '/traffic_parts'; os.makedirs(OUT, exist_ok=True)
K = json.load(open(T.ROOT + '/../cars/out/unreal_drive/drive_kinds.json'))['kinds']
MATS = dict(tr_skin_a=dict(colour=[.30, .19, .14], rough=.75), tr_skin_b=dict(colour=[.12, .075, .055], rough=.75), tr_cloth_navy=dict(colour=[.012, .015, .028], rough=.9), tr_cloth_grey=dict(colour=[.06, .062, .065], rough=.9), tr_cloth_black=dict(colour=[.008, .008, .009], rough=.9),
            tr_hair_dark=dict(colour=[.012, .009, .007], rough=.8), tr_hair_grey=dict(colour=[.16, .155, .15], rough=.8), tr_glow_white=dict(colour=[1.0, .93, .80], glow=18.0), tr_glow_red=dict(colour=[1.0, .03, .02], glow=5.0))
VAR = [dict(skin='tr_skin_a', cloth='tr_cloth_navy', hair='tr_hair_dark', sh=19.0, head=1.0, up=0.0), dict(skin='tr_skin_a', cloth='tr_cloth_grey', hair='tr_hair_grey', sh=20.5, head=1.03, up=-2.5), dict(skin='tr_skin_b', cloth='tr_cloth_black', hair='tr_hair_dark', sh=18.0, head=.97, up=1.5)]
def mat(n):
    m = bpy.data.materials.get(n)
    if m is None:
        m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes.get('Principled BSDF'); q = MATS[n]; b.inputs['Base Color'].default_value = (*q['colour'], 1); b.inputs['Roughness'].default_value = q.get('rough', .8)
        if q.get('glow'): b.inputs['Emission Color'].default_value = (*q['colour'], 1); b.inputs['Emission Strength'].default_value = q['glow']
    return m
class Mesh:
    def __init__(s): s.bm = bmesh.new(); s.mats = []
    def mi(s, n):
        if n not in s.mats: s.mats.append(n)
        return s.mats.index(n)
    def ball(s, c, r, m, seg=12, ring=8, split=None):
        """ellipsoid; split = (material, function(point relative to the centre, unit) -> True): faces that get the other material (hair)"""
        g = bmesh.ops.create_uvsphere(s.bm, u_segments=seg, v_segments=ring, radius=1.0); vs = g['verts']; fs = {f for v in vs for f in v.link_faces}
        for f in fs:
            cc = f.calc_center_median(); f.material_index = s.mi(split[0]) if split and split[1](cc) else s.mi(m); f.smooth = True
        for v in vs: v.co = Vector((c[0] + v.co.x * r[0], c[1] + v.co.y * r[1], c[2] + v.co.z * r[2]))
    def limb(s, a, b, ra, rb, m, seg=8):
        a = Vector(a); b = Vector(b); d = b - a; L = d.length; g = bmesh.ops.create_cone(s.bm, cap_ends=True, segments=seg, radius1=ra, radius2=rb, depth=L); vs = g['verts']; M = Matrix.Translation((a + b) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        for f in {f for v in vs for f in v.link_faces}: f.material_index = s.mi(m); f.smooth = True
        bmesh.ops.transform(s.bm, matrix=M, verts=vs)
    def disc(s, c, r, m, nx):
        g = bmesh.ops.create_circle(s.bm, cap_ends=True, segments=12, radius=r); vs = g['verts']; M = Matrix.Translation(Vector(c)) @ Vector((nx, 0, 0)).to_track_quat('Z', 'Y').to_matrix().to_4x4()
        for f in {f for v in vs for f in v.link_faces}: f.material_index = s.mi(m)
        bmesh.ops.transform(s.bm, matrix=M, verts=vs)
    def obj(s, name):
        bmesh.ops.triangulate(s.bm, faces=s.bm.faces[:])
        for v in s.bm.verts: v.co = Vector((v.co.x / 100.0, -v.co.y / 100.0, v.co.z / 100.0))          # car cm (x forward, y driver's side, z up) -> the files' metres (y turned round, as the car parts)
        bmesh.ops.reverse_faces(s.bm, faces=s.bm.faces[:]); me = bpy.data.meshes.new(name); s.bm.to_mesh(me); s.bm.free()
        for n in s.mats: me.materials.append(mat(n))
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def driver(k, v):
    q = K[k]; V = VAR[v]; e = q['eye']; st = q['steering']['middle']; M = Mesh(); y = e[1]; hs = V['head']; up = V['up']
    hc = (e[0] - 9.0, y, e[2] + 1.5 + up); M.ball(hc, (10.2 * hs, 8.0 * hs, 11.6 * hs), V['skin'], split=(V['hair'], lambda c: c.z > .25 + .9 * c.x))          # hair: top and back of the head
    sh = (e[0] - 15.0, y, e[2] - 23.0 + up); hip = (e[0] - 3.0, y, e[2] - 70.0); M.limb((sh[0] + 1, y, sh[2] + 2), (hc[0] + 1, y, hc[2] - 9.0), 5.2, 4.8, V['skin'])          # neck
    # trunk: three flattened balls (hips, chest, shoulders), reclined
    for c, r in (((hip[0], y, hip[2] + 6), (12.5, 17.5, 13.0)), ((e[0] - 9.5, y, e[2] - 47.0 + up * .5), (11.5, 17.0, 17.0)), ((sh[0] + 1.5, y, sh[2] - 6.0), (10.5, V['sh'] + 1.5, 10.5))): M.ball(c, r, V['cloth'], seg=10, ring=6)
    for sd in (-1.0, 1.0):
        s0 = (sh[0] + 1.0, y + sd * V['sh'], sh[2] - 3.0); hand = (st[0] - 3.0, st[1] + sd * 16.0, st[2] + 5.0); el = ((s0[0] + hand[0]) / 2 - 2.0, y + sd * (V['sh'] + 5.0), min(s0[2], hand[2]) - 11.0)
        M.limb(s0, el, 5.6, 4.6, V['cloth']); M.limb(el, hand, 4.5, 3.6, V['cloth']); M.ball(hand, (4.6, 4.0, 4.6), V['skin'], seg=8, ring=5)
        kn = (hip[0] + 42.0, y + sd * 13.0, hip[2] + 7.0); M.limb((hip[0] + 2, y + sd * 9.5, hip[2] + 1.0), kn, 8.2, 6.2, V['cloth'])          # thighs (dark trousers: the same cloth)
    return M.obj('SM_Traffic_driver%d_%s' % (v, k))
def glow(k):
    q = K[k]; f = q['lamps']['front']; r = q['lamps']['rear']; M = Mesh()
    for sd in (-1.0, 1.0): M.disc((f[0] + 1.2, f[1] * sd, f[2]), 6.5, 'tr_glow_white', 1.0); M.disc((r[0] - 1.2, r[1] * sd, r[2]), 5.0, 'tr_glow_red', -1.0)
    return M.obj('SM_Traffic_glow_%s' % k)
def export(o):
    for x in bpy.context.scene.objects: x.select_set(x is o)
    bpy.context.view_layer.objects.active = o; p = OUT + '/' + o.name + '.fbx'
    bpy.ops.export_scene.fbx(filepath=p, use_selection=True, object_types={'MESH'}, apply_scale_options='FBX_SCALE_UNITS', axis_forward='-Z', axis_up='Y', mesh_smooth_type='FACE', use_tspace=False, colors_type='LINEAR', use_mesh_modifiers=False, add_leaf_bones=False, bake_anim=False, path_mode='AUTO')
    return len(o.data.polygons)
if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); P = {}
    for k in K:
        for v in range(len(VAR)): o = driver(k, v); P[o.name] = dict(file=o.name + '.fbx', triangles=export(o), materials=[m.name for m in o.data.materials])
        o = glow(k); P[o.name] = dict(file=o.name + '.fbx', triangles=export(o), materials=[m.name for m in o.data.materials])
    json.dump(dict(note='car axes as the driving car\'s parts (nose +x, driver -y in the files, metres); materials: plain colours (linear), glow = unlit and shining', materials=MATS, parts=P), open(OUT + '/traffic_parts.json', 'w'), indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=T.WORK + '/traffic_parts.blend'); print('parts', len(P), 'driver triangles', P['SM_Traffic_driver0_hatch']['triangles'], 'glow', P['SM_Traffic_glow_hatch']['triangles'])
