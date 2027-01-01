"""Quiet sounds for the walk round Bracknell: rain, far traffic by the main roads, wind in the trees, tyres and motor of the car you drive.   N switches them off and on.     Claude, 25 December 2026, for Project Bracknell.
All made from filtered noise (next/sound/make_sounds.py), no recordings.  In the editor, once:  import sound_r1; sound_r1.prepare()     In the game walk_r5 calls tick()."""
import array, glob, os, unreal
HERE = os.path.dirname(os.path.abspath(__file__)); FILES = os.path.join(HERE, 'sound'); DEST = '/Game/Bracknell_v3/Town_v4_0/Sound'; LOUD = .6
NAMES = ('T4_town', 'T4_wind', 'T4_rain', 'T4_rain_in', 'T4_tyres', 'T4_motor')
S = globals().get('S') or dict(on=True, c={}, w=None, v={}, map=None, t=0.0, want={}, pitch={})
def prepare():
    AT = unreal.AssetToolsHelpers.get_asset_tools(); E = unreal.EditorAssetLibrary; n = 0
    for name in NAMES:
        if E.does_asset_exist(DEST + '/' + name): continue
        t = unreal.AssetImportTask()
        for k, v in dict(filename=os.path.join(FILES, name + '.wav'), destination_path=DEST, destination_name=name, automated=True, save=True, replace_existing=False, factory=unreal.SoundFactory()).items(): t.set_editor_property(k, v)
        AT.import_asset_tasks([t]); a = unreal.load_asset(DEST + '/' + name)
        if a is None: print('not imported:', name); continue
        a.set_editor_property('looping', True); E.save_loaded_asset(a, only_if_is_dirty=False); n += 1
    print('sounds: %d new of %d' % (n, len(NAMES)))
def _here(x, y):
    """(main road, trees) from 0 to 1 at this place, from sound_map.bin (25 m squares, blended)"""
    if S['map'] is None: S['map'] = array.array('B', open(os.path.join(FILES, 'sound_map.bin'), 'rb').read())
    u, v = (x / 100.0 + 3000.0) / 25.0 - .5, (3000.0 - y / 100.0) / 25.0 - .5; i, j = int(max(0, min(198, u))), int(max(0, min(278, v))); a, b = max(0.0, min(1.0, u - i)), max(0.0, min(1.0, v - j)); M = S['map']; r = []
    for k in (0, 1):
        q = lambda q_i, q_j: M[(q_j * 200 + q_i) * 2 + k]; r.append(((q(i, j) * (1 - a) + q(i + 1, j) * a) * (1 - b) + (q(i, j + 1) * (1 - a) + q(i + 1, j + 1) * a) * b) / 255.0)
    return r
def forget(): S.update(c={}, w=None, v={}, t=0.0)
def tick(w, p, dt, wet=0.0, under=False, hour=14.0, speed=None, pressed=False):
    """speed: metres a second while he drives, None on foot"""
    if S['w'] != w.get_path_name() or not S['c']:
        S['w'] = w.get_path_name(); S['c'] = {}; S['v'] = {n: 0.0 for n in NAMES}; S['pitch'] = {}
        for n in NAMES:
            a = unreal.load_asset(DEST + '/' + n); c = unreal.GameplayStatics.spawn_sound2d(w, a, .0001, 1.0, 0.0, None, False, False) if a else None
            if c: S['c'][n] = c
        if not S['c']: raise RuntimeError('no sounds in the project: sound_r1.prepare()')
    if pressed: S['on'] = not S['on']; unreal.SystemLibrary.print_string(w, 'sound on' if S['on'] else 'sound off', True, False, unreal.LinearColor(1.0, .95, .75, 1.0), 3.0, 'walksound')
    S['t'] += dt
    if S['t'] < .1: return
    k = min(1.0, S['t'] * 2.2); S['t'] = 0.0; a = p.get_actor_location(); road, trees = _here(a.x, a.y); quiet = .35 if hour >= 23 or hour < 5.2 else .7 if hour >= 21 or hour < 6.5 else 1.0; out = .35 if under or speed is not None else 1.0; v = abs(speed or 0.0)
    S['want'] = {'T4_town': (.05 + .34 * road) * quiet * out, 'T4_wind': .36 * trees ** 1.3 * out, 'T4_rain': 0.0 if under else .55 * wet * (.45 if speed is not None else 1.0), 'T4_rain_in': (.42 if under else .30 if speed is not None else 0.0) * wet, 'T4_tyres': .42 * min(1.0, v / 17.0) ** 1.2 * (1.0 + .5 * wet), 'T4_motor': 0.0 if speed is None else .05 + .10 * min(1.0, v / 6.0)}
    P = {'T4_tyres': .75 + .5 * min(1.0, v / 27.0), 'T4_motor': .55 + 1.5 * min(1.0, v / 24.0)}
    for n, c in S['c'].items():
        q = S['want'][n] * LOUD if S['on'] else 0.0; S['v'][n] += (q - S['v'][n]) * k; c.set_volume_multiplier(max(.0001, S['v'][n]))
        if n in P: c.set_pitch_multiplier(P[n])
