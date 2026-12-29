"""One map with everything in it, version 4.1: made from v4_0 by a second Unreal without a window (render_jobs/ueq2_session.py), while v4_0 stays open for the owner.     Claude, 25 December 2026, for Project Bracknell.
The notes below are those of r1, which made v4_0 out of v3_16.
A NEW map, /Game/Maps/Bracknell_v4_0_Landscape2m, made from a copy of the owner's main map v3_16: his landscape, sky, trees outside our squares, footbridges and his Coral Reef model stay;
in the squares that the new town covers its streets, houses, gardens, trees and landmarks take the place of the old blocks.  v3_16 is opened to copy it and never saved.
    import bracknell_map_r1 as m
    m.go('town10')            does every step one after the other, a little in each frame, so that Unreal stays awake; m.state() says how far it is; m.stop() stops after the step at hand
    m.STEPS                   the steps; m.go('town10', only=('kit',)) does single ones again: what stands already is left alone
Nothing is deleted from the owner's map.  In the copy the old blocks, trees and lamps of our squares are hidden and kept in the folder 'Held for owner approval'; 14 pieces of landscape that lie wholly under the new town are left out of the copy."""
import csv, glob, json, math, os, re, sys, time, traceback
import unreal
HERE = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else ''
VER = open(os.path.join(HERE, '..', 'render_jobs', 'map_now.txt')).read().strip()          # v4_1, v4_2 ...: the newest map, the only one these scripts may change
FROM_ = os.path.join(HERE, '..', 'render_jobs', 'map_from.txt'); FROM = open(FROM_).read().strip() if os.path.exists(FROM_) else 'v4_0'          # the version a new copy is made from (26 Dec)
OLD, NEW, HOME = '/Game/Maps/Bracknell_%s_Landscape2m' % FROM, '/Game/Maps/Bracknell_%s_Landscape2m' % VER, '/Game/Bracknell_v3/Town_v4_1'          # r2: v4_1 is a copy of v4_0 that takes the third round in; v4_0 is only read
HERE_ = os.path.dirname(os.path.abspath(__file__))
SQUARES = [(485000 + i * 1000, 165000 + j * 1000) for i in range(5) for j in range(5)]
HELD = 'Held for owner approval/Old blocks under the new town (v4_0)'
HIS = '/Game/Bracknell_v3/Landscape/MI_Bracknell_Landscape_v3e_worldcover_rvt_s2'          # his landscape's own material in v3_16 (only read)
RECT = (-300000.0, -200000.0, 200000.0, 300000.0)          # our squares in Unreal centimetres: x from, y from, x to, y to (south is +y)
def north(on=True):
    """m.north(): our squares are then the southern 25 and the northern 10 (up to N172000).  The northern half is a set of its own (its name begins with town_n); what it brings is called T4n_..., the southern T4_..."""
    global SQUARES, RECT
    SQUARES = [(485000 + i * 1000, 165000 + j * 1000) for i in range(5) for j in range(7 if on else 5)]; RECT = (-300000.0, -400000.0 if on else -200000.0, 200000.0, 300000.0)
CROW = [(482000 + i * 1000, 163000 + j * 1000) for i in range(5) for j in range(2)] + [(484000, 165000)]
def crow():
    """m.crow(): our squares are then the eleven of Crowthorne (set town_c...); what it brings is called T4c_..."""
    global SQUARES, RECT
    SQUARES = list(CROW); RECT = (-600000.0, 200000.0, -100000.0, 500000.0)
def px(): return 'T4n' if S['tag'].startswith('town_n') else 'T4c' if S['tag'].startswith('town_c') else 'T4'
def nn(): return '_nc' if SQUARES[0] == CROW[0] else '_n' if RECT[1] < -300000 else ''          # the landscape's material has the hole in it: another one when the north is in
EAL, AT, MEL = unreal.EditorAssetLibrary, unreal.AssetToolsHelpers.get_asset_tools(), unreal.MaterialEditingLibrary
LS, WPL = unreal.EditorLoadingAndSavingUtils, unreal.WorldPartitionBlueprintLibrary
PROJECT = os.path.normpath(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())); LOGF = os.path.join(PROJECT, 'Saved', 'Claude_2026-12-24', 'map_%s_log.txt' % VER)
S = dict(todo=[], gen=None, step='', handle=None, tag='', busy=False, wait=0, said=[], t0=0.0, done=0, of=0, err='')


def eas(): return unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
def world(): return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name()
def town():
    if HERE and HERE not in sys.path: sys.path.insert(0, HERE)
    import bracknell_r10 as b
    b.t.use(S['tag']); return b.t
def say(s):
    s = time.strftime('%H:%M:%S ') + s; S['said'].append(s); print(s); f = open(LOGF, 'a', encoding='utf-8'); f.write(s + '\n'); f.close()
def dirty(): return [p.get_name() for p in LS.get_dirty_map_packages()] + [p.get_name() for p in LS.get_dirty_content_packages()]
def ours(n): return n.startswith((NEW, HOME, '/Game/__ExternalActors__/Maps/' + NEW.split('/')[-1], '/Game/__ExternalObjects__/Maps/' + NEW.split('/')[-1], '/Temp/'))
def in_new():
    if not world().startswith(NEW): raise RuntimeError('open the new map first (open now: %s)' % world())
def descs():
    r = WPL.get_actor_descs(); return r[1] if isinstance(r, tuple) else r
def labels(): return {a.get_actor_label(): a for a in eas().get_all_level_actors()}
def names(): return set(labels()) | {str(d.label) for d in descs()}          # also what stands in the map and is not loaded just now
def folder(p):
    if not EAL.does_directory_exist(p): EAL.make_directory(p)
def setp(o, k, v):
    try: o.set_editor_property(k, v); return True
    except Exception as e: say('   could not set %s: %s' % (k, str(e)[:120])); return False


# ---------------------------------------------------------------- the steps.  Each is a generator: it does a little, then hands back to Unreal
def copy():
    """v4_0 is loaded whole and saved under the new name (as every version before it was made)"""
    if EAL.does_asset_exist(NEW):
        if not world().startswith(NEW): LS.load_map(NEW)
        say('the new map is there already: opened'); yield; return
    bad = dirty()
    if bad: raise RuntimeError('unsaved changes are open: %s' % bad[:8])
    if not world().startswith(OLD): LS.load_map(OLD); yield
    n = len(descs()); WPL.load_actors([d.guid for d in descs()]); yield
    say('%s is loaded: %d of %d things' % (FROM, len(eas().get_all_level_actors()), n)); w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if dirty(): raise RuntimeError('loading changed something: %s' % dirty()[:5])
    if not LS.save_map(w, NEW): raise RuntimeError('the copy could not be saved')
    yield
    LS.load_map(NEW); yield
    say('the copy is open: %s, %d things' % (world(), len(descs())))
def load_ours():
    """loads what stands in and round our squares (the rest of the borough need not be in memory)"""
    in_new(); b = unreal.Box(unreal.Vector(RECT[0] - 1000, RECT[1] - 1000, -1e6), unreal.Vector(RECT[2] + 1000, RECT[3] + 1000, 1e6))
    g = [d.guid for d in descs() if d.bounds.min.x < b.max.x and d.bounds.max.x > b.min.x and d.bounds.min.y < b.max.y and d.bounds.max.y > b.min.y]
    WPL.load_actors(g); WPL.pin_actors(g) if hasattr(WPL, 'pin_actors') else None; yield
    say('loaded round our squares: %d' % len(g))
def load_some():
    """only the lamps besides what is always there (homes, ground, trees, landmarks, his things): the volumes that change are loaded by drop().  So the second editor needs 5 GB instead of 30 (25 Dec, 20:15)"""
    in_new(); g = [d.guid for d in descs() if re.match(r'T4n?_Lamp_', str(d.label))]; WPL.load_actors(g); yield
    say('loaded besides: %d lamps; %d things in memory of %d' % (len(g), len(eas().get_all_level_actors()), len(descs())))
def load_north():
    """only what stands in the northern ten squares: with the whole town loaded as well the memory ran low (25 Dec, 17:31)"""
    in_new(); x0, x1, y0, y1 = RECT[0] - 1000, RECT[2] + 1000, RECT[1] - 1000, -200000.0 + 1000; g = [d.guid for d in descs() if d.bounds.min.x < x1 and d.bounds.max.x > x0 and d.bounds.min.y < y1 and d.bounds.max.y > y0]
    WPL.load_actors(g); WPL.pin_actors(g) if hasattr(WPL, 'pin_actors') else None; yield
    say('loaded in the north: %d' % len(g))
def far(around=200000.0):
    """his landscape all over the borough, and his trees up to 2 km round the town, are there from the start: they came only 600 m round the player, so hills and edges showed blue nothing behind (seen 25 Dec, 17:45)"""
    in_new(); L = []; T = []
    for d in descs():
        l = str(d.label); b = d.bounds
        if not d.get_editor_property('is_spatially_loaded'): continue
        if l.startswith('LandscapeStreamingProxy'): L.append(d.guid)
        elif l.startswith('PCG trees VOM') and b.min.x < RECT[2] + around and b.max.x > RECT[0] - around and b.min.y < RECT[3] + around and b.max.y > RECT[1] - around: T.append(d.guid)
    WPL.load_actors(L); yield
    WPL.load_actors(T); yield
    n = k = held = 0
    for a in list(eas().get_all_level_actors()):
        l = a.get_actor_label(); c = a.get_class().get_name()
        if c != 'LandscapeStreamingProxy' and not l.startswith('PCG trees VOM'): continue
        if str(a.get_folder_path()).startswith(HELD): held += 1; continue
        if not a.get_editor_property('is_spatially_loaded'): continue
        a.modify(); setp(a, 'is_spatially_loaded', False); ok = not a.get_editor_property('is_spatially_loaded'); n += ok; k += not ok
        if (n + k) % 20 == 0: yield
    say('always there now: %d pieces of landscape and trees; could not be changed: %d; held: %d' % (n, k, held))
def hold():
    """the old blocks, water sheets, trees, street lights and lit signs of our squares: hidden and out of the game, kept in one folder"""
    in_new(); n = {}
    KIND = (('BRK_BLDG_', 'Buildings'), ('BRK_WATER_FLAT_', 'Water'), ('PCG trees VOM', 'Trees'), ('PCG street lights BFC', 'Street lights'), ('PCG lit assets BFC', 'Lit signs and beacons'))
    for a in list(eas().get_all_level_actors()):
        l = a.get_actor_label(); q = re.search(r'E(\d{6})_N(\d{6})', l); k = [f for p, f in KIND if l.startswith(p)]
        if not k or not q or (int(q.group(1)), int(q.group(2))) not in SQUARES or str(a.get_folder_path()).startswith(HELD): continue
        a.modify(); a.set_folder_path(HELD + '/' + k[0]); a.set_actor_hidden_in_game(True); setp(a, 'is_editor_only_actor', True)
        for c in a.get_components_by_class(unreal.PCGComponent): c.modify(); setp(c, 'activated', False); c.cleanup(True)
        for c in a.get_components_by_class(unreal.PrimitiveComponent):
            c.modify(); c.set_visibility(False, True); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        n[k[0]] = n.get(k[0], 0) + 1
        if sum(n.values()) % 20 == 0: yield
    say('held: ' + ', '.join('%s %d' % q for q in sorted(n.items())))


OUTLINE = os.path.join(HERE, 'coral_outline.json')
UNION = [(-300000, -400000), (200000, -400000), (200000, 300000), (-100000, 300000), (-100000, 500000), (-600000, 500000), (-600000, 300000), (-400000, 300000), (-400000, 200000), (-300000, 200000)]          # both halves and Crowthorne as one outline, so that nothing of the landscape shows along the line between them
def under(x, y):
    """the same as in the material, for a point: how deep it lies inside the outline of the whole new town (cm; below 0 outside)"""
    d = 1e12; inside_ = False; n = len(UNION)
    for i in range(n):
        ax, ay = UNION[i]; bx, by = UNION[i - 1]; ex, ey = bx - ax, by - ay; k = max(0.0, min(1.0, ((x - ax) * ex + (y - ay) * ey) / (ex * ex + ey * ey))); d = min(d, math.hypot(x - ax - ex * k, y - ay - ey * k))
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax: inside_ = not inside_
    return d if inside_ else -d
def poly_code(P, name, sign):
    """HLSL: the distance of p to the outline P; sign -1: positive inside, +1: positive outside"""
    return (' float %s; { const int N = %d; const float2 V[%d] = {%s}; float e = 1e12; float s = %d; [loop] for (int i = 0, j = N - 1; i < N; j = i, i++) { float2 a = V[j] - V[i]; float2 w = p - V[i]; float2 b = w - a * saturate(dot(w, a) / dot(a, a)); e = min(e, dot(b, b));'
            ' bool c1 = p.y >= V[i].y, c2 = p.y < V[j].y, c3 = a.x * w.y > a.y * w.x; if ((c1 && c2 && c3) || (!c1 && !c2 && !c3)) s = -s; } %s = s * sqrt(e); }') % (name, len(P), len(P), ', '.join('float2(%.0f, %.0f)' % q for q in P), sign, name)
def hole_code():
    """how deep a point lies under the new town, in centimetres (below 0: outside, his landscape shows): inside our squares and outside the outline of his Coral Reef"""
    if nn() == '_nc':
        o = json.load(open(OUTLINE))['outline']; P = [((x - 3000.0) * 100.0, (3000.0 - y) * 100.0) for x, y in o]; P = P[:-1] if P[0] == P[-1] else P; x0, x1, y0, y1 = min(q[0] for q in P), max(q[0] for q in P), min(q[1] for q in P), max(q[1] for q in P)
        return 'float2 p = WP.xy;' + poly_code(UNION, 'd', -1) + ' if (d <= 0) return d; if (p.x > %.1f && p.x < %.1f && p.y > %.1f && p.y < %.1f) {' % (x0 - 400, x1 + 400, y0 - 400, y1 + 400) + poly_code(P, 'c', 1) + ' d = min(d, c); } return d;'
    o = json.load(open(OUTLINE))['outline']; P = [((x - 3000.0) * 100.0, (3000.0 - y) * 100.0) for x, y in o]
    if P[0] == P[-1]: P = P[:-1]
    x0, x1, y0, y1 = min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P)
    return ('float2 p = WP.xy; float d = min(min(p.x - (%.1f), %.1f - p.x), min(p.y - (%.1f), %.1f - p.y)); if (d <= 0) return d;' % (RECT[0], RECT[2], RECT[1], RECT[3])
            + ' if (p.x > %.1f && p.x < %.1f && p.y > %.1f && p.y < %.1f) { const int N = %d; const float2 V[%d] = {%s};' % (x0 - 400, x1 + 400, y0 - 400, y1 + 400, len(P), len(P), ', '.join('float2(%.0f, %.0f)' % p for p in P))
            + ' float e = 1e12; float s = 1; [loop] for (int i = 0, j = N - 1; i < N; j = i, i++) { float2 a = V[j] - V[i]; float2 w = p - V[i]; float2 b = w - a * saturate(dot(w, a) / dot(a, a)); e = min(e, dot(b, b));'
            + ' bool c1 = p.y >= V[i].y, c2 = p.y < V[j].y, c3 = a.x * w.y > a.y * w.x; if ((c1 && c2 && c3) || (!c1 && !c2 && !c3)) s = -s; } d = min(d, s * sqrt(e)); } return d;')
def material():
    """a copy of his landscape's material with one thing more: nothing is drawn from 1 m inside the edge of the new town on, and that last metre lies 3 cm lower"""
    folder(HOME + '/Landscape'); L = [a for a in eas().get_all_level_actors() if a.get_class().get_name() == 'Landscape'][0]; now = L.get_editor_property('landscape_material'); mi = HOME + '/Landscape/MI_Bracknell_Landscape_v4_town' + nn(); m = HOME + '/Landscape/M_Bracknell_Landscape_v4_town' + nn()
    if not EAL.does_asset_exist(m):
        base = unreal.load_asset(HIS).get_base_material() if nn() and EAL.does_asset_exist(HIS) else now.get_base_material(); src = unreal.SystemLibrary.get_path_name(base).split('.')[0]; M = EAL.duplicate_asset(src, m); yield
        setp(M, 'blend_mode', unreal.BlendMode.BLEND_MASKED); t = town(); wp = t.node(M, 'MaterialExpressionWorldPosition', -1200, 2600)
        c = t.custom(M, hole_code(), 'CMOT_FLOAT1', ['WP'], -900, 2600, 'how deep under the new town'); t.wire(wp, c, 'WP')
        a = t.custom(M, 'return D < 100.0 ? 1.0 : 0.0;', 'CMOT_FLOAT1', ['D'], -600, 2600, 'his landscape shows'); t.wire(c, a, 'D'); t.to_property(a, 'MP_OPACITY_MASK')
        z = t.custom(M, 'return float3(0, 0, D > 0.0 ? -3.0 : 0.0);', 'CMOT_FLOAT3', ['D'], -600, 2800, 'the last metre dips under'); t.wire(c, z, 'D'); t.to_property(z, 'MP_WORLD_POSITION_OFFSET')
        MEL.recompile_material(M); yield
        EAL.save_asset(m, only_if_is_dirty=False)
    if not EAL.does_asset_exist(mi):
        I = EAL.duplicate_asset(HIS if nn() and EAL.does_asset_exist(HIS) else unreal.SystemLibrary.get_path_name(now).split('.')[0], mi); MEL.set_material_instance_parent(I, unreal.load_asset(m)); MEL.update_material_instance(I); EAL.save_asset(mi, only_if_is_dirty=False); yield
    I = unreal.load_asset(mi)
    if unreal.SystemLibrary.get_path_name(now) != unreal.SystemLibrary.get_path_name(I): L.modify(); L.set_editor_property('landscape_material', I); yield
    say('landscape material: %s' % I.get_name())
def landscape():
    """the material on every piece of his landscape near us; the pieces that lie wholly under the new town are taken out of this copy"""
    in_new()
    for _ in material(): yield
    I = unreal.load_asset(HOME + '/Landscape/MI_Bracknell_Landscape_v4_town' + nn()); o = json.load(open(OUTLINE))['outline']; cx = [(x - 3000.0) * 100 for x, _ in o]; cy = [(3000.0 - y) * 100 for _, y in o]; gone = kept = other = 0
    for a in list(eas().get_all_level_actors()):
        if a.get_class().get_name() != 'LandscapeStreamingProxy': continue
        c, e = a.get_actor_bounds(False); x0, x1, y0, y1 = c.x - e.x, c.x + e.x, c.y - e.y, c.y + e.y
        if (all(under(x0 + (x1 - x0) * i / 20.0, y0 + (y1 - y0) * j / 20.0) >= 150 for i in range(21) for j in range(21)) if nn() == '_nc' else x0 >= RECT[0] + 150 and x1 <= RECT[2] - 150 and y0 >= RECT[1] + 150 and y1 <= RECT[3] - 150) and not (x1 > min(cx) - 600 and x0 < max(cx) + 600 and y1 > min(cy) - 600 and y0 < max(cy) + 600):
            n = a.get_actor_label(); ok = eas().destroy_actor(a); gone += bool(ok); say('   landscape piece %s %s' % (n, 'left out' if ok else 'COULD NOT BE LEFT OUT')); yield; continue
        kept += 1
        if a.get_editor_property('landscape_material') != I:
            other += 1; a.modify(); setp(a, 'landscape_material', I)
            if other % 6 == 0: yield
    say('landscape: %d pieces left out, %d kept near us, material set by hand on %d' % (gone, kept, other))


def stand(mesh, label, fold, x, y, z, shadow=True, spatial=False):
    a = eas().spawn_actor_from_object(mesh, unreal.Vector(x, y, z), unreal.Rotator(0.0, 0.0, 0.0)); a.set_actor_label(label); a.set_folder_path(fold); setp(a, 'is_spatially_loaded', spatial); c = a.static_mesh_component; c.set_mobility(unreal.ComponentMobility.STATIC)
    if not shadow: c.set_cast_shadow(False)
    return a
def unseen(a):
    """a mesh that is only there to stand and drive on"""
    c = a.static_mesh_component; a.modify(); c.modify(); c.set_visibility(False); c.set_hidden_in_game(True); c.set_cast_shadow(False); c.set_collision_profile_name('BlockAll')
    for k in ('affect_distance_field_lighting', 'affect_dynamic_indirect_lighting', 'visible_in_ray_tracing', 'visible_in_reflection_captures', 'visible_in_real_time_sky_captures', 'receives_decals'): setp(c, k, False)
def home(t, q):
    """the folder that holds this piece: the set's own, or the earlier set's when it did not change since"""
    return '/Game/Bracknell_v3/Houses/Houses_%s_20261225' % q['same'] if q.get('same') else t.DEST
def shells():
    """houses and ground of the whole set, always there"""
    in_new(); t = town(); J = t.read_json(); there = names(); n = 0; miss = []
    L = [(k, home(t, q) + '/Meshes/' + k, q, 'Homes', True) for k, q in sorted(J['tiles'].items()) if q['file']] + [(k, home(t, q) + '/Ground/' + k, q, 'Ground/' + q['kind'].capitalize(), q.get('kind') != 'paint') for k, q in sorted(J.get('ground', {}).items())]
    E = [q for q in L if inside(q[2])]; S['of'] = len(E); say('homes and ground: %d meshes, %d of them on our squares' % (len(L), len(E)))
    for i, (k, p, q, f, sh) in enumerate(E):
        S['done'] = i
        if px() + '_' + k in there: continue
        m = unreal.load_asset(p)
        if m is None: miss.append(k); continue
        a = stand(m, px() + '_' + k, 'Town v4/' + f, q['x_ue_cm'], q['y_ue_cm'], q['z_ue_cm'], sh); n += 1
        if q.get('kind') == 'walk': unseen(a)
        if n % 25 == 0: yield
    say('homes and ground: %d placed, %d missing %s' % (n, len(miss), miss[:5]))
def inside(q): return RECT[0] <= q['x_ue_cm'] < RECT[2] and RECT[1] < q['y_ue_cm'] <= RECT[3]          # (a tile's point is its south-west corner)


COLS = ('x_ue_cm', 'y_ue_cm', 'z_ue_cm', 'yaw_deg', 'scale_x', 'scale_y', 'scale_z')
# how far away each kind of part is still drawn, whether it takes part in the bounced light, whether it throws a shadow: first match wins (cm)
RULES = (('SM_Lawn', 2600, 3600, False, False), ('SM_Forest_W', 6000, 9000, False, True), ('SM_Forest', 9000, 14000, False, True), ('SM_Garden_Shrub', 16000, 22000, False, True), ('SM_Garden_Hedge', 45000, 60000, True, True), ('SM_Garden_Conifer', 60000, 80000, True, True),
         ('SM_House_AirBrick', 5000, 8000, False, False), ('SM_House_Alarm', 14000, 18000, False, False), ('SM_House_Flue', 9000, 12000, False, True), ('SM_House_MeterBox', 9000, 12000, False, False), ('SM_House_Dish', 22000, 28000, False, True), ('SM_House_Aerial', 26000, 34000, False, True), ('SM_House_SoilPipe', 26000, 34000, False, True), ('SM_House_Downpipe', 32000, 42000, False, True),
         ('SM_Garden_FencePost', 20000, 26000, False, True), ('SM_Garden_Bin', 16000, 22000, False, True), ('mi_', 6000, 9000, True, True), ('ci_', 6000, 9000, True, True), ('bu_', 6000, 9000, True, True), ('li_', 8000, 12000, True, True), ('sf_', 9000, 14000, True, True))
FAR_ALL = (90000, 120000)          # everything else on the volumes: windows, doors, fences, cars, lamp posts
def read_rows(E, N, buses=False):
    """every window, door, plant, car and post of one square of 1 km, sorted by tile of 250 m: {(E, N): {part: [numbers]}}"""
    t = town(); F = os.path.join(t.SRC, 'placements'); out = {}; x0, y1 = (E - 488000) * 100.0, (168000 - N) * 100.0; files = []
    for fn in sorted(os.listdir(F)):
        k = re.match(r'kit_E(\d+)_N(\d+)\.csv$', fn); p = re.match(r'plots_E(\d+)_N(\d+)\.csv$', fn)
        if k and not (E - 250 <= int(k.group(1)) < E + 1250 and N - 250 <= int(k.group(2)) < N + 1250): continue
        if p and not (abs(int(p.group(1)) - E) <= 1000 and abs(int(p.group(2)) - N) <= 1000): continue
        if k or p or fn.startswith('plots_') or re.match(r'kit_[a-z]+_inside\.csv$', fn): files.append(fn)
    for fn in files:
        with open(os.path.join(F, fn), newline='', encoding='utf-8') as f:
            R = csv.reader(f); h = next(R); ix = [h.index(c) for c in COLS]; ip = h.index('part'); ipi = h.index('pitch_deg') if 'pitch_deg' in h else -1; iro = h.index('roll_deg') if 'roll_deg' in h else -1
            own = re.match(r'kit_E(\d+)_N(\d+)\.csv$', fn); own = (int(own.group(1)), int(own.group(2))) if own else None          # a house's windows and doors go with its own tile, also those just over the edge
            if own and not (E <= own[0] < E + 1000 and N <= own[1] < N + 1000): continue
            for r in R:
                x = float(r[ix[0]]); y = float(r[ix[1]])
                if r[ip].startswith('SM_Bus_') and not buses: continue          # the standing buses have a volume of their own, so that they can be hidden when buses drive
                if own: k = own
                elif not (x0 <= x < x0 + 100000.0 and y1 - 100000.0 < y <= y1): continue
                else: k = (E + int((x - x0) // 25000.0) * 250, N + int((y1 - y) // 25000.0) * 250)
                q = (x, y, float(r[ix[2]]), float(r[ix[3]]), float(r[ix[4]]), float(r[ix[5]]), float(r[ix[6]]), float(r[ipi] or 0) if ipi >= 0 else 0.0, float(r[iro] or 0) if iro >= 0 else 0.0)
                if not all(math.isfinite(v) for v in q): S['no number'] = S.get('no number', 0) + 1; continue          # one roof plant without a height hid every window and door of its tile (26 Dec, 04:36, seen in Crowthorne's High Street)
                out.setdefault(k, {}).setdefault(r[ip], []).append(q)
    return out
def reach(d, part):
    """how far off this kind of part is still drawn, and what it does in the light"""
    q = next((r for r in RULES if part.startswith(r[0])), None); s, e, g, sh = q[1:] if q else (*FAR_ALL, True, True)
    if part.startswith('SM_Tree_'): return
    for k, v in (('instance_start_cull_distance', s), ('instance_end_cull_distance', e), ('affect_dynamic_indirect_lighting', g), ('affect_distance_field_lighting', g), ('cast_shadow', sh)):
        try: d.set_editor_property(k, v)
        except Exception as x:
            if k not in S.setdefault('nope', set()): S['nope'].add(k); say('   the parts have no setting %s: %s' % (k, str(x)[:90]))
def volume(label, fold, P, box, spatial=True):
    """one PCG volume with its own graph (a Create Points and a Static Mesh Spawner per part, as in the trees of v3): P = {part: rows}"""
    t = town(); g = HOME + '/Kit'; folder(g); name = 'G_' + re.sub(r'[^A-Za-z0-9_]', '_', label) + ('_' + S['tag'] + S.get('again', '') if label in anew() else ''); graph = unreal.load_asset(g + '/' + name) if EAL.does_asset_exist(g + '/' + name) else None
    if graph is None:
        graph = AT.create_asset(name, g, unreal.PCGGraph, unreal.PCGGraphFactory()); outn = graph.get_editor_property('output_node')
        for part in sorted(P):          # all the meshes first: a graph that stops half way would be taken for a finished one the next time (25 Dec, 16:06)
            if unreal.load_asset(t.mesh_of(part)) is None: EAL.delete_asset(g + '/' + name); raise RuntimeError('not imported: ' + t.mesh_of(part))
        for part in sorted(P):
            Q = []
            for i, r in enumerate(P[part]):
                p = unreal.PCGPoint(); p.set_editor_property('transform', unreal.Transform(location=unreal.Vector(r[0], r[1], r[2]), rotation=unreal.Rotator(roll=r[8], pitch=r[7], yaw=r[3]), scale=unreal.Vector(r[4], r[5], r[6]))); p.set_editor_property('density', 1.0); p.set_editor_property('seed', i + 1)
                p.set_editor_property('bounds_min', unreal.Vector(-100.0, -100.0, 0.0)); p.set_editor_property('bounds_max', unreal.Vector(100.0, 100.0, 200.0)); Q.append(p)
            r1 = graph.add_node_of_type(unreal.PCGCreatePointsSettings); ncp, scp = (r1[0], r1[1]) if isinstance(r1, tuple) else (r1, r1.get_settings())
            scp.set_editor_property('points_to_create', Q); scp.set_editor_property('coordinate_space', unreal.PCGCoordinateSpace.WORLD); scp.set_editor_property('cull_points_outside_volume', False)
            r2 = graph.add_node_of_type(unreal.PCGStaticMeshSpawnerSettings); nsp, ssp = (r2[0], r2[1]) if isinstance(r2, tuple) else (r2, r2.get_settings()); ssp.set_editor_property('mesh_selector_type', unreal.PCGMeshSelectorWeighted.static_class())
            sel = ssp.get_editor_property('mesh_selector_parameters'); e = unreal.PCGMeshSelectorWeightedEntry(); d = e.get_editor_property('descriptor'); m = unreal.load_asset(t.mesh_of(part))
            if m is None: raise RuntimeError('not imported: ' + t.mesh_of(part))
            d.set_editor_property('static_mesh', m); reach(d, part); e.set_editor_property('descriptor', d); e.set_editor_property('weight', 1); sel.set_editor_property('mesh_entries', [e]); graph.add_edge(ncp, 'Out', nsp, 'In'); graph.add_edge(nsp, 'Out', outn, 'Out')
        EAL.save_asset(g + '/' + name, only_if_is_dirty=False)
    (x0, y0, x1, y1, z) = box; vol = eas().spawn_actor_from_class(unreal.PCGVolume, unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, z)); vol.set_actor_label(label); vol.set_folder_path(fold); setp(vol, 'is_spatially_loaded', spatial)
    o, ext = vol.get_actor_bounds(False); s = vol.get_actor_scale3d(); vol.set_actor_scale3d(unreal.Vector(s.x * (x1 - x0) / 2 / max(ext.x, 1e-3), s.y * (y1 - y0) / 2 / max(ext.y, 1e-3), s.z * 6000.0 / max(ext.z, 1e-3)))
    c = vol.get_component_by_class(unreal.PCGComponent); c.set_graph(graph); setp(c, 'generation_trigger', unreal.PCGComponentGenerationTrigger.GENERATE_ON_DEMAND); c.generate(True); return vol
def anew():
    """the volumes this set makes anew: their graphs carry the set's name, the old graphs stay as files (deleting one took 20 s with the whole town loaded, 25 Dec, 17:32)"""
    if S.get('anew_of') == S['tag']: return S['anew']
    J = town().read_json(); W = {px() + ' kit ' + k for k in J.get('changed_tiles', ())} | {px() + ' trees ' + k for k in J.get('trees_changed', ())} if J.get('newer_than') else set()
    if W and any(k.startswith('SM_Bus_') and k not in J.get('kit_from', {}) for k in J['kit']): W.add(px() + ' standing buses')
    S['anew_of'] = S['tag']; S['anew'] = W; return W
def drop():
    """takes the volumes that are made anew out of the map (loads just those)"""
    in_new(); W = anew(); D = {str(d.label): d.guid for d in descs()}; g = [D[l] for l in W if l in D]; WPL.load_actors(g) if g else None; yield
    n = 0
    for l, a in labels().items():
        if l in W: eas().destroy_actor(a); n += 1; yield
    say('taken out, to be made anew: %d of %d volumes' % (n, len(W)))
def counted(vol): return sum(c.get_instance_count() for c in vol.get_components_by_class(unreal.InstancedStaticMeshComponent))
def settle(vols, need, secs=240):
    """waits until the volumes show as many things as their files hold"""
    t = time.time()
    while time.time() - t < secs:
        n = [counted(v) for v in vols]
        if n == need: return True
        yield
    say('   NOT ALL THERE after %d s: %s' % (secs, [(v.get_actor_label(), a, b) for v, a, b in zip(vols, n, need) if a != b][:4])); return False
def kit(squares=None):
    """windows, doors, fences, plants, cars, lamp posts: one volume for each 250 m, coming and going as you walk"""
    in_new(); there = names(); tot = 0; L = squares or SQUARES; S['of'] = len(L)
    for i, (E, N) in enumerate(L):
        S['done'] = i; want = [(E + 250 * a, N + 250 * b) for a in range(4) for b in range(4)]
        if all(px() + ' kit E%d_N%d' % k in there for k in want): continue
        R = read_rows(E, N); V, NEED = [], []; yield
        for k in want:
            P = R.get(k); lab = px() + ' kit E%d_N%d' % k
            if not P or lab in there: continue
            x, y = (k[0] - 488000) * 100.0, (168000 - k[1]) * 100.0; z = sorted(r[2] for r in next(iter(P.values())))[0]; need = sum(len(v) for v in P.values()); V.append(volume(lab, 'Town v4/Kit and plants', P, (x, y - 25000.0, x + 25000.0, y, z))); NEED.append(need); tot += need; yield
        for _ in settle(V, NEED): yield          # the 16 volumes of a square make their things at the same time
        say('   square E%d N%d: %d things so far' % (E, N, tot)); yield
        save_some()
        yield
    say('kit: %d things placed' % tot)
def buses():
    """the buses that stand at stops and stands: one volume for all, to be hidden when the driving ones are switched on"""
    in_new(); lab = px() + ' standing buses'
    if lab in names(): say('standing buses: there already'); return
    P = {}
    for E, N in SQUARES:
        for k, R in read_rows(E, N, buses=True).items():
            for part, L in R.items():
                if part.startswith('SM_Bus_'): P.setdefault(part, []).extend(L)
        yield
    if not P: say('standing buses: none in this set'); return
    v = volume(lab, 'Town v4/Buses', P, (RECT[0], RECT[1], RECT[2], RECT[3], 8000.0), spatial=False); yield
    for _ in settle([v], [sum(len(q) for q in P.values())]): yield
    say('standing buses: %d pieces, %d kinds' % (sum(len(q) for q in P.values()), len(P)))
def trees():
    """the new trees, one volume for each km, so that they show from further away"""
    in_new(); t = town(); there = names(); R = {}; n = 0; p = os.path.join(HERE_, 'trees_out.json'); OUT_ = {(round(a), round(b)) for a, b in json.load(open(p))} if os.path.exists(p) else set()          # trees that stand where none can stand (one on the station's platform, four on the ballast: 26 Dec)
    with open(os.path.join(t.SRC, 'placements', 'trees.csv'), newline='', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            x, y = float(r['x_ue_cm']), float(r['y_ue_cm'])
            if (round(x), round(y)) in OUT_: continue
            k = (488000 + int(x // 100000.0) * 1000, 168000 + int(-y // 100000.0) * 1000)
            if k in SQUARES and (k[1] >= 170000) == (px() == 'T4n'):          # each half brings the trees of its own side of the line
                R.setdefault(k, {}).setdefault(r['part'], []).append((x, y, float(r['z_ue_cm']), float(r['yaw_deg']), float(r['scale_x']), float(r['scale_y']), float(r['scale_z']), 0.0, 0.0))
    yield
    S['of'] = len(R)
    for i, (k, P) in enumerate(sorted(R.items())):
        S['done'] = i; lab = px() + ' trees E%d_N%d' % k
        if lab in there: continue
        x, y = (k[0] - 488000) * 100.0, (168000 - k[1]) * 100.0; need = sum(len(v) for v in P.values()); v = volume(lab, 'Town v4/Trees', P, (x, y - 100000.0, x + 100000.0, y, 8000.0), spatial=False); yield          # always there: a town without its trees in the distance looks bald
        for _ in settle([v], [need]): yield
        n += need
    say('trees: %d' % n); save_some()
def lamps():
    """the lamps indoors and in the subways"""
    in_new(); t = town(); J_ = t.read_json(); J = dict(J_['tiles']); there = names(); n = 0
    J.update({'~' + f: dict(lights=f) for f in J_.get('lights_more', [])})          # the lamps of the places one can walk into: a file each
    for k, q in sorted(J.items()):
        if not q.get('lights') or not (k[0] == '~' or inside(q)): continue
        with open(os.path.join(t.SRC, q['lights']), newline='', encoding='utf-8') as f:
            for r in csv.DictReader(f):
                l = 'T4_Lamp_' + r['name']
                if l in there: continue
                a = eas().spawn_actor_from_class(unreal.PointLight, unreal.Vector(float(r['x_ue_cm']), float(r['y_ue_cm']), float(r['z_ue_cm']))); a.set_actor_label(l); a.set_folder_path('Town v4/Lamps'); setp(a, 'is_spatially_loaded', True); c = a.get_component_by_class(unreal.PointLightComponent)
                c.set_mobility(unreal.ComponentMobility.MOVABLE); setp(c, 'intensity_units', unreal.LightUnits.LUMENS); c.set_intensity(float(r['lumens']) * t.LAMPS); setp(c, 'use_temperature', True); setp(c, 'temperature', float(r['kelvin'])); setp(c, 'attenuation_radius', float(r['radius_cm'])); setp(c, 'source_radius', float(r['source_cm'])); setp(c, 'cast_shadows', '_key_' in r['name']); n += 1
                if n % 40 == 0: yield
    say('lamps: %d' % n); yield
def places():
    """The Lexicon, Princess Square, the station, Tesco, Point Royal, South Hill Park"""
    in_new(); town(); import places_r10 as p
    p.use(S['tag']); there = names(); n = 0
    for k, q in sorted(p.S['J'].items()):
        for part, f in sorted(q['files'].items()):
            for a in EAL.list_assets(('/Game/Bracknell_v3/Landmarks/Places_%s_20261225' % q['same'] if q.get('same') else p.S['dest']) + '/Meshes/' + os.path.splitext(f)[0], recursive=False):
                m = unreal.load_asset(str(a)); lab = 'T4_Place_%s_%s' % (k, m.get_name()) if m else ''
                if not isinstance(m, unreal.StaticMesh) or lab in there: continue
                stand(m, lab, 'Town v4/Places/' + k, q['x_ue_cm'], q['y_ue_cm'], q['z_ue_cm'] + (0.0 if k == 'tesco' else p.LIFT.get(part, 2.0)), shadow=part != 'glass'); n += 1; yield
    say('places: %d meshes' % n)
def solid():
    """walls you cannot walk through: homes, landmarks and rooms take their own faces for collisions (doors, plants and furniture have none, so nobody gets stuck)"""
    in_new(); n = 0; seen = set()
    for a in list(eas().get_all_level_actors()):
        l = a.get_actor_label(); f = str(a.get_folder_path())
        if not (f.startswith('Town v4/Homes') or f.startswith('Town v4/Places')) or not hasattr(a, 'static_mesh_component'): continue
        m = a.static_mesh_component.get_editor_property('static_mesh'); p = unreal.SystemLibrary.get_path_name(m).split('.')[0]
        if p in seen or not p.startswith('/Game/Bracknell_v3/') or 'leaves' in p.lower(): continue
        seen.add(p); b = m.get_editor_property('body_setup')
        if b is None or b.get_editor_property('collision_trace_flag') == unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE: continue
        m.modify(); b.modify(); b.set_editor_property('collision_trace_flag', unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE); EAL.save_asset(p, only_if_is_dirty=False); n += 1
        if n % 10 == 0: yield
    say('solid walls: %d meshes' % n)
SOFT = ('Town v4/Ground/Forest', 'Town v4/Ground/Streets', 'Town v4/Ground/Verges', 'Town v4/Ground/Gardens', 'Town v4/Ground/Paint')
def walkable():
    """one stands and drives on the unseen light meshes (SM_Walk_...); the streets, verges, gardens and paint above them are only to be looked at: 26 million triangles less for collisions, and no more holes in the woods (25 Dec, 21:30).  Subways, bridges, the track and the landmarks stay solid"""
    in_new(); A = [a for a in eas().get_all_level_actors() if isinstance(a, unreal.StaticMeshActor)]; W = {re.search(r'E\d+_N\d+', a.get_actor_label()).group(0) for a in A if str(a.get_folder_path()) == 'Town v4/Ground/Walk'}; n = k = left = 0
    for i, a in enumerate(A):
        if str(a.get_folder_path()) not in SOFT: continue
        q = re.search(r'E\d+_N\d+', a.get_actor_label()); c = a.static_mesh_component
        if not q or q.group(0) not in W: left += 1; continue
        if str(c.get_collision_profile_name()) != 'NoCollision': a.modify(); c.modify(); c.set_collision_profile_name('NoCollision'); n += 1
        k += 1
        if n % 40 == 39: yield
    say('walking: %d unseen meshes, %d ground pieces only to look at (%d changed now), %d still solid because their tile has none' % (len(W), k, n, left))
def start():
    """where you stand when you press Play: Pyegrove Chase; and how far round you the town is loaded"""
    in_new(); there = names()
    if 'T4 Start (Pyegrove Chase)' not in there:
        a = eas().spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(37360.0, 104760.0, 8375.0 + 175.0)); a.set_actor_label('T4 Start (Pyegrove Chase)'); a.set_folder_path('Town v4'); a.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=-8.0), False); setp(a, 'is_spatially_loaded', False)
    P = [p for p in ('%s.%s:PersistentLevel.WorldSettings.WorldPartition_0.WorldPartitionRuntimeHashSet_0.RuntimePartitionLHGrid_0' % (NEW, NEW.split('/')[-1]),)]; g = unreal.find_object(None, P[0])
    if g:
        try: a = (g.get_editor_property('CellSize'), g.get_editor_property('LoadingRange')); g.modify(); g.set_editor_property('LoadingRange', LOADING); say('loaded round you: %s before, now %s' % (a, g.get_editor_property('LoadingRange')))
        except Exception as e: say('loading range not changed: %s' % str(e)[:160])
    else: say('loading range: the grid was not found')
    yield
LOADING = 60000
LOOK = dict(sky=2.4, sky_colour=(212, 233, 255), ground=(0.24, 0.23, 0.21), bias=0.35, saturation=0.84)          # his: sky 1.0 white, ground black, exposure -0.75; written into the log when it is changed
def light(look=None):
    """daylight as in the levels the owner walked in: more light from the sky and back from the ground, a brighter exposure.  Only in this copy; what stood before is written down in the log"""
    in_new(); q = dict(LOOK, **(look or S.get('look') or {})); A = {a.get_actor_label(): a for a in eas().get_all_level_actors() if str(a.get_folder_path()) == 'Lighting'}; c = A['Sky light'].get_component_by_class(unreal.SkyLightComponent); v = A['Post process (unbound)']; s = v.get_editor_property('settings')
    say('light before: sky %.2f %s, ground black %s %s, exposure %.2f' % (c.get_editor_property('intensity'), c.get_editor_property('light_color').to_tuple(), c.get_editor_property('lower_hemisphere_is_black'), c.get_editor_property('lower_hemisphere_color').to_tuple(), s.get_editor_property('auto_exposure_bias')))
    A['Sky light'].modify(); c.modify(); c.set_intensity(q['sky']); setp(c, 'light_color', unreal.Color(r=q['sky_colour'][0], g=q['sky_colour'][1], b=q['sky_colour'][2], a=255)); setp(c, 'lower_hemisphere_is_black', True); setp(c, 'lower_hemisphere_color', unreal.LinearColor(*q['ground'], 1.0)); v.modify(); sat = q['saturation']
    for f, w in {'auto_exposure_method': unreal.AutoExposureMethod.AEM_MANUAL, 'auto_exposure_apply_physical_camera_exposure': False, 'auto_exposure_bias': q['bias'], 'color_saturation': unreal.Vector4(sat, sat, sat, 1.0), 'film_slope': 0.88, 'film_toe': 0.55, 'film_shoulder': 0.26, 'ambient_occlusion_intensity': 0.8, 'ambient_occlusion_radius': 180.0, 'film_grain_intensity': 0.0, 'scene_fringe_intensity': 0.0}.items():
        s.set_editor_property('override_' + f, True); s.set_editor_property(f, w)
    v.set_editor_property('settings', s); c.recapture_sky(); yield
    say('light now: %s' % q)
def update(tag2=None, tiles=None):
    """a later set takes the place of an earlier one: every home, ground piece and volume whose tile is in the new set gets the new mesh or is made anew"""
    in_new(); t = town(); J = t.read_json(); A = labels(); n = m = 0; want = set(tiles or [k[len('SM_Houses_'):] for k in J['tiles'] if k.startswith('SM_Houses_')])
    for sub, D in (('Meshes', J['tiles']), ('Ground', J.get('ground', {}))):
        for k, q in sorted(D.items()):
            if not q['file'] or q.get('same') or not inside(q): continue
            sm = unreal.load_asset(t.DEST + '/%s/%s' % (sub, k)); a = A.get(px() + '_' + k)
            if sm is None: say('   not imported: ' + k); continue
            if a is None:
                a = stand(sm, px() + '_' + k, 'Town v4/' + ('Homes' if sub == 'Meshes' else 'Ground/' + q['kind'].capitalize()), q['x_ue_cm'], q['y_ue_cm'], q['z_ue_cm'], q.get('kind') != 'paint'); n += 1
                if q.get('kind') == 'walk': unseen(a)
            elif a.static_mesh_component.get_editor_property('static_mesh') != sm: a.modify(); a.static_mesh_component.modify(); a.static_mesh_component.set_static_mesh(sm); m += 1
            if (n + m) % 25 == 0: yield
    say('update: %d meshes changed, %d new' % (m, n)); gone = 0; W = [(px() + ' kit ' + k, HOME + '/Kit/G_%s_kit_%s' % (px(), k)) for k in J.get('changed_tiles', want)] + [(px() + ' trees ' + k, HOME + '/Kit/G_%s_trees_%s' % (px(), k)) for k in J.get('trees_changed', ())]
    for k in J.get('gone', ()):          # pieces the earlier set had and the new one has not
        if px() + '_' + k in A: eas().destroy_actor(A[px() + '_' + k]); gone += 1
    for k, q in J.get('places', {}).items():          # a landmark that was built anew: the old one out, places() puts the new one there
        if not q.get('same'):
            for l, a in A.items():
                if l.startswith('T4_Place_%s_' % k): eas().destroy_actor(a); gone += 1
    if J.get('newer_than') and px() == 'T4' and any(q.get('lights') for q in J['tiles'].values()):          # (the north only has Meadow Vale's own few: it must not take the south's away)
        for l, a in A.items():
            if l.startswith('T4_Lamp_'): eas().destroy_actor(a); gone += 1
    if any(k.startswith('SM_Bus_') and k not in J.get('kit_from', {}) for k in J['kit']): W.append((px() + ' standing buses', HOME + '/Kit/G_%s_standing_buses' % px()))          # buses made anew
    for lab, g in W:
        a = A.get(lab)
        if a: eas().destroy_actor(a); gone += 1
        yield
    say('update: %d older things taken out of this map; now places, trees, kit, lamps make them anew (volumes: %d)' % (gone, len(W)))
def save_some():
    d = dirty(); bad = [n for n in d if not ours(n)]
    if bad: raise RuntimeError('something outside the new map has changed, nothing is saved: %s' % bad[:8])
    if d and not LS.save_dirty_packages(True, True): raise RuntimeError('saving failed')
    for _ in range(12):          # with more than some hundred files at once a part stayed unsaved (25 Dec, 23:12: 496 of 729)
        r = dirty()
        if not r: break
        LS.save_dirty_packages(True, True)
    r = dirty()
    if r: say('   STILL UNSAVED: %d %s' % (len(r), r[:3]))
    return len(d)
def save():
    in_new(); n = save_some(); yield
    say('saved: %d files; still unsaved: %d' % (n, len(dirty())))


def old_bridges():
    """the owner's own footbridges where one of the new ones stands now (same way on the map, or in the same place): hidden and out of the game, kept in the folder of held things"""
    in_new(); B = json.load(open(os.path.join(HERE, 'my_bridges.json'))); W = {b['way'] for b in B}; n = 0; left = set()
    def near(x, y):
        for b in B:
            ax, ay, dx, dy = b['a'][0], b['a'][1], b['b'][0] - b['a'][0], b['b'][1] - b['a'][1]; k = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / max(dx * dx + dy * dy, 1.0)))
            if math.hypot(x - ax - dx * k, y - ay - dy * k) < 60.0 * b['width'] + 150.0: return True
        return False
    for a in list(eas().get_all_level_actors()):
        l = a.get_actor_label(); f = str(a.get_folder_path())
        if not l.startswith('BRK_FOOTBRIDGE_') or f.startswith('Held for owner'): continue
        o = a.get_actor_bounds(False)[0]; q = re.search(r'_(\d{6,})', l); way = q.group(1) if q else ''
        if not (RECT[0] < o.x < RECT[2] and RECT[1] < o.y < RECT[3]): continue
        if way not in W and not near(o.x, o.y): left.add(way or l); continue
        a.modify(); a.set_folder_path(HELD + '/Footbridges'); a.set_actor_hidden_in_game(True); setp(a, 'is_editor_only_actor', True)
        for c in a.get_components_by_class(unreal.PrimitiveComponent): c.modify(); c.set_visibility(False, True); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        n += 1
        if n % 10 == 0: yield
    say('his footbridges where a new one stands: %d pieces held; his in our squares that stay: %s' % (n, sorted(left)))


STEPS = dict(load_some=load_some, old_bridges=old_bridges, far=far, load_north=load_north, drop=drop, buses=buses, copy=copy, load_ours=load_ours, hold=hold, landscape=landscape, shells=shells, places=places, trees=trees, kit=kit, lamps=lamps, start=start, light=light, update=update, solid=solid, walkable=walkable, save=save)
ORDER = ('copy', 'load_ours', 'hold', 'landscape', 'save', 'shells', 'save', 'places', 'save', 'trees', 'kit', 'buses', 'lamps', 'start', 'light', 'solid', 'save')
def _tick(dt):
    if S['busy']: return
    S['busy'] = True
    try:
        t = time.time()
        while time.time() - t < .12:
            if S['gen'] is None:
                if not S['todo']: say('ALL DONE in %.0f s' % (time.time() - S['t0'])); stop(); return
                S['step'] = S['todo'].pop(0); S['done'] = S['of'] = 0; say('-- ' + S['step']); S['gen'] = STEPS[S['step']]()
            try: next(S['gen'])
            except StopIteration: S['gen'] = None
    except Exception: S['err'] = traceback.format_exc(); say('STOPPED in %s: %s' % (S['step'], S['err'][-900:])); stop()
    finally: S['busy'] = False
def go(tag, only=None):
    if S['handle'] is not None: print('it is running already'); return
    S.update(todo=list(only or ORDER), gen=None, tag=tag, t0=time.time(), err='', said=[]); S['handle'] = unreal.register_slate_post_tick_callback(_tick); print('started', S['todo'])
def stop():
    if S['handle'] is not None: unreal.unregister_slate_post_tick_callback(S['handle']); S['handle'] = None
def state(): print('running' if S['handle'] is not None else 'not running', '| step', S['step'], S['done'], 'of', S['of'], '| still to do', S['todo']); print('\n'.join(S['said'][-12:])); print(S['err'][-1500:])
