"""STRICT stand-in for Unreal's `unreal` module (Claude, 24 Dec 2026).  Not Unreal.
Every class, enum member, property and method here is one that Epic's Python API pages for 5.8 list, or one that this project's
own scripts have used in the owner's Unreal 5.8.4 (q117, q504, q511, phase 3 swatches).  Anything else raises.  Every call is logged.
Import behaviour follows what was found on the web about 5.8:
  route 'interchange' (5.8's default): AssetImportTask.destination_name is ignored; with transform_vertex_to_absolute the mesh comes in
      at the right size, without it the numbers stay in metres (1/100) and the node's -90 degree turn is lost; no options object = materials are made too.
  route 'legacy' (Interchange.FeatureFlags.Import.FBX 0): destination_name works; 1/100 unless convert_scene_unit is on.
Environment: STANDIN_ROUTE, STANDIN_ROOT (folder that stands for the project), STANDIN_DIRTY=1 (the owner has unsaved work), STANDIN_FAIL='import:5' | 'save:40' | ...,
STANDIN_STATE (json of what an earlier run saved), STANDIN_NANITE=0 (Nanite data is not built), STANDIN_VTA=0 (user default for transform_vertex_to_absolute)."""
import sys, os as _os, json as _json, struct as _struct, re as _re
sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), 'work'))
import fbxhead as _H
_px = _os.path if _os.path.__name__ == 'posixpath' else __import__('posixpath')
_open = open
_mk = __import__('functools').partial(_os.makedirs, exist_ok=True)
E = _os.environ
ROUTE = E.get('STANDIN_ROUTE', 'interchange'); ROOT = E.get('STANDIN_ROOT', ''); FAIL = E.get('STANDIN_FAIL', ''); WINROOT = 'C:/Town/'
FOLDERS = set(); LOG = []; COUNT = {}; NOTES = []; CVAR = {'Interchange.FeatureFlags.Import.FBX': 1 if ROUTE == 'interchange' else 0, 'r.Nanite': 1, 'r.Nanite.Foliage': int(E.get('STANDIN_FOLIAGE', '0'))}
SAVED = []; ASSETS = {}; ACTORS = []; TICKS = {}; SHOTS = []; OUT = []


class _Stop(Exception): pass


def _count(k):
    COUNT[k] = COUNT.get(k, 0) + 1
    if FAIL and FAIL.split(':')[0] == k and COUNT[k] == int(FAIL.split(':')[1]):
        raise RuntimeError('STAND-IN: pretend failure at %s number %d' % (k, COUNT[k]))


def _log(what, *a):
    LOG.append((what,) + tuple(str(x)[:200] for x in a))


def _note(msg):
    NOTES.append(msg); _log('NOTE', msg)


def _local(p):
    q = str(p).replace('\\', '/')
    if q.lower().startswith(WINROOT.lower()): return _px.join(ROOT, q[len(WINROOT):])
    if q.startswith('/') : return q
    raise Exception('STAND-IN: path is not absolute or not in the project: %r' % (p,))


# ---------------------------------------------------------------- enums
class _EnumV:
    def __init__(s, cls, name): s._cls = cls; s.name = name
    def __repr__(s): return '<%s.%s>' % (s._cls, s.name)
    __str__ = __repr__
    def __eq__(s, o): return isinstance(o, _EnumV) and (s._cls, s.name) == (o._cls, o.name)
    def __hash__(s): return hash((s._cls, s.name))


class _EnumMeta(type):
    def __getattr__(c, n): raise AttributeError("type object '%s' has no attribute '%s'" % (c.__name__, n))


def _enum(name, members):
    d = {m: _EnumV(name, m) for m in members.split()}; d['_is_enum'] = True
    globals()[name] = _EnumMeta(name, (), d)


_enum('MaterialUsage', 'MATUSAGE_SKELETAL_MESH MATUSAGE_INSTANCED_STATIC_MESHES MATUSAGE_NANITE MATUSAGE_STATIC_MESH MATUSAGE_VOXELS MATUSAGE_STATIC_LIGHTING')
_enum('MaterialProperty', 'MP_AMBIENT_OCCLUSION MP_ANISOTROPY MP_BASE_COLOR MP_EMISSIVE_COLOR MP_METALLIC MP_NORMAL MP_OPACITY MP_OPACITY_MASK MP_REFRACTION MP_ROUGHNESS MP_SPECULAR MP_SUBSURFACE_COLOR MP_TANGENT MP_WORLD_POSITION_OFFSET')
_enum('MaterialShadingModel', 'MSM_UNLIT MSM_DEFAULT_LIT MSM_SUBSURFACE MSM_PREINTEGRATED_SKIN MSM_CLEAR_COAT MSM_SUBSURFACE_PROFILE MSM_TWO_SIDED_FOLIAGE MSM_HAIR MSM_CLOTH MSM_EYE MSM_SINGLE_LAYER_WATER MSM_THIN_TRANSLUCENT MSM_FROM_MATERIAL_EXPRESSION')
_enum('BlendMode', 'BLEND_OPAQUE BLEND_MASKED BLEND_TRANSLUCENT BLEND_ADDITIVE BLEND_MODULATE')
_enum('TranslucencyLightingMode', 'TLM_VOLUMETRIC_NON_DIRECTIONAL TLM_VOLUMETRIC_DIRECTIONAL TLM_VOLUMETRIC_PER_VERTEX_NON_DIRECTIONAL TLM_VOLUMETRIC_PER_VERTEX_DIRECTIONAL TLM_SURFACE TLM_SURFACE_PER_PIXEL_LIGHTING')
_enum('TextureCompressionSettings', 'TC_ALPHA TC_BC7 TC_DEFAULT TC_DISPLACEMENTMAP TC_DISTANCE_FIELD_FONT TC_EDITOR_ICON TC_GRAYSCALE TC_HALF_FLOAT TC_HDR TC_HDR_COMPRESSED TC_HDR_F32 TC_MASKS TC_NORMALMAP TC_SINGLE_FLOAT TC_VECTOR_DISPLACEMENTMAP')
_enum('MaterialSamplerType', 'SAMPLERTYPE_COLOR SAMPLERTYPE_GRAYSCALE SAMPLERTYPE_ALPHA SAMPLERTYPE_NORMAL SAMPLERTYPE_MASKS SAMPLERTYPE_LINEAR_COLOR SAMPLERTYPE_LINEAR_GRAYSCALE')
_enum('CustomMaterialOutputType', 'CMOT_FLOAT1 CMOT_FLOAT2 CMOT_FLOAT3 CMOT_FLOAT4 CMOT_MATERIAL_ATTRIBUTES')
_enum('NaniteShapePreservation', 'NONE PRESERVE_AREA VOXELIZE')
_enum('NaniteFallbackTarget', 'AUTO PERCENT_TRIANGLES RELATIVE_ERROR')
_enum('NaniteGenerateFallback', 'PLATFORM_DEFAULT ENABLED')
_enum('CollisionTraceFlag', 'CTF_USE_DEFAULT CTF_USE_SIMPLE_AND_COMPLEX CTF_USE_SIMPLE_AS_COMPLEX CTF_USE_COMPLEX_AS_SIMPLE')
_enum('FBXImportType', 'FBXIT_STATIC_MESH FBXIT_SKELETAL_MESH FBXIT_ANIMATION')
_enum('FBXNormalImportMethod', 'FBXNIM_COMPUTE_NORMALS FBXNIM_IMPORT_NORMALS FBXNIM_IMPORT_NORMALS_AND_TANGENTS')
_enum('VertexColorImportOption', 'REPLACE IGNORE OVERRIDE')
_enum('ComponentMobility', 'STATIC STATIONARY MOVABLE')
_enum('AutoExposureMethod', 'AEM_HISTOGRAM AEM_BASIC AEM_MANUAL')
_enum('PCGCoordinateSpace', 'WORLD ORIGINAL_COMPONENT LOCAL_COMPONENT')
_enum('PCGComponentGenerationTrigger', 'GENERATE_ON_LOAD GENERATE_ON_DEMAND GENERATE_AT_RUNTIME')
_enum('MaterialParameterAssociation', 'LAYER_PARAMETER BLEND_PARAMETER GLOBAL_PARAMETER')


# ---------------------------------------------------------------- values
class _Val:
    F = ()
    def __init__(s, *a, **k):
        d = dict.fromkeys(s.F, 0.0)
        if len(a) > len(s.F): raise TypeError('%s takes at most %d values' % (type(s).__name__, len(s.F)))
        d.update(zip(s.F, a))
        for q, v in k.items():
            if q not in s.F: raise TypeError("'%s' is an invalid keyword argument for %s" % (q, type(s).__name__))
            d[q] = v
        for q, v in d.items():
            if not isinstance(v, (int, float)) and type(s).__name__ != 'Transform': raise TypeError('%s.%s wants a number, got %r' % (type(s).__name__, q, v))
            if isinstance(v, float) and v != v: raise ValueError('NaN in ' + type(s).__name__)
        s.__dict__.update(d)
    def __repr__(s): return '%s(%s)' % (type(s).__name__, ', '.join('%s=%s' % (f, round(getattr(s, f), 3) if isinstance(getattr(s, f), (int, float)) else getattr(s, f)) for f in s.F))


class Vector(_Val): F = ('x', 'y', 'z')
class Vector2D(_Val): F = ('x', 'y')
class Rotator(_Val): F = ('roll', 'pitch', 'yaw')
class Vector4(_Val): F = ('x', 'y', 'z', 'w')
class Color:
    def __init__(s, b=0, g=0, r=0, a=0): s.b, s.g, s.r, s.a = b, g, r, a
class LinearColor(_Val): F = ('r', 'g', 'b', 'a')
class Box:
    def __init__(s, lo, hi): s.min = lo; s.max = hi
class Transform:
    def __init__(s, location=None, rotation=None, scale=None): s.translation = location; s.rotation = rotation; s.scale3d = scale


# ---------------------------------------------------------------- objects with checked properties
class _Obj:
    P = {}; RO = (); DIRECT = ()
    def __init__(s):
        object.__setattr__(s, '_p', {})
        for c in reversed(type(s).__mro__):
            for k, v in getattr(c, 'P', {}).items() if 'P' in c.__dict__ else (): s._p[k] = v() if callable(v) and not isinstance(v, (_EnumV,)) else v
        object.__setattr__(s, '_name', type(s).__name__); object.__setattr__(s, '_path', None)
    def get_editor_property(s, n):
        if n not in s._p: raise Exception("%s: Failed to find property '%s' for attribute '%s' on '%s'" % (type(s).__name__, n, n, type(s).__name__))
        return s._p[n]
    def set_editor_property(s, n, v, notify_mode=None):
        if n not in s._p: raise Exception("%s: Failed to find property '%s' for attribute '%s' on '%s'" % (type(s).__name__, n, n, type(s).__name__))
        if n in s.RO: raise Exception("%s: Property '%s' is read-only and cannot be set" % (type(s).__name__, n))
        old = s._p[n]
        if isinstance(old, bool) and not isinstance(v, bool): raise TypeError("NativizeProperty: Cannot nativize '%s' as '%s' (BoolProperty)" % (type(v).__name__, n))
        if isinstance(old, _EnumV) and not (isinstance(v, _EnumV) and v._cls == old._cls): raise TypeError("NativizeProperty: Cannot nativize '%r' as '%s' (EnumProperty %s)" % (v, n, old._cls))
        if isinstance(old, float) and not isinstance(old, bool) and not isinstance(v, (int, float)): raise TypeError("NativizeProperty: Cannot nativize '%s' as '%s' (FloatProperty)" % (type(v).__name__, n))
        if isinstance(old, str) and not isinstance(v, str): raise TypeError("NativizeProperty: Cannot nativize '%s' as '%s' (StrProperty)" % (type(v).__name__, n))
        if isinstance(old, int) and not isinstance(old, bool) and not isinstance(v, int): raise TypeError("NativizeProperty: Cannot nativize '%s' as '%s' (IntProperty)" % (type(v).__name__, n))
        s._p[n] = v; _log('set_editor_property', type(s).__name__, s._name, n, v); s._touched(n)
    def _touched(s, n=None):
        if s._path and s._path in ASSETS: ASSETS[s._path]['dirty'] = True
    def get_class(s): return _Class(type(s))
    def get_name(s): return s._name
    def get_path_name(s): return '%s.%s' % (s._path, s._name) if s._path else s._name
    def modify(s, always_mark_dirty=True): return True
    def __setattr__(s, n, v):
        if n in s.DIRECT: return s.set_editor_property(n, v)
        raise AttributeError("'%s' object has no attribute '%s' that a script may set" % (type(s).__name__, n))
    def __getattr__(s, n):
        if n.startswith('__'): raise AttributeError(n)
        if n in object.__getattribute__(s, 'DIRECT'): return s._p[n]
        raise AttributeError("'%s' object has no attribute '%s'" % (type(s).__name__, n))
    @classmethod
    def static_class(c): return _Class(c)


class _Class:
    def __init__(s, c): s._c = c
    def get_name(s): return s._c.__name__


class Package(_Obj):
    pass


def _pkg(name):
    p = Package(); object.__setattr__(p, '_name', name); return p


# --- assets
class Texture(_Obj): pass
class Texture2D(Texture):
    P = dict(srgb=True, compression_settings=TextureCompressionSettings.TC_DEFAULT, flip_green_channel=False, max_texture_size=0, virtual_texture_streaming=False)
class MaterialInterface(_Obj): pass
class Material(MaterialInterface):
    P = dict(two_sided=False, blend_mode=BlendMode.BLEND_OPAQUE, shading_model=MaterialShadingModel.MSM_DEFAULT_LIT, translucency_lighting_mode=TranslucencyLightingMode.TLM_VOLUMETRIC_NON_DIRECTIONAL,
             tangent_space_normal=True, screen_space_reflections=False, used_with_nanite=False, used_with_instanced_static_meshes=False, used_with_voxels=False, automatically_set_usage_in_editor=True)
    def __init__(s): super().__init__(); object.__setattr__(s, '_nodes', []); object.__setattr__(s, '_props', {}); object.__setattr__(s, '_usage', set()); object.__setattr__(s, '_compiled', 0)
class MaterialInstance(MaterialInterface): pass
class MaterialInstanceBasePropertyOverrides(_Obj):
    P = dict(override_two_sided=False, two_sided=False, override_blend_mode=False, blend_mode=BlendMode.BLEND_OPAQUE, override_shading_model=False, shading_model=MaterialShadingModel.MSM_DEFAULT_LIT)
class MaterialInstanceConstant(MaterialInstance):
    P = dict(parent=None, base_property_overrides=MaterialInstanceBasePropertyOverrides)
    def __init__(s): super().__init__(); object.__setattr__(s, '_params', {})
class MaterialFactoryNew(_Obj): pass
class MaterialInstanceConstantFactoryNew(_Obj): pass
class StaticMaterial(_Obj):
    P = dict(material_interface=None, material_slot_name='', imported_material_slot_name='')
class BodySetup(_Obj):
    P = dict(collision_trace_flag=CollisionTraceFlag.CTF_USE_DEFAULT)
class MeshNaniteSettings(_Obj):
    P = dict(enabled=False, shape_preservation=NaniteShapePreservation.NONE, fallback_target=NaniteFallbackTarget.AUTO, fallback_percent_triangles=1.0, fallback_relative_error=1.0, keep_percent_triangles=1.0,
             trim_relative_error=0.0, generate_fallback=NaniteGenerateFallback.PLATFORM_DEFAULT, voxel_ndf=True, voxel_opacity=False, explicit_tangents=False, lerp_u_vs=True, position_precision=-2147483648, normal_precision=-1)
    DIRECT = tuple(P)
class MeshBuildSettings(_Obj):
    P = dict(use_full_precision_u_vs=False, build_scale3d=None, recompute_normals=False, recompute_tangents=True, generate_lightmap_u_vs=False, use_mikk_t_space=True, remove_degenerates=False, distance_field_resolution_scale=1.0)
    DIRECT = tuple(P)
class StaticMesh(_Obj):
    P = dict(static_materials=list, nanite_settings=MeshNaniteSettings, body_setup=BodySetup)
    def __init__(s): super().__init__(); object.__setattr__(s, '_box', None); object.__setattr__(s, '_tris', 0); object.__setattr__(s, '_builds', 0); object.__setattr__(s, '_colours', False)
    def get_editor_property(s, n):
        v = super().get_editor_property(n)
        if n == 'nanite_settings':                                    # a struct: Python gets a copy
            c = MeshNaniteSettings(); c._p.update(v._p); return c
        if n == 'static_materials':
            out = []
            for m in v: c = StaticMaterial(); c._p.update(m._p); out.append(c)
            return out
        return v
    def set_material(s, i, m):
        L = s._p['static_materials']
        if not (isinstance(i, int) and 0 <= i < len(L)): _note('set_material on a slot that is not there: %s %s' % (s._name, i)); return
        if not isinstance(m, MaterialInterface): raise TypeError('set_material wants a MaterialInterface, got %r' % (m,))
        L[i]._p['material_interface'] = m; _log('StaticMesh.set_material', s._path, i, m._name); s._touched()
        _usage(m, s)
    def get_bounding_box(s): return Box(Vector(*s._box[0]), Vector(*s._box[1]))
    def get_num_triangles(s, lod): return int(s._tris * (0.31 if s._p['nanite_settings'].enabled and s._p['nanite_settings']._p['fallback_target'].name != 'PERCENT_TRIANGLES' and s._tris > 2000 else 1.0))
    def get_num_nanite_triangles(s): return s._tris if s._p['nanite_settings'].enabled and E.get('STANDIN_NANITE') != '0' else 0
    def get_num_lods(s): return 1


def _usage(m, sm):
    """The editor switches a missing usage flag on by itself and leaves the material unsaved."""
    b = m
    while isinstance(b, MaterialInstanceConstant): b = b._p['parent']
    if isinstance(b, Material) and sm._p['nanite_settings'].enabled and 'MATUSAGE_NANITE' not in b._usage and b._p['blend_mode'].name == 'BLEND_OPAQUE':
        b._usage.add('MATUSAGE_NANITE'); b._touched(); _note('material %s was used on a Nanite mesh without that usage set: the editor sets it and leaves the material unsaved' % b._name)


# --- material nodes
class MaterialExpression(_Obj):
    INS = (); OUTS = ('',)
def _node(name, ins, outs, **props):
    globals()[name] = type(name, (MaterialExpression,), dict(INS=ins, OUTS=outs, P=dict(props, desc='')))
_node('MaterialExpressionScalarParameter', (), ('',), parameter_name='None', default_value=0.0, group='None')
_node('MaterialExpressionVectorParameter', (), ('RGB', 'R', 'G', 'B', 'A'), parameter_name='None', default_value=None, group='None')
_node('MaterialExpressionTextureSampleParameter2D', ('UVs', 'Tex', 'Apply View MipBias'), ('RGB', 'R', 'G', 'B', 'A', 'RGBA'), parameter_name='None', texture=None, sampler_type=MaterialSamplerType.SAMPLERTYPE_COLOR, group='None')
_node('MaterialExpressionVertexColor', (), ('RGB', 'R', 'G', 'B', 'A'))
_node('MaterialExpressionTextureCoordinate', (), ('',), coordinate_index=0, u_tiling=1.0, v_tiling=1.0)
_node('MaterialExpressionWorldPosition', (), ('XYZ', 'XY', 'Z'))
_node('MaterialExpressionConstant', (), ('',), r=0.0)
_node('MaterialExpressionMultiply', ('A', 'B'), ('',), const_a=0.0, const_b=1.0)
_node('MaterialExpressionAdd', ('A', 'B'), ('',), const_a=0.0, const_b=1.0)
_node('MaterialExpressionFresnel', ('ExponentIn', 'BaseReflectFractionIn', 'Normal'), ('',), exponent=5.0, base_reflect_fraction=0.04)
_node('MaterialExpressionTwoSidedSign', (), ('',))
_node('MaterialExpressionPerInstanceRandom', (), ('',))
_node('MaterialExpressionPerInstanceCustomData', ('DefaultValue',), ('',), data_index=0, const_default_value=0.0)
_node('MaterialExpressionLinearInterpolate', ('A', 'B', 'Alpha'), ('',), const_a=0.0, const_b=1.0, const_alpha=0.5)
class CustomInput(_Obj): P = dict(input_name='None')
class MaterialExpressionCustom(MaterialExpression):
    OUTS = ('',); P = dict(code='', description='', output_type=CustomMaterialOutputType.CMOT_FLOAT3, inputs=list, desc='')


class MaterialEditingLibrary:
    @staticmethod
    def create_material_expression(material, expression_class, node_pos_x=0, node_pos_y=0):
        assert isinstance(material, Material) and issubclass(expression_class, MaterialExpression), (material, expression_class)
        n = expression_class(); object.__setattr__(n, '_name', '%s_%d' % (expression_class.__name__, len(material._nodes))); object.__setattr__(n, '_mat', material); object.__setattr__(n, '_in', {}); material._nodes.append(n); material._touched(); _log('create_material_expression', material._name, n._name); return n
    @staticmethod
    def _ins(e): return tuple(i._p['input_name'] for i in e._p['inputs']) if isinstance(e, MaterialExpressionCustom) else e.INS
    @staticmethod
    def get_material_expression_output_names(material_expression): return list(material_expression.OUTS)
    @staticmethod
    def get_material_expression_input_names(material_expression): return list(MaterialEditingLibrary._ins(material_expression))
    @staticmethod
    def connect_material_expressions(from_expression, from_output_name, to_expression, to_input_name):
        ins = MaterialEditingLibrary._ins(to_expression); ok = (from_output_name == '' or from_output_name in from_expression.OUTS) and (to_input_name in ins or (to_input_name == '' and ins)) and from_expression._mat is to_expression._mat
        _log('connect', from_expression._name, from_output_name, to_expression._name, to_input_name, ok)
        if ok: to_expression._in[to_input_name or ins[0]] = (from_expression, from_output_name)
        else: _note('connection refused: %s.%s -> %s.%s' % (from_expression._name, from_output_name, to_expression._name, to_input_name))
        return bool(ok)
    @staticmethod
    def connect_material_property(from_expression, from_output_name, property_):
        if not (isinstance(property_, _EnumV) and property_._cls == 'MaterialProperty'): raise TypeError('connect_material_property wants a MaterialProperty')
        ok = from_output_name == '' or from_output_name in from_expression.OUTS; from_expression._mat._props[property_.name] = from_expression if ok else None; _log('connect_property', from_expression._mat._name, from_expression._name, from_output_name, property_, ok)
        if not ok: _note('property connection refused: %s.%s' % (from_expression._name, from_output_name))
        return bool(ok)
    @staticmethod
    def set_material_usage(material, usage): _note('set_material_usage is marked deprecated in 5.8') if not COUNT.get('depr') else None; COUNT['depr'] = 1; return MaterialEditingLibrary.set_base_material_usage(material, usage, True)
    @staticmethod
    def has_material_usage(material, usage): return usage.name in material._usage
    @staticmethod
    def set_base_material_usage(material, usage, value=True):
        if not (isinstance(usage, _EnumV) and usage._cls == 'MaterialUsage'): raise TypeError('usage')
        material._usage.add(usage.name); material._touched(); _log('usage', material._name, usage); return True
    @staticmethod
    def recompile_material(material):
        _count('recompile'); errs = []
        for n in material._nodes:
            if isinstance(n, MaterialExpressionCustom):
                for i in MaterialEditingLibrary._ins(n):
                    if i not in n._in: errs.append('Custom node %s: missing input %s' % (n._name, i))
                for w in set(_re.findall(r'\b[A-Za-z_][A-Za-z_0-9]*\b', n._p['code'])) - set(MaterialEditingLibrary._ins(n)) - set('return saturate lerp float float2 float3 float4 sin cos x y z xyz n p'.split()): errs.append('Custom node %s: undeclared identifier %s' % (n._name, w))
            if isinstance(n, MaterialExpressionTextureSampleParameter2D):
                t = n._p['texture']; want = {'TC_NORMALMAP': 'NORMAL', 'TC_MASKS': 'MASKS', 'TC_GRAYSCALE': 'LINEAR_GRAYSCALE'}.get(t._p['compression_settings'].name, 'COLOR' if t._p['srgb'] else 'LINEAR_COLOR') if t else 'NONE'
                if n._p['sampler_type'].name != 'SAMPLERTYPE_' + want: errs.append('%s: sampler type is %s, should be %s for %s' % (n._name, n._p['sampler_type'].name, want, t and t._name))
        object.__setattr__(material, '_compiled', material._compiled + 1); _log('recompile_material', material._name, errs)
        if errs: _note('material %s would not compile: %s' % (material._name, errs[:3]))
        return errs
    @staticmethod
    def set_material_instance_parent(instance, new_parent):
        assert isinstance(new_parent, MaterialInterface); instance._p['parent'] = new_parent; instance._touched()
    @staticmethod
    def _names(mi, cls):
        b = mi._p['parent']
        while isinstance(b, MaterialInstanceConstant): b = b._p['parent']
        return {n._p['parameter_name'] for n in b._nodes if isinstance(n, cls)} if b else set()
    @staticmethod
    def _setp(mi, name, v, cls):
        ok = name in MaterialEditingLibrary._names(mi, cls)
        if not ok: _note('parameter %s is not in the parent of %s' % (name, mi._name))
        mi._params[name] = v; mi._touched(); _log('MI param', mi._name, name, v); return ok
    @staticmethod
    def set_material_instance_scalar_parameter_value(instance, parameter_name, value, association=None):
        if not isinstance(value, (int, float)): raise TypeError('scalar'); 
        return MaterialEditingLibrary._setp(instance, parameter_name, value, MaterialExpressionScalarParameter)
    @staticmethod
    def set_material_instance_vector_parameter_value(instance, parameter_name, value, association=None):
        if not isinstance(value, LinearColor): raise TypeError('vector')
        return MaterialEditingLibrary._setp(instance, parameter_name, value, MaterialExpressionVectorParameter)
    @staticmethod
    def set_material_instance_texture_parameter_value(instance, parameter_name, value, association=None):
        if not isinstance(value, Texture): raise TypeError('texture')
        return MaterialEditingLibrary._setp(instance, parameter_name, value._name, MaterialExpressionTextureSampleParameter2D)
    @staticmethod
    def update_material_instance(instance): _log('update_material_instance', instance._name)


# --- import options
class CustomBase(_Obj): pass
class FbxStaticMeshImportData(_Obj):
    P = dict(combine_meshes=False, auto_generate_collision=True, generate_lightmap_u_vs=True, remove_degenerates=True, build_nanite=False, vertex_color_import_option=VertexColorImportOption.IGNORE, normal_import_method=FBXNormalImportMethod.FBXNIM_COMPUTE_NORMALS,
             convert_scene=True, convert_scene_unit=False, force_front_x_axis=False, transform_vertex_to_absolute=(E.get('STANDIN_VTA', '1') == '1'), bake_pivot_in_vertex=False, import_uniform_scale=1.0, one_convex_hull_per_ucx=True, build_reversed_index_buffer=False,
             compute_weighted_normals=True, import_mesh_lo_ds=False, reorder_material_to_fbx_order=True, static_mesh_lod_group='None')
class FbxImportUI(_Obj):
    P = dict(import_mesh=True, import_as_skeletal=False, import_materials=True, import_textures=True, import_animations=True, automated_import_should_detect_type=True, mesh_type_to_import=FBXImportType.FBXIT_STATIC_MESH, original_import_type=FBXImportType.FBXIT_STATIC_MESH, static_mesh_import_data=FbxStaticMeshImportData, override_full_name=True, create_physics_asset=True)
class AssetImportTask(_Obj):
    P = dict(filename='', destination_path='', destination_name='', automated=False, save=False, replace_existing=False, replace_existing_settings=False, options=None, factory=None, imported_object_paths=list, async_=False)
    DIRECT = ('filename', 'destination_path', 'destination_name', 'automated', 'save', 'replace_existing', 'replace_existing_settings', 'options', 'factory', 'async_')
    def get_objects(s): return [ASSETS[p.split('.')[0]]['obj'] for p in s._p['imported_object_paths'][:1]]


# ---------------------------------------------------------------- the content browser
def _add(path, obj, cls_dirty=True):
    if not _re.match(r'^/Game(/[A-Za-z0-9_\-]+)+$', path): raise Exception('STAND-IN: not a valid asset path: ' + path)
    disk = WINROOT + 'Content/' + path[6:] + '.uasset'
    if len(disk) > 259: _note('path of %d characters: %s' % (len(disk), disk))
    object.__setattr__(obj, '_name', path.split('/')[-1]); object.__setattr__(obj, '_path', path); ASSETS[path] = dict(obj=obj, dirty=True, saved=False); return obj


def _norm(p): return str(p).split('.')[0]


class EditorAssetLibrary:
    @staticmethod
    def does_asset_exist(asset_path): _log('does_asset_exist', asset_path); return _norm(asset_path) in ASSETS
    @staticmethod
    def does_directory_exist(directory_path):                       # strict: a folder counts once something in it is saved or it was made on purpose (the page does not say which)
        d = str(directory_path).rstrip('/'); return d in FOLDERS or any(p.startswith(d + '/') and a['saved'] for p, a in ASSETS.items()) or (E.get('STANDIN_DIRS') != 'disk' and any(p.startswith(d + '/') for p in ASSETS))
    @staticmethod
    def make_directory(directory_path): d = str(directory_path).rstrip('/'); _log('make_directory', d); FOLDERS.add(d); [FOLDERS.add(d.rsplit('/', i)[0]) for i in range(1, d.count('/') - 1)]; return True
    @staticmethod
    def list_assets(directory_path, recursive=True, include_folder=False):
        d = str(directory_path).rstrip('/') + '/'; return sorted('%s.%s' % (p, p.split('/')[-1]) for p in ASSETS if p.startswith(d) and (recursive or '/' not in p[len(d):]))
    @staticmethod
    def load_asset(asset_path): return load_asset(asset_path)
    @staticmethod
    def save_asset(asset_to_save, only_if_is_dirty=True):
        if not isinstance(asset_to_save, str): raise TypeError('save_asset wants a path (str), got %r' % type(asset_to_save).__name__)
        p = _norm(asset_to_save); _count('save'); a = ASSETS.get(p); _log('save_asset', p, 'saved' if a else 'NOT FOUND')
        if not a: _note('save_asset on something that is not there: ' + p); return False
        if a['dirty'] or not only_if_is_dirty: a.update(dirty=False, saved=True); SAVED.append(p)
        return True
    @staticmethod
    def save_loaded_asset(asset_to_save, only_if_is_dirty=True): return EditorAssetLibrary.save_asset(asset_to_save._path, only_if_is_dirty)
    @staticmethod
    def rename_asset(source_asset_path, destination_asset_path):
        s, d = _norm(source_asset_path), _norm(destination_asset_path); _log('RENAME', s, d)
        if s not in ASSETS or d in ASSETS: return False
        a = ASSETS.pop(s); a['dirty'] = True; ASSETS[d] = a; object.__setattr__(a['obj'], '_name', d.split('/')[-1]); object.__setattr__(a['obj'], '_path', d); return True
    @staticmethod
    def duplicate_asset(source_asset_path, destination_asset_path):
        import copy
        q, d = _norm(source_asset_path), _norm(destination_asset_path); _log('duplicate_asset', q, d)
        if q not in ASSETS or d in ASSETS: return None
        a = ASSETS[q]; o = a['obj']; n = type(o)(); object.__setattr__(n, '_p', dict(o._p)); n._p['static_materials'] = [copy.copy(m) for m in o._p.get('static_materials') or []]
        for m in n._p['static_materials']: object.__setattr__(m, '_p', dict(m._p))
        for k in ('_box', '_tris', '_builds', '_colours'):
            if hasattr(o, k): object.__setattr__(n, k, getattr(o, k))
        object.__setattr__(n, '_name', d.split('/')[-1]); object.__setattr__(n, '_path', d); ASSETS[d] = dict(a, obj=n, dirty=True, saved=False); return n
    @staticmethod
    def delete_asset(asset_path_to_delete): _log('DELETE', asset_path_to_delete); return ASSETS.pop(_norm(asset_path_to_delete), None) is not None


_EXTRA = {'/Engine/BasicShapes/Plane': 1, '/Engine/BasicShapes/Cube': 1}


def load_asset(name, type=None):
    p = _norm(name); _log('load_asset', p)
    if p in _EXTRA:
        m = StaticMesh(); object.__setattr__(m, '_name', p.split('/')[-1]); object.__setattr__(m, '_path', p); object.__setattr__(m, '_box', ((-50, -50, 0), (50, 50, 0))); return m
    a = ASSETS.get(p); return a['obj'] if a else None


# ---------------------------------------------------------------- importing
_CACHE = E.get('STANDIN_CACHE') or (_os.path.join(_px.dirname(_px.dirname(_px.abspath(__file__))), 'work', 'fbx_cache.json'))
_fc = _json.load(_open(_CACHE)) if _px.isfile(_CACHE) else {}


def _fbx(p):
    st = _os.stat(p); k = '%s|%d|%d' % (_px.realpath(p), st.st_size, int(st.st_mtime))
    if k not in _fc:
        v, top = _H.read(p); gs = _H.props70(_H.find(top, 'GlobalSettings')[0]); ob = _H.find(top, 'Objects')[0]; con = [c[1] for c in _H.find(top, 'Connections')[0][2]]; L = []
        mats = {m[1][0]: m[1][1].split('\x00')[0] for m in _H.find(ob[2], 'Material')}; geo = {g[1][0]: g for g in _H.find(ob[2], 'Geometry')}
        for m in _H.find(ob[2], 'Model'):
            mid = m[1][0]; kids = [c[1] for c in con if c[2] == mid]; g = [geo[i] for i in kids if i in geo][0]; a = _H.find(g[2], 'Vertices')[0][1][0]; idx = _H.find(g[2], 'PolygonVertexIndex')[0][1][0]; np_ = sum(1 for i in idx if i < 0)
            L.append(dict(node=m[1][1].split('\x00')[0], mesh=g[1][1].split('\x00')[0], mats=[mats[i] for i in kids if i in mats], lo=[min(a[i::3]) for i in range(3)], hi=[max(a[i::3]) for i in range(3)], tris=len(idx) - 2 * np_, colours=any(c[0] == 'LayerElementColor' for c in g[2]), rot=list(_H.props70(m).get('Lcl Rotation', [0, 0, 0]))))
        _fc[k] = dict(unit=gs['UnitScaleFactor'][0], up=gs['UpAxis'][0], objects=L)
        with _open(_CACHE, 'w') as f: _json.dump(_fc, f)
    return _fc[k]


def _clean(n): return _re.sub(r'[^A-Za-z0-9_\-]', '_', n)


def _mesh(dest, name, parts, opts, route):
    """One static mesh asset out of one or more FBX nodes."""
    d = opts._p['static_mesh_import_data'] if opts else None
    bake = d._p['transform_vertex_to_absolute'] if d else True; unit = True if route == 'interchange' else bool(d and d._p['convert_scene_unit'])
    bad = E.get('STANDIN_BAD', '')                                          # deliberately wrong results, to see whether a script notices
    if bad == 'small': bake, unit = True, False
    if bad == 'side': bake = False
    k = 100.0 if ((bake and unit) or bad == 'side') else 1.0; lo = [1e18] * 3; hi = [-1e18] * 3; tris = 0; mats = []; col = False
    for q in parts:
        a, b = q['lo'], q['hi']
        c = ((a[0] * k, -b[1] * k, a[2] * k), (b[0] * k, -a[1] * k, b[2] * k)) if bake else ((a[0] * k, -b[2] * k, a[1] * k), (b[0] * k, -a[2] * k, b[1] * k))
        if bad == 'mirror': c = ((c[0][0], -c[1][1], c[0][2]), (c[1][0], -c[0][1], c[1][2]))
        lo = [min(x, y) for x, y in zip(lo, c[0])]; hi = [max(x, y) for x, y in zip(hi, c[1])]; tris += q['tris']; col = col or q['colours']
        for m in q['mats']:
            if m not in mats: mats.append(m)
    sm = StaticMesh(); object.__setattr__(sm, '_box', (tuple(lo), tuple(hi))); object.__setattr__(sm, '_tris', tris); object.__setattr__(sm, '_builds', 1)
    object.__setattr__(sm, '_colours', bad != 'nocolour' and col and (d is None or d._p['vertex_color_import_option'].name == 'REPLACE'))
    for i, m in enumerate(mats): s = StaticMaterial(); m = 'MaterialSlot_%d' % i if bad == 'slots' else m; s._p.update(material_slot_name=m, imported_material_slot_name=m); sm._p['static_materials'].append(s)
    sm._p['nanite_settings']._p['enabled'] = d._p['build_nanite'] if d else True
    if k != 100.0: _note('%s came in at 1/100 of its size%s' % (name, '' if bake else ' and lying on its side'))
    if bad == 'renamed' and len(parts) == 1 and '/Meshes' in dest and 'Landmarks' not in dest: name += '_1'
    p = dest + '/' + name
    if p in ASSETS: raise Exception('STAND-IN: %s exists and replace_existing is off' % p)
    return _add(p, sm)


class AssetTools(_Obj):
    def import_asset_tasks(s, import_tasks):
        if not isinstance(import_tasks, (list, tuple)): raise TypeError('import_asset_tasks wants a list')
        for t in import_tasks:
            _count('import'); assert isinstance(t, AssetImportTask); fn = t._p['filename']; loc = _local(fn); dest = t._p['destination_path']; _log('IMPORT', fn, dest, t._p['destination_name'])
            if len(fn) > 259: _note('source path of %d characters' % len(fn))
            if not _px.isfile(loc): _note('import of a missing file: ' + fn); continue
            if not t._p['automated']: _note('automated is off: a dialog would open for ' + fn)
            base, ext = _px.splitext(fn.replace('\\', '/').split('/')[-1]); made = []; before = set(ASSETS)
            if ext.lower() == '.png':
                w, h, bd, ct = _struct.unpack('>IIBB', _open(loc, 'rb').read(26)[16:26]); tx = Texture2D(); nm = _clean(base); p = dest + '/' + nm
                if p in ASSETS: _note('texture exists, not replaced: ' + p); continue
                if ct in (0, 4): tx._p.update(compression_settings=TextureCompressionSettings.TC_GRAYSCALE)
                _add(p, tx); made.append(p)
            elif ext.lower() == '.fbx':
                S = _fbx(loc); o = t._p['options']; route = 'interchange' if CVAR['Interchange.FeatureFlags.Import.FBX'] else 'legacy'
                if o is not None and not isinstance(o, FbxImportUI): raise TypeError('options')
                combine = o._p['static_mesh_import_data']._p['combine_meshes'] if o else False; L = S['objects']; bake = o._p['static_mesh_import_data']._p['transform_vertex_to_absolute'] if o else True
                if S['unit'] != 100.0 or S['up'] != 1: _note('unexpected header in ' + fn)
                if combine or len(L) == 1: nm = _clean(base) if route == 'interchange' or not t._p['destination_name'] else t._p['destination_name']; made.append(_mesh(dest, nm, L, o, route)._path)
                else:
                    for q in L: made.append(_mesh(dest, _clean(q['node'] if bake else q['mesh']) if route == 'interchange' else _clean(base + '_' + q['node']), [q], o, route)._path)
                if (o is None or o._p['import_materials'] or E.get('STANDIN_BAD') == 'materials'):
                    for m in sorted({m for q in L for m in q['mats']}):
                        if dest + '/' + _clean(m) not in ASSETS: _add(dest + '/' + _clean(m), Material()); _note('the importer also made a material: %s/%s' % (dest, m))
            else: raise Exception('no importer for ' + ext)
            if t._p['destination_name'] and made and made[0].split('/')[-1] != t._p['destination_name']: _note('destination_name %s was ignored, the asset is %s' % (t._p['destination_name'], made[0]))
            t._p['imported_object_paths'] = ['%s.%s' % (m, m.split('/')[-1]) for m in made[:1]]            # 5.8 reports only the first mesh of a file
            for m in made:
                if t._p['save']: ASSETS[m].update(dirty=False, saved=True); SAVED.append(m)
    def create_asset(s, asset_name, package_path, asset_class, factory, calling_context='None', overwrite_existing=False):
        _count('create'); c = asset_class._c if isinstance(asset_class, _Class) else asset_class; p = package_path + '/' + asset_name; _log('CREATE', p, c.__name__)
        if factory is None: raise TypeError('factory')
        if p in ASSETS: _note('create_asset on a name that exists (the editor would ask): ' + p); return None
        return _add(p, c())
class AssetToolsHelpers:
    _t = AssetTools()
    @staticmethod
    def get_asset_tools(): return AssetToolsHelpers._t


# ---------------------------------------------------------------- PCG (as q117 / q504 have used it in the owner's 5.8.4)
class PCGPoint(_Obj): P = dict(transform=None, density=1.0, seed=0, bounds_min=None, bounds_max=None, steepness=0.5, color=None)
class PCGSettings(_Obj): pass
class PCGCreatePointsSettings(PCGSettings): P = dict(points_to_create=list, coordinate_space=PCGCoordinateSpace.LOCAL_COMPONENT, cull_points_outside_volume=False)
class PCGMeshSelectorWeighted(_Obj): P = dict(mesh_entries=list)
class _Desc(_Obj): P = dict(static_mesh=None)
class PCGMeshSelectorWeightedEntry(_Obj): P = dict(descriptor=_Desc, weight=1)
class PCGStaticMeshSpawnerSettings(PCGSettings): P = dict(mesh_selector_type=None, mesh_selector_parameters=PCGMeshSelectorWeighted)
class PCGNode(_Obj):
    def get_settings(s): return s._s
class PCGGraphFactory(_Obj): pass
class PCGGraph(_Obj):
    P = dict(output_node=None, nodes=list); RO = ('output_node', 'nodes')
    def __init__(s): super().__init__(); n = PCGNode(); object.__setattr__(n, '_s', None); s._p['output_node'] = n; object.__setattr__(s, '_edges', [])
    def add_node_of_type(s, settings_class):
        assert issubclass(settings_class, PCGSettings); n = PCGNode(); st = settings_class(); object.__setattr__(n, '_s', st); s._p['nodes'].append(n); s._touched(); return (n, st)
    def add_edge(s, a, la, b, lb):
        if (la, lb) not in (('Out', 'In'), ('Out', 'Out')): raise Exception('no such pin')
        s._edges.append((a, b)); s._touched(); return b


# ---------------------------------------------------------------- the level
class _Comp(_Obj):
    def set_mobility(s, m): assert m._cls == 'ComponentMobility'
class SceneComponent(_Comp): pass
class StaticMeshComponent(SceneComponent):
    def set_static_mesh(s, m): return True
    def set_material(s, i, m): _log('comp.set_material', i, m)
    def set_cast_shadow(s, v): assert isinstance(v, bool)          # PrimitiveComponent.set_cast_shadow, used and seen to work in the real editor on 25 Dec, 13:25
class InstancedStaticMeshComponent(StaticMeshComponent):
    P = dict(static_mesh=None)
    def __init__(s, n=0, mesh=None): super().__init__(); object.__setattr__(s, '_n', n); s._p['static_mesh'] = mesh
    def get_instance_count(s): return s._n
class DirectionalLightComponent(_Comp):
    def set_atmosphere_sun_light(s, v): assert isinstance(v, bool)
    def set_intensity(s, v): float(v)
class PointLightComponent(_Comp):
    P = dict(intensity_units=None, intensity=8.0, use_temperature=False, temperature=6500.0, attenuation_radius=1000.0, source_radius=0.0, cast_shadows=True)
    def set_intensity(s, v): float(v)
class SpotLightComponent(_Comp):          # names from Epic's 5.8 Python page of SpotLightComponent; set_intensity, set_light_color, set_visibility and light_component as sky_r1 uses them in the real editor
    P = dict(intensity_units=None, intensity=5000.0, use_temperature=False, temperature=6500.0, attenuation_radius=1000.0, source_radius=0.0, soft_source_radius=0.0, cast_shadows=True, use_inverse_squared_falloff=True, light_falloff_exponent=8.0, inner_cone_angle=0.0, outer_cone_angle=44.0, specular_scale=1.0, indirect_lighting_intensity=1.0, volumetric_scattering_intensity=1.0)
    def set_intensity(s, v): assert isinstance(v, float) and v >= 0; s._p['intensity'] = v
    def set_light_color(s, c, srgb=True): assert isinstance(c, LinearColor); object.__setattr__(s, '_colour', c)
    def set_visibility(s, v, propagate_to_children=False): assert isinstance(v, bool); object.__setattr__(s, '_vis', v)
    def is_visible(s): return getattr(s, '_vis', True)
class SkyLightComponent(_Comp):
    def recapture_sky(s): pass
    def set_real_time_capture(s, v): assert isinstance(v, bool)
    def set_intensity(s, v): float(v)
class ExponentialHeightFogComponent(_Comp):
    def set_fog_density(s, v): float(v)
    def set_fog_height_falloff(s, v): float(v)
class PCGComponent(_Comp):
    P = dict(generation_trigger=PCGComponentGenerationTrigger.GENERATE_ON_LOAD)
    def __init__(s): super().__init__(); object.__setattr__(s, '_g', None); object.__setattr__(s, '_owner', None)
    def set_graph(s, g): assert isinstance(g, PCGGraph); object.__setattr__(s, '_g', g)
    def get_graph(s): return s._g
    def cleanup(s, remove): pass
    def generate(s, force):
        assert isinstance(force, bool); _log('PCG generate', s._g and s._g._name); PENDING.append(s)
PENDING = []


def _pcg_finish():
    """PCG works after the script has returned: the harness calls this between steps."""
    while PENDING:
        c = PENDING.pop(); n = 0
        for a, b in c._g._edges:
            if a._s is not None and isinstance(a._s, PCGCreatePointsSettings) and isinstance(b._s, PCGStaticMeshSpawnerSettings):
                k = len(a._s._p['points_to_create']); n += k; mesh = b._s._p['mesh_selector_parameters']._p['mesh_entries'][0]._p['descriptor']._p['static_mesh']; c._owner._comps.append(InstancedStaticMeshComponent(k, mesh))
                if not mesh.get_num_nanite_triangles(): _note('DANGER %d instances of %s with no Nanite data: %d million triangles drawn at once' % (k, mesh._name, k * mesh.get_num_triangles(0) // 1000000))
        _log('PCG made', n, 'instances'); LEVEL['dirty'] = True


class Actor(_Obj):
    C = (); P = dict(is_spatially_loaded=True)
    def __init__(s):
        super().__init__(); object.__setattr__(s, '_comps', [c() for c in s.C]); object.__setattr__(s, '_loc', Vector()); object.__setattr__(s, '_rot', Rotator()); object.__setattr__(s, '_sc', Vector(1.0, 1.0, 1.0)); object.__setattr__(s, '_label', ''); object.__setattr__(s, '_mesh', None)
        for c in s._comps:
            if isinstance(c, PCGComponent): object.__setattr__(c, '_owner', s)
    def set_actor_label(s, new_actor_label, mark_dirty=True): object.__setattr__(s, '_label', str(new_actor_label))
    def get_actor_label(s): return s._label
    def set_folder_path(s, p): object.__setattr__(s, '_folder', p)
    def set_actor_scale3d(s, v): assert isinstance(v, Vector); object.__setattr__(s, '_sc', v)
    def get_actor_scale3d(s): return s._sc
    def set_actor_rotation(s, r, teleport): assert isinstance(r, Rotator) and isinstance(teleport, bool); object.__setattr__(s, '_rot', r); return True
    def get_actor_location(s): return s._loc
    def get_component_by_class(s, c):
        for q in s._comps:
            if isinstance(q, c): return q
        return None
    def get_components_by_class(s, c): return [q for q in s._comps if isinstance(q, c)]
    def get_actor_bounds(s, only_colliding, include_from_child_actors=False):
        b = s._half(); return s._loc, Vector(b[0] * s._sc.x, b[1] * s._sc.y, b[2] * s._sc.z)
    def _half(s): return (50.0, 50.0, 50.0)
    @property
    def static_mesh_component(s): return s.get_component_by_class(StaticMeshComponent)
class StaticMeshActor(Actor): C = (StaticMeshComponent,)
class DirectionalLight(Actor): C = (DirectionalLightComponent,)
class SkyLight(Actor): C = (SkyLightComponent,)
class PointLight(Actor): C = (PointLightComponent,)
class SpotLight(Actor):
    C = (SpotLightComponent,)
    @property
    def light_component(s): return s._comps[0]
class SkyAtmosphere(Actor): pass
class VolumetricCloudComponent(_Comp): P = dict(layer_bottom_altitude=5.0, layer_height=10.0, material=None)
class VolumetricCloud(Actor): C = (VolumetricCloudComponent,)
class ExponentialHeightFog(Actor): C = (ExponentialHeightFogComponent,)
class CameraActor(Actor): pass
class PostProcessSettings(_Obj):
    P = {}
    for _f, _v in dict(auto_exposure_method=AutoExposureMethod.AEM_HISTOGRAM, auto_exposure_apply_physical_camera_exposure=True, auto_exposure_bias=1.0, film_grain_intensity=0.0, color_saturation=None, color_contrast=None, film_slope=0.88, film_toe=0.55, film_shoulder=0.26, ambient_occlusion_intensity=0.5, ambient_occlusion_radius=200.0, dynamic_global_illumination_method=None, reflection_method=None, scene_fringe_intensity=0.0, depth_of_field_enabled=False).items(): P[_f] = _v; P['override_' + _f] = False
class PlayerStart(Actor): pass
class PostProcessVolume(Actor): P = dict(unbound=False, settings=PostProcessSettings)
class PCGVolume(Actor):
    C = (PCGComponent,)
    def __init__(s): super().__init__(); object.__setattr__(s, '_sc', Vector(25.0, 25.0, 10.0))        # q117: default extent 2500 x 2500 x 1000 = a 1 m half brush at scale 25, 25, 10
    def _half(s): return (100.0, 100.0, 100.0)


class World(_Obj): pass
LEVEL = dict(path='/Game/Maps/Bracknell_v3_16_Landscape2m', dirty=E.get('STANDIN_DIRTY') == '1', saves=[], levels=set())


def _world():
    w = World(); object.__setattr__(w, '_name', LEVEL['path'].split('/')[-1]); object.__setattr__(w, '_path', LEVEL['path']); return w


class EditorLevelLibrary:
    @staticmethod
    def new_level(asset_path):
        p = _norm(asset_path); _log('NEW LEVEL', p)
        if LEVEL['dirty']: _note('LOST: unsaved changes in %s were thrown away without a question by new_level' % LEVEL['path'])
        if p in LEVEL['levels'] or p in ASSETS: return False
        LEVEL.update(path=p, dirty=False); LEVEL['levels'].add(p); LEVEL['saves'].append(p); del ACTORS[:]
        f = _px.join(ROOT, 'Content', p[6:] + '.umap'); _mk(_px.dirname(f)); _open(f, 'wb').write(b'level'); return True
    @staticmethod
    def save_current_level(): _log('SAVE LEVEL', LEVEL['path']); LEVEL['saves'].append(LEVEL['path']); LEVEL['dirty'] = False; return True
    @staticmethod
    def get_editor_world(): return _world()
    @staticmethod
    def spawn_actor_from_class(actor_class, location, rotation=None, transient=False):
        assert issubclass(actor_class, Actor) and isinstance(location, Vector) and (rotation is None or isinstance(rotation, Rotator)); _count('spawn')
        a = actor_class(); object.__setattr__(a, '_loc', location); object.__setattr__(a, '_rot', rotation or Rotator()); ACTORS.append(a); LEVEL['dirty'] = True; _log('spawn', LEVEL['path'], actor_class.__name__, location); return a
    @staticmethod
    def spawn_actor_from_object(object_to_use, location, rotation=None, transient=False):
        if not isinstance(object_to_use, StaticMesh): raise TypeError('spawn_actor_from_object got %r' % (object_to_use,))
        a = EditorLevelLibrary.spawn_actor_from_class(StaticMeshActor, location, rotation); object.__setattr__(a, '_mesh', object_to_use); return a


class EditorSubsystem(_Obj): pass
class EditorActorSubsystem(EditorSubsystem):
    spawn_actor_from_class = staticmethod(EditorLevelLibrary.spawn_actor_from_class); spawn_actor_from_object = staticmethod(EditorLevelLibrary.spawn_actor_from_object)
    def get_all_level_actors(s): return list(ACTORS)
    def select_nothing(s): pass
class LevelEditorSubsystem(EditorSubsystem):
    def new_level(s, asset_path, is_partitioned_world=False): return EditorLevelLibrary.new_level(asset_path)
    def save_current_level(s): return EditorLevelLibrary.save_current_level()
    def editor_set_game_view(s, game_view, viewport_config_key='None'): assert isinstance(game_view, bool); _log('game view', game_view)
    def editor_get_game_view(s, viewport_config_key='None'): return False
    def editor_invalidate_viewports(s): pass
class UnrealEditorSubsystem(EditorSubsystem):
    def set_level_viewport_camera_info(s, camera_location, camera_rotation): assert isinstance(camera_location, Vector) and isinstance(camera_rotation, Rotator); _log('camera', camera_location, camera_rotation)
    def get_level_viewport_camera_info(s): return (Vector(), Rotator())
    def get_editor_world(s): return _world()
class StaticMeshEditorSubsystem(EditorSubsystem):
    def set_nanite_settings(s, static_mesh, nanite_settings, apply_changes=True):
        assert isinstance(static_mesh, StaticMesh) and isinstance(nanite_settings, MeshNaniteSettings) and isinstance(apply_changes, bool); static_mesh._p['nanite_settings'] = nanite_settings
        if apply_changes: object.__setattr__(static_mesh, '_builds', static_mesh._builds + 1); COUNT['nanite_build'] = COUNT.get('nanite_build', 0) + 1
        static_mesh._touched(); _log('set_nanite_settings', static_mesh._path, nanite_settings.enabled, nanite_settings.shape_preservation)
        for m in static_mesh._p['static_materials']:
            if m._p['material_interface']: _usage(m._p['material_interface'], static_mesh)
    def get_nanite_settings(s, static_mesh): return static_mesh.get_editor_property('nanite_settings')
    def has_vertex_colors(s, static_mesh): return static_mesh._colours
    def get_lod_build_settings(s, static_mesh, lod_index): return MeshBuildSettings()
    def set_lod_build_settings(s, static_mesh, lod_index, build_options): assert isinstance(build_options, MeshBuildSettings); static_mesh._touched(); COUNT['nanite_build'] = COUNT.get('nanite_build', 0) + 1
_SUB = {}


def get_editor_subsystem(c):
    assert issubclass(c, EditorSubsystem); return _SUB.setdefault(c, c())


class EditorLoadingAndSavingUtils:
    @staticmethod
    def get_dirty_map_packages(): return [_pkg(LEVEL['path'])] if LEVEL['dirty'] else []
    @staticmethod
    def get_dirty_content_packages(): return [_pkg(p) for p, a in ASSETS.items() if a['dirty']]


class Paths:
    @staticmethod
    def project_dir(): return '../../../../../Town/'
    @staticmethod
    def project_saved_dir(): return WINROOT + 'Saved/'
    @staticmethod
    def convert_relative_path_to_full(p, base_path=''): return WINROOT + p.split('Project Bracknell/')[-1] if 'Project Bracknell/' in p else p


class SystemLibrary:
    @staticmethod
    def execute_console_command(world_context_object, command, specific_player=None):
        _log('CONSOLE', command); c = command.split()
        if c[0] == 'HighResShot':
            d = _px.join(ROOT, 'Saved/Screenshots/WindowsEditor'); _os.makedirs(d, exist_ok=True); n = len(SHOTS)
            while _px.exists(_px.join(d, 'HighresScreenshot%05d.png' % n)): n += 1
            f = _px.join(d, 'HighresScreenshot%05d.png' % n); _open(f, 'wb').write(b'\x89PNG' + b'0' * 100); SHOTS.append(f)
        elif len(c) == 2 and c[0] in CVAR: CVAR[c[0]] = int(c[1])
        else: _note('console command not known to the stand-in: ' + command)
    @staticmethod
    def get_console_variable_int_value(variable_name): return CVAR.get(variable_name, 0)
    @staticmethod
    def get_console_variable_bool_value(variable_name): return bool(CVAR.get(variable_name, 0))
    @staticmethod
    def get_engine_version(): return '5.8.4-0+++UE5+Release-5.8 (stand-in)'
    @staticmethod
    def collect_garbage(): pass


class ScopedSlowTask:
    def __init__(s, work, desc='', enabled=True): s.w = float(work); s.f = 0.0; _log('slow task', desc)
    def __enter__(s): return s
    def __exit__(s, *a): return False
    def make_dialog(s, can_cancel=False, allow_in_pie=False): pass
    def enter_progress_frame(s, work=1.0, desc=''): s.f += work
    def should_cancel(s): COUNT['cancel'] = COUNT.get('cancel', 0) + 1; return bool(E.get('STANDIN_CANCEL')) and COUNT['cancel'] >= int(E['STANDIN_CANCEL'])


class _Handle: pass
def get_default_object(c): _log('get_default_object', c.__name__); return c()
def register_slate_post_tick_callback(f): h = _Handle(); TICKS[h] = f; return h
def unregister_slate_post_tick_callback(h): TICKS.pop(h)
def log(s): OUT.append(str(s)); print('[log] ' + str(s))
def log_warning(s): OUT.append('WARN ' + str(s)); print('[warning] ' + str(s))
def log_error(s): OUT.append('ERR ' + str(s)); print('[error] ' + str(s))



# ---------------------------------------------------------------- Sequencer (added by the buses_live helper, 25 Dec 2026)
# Names, argument order and defaults as on Epic's "Unreal Python 5.8 (Experimental)" pages read that day: MovieSceneSequenceExtensions,
# LevelSequenceEditorSubsystem, MovieSceneBindingExtensions, MovieSceneSectionExtensions, MovieSceneScriptingDoubleChannel / BoolChannel,
# MovieScene3DConstraintSection, MovieScene3DAttachSection, MovieSceneSubSection, MovieSceneSequencePlaybackSettings, LevelSequencePlayer,
# LevelSequenceActor.  What the pages do not say (a new spawnable has a spawn track with one section; the order of the transform channels;
# that a template has its component ready) is as earlier engine versions behave: NOT confirmed for 5.8.
_enum('MovieSceneTimeUnit', 'DISPLAY_RATE TICK_RESOLUTION')
_enum('MovieSceneKeyInterpolation', 'AUTO USER BREAK LINEAR CONSTANT SMART_AUTO')
_enum('AttachmentRule', 'KEEP_RELATIVE KEEP_WORLD SNAP_TO_TARGET')
_enum('TraceTypeQuery', 'TRACE_TYPE_QUERY1 TRACE_TYPE_QUERY2')
_enum('DrawDebugTrace', 'NONE FOR_ONE_FRAME FOR_DURATION PERSISTENT')
class FrameRate:
    def __init__(s, numerator=24000, denominator=1):
        if not (isinstance(numerator, int) and isinstance(denominator, int)): raise TypeError('FrameRate wants two ints')
        s.numerator = numerator; s.denominator = denominator
class FrameNumber:
    def __init__(s, value=0):
        if not isinstance(value, int) or isinstance(value, bool): raise TypeError('FrameNumber wants an int, got %r' % type(value).__name__)
        if not -2147483648 <= value <= 2147483647: raise OverflowError('FrameNumber: %d does not fit in 32 bits' % value)
        s.value = value
class MovieSceneObjectBindingID:
    def __init__(s, b=None): s._b = b
class _Channel:
    def __init__(s, name, default=None): s.name = name; s.keys = []; s.default = default
    def _key(s, time, time_unit, tick):
        if not isinstance(time, FrameNumber): raise TypeError('add_key: time must be a FrameNumber')
        if not (isinstance(time_unit, _EnumV) and time_unit._cls == 'MovieSceneTimeUnit'): raise TypeError('add_key: time_unit')
        COUNT['keys'] = COUNT.get('keys', 0) + 1; return time.value if time_unit.name == 'TICK_RESOLUTION' else time.value * tick
    def get_num_keys(s): return len(s.keys)
    def has_default(s): return s.default is not None
    def remove_default(s): s.default = None
class MovieSceneScriptingDoubleChannel(_Channel):
    def add_key(s, time, new_value, sub_frame=0.0, time_unit=None, interpolation=None):
        if isinstance(new_value, bool) or not isinstance(new_value, (int, float)): raise TypeError('add_key: new_value must be a number')
        if not isinstance(sub_frame, float): raise TypeError('add_key: sub_frame must be a float')
        if interpolation is not None and not (isinstance(interpolation, _EnumV) and interpolation._cls == 'MovieSceneKeyInterpolation'): raise TypeError('add_key: interpolation')
        if new_value != new_value or abs(new_value) > 1e12: raise ValueError('add_key: value %r' % new_value)
        s.keys.append((s._key(time, time_unit or MovieSceneTimeUnit.DISPLAY_RATE, s._tick), float(new_value), (interpolation or MovieSceneKeyInterpolation.AUTO).name))
    def set_default(s, default_value):
        if isinstance(default_value, bool) or not isinstance(default_value, (int, float)): raise TypeError('set_default wants a number')
        s.default = float(default_value)
class MovieSceneScriptingBoolChannel(_Channel):
    def add_key(s, time, new_value, sub_frame=0.0, time_unit=None):
        if not isinstance(new_value, bool): raise TypeError('add_key: new_value must be a bool')
        s.keys.append((s._key(time, time_unit or MovieSceneTimeUnit.DISPLAY_RATE, s._tick), new_value))
    def set_default(s, default_value):
        if not isinstance(default_value, bool): raise TypeError('set_default wants a bool')
        s.default = default_value
class MovieSceneSection(_Obj):
    P = dict(is_active=True, is_locked=False)
    def __init__(s): super().__init__(); object.__setattr__(s, '_range', None); object.__setattr__(s, '_ch', []); object.__setattr__(s, '_row', 0); object.__setattr__(s, '_seq', None)
    def set_range(s, start_frame, end_frame):
        if not (isinstance(start_frame, int) and isinstance(end_frame, int)) or end_frame < start_frame: raise TypeError('set_range wants two ints, start <= end')
        object.__setattr__(s, '_range', (start_frame, end_frame)); s._seq._touched()
    def get_all_channels(s): return list(s._ch)
    def set_row_index(s, new_row_index):
        if not isinstance(new_row_index, int): raise TypeError('set_row_index')
        object.__setattr__(s, '_row', new_row_index)
    def _mk(s, cls, names, default=None):
        for n in names:
            c = cls(n, default); c._tick = s._seq._tickres // s._seq._fps; s._ch.append(c)
class MovieSceneSpawnSection(MovieSceneSection):
    def _init(s): s._mk(MovieSceneScriptingBoolChannel, ['Spawned'], True)
class MovieScene3DTransformSection(MovieSceneSection):
    def _init(s): s._mk(MovieSceneScriptingDoubleChannel, ['Location.X', 'Location.Y', 'Location.Z', 'Rotation.X', 'Rotation.Y', 'Rotation.Z'], 0.0); s._mk(MovieSceneScriptingDoubleChannel, ['Scale.X', 'Scale.Y', 'Scale.Z'], 1.0)
class MovieScene3DConstraintSection(MovieSceneSection):
    P = dict(constraint_binding_id=None)
    def _init(s): pass
    def set_constraint_binding_id(s, constraint_binding_id):
        if not isinstance(constraint_binding_id, MovieSceneObjectBindingID) or constraint_binding_id._b is None: raise TypeError('set_constraint_binding_id wants a MovieSceneObjectBindingID')
        s._p['constraint_binding_id'] = constraint_binding_id
    def get_constraint_binding_id(s): return s._p['constraint_binding_id']
class MovieScene3DAttachSection(MovieScene3DConstraintSection):
    P = dict(attach_socket_name='None', attach_component_name='None', attachment_location_rule=AttachmentRule.KEEP_RELATIVE, attachment_rotation_rule=AttachmentRule.KEEP_RELATIVE, attachment_scale_rule=AttachmentRule.KEEP_RELATIVE)
class MovieSceneSubSection(MovieSceneSection):
    P = dict(sub_sequence=None)
    def _init(s): pass
    def set_sequence(s, sequence):
        if not isinstance(sequence, LevelSequence): raise TypeError('set_sequence wants a sequence')
        s._p['sub_sequence'] = sequence
    def get_sequence(s): return s._p['sub_sequence']
class MovieSceneTrack(_Obj):
    SEC = MovieSceneSection
    def __init__(s): super().__init__(); object.__setattr__(s, '_secs', []); object.__setattr__(s, '_seq', None)
    def add_section(s):
        q = s.SEC(); object.__setattr__(q, '_seq', s._seq); q._init(); s._secs.append(q); s._seq._touched(); return q
    def get_sections(s): return list(s._secs)
class MovieSceneSpawnTrack(MovieSceneTrack): SEC = MovieSceneSpawnSection
class MovieScene3DTransformTrack(MovieSceneTrack): SEC = MovieScene3DTransformSection
class MovieScene3DAttachTrack(MovieSceneTrack): SEC = MovieScene3DAttachSection
class MovieSceneSubTrack(MovieSceneTrack): SEC = MovieSceneSubSection
class MovieSceneBindingProxy:
    def __init__(s, seq, tpl): s._seq = seq; s._tpl = tpl; s._tracks = []; s._name = ''
    def set_display_name(s, display_name):
        if not isinstance(display_name, str): raise TypeError('set_display_name wants text')
        s._name = display_name
    def get_display_name(s): return s._name
    def get_object_template(s): return s._tpl
    def add_track(s, track_type):
        if not (isinstance(track_type, type) and issubclass(track_type, MovieSceneTrack)): raise TypeError('add_track wants a track class')
        if track_type is MovieSceneSubTrack: raise Exception('a sub-sequence track belongs to the sequence, not to a binding')
        if any(type(t) is track_type for t in s._tracks) and track_type is not MovieScene3DAttachTrack: _note('a second %s on one binding' % track_type.__name__)
        t = track_type(); object.__setattr__(t, '_seq', s._seq); s._tracks.append(t); s._seq._touched(); return t
    def find_tracks_by_type(s, track_type): return [t for t in s._tracks if isinstance(t, track_type)]
    def get_tracks(s): return list(s._tracks)
    def is_valid(s): return True
class LevelSequence(_Obj):
    def __init__(s): super().__init__(); object.__setattr__(s, '_bind', []); object.__setattr__(s, '_tracks', []); object.__setattr__(s, '_fps', 30); object.__setattr__(s, '_tickres', 24000); object.__setattr__(s, '_play', [0, 0])
    def set_display_rate(s, display_rate):
        if not isinstance(display_rate, FrameRate): raise TypeError('set_display_rate wants a FrameRate')
        if s._bind or s._tracks: _note('display rate changed after tracks were made')
        object.__setattr__(s, '_fps', display_rate.numerator // display_rate.denominator); s._touched()
    def get_display_rate(s): return FrameRate(s._fps, 1)
    def get_tick_resolution(s): return FrameRate(s._tickres, 1)
    def set_playback_start(s, start_frame):
        if not isinstance(start_frame, int): raise TypeError('set_playback_start wants an int')
        s._play[0] = start_frame; s._touched()
    def set_playback_end(s, end_frame):
        if not isinstance(end_frame, int): raise TypeError('set_playback_end wants an int')
        s._play[1] = end_frame; s._touched()
    def _spawnable(s, class_to_spawn):
        if not (isinstance(class_to_spawn, type) and issubclass(class_to_spawn, Actor)): raise TypeError('add_spawnable_from_class wants an actor class')
        _count('spawnable'); b = MovieSceneBindingProxy(s, class_to_spawn()); t = MovieSceneSpawnTrack(); object.__setattr__(t, '_seq', s); b._tracks.append(t); t.add_section(); s._bind.append(b); s._touched(); return b
    def add_spawnable_from_class(s, class_to_spawn): _note('deprecated: MovieSceneSequenceExtensions.add_spawnable_from_class (the page says to use the Level Sequence Editor Subsystem)'); return s._spawnable(class_to_spawn)
    def get_binding_id(s, binding):
        if not isinstance(binding, MovieSceneBindingProxy) or binding._seq is not s: raise TypeError('get_binding_id wants a binding of this sequence')
        return MovieSceneObjectBindingID(binding)
    def add_track(s, track_type):
        if not (isinstance(track_type, type) and issubclass(track_type, MovieSceneTrack)): raise TypeError('add_track wants a track class')
        t = track_type(); object.__setattr__(t, '_seq', s); s._tracks.append(t); s._touched(); return t
    def get_spawnables(s): return list(s._bind)
    def get_bindings(s): return list(s._bind)
    def get_tracks(s): return list(s._tracks)
class LevelSequenceFactoryNew(_Obj): pass
class LevelSequenceEditorSubsystem(EditorSubsystem):
    def add_spawnable_from_class(s, sequence, class_to_spawn):
        if not isinstance(sequence, LevelSequence): raise TypeError('add_spawnable_from_class(sequence, class_to_spawn)')
        if E.get('STANDIN_BAD') == 'lses': raise Exception('STAND-IN: pretend the subsystem needs an open Sequencer')
        return sequence._spawnable(class_to_spawn)
class MovieSceneSequenceLoopCount(_Obj): P = dict(value=0)
class MovieSceneSequencePlaybackSettings(_Obj): P = dict(auto_play=False, loop_count=MovieSceneSequenceLoopCount, play_rate=1.0, start_time=0.0, random_start_time=False, pause_at_end=False, disable_movement_input=False, disable_look_at_input=False, hide_player=False, hide_hud=False, disable_camera_cuts=False)
PLAYERS = []
class LevelSequencePlayer(_Obj):
    @staticmethod
    def create_level_sequence_player(world_context_object, level_sequence, settings):
        if not isinstance(world_context_object, World) or not isinstance(level_sequence, LevelSequence) or not isinstance(settings, MovieSceneSequencePlaybackSettings): raise TypeError('create_level_sequence_player(world_context_object, level_sequence, settings)')
        if not getattr(world_context_object, '_game', False): raise Exception('STAND-IN: a player made in the editor world would change the open level')
        p = LevelSequencePlayer(); a = LevelSequenceActor(); a._p['level_sequence_asset'] = level_sequence; a._p['playback_settings'] = settings; PLAYERS.append(dict(seq=level_sequence._path, start=settings._p['start_time'], loop=settings._p['loop_count']._p['value'], auto=settings._p['auto_play'], rate=settings._p['play_rate'])); _log('PLAYER', level_sequence._path, settings._p['start_time']); return p, a
    def play(s): _log('play')
    def stop(s): _log('stop')
class LevelSequenceActor(Actor):
    P = dict(playback_settings=MovieSceneSequencePlaybackSettings, level_sequence_asset=None, replicate_playback=False); RO = ('playback_settings', 'level_sequence_asset')
    def set_sequence(s, sequence):
        if not isinstance(sequence, LevelSequence): raise TypeError('set_sequence wants a LevelSequence')
        s._p['level_sequence_asset'] = sequence
    def get_sequence(s): return s._p['level_sequence_asset']
_PROFILES = ('NoCollision', 'BlockAll', 'OverlapAll', 'BlockAllDynamic', 'OverlapAllDynamic', 'IgnoreOnlyPawn', 'OverlapOnlyPawn', 'Pawn', 'Spectator', 'CharacterMesh', 'PhysicsActor', 'Destructible', 'InvisibleWall', 'InvisibleWallDynamic', 'Trigger', 'Ragdoll', 'Vehicle', 'UI')
def _profile(s, collision_profile_name, update_overlaps=True):
    if str(collision_profile_name) not in _PROFILES: raise Exception('no collision profile called %r' % (collision_profile_name,))
    object.__setattr__(s, '_profile', str(collision_profile_name))
def _physics(s, simulate):
    if not isinstance(simulate, bool): raise TypeError('set_simulate_physics wants a bool')
def _mesh_set(s, new_mesh):
    if new_mesh is not None and not isinstance(new_mesh, StaticMesh): raise TypeError('set_static_mesh wants a StaticMesh, got %r' % type(new_mesh).__name__)
    if new_mesh is None: _note('set_static_mesh(None)')
    object.__setattr__(s, '_mesh', new_mesh); return True
StaticMeshComponent.set_collision_profile_name = _profile; StaticMeshComponent.set_simulate_physics = _physics; StaticMeshComponent.set_static_mesh = _mesh_set; StaticMeshComponent.P = dict(cast_shadow=True)
def _hidden(s, new_hidden):
    if not isinstance(new_hidden, bool): raise TypeError('set_actor_hidden_in_game wants a bool')
    object.__setattr__(s, '_hidden', new_hidden)
Actor.set_actor_hidden_in_game = _hidden
def _game_world(s):
    if not E.get('STANDIN_PLAY'): return None
    w = _world(); object.__setattr__(w, '_game', True); object.__setattr__(w, '_name', 'UEDPIE_0_' + w._name); return w
UnrealEditorSubsystem.get_game_world = _game_world
def _trace(world_context_object, start, end, trace_channel, trace_complex, actors_to_ignore, draw_debug_type, ignore_self, trace_color=None, trace_hit_color=None, draw_time=5.0):
    if not (isinstance(start, Vector) and isinstance(end, Vector) and isinstance(trace_complex, bool) and isinstance(actors_to_ignore, list) and isinstance(ignore_self, bool)): raise TypeError('line_trace_single')
    return None                                                      # the stand-in has no ground to hit
SystemLibrary.line_trace_single = staticmethod(_trace)


class PrimitiveComponent(SceneComponent): pass
def _vis(s, new_visibility, propagate_to_children=False):
    if not isinstance(new_visibility, bool): raise TypeError('set_visibility wants a bool')
def _hig(s, new_hidden, propagate_to_children=False):
    if not isinstance(new_hidden, bool): raise TypeError('set_hidden_in_game wants a bool')
_Comp.set_visibility = _vis; _Comp.set_hidden_in_game = _hig
def _tmp_hidden(s, is_hidden):
    if not isinstance(is_hidden, bool): raise TypeError('set_is_temporarily_hidden_in_editor wants a bool')
    object.__setattr__(s, '_ed_hidden', is_hidden); LEVEL['dirty'] = LEVEL['dirty']
Actor.set_is_temporarily_hidden_in_editor = _tmp_hidden
_hid0 = Actor.set_actor_hidden_in_game
def _hidden2(s, new_hidden):
    _hid0(s, new_hidden)
    if s in ACTORS: LEVEL['dirty'] = True
Actor.set_actor_hidden_in_game = _hidden2
def _destroy(s, actor_to_destroy):
    if actor_to_destroy not in ACTORS: return False
    ACTORS.remove(actor_to_destroy); LEVEL['dirty'] = True; _log('destroy', type(actor_to_destroy).__name__); return True
EditorActorSubsystem.destroy_actor = _destroy
World.get_path_name = lambda s: '%s.%s' % (s._path, s._path.split('/')[-1])
if E.get('STANDIN_MAP'): LEVEL['path'] = E['STANDIN_MAP']
if E.get('STANDIN_STANDING'):
    _a = StaticMeshActor(); object.__setattr__(_a, '_label', E['STANDIN_STANDING']); ACTORS.append(_a)


if E.get('STANDIN_STATE') and _px.isfile(E['STANDIN_STATE']):
    for _p, _c in _json.load(_open(E['STANDIN_STATE']))['saved'].items():
        _o = globals()[_c](); _add(_p, _o); ASSETS[_p].update(dirty=False, saved=True)
        if _c == 'StaticMesh': object.__setattr__(_o, '_box', ((0, 0, 0), (1, 1, 1)))


def __getattr__(n):
    raise AttributeError("module 'unreal' has no attribute '%s'" % n)


# ---------------------------------------------------------------- added by the car helper, 25 Dec 2026 (names as on Epic's Python pages for 5.8; CollisionEnabled and hidden-in-game used in the real editor by bracknell_map_r1.py)
_enum('CollisionEnabled', 'NO_COLLISION QUERY_ONLY PHYSICS_ONLY QUERY_AND_PHYSICS')
def _sce(s, new_type):
    if not (isinstance(new_type, _EnumV) and new_type._cls == 'CollisionEnabled'): raise TypeError('set_collision_enabled wants a CollisionEnabled')
StaticMeshComponent.set_collision_enabled = _sce
def _sae(s, new_actor_enable_collision):
    if not isinstance(new_actor_enable_collision, bool): raise TypeError('set_actor_enable_collision wants a bool')
Actor.set_actor_enable_collision = _sae
def load_object(outer, name, type=None, follow_redirectors=True):
    p = name.split('.')[0]; return ASSETS[p]['obj'] if p in ASSETS else None

def _smc(s): c = StaticMaterial(); c._p.update(s._p); return c
StaticMaterial.copy = _smc          # (a struct: the map workers copy it in the real editor, 25 Dec, 15:43)
