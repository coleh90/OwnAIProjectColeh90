"""Lamps inside the shops of The Lexicon for map v4.2: soft lights without shadows under the ceilings, seen from 80 m; sky_r1 turns them up after dark.     Claude, 26 December 2026
In an open editor with v4.2 (no game running):  import shop_lamps_r1 as s; s.run()     s.state()     (saves nothing: bracknell_map_r2.save_some())"""
import json, os, unreal
HERE = os.path.dirname(os.path.abspath(__file__)); LAB = 'T4_Shop_'; FOLD = 'Town v4/Shops after dark'; DAY = 32.0
def run(f='shop_lamps_lexicon.json', name='lexicon'):
    e = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); there = {a.get_actor_label() for a in e.get_all_level_actors()} | {str(d.label) for d in (lambda r: r[1] if isinstance(r, tuple) else r)(unreal.WorldPartitionBlueprintLibrary.get_actor_descs())}; n = 0
    for i, (x, y, z, k, kelvin) in enumerate(json.load(open(os.path.join(HERE, f)))):
        l = '%s%s_%03d%s' % (LAB, name, i, 'u' if k < .9 else '')
        if l in there: continue
        a = e.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z), unreal.Rotator()); a.set_actor_label(l); a.set_folder_path(FOLD); c = a.point_light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE)
        for p, v in (('intensity_units', unreal.LightUnits.CANDELAS), ('attenuation_radius', 850.0), ('cast_shadows', False), ('use_temperature', True), ('temperature', float(kelvin)), ('source_radius', 30.0), ('soft_source_radius', 60.0), ('specular_scale', .35), ('max_draw_distance', 8000.0), ('max_distance_fade_range', 2000.0), ('volumetric_scattering_intensity', 0.0)):
            try: c.set_editor_property(p, v)
            except Exception as x_: print('   ', p, str(x_)[:90])
        c.set_intensity(DAY * k); n += 1
    print('shop lamps: %d new' % n)
def state(): L = [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label().startswith(LAB)]; print(len(L), 'shop lamps', sorted({round(a.point_light_component.get_editor_property('intensity'), 1) for a in L}))
def lower(cm=75.0):
    """further below the ceiling: more light on shelves and floor, no white spot over the lamp"""
    n = 0
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if a.get_actor_label().startswith(LAB) and not a.actor_has_tag('low'): v = a.get_actor_location(); a.modify(); a.set_actor_location(unreal.Vector(v.x, v.y, v.z - cm), False, True); a.tags = list(a.tags) + ['low']; n += 1
    print('lower by %d cm: %d' % (cm, n))
def look(mend=False):
    """a lamp must hang in a room: something above it within 3 m, at least 1.3 m of air below it, no wall nearer than 0.8 m; others are taken out again (they are this script's own)"""
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); e = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); T = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1; N = unreal.DrawDebugTrace.NONE; bad = []; moved = 0; import math
    def far(v, d, l):
        h = unreal.SystemLibrary.line_trace_single(w, v, unreal.Vector(v.x + d[0] * l, v.y + d[1] * l, v.z + d[2] * l), T, True, [], N, True); return h.to_tuple()[3] if h else None
    for a in [q for q in e.get_all_level_actors() if q.get_actor_label().startswith(LAB)]:
        v = a.get_actor_location(); up, down = far(v, (0, 0, 1), 300.0), far(v, (0, 0, -1), 600.0); side = [far(v, (math.cos(i * math.pi / 4), math.sin(i * math.pi / 4), 0), 80.0) for i in range(8)]
        if up is None or down is None: bad.append((a.get_actor_label(), 'up %s down %s' % (up, down))); mend and e.destroy_actor(a); continue
        if down < 130.0 or any(side):
            if mend:
                x = -sum(math.cos(i * math.pi / 4) * (80.0 - q) for i, q in enumerate(side) if q is not None); y = -sum(math.sin(i * math.pi / 4) * (80.0 - q) for i, q in enumerate(side) if q is not None); a.modify(); a.set_actor_location(unreal.Vector(v.x + x, v.y + y, v.z + max(0.0, min(130.0 - down, up - 25.0))), False, True)
            moved += 1
    print('lamps not in a room: %d %s; too near a wall or the floor: %d; %s' % (len(bad), bad[:6], moved, 'mended' if mend else 'only looked'))
