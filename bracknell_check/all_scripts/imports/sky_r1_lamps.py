"""Time of day while you walk round Bracknell: the real sun over Bracknell, street lamps and lit windows after dark.     Claude, 25 December 2026, for Project Bracknell.
In the game:  T  next time of day      Left Shift + T  back      (walk_r4 calls tick())
In the editor, once per map (nothing of the owner's is touched, everything new lies in Town_v4_0/Night and in the folder 'Town v4/Night'):   import sky_r1 as s; s.prepare('town12')
The sun is worked out from date and clock for 51.41 N, 0.75 W (a day in June, because the trees are in leaf).  Everything the game changes is in the game's own copy of the world: when you stop, the map is as it was."""
import json, math, os, unreal
HERE = os.path.dirname(os.path.abspath(__file__)); HOME = '/Game/Bracknell_v3/Town_v4_0/Night'; FOLD = 'Town v4/Night'
LAT, LON, DAY, SUMMER = 51.41, -0.75, 172, 1.0          # 21 June; British Summer Time is one hour ahead
TIMES = (('as built, early afternoon', None), ('17:30', 17.5), ('20:20, evening sun', 20.33), ('21:35, sunset', 21.58), ('22:10, dusk', 22.17), ('23:45, night', 23.75), ('04:30, first light', 4.5), ('05:40, early morning', 5.67), ('08:00', 8.0), ('13:00, midday', 13.0))
POOL, NEAR, LAMP_CD, WINDOW, MOON = 44, 14000.0, 7.0, 0.045, 0.05
SHOP_CD, SHOP_DAY = 4.8, .10          # the lamps inside shops (shop_lamps_r1.py puts them there): candela at NIGHT_EXPO, and how much of that one sees by day
NIGHT_EXPO = 6.0          # lamps and windows are made for this exposure; earlier in the evening they are given more, so that they look the same
# height of the sun: strength of the sun, of the sky, exposure.  Below the horizon the sun lights the sky only (_apply), so it may be as strong there as the picture needs
KEY = ((-18.0, 0.0, 3.3, 6.0), (-12.0, 1500.0, 2.9, 5.4), (-9.0, 3400.0, 2.6, 4.8), (-6.0, 1500.0, 2.7, 3.6), (-4.4, 420.0, 2.6, 2.5), (-3.0, 160.0, 2.5, 2.25), (-0.5, 34.0, 2.4, 2.1), (0.0, 24.0, 2.4, 2.0), (2.0, 13.0, 2.5, 1.65), (4.0, 10.0, 2.5, 1.4), (10.0, 10.0, 2.5, 0.95), (20.0, 10.0, 2.4, 0.6), (35.0, 10.0, 2.4, 0.35), (62.0, 10.0, 2.3, 0.2))
S = globals().get('S') or dict(world=None, i=0, a=None, now=None, goal=None, t=0.0, down=set(), lamps=None, pool=[], at=None, scan=0.0, seen={}, night=0.0, bias=0.35, wx=None)


# ---------------------------------------------------------------- the sun
def sun(hour, day=DAY):
    """clock time in Bracknell -> (height, direction from north clockwise) in degrees"""
    u = hour - SUMMER; g = 2 * math.pi / 365 * (day - 1 + (u - 12) / 24)
    eq = 229.18 * (.000075 + .001868 * math.cos(g) - .032077 * math.sin(g) - .014615 * math.cos(2 * g) - .040849 * math.sin(2 * g))
    d = .006918 - .399912 * math.cos(g) + .070257 * math.sin(g) - .006758 * math.cos(2 * g) + .000907 * math.sin(2 * g) - .002697 * math.cos(3 * g) + .00148 * math.sin(3 * g)
    h = math.radians((u * 60 + eq + 4 * LON) / 4 - 180); f = math.radians(LAT)
    e = -math.cos(d) * math.sin(h); n = math.sin(d) * math.cos(f) - math.cos(d) * math.sin(f) * math.cos(h); z = math.sin(f) * math.sin(d) + math.cos(f) * math.cos(d) * math.cos(h)
    return math.degrees(math.asin(max(-1.0, min(1.0, z)))), math.degrees(math.atan2(e, n)) % 360.0
def shine(h, a):
    """height and direction of the sun -> which way its light travels in Unreal (x east, y south)"""
    return -h, math.degrees(math.atan2(math.cos(math.radians(a)), -math.sin(math.radians(a))))
def keyed(h):
    if h <= KEY[0][0]: return KEY[0][1:]
    for p, q in zip(KEY, KEY[1:]):
        if h <= q[0]: k = (h - p[0]) / (q[0] - p[0]); return tuple(x + (y - x) * k for x, y in zip(p[1:], q[1:]))
    return KEY[-1][1:]


# ---------------------------------------------------------------- once in the editor
def _set(o, k, v):
    try: o.set_editor_property(k, v); return True
    except Exception as e: print('   could not set %s: %s' % (k, str(e)[:120])); return False
def materials(tag):
    """rooms behind the windows and the lamps' glasses get a parent of their own that shines after dark: a share of the windows, each by its own chance"""
    import workers_r1 as w; t = w.t; t.use(tag); J = t.read_json(); E = unreal.EditorAssetLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); MEL = unreal.MaterialEditingLibrary; DEST = t.DEST
    if not E.does_directory_exist(HOME): E.make_directory(HOME)
    mpc = HOME + '/MPC_Town_Night'
    if not E.does_asset_exist(mpc):
        c = AT.create_asset('MPC_Town_Night', HOME, unreal.MaterialParameterCollection, unreal.MaterialParameterCollectionFactoryNew()); L = []
        for n in ('Night', 'Wet', 'Spare'):
            q = unreal.CollectionScalarParameter(); q.set_editor_property('parameter_name', n); q.set_editor_property('default_value', 0.0); L.append(q)
        c.set_editor_property('scalar_parameters', L); E.save_asset(mpc, only_if_is_dirty=False)
    C = unreal.load_asset(mpc); path = HOME + '/M_House_Night'
    if not E.does_asset_exist(path):
        m = AT.create_asset('M_House_Night', HOME, unreal.Material, unreal.MaterialFactoryNew()); n, s, wire, prop = t.node, t.scalar, t.wire, t.to_property
        col = t.vector(m, 'Colour', (.5, .5, .5), -900, 0); rough = s(m, 'Roughness', .85, -900, 300); met = s(m, 'Metallic', 0., -900, 420); spe = s(m, 'Specular', .5, -900, 520); glow = s(m, 'Glow', 0., -900, 620); sky = s(m, 'Sky', 1., -900, 720); amt = s(m, 'ShadeAmount', .36, -900, 200); vc = n(m, 'MaterialExpressionVertexColor', -900, 100)
        base = t.custom(m, 'return C * (V * A + 0.82);', 'CMOT_FLOAT3', ['C', 'V', 'A'], -600, 0, 'as the plain one'); wire(col, base, 'C', 'RGB'); wire(vc, base, 'V', 'R'); wire(amt, base, 'A')
        rnd = n(m, 'MaterialExpressionPerInstanceRandom', -900, 900); share = s(m, 'LitShare', .36, -900, 1000); k = s(m, 'LitStrength', 1., -900, 1100); night = n(m, 'MaterialExpressionCollectionParameter', -900, 1200, collection=C, parameter_name='Night'); floor = s(m, 'LitFloor', .25, -900, 1300)
        em = t.custom(m, 'float on = step(R, H); float w = frac(R * 57.31); float3 T = lerp(float3(1.0, 0.62, 0.30), float3(1.0, 0.86, 0.66), w); return C * G + on * N * K * (0.55 + 0.9 * frac(R * 131.7)) * T * (C + F);', 'CMOT_FLOAT3', ['C', 'G', 'R', 'H', 'N', 'K', 'F'], -500, 900, 'lamplight behind the curtains')
        for src, pin, o in ((col, 'C', 'RGB'), (glow, 'G', ''), (rnd, 'R', ''), (share, 'H', ''), (night, 'N', ''), (k, 'K', ''), (floor, 'F', '')): wire(src, em, pin, o)
        prop(base, 'MP_BASE_COLOR'); prop(rough, 'MP_ROUGHNESS'); prop(met, 'MP_METALLIC'); prop(spe, 'MP_SPECULAR'); prop(sky, 'MP_AMBIENT_OCCLUSION'); prop(em, 'MP_EMISSIVE_COLOR')
        t.finish_material(m, path, ('MATUSAGE_NANITE', 'MATUSAGE_INSTANCED_STATIC_MESHES'))
    P = unreal.load_asset(path); done = []; import re; REG = unreal.AssetRegistryHelpers.get_asset_registry(); OLD = {}
    for d in REG.get_assets_by_path('/Game/Bracknell_v3/Houses', recursive=True):
        r = re.match(r'/Game/Bracknell_v3/Houses/Houses_town\w*/Materials/MI_House_(k_\w+)$', str(d.package_name))
        if r: OLD.setdefault(r.group(1), []).append(str(d.package_name))
    for name, q in (('k_room_back', dict(LitShare=.36, LitStrength=1.0)), ('k_room', dict(LitShare=.36, LitStrength=.8)), ('k_room_ceil', dict(LitShare=.36, LitStrength=1.2)), ('k_curtain', dict(LitShare=.36, LitStrength=.55)), ('k_blind', dict(LitShare=.36, LitStrength=.8)), ('k_net', dict(LitShare=.36, LitStrength=.7)), ('k_lamplens', dict(LitShare=1.1, LitStrength=60.0, LitFloor=.3))):
        L = OLD.get(name, [])
        if not L: print('   no material', name); continue
        for p_ in L:
            a = unreal.load_asset(p_)
            if a.get_editor_property('parent') != P: a.modify(); MEL.set_material_instance_parent(a, P)
            for k_, v in q.items(): MEL.set_material_instance_scalar_parameter_value(a, k_, v)
            MEL.update_material_instance(a); E.save_loaded_asset(a, only_if_is_dirty=False)
        done.append('%s x%d' % (name, len(L)))
    print('shine after dark:', ', '.join(done))
def lights():
    """a moon and a few dozen street lights that wait under the ground: in the game they jump to the lamp posts nearest to you"""
    e = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); there = {a.get_actor_label() for a in e.get_all_level_actors()} | {str(d.label) for d in (lambda r: r[1] if isinstance(r, tuple) else r)(unreal.WorldPartitionBlueprintLibrary.get_actor_descs())}; n = 0
    for i in range(POOL):
        l = 'T4 street light %02d' % i
        if l in there: continue
        a = e.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(0, 0, -20000), unreal.Rotator(roll=0, pitch=-90, yaw=0)); a.set_actor_label(l); a.set_folder_path(FOLD); _set(a, 'is_spatially_loaded', False); c = a.get_component_by_class(unreal.SpotLightComponent)
        c.set_mobility(unreal.ComponentMobility.MOVABLE); _set(c, 'intensity_units', unreal.LightUnits.CANDELAS); c.set_intensity(0.0); _set(c, 'attenuation_radius', 2600.0); _set(c, 'inner_cone_angle', 38.0); _set(c, 'outer_cone_angle', 72.0); _set(c, 'use_temperature', True); _set(c, 'temperature', 4100.0); _set(c, 'source_radius', 12.0); _set(c, 'cast_shadows', i < 10); _set(c, 'volumetric_scattering_intensity', .6); c.set_visibility(False); n += 1
    if 'T4 moon' not in there:
        a = e.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 9000), unreal.Rotator(roll=0, pitch=-38, yaw=120)); a.set_actor_label('T4 moon'); a.set_folder_path(FOLD); _set(a, 'is_spatially_loaded', False); c = a.get_component_by_class(unreal.DirectionalLightComponent)
        c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_intensity(0.0); c.set_light_color(unreal.LinearColor(.60, .74, 1.0, 1.0)); _set(c, 'atmosphere_sun_light', True); _set(c, 'atmosphere_sun_light_index', 1); _set(c, 'cast_shadows', True); c.set_visibility(False); n += 1
    print('lights that wait for the night: %d new' % n)
def prepare(tag):
    materials(tag); lights()


# ---------------------------------------------------------------- in the game
def _find(w):
    G = unreal.GameplayStatics; one = lambda cls, lab=None: next((a for a in G.get_all_actors_of_class(w, cls) if lab is None or a.get_actor_label() == lab), None); A = dict(sun=one(unreal.DirectionalLight, 'Sun'), moon=one(unreal.DirectionalLight, 'T4 moon'), sky=one(unreal.SkyLight), post=one(unreal.PostProcessVolume), clouds=one(unreal.VolumetricCloud), fog=one(unreal.ExponentialHeightFog))
    air = one(unreal.SkyAtmosphere); A['air'] = air.get_component_by_class(unreal.SkyAtmosphereComponent) if air else None
    if A['air']: c = A['air'].get_editor_property('other_absorption'); A['air0'] = (c.r, c.g, c.b)
    if A['moon']: A['moon'].light_component.set_editor_property('forward_shading_priority', 1); A['moon'].light_component.set_editor_property('light_source_angle', .53)          # (no yellow line about two lights)
    A['mpc'] = unreal.load_asset(HOME + '/MPC_Town_Night')          # (the editor's own asset list answers 'no' to everything while the game runs)
    S['pool'] = sorted((a for a in G.get_all_actors_of_class(w, unreal.SpotLight) if a.get_actor_label().startswith('T4 street light')), key=lambda a: a.get_actor_label())
    r = A['sun'].get_actor_rotation(); c = A['sun'].light_component; A['was'] = dict(pitch=r.pitch, yaw=r.yaw, sun=c.get_editor_property('intensity'), sky=A['sky'].light_component.get_editor_property('intensity'), bias=A['post'].get_editor_property('settings').get_editor_property('auto_exposure_bias'))
    if S['lamps'] is None:
        S['lamps'] = {}
        for f in [os.path.join(HERE, n) for n in (('street_lamps_v43.json', 'street_lamps_stations.json', 'street_lamps_stops.json', 'street_lamps_lexicon.json') if os.path.exists(os.path.join(HERE, 'street_lamps_v43.json')) else ('street_lamps_v4.json',) + tuple(globals().get('MORE_LAMPS', ())))]:          # walk_r7 adds Crowthorne's posts
            for q in (json.load(open(f)) if os.path.exists(f) else ()): S['lamps'].setdefault((q[0] // 5000, q[1] // 5000), []).append(q)
    return A
def _look(A, i):
    """what the sky should be at this entry of TIMES"""
    h = TIMES[i][1]; W = A['was']
    if h is None: return dict(pitch=W['pitch'], yaw=W['yaw'], sun=W['sun'], sky=W['sky'], bias=W['bias'], h=-W['pitch'])
    e, a = sun(h); p, y = shine(e, a); s, k, b = keyed(e); return dict(pitch=p, yaw=y, sun=s, sky=k, bias=b, h=e)
def _turn(a, b): return (b - a + 180.0) % 360.0 - 180.0
def _tint(A, q):
    """light that comes up from the ground goes down with the day; the sky after sunset is a little bluer than Unreal's own"""
    if 'low0' not in A: c = A['sky'].light_component.get_editor_property('lower_hemisphere_color'); A['low0'] = (c.r, c.g, c.b); c = A['sun'].light_component.get_editor_property('light_color'); A['col0'] = (c.r / 255.0, c.g / 255.0, c.b / 255.0)
    f = 2.0 ** (A['was']['bias'] - q['bias']) * (1.0 if q['h'] > 8 else .45 + .55 * max(0.0, q['h'] + 2) / 10.0); n = max(0.0, min(1.0, -q['h'] / 5.0)); L = A['low0']
    A['sky'].light_component.set_lower_hemisphere_color(unreal.LinearColor(L[0] * f * (1 - .25 * n), L[1] * f, L[2] * f * (1 + .35 * n), 1.0)); A['sun'].light_component.set_light_color(unreal.LinearColor(A['col0'][0] * (1 - .12 * n), A['col0'][1], A['col0'][2], 1.0), True)
    if A['air']: k = max(0.0, min(1.0, (6.0 - q['h']) / 6.0)); O = A['air0']; A['air'].set_other_absorption(unreal.LinearColor(O[0] + (1.0 - O[0]) * k, O[1] + (.75 - O[1]) * k, O[2], 1.0))          # Unreal's own ozone turns a low sun's sky purple; this gives the blue hour
def _under(A, low):
    """the sun is down: it still lights the sky, but no walls from below"""
    if A.get('low') == low: return
    A['low'] = low; c = A['sun'].light_component; c.set_lighting_channels(not low, False, False); c.set_indirect_lighting_intensity(0.0 if low else 1.0); c.set_cast_shadows(not low)
def _canopy():
    """how much of the sky the tree tops hide, on a 10 m grid (next/shade/make_shade.py)"""
    if S.get('can') is None:
        try: J = json.load(open(os.path.join(HERE, 'canopy_v42.json'))); S['can'] = (J['x0'], J['y0'], J['step'], J['w'], J['h'], open(os.path.join(HERE, 'canopy_v42.bin'), 'rb').read())
        except Exception as e: S['can'] = (); unreal.log_warning('no canopy grid: %r' % e)
    return S['can']
def shade(x, y):
    C = _canopy()
    if not C: return 0.0
    x0, y0, st, w, h, D = C; u, v = (x - x0) / st, (y - y0) / st; i, j = int(u), int(v)
    if not (0 <= u < w - 1 and 0 <= v < h - 1): return 0.0
    u -= i; v -= j; k = j * w + i; return ((D[k] * (1 - u) + D[k + 1] * u) * (1 - v) + (D[k + w] * (1 - u) + D[k + w + 1] * u) * v) / 255.0
ROOMS = ((-102100.0, -175000.0, -95200.0, -171500.0, 6500.0, 7900.0, 1.0),)          # halls lit by daylight from above: x, y from, x, y to, z from, to, how many stops the eye opens there by day.  Garth Hill's covered street with the reception rooms and the library at its west end (26 Dec, 10:45)
def _eye(w, A, x, y, dt, z=0.0):
    """in a wood the eye opens: up to one stop more under closed tree tops by day, a little more still when the sun is low"""
    h = S['now']['h']; day = max(0.0, min(1.0, (h + 1.0) / 4.0)); g = 0.0 if S.get('fly') else max(0.0, min(1.0, (shade(x, y) - .14) / .36)) * day * (1.0 + .4 * max(0.0, min(1.0, (18.0 - h) / 12.0)))
    for r in ROOMS:
        if r[0] < x < r[2] and r[1] < y < r[3] and r[4] < z < r[5] and not S.get('fly'): g = max(g, r[6] * day)
    e = S.get('eye', 0.0); S['eye'] = e = e + (g - e) * (1.0 if S.get('jump') else min(1.0, dt / 1.3)); S['jump'] = False
    if abs(e - S.get('eye_set', 0.0)) > .02: S['eye_set'] = e; _apply(w, A, S['now'])
def _apply(w, A, q):
    f = S['wx'] or dict(sun=1.0, sky=1.0, expo=0.0); q = dict(q, sun=q['sun'] * f['sun'], sky=q['sky'] * f['sky'], bias=q['bias'] + f['expo'] + S.get('eye_set', 0.0))          # what the weather and the trees let through
    A['sun'].set_actor_rotation(unreal.Rotator(roll=0.0, pitch=q['pitch'], yaw=q['yaw']), False); A['sun'].light_component.set_intensity(q['sun']); _under(A, q['h'] < -.4 or f.get('direct', 1.0) < .55); A['sky'].light_component.set_intensity(q['sky']); _tint(A, q)
    s = A['post'].get_editor_property('settings'); s.set_editor_property('auto_exposure_bias', q['bias']); s.set_editor_property('override_white_temp', True); s.set_editor_property('white_temp', f.get('temp', 6500.0)); A['post'].set_editor_property('settings', s); N = max(0.0, min(1.0, (2.0 - q['h']) / 5.0)); S['night'] = N; S['bias'] = q['bias']
    if A['mpc']: unreal.MaterialLibrary.set_scalar_parameter_value(w, A['mpc'], 'Night', N * WINDOW * 2.0 ** (NIGHT_EXPO - q['bias']))
    S['moon'] = max(0.0, min(1.0, (-4.0 - q['h']) / 8.0)) * (.25 + .75 * f.get('direct', 1.0)); _moon(A); _shops(w)
def _moon(A):
    """the moon lights the night sky; among street lamps and shop windows its own light on walls and paving is not noticed, so it is left out there"""
    if not A['moon']: return
    c = A['moon'].light_component; d = S.get('moon', 0.0); lit = S.get('lit', 0.0); c.set_visibility(d > 0); c.set_intensity(MOON * d)
    town = lit > (.45 if A.get('town') else .8)
    if A.get('town') != town: A['town'] = town; c.set_lighting_channels(not town, False, False); c.set_cast_shadows(not town)
def _shops(w, again=False):
    """shops shine onto the paving after dark"""
    if again or S.get('shops') is None: S['shops'] = [(a.light_component, .75 if a.get_actor_label().endswith('u') else .38) for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.PointLight) if a.get_actor_label().startswith('T4_Shop_')]
    k = SHOP_CD * 2.0 ** (NIGHT_EXPO - S['bias']) * (SHOP_DAY + (1.0 - SHOP_DAY) * min(1.0, S['night'] * 1.6))
    try:
        for c, q in S['shops']: c.set_intensity(k * q)
    except Exception: S['shops'] = None          # one of them has just been unloaded: next time anew
def _lamps(w, x, y):
    """the waiting lights go to the lamp posts nearest to you"""
    on = S['night'] > .15; c = (int(x) // 5000, int(y) // 5000); L = []
    if on:
        for i in range(c[0] - 3, c[0] + 4):
            for j in range(c[1] - 3, c[1] + 4): L += S['lamps'].get((i, j), ())
        L = sorted(L, key=lambda q: (q[0] - x) ** 2 + (q[1] - y) ** 2)[:len(S['pool'])]; L = [q for q in L if (q[0] - x) ** 2 + (q[1] - y) ** 2 < NEAR ** 2]
    for k, a in enumerate(S['pool']):
        l = a.light_component
        if k < len(L): a.set_actor_location(unreal.Vector(L[k][0], L[k][1], L[k][2]), False, True); q = L[k]; l.set_intensity(LAMP_CD * (q[4] if len(q) > 4 else 1.0) * min(1.0, S['night'] * 1.6) * 2.0 ** (NIGHT_EXPO - S['bias'])); l.set_temperature(q[5] if len(q) > 5 else 4100.0); l.set_visibility(True)
        elif l.is_visible(): l.set_visibility(False)
    if S['a'] and S.get('moon'): S['lit'] = S.get('lit', 0.0) * .5 + .5 * min(1.0, sum((q[0] - x) ** 2 + (q[1] - y) ** 2 < 4500.0 ** 2 for q in L) / 6.0); _moon(S['a'])
def _rooms(w):
    """the lamps indoors are bright enough for daylight; after dark they are turned down as the eye opens"""
    f = min(1.0, 2.0 ** (S.get('b0', .35) - S['bias']) * 1.5); _shops(w, True)
    for a in list(unreal.GameplayStatics.get_all_actors_of_class(w, unreal.PointLight)) + list(unreal.GameplayStatics.get_all_actors_of_class(w, unreal.RectLight)):
        if a.get_actor_label().startswith(('T4_Xmas', 'T4_Shop', 'T4 ride')): continue          # winter_r1 and _shops look after these
        n = a.get_name(); c = a.light_component
        if n not in S['seen']: S['seen'][n] = c.get_editor_property('intensity')
        c.set_intensity(S['seen'][n] * f)
def go(i, quick=False):
    S['i'] = i % len(TIMES); S['goal'] = None; S['quick'] = quick
def tick(w, pc, p, dt, pressed=None, back=False, wx=None, again=False):
    """called by the walking script in every frame of the game; pressed: T was just pressed"""
    if S['world'] != w.get_path_name() or S['a'] is None:
        S.update(world=w.get_path_name(), i=0, a=_find(w), now=None, goal=None, at=None, seen={}, night=0.0, t=0.0, shops=None, moon=0.0, lit=0.0, eye=0.0, eye_set=0.0, jump=True); S['b0'] = S['a']['was']['bias']; S['bias'] = S['b0']; S['now'] = _look(S['a'], 0)
    if pressed:
        go(S['i'] + (-1 if back else 1)); unreal.SystemLibrary.print_string(w, TIMES[S['i']][0], True, False, unreal.LinearColor(1.0, .95, .75, 1.0), 4.0, 'walktime')
    A = S['a']; q = S['now']; S['wx'] = wx
    if S['goal'] is None: S['goal'] = _look(A, S['i']); S['from'] = dict(q); S['t'] = 0.0
    g = S['goal']
    if S['t'] < 1.0:
        S['t'] = 1.0 if S.get('quick') else min(1.0, S['t'] + dt / 2.5); k = S['t'] * S['t'] * (3 - 2 * S['t']); f = S['from']
        S['now'] = {n: (f[n] + _turn(f[n], g[n]) * k if n in ('pitch', 'yaw') else f[n] + (g[n] - f[n]) * k) for n in g}; _apply(w, A, S['now']); S['at'] = None; S['scan'] = 9.0 if S['t'] >= 1.0 else S['scan']
    elif again: _apply(w, A, S['now'])
    a = p.get_actor_location(); S['scan'] += dt; _eye(w, A, a.x, a.y, dt, a.z)
    if S['at'] is None or (a.x - S['at'][0]) ** 2 + (a.y - S['at'][1]) ** 2 > 600.0 ** 2: S['at'] = (a.x, a.y); _lamps(w, a.x, a.y)
    if S['scan'] > 3.0: S['scan'] = 0.0; _rooms(w) if S['bias'] > S['b0'] + .2 or S['seen'] else None
