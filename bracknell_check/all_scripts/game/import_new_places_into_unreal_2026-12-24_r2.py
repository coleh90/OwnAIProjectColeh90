"""Imports the five new places (Point Royal, South Hill Park, Bracknell station, Tesco with Martins Heron station, The Lexicon) into Unreal 5.8.  Claude, 24 Dec 2026.
Made from the reviewed landmark script (import_landmarks_into_unreal_2026-12-24_r2.py) and works the same way.

NOT RUN IN UNREAL.  Run only against a strict stand-in for the `unreal` module.

Run inside the editor:  Tools > Execute Python Script...   (or  py "<path to this file>"  in the Output Log)
  1. as it is                                                              dry run, changes nothing
  2. DRY_RUN = False                                                       Point Royal, the smallest
  3. DRY_RUN = False, PLACES = (... any of the others ...), RESUME = True  the rest

Makes NEW assets only, all inside DEST, and saves each one when it is finished.  Never opens, changes or saves a map; touches nothing outside DEST.
LEAVES = False leaves out the hedge, cone and ivy leaves (one file for each place that has them).
"""
import json
import os
import re
import time
import unreal

# ------------------------------------------------------------------ settings
DRY_RUN = True                       # True: list what would be made and change nothing.  Set False to import.
PLACES = ('pointroyal',)             # any of 'pointroyal', 'southhill', 'station', 'tesco', 'lexicon'
LEAVES = True                        # False: without the hedge, cone and ivy leaves
RESUME = False                       # True: DEST may already hold finished assets; they are kept and only the missing ones are made
DEST = '/Game/Bracknell_v3/Landmarks/New_places_20261224'
VARIATION = 0.10                     # how much the slow world-space light and dark patches change the colour (0 = off)
VARIATION_SIZE_CM = 900.0            # size of those patches
WHO = 'new places'
BOX_M = {}                           # each file's own box in metres (east, north, up); filled from the set files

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


def box_cm(paths):
    """(x0, x1, y0, y1, z0, z1) in cm round all the meshes."""
    B = [unreal.load_asset(p).get_bounding_box() for p in paths]
    return (min(b.min.x for b in B), max(b.max.x for b in B), min(b.min.y for b in B), max(b.max.y for b in B), min(b.min.z for b in B), max(b.max.z for b in B))


def expect_box(what, got, metres, tol=5.0):
    """Stops if a mesh is the wrong size, mirrored or on its side.  metres = the model's own box (x east, y north, z up) as x0, x1, y0, y1, z0, z1;
    in Unreal that has to be x100 with north on minus Y."""
    x0, x1, y0, y1, z0, z1 = [100.0 * v for v in metres]; want = (x0, x1, -y1, -y0, z0, z1)
    near = lambda a, b, t: all(abs(p - q) <= t for p, q in zip(a, b))
    if near(got, want, tol):
        return
    why = 'something else'
    if near([100.0 * v for v in got], want, 100.0 * tol):
        why = 'it came in at 1/100 of its size (metres read as centimetres)'
    elif near(got, (x0, x1, y0, y1, z0, z1), tol):
        why = 'it is mirrored: north is on plus Y'
    elif near(got, (x0, x1, z0, z1, y0, y1), tol) or near(got, (x0, x1, -z1, -z0, y0, y1), tol):
        why = 'it lies on its side'
    raise RuntimeError('%s: stopped at %s, %s.  Box in cm x %.0f..%.0f y %.0f..%.0f z %.0f..%.0f, wanted x %.0f..%.0f y %.0f..%.0f z %.0f..%.0f.  '
                       'Nothing more was made; delete the new folder and tell Claude' % ((WHO, what, why) + tuple(got) + want))


def set_nanite(sm, on, shape=None, full_fallback=False):
    """One Nanite build with the final settings (the import itself makes none)."""
    ns = sm.get_editor_property('nanite_settings').copy()
    ns.enabled = bool(on)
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

SRC = os.path.join(PROJECT, 'Data', 'Incoming', 'Claude_2026-12-24', 'new_places_r3')     # fbx/, textures/, <place>_set.json
AT = unreal.AssetToolsHelpers.get_asset_tools()
MEL = unreal.MaterialEditingLibrary
PARENTS = {'leaf': 'M_LM_Leaf', 'baked': 'M_LM_Baked', 'window': 'M_LM_Baked', 'colour': 'M_LM_Plain', 'glass': 'M_LM_Glass', 'light': 'M_LM_Light'}


def safe(name):
    return re.sub(r'[^A-Za-z0-9_]+', '_', name).strip('_')


def have(path):
    return EAL.does_asset_exist(path)


# ------------------------------------------------------------------ what is on disk
def read_inputs():
    """Checks every file is there before anything is made.  Returns (sets, materials, texture paths)."""
    missing = []; sets = {}; mats = {}; tex = {}
    for k in PLACES:
        p = os.path.join(SRC, k + '_set.json')
        if not os.path.isfile(p):
            missing.append(p); continue
        with open(p, encoding='utf-8') as f:
            S = json.load(f)
        if not LEAVES:
            S['files'].pop('leaves', None)
        sets[k] = S
        for f in S['files'].values():
            BOX_M[f['file']] = tuple(f['box_m'])
            if not os.path.isfile(os.path.join(SRC, 'fbx', f['file'])):
                missing.append(os.path.join(SRC, 'fbx', f['file']))
        for n, m in S['materials'].items():
            mats.setdefault(n, m)
            for t in m.get('textures', []):
                tex[os.path.splitext(t)[0]] = os.path.join(SRC, 'textures', t)
    missing += [p for p in tex.values() if not os.path.isfile(p)]
    if missing or not sets:
        raise RuntimeError('%s: %d files missing, nothing was made:\n  %s' % (WHO, len(missing), '\n  '.join(missing[:40] or [SRC])))
    return sets, mats, tex


def files_of(sets):
    """[(place, part, file record, content folder)], smallest file first within a place"""
    return [(k, part, f, DEST + '/Meshes/' + os.path.splitext(f['file'])[0]) for k in PLACES for part, f in sorted(sets[k]['files'].items(), key=lambda q: q[1]['triangles'])]


# ------------------------------------------------------------------ textures
def import_textures(tex, bar):
    """In groups of 24, so that the bar moves and Cancel works.  Returns {name: texture}, or None if cancelled."""
    todo = [n for n in sorted(tex) if not have(DEST + '/Textures/' + n)]; make_folder(DEST + '/Textures')
    for i in range(0, len(todo), 24):
        if bar.should_cancel():
            return None
        group = todo[i:i + 24]; bar.enter_progress_frame(len(group), 'pictures %d of %d' % (i + len(group), len(todo))); tasks = []
        for name in group:
            t = unreal.AssetImportTask()
            t.filename = tex[name]; t.destination_path = DEST + '/Textures'; t.destination_name = name
            t.automated = True; t.save = False; t.replace_existing = False
            tasks.append(t)
        AT.import_asset_tasks(tasks)
        for name in group:
            tx = unreal.load_asset(DEST + '/Textures/' + name)
            if tx is None:
                raise RuntimeError('%s: texture did not import: %s' % (WHO, name))
            if '_Color_' in name:
                setp(tx, 'srgb', True)
            else:
                normal = '_Normal_' in name                               # DirectX normal maps (green down), as Unreal expects: no green flip
                c = enum('TextureCompressionSettings', 'TC_NORMALMAP') if normal else enum('TextureCompressionSettings', 'TC_MASKS', 'TC_GRAYSCALE')
                setp(tx, 'srgb', False)
                if c is not None:
                    setp(tx, 'compression_settings', c)
                if normal:
                    setp(tx, 'flip_green_channel', False)
            EAL.save_asset(DEST + '/Textures/' + name, only_if_is_dirty=False)
    return {name: unreal.load_asset(DEST + '/Textures/' + name) for name in tex}


# ------------------------------------------------------------------ material helpers (pin names asked from the editor; unchanged)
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


def texture_param(mat, name, tex, sampler, x, y):
    n = node(mat, 'MaterialExpressionTextureSampleParameter2D', x, y, parameter_name=name, texture=tex)
    s = enum('MaterialSamplerType', sampler)
    if s is not None:
        setp(n, 'sampler_type', s)
    return n


def custom(mat, code, out_type, inputs, x, y, desc):
    n = MEL.create_material_expression(mat, unreal.MaterialExpressionCustom, x, y)
    setp(n, 'code', code); setp(n, 'description', desc)
    t = enum('CustomMaterialOutputType', out_type)
    if t is not None:
        setp(n, 'output_type', t)
    ins = []
    for nm in inputs:
        ci = unreal.CustomInput(); ci.set_editor_property('input_name', nm); ins.append(ci)
    setp(n, 'inputs', ins)
    return n


# ------------------------------------------------------------------ the four parent materials
VARY = ('float3 p = WP / S; float n = 0.5 + 0.25 * (sin(p.x + 1.3 * sin(p.y * 0.7 + p.z * 0.9)) + sin(p.y * 1.3 + 1.1 * sin(p.z * 0.8 + p.x * 0.6)));'
        ' return C * lerp(1.0 - A, 1.0 + A, n);')


def parent_baked(T, first):
    """Colour, normal and roughness pictures on the mesh's own UVs (metres / tile size), times a slow, large light-and-dark variation in world space;
    Emissive = colour x EmissiveAmount (0 by default)."""
    mat = AT.create_asset('M_LM_Baked', DEST + '/Materials', unreal.Material, unreal.MaterialFactoryNew()); setp(mat, 'two_sided', True)          # some thin parts are single sheets
    c = texture_param(mat, 'Color', T[first + '_Color'], 'SAMPLERTYPE_COLOR', -1400, -400)
    n = texture_param(mat, 'Normal', T[first + '_Normal'], 'SAMPLERTYPE_NORMAL', -1400, -100)
    r = texture_param(mat, 'Roughness', T[first + '_Roughness'], 'SAMPLERTYPE_MASKS', -1400, 200)
    wp = node(mat, 'MaterialExpressionWorldPosition', -1400, 500)
    va = scalar(mat, 'VariationAmount', VARIATION, -1400, 650); vs = scalar(mat, 'VariationSizeCm', VARIATION_SIZE_CM, -1400, 750)
    tint = vector(mat, 'Tint', (1.0, 1.0, 1.0), -1400, -650)
    tc = node(mat, 'MaterialExpressionMultiply', -1000, -500); wire(c, tc, 'A', 'RGB'); wire(tint, tc, 'B', 'RGB')
    col = custom(mat, VARY, 'CMOT_FLOAT3', ['C', 'WP', 'S', 'A'], -700, -300, 'slow variation in world space')
    wire(tc, col, 'C'); wire(wp, col, 'WP'); wire(vs, col, 'S'); wire(va, col, 'A')
    met = scalar(mat, 'Metallic', 0.0, -700, 350); ea = scalar(mat, 'EmissiveAmount', 0.0, -700, 500)
    em = node(mat, 'MaterialExpressionMultiply', -400, 450); wire(col, em, 'A'); wire(ea, em, 'B')
    to_property(col, 'MP_BASE_COLOR'); to_property(n, 'MP_NORMAL', 'RGB'); to_property(r, 'MP_ROUGHNESS', 'R'); to_property(met, 'MP_METALLIC'); to_property(em, 'MP_EMISSIVE_COLOR')
    finish_material(mat, DEST + '/Materials/M_LM_Baked', ('MATUSAGE_NANITE',))
    return mat


def parent_plain(asset='M_LM_Plain', vary=VARIATION):
    """One colour with the same variation, roughness and metal; also the parent of the leaves (more variation from leaf to leaf)."""
    mat = AT.create_asset(asset, DEST + '/Materials', unreal.Material, unreal.MaterialFactoryNew()); setp(mat, 'two_sided', True)
    c = vector(mat, 'Colour', (0.3, 0.3, 0.3), -1000, -300); wp = node(mat, 'MaterialExpressionWorldPosition', -1000, 0)
    va = scalar(mat, 'VariationAmount', vary, -1000, 150); vs = scalar(mat, 'VariationSizeCm', VARIATION_SIZE_CM if asset == 'M_LM_Plain' else 6.0, -1000, 250)
    col = custom(mat, VARY, 'CMOT_FLOAT3', ['C', 'WP', 'S', 'A'], -600, -200, 'slow variation in world space')
    wire(c, col, 'C', 'RGB'); wire(wp, col, 'WP'); wire(vs, col, 'S'); wire(va, col, 'A')
    rg = scalar(mat, 'Roughness', 0.8, -600, 200); me = scalar(mat, 'Metallic', 0.0, -600, 300)
    to_property(col, 'MP_BASE_COLOR'); to_property(rg, 'MP_ROUGHNESS'); to_property(me, 'MP_METALLIC')
    finish_material(mat, DEST + '/Materials/' + asset, ('MATUSAGE_NANITE',))
    return mat


def parent_glass():
    """See-through, two-sided, lit per pixel: the cheaper TLM_SURFACE has no highlights at all (Epic's page: only diffuse lighting)."""
    mat = AT.create_asset('M_LM_Glass', DEST + '/Materials', unreal.Material, unreal.MaterialFactoryNew())
    bm = enum('BlendMode', 'BLEND_TRANSLUCENT')
    if bm is not None:
        setp(mat, 'blend_mode', bm)
    setp(mat, 'two_sided', True)
    lm = enum('TranslucencyLightingMode', 'TLM_SURFACE_PER_PIXEL_LIGHTING', 'TLM_SURFACE')
    if lm is not None:
        setp(mat, 'translucency_lighting_mode', lm)
    c = vector(mat, 'Tint', (0.45, 0.55, 0.58), -800, -200); op = scalar(mat, 'Opacity', 0.25, -800, 0); rg = scalar(mat, 'Roughness', 0.05, -800, 120)
    sp = node(mat, 'MaterialExpressionConstant', -800, 240, r=0.9)
    to_property(c, 'MP_BASE_COLOR', 'RGB'); to_property(op, 'MP_OPACITY'); to_property(rg, 'MP_ROUGHNESS'); to_property(sp, 'MP_SPECULAR')
    finish_material(mat, DEST + '/Materials/M_LM_Glass', ())
    return mat


def parent_light():
    """A glowing colour."""
    mat = AT.create_asset('M_LM_Light', DEST + '/Materials', unreal.Material, unreal.MaterialFactoryNew())
    c = vector(mat, 'Colour', (1.0, 0.9, 0.75), -800, -200); st = scalar(mat, 'Strength', 2.0, -800, 0)
    em = node(mat, 'MaterialExpressionMultiply', -500, -100); wire(c, em, 'A', 'RGB'); wire(st, em, 'B')
    to_property(c, 'MP_BASE_COLOR', 'RGB'); to_property(em, 'MP_EMISSIVE_COLOR')
    finish_material(mat, DEST + '/Materials/M_LM_Light', ('MATUSAGE_NANITE',))
    return mat


def build_parents(T, first):
    out = {}
    for name, make in (('M_LM_Baked', lambda: parent_baked(T, first)), ('M_LM_Plain', parent_plain), ('M_LM_Leaf', lambda: parent_plain('M_LM_Leaf', 0.30)), ('M_LM_Glass', parent_glass), ('M_LM_Light', parent_light)):
        p = DEST + '/Materials/' + name; out[name] = unreal.load_asset(p) if have(p) else make()
    return out


def lin(c):
    return unreal.LinearColor(c[0], c[1], c[2], 1.0)


def build_instances(mats, T, P):
    out = {}
    for n, m in sorted(mats.items()):
        name = 'MI_LM_' + safe(n); path = DEST + '/Materials/' + name
        if have(path):
            out['M_LM_' + n] = unreal.load_asset(path); continue
        mi = AT.create_asset(name, DEST + '/Materials', unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        MEL.set_material_instance_parent(mi, P[PARENTS[m['role']]])
        if m['role'] in ('baked', 'window'):
            for pname, t in zip(('Color', 'Normal', 'Roughness'), m['textures']):
                MEL.set_material_instance_texture_parameter_value(mi, pname, T[os.path.splitext(t)[0]])
            MEL.set_material_instance_scalar_parameter_value(mi, 'Metallic', float(m.get('metallic', 0.0)))
            if m['role'] == 'window':               # no patches on glass; a faint glow so that rooms are not black at dusk
                MEL.set_material_instance_scalar_parameter_value(mi, 'VariationAmount', 0.0)
                MEL.set_material_instance_scalar_parameter_value(mi, 'EmissiveAmount', 0.15 * float(m.get('lit', 0.1)))
        elif m['role'] == 'glass':
            MEL.set_material_instance_vector_parameter_value(mi, 'Tint', lin(m['colour']))
        else:
            MEL.set_material_instance_vector_parameter_value(mi, 'Colour', lin(m['colour']))
            for pname, v in (('Roughness', m.get('roughness')), ('Metallic', m.get('metallic'))):
                if v is not None and m['role'] in ('colour', 'leaf'):
                    MEL.set_material_instance_scalar_parameter_value(mi, pname, float(v))
            if m['role'] == 'light':
                MEL.set_material_instance_scalar_parameter_value(mi, 'Strength', min(float(m.get('strength', 1.0)), 20.0))
        MEL.update_material_instance(mi); EAL.save_asset(path, only_if_is_dirty=False); out['M_LM_' + n] = mi
    return out


# ------------------------------------------------------------------ meshes
def set_collision(sm):
    """Collision from the mesh's own triangles (complex as simple), so that nobody walks through a wall.  Same call as q511."""
    sm.get_editor_property('body_setup').set_editor_property('collision_trace_flag', unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)


def make_file(f, part, folder, inst, ui):
    """Imports one FBX (every object its own mesh), measures it, gives the meshes their materials, Nanite and collision, saves them."""
    paths = import_fbx(os.path.join(SRC, 'fbx', f['file']), folder, None, ui)
    if len(paths) != f['objects']:
        raise RuntimeError('%s: stopped at %s: %d meshes came in, wanted %d. They are not saved. Delete %s and tell Claude.' % (WHO, f['file'], len(paths), f['objects'], folder))
    expect_box(f['file'], box_cm(paths), BOX_M[f['file']]); total = 0; lines = []
    for p in paths:
        sm = unreal.load_asset(p); slots = [str(m.get_editor_property('material_slot_name')) for m in sm.get_editor_property('static_materials')]
        keys = [slot if slot in inst else re.sub(r'[._]\d{3}$', '', slot) for slot in slots]
        if not any(k in inst for k in keys):
            raise RuntimeError('%s: stopped at %s: none of its material slots %s is known, so it would stay grey. Tell Claude.' % (WHO, p.split('/')[-1], slots[:6]))
        for i, key in enumerate(keys):
            if key in inst:
                sm.set_material(i, inst[key])
            else:
                warn('%s: no instance for slot %s' % (p.split('/')[-1], slots[i]))
        set_nanite(sm, part != 'glass', full_fallback=True); set_collision(sm); EAL.save_asset(p, only_if_is_dirty=False); n = triangles(sm); total += n; b = sm.get_bounding_box()
        lines.append('    %-62s triangles %6d  slots %2d  size cm %.0f x %.0f x %.0f' % (p.split('/')[-1], n, len(slots), b.max.x - b.min.x, b.max.y - b.min.y, b.max.z - b.min.z))
    say('  %s: %d meshes, %d triangles (file says %d), right size and direction' % (f['file'], len(paths), total, f['triangles'])); REPORT.extend(lines)
    if abs(total - f['triangles']) > 0.02 * f['triangles'] + 2:
        warn('%s: %d triangles in the engine, %d in the file' % (f['file'], total, f['triangles']))


# ------------------------------------------------------------------ run
def main():
    sets, mats, tex = read_inputs(); todo = files_of(sets); there = assets_in(DEST)
    newtex = [t for t in sorted(tex) if DEST + '/Textures/' + t not in there]; newmats = [n for n in sorted(mats) if DEST + '/Materials/MI_LM_' + safe(n) not in there]
    done = {folder: len(assets_in(folder)) for k, part, f, folder in todo}
    say('%s: %s: %d pictures (%d new), %d material instances (%d new), %d files; %d assets already in %s' % (WHO, ', '.join(PLACES), len(tex), len(newtex), len(mats), len(newmats), len(todo), len(there), DEST))
    for k, part, f, folder in todo:
        say('  %-34s %3d meshes %6d triangles%s' % (f['file'], f['objects'], f['triangles'], '   already there' if done[folder] >= f['objects'] else ('   HALF DONE (%d)' % done[folder] if done[folder] else '')))
    if DRY_RUN:
        d = unsaved()
        if d:
            say('  a real run would stop now: unsaved changes in %s' % d[:10])
        if there and not RESUME:
            say('  a real run would stop now: the folder already holds %d assets (set RESUME = True to carry on in it)' % len(there))
        say('%s: DRY RUN, nothing changed.  Set DRY_RUN = False at the top to import.' % WHO)
        return
    stop_if_unsaved(DEST)
    if there and not RESUME:
        raise RuntimeError('%s: stopped, nothing was made: %s already holds %d assets.  Set RESUME = True to keep them and make the missing ones, or delete the folder.' % (WHO, DEST, len(there)))
    half = [folder for k, part, f, folder in todo if 0 < done[folder] < f['objects']]
    if half:
        raise RuntimeError('%s: stopped, these folders are half done; delete them and run again with RESUME = True: %s' % (WHO, half))
    t0 = time.time(); todo = [q for q in todo if not done[q[3]]]
    with unreal.ScopedSlowTask(len(newtex) + 10 + 10 * len(todo), 'New places') as bar:
        bar.make_dialog(True); T0 = import_textures(tex, bar)
        if T0 is None:
            say('%s: stopped by Cancel among the pictures; carry on later with RESUME = True.' % WHO); return
        T = {}
        for name, tx in T0.items():                         # 'T_LM_brick_Color_2K' -> key 'T_LM_brick_Color'
            T[re.sub(r'_(2K|1K|512)$', '', name)] = tx; T[name] = tx
        bar.enter_progress_frame(10, 'materials'); make_folder(DEST + '/Materials')
        P = build_parents(T, 'T_LM_' + sorted(n for n, m in mats.items() if m['role'] == 'baked')[0]); inst = build_instances(mats, T, P)
        for k, part, f, folder in todo:
            if bar.should_cancel():
                say('%s: stopped by Cancel; what is made so far is finished and saved.  Carry on later with RESUME = True.' % WHO); break
            bar.enter_progress_frame(10, f['file']); make_file(f, part, folder, inst, fbx_options(combine=False))
    leftovers(DEST)
    say('%s: %d assets in %s, %.0f s, %d warnings' % (WHO, len(assets_in(DEST)), DEST, time.time() - t0, len(WARN)))


run = with_report('new_places_import')(main)

if __name__ != 'import_new_places_into_unreal_2026-12-24_r2':              # run as a file: do it now.  Imported as a module: wait for run()
    run()
