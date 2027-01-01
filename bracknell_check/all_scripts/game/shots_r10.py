"""Pictures of the open level without the viewport, spread over many editor ticks so Nanite can stream its detail in. Works while the editor is behind other windows.
Claude, 25 December 2026. Nothing is saved: each camera is a transient actor and goes again after its picture.
shots([dict(name='a', eye=(x, y, z), target=(x, y, z), fov=60), ...])   Unreal centimetres. rot=unreal.Rotator(roll, pitch, yaw) instead of target.
Extra keys: size=(1920, 1080), ticks=30, exposure=-1.0. DONE.txt in the shots folder lists what was made."""
import unreal, os, time
OUT = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()), 'Claude_2026-12-24', 'shots')
S = dict(q=[], cur=None, n=0, h=None, made=[], warm=0, sky=[])
def _sky(on):
    """on: the sky light takes one picture of the sky and keeps it (cameras made by a script get no light from a live one); off: live again, as the level was saved"""
    out = []
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if isinstance(a, unreal.SkyLight):
            c = a.get_component_by_class(unreal.SkyLightComponent); out.append(c); c.set_editor_property('real_time_capture', not on)
            if on: c.recapture_sky()
    return out
def _start(j):
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); e = unreal.Vector(*j['eye'])
    r = j.get('rot') or unreal.MathLibrary.find_look_at_rotation(e, unreal.Vector(*j['target'])); a = ea.spawn_actor_from_class(unreal.SceneCapture2D, e, r, True); a.set_actor_rotation(r, False); a.set_actor_location(e, False, False)
    c = a.get_component_by_class(unreal.SceneCaptureComponent2D); z = j.get('size', (1920, 1080))
    rt = unreal.RenderingLibrary.create_render_target2d(w, z[0], z[1], unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB, unreal.LinearColor(0, 0, 0, 1), False)
    for k, v in dict(texture_target=rt, capture_source=unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR, capture_every_frame=False, capture_on_movement=False, always_persist_rendering_state=True, fov_angle=j.get('fov', 60.)).items(): c.set_editor_property(k, v)
    q = c.get_editor_property('post_process_settings')                            # a camera made by a script does not pick up everything from the level's volume
    for k, v in dict(color_saturation=unreal.Vector4(0.79, 0.79, 0.79, 1.0), color_contrast=unreal.Vector4(1.0, 1.0, 1.0, 1.0), film_slope=0.88, film_toe=0.55, film_shoulder=0.26, ambient_occlusion_intensity=0.8, ambient_occlusion_radius=180.0).items(): q.set_editor_property('override_' + k, True); q.set_editor_property(k, v)
    if j.get('gi'): q.set_editor_property('override_dynamic_global_illumination_method', True); q.set_editor_property('dynamic_global_illumination_method', getattr(unreal.DynamicGlobalIlluminationMethod, j['gi']))          # light thrown back by what is in the picture
    for k, v in j.get('pp', {}).items(): q.set_editor_property('override_' + k, True); q.set_editor_property(k, v)          # any other picture setting, for trials
    if j.get('refl'): q.set_editor_property('override_reflection_method', True); q.set_editor_property('reflection_method', getattr(unreal.ReflectionMethod, j['refl']))
    c.set_editor_property('post_process_settings', q); c.set_editor_property('post_process_blend_weight', 1.)
    if j.get('exposure') is not None:
        s = c.get_editor_property('post_process_settings'); s.set_editor_property('override_auto_exposure_bias', True); s.set_editor_property('auto_exposure_bias', j['exposure']); c.set_editor_property('post_process_settings', s); c.set_editor_property('post_process_blend_weight', 1.)
    return a, c, rt, j, w
def _tick(dt):
    try:
        if S['warm'] > 0:
            S['warm'] -= 1
            if S['warm'] in (20, 8): _sky(True)
            return
        if S['cur'] is None:
            if not S['q']:
                _sky(False); h, S['h'] = S['h'], None; unreal.unregister_slate_post_tick_callback(h); open(os.path.join(OUT, 'DONE.txt'), 'w').write('\n'.join(S['made'])); unreal.log('shots done ' + ', '.join(S['made'])); return
            S['cur'] = _start(S['q'].pop(0)); S['n'] = 0; return
        a, c, rt, j, w = S['cur']; c.capture_scene(); S['n'] += 1
        if S['n'] >= j.get('ticks', 30):
            unreal.RenderingLibrary.export_render_target(w, rt, OUT, j['name'] + '.png'); unreal.get_editor_subsystem(unreal.EditorActorSubsystem).destroy_actor(a); S['made'].append('%s %s' % (j['name'], time.strftime('%H:%M:%S'))); S['cur'] = None
    except Exception as e:
        unreal.log_warning('shots stopped: %r' % e); h, S['h'] = S['h'], None
        if h: unreal.unregister_slate_post_tick_callback(h)
        if S['cur']: unreal.get_editor_subsystem(unreal.EditorActorSubsystem).destroy_actor(S['cur'][0]); S['cur'] = None
def shots(L):
    os.makedirs(OUT, exist_ok=True); d = os.path.join(OUT, 'DONE.txt')
    if os.path.exists(d): os.remove(d)
    if not S['h']: S['made'] = []
    S['q'] += list(L)
    if not S['h']:
        unreal.SystemLibrary.execute_console_command(None, 'r.Streaming.FullyLoadUsedTextures 1'); S['warm'] = 24; S['h'] = unreal.register_slate_post_tick_callback(_tick)
    print('waiting', len(S['q']))
def stop():
    S['q'] = []
