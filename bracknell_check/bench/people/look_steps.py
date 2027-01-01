"""Coming to a stand and setting off in pictures (job 47): a figure's own FBX file, moved along as the game does it, every eighth of the movement beside the one before.     python look_steps.py <name> <picture.jpg> [stop|go|both] [--size 1800]
On top: so that they don't cover each other, each is put GAP metres further than he is; the white lines on the ground are .5 m apart and move with him, so a foot that stands keeps its place between two lines."""
import math, os, sys
import bpy, numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); A = [a for a in sys.argv[1:] if not a.startswith('--')]; name, pic = A[:2]; what = A[2] if len(A) > 2 and A[2] in ('stop', 'go') else 'both'; W = int(sys.argv[sys.argv.index('--size') + 1]) if '--size' in sys.argv else 1800; D_ = os.path.join(HERE, 'rocketbox' if name.startswith('rb_') else 'r2'); GAP = .62; N = 9
import json; J = json.load(open(os.path.join(D_, 'out/fbx/walk.json')))[name]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; bpy.ops.import_scene.fbx(filepath=os.path.join(D_, 'out/fbx/SK_Walker_%s.fbx' % name)); a = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); o = next(q for q in bpy.data.objects if q.type == 'MESH')
bpy.context.view_layer.objects.active = a; bpy.ops.object.mode_set(mode='EDIT')
for b in a.data.edit_bones: b.use_connect = False
bpy.ops.object.mode_set(mode='OBJECT'); act = {k: x for x in bpy.data.actions for k in ('walk', 'stand', 'stop', 'go') if '|%s|' % k in x.name or x.name.split('|')[-1].split('.')[0] == k}
def plain(n, c, r=.7): m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; return m
def paint(m):
    n = m.name.split('.')[0].replace('person_', ''); P = os.path.join(D_, 'pictures'); f = next((os.path.join(P, q) for q in sorted(os.listdir(P)) if q.startswith(n + '_colour') or q.startswith(n + '.') or q.startswith(n + '_hair.') or (n.endswith('_hair') and q.startswith(n))), None); q = plain('p_' + n, (.5, .5, .5)); T = q.node_tree; b = T.nodes['Principled BSDF']
    if f:
        c = T.nodes.new('ShaderNodeTexImage'); c.image = bpy.data.images.load(f); T.links.new(c.outputs[0], b.inputs['Base Color'])
        if n.endswith('_hair'): g = T.nodes.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .4; T.links.new(c.outputs[1], g.inputs[0]); T.links.new(g.outputs[0], b.inputs['Alpha'])
    return q
M = [paint(m) for m in o.data.materials]; k = .01 if max(o.dimensions) > 10 else 1.
def still(kind, u, at):
    x = act[kind]; a.animation_data.action = x
    if len(x.slots): a.animation_data.action_slot = x.slots[0]
    f0, f1 = x.frame_range; f = f0 + u * (f1 - f0); sc.frame_set(int(f), subframe=f - int(f)); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = bpy.data.meshes.new_from_object(e); m.transform(Matrix.Translation(Vector(at)) @ Matrix.Scale(k if max(v.co.length for v in list(m.vertices)[:50]) * e.matrix_world.to_scale()[0] > 10 else 1., 4) @ e.matrix_world); [m.materials.__setitem__(j, q) for j, q in enumerate(M)]; q = bpy.data.objects.new('still', m); sc.collection.objects.link(q); return q
rows = [what] if what != 'both' else ['stop', 'go']; wide = 0
def line(x, y0, y1, mat): m = bpy.data.meshes.new('l'); m.from_pydata([(x - .008, y0, .002), (x + .008, y0, .002), (x + .008, y1, .002), (x - .008, y1, .002)], [], [(0, 1, 2, 3)]); m.materials.append(mat); sc.collection.objects.link(bpy.data.objects.new('l', m))
white = plain('white', (.9, .9, .9))
for r, kind in enumerate(rows):
    D = J['moves'][kind]['pace'] * .4; y = 2.4 * r
    for i in range(N):
        u = i / (N - 1); x = D * (2 * u - u * u) if kind == 'stop' else D * u * u; at = i * (GAP + .12); still(kind, u, (at + x - D / 2, y, 0)); wide = max(wide, at)
        for j in (-.5, 0., .5): line(at + j * .5 - D / 2, y - .45, y + .45, white)
o.hide_render = True; a.hide_render = True
g = bpy.data.meshes.new('g'); g.from_pydata([(-40, -40, 0), (40, -40, 0), (40, 40, 0), (-40, 40, 0)], [], [(0, 1, 2, 3)]); g.materials.append(plain('ground', (.30, .30, .29), .9)); sc.collection.objects.link(bpy.data.objects.new('g', g)); w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.62, .69, .80, 1); bg.inputs[1].default_value = 1.; s = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); s.data.energy = 2.6; s.data.angle = .05; s.rotation_euler = (math.radians(40), 0, math.radians(25)); sc.collection.objects.link(s)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = wide + 1.5; up = math.radians(14 if len(rows) == 1 else 40); c = Vector((wide / 2, 1.2 * (len(rows) - 1), .85)); cam.location = c + Vector((0, -math.cos(up), math.sin(up))) * 20; cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.resolution_x = W; sc.render.resolution_y = int(W * (2.15 if len(rows) == 1 else 3.7) / (wide + 1.5)); sc.render.engine = 'CYCLES'; sc.cycles.samples = 12; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.cycles.transparent_max_bounces = 16; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 88; sc.view_settings.view_transform = 'AgX'; sc.render.filepath = os.path.abspath(pic); bpy.ops.render.render(write_still=True)
