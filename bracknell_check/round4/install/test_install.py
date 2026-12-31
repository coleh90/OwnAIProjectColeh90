"""Tests install_r4.py (job 37).   python3 test_install.py [quick]            needs numpy and scipy for the two steps that use them (PYTHON names a Python that has them)

A make-believe PC is built from what is here: all_scripts/game with the six scripts of round4/pc_now over it, drive_new, sounds, lists, and the folder with the traffic, its net levelled at Twin Bridges as the PC's is (round2/t_merge_net.py).

1  all steps in, one after the other; check; every step a second time: nothing changes
2  the game starts (start_game.py: the real walk_r7.py with a stand-in for Unreal), before, after every step, and at the end: no fault in the walk, no warning that wasn't there before
3  all steps out again in the other order: every file as it was, byte for byte; and no file more
4  80 times in and out at random, in any order that the steps allow, with Windows' line ends in half of the runs: check stays right, and in the end every file is as it was
5  what it must refuse: a script that somebody has changed, a place that is there twice or not at all, a step whose base is missing, a second file of the same name, a name given twice in walk_r7.py (29 December), a file that can't be written (then everything goes back)
6  the older tests once more, on the installed scripts"""
import contextlib, gzip, hashlib, io, json, os, random, re, shutil, subprocess, sys, tempfile, time, zlib
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE); import install_r4 as I
QUICK = 'quick' in sys.argv; PY = os.environ.get('PYTHON', sys.executable); bad = []; T = tempfile.mkdtemp(prefix='r4_'); R = lambda *p: os.path.join(ROOT, *p)
def must(ok, what):
    if not ok: bad.append(what); print('   WRONG: ' + what, flush=True)
    return ok
def pc(to, crlf=False, net=True):
    """the two folders as they will be on the PC"""
    G, C = os.path.join(to, 'unreal_scripts_r16'), os.path.join(to, 'traffic_c1'); os.makedirs(G + '/drive_new'); os.makedirs(G + '/sound'); os.makedirs(C + '/traffic')
    for f in os.listdir(R('all_scripts', 'game')): shutil.copy(R('all_scripts', 'game', f), G)
    for f in ('nav/places_r1.py', 'aboard/ride_r2.py', 'aboard/doors_r1.py', 'aboard/reef_doors.json', 'signals/rail_signals.json'): shutil.copy(R('bench', f), G)
    shutil.copy(R('bench', 'signals', 'rail_signals_fixed.py'), G + '/rail_signals_r1.py'); shutil.copy(R('bench', 'cars', 'drive_fixed.py'), G + '/drive_new/drive_r1.py'); [shutil.copy(R('bench', 'nav', f), G + '/drive_new') for f in ('nav_r1.py', 'satnav.bin')]; shutil.copytree(R('bench', 'sound', 'sound2'), G + '/sound2'); open(G + '/sound/sound_map.bin', 'wb').write(bytes(200 * 280 * 2))
    for f in os.listdir(R('round4', 'pc_now')):
        if f.endswith('.py'): shutil.copy(R('round4', 'pc_now', f), C if f == 'traffic_r1.py' else G)
    P = json.load(open(R('bench', 'satnav', 'places.json'), encoding='utf-8')); json.dump(dict(groups=[['All', list(range(len(P)))]], places=[dict(name=p['name'], at=[(p['east'] - 488000.0) * 100.0, (168000.0 - p['north']) * 100.0, 7765.0, 0.0, 0.0]) for p in P]), open(G + '/places_r1.json', 'w'))
    names = ['', 'Cook Rise', 'Beverly Road', 'Pheonix Rise', 'High Street']; json.dump(dict(nx=20, ny=20, x0=-300000.0, y0=-300000.0, cell=30000.0, names=names, kinds=['', 'r', 'r', 'r', 'r'], stops=[]), open(G + '/streets_r1.json', 'w')); open(G + '/streets_r1.bin', 'wb').write(zlib.compress(b''.join((k % 5).to_bytes(2, 'little') for k in range(400)))); open(G + '/street_list.csv.gz', 'wb').write(gzip.compress(b'name,part\r\nHolyhook Close,Crowthorne\r\nBroad Lane,\r\n', mtime=0))
    shutil.copytree(R('bench', 'traffic', 'unreal_drive'), C + '/unreal_drive'); shutil.copy(NET[0] if net else R('bench', 'traffic', 'now', 'traffic_net.bin'), C + '/traffic/traffic_net.bin')
    for h in ('0430', '0540', '0800', '1127', '1400', '1730', '2020', '2135', '2210', '2345'): shutil.copy(R('bench', 'traffic', 'now', 'traffic_%s.bin' % ('1730' if h == '1730' else '1400')), C + '/traffic/traffic_%s.bin' % h)
    if crlf:
        for d, _, F in os.walk(to):
            for f in F:
                if f.endswith('.py'): p = os.path.join(d, f); b = open(p, 'rb').read().replace(b'\r\n', b'\n').replace(b'\n', b'\r\n'); open(p, 'wb').write(b)
    return G, C
NET = []
def levelled():
    """the net with its heights put right at Twin Bridges, as the step 'evelevel' does on the PC; made once"""
    f = os.path.join(T, 'levelled.bin'); code = "import sys; sys.argv = ['x']; sys.path.insert(0, %r); import t_merge_net as M; M.level(%r, %r, %r)" % (R('round2'), R('bench', 'traffic', 'now', 'traffic_net.bin'), R('bench', 'traffic', 'odd', 'traffic_net_r2.bin'), f); r = subprocess.run([PY, '-c', code], capture_output=True, text=True)
    if r.returncode: raise SystemExit('no levelled net (numpy and scipy? PYTHON=...): ' + r.stderr[-300:])
    return f
def shot(G, C):
    out = {}
    for d0 in (G, C):
        for d, D, F in os.walk(d0):
            D[:] = [x for x in D if x not in (I.KEPT, '__pycache__')]
            for f in F: p = os.path.join(d, f); out[os.path.relpath(p, os.path.dirname(d0))] = hashlib.sha256(open(p, 'rb').read()).hexdigest()
    return out
def cmd(G, C, *a):
    o = io.StringIO()
    with contextlib.redirect_stdout(o): r = I.main([G, C, *map(str, a), '--python', PY])
    return r, o.getvalue()
def start(G, C, secs=20):
    r = subprocess.run([sys.executable, os.path.join(HERE, 'start_game.py'), G, C, str(secs), '--keys', '--json'], capture_output=True, text=True); L = r.stdout.strip().split('\n')[-1]
    try: return json.loads(L)
    except ValueError: return dict(faults=[(r.stdout + r.stderr)[-600:]], log=[], moved=0, there=[], ms=0, traffic=None, text=[], spoken=[])
plain = lambda L: {re.sub(r'\d+', '#', l) for l in L}


# ---------------------------------------------------------------- 1, 2, 3
def all_in():
    print('1. all steps, one after the other', flush=True); G, C = pc(os.path.join(T, 'a')); was = shot(G, C); r, o = cmd(G, C, 'list'); must(r == 0 and all(s['name'] in o for s in I.STEPS.values()), 'list'); r, o = cmd(G, C, 'check'); must(r == 0, 'check on the untouched scripts: ' + o[-400:]); first = start(G, C); log0 = plain(first['log']); must(not first['faults'] and first['moved'] > 900, 'the untouched game does not start here: %s' % first['faults'])
    print('   before: %d parts of the game are there, he was moved in %d of %d pictures, %.2f ms a picture; %d warnings (what the stand-in lacks): %s' % (len(first['there']), first['moved'], 1200, first['ms'], len(log0), '; '.join(sorted(l[:60] for l in log0)))); steps = [n for n in I.ORDER if n != 3]
    for n in steps:
        r, o = cmd(G, C, 'do', n); must(r == 0, 'do %d: %s' % (n, o[-300:])); r2, o2 = cmd(G, C, 'check'); must(r2 == 0, 'check after step %d: %s' % (n, o2[-500:])); s = start(G, C, 20); more = plain(s['log']) - log0; more = {l for l in more if not l.startswith(KNOWN.get(n, '-'))}
        must(not s['faults'] and s['moved'] > 900 and not more, 'the game after step %d: %s %s' % (n, s['faults'], sorted(more))); print('   step %2d in: check all right; the game starts, moved %d, %.2f ms, new warnings: %s; %s' % (n, s['moved'], s['ms'], '; '.join(sorted(l[:90] for l in plain(s['log']) - log0)) or 'none', (s['traffic'] or '').replace('traffic_r1: ', '')), flush=True)
        log0 |= plain(s['log'])
    full = shot(G, C)
    for n in steps: r, o = cmd(G, C, 'do', n); must(r == 0 and 'is in already' in o, 'a second time: step %d' % n)
    must(shot(G, C) == full, 'the second time something changed'); print('   every step a second time: nothing changed: %s' % (shot(G, C) == full)); names = json.load(open(os.path.join(G, 'streets_r1.json')))['names']; must(names == ['', 'Cooke Rise', 'Beverley Road', 'Phoenix Rise', 'High Street'] and b'Hollyhook Close' in gzip.decompress(open(os.path.join(G, 'street_list.csv.gz'), 'rb').read()), 'names in the own lists: %s' % names); print("   the game's own lists: %s" % names[1:4])
    print('   what the scripts ask of each other: %s' % next(l for l in cmd(G, C, 'check')[1].split('\n') if 'scripts are loaded' in l)); return G, C, was, steps
def all_out(G, C, was, steps):
    print('3. all out again, the last one first', flush=True)
    for n in reversed(steps): r, o = cmd(G, C, 'undo', n); must(r == 0, 'undo %d: %s' % (n, o[-300:]))
    now = shot(G, C); d = {k for k in set(was) | set(now) if was.get(k) != now.get(k)}; must(not d, 'not as it was: %s' % sorted(d)[:9]); print('   %d files, all as they were: %s; %s' % (len(was), not d, 'the map has to be put back by hand' if 'unprepare' in cmd(G, C, 'undo', 2)[1] else 'nothing is in any more: check says %d' % cmd(G, C, 'check')[0]))
KNOWN = {2: 'lights_r#: no actor "Live lights"', 7: 'nav_voice', 8: 'bus_voice'}
# ---------------------------------------------------------------- 4
def at_random(runs):
    print('4. in and out at random, %d runs' % runs, flush=True); q = random.Random(4); net = I.read(R('bench', 'traffic', 'odd', 'traffic_net_r2.bin')); keep = I.make_net; I.make_net = lambda g, p: net; n_ = {'do': 0, 'undo': 0, 'refused': 0}          # (the net was made in 1.; here only the order counts)
    for k in range(runs):
        G, C = pc(os.path.join(T, 'r%d' % k), crlf=k % 2 == 1); was = shot(G, C); inn = []
        for _ in range(q.randint(6, 26)):
            n = q.choice([x for x in I.STEPS if x != 3])
            if n in inn or (q.random() < .25 and inn): n = n if n in inn else q.choice(inn); r, o = cmd(G, C, 'undo', n); free = not any(n in I.STEPS[m]['needs'] for m in inn); must((r == 0) == free, 'run %d undo %d: %s' % (k, n, o[-300:])); inn = [x for x in inn if x != n] if r == 0 else inn; n_['undo' if r == 0 else 'refused'] += 1
            else: r, o = cmd(G, C, 'do', n); free = all(m in inn for m in I.STEPS[n]['needs']); must((r == 0) == free, 'run %d do %d: %s' % (k, n, o[-300:])); inn += [n] if r == 0 else []; n_['do' if r == 0 else 'refused'] += 1
        r, o = cmd(G, C, 'check'); must(r == 0 and all('%2d  %s' % (n, 'in' if n in inn else '-') in o for n in I.STEPS), 'run %d check: %s' % (k, o[-400:]))
        if k % 2: must(all(b.count(b'\n') == b.count(b'\r\n') for f in ('walk_r7.py', 'sound_r2.py', 'ride_r2.py') for b in [open(os.path.join(G, f), 'rb').read()]), 'run %d: line ends are mixed' % k)
        if k < 6: s = start(G, C, 6); must(not s['faults'] and s['moved'] > 250, 'run %d: the game does not start: %s' % (k, s['faults']))
        while inn: n = q.choice([x for x in inn if not any(x in I.STEPS[m]['needs'] for m in inn)]); r, o = cmd(G, C, 'undo', n); must(r == 0, 'run %d undo %d at the end: %s' % (k, n, o[-300:])); inn.remove(n)
        must(shot(G, C) == was, 'run %d: not as it was' % k); shutil.rmtree(os.path.join(T, 'r%d' % k))
    I.make_net = keep; print('   %d times in, %d out, %d refused because of the order; in the end every file as it was' % (n_['do'], n_['undo'], n_['refused']))
# ---------------------------------------------------------------- 5
def refuses():
    print('5. what it must refuse', flush=True)
    def case(what, prepare, *a, say='', ok=None):
        G, C = pc(os.path.join(T, 'x'), net=False); prepare(G, C); was = shot(G, C); r, o = cmd(G, C, *a); L = next((l.strip() for l in o.split('\n') if 'STOPPED' in l), o.strip()[-160:]); must(r == 2 and say in L and shot(G, C) == was, '%s: %s' % (what, o[-300:])); print('   %-62s %s' % (what, L.replace('STOPPED, nothing was changed by this step: ', '')[:230]))
        if ok: r, o = cmd(G, C, *a, '--anyway'); must((r == 0) == ok, what + ' --anyway: ' + o[-300:])
        shutil.rmtree(os.path.join(T, 'x'))
    def edit(f, a, b, k=1):
        def go(G, C): p = os.path.join(C if f == 'traffic_r1.py' else G, f); t = open(p, encoding='utf-8').read(); assert a in t, a; open(p, 'w', encoding='utf-8', newline='').write(t.replace(a, b, k))
        return go
    must(I.same_code(open(R('round4', 'pc_now', 'walk_r7.py'), 'rb').read(), open(R('round4', 'pc_now', 'walk_r7.py'), 'rb').read().replace(b'# hold Z', b'# somebody holds Z').replace(b'Walk round Bracknell', b'Walking about'))[0], 'other words in a comment count as another script')
    case('somebody has changed walk_r7.py', edit('walk_r7.py', 'EYE, WALK, RUN, SLIM = 165.0', 'EYE, WALK, RUN, SLIM = 168.0'), 'do', 4, say='not the one that was expected', ok=True); case('somebody has changed traffic_r1.py', edit('traffic_r1.py', 'NEAR = 160', 'NEAR = 200'), 'do', 1, say='not the one that was expected')
    case('the place for the line is there twice', lambda G, C: (edit('walk_r7.py', I.PLACES, I.PLACES + 'try: pass\n' + I.PLACES)(G, C)), 'do', 4, '--anyway', say='2 times'); case('the place is not there', edit('walk_r7.py', 'no list of places', 'no list of all places'), 'do', 6, '--anyway', say='0 times'); case('step 7 without step 6', lambda G, C: None, 'do', 7, say='step 6 has to be in before it')
    case('there is another choose_r1.py already', lambda G, C: open(os.path.join(G, 'choose_r1.py'), 'w').write('x = 1\n'), 'do', 6, say='another choose_r1.py', ok=True); case('a part it stands on is missing', lambda G, C: os.remove(os.path.join(G, 'places_r1.py')), 'do', 6, say='places_r1.py is missing'); case('another net of roads', lambda G, C: open(os.path.join(C, 'traffic', 'traffic_net.bin'), 'wb').write(b'BRKTNET1' + (60).to_bytes(4, 'little') + b'{"arrays": [["start", "I", 101], ["pts", "f", 3]]}'.ljust(60)), 'do', 1, say='100 lanes')
    was = I.STEPS[11]['files']; I.STEPS[11]['files'] = [I.line('walk_r7.py', 'KEYS = {}\n', after='KEYED = {}          # not KEYS: that is the list of the number keys (29 December: the game stood still because of it)\n', was=I.WALK)]; case('a new line gives KEYS a second time (29 December)', lambda G, C: None, 'do', 11, say='a name twice'); I.STEPS[11]['files'] = was
    I.STEPS[11]['files'] = [I.line('walk_r7.py', 'def f(:\n', was=I.WALK)]; case('a new line that Python cannot read', lambda G, C: None, 'do', 11, say='could not read'); I.STEPS[11]['files'] = was
    # the disk or Unreal says no in the middle of a step: everything goes back
    G, C = pc(os.path.join(T, 'y'), net=False); before = shot(G, C); real = I.write; count = [0]
    def broken(p, b):
        if I.KEPT not in p: count[0] += 1
        if I.KEPT not in p and count[0] == 7: raise PermissionError(13, 'the file is open somewhere', p)
        real(p, b)
    I.write = broken; r, o = cmd(G, C, 'do', 6); I.write = real; must(r == 2 and shot(G, C) == before and not I.Game(G, C).is_in(6), 'not everything went back: ' + o[-300:]); print('   %-62s %s' % ('the seventh of nine files cannot be written', next(l.strip() for l in o.split('\n') if 'STOPPED' in l)[50:260]))
    # it is cut off in the middle (power): undo knows what to do
    count[0] = 0
    def cut(p, b):
        if I.KEPT not in p: count[0] += 1
        if I.KEPT not in p and count[0] == 6: raise KeyboardInterrupt
        real(p, b)
    I.write = cut
    try: cmd(G, C, 'do', 6)
    except KeyboardInterrupt: pass
    I.write = real; half = shot(G, C) != before; r, o = cmd(G, C, 'undo', 6); must(half and r == 0 and shot(G, C) == before, 'after a cut: ' + o[-300:]); print('   %-62s %s' % ('cut off after five of nine files, then undo', 'every file as it was: %s' % (shot(G, C) == before)))
    # changed after it was put in
    cmd(G, C, 'do', 4); p = os.path.join(G, 'walk_r7.py'); t = open(p, encoding='utf-8').read(); open(p, 'w', encoding='utf-8', newline='').write(t.replace('EYE, WALK, RUN, SLIM = 165.0', 'EYE, WALK, RUN, SLIM = 170.0')); r, o = cmd(G, C, 'undo', 4); t2 = open(p, encoding='utf-8').read(); must(r == 0 and '= 170.0' in t2 and 'next_r1' not in t2, 'undo with another change in the same file'); print('   %-62s %s' % ("somebody changes another line of walk_r7.py, then undo", 'only the lines of the step go, his change stays'))
    r, o = cmd(G, C, 'check'); shutil.rmtree(os.path.join(T, 'y'))
    # does check notice what it is for?
    G, C = pc(os.path.join(T, 'z'), net=False); [cmd(G, C, 'do', n) for n in (4, 5, 6)]
    for what, f, a, b, say in (('a function that another script calls is gone', 'near_buses_r1.py', 'def near(', 'def nearer(', 'near_buses_r1.near'), ('a script that cannot be read', 'rain_r1.py', 'import', 'imp ort', 'rain_r1.py'), ('KEYS twice in walk_r7.py', 'walk_r7.py', 'KEYED = {}', 'KEYS = {}; KEYED = {}', 'KEYS')):
        p = os.path.join(G, f); t = open(p, encoding='utf-8').read(); open(p, 'w', encoding='utf-8').write(t.replace(a, b, 1)); r, o = cmd(G, C, 'check'); must(r == 1 and say in o, 'check does not notice: ' + what); print('   check: %-55s %s' % (what, next((l.strip() for l in o.split('\n') if say in l and 'step' not in l), '-')[:150])); s = start(G, C, 3) if 'KEYS' in what else None
        if s: must(s['faults'] or s['moved'] < 100, 'the game with KEYS twice should not start'); print('          the game itself then: %s' % (s['faults'] or 'he is not moved')[:1])
        open(p, 'w', encoding='utf-8').write(t)
    shutil.rmtree(os.path.join(T, 'z'))
if __name__ == '__main__':
    t0 = time.time(); NET.append(levelled()); G, C, was, steps = all_in(); INST = (G, C)
    if not QUICK: older(G, C)
    all_out(G, C, was, steps); at_random(8 if QUICK else 80); refuses(); shutil.rmtree(T); print('\n%s   (%.0f s)' % ('all right' if not bad else '%d WRONG: %s' % (len(bad), '; '.join(bad[:6])), time.time() - t0)); sys.exit(bool(bad))
