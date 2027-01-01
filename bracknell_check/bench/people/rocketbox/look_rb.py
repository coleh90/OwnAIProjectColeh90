"""Pictures in look/, from the FBX files as a game would read them.     python look_rb.py [beside] [moments] [faces]
beside.jpg: three of ours (../r2) and the library's three, same light, same camera, from 1.5 m, 5 m and 10 m; moments.jpg: one step and the whole time of waiting; faces.jpg: from half a metre, and while they blink"""
import json, math, os, sys
import bpy, numpy as np
from mathutils import Matrix, Vector
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); R2 = os.path.join(HERE, '..', 'r2'); OUT = os.path.join(HERE, 'look'); os.makedirs(OUT, exist_ok=True); TMP = os.environ.get('WORK', '/tmp')
def material(name, m, home):
    q = bpy.data.materials.new(name); q.use_nodes = True; T = q.node_tree; b = T.nodes['Principled BSDF']
    def I(p, data=False): n = T.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(os.path.join(home, p)); n.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return n
    c = I(m['picture']); T.links.new(c.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = m['roughness']
    if m.get('extra'): s = T.nodes.new('ShaderNodeSeparateColor'); T.links.new(I(m['extra'], True).outputs[0], s.inputs[0]); T.links.new(s.outputs[1], b.inputs['Roughness'])
    if m.get('normal'):          # green down: turned round for Blender
        s, k, g, w = (T.nodes.new('ShaderNode' + t) for t in ('SeparateColor', 'CombineColor', 'Math', 'NormalMap')); g.operation = 'SUBTRACT'; g.inputs[0].default_value = 1.; T.links.new(I(m['normal'], True).outputs[0], s.inputs[0]); T.links.new(s.outputs[0], k.inputs[0]); T.links.new(s.outputs[1], g.inputs[1]); T.links.new(g.outputs[0], k.inputs[1]); T.links.new(s.outputs[2], k.inputs[2]); T.links.new(k.outputs[0], w.inputs['Color']); T.links.new(w.outputs[0], b.inputs['Normal'])
    if m.get('clip'): g = T.nodes.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = m['clip']; T.links.new(c.outputs[1], g.inputs[0]); T.links.new(g.outputs[0], b.inputs['Alpha']); b.inputs['Specular IOR Level'].default_value = .3
    return q
class One:
    def __init__(s, name, home):
        a0 = set(bpy.data.actions); o0 = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=os.path.join(home, 'out/fbx/SK_Walker_%s.fbx' % name)); new = [o for o in bpy.data.objects if o not in o0]; s.a = next(o for o in new if o.type == 'ARMATURE'); s.o = next(o for o in new if o.type == 'MESH'); s.acts = {x.name.split('|')[-1].split('.')[0]: x for x in bpy.data.actions if x not in a0}; L = {m['name']: m for m in json.load(open(os.path.join(home, 'materials.json')))}
        bpy.context.view_layer.objects.active = s.a; bpy.ops.object.mode_set(mode='EDIT'); [setattr(b, 'use_connect', False) for b in s.a.data.edit_bones]; bpy.ops.object.mode_set(mode='OBJECT')
        for i, m in enumerate(s.o.data.materials): n = m.name.split('.')[0]; s.o.data.materials[i] = material(n, L[n], home)
        s.a.hide_render = s.o.hide_render = True; s.long = {k: int(x.frame_range[1] - x.frame_range[0]) for k, x in s.acts.items()}
    def at(s, what, t, place=(0, 0, 0)):
        x = s.acts[what]; s.a.animation_data.action = x; s.a.animation_data.action_slot = x.slots[0]; bpy.context.scene.frame_set(int(x.frame_range[0]) + int(round(t))); d = bpy.context.evaluated_depsgraph_get(); m = bpy.data.meshes.new_from_object(s.o.evaluated_get(d), preserve_all_data_layers=True, depsgraph=d); m.transform(s.o.matrix_world)
        if max(v.co.z for v in m.vertices) > 10: m.transform(Matrix.Scale(.01, 4))
        o = bpy.data.objects.new('p', m); o.location = place; bpy.context.scene.collection.objects.link(o); return o
def scene(w, h, n=32):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; bg = W.node_tree.nodes['Background']; bg.inputs[0].default_value = (.60, .68, .80, 1); bg.inputs[1].default_value = .9; s = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); s.data.energy = 3.0; s.data.angle = .03; s.rotation_euler = (math.radians(50), 0, math.radians(60)); sc.collection.objects.link(s); m = bpy.data.materials.new('ground'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.33, .33, .32, 1); b.inputs['Roughness'].default_value = .9; g = bpy.data.meshes.new('g'); g.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)]); g.materials.append(m); sc.collection.objects.link(bpy.data.objects.new('g', g))
    c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(c); sc.camera = c; c.data.clip_start = .02; sc.render.engine = 'CYCLES'; sc.cycles.samples = n; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.cycles.transparent_max_bounces = 24; sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .2; return c
def shot(c, a, b, wide, f): c.location = a; c.rotation_euler = (Vector(b) - Vector(a)).to_track_quat('-Z', 'Y').to_euler(); c.data.angle = math.radians(wide); bpy.context.scene.render.filepath = f; bpy.ops.render.render(write_still=True); return Image.open(f).copy()
font = lambda s: next((ImageFont.truetype(p, s) for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf') if os.path.isfile(p)), ImageFont.load_default())
if __name__ == '__main__':
    what = sys.argv[1:] or ['beside', 'moments', 'faces']
    if 'beside' in what:
        W, H = 900, 700; c = scene(W, H); S = Image.new('RGB', (2 * W + 12, 3 * (H + 56) + 70), (246, 246, 244)); d = ImageDraw.Draw(S); sets = [('Ours', [One(n, R2) for n in ('woman_42', 'man_71', 'man_28')], dict(stand=(2, 2, 2), walk=(4, 11, 18))), ("Microsoft's", [One(n, HERE) for n in ('rb_woman_40', 'rb_man_60', 'rb_man_35')], dict(stand=(5, 5, 90), walk=(31, 17, 3)))]
        for r, (t, mv, y, cam) in enumerate((('from 1.5 m', 'stand', .62, ((1.95, 0, 1.58), (0, 0, 1.40), 50)), ('from 5 m', 'stand', .80, ((4.9, 1., 1.60), (0, 0, .90), 31)), ('walking, from 10 m', 'walk', 1., ((8.2, 6., 1.65), (0, 0, .90), 18)))):
            d.text((24, 78 + r * (H + 56)), t, font=font(32), fill=(90, 90, 90))
            for k, (name, P, at) in enumerate(sets): L = [p.at(mv, at[mv][i], (-.10 if i == 1 and not r else 0, y * (1 - i), 0)) for i, p in enumerate(P)]; S.paste(shot(c, *cam, os.path.join(TMP, 'rb_shot.jpg')), (k * (W + 12), 120 + r * (H + 56))); d.text((k * (W + 12) + 24, 12), name, font=font(44), fill=(30, 30, 30)); [bpy.data.objects.remove(o) for o in L]
        S.save(os.path.join(OUT, 'beside.jpg'), quality=90)
    if 'moments' in what:
        c = scene(1900, 480, 20); I = []
        for n, k in (('rb_woman_40', 'walk'), ('rb_man_35', 'walk'), ('rb_woman_40', 'stand'), ('rb_man_60', 'stand')):
            p = One(n, HERE); N = p.long[k]; L = [p.at(k, N * i / 9, ((i - 4) * .98, 0, 0) if k == 'walk' else (0, (i - 4) * .98, 0)) for i in range(9)]; I.append(shot(c, (0, -11, 1.25) if k == 'walk' else (11, 0, 1.25), (0, 0, .93), 44, os.path.join(TMP, 'rb_shot.jpg'))); [bpy.data.objects.remove(o) for o in L]
        S = Image.new('RGB', (1900, 480 * len(I))); [S.paste(i, (0, 480 * j)) for j, i in enumerate(I)]; S.save(os.path.join(OUT, 'moments.jpg'), quality=88)
    if 'faces' in what:
        c = scene(520, 520, 24); I = []
        for n, t in (('rb_woman_40', (20, 33)), ('rb_man_60', (50, 63)), ('rb_man_35', (50, 63))):
            p = One(n, HERE)
            for f in t: o = p.at('stand', f); B = lambda b: np.array((p.a.matrix_world @ p.a.pose.bones['Bip01 ' + b].matrix).translation); nose = B('MNose'); d = nose - B('Head'); d[2] = 0; d /= np.linalg.norm(d); I.append(shot(c, nose + d * .55 + [0, 0, .03], nose + [0, 0, .02], 26, os.path.join(TMP, 'rb_shot.jpg'))); bpy.data.objects.remove(o)
        S = Image.new('RGB', (520 * len(I), 520)); [S.paste(i, (520 * k, 0)) for k, i in enumerate(I)]; S.resize((2100, 350), Image.LANCZOS).save(os.path.join(OUT, 'faces.jpg'), quality=91)
    print(sorted(os.listdir(OUT)))
