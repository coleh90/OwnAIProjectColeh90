"""Pictures out of the running game, exactly as somebody walking there sees it (realistic light, streaming, trees, traffic).     Claude, 26 December 2026, for Project Bracknell.
import shots_play as s; s.go(r'...\\shots.json')      places: [{"name": "x", "spot": "Pyegrove Chase"} or {"name": "x", "at": [x, y, z, yaw, pitch]}], and if wanted "time": 0 to 3 (T), "sky": 0 to 2 (R), "winter": true, "wait": seconds, "size": "1600x900", "keys": ["B"]
-> Saved\\Claude_2026-12-24\\shots\\<name>.png, log shots_play.txt"""
import json, os, time, traceback, unreal
import pie_test as T
OUT = T.OUT + 'shots/'; os.makedirs(OUT, exist_ok=True); K = T.K
def say(*a): open(T.OUT + 'shots_play.txt', 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a) + '\n')
def plan(L, stay):
    import importlib; W = importlib.import_module('walk_r7'); W.unreal = T.U(); LE = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); t = time.time()
    if not T.me()[2]: W.on(); LE.editor_request_begin_play()
    while not T.me()[2]:
        yield
        if time.time() - t > 240: say('NO GAME after 240 s'); return
    yield from T.wait(5.0); w, pc, p = T.me(); say('the game runs after %.0f s; frames a second %.0f' % (time.time() - t, 1 / max(1e-3, sum(K['dts'][-40:]) / max(1, len(K['dts'][-40:]))))); at = {s[0]: s for g in (W.SPOTS, W.MORE, W.CROW, tuple(W.THIRD.values()), tuple(W.SHIFTED.values())) for s in g}
    T.SL.execute_console_command(w, 'DisableAllScreenMessages')
    for q in L:
        try:
            if W.SKY and 'time' in q:
                for _ in range(12):
                    if W.SKY.S['i'] == q['time']: break
                    yield from T.press('T'); yield from T.wait(.6)
            if W.RAIN and 'sky' in q:
                for _ in range(4):
                    if W.RAIN.S.get('i') == q['sky']: break
                    yield from T.press('R'); yield from T.wait(.6)
            if getattr(W, 'WINTER', None) and 'winter' in q and bool(W.WINTER.S['on']) != bool(q['winter']):
                yield from T.press('L'); yield from T.wait(1.0); n = 0.0
                while (W.WINTER.S['todo'] or (getattr(W, 'ARRIVE', None) and W.ARRIVE.busy())) and n < 90.0: n += (yield)
            s = at[q['spot']] if 'spot' in q else (q['name'], *q['at']) if 'at' in q else None; s and W.jump(T.PC(pc), p, s)
            n = 0.0; A_ = getattr(W, 'ARRIVE', None)
            while n < 30.0 and (n < .5 or (A_ and (A_.busy() or not A_.complete(w)))): n += (yield)          # everything near is there
            say('   there after %.1f s' % n)
            if 'py' in q: exec(q['py'], dict(unreal=unreal, w=w, pc=pc, p=p, W=W, say=say))
            for k in q.get('keys', ()): yield from T.wait(1.0); yield from T.press(*k.split('+'))
            n = 0.0
            while q.get('keys') and n < 25.0 and (n < .6 or (A_ and A_.busy())): n += (yield)
            yield from T.wait(float(q.get('wait', 9.0)))
            if 'at' in q or 'spot' in q: pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=s[5], yaw=s[4])) if not q.get('keys') else None
            yield from T.wait(1.0); n0 = len(K['dts']); yield from T.wait(1.5); d = sorted(K['dts'][n0:]); f = OUT + q['name'] + '.png'
            if os.path.exists(f): os.replace(f, f[:-4] + '_before.png')
            a_, b_ = [int(v) for v in q.get('size', '1600x900').split('x')]; t_ = unreal.AutomationLibrary.take_high_res_screenshot(a_, b_, f); n = 0.0          # (the console's own command made no file in the game, 26 Dec, 04:25)
            while (not os.path.exists(f) or (t_ is not None and not t_.is_task_done())) and n < 25.0: n += (yield)
            yield from T.wait(.7); say(q['name'], 'picture', os.path.exists(f), T.around(w, p)['at'], 'eye', T.around(w, p)['eye'], 'on', T.around(w, p)['on'], 'frames a second %.0f' % (1 / max(1e-3, d[len(d) // 2])))
        except Exception: say('FAULT at', q.get('name'), traceback.format_exc()[-600:])
    if stay: W.unreal = unreal; say('DONE (the game goes on, with his own keys)'); return
    LE.editor_request_end_play(); t = time.time()
    while T.world() and time.time() - t < 40: yield
    W.unreal = unreal; (W.on if K.get('was') else W.off)(); say('DONE', 'walking', 'on' if K.get('was') else 'off')          # as it was before: the owner played without the walking script after a test of mine (26 Dec, 17:57 to 18:05)
def go(file, stay=False):
    import walk_r7; K['was'] = walk_r7.S['h'] is not None
    L = json.load(open(file, encoding='utf-8')) if isinstance(file, str) else file; open(T.OUT + 'shots_play.txt', 'w').write(''); K.update(gen=plan(L, stay), on=False, res=dict(places={}), dts=[]); K['in'] = False; K['h'] = unreal.register_slate_post_tick_callback(_t); quick(); print('started', len(L))
def _t(dt):
    if K.get('in'): return          # a picture makes the editor tick once more inside this tick (26 Dec, 04:31: "generator already executing")
    K['in'] = True
    try: T._t(dt)
    finally: K['in'] = False
def quick():
    """the editor goes down to three pictures a second when another window is in front: not while these pictures are taken (this session only, nothing is saved)"""
    try: unreal.load_object(None, '/Script/UnrealEd.Default__EditorPerformanceSettings').set_editor_property('bThrottleCPUWhenNotForeground', False)
    except Exception as e: say('quick:', repr(e)[:120])
