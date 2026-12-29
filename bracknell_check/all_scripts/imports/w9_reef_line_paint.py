"""Paint for the worn blue lines in Coral Reef's car park (windowless Unreal).   Claude, for Project Bracknell, 27 December 2026.   NOT RUN YET."""
import os, sys, time, traceback, importlib
B = r'C:\Town\Data\Incoming\Claude_2026-12-24'; LOG = r'C:\Town\Saved\Claude_2026-12-24\workers\w9rl.txt'
if os.path.exists(LOG): os.remove(LOG)
for p in (r'\unreal_scripts_r16', r'\render_jobs', r'\w1', r'\w2', r'\w3'): sys.path.insert(0, B + p)
def say(*a): open(LOG, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a) + '\n')
try:
    import unreal
    t = importlib.import_module('import_town_into_unreal_2026-12-25_r10'); E = unreal.EditorAssetLibrary; ML = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); H = '/Game/Bracknell_v3/Town_v4_3/Coral_Reef_lines_20261227'; n, s, w, cu, prop = t.node, t.scalar, t.wire, t.custom, t.to_property
    if not E.does_directory_exist(H): E.make_directory(H)
    p = H + '/M_T43_Worn_line'
    if E.does_asset_exist(p): E.delete_asset(p)
    M = AT.create_asset('M_T43_Worn_line', H, unreal.Material, unreal.MaterialFactoryNew()); wp = n(M, 'MaterialExpressionWorldPosition', -1100, 0); I = dict(P=wp, Colour=t.vector(M, 'Colour', (.150, .285, .400), -1100, 150), Under=t.vector(M, 'Under', (.050, .048, .046), -1100, 330), Worn=s(M, 'Worn', .43, -1100, 520))
    CODE = """struct Q { float h(float3 p) { p = frac(p * 0.3183099 + float3(0.71, 0.113, 0.419)); p *= 17.0; return frac(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float n(float3 x) { float3 i = floor(x), f = frac(x); f = f * f * (3.0 - 2.0 * f); return lerp(lerp(lerp(h(i), h(i + float3(1, 0, 0)), f.x), lerp(h(i + float3(0, 1, 0)), h(i + float3(1, 1, 0)), f.x), f.y), lerp(lerp(h(i + float3(0, 0, 1)), h(i + float3(1, 0, 1)), f.x), lerp(h(i + float3(0, 1, 1)), h(i + float3(1, 1, 1)), f.x), f.y), f.z); } };
Q q; float3 a = fmod(P, 20000.0); float v = q.n(a / 85.0) * 0.40 + q.n(a / 13.0) * 0.30 + q.n(a / 1.7) * 0.30; float c = saturate((v - Worn + 0.14) * 5.0); return lerp(Under, Colour * (0.86 + 0.28 * q.n(a / 31.0)), c * 0.92);"""
    c = cu(M, CODE, 'CMOT_FLOAT3', list(I), -600, 100, 'worn by feet and tyres'); [w(x, c, k) for k, x in I.items()]; prop(c, 'MP_BASE_COLOR'); prop(s(M, 'Roughness', .82, -600, 500), 'MP_ROUGHNESS'); prop(s(M, 'Specular', .3, -600, 600), 'MP_SPECULAR'); t.finish_material(M, p, ('MATUSAGE_NANITE',))
    try: say('pixel instructions', ML.get_statistics(M).get_editor_property('num_pixel_shader_instructions'))          # 0 would mean it did not compile
    except Exception as e: say('statistics', str(e)[:120])
    say('DONE')
except Exception: say('STOPPED', traceback.format_exc()[-1500:])
