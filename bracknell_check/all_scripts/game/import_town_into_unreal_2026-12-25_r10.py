"""BRACKNELL HOUSES AND PLACES, tenth version (r10), Claude, 25 Dec 2026.  Imports one houses set (shell meshes per 250 m tile, gardens, streets and verges, the kit parts, pictures) into Unreal 5.8 and makes test levels.
Makes NEW assets only, inside DEST and TESTS.  Never opens, changes or saves an existing map.  To undo: open another map, delete those two folders.
Map frame: x_ue_cm = (E - 488000) * 100, y_ue_cm = (168000 - N) * 100, z = metres above Ordnance Datum * 100."""
import csv
import json
import math
import os
import re
import time
import unreal

# ------------------------------------------------------------------ settings
DRY_RUN = True                                   # True: list what would be made and change nothing
TAG = 'town19'
TILES = ()                                       # every tile of the set
RESUME = False                                   # True: DEST may already hold finished assets; they are kept and only the missing ones are made
TEST_TILE = 'SM_Houses_E488250_N168000'          # the tile of the test level; bracknell_r6.visit('college') changes it
SPILL = {'SM_GarthInside': (5000.0, 5000.0, 30000.0, 40000.0), 'SM_MartinsHeron_Platforms': (10000.0, 5000.0, 30000.0, 30000.0), 'SM_Subways_E485750_N168500': (5000.0, 5000.0, 30000.0, 40000.0), 'SM_MeadowValeInside': (12000.0, 12000.0, 40000.0, 40000.0), 'SM_Houses_E487500_N166000': (5000.0, 5000.0, 47800.0, 30000.0), 'SM_Houses_E487000_N167500': (5000.0, 5000.0, 30000.0, 34000.0), 'SM_Houses_E487000_N169000': (5000.0, 5000.0, 30900.0, 32300.0), 'SM_Houses_E487000_N169250': (8800.0, 5000.0, 30000.0, 33500.0)}          # tiles that hold a hand-made place reaching over their own square: (west, south, east, north) limits in cm
NEAR = ('SM_Houses_E488000_N168000', 'SM_Houses_E488000_N168250', 'SM_Houses_E488250_N168250')          # other tiles that stand beside it in the test level
STREET = (22330.0, -20670.0, 8006.0, 9.9, -22.1)   # look('street'): x, y, height of the ground (None: from the nearest door), pitch, yaw
DEST = '/Game/Bracknell_v3/Houses/Houses_%s_20261225' % TAG
TESTS = '/Game/Bracknell_v3/Tests/Houses_%s_20261225' % TAG
TREES = '/Game/Bracknell_v3/Trees/Trees_v2b_20261224/Meshes'          # '' leaves the trees out
LEVEL = TESTS + '/L_Town'
NO_BASE = False                                  # True: bring in every part again instead of taking the ones that did not change from the earlier set
_SH = {}
TREES3 = '/Game/Bracknell_v3/Trees/Trees_v3_special_20261225/Meshes'          # yews, cedar, purple maples and so on
SKY_INDOORS = 0.10
GLOW, GLOW_SCALE, TWO_SIDED = {}, 0.35, set()          # from tiles.json: lamps that shine themselves, thin things that show from both sides
LAMPS = 0.10                                     # the lamps' lumens times this: the level's sun is 10, not the real 50,000, and eyes get used to a room
WHITE_LIMIT = 0.72                               # no wall is whiter than this: sunlit white came out as a blank sheet (the college, 25 Dec)
SUN_BEARING, SUN_ELEVATION, SUN_INTENSITY, SKY_INTENSITY, EXPOSURE_BIAS = 200.0, 38.0, 10.0, 3.8, 0.5
GROUND_LIGHT = (0.24, 0.23, 0.21)                # light coming back from the ground: without it everything in shade was nearly black (found 25 Dec, 07:42)
CLOUDS = True
WHO = 'town r10'
SEE_THROUGH = ('st_glass', 'ci_pane', 'mi_glassware', 'mi_pane', 'bu_glass', 'sf_glass', 'k_glass', 'k_glass_door', 'glass_clear', 'cr_glass', 'cr_glass_dark', 'cr_lens', 'cr_lens_red', 'cr_lens_amber')          # glass with something behind it; glass drawn on a plain wall stays a dark mirror
VARIATION, VARIATION_SIZE_CM = 0.07, 420.0           # slow light and dark patches over the repeating pictures

# ------------------------------------------------------------------ checks and reports (the same block is in every _r2 script)
EAL = unreal.EditorAssetLibrary
WARN, REPORT = [], []
PROJECT = os.path.normpath(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))


def say(msg):
    REPORT.append(str(msg)); print(msg)


def warn(msg):
    WARN.append(str(msg)); REPORT.append('WARNING ' + str(msg)); unreal.log_warning('%s: %s' % (WHO, msg))


def setp(obj, name, value):
    """set_editor_property that warns instead of stopping.  Leaves a value alone that is already right (each change to a picture or a mesh makes the editor build it again)."""
    try:
        if name in KEEP_IF_SAME and obj.get_editor_property(name) == value:
            return True
        obj.set_editor_property(name, value)
        return True
    except Exception as e:
        warn('could not set %s on %s: %s' % (name, obj.get_class().get_name() if hasattr(obj, 'get_class') else type(obj).__name__, str(e)[:120]))
        return False


KEEP_IF_SAME = ('srgb', 'compression_settings', 'flip_green_channel')


def enum(cls_name, *members):
    """First enum member that exists, or None with a warning."""
    cls = getattr(unreal, cls_name, None)
    for m in members:
        if cls is not None and hasattr(cls, m):
            return getattr(cls, m)
    warn('no %s.%s in this engine' % (cls_name, '/'.join(members)))
    return None


def unsaved():
    """Names of every map and asset with unsaved changes."""
    LS = unreal.EditorLoadingAndSavingUtils
    return [str(p.get_name()) for p in list(LS.get_dirty_map_packages()) + list(LS.get_dirty_content_packages())]


def stop_if_unsaved(mine):
    """Stops if anything has unsaved changes.  mine = this script's own folder: what is unsaved in there was left half-made by an earlier run."""
    d = unsaved(); ours = [p for p in d if p.startswith(mine + '/')]; rest = [p for p in d if p not in ours]
    if d:
        raise RuntimeError('%s: stopped, nothing was done.%s%s' % (WHO, '\nThese have unsaved changes; save or discard them first:\n  ' + '\n  '.join(rest[:20]) if rest else '',
                           '\nThese were left half-made by an earlier run; delete them in the Content Browser, do not save them:\n  ' + '\n  '.join(ours[:20]) if ours else ''))


def make_folder(folder):
    """A new content folder, made before anything goes in, so that listing it works while its assets are still unsaved."""
    if not EAL.does_directory_exist(folder):
        EAL.make_directory(folder)


def assets_in(folder):
    """Paths of every asset under a folder, saved or not."""
    if not EAL.does_directory_exist(folder):
        return []
    return sorted(str(a).split('.')[0] for a in EAL.list_assets(folder, recursive=True))


def fbx_options(combine):
    """Everything that decides size, direction and extra assets is set here, so that nothing depends on what the editor's import window was last used for.
    The files are in metres (unit written in the file) with a -90 degree turn on the object: convert_scene_unit is what the older importer needs to get the size right,
    transform_vertex_to_absolute is what 5.8's own importer (Interchange) needs.  Both on is right for either."""
    ui = unreal.FbxImportUI()
    for k, v in (('import_mesh', True), ('import_as_skeletal', False), ('import_materials', False), ('import_textures', False), ('import_animations', False),
                 ('create_physics_asset', False), ('automated_import_should_detect_type', False), ('mesh_type_to_import', unreal.FBXImportType.FBXIT_STATIC_MESH)):
        setp(ui, k, v)
    d = ui.get_editor_property('static_mesh_import_data')
    for k, v in (('convert_scene', True), ('convert_scene_unit', True), ('force_front_x_axis', False), ('transform_vertex_to_absolute', True), ('bake_pivot_in_vertex', False),
                 ('import_uniform_scale', 1.0), ('combine_meshes', combine), ('auto_generate_collision', False), ('generate_lightmap_u_vs', False), ('remove_degenerates', False),
                 ('build_nanite', False), ('vertex_color_import_option', unreal.VertexColorImportOption.REPLACE), ('normal_import_method', unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)):
        setp(d, k, v)
    for k in ('convert_scene', 'convert_scene_unit', 'transform_vertex_to_absolute'):
        if d.get_editor_property(k) is not True:
            raise RuntimeError('%s: stopped, the import setting %s cannot be switched on; tell Claude' % (WHO, k))
    return ui


def import_fbx(path, folder, name, ui):
    """Imports one FBX.  Returns the paths of the new meshes.  With a name: exactly one mesh is expected, and it is renamed if it came in under another name
    (5.8's importer ignores destination_name)."""
    make_folder(folder); before = set(assets_in(folder))
    t = unreal.AssetImportTask()
    t.filename = os.path.normpath(path); t.destination_path = folder
    if name:
        t.destination_name = name
    t.automated = True; t.save = False; t.replace_existing = False; t.options = ui
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    new = [p for p in assets_in(folder) if p not in before] or sorted({str(p).split('.')[0] for p in t.get_editor_property('imported_object_paths')} - before)
    meshes = [p for p in new if isinstance(unreal.load_asset(p), unreal.StaticMesh)]
    other = [p for p in new if p not in meshes]
    if other:
        warn('the importer also made %d things that are not meshes; they are in the same new folder and do no harm: %s' % (len(other), other[:5]))
        for p in other:
            EAL.save_asset(p)                                 # or the next script would stop because of them
    if not meshes:
        raise RuntimeError('%s: stopped, nothing came in from %s' % (WHO, path))
    if name and meshes != [folder + '/' + name]:
        if len(meshes) == 1 and EAL.rename_asset(meshes[0], folder + '/' + name):
            say('%s: %s was renamed to %s' % (WHO, meshes[0], name)); meshes = [folder + '/' + name]
        else:
            raise RuntimeError('%s: stopped, expected one mesh %s, got %s' % (WHO, name, meshes[:5]))
    return meshes


def set_nanite(sm, on, shape=None, full_fallback=False, precision=4):
    """One Nanite build with the final settings (the import itself makes none)."""
    ns = sm.get_editor_property('nanite_settings').copy()
    ns.enabled = bool(on)
    if on:
        setp(ns, 'position_precision', precision)                     # 1/16 cm; left to itself the editor rounds a 250 m tile so coarsely that window bars go wavy
    if on and shape is not None:
        setp(ns, 'shape_preservation', shape)
    if on and full_fallback:                                  # small meshes: keep every triangle in the stand-in mesh too, which collision and ray tracing use
        t = enum('NaniteFallbackTarget', 'PERCENT_TRIANGLES')
        if t is not None:
            setp(ns, 'fallback_target', t); setp(ns, 'fallback_percent_triangles', 1.0)
    unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).set_nanite_settings(sm, ns, apply_changes=True)


def triangles(sm):
    """Triangles in the Nanite mesh, or in the ordinary mesh where Nanite is off.  (get_num_triangles(0) on a Nanite mesh counts its reduced stand-in.)"""
    n = sm.get_num_nanite_triangles() if hasattr(sm, 'get_num_nanite_triangles') else 0
    return n or sm.get_num_triangles(0)


def finish_material(mat, path, uses):
    """Switches on the usages (or the editor would do it later and leave the material unsaved), compiles, prints compile errors, saves."""
    MEL = unreal.MaterialEditingLibrary
    for u in uses:
        e = enum('MaterialUsage', u)
        if e is None:
            continue
        try:
            MEL.set_base_material_usage(mat, e, True) if hasattr(MEL, 'set_base_material_usage') else MEL.set_material_usage(mat, e)
        except Exception as x:
            warn('usage %s on %s: %s' % (u, path, str(x)[:80]))
    for err in list(MEL.recompile_material(mat) or [])[:5]:
        warn('%s does not compile: %s' % (path.split('/')[-1], str(err)[:300]))
    EAL.save_asset(path, only_if_is_dirty=False)


def write_report(name):
    """A new text file in <project>/Saved/Claude_2026-12-24/, so the result can be read even if the window or the connection is gone."""
    try:
        folder = os.path.join(PROJECT, 'Saved', 'Claude_2026-12-24'); os.makedirs(folder, exist_ok=True)
        p = os.path.join(folder, '%s_%s.txt' % (name, time.strftime('%Y%m%d_%H%M%S')))
        with open(p, 'w', encoding='utf-8') as f:
            f.write('\n'.join(REPORT) + '\n')
        print('%s: report written to %s' % (WHO, p))
    except Exception as e:
        print('%s: no report file: %s' % (WHO, str(e)[:120]))


def with_report(name):
    """Wraps a step so that its report file is written whether it finishes or stops."""
    def wrap(step):
        def run():
            del REPORT[:]; del WARN[:]
            try:
                return step()
            except Exception as e:
                REPORT.append('STOPPED: %s' % e)
                raise
            finally:
                write_report(name)
        run.__doc__ = step.__doc__
        return run
    return wrap


def leftovers(folder):
    """Saves nothing; names what this run left unsaved."""
    d = unsaved()
    if d:
        warn('unsaved at the end: %s' % d[:10])

FAR = ()                                         # squares round the place that only show homes, ground and trees
SRC = os.path.join(PROJECT, 'Data', 'Incoming', 'Claude_2026-12-24', 'houses_r8', 'unreal_%s' % TAG)
AT = unreal.AssetToolsHelpers.get_asset_tools()
ELL = unreal.EditorLevelLibrary                  # marked deprecated in 5.8, but these calls ran in this project's 5.8.4 on 13 December
MEL = unreal.MaterialEditingLibrary


def have(path):
    return EAL.does_asset_exist(path)


def read_json():
    jf = os.path.join(SRC, 'tiles.json')
    if not os.path.isfile(jf):
        raise RuntimeError('%s: missing %s' % (WHO, jf))
    with open(jf, encoding='utf-8') as f:
        return json.load(f)


# ------------------------------------------------------------------ material helpers (pin names asked from the editor; from the tree script)
def _out(e, name=''):
    names = [str(n) for n in MEL.get_material_expression_output_names(e)]
    if name == '':
        return names[0] if names else ''
    for n in names:
        if n.lower() == name.lower():
            return n
    warn('no output %s on %s %s' % (name, e.get_class().get_name(), names))
    return name


def _in(e, name):
    names = [str(n) for n in MEL.get_material_expression_input_names(e)]
    for n in names:
        if n.lower() == name.lower():
            return n
    warn('no input %s on %s %s' % (name, e.get_class().get_name(), names))
    return name


def wire(src, dst, pin, src_out=''):
    if not MEL.connect_material_expressions(src, _out(src, src_out), dst, _in(dst, pin)):
        warn('connect failed %s -> %s.%s' % (src.get_class().get_name(), dst.get_class().get_name(), pin))


def to_property(e, prop_name, src_out=''):
    prop = enum('MaterialProperty', prop_name)
    if prop is not None and MEL.connect_material_property(e, _out(e, src_out), prop) is False:
        warn('connect_material_property failed for ' + prop_name)


def node(mat, cls_name, x, y, **props):
    n = MEL.create_material_expression(mat, getattr(unreal, cls_name), x, y)
    for k, v in props.items():
        setp(n, k, v)
    return n


def scalar(mat, name, val, x, y):
    return node(mat, 'MaterialExpressionScalarParameter', x, y, parameter_name=name, default_value=float(val))


def vector(mat, name, rgb, x, y):
    return node(mat, 'MaterialExpressionVectorParameter', x, y, parameter_name=name, default_value=unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))


def build_parent():
    """colour parameter, darkened or lightened a little by vertex colour red (the house value).  Same sums as the original; every wire is checked."""
    path = DEST + '/Materials/M_House_Plain'
    if have(path):
        return unreal.load_asset(path)
    mat = AT.create_asset('M_House_Plain', DEST + '/Materials', unreal.Material, unreal.MaterialFactoryNew())
    col = vector(mat, 'Colour', (0.5, 0.5, 0.5), -600, 0); rough = scalar(mat, 'Roughness', 0.85, -600, 300)
    vc = node(mat, 'MaterialExpressionVertexColor', -900, 150); amt = scalar(mat, 'ShadeAmount', 0.36, -900, 350); k = node(mat, 'MaterialExpressionConstant', -900, 450, r=0.82)
    mul = node(mat, 'MaterialExpressionMultiply', -700, 200); wire(vc, mul, 'A', 'R'); wire(amt, mul, 'B')
    add = node(mat, 'MaterialExpressionAdd', -550, 200); wire(mul, add, 'A'); wire(k, add, 'B')
    out = node(mat, 'MaterialExpressionMultiply', -300, 0); wire(col, out, 'A', 'RGB'); wire(add, out, 'B')
    met = scalar(mat, 'Metallic', 0.0, -600, 420); spe = scalar(mat, 'Specular', 0.5, -600, 520); emi = scalar(mat, 'Glow', 0.0, -600, 620); sky = scalar(mat, 'Sky', 1.0, -600, 720); to_property(sky, 'MP_AMBIENT_OCCLUSION')
    gl = node(mat, 'MaterialExpressionMultiply', -300, 500); wire(col, gl, 'A', 'RGB'); wire(emi, gl, 'B')
    to_property(out, 'MP_BASE_COLOR'); to_property(rough, 'MP_ROUGHNESS'); to_property(met, 'MP_METALLIC'); to_property(spe, 'MP_SPECULAR'); to_property(gl, 'MP_EMISSIVE_COLOR')
    finish_material(mat, path, ('MATUSAGE_NANITE', 'MATUSAGE_INSTANCED_STATIC_MESHES'))
    return mat


def build_glass():
    """glass you can see through: clear straight on, a mirror of the sky at a flat angle"""
    path = DEST + '/Materials/M_House_Glass'
    if have(path):
        return unreal.load_asset(path)
    mat = AT.create_asset('M_House_Glass', DEST + '/Materials', unreal.Material, unreal.MaterialFactoryNew())
    setp(mat, 'blend_mode', enum('BlendMode', 'BLEND_TRANSLUCENT')); setp(mat, 'translucency_lighting_mode', enum('TranslucencyLightingMode', 'TLM_SURFACE_PER_PIXEL_LIGHTING', 'TLM_SURFACE')); setp(mat, 'screen_space_reflections', True)
    col = vector(mat, 'Colour', (0.012, 0.016, 0.016), -700, 0); rough = scalar(mat, 'Roughness', 0.04, -700, 200); spe = scalar(mat, 'Specular', 1.0, -700, 300); lo = scalar(mat, 'Clear', 0.20, -900, 400); hi = scalar(mat, 'Edge', 0.92, -900, 500)
    fr = node(mat, 'MaterialExpressionFresnel', -900, 600, exponent=4.0, base_reflect_fraction=0.04); mix = node(mat, 'MaterialExpressionLinearInterpolate', -600, 500); wire(lo, mix, 'A'); wire(hi, mix, 'B'); wire(fr, mix, 'Alpha')
    to_property(col, 'MP_BASE_COLOR', 'RGB'); to_property(rough, 'MP_ROUGHNESS'); to_property(spe, 'MP_SPECULAR'); to_property(mix, 'MP_OPACITY')
    finish_material(mat, path, ('MATUSAGE_INSTANCED_STATIC_MESHES',))
    return mat


def build_paint():
    """car paint: a colour with fine metal in it under a clear varnish"""
    path = DEST + '/Materials/M_Car_Paint'
    if have(path):
        return unreal.load_asset(path)
    mat = AT.create_asset('M_Car_Paint', DEST + '/Materials', unreal.Material, unreal.MaterialFactoryNew())
    setp(mat, 'shading_model', enum('MaterialShadingModel', 'MSM_CLEAR_COAT'))
    col = vector(mat, 'Colour', (0.2, 0.2, 0.2), -700, 0); rough = scalar(mat, 'Roughness', 0.42, -700, 200); met = scalar(mat, 'Metallic', 0.35, -700, 300)          # Unreal's Python has no name for the varnish inputs; left open they mean a full clear varnish, almost smooth
    to_property(col, 'MP_BASE_COLOR', 'RGB'); to_property(rough, 'MP_ROUGHNESS'); to_property(met, 'MP_METALLIC')
    finish_material(mat, path, ('MATUSAGE_NANITE', 'MATUSAGE_INSTANCED_STATIC_MESHES'))
    return mat


CLEAR = set()                                    # material names that are see-through: parts with one of them are made without Nanite


LEAF = ('float n = sin(WP.x * 0.31 + 1.7 * sin(WP.z * 0.23)) * sin(WP.y * 0.29 + WP.z * 0.37);'          # patches of about 20 cm: a leaf or a shoot
        ' return C * (0.90 + 0.20 * R) * (1.0 + 0.10 * n);')                                             # and each plant a little lighter or darker


def build_leaf_parent():
    path = DEST + '/Materials/M_Garden_Leaf'
    if have(path):
        return unreal.load_asset(path)
    mat = AT.create_asset('M_Garden_Leaf', DEST + '/Materials', unreal.Material, unreal.MaterialFactoryNew())
    setp(mat, 'two_sided', True)
    sm = enum('MaterialShadingModel', 'MSM_TWO_SIDED_FOLIAGE')
    if sm is not None:
        setp(mat, 'shading_model', sm)
    base = vector(mat, 'Colour', (0.10, 0.18, 0.04), -1100, 0); rnd = node(mat, 'MaterialExpressionPerInstanceRandom', -1100, 220); wp = node(mat, 'MaterialExpressionWorldPosition', -1100, 340)
    col = custom(mat, LEAF, 'CMOT_FLOAT3', ['C', 'R', 'WP'], -750, 0, 'plant to plant and shoot to shoot'); wire(base, col, 'C', 'RGB'); wire(rnd, col, 'R'); wire(wp, col, 'WP')
    tint = vector(mat, 'SubsurfaceTint', (0.95, 1.0, 0.45), -750, 300); tr = scalar(mat, 'Translucency', 0.30, -750, 480)
    sub = custom(mat, 'return C * T * (2.0 * K);', 'CMOT_FLOAT3', ['C', 'T', 'K'], -400, 300, 'light through the leaf'); wire(col, sub, 'C'); wire(tint, sub, 'T', 'RGB'); wire(tr, sub, 'K')
    rough = scalar(mat, 'Roughness', 0.5, -400, 550); spec = node(mat, 'MaterialExpressionConstant', -400, 700, r=0.30); amt = scalar(mat, 'ShadeAmount', 0.0, -400, 820)          # ShadeAmount only so that the script's own call finds it; nothing reads it
    to_property(col, 'MP_BASE_COLOR'); to_property(sub, 'MP_SUBSURFACE_COLOR'); to_property(rough, 'MP_ROUGHNESS'); to_property(spec, 'MP_SPECULAR')
    finish_material(mat, path, ('MATUSAGE_NANITE', 'MATUSAGE_INSTANCED_STATIC_MESHES'))
    return mat


def leaf_parent_for(name, plain):
    """leaves and petals take the leaf material, bark and twigs the plain one"""
    return build_leaf_parent() if name.startswith(('g_lf_', 'k_grass_')) and 'bark' not in name and 'twig' not in name else plain


def import_textures(J, bar):
    """Colour and normal pictures of the patterned materials, in groups of 12.  Returns {file name without ending: texture}, or None if cancelled."""
    names = sorted({f for b in J.get('baked', {}).values() for f in (b['color'], b['normal'])} | set(floor_pictures(J))); folder = DEST + '/Textures'; make_folder(folder)
    todo = [f for f in names if not have(folder + '/' + os.path.splitext(f)[0])]
    for i in range(0, len(todo), 12):
        if bar.should_cancel():
            return None
        tasks = []; bar.enter_progress_frame(1, 'pictures %d of %d' % (min(i + 12, len(todo)), len(todo)))
        for f in todo[i:i + 12]:
            t = unreal.AssetImportTask()
            t.filename = os.path.normpath(os.path.join(SRC, 'textures', f)); t.destination_path = folder; t.destination_name = os.path.splitext(f)[0]
            t.automated = True; t.save = False; t.replace_existing = False
            tasks.append(t)
        AT.import_asset_tasks(tasks)
        for f in todo[i:i + 12]:
            p = folder + '/' + os.path.splitext(f)[0]; tx = unreal.load_asset(p)
            if tx is None:
                raise RuntimeError('%s: stopped, this picture did not import: %s' % (WHO, f))
            if '_Color' in f:          # (was '_Color_': the sheds' pictures end in _Color, came in as normal maps, and the cream sheets were lime green in the map: 26 Dec, 04:45)
                setp(tx, 'srgb', True); c = enum('TextureCompressionSettings', 'TC_DEFAULT')
                if c is not None:
                    setp(tx, 'compression_settings', c)          # Unreal takes some brown pictures for normal maps by itself
                g = enum('TextureGroup', 'TEXTUREGROUP_WORLD')
                if g is not None:
                    setp(tx, 'lod_group', g)
            else:                                             # DirectX normal maps (green down), as Unreal expects: no green flip
                setp(tx, 'srgb', False); c = enum('TextureCompressionSettings', 'TC_NORMALMAP')
                if c is not None:
                    setp(tx, 'compression_settings', c)
                setp(tx, 'flip_green_channel', False)
            EAL.save_asset(p, only_if_is_dirty=False)
    return {os.path.splitext(f)[0]: unreal.load_asset(folder + '/' + os.path.splitext(f)[0]) for f in names}


def texture_param(mat, name, tex, sampler, x, y):
    n = node(mat, 'MaterialExpressionTextureSampleParameter2D', x, y, parameter_name=name, texture=tex)
    s = enum('MaterialSamplerType', sampler)
    if s is not None:
        setp(n, 'sampler_type', s)
    return n


def custom(mat, code, out_type, inputs, x, y, desc):
    n = MEL.create_material_expression(mat, unreal.MaterialExpressionCustom, x, y)
    setp(n, 'code', code); setp(n, 'description', desc); t = enum('CustomMaterialOutputType', out_type)
    if t is not None:
        setp(n, 'output_type', t)
    ins = []
    for nm in inputs:
        ci = unreal.CustomInput(); ci.set_editor_property('input_name', nm); ins.append(ci)
    setp(n, 'inputs', ins)
    return n


VARY = ('float3 p = WP / S; float n = 0.5 + 0.25 * (sin(p.x + 1.3 * sin(p.y * 0.7 + p.z * 0.9)) + sin(p.y * 1.3 + 1.1 * sin(p.z * 0.8 + p.x * 0.6)));'
        ' return C * lerp(1.0 - A, 1.0 + A, n);')


def build_textured(T, first):
    """Colour and normal picture; the meshes' UVs are in metres, so they are divided by the size of the repeating piece (TileU, TileV).  Times the house value in vertex colour red and slow patches in world space."""
    path = DEST + '/Materials/M_House_Textured'
    if have(path):
        return unreal.load_asset(path)
    mat = AT.create_asset('M_House_Textured', DEST + '/Materials', unreal.Material, unreal.MaterialFactoryNew())
    uv = node(mat, 'MaterialExpressionTextureCoordinate', -1900, -100); su = scalar(mat, 'TileU', 2.7, -1900, 50); sv = scalar(mat, 'TileV', 2.7, -1900, 150)
    div = custom(mat, 'return UV / float2(U, V);', 'CMOT_FLOAT2', ['UV', 'U', 'V'], -1650, 0, 'metres to repeats'); wire(uv, div, 'UV'); wire(su, div, 'U'); wire(sv, div, 'V')
    c = texture_param(mat, 'Color', T[os.path.splitext(first['color'])[0]], 'SAMPLERTYPE_COLOR', -1350, -300); n = texture_param(mat, 'Normal', T[os.path.splitext(first['normal'])[0]], 'SAMPLERTYPE_NORMAL', -1350, 50)
    wire(div, c, 'UVs'); wire(div, n, 'UVs')
    vc = node(mat, 'MaterialExpressionVertexColor', -1350, 350); amt = scalar(mat, 'ShadeAmount', 0.36, -1350, 500)
    mul = node(mat, 'MaterialExpressionMultiply', -1100, 400); wire(vc, mul, 'A', 'R'); wire(amt, mul, 'B')
    lift = scalar(mat, 'ShadeBase', 0.82, -1350, 680); add = node(mat, 'MaterialExpressionAdd', -950, 400); wire(mul, add, 'A'); wire(lift, add, 'B')
    shade = node(mat, 'MaterialExpressionMultiply', -800, -100); wire(c, shade, 'A', 'RGB'); wire(add, shade, 'B')
    wp = node(mat, 'MaterialExpressionWorldPosition', -800, 100); va = scalar(mat, 'VariationAmount', VARIATION, -800, 200); vs = scalar(mat, 'VariationSizeCm', VARIATION_SIZE_CM, -800, 300)
    col = custom(mat, VARY, 'CMOT_FLOAT3', ['C', 'WP', 'S', 'A'], -500, -50, 'slow variation in world space'); wire(shade, col, 'C'); wire(wp, col, 'WP'); wire(vs, col, 'S'); wire(va, col, 'A')
    rough = scalar(mat, 'Roughness', 0.9, -500, 200); sky = scalar(mat, 'Sky', 1.0, -500, 320); to_property(sky, 'MP_AMBIENT_OCCLUSION')
    to_property(col, 'MP_BASE_COLOR'); to_property(n, 'MP_NORMAL', 'RGB'); to_property(rough, 'MP_ROUGHNESS')
    finish_material(mat, path, ('MATUSAGE_NANITE', 'MATUSAGE_INSTANCED_STATIC_MESHES'))
    return mat


def build_floor(J, T):
    """needles, short turf, sand and wet peat, blended by the ground mesh's vertex colours; each picture carries its own height in alpha"""
    path = DEST + '/Materials/M_Forest_Floor'
    if have(path):
        return unreal.load_asset(path)
    ff = J['forest_floor']; mat = AT.create_asset('M_Forest_Floor', DEST + '/Materials', unreal.Material, unreal.MaterialFactoryNew()); size = float(ff['size_m'])
    L = [ff['base']] + list(ff['layers']); by = {q.get('channel', 'N'): q for q in L}; L = [by['N'], by['B'], by['R'], by['G']]          # needles, turf, sand, peat
    uv = node(mat, 'MaterialExpressionTextureCoordinate', -2600, 0); wp = node(mat, 'MaterialExpressionWorldPosition', -2600, 200); vc = node(mat, 'MaterialExpressionVertexColor', -2600, 400)
    u1 = custom(mat, 'return UV / %.3f;' % size, 'CMOT_FLOAT2', ['UV'], -2300, 0, 'metres to repeats'); wire(uv, u1, 'UV')
    u2 = custom(mat, 'float2 p = UV; return float2(0.4226 * p.x - 0.9063 * p.y, 0.9063 * p.x + 0.4226 * p.y) * 0.41;', 'CMOT_FLOAT2', ['UV'], -2300, 150, 'the same picture turned by 65 degrees, so no repeat shows'); wire(uv, u2, 'UV')
    msk = custom(mat, _NOISE + 'S s; float2 m = WP.xy / 100.0; return smoothstep(0.38, 0.62, s.n(m * 0.5) * 0.7 + s.n(m * 1.3 + 7.0) * 0.3);', 'CMOT_FLOAT1', ['WP'], -2300, 320, 'soft patches of about two metres'); wire(wp, msk, 'WP')
    cols = []; nors = []; wrap = enum('SamplerSourceMode', 'SSM_WRAP_WORLD_GROUP_SETTINGS')
    for i, q in enumerate(L):
        t = T[os.path.splitext(q['color'])[0]]; tn = T[os.path.splitext(q['normal'])[0]]
        a = texture_param(mat, 'Colour%d' % i, t, 'SAMPLERTYPE_COLOR', -1900, -700 + 420 * i); b = texture_param(mat, 'ColourTurned%d' % i, t, 'SAMPLERTYPE_COLOR', -1900, -560 + 420 * i); n = texture_param(mat, 'Normal%d' % i, tn, 'SAMPLERTYPE_NORMAL', -1900, -420 + 420 * i)
        for e in (a, b, n):
            if wrap is not None:
                setp(e, 'sampler_source', wrap)
        wire(u1, a, 'UVs'); wire(u2, b, 'UVs'); wire(u1, n, 'UVs')
        c = custom(mat, 'return float4(lerp(A, B, M), lerp(HA, HB, M));', 'CMOT_FLOAT4', ['A', 'B', 'HA', 'HB', 'M'], -1500, -650 + 420 * i, 'two copies in patches: colour and height'); wire(a, c, 'A', 'RGB'); wire(b, c, 'B', 'RGB'); wire(a, c, 'HA', 'A'); wire(b, c, 'HB', 'A'); wire(msk, c, 'M'); cols.append(c); nors.append(n)
    k = custom(mat, _NOISE + 'S s; float2 m = WP.xy / 100.0; float HN = CN.a, HT = CT.a, HS = CS.a, HW = CW.a;'
               ' float a = (s.n(m*7.0)*.55 + s.n(m*15.0)*.30 + s.n(m*31.0)*.15 - .5) * 1.15 + (s.n(m*1.9)*.7 + s.n(m*4.1)*.3 - .5) * .55; float hb = HN;'
               ' float kT = smoothstep(.40, .60, VC.b + (HT - hb) * .55 + a); hb = lerp(hb, HT, kT); float kS = smoothstep(.34, .74, VC.r + (HS - hb) * .45 + a); hb = lerp(hb, HS, kS);'
               ' float kW = smoothstep(.40, .60, VC.g + (HW - hb) * .50 + a); return float3(kT, kS, kW);', 'CMOT_FLOAT3', ['VC', 'WP', 'CN', 'CT', 'CS', 'CW'], -1050, 300, 'how much turf, sand and peat lies on the needles')
    wire(vc, k, 'VC'); wire(wp, k, 'WP')
    for c, nm in zip(cols, ('CN', 'CT', 'CS', 'CW')):
        wire(c, k, nm)
    col = custom(mat, _NOISE + 'S s; float2 m = WP.xy / 100.0; float slow = 0.58 + 0.80 * (s.n(m / 6.0) * 0.7 + s.n(m / 2.4 + 3.0) * 0.3); float3 c = CN.rgb * (1.0 - 0.5 * D) * slow;'
                 ' c = lerp(c, CT.rgb, K.x); c = lerp(c, CS.rgb * lerp(float3(1.0, 1.0, 1.0), float3(0.60, 0.52, 0.46), D), K.y); return lerp(c, CW.rgb, K.z);', 'CMOT_FLOAT3', ['CN', 'CT', 'CS', 'CW', 'K', 'D', 'WP'], -650, -200, 'colour of the floor')
    for c, nm in zip(cols, ('CN', 'CT', 'CS', 'CW')):
        wire(c, col, nm)
    wire(k, col, 'K'); wire(vc, col, 'D', 'A'); wire(wp, col, 'WP')
    nor = custom(mat, 'float3 n = lerp(A, B, K.x); n = lerp(n, C, K.y); n = lerp(n, E, K.z); return normalize(n);', 'CMOT_FLOAT3', ['A', 'B', 'C', 'E', 'K'], -650, 300, 'relief of the floor')
    for n, nm in zip(nors, ('A', 'B', 'C', 'E')):
        wire(n, nor, nm, 'RGB')
    wire(k, nor, 'K')
    rgh = custom(mat, 'return lerp(lerp(lerp(%.3f, %.3f, K.x), %.3f, K.y), %.3f, K.z);' % tuple(float(q['rough']) for q in L), 'CMOT_FLOAT1', ['K'], -650, 600, 'wet peat shines a little'); wire(k, rgh, 'K')
    to_property(col, 'MP_BASE_COLOR'); to_property(nor, 'MP_NORMAL'); to_property(rgh, 'MP_ROUGHNESS')
    finish_material(mat, path, ('MATUSAGE_NANITE', 'MATUSAGE_INSTANCED_STATIC_MESHES'))
    return mat


_NOISE = ('struct S { float h(float2 p){ return frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453); } float n(float2 p){ float2 i = floor(p), f = frac(p); f = f*f*(3-2*f);'
          ' return lerp(lerp(h(i), h(i+float2(1,0)), f.x), lerp(h(i+float2(0,1)), h(i+float2(1,1)), f.x), f.y); } }; ')


def floor_pictures(J):
    ff = J.get('forest_floor'); return [q[k] for q in [ff['base']] + list(ff['layers']) for k in ('color', 'normal')] if ff else []


def both_sides(mi, name):
    """ground surfaces show from both sides, so a thin edge never leaves a slit"""
    if name.startswith('g_') or name in TWO_SIDED or re.search('rail|iron|mesh|steel|canvas|_net|wire|trellis|parasol|awning', name):
        o = mi.get_editor_property('base_property_overrides'); o.set_editor_property('override_two_sided', True); o.set_editor_property('two_sided', True); mi.set_editor_property('base_property_overrides', o)


def leafy(name):
    return name.startswith(('g_lf_', 'k_grass_')) and 'bark' not in name and 'twig' not in name


def indoors(mi, name):
    if name.startswith('mi_'):
        MEL.set_material_instance_scalar_parameter_value(mi, 'Sky', SKY_INDOORS)


def build_instances(parent, colours, textured=None, baked=None, T=None):
    out = {}; baked = baked or {}
    for name, c in sorted(colours.items()):
        path = DEST + '/Materials/MI_House_' + name
        if c.get('glass') and name in SEE_THROUGH:
            CLEAR.add(name)
        if have(path):
            out[name] = unreal.load_asset(path); continue
        mi = AT.create_asset('MI_House_' + name, DEST + '/Materials', unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        if name in baked:                                     # brick, tiles, paving, grass: pictures
            b = baked[name]; MEL.set_material_instance_parent(mi, textured); own = name.startswith(('k_', 'g_', 'gf_', 'sw_', 'ci_', 'mi_'))
            for pname, f in (('Color', b['color']), ('Normal', b['normal'])):
                MEL.set_material_instance_texture_parameter_value(mi, pname, T[os.path.splitext(f)[0]])
            for pname, v in (('TileU', b['size_m'][0]), ('TileV', b['size_m'][1]), ('Roughness', b['rough']), ('ShadeAmount', 0.0 if own else 0.36), ('ShadeBase', 1.0 if own else 0.82)):
                MEL.set_material_instance_scalar_parameter_value(mi, pname, float(v))
            both_sides(mi, name); indoors(mi, name); MEL.update_material_instance(mi); EAL.save_asset(path, only_if_is_dirty=False); out[name] = mi; continue
        if c.get('glass') and name in SEE_THROUGH:
            MEL.set_material_instance_parent(mi, build_glass()); CLEAR.add(name)
            if c.get('colour'):
                MEL.set_material_instance_vector_parameter_value(mi, 'Colour', unreal.LinearColor(c['colour'][0], c['colour'][1], c['colour'][2], 1.0))
            for k in ('clear', 'edge'):
                if k in c:
                    MEL.set_material_instance_scalar_parameter_value(mi, k.capitalize(), float(c[k]))
            MEL.update_material_instance(mi); EAL.save_asset(path, only_if_is_dirty=False); out[name] = mi; continue
        MEL.set_material_instance_parent(mi, build_paint() if c.get('kind') == 'paint' else leaf_parent_for(name, parent))
        rgb = [0.03, 0.04, 0.05] if c.get('glass') else (c.get('colour') or (c.get('palette') or [[0.5, 0.5, 0.5]])[0])
        top = max(rgb); rgb = [v * WHITE_LIMIT / top for v in rgb] if top > WHITE_LIMIT and not c.get('glow') and not name.startswith('g_lf_') else rgb
        MEL.set_material_instance_vector_parameter_value(mi, 'Colour', unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
        MEL.set_material_instance_scalar_parameter_value(mi, 'Roughness', float(c.get('rough', 0.1 if c.get('glass') else 0.8)))
        for k, pn in (('metal', 'Metallic'), ('spec', 'Specular'), ('glow', 'Glow')):
            if k in c and (k == 'metal' or c.get('kind') != 'paint') and name not in CLEAR:
                MEL.set_material_instance_scalar_parameter_value(mi, pn, float(c[k]))
        if c.get('kind') != 'paint' and not leafy(name):
            indoors(mi, name)
        if name in GLOW:
            MEL.set_material_instance_scalar_parameter_value(mi, 'Glow', float(GLOW[name]) * GLOW_SCALE)
        if name.startswith(('k_', 'g_', 'gf_', 'cr_', 'st_', 'bu_', 'mi_', 'ci_', 'sw_', 'sf_')) and c.get('kind') != 'paint':
            MEL.set_material_instance_scalar_parameter_value(mi, 'ShadeAmount', 0.0)
        both_sides(mi, name); MEL.update_material_instance(mi); EAL.save_asset(path, only_if_is_dirty=False); out[name] = mi
    return out


# ------------------------------------------------------------------ meshes, one at a time
def check_tile(name, sm):
    """A 250 m tile must lie east (plus X) and north (MINUS Y) of its corner, at 25 to 160 m above Ordnance Datum."""
    b = sm.get_bounding_box(); q = read_json()['tiles'].get(name, {}).get('box_cm')          # the square's own size as written by the export: the best test there is
    if q and max(abs(p - r) for p, r in zip((b.min.x, b.max.x, b.min.y, b.max.y, b.min.z, b.max.z), q)) < 60.0:
        return
    w_, s_, e_, n_ = SPILL.get(name, (5000.0, 5000.0, 30000.0, 30000.0)); ok = b.min.x > -w_ and 100 < b.max.x < e_ and b.max.y < s_ and -n_ < b.min.y < -100 and b.min.z > 2500 and 3000 < b.max.z < 16000
    if ok:
        return
    why = 'it came in at 1/100 of its size' if b.max.z < 200 and abs(b.min.y) < 400 and b.max.x < 400 else ('it is mirrored: north is on plus Y' if b.max.y > s_ and b.min.z > 2500 else 'it lies on its side or is something else')
    raise RuntimeError('%s: stopped at %s, %s.  Box in cm x %.0f..%.0f y %.0f..%.0f z %.0f..%.0f.  It is not saved.  Delete %s and tell Claude' % (WHO, name, why, b.min.x, b.max.x, b.min.y, b.max.y, b.min.z, b.max.z, DEST))


def make_mesh(name, path, sub, inst, ui, want):
    p = import_fbx(path, DEST + '/' + sub, name, ui)[0]; sm = unreal.load_asset(p)
    if sub in ('Meshes', 'Ground'):
        check_tile(name, sm)
    if sub == 'Meshes':
        if not unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).has_vertex_colors(sm):
            warn('%s has no vertex colours: every house on it will be the same shade' % name)
    elif name.startswith('SM_House_Door_front_a'):
        b = sm.get_bounding_box()
        if not 200.0 < b.max.z - b.min.z < 250.0:
            raise RuntimeError('%s: stopped, the front door is %.1f cm high, wanted 223.  Tell Claude' % (WHO, b.max.z - b.min.z))
    slots = [str(m.get_editor_property('material_slot_name')) for m in sm.get_editor_property('static_materials')]
    if not any(slot in inst for slot in slots):
        raise RuntimeError('%s: stopped at %s: none of its material slots %s is known, so it would stay grey.  Tell Claude' % (WHO, name, slots[:6]))
    for i, slot in enumerate(slots):
        if slot in inst:
            sm.set_material(i, inst[slot])
        else:
            warn('%s: no material for slot %s' % (name, slot))
    set_nanite(sm, not any(slot in CLEAR for slot in slots), enum('NaniteShapePreservation', 'PRESERVE_AREA') if name.startswith(('SM_Garden_', 'SM_Forest_')) else None, full_fallback=True, precision=7 if name.startswith('SM_Forest_') else 4); EAL.save_asset(p, only_if_is_dirty=False); n = triangles(sm)
    if abs(n - want) > 0.02 * want + 2:                       # Nanite may drop a few triangles of no area
        warn('%s: %d triangles in the engine, %d in the file' % (name, n, want))
    return n


@with_report('town_import_r10')
def run_import():
    """Imports the tiles in TILES and the kit."""
    J = read_json(); names = list(TILES) or sorted(J['tiles']); unknown = [n for n in names if n not in J['tiles']]
    if unknown:
        raise RuntimeError('%s: TILES names tiles that are not in tiles.json: %s' % (WHO, unknown))
    todo = [(n, os.path.normpath(os.path.join(SRC, J['tiles'][n]['file'])), 'Meshes', J['tiles'][n]['triangles']) for n in names if J['tiles'][n]['file']]
    todo += [(n, os.path.normpath(os.path.join(SRC, g['file'])), 'Ground', g['triangles']) for n, g in sorted(J.get('ground', {}).items()) if g['tile'] in names or not TILES]
    SB = shared(); gone = [n for n in SB if not have(SB[n] + n)]
    if gone:
        raise RuntimeError('%s: %d parts of the earlier set are missing, first %s' % (WHO, len(gone), gone[0]))
    todo += [(n, os.path.join(SRC, 'fbx', 'kit', n + '.fbx'), 'Kit', J['kit'][n]['triangles']) for n in sorted(J['kit']) if n not in SB]; say('  %d kit parts are taken from earlier sets' % len(SB))
    pics = sorted({f for b in J.get('baked', {}).values() for f in (b['color'], b['normal'])} | set(floor_pictures(J)))
    missing = [p for _, p, _, _ in todo if not os.path.isfile(p)] + [f for f in pics if not os.path.isfile(os.path.join(SRC, 'textures', f))]
    if missing:
        raise RuntimeError('%s: %d files missing, nothing was made, first %s' % (WHO, len(missing), missing[0]))
    there = assets_in(DEST); left = [q for q in todo if '%s/%s/%s' % (DEST, q[2], q[0]) not in there]
    say('%s: %d of %d tiles (%d homes, %d triangles), %d ground pieces, %d kit parts, %d materials, %d pictures -> %s; %d assets already there, %d meshes to make' % (
        WHO, len(names), len(J['tiles']), sum(J['tiles'][n]['houses'] for n in names), sum(q[3] for q in todo if q[2] == 'Meshes'), sum(1 for q in todo if q[2] == 'Ground'), len(J['kit']), len(J['colours']), len(pics), DEST, len(there), len(left)))
    if DRY_RUN:
        d = unsaved()
        if d:
            say('  a real run would stop now: unsaved changes in %s' % d[:10])
        if there and not RESUME:
            say('  a real run would stop now: the folder already holds %d assets (set RESUME = True to carry on in it)' % len(there))
        for q in left[:5]:
            say('  would import %s' % q[1])
        say('%s: DRY RUN, nothing changed.' % WHO)
        return
    stop_if_unsaved(DEST)
    if there and not RESUME:
        raise RuntimeError('%s: stopped, nothing was made: %s already holds %d assets.  Set RESUME = True to keep them and make the missing ones, or delete the folder.' % (WHO, DEST, len(there)))
    t0 = time.time(); tot = 0; made = 0
    with unreal.ScopedSlowTask(len(left) + 5 + (len(pics) + 11) // 12, 'Houses') as bar:
        bar.make_dialog(True); T = import_textures(J, bar)
        if T is None:
            say('%s: stopped by Cancel while the pictures came in.  Carry on later with RESUME = True.' % WHO); return
        bar.enter_progress_frame(5, 'materials'); make_folder(DEST + '/Materials'); baked = J.get('baked', {})
        [GLOW.update(q.get('glow', {})) or TWO_SIDED.update(q.get('two_sided', [])) for q in J['tiles'].values()]; colours = dict(J['colours']); flr = colours.pop('gf_floor', None); inst = build_instances(build_parent(), colours, build_textured(T, baked[sorted(baked)[0]]) if baked else None, baked, T); ui = fbx_options(combine=True)
        if flr:
            inst['gf_floor'] = build_floor(J, T)
        for name, path, sub, want in left:
            if bar.should_cancel():
                say('%s: stopped by Cancel; what is made so far is finished and saved.  Carry on later with RESUME = True.' % WHO); break
            bar.enter_progress_frame(1, name); n = make_mesh(name, path, sub, inst, ui, want); tot += n; made += 1
            if sub != 'Kit':
                say('  %s: %d triangles, right size and direction' % (name, n))
    n_var = 0
    for name, v in sorted(J.get('variants', {}).items()):     # cars in other colours: a copy of the mesh with another paint
        if name in SB or have(DEST + '/Kit/' + name) or not have(mesh_of(v['base'])):
            continue
        sm = EAL.duplicate_asset(mesh_of(v['base']), DEST + '/Kit/' + name)
        if sm is None:
            warn('no copy of %s for %s' % (v['base'], name)); continue
        for i, m in enumerate(sm.get_editor_property('static_materials')):
            if str(m.get_editor_property('material_slot_name')) == v['slot']:
                sm.set_material(i, inst[v['material']])
        EAL.save_asset(DEST + '/Kit/' + name, only_if_is_dirty=False); n_var += 1
    say('  %d copies in other colours' % n_var)
    leftovers(DEST)
    say('%s: %d meshes made, %d triangles (files say %d), %.0f s, %d warnings' % (WHO, made, tot, sum(q[3] for q in left), time.time() - t0, len(WARN)))


# ------------------------------------------------------------------ the test level: one tile, its windows, doors and fences as instances
_BY = {}


def tile_name(x, y):
    return 'SM_Houses_E%d_N%d' % (488000 + int(math.floor(x / 25000.0)) * 250, 168000 - (int(math.floor(y / 25000.0)) + 1) * 250)


def sort_rows(want):
    """{square: its rows} for the squares wanted; 'trees:<square>' holds the trees alone"""
    J = read_json()['tiles']; key = (TAG, tuple(sorted(want)))
    if _BY.get('key') == key:
        return _BY['rows']
    out = {t: [] for t in want}; out.update({'trees:' + t: [] for t in want}); folder = os.path.join(SRC, 'placements'); homes = {t[len('SM_Houses_'):]: t for t in want if t.startswith('SM_Houses_')}
    for fn in sorted(os.listdir(folder)):
        whole = homes.get(fn[4:-4]) if fn.startswith('kit_E') else None; tree = fn == 'trees.csv'
        if not (whole or fn.startswith('plots_') or (tree and TREES)):
            continue
        m = re.match(r'plots_E(\d+)_N(\d+)\.csv$', fn)          # a ground square of 1 km: skipped when none of its squares is wanted
        if m and not any(abs(int(t[11:17]) - int(m.group(1)) - 375) <= 625 and abs(int(t[19:25]) - int(m.group(2)) - 375) <= 625 for t in homes.values()):
            continue
        with open(os.path.join(folder, fn), newline='', encoding='utf-8') as f:
            for r in csv.DictReader(f):
                t = whole or tile_name(float(r['x_ue_cm']), float(r['y_ue_cm']))
                if t in out:
                    out[t].append(r)
                    if tree:
                        out['trees:' + t].append(r)
    for t in want:
        if not t.startswith('SM_Houses_'):                    # a building's inside: only its own furniture
            with open(os.path.join(SRC, J[t]['kit_file']), newline='', encoding='utf-8') as f:
                out[t] = list(csv.DictReader(f))
    _BY.clear(); _BY.update(key=key, rows=out)
    return out


def rows_of(tile):
    """Every kit and garden row that stands on the square."""
    R = sort_rows(tuple(sorted(set(level_tiles()) | set(far_tiles()) | {tile})))
    return read_json()['tiles'][tile], R[tile]


def ground_plane(rows):
    """Least-squares plane z = a x + b y + c (cm) through the feet of the fences and doors, for a plain ground sheet."""
    P = [(float(r['x_ue_cm']), float(r['y_ue_cm']), float(r['z_ue_cm'])) for r in rows if 'Fence' in r['part'] or 'Door_front' in r['part']] or [(0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0)]
    n = float(len(P)); mx, my, mz = [sum(p[i] for p in P) / n for i in range(3)]
    sxx = sum((p[0] - mx) ** 2 for p in P); syy = sum((p[1] - my) ** 2 for p in P); sxy = sum((p[0] - mx) * (p[1] - my) for p in P)
    sxz = sum((p[0] - mx) * (p[2] - mz) for p in P); syz = sum((p[1] - my) * (p[2] - mz) for p in P); det = sxx * syy - sxy * sxy or 1.0
    return (sxz * syy - syz * sxy) / det, (syz * sxx - sxz * sxy) / det, (mx, my, mz)


def shared():
    """{kit part: folder of the earlier set that already holds it}"""
    J = read_json(); b = J.get('base')
    if NO_BASE:
        return {}
    d = {n: '/Game/Bracknell_v3/Houses/' + b + '/Kit/' for n in J.get('kit_base', ())} if b else {}
    d.update({n: '/Game/Bracknell_v3/Houses/' + f + '/Kit/' for n, f in J.get('kit_from', {}).items()})
    return d


def mesh_of(part):
    if part.startswith('SM_Tree_'):
        if part.rsplit('_L', 1)[-1].isdigit() and '_L' in part: return '/Game/Bracknell_v3/Trees/Trees_v4_street_20261226/Meshes/' + part          # street forms, low branches off (26 Dec)
        return (TREES3 if '_v3_' in part else TREES) + '/' + part
    S = _SH.setdefault(TAG, shared())
    return S[part] + part if part in S else DEST + '/Kit/' + part


def make_graph(rows):
    """One Create Points node and one Static Mesh Spawner per part, as q504 did for the trees in this project's Unreal.  Saves the graph asset."""
    groups = {}
    for r in rows:
        p = unreal.PCGPoint()
        p.set_editor_property('transform', unreal.Transform(location=unreal.Vector(float(r['x_ue_cm']), float(r['y_ue_cm']), float(r['z_ue_cm'])), rotation=unreal.Rotator(roll=float(r.get('roll_deg') or 0.0), pitch=float(r.get('pitch_deg') or 0.0), yaw=float(r['yaw_deg'])),
                                                            scale=unreal.Vector(float(r['scale_x']), float(r['scale_y']), float(r['scale_z']))))
        p.set_editor_property('density', 1.0); p.set_editor_property('seed', len(groups.get(r['part'], ())) + 1)
        p.set_editor_property('bounds_min', unreal.Vector(-100.0, -100.0, 0.0)); p.set_editor_property('bounds_max', unreal.Vector(100.0, 100.0, 200.0))
        groups.setdefault(r['part'], []).append(p)
    graph = AT.create_asset('G_Houses_Test_Kit', TESTS, unreal.PCGGraph, unreal.PCGGraphFactory()); outn = graph.get_editor_property('output_node')
    for part in sorted(groups):
        r1 = graph.add_node_of_type(unreal.PCGCreatePointsSettings); ncp, scp = (r1[0], r1[1]) if isinstance(r1, tuple) else (r1, r1.get_settings())
        scp.set_editor_property('points_to_create', groups[part]); scp.set_editor_property('coordinate_space', unreal.PCGCoordinateSpace.WORLD); scp.set_editor_property('cull_points_outside_volume', False)
        r2 = graph.add_node_of_type(unreal.PCGStaticMeshSpawnerSettings); nsp, ssp = (r2[0], r2[1]) if isinstance(r2, tuple) else (r2, r2.get_settings())
        ssp.set_editor_property('mesh_selector_type', unreal.PCGMeshSelectorWeighted.static_class())
        sel = ssp.get_editor_property('mesh_selector_parameters'); e = unreal.PCGMeshSelectorWeightedEntry(); d = e.get_editor_property('descriptor')
        d.set_editor_property('static_mesh', unreal.load_asset(mesh_of(part))); e.set_editor_property('descriptor', d); e.set_editor_property('weight', 1); sel.set_editor_property('mesh_entries', [e])
        graph.add_edge(ncp, 'Out', nsp, 'In'); graph.add_edge(nsp, 'Out', outn, 'Out')
    EAL.save_asset(TESTS + '/G_Houses_Test_Kit', only_if_is_dirty=False)
    return graph


def spawn(cls, label, loc=(0.0, 0.0, 0.0)):
    a = ELL.spawn_actor_from_class(cls, unreal.Vector(*loc), unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    if a is None:
        raise RuntimeError('could not spawn ' + label)
    a.set_actor_label(label)
    return a


def add_light():
    """Sun, sky light, sky atmosphere, light haze and a fixed exposure."""
    sun_actor = spawn(unreal.DirectionalLight, 'HousesTest_Sun'); sky_actor = spawn(unreal.SkyLight, 'HousesTest_SkyLight')
    spawn(unreal.SkyAtmosphere, 'HousesTest_SkyAtmosphere')
    sun = sun_actor.get_component_by_class(unreal.DirectionalLightComponent); sky = sky_actor.get_component_by_class(unreal.SkyLightComponent)
    sun.set_mobility(unreal.ComponentMobility.MOVABLE); sky.set_mobility(unreal.ComponentMobility.MOVABLE)
    sun.set_atmosphere_sun_light(True); sun.set_intensity(SUN_INTENSITY); sky.set_real_time_capture(True); setp(sky, 'lower_hemisphere_is_black', True); setp(sky, 'lower_hemisphere_color', unreal.LinearColor(GROUND_LIGHT[0], GROUND_LIGHT[1], GROUND_LIGHT[2], 1.0)); setp(sky, 'light_color', unreal.Color(b=196, g=226, r=255, a=255)); sky.set_intensity(SKY_INTENSITY)
    b = math.radians(SUN_BEARING + 180.0)                      # light travels away from the sun.  Map axes: x east, y south.
    yaw = math.degrees(math.atan2(-math.cos(b), math.sin(b)))
    sun_actor.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=-SUN_ELEVATION, yaw=yaw), False)

    def fog():
        f = spawn(unreal.ExponentialHeightFog, 'HousesTest_Haze')
        c = f.get_component_by_class(unreal.ExponentialHeightFogComponent)
        c.set_fog_density(0.004); c.set_fog_height_falloff(0.05)
    fog()
    if CLOUDS and hasattr(unreal, 'VolumetricCloud'):
        spawn(unreal.VolumetricCloud, 'HousesTest_Clouds')
    if STREET and STREET[2] is not None:
        st = spawn(unreal.PlayerStart, 'HousesTest_Start', (STREET[0], STREET[1], STREET[2] + 175.0)); st.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=STREET[4]), False)
    vol = spawn(unreal.PostProcessVolume, 'HousesTest_PostProcess'); s = vol.get_editor_property('settings')
    for field, value in {'auto_exposure_method': unreal.AutoExposureMethod.AEM_MANUAL, 'auto_exposure_apply_physical_camera_exposure': False,
                         'auto_exposure_bias': EXPOSURE_BIAS, 'color_saturation': unreal.Vector4(0.79, 0.79, 0.79, 1.0), 'color_contrast': unreal.Vector4(1.0, 1.0, 1.0, 1.0), 'film_slope': 0.88, 'film_toe': 0.55, 'film_shoulder': 0.26, 'ambient_occlusion_intensity': 0.8, 'ambient_occlusion_radius': 180.0, 'film_grain_intensity': 0.0, 'scene_fringe_intensity': 0.0, 'depth_of_field_enabled': False}.items():
        s.set_editor_property('override_' + field, True); s.set_editor_property(field, value)
    vol.set_editor_property('unbound', True); vol.set_editor_property('settings', s)


def set_look(sky=None, expo=None, sat=None):
    """light of the open test level: strength of the sky's light, exposure, strength of colours"""
    acts = {a.get_actor_label(): a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label().startswith('HousesTest_')}
    if sky is not None:
        acts['HousesTest_SkyLight'].get_component_by_class(unreal.SkyLightComponent).set_intensity(sky)
    v = acts['HousesTest_PostProcess']; st = v.get_editor_property('settings')
    if expo is not None:
        st.set_editor_property('auto_exposure_bias', expo)
    if sat is not None:
        st.set_editor_property('color_saturation', unreal.Vector4(sat, sat, sat, 1.0))
    v.set_editor_property('settings', st)


def add_lamps(tiles):
    J = read_json()['tiles']; n = 0
    for t in tiles:
        if not J[t].get('lights'):
            continue
        with open(os.path.join(SRC, J[t]['lights']), newline='', encoding='utf-8') as f:
            for r in csv.DictReader(f):
                a = spawn(unreal.PointLight, 'Lamp_' + r['name'], (float(r['x_ue_cm']), float(r['y_ue_cm']), float(r['z_ue_cm']))); a.set_folder_path('Lamps/' + t); c = a.get_component_by_class(unreal.PointLightComponent)
                c.set_mobility(unreal.ComponentMobility.MOVABLE); setp(c, 'intensity_units', enum('LightUnits', 'LUMENS')); c.set_intensity(float(r['lumens']) * LAMPS); setp(c, 'use_temperature', True); setp(c, 'temperature', float(r['kelvin']))
                setp(c, 'attenuation_radius', float(r['radius_cm'])); setp(c, 'source_radius', float(r['source_cm'])); setp(c, 'cast_shadows', '_key_' in r['name']); n += 1
    say('  %d lamps' % n)


@with_report('town_level_r10')
def run_level():
    """A NEW level with one tile.  Checks first; stops if anything has unsaved changes, because opening a new level throws the open one away without asking."""
    d, rows = rows_of(TEST_TILE); rows = level_rows(); tiles = level_tiles(); J = read_json(); bad = []; parts = sorted({r['part'] for r in rows}); u = unsaved()
    if u:
        bad.append('unsaved changes are open (save or discard them first): %s' % u[:10])
    far = far_tiles(); every = tuple(tiles) + far; ground = sorted(n for n, g in J.get('ground', {}).items() if g['tile'] in every)
    for p in [DEST + '/Meshes/' + t for t in every if J['tiles'][t]['file']] + [DEST + '/Ground/' + q for q in ground] + [mesh_of(q) for q in parts]:
        if not have(p):
            bad.append('not imported: ' + p)
    if assets_in(TESTS) or os.path.exists(os.path.join(PROJECT, 'Content', *LEVEL[len('/Game/'):].split('/')) + '.umap'):
        bad.append('the test folder already holds something: %s (delete that folder to make the test again)' % TESTS)
    say('%s: test level of %s: %d homes, %d ground pieces, %d windows, doors, fence panels, plants and other parts in %d kinds' % (WHO, ' and '.join(tiles), sum(J['tiles'][t]['houses'] for t in tiles), len(ground), len(rows), len(parts)))
    if DRY_RUN or bad:
        for b in bad[:12]:
            say('  a real run would stop now: ' + b)
        if DRY_RUN:
            say('%s: DRY RUN, nothing changed.  It would make %s' % (WHO, LEVEL)); return
        raise RuntimeError('%s: stopped, nothing was made:\n  %s' % (WHO, '\n  '.join(bad[:12])))
    t0 = time.time(); make_folder(TESTS); graph = make_graph(rows); left = unsaved()
    if left:
        raise RuntimeError('%s: stopped before opening a new level, because these have unsaved changes: %s' % (WHO, left[:10]))
    if not ELL.new_level(LEVEL):
        raise RuntimeError('%s: new_level failed' % WHO)
    world = ELL.get_editor_world().get_path_name()
    if not world.startswith(LEVEL):
        raise RuntimeError('%s: the open level is %s, not the test level; stopping' % (WHO, world))
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); add_light()
    for t in every:
        e = J['tiles'][t]
        if not e['file']:
            continue
        a = eas.spawn_actor_from_object(unreal.load_asset(DEST + '/Meshes/' + t), unreal.Vector(e['x_ue_cm'], e['y_ue_cm'], e['z_ue_cm'])); a.set_actor_label(t)
    for n in ground:
        e = J['ground'][n]; q = eas.spawn_actor_from_object(unreal.load_asset(DEST + '/Ground/' + n), unreal.Vector(e['x_ue_cm'], e['y_ue_cm'], e['z_ue_cm'])); q.set_actor_label(n)
        if e.get('kind') == 'paint':
            q.static_mesh_component.set_cast_shadow(False)
    add_lamps(tiles); ga, gb, (mx, my, mz) = ground_plane(rows)
    if not ground:
        g = eas.spawn_actor_from_object(unreal.load_asset('/Engine/BasicShapes/Plane'), unreal.Vector(mx, my, mz - (250.0 if ground else 15.0))); g.set_actor_label('HousesTest_Ground')
        g.set_actor_rotation(unreal.Rotator(roll=-math.degrees(math.atan(gb)), pitch=math.degrees(math.atan(ga)), yaw=0.0), False); g.set_actor_scale3d(unreal.Vector(300.0, 300.0, 1.0))
    x0, x1 = min(J['tiles'][t]['x_ue_cm'] for t in every), max(J['tiles'][t]['x_ue_cm'] for t in every) + 25000.0; y0, y1 = min(J['tiles'][t]['y_ue_cm'] for t in every) - 25000.0, max(J['tiles'][t]['y_ue_cm'] for t in every); hx, hy = (x1 - x0) / 2 + 2500.0, (y1 - y0) / 2 + 2500.0
    vol = eas.spawn_actor_from_class(unreal.PCGVolume, unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, mz)); vol.set_actor_label('HousesTest_PCG_Kit')
    o, ext = vol.get_actor_bounds(False); s = vol.get_actor_scale3d()
    vol.set_actor_scale3d(unreal.Vector(s.x * hx / max(ext.x, 1e-3), s.y * hy / max(ext.y, 1e-3), s.z * 5000.0 / max(ext.z, 1e-3)))
    comp = vol.get_component_by_class(unreal.PCGComponent); comp.set_graph(graph)
    try:
        comp.set_editor_property('generation_trigger', unreal.PCGComponentGenerationTrigger.GENERATE_ON_DEMAND)
    except Exception as x:
        warn('generation_trigger: ' + str(x)[:100])
    comp.generate(True)
    for a in eas.get_all_level_actors():
        if a.get_actor_label() == 'HousesTest_SkyLight':
            a.get_component_by_class(unreal.SkyLightComponent).recapture_sky()
    if not ELL.save_current_level():
        raise RuntimeError('%s: save_current_level failed' % WHO)
    look('street')
    say('%s: made %s in %.0f s, %d warnings.  Windows, doors and fences appear over the next seconds.  Then: count_kit(), look(\'air\'), save_test_level().' % (WHO, LEVEL, time.time() - t0, len(WARN)))


def level_tiles():
    return (TEST_TILE,) + tuple(t for t in NEAR if t != TEST_TILE)


def far_tiles():
    J = read_json()['tiles']
    return tuple(t for t in FAR if t in J and t not in level_tiles())


def level_rows():
    """windows, doors, fences and plants of every tile in the test level, and the trees of the far squares"""
    R = sort_rows(tuple(sorted(set(level_tiles()) | set(far_tiles()))))
    return [r for t in level_tiles() for r in R[t]] + [r for t in far_tiles() for r in R['trees:' + t]]


def in_test_level():
    w = ELL.get_editor_world().get_path_name()
    if not w.startswith(LEVEL):
        raise RuntimeError('%s: open the test level first (the open level is %s)' % (WHO, w))


def count_kit():
    """Parts standing in the level against the rows in the files.  Ask again after a few seconds if it says 0."""
    in_test_level(); rows = level_rows(); n = 0
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if a.get_actor_label() == 'HousesTest_PCG_Kit':
            n += sum(c.get_instance_count() for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent))
    say('%s: %d parts standing, %d in the files%s' % (WHO, n, len(rows), '' if n == len(rows) else '   <- NOT THE SAME'))
    return n


def look(where='street'):
    """'street': eye level at STREET (Pyegrove Chase; in the school's set, the playground).  'air': from above the south-west corner."""
    in_test_level(); d, rows = rows_of(TEST_TILE); ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    if where == 'street':
        x, y, feet, pitch, yaw = STREET
        if feet is None:
            feet = min((abs(float(r['x_ue_cm']) - x) + abs(float(r['y_ue_cm']) - y), float(r['z_ue_cm'])) for r in rows if 'Door_front' in r['part'] or 'Fence' in r['part'])[1]
        ues.set_level_viewport_camera_info(unreal.Vector(x, y, feet + 165.0), unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw))
    else:
        ues.set_level_viewport_camera_info(unreal.Vector(d['x_ue_cm'] - 3000.0, d['y_ue_cm'] + 3000.0, 17000.0), unreal.Rotator(roll=0.0, pitch=-28.0, yaw=-45.0))


def save_test_level():
    """Saves the test level (and nothing else) once the kit has appeared."""
    in_test_level(); say('%s: %s' % (WHO, 'saved' if ELL.save_current_level() else 'save failed'))


def use(tag):
    """Turns the script to another set in houses_r8."""
    g = globals(); g['TAG'] = tag; g['SRC'] = os.path.join(PROJECT, 'Data', 'Incoming', 'Claude_2026-12-24', 'houses_r8', 'unreal_%s' % tag); g['DEST'] = '/Game/Bracknell_v3/Houses/Houses_%s_20261225' % tag; g['TILES'] = ()


def visit(name, tile, near, street=None):
    """The next run_level() makes a level of these tiles, in a test folder of its own."""
    g = globals(); g['TEST_TILE'] = tile; g['NEAR'] = tuple(near); g['TESTS'] = '/Game/Bracknell_v3/Tests/Houses_%s_20261225_%s' % (TAG, name); g['LEVEL'] = g['TESTS'] + '/L_Town_' + name
    if street:
        g['STREET'] = street


if __name__ != 'import_town_into_unreal_2026-12-25_r10':          # run as a file: do the first step now.  Imported as a module: wait to be told
    run_import()
