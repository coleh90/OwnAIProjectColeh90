"""Tests the eight names (job 36).   python3 test_names.py

1  none of the wrong names is left in the new files, also not in other letters, nor a single misspelt word
2  nothing else has changed: the old file with only these words exchanged, one after the other, is the new one, byte for byte (roads.json.gz: what is packed in it)
3  the sat-nav plays with the new files: 400 ways by car and 400 on foot have the same points, lengths and turns as before; ways to the streets say the right name
4  every sentence has its sound: each piece of the new list is in each voice, its file is in the old zip and as long as the list says; and all that is said on the 400 ways is in the list
5  fix_names.py on files made up at random: json, csv, gz, with other line ends, a byte order mark, capitals, names inside other words, the right name already there; twice in a row; --here keeps the old file"""
import collections, csv, gzip, io, json, os, random, re, shutil, struct, subprocess, sys, tempfile, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); BC = os.path.join(HERE, '..', '..'); SAT = os.path.join(BC, 'bench', 'satnav'); NAV = os.path.join(BC, 'bench', 'nav'); sys.path[:0] = [HERE, SAT]; import fix_names as F
OLD = {'route.bin': NAV + '/west/route.bin', 'walk_r2.bin': NAV + '/west/walk_r2.bin', 'roads.json.gz': NAV + '/west/roads.json.gz', 'sentences_r3.json': NAV + '/west/sentences_r3.json', 'voice_A.json': NAV + '/voice/voice_A.json', 'voice_B.json': NAV + '/voice/voice_B.json', 'voice_C.json': NAV + '/voice/voice_C.json', 'street_ages.csv': BC + '/west/street_ages.csv'}
bad = []; CHANGED = ('Beverley Road', 'Cooke Rise', 'Hollyhook Close', 'Lambourn Grove')          # the four that were wrong in the sat-nav; the other four are right there since the first round
def must(ok, what):
    if not ok: bad.append(what); print('   WRONG: ' + what)
def raw(p): b = open(p, 'rb').read(); return gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b
def left():
    print('1. wrong names left'); W = [k.split()[0].lower().encode() for k in F.NAMES if k not in ('Cook Rise', 'Deacon Groove', 'Ferard Coner')] + [b'cook rise', b'groove', b'coner']
    for n in OLD: b = raw(os.path.join(HERE, n)).lower(); c = {w.decode(): len(re.findall(rb'(?<![a-z])' + re.escape(w) + rb'(?![a-z])', b)) for w in W}; print('   %-18s %s' % (n, sum(c.values()) or 'none')); must(not any(c.values()), 'left in %s: %s' % (n, c))
def rest():
    print('2. names put right; and the old file with only these words exchanged')
    for n, p in OLD.items():
        a, b = raw(p), raw(os.path.join(HERE, n)); k = {v: a.count(w.encode()) for w, v in F.NAMES.items() if w.encode() in a}; there = [v for v in F.NAMES.values() if v.encode() in a]
        if n.endswith('.bin'): i = struct.unpack('<I', a[6:10])[0]; h = json.loads(a[10:10 + i]); m = a[10 + i:10 + i + h['names']]; tail = a[10 + i + h['names']:]
        else: m = a
        for w, v in F.NAMES.items(): m = m.replace(w.encode(), v.encode())
        if n.endswith('.bin'): h['names'] = len(m); h = json.dumps(h).encode(); m = a[:6] + struct.pack('<I', len(h)) + h + m + tail
        print('   %-18s %s: %s%s' % (n, ', '.join('%s %d' % z for z in k.items()), 'the same as the new one' if m == b else 'NOT the same', '; right before already: ' + ', '.join(there) if there else '')); must(m == b and k, 'something else changed in ' + n)
def ways():
    import route_r1 as R, voice_r2 as VO, walk_route_r2 as W; print('3. ways with the old and the new files'); q = random.Random(36); S = json.load(open(os.path.join(HERE, 'sentences_r3.json'), encoding='utf-8'))['pieces']; said = set(); new = lambda t: F.mend(t.encode()).decode() if isinstance(t, str) else t
    def same(a, b, keys): return a['points'] == b['points'] and a['metres'] == b['metres'] and [{k: new(v) for k, v in t.items() if k != '_'} for t in a[keys]] == [{k: v for k, v in t.items() if k != '_'} for t in b[keys]]
    for name, M, f, key, n in (('by car', R, 'route.bin', 'turns', 400), ('on foot', W, 'walk_r2.bin', None, 400)):
        P = [(q.uniform(483300, 490600), q.uniform(163300, 170900), q.uniform(0, 360), q.uniform(483300, 490600), q.uniform(163300, 170900)) for _ in range(n)]; res = []
        for path in (OLD[f], os.path.join(HERE, f)):
            nav = M.load(path)
            ends = {}
            for e in range(len(nav.e_a)):          # the middle of each of the four streets
                nm = nav.names[nav.e_name[e]]
                if new(nm) in F.NAMES.values(): i = nav.e_p0[e] + nav.e_n[e] // 2; ends.setdefault(new(nm), (nav.px[i] / 100, nav.py[i] / 100))
            res.append([M.find(*p) for p in P + [(486900.0, 169150.0, 0.0, *ends[k]) for k in sorted(ends)]])
        key = key or next(k for k in ('turns', 'steps') if k in next(r for r in res[0] if r)); ok = sum((a is None and b is None) or (a and b and same(a, b, key)) for a, b in zip(*res)); print('   %-8s %d of %d the same; found %d; the last street named on the ways to the eight: %s' % (name, ok, len(res[0]), sum(r is not None for r in res[1]), '; '.join(str(next((v for t in reversed(r[key]) for v in t.values() if isinstance(v, str) and v in F.NAMES.values()), '-')) for r in res[1][n:])))
        must(ok == len(res[0]), 'other ways ' + name); must(all(any(v == s for t in r[key] for v in t.values()) for s, r in zip(sorted(ends), res[1][n:]) if s in CHANGED), 'a way to one of the streets does not name it')
        if name == 'by car':
            VO._load(); R.load(os.path.join(HERE, 'route.bin'))
            for r in res[1]:
                if r:
                    for g in VO._prepare(r)['groups']: said.update(VO.sentence([r['turns'][k] for k in g]))
    return S, said
def sounds(S, said):
    print('4. pieces and their sounds'); must(len(S) == len(set(S)), 'a piece stands twice in the list'); must(not said - set(S), 'said, but not in the list: %s' % sorted(said - set(S))[:5]); print('   %d pieces in the list; %d different ones said on the ways, all in it: %s' % (len(S), len(said), not said - set(S)))
    try: import soundfile
    except ImportError: soundfile = None
    for v in 'CAB':
        J = json.load(open(os.path.join(HERE, 'voice_%s.json' % v), encoding='utf-8'))['pieces']; Z = zipfile.ZipFile(NAV + '/voice/voice_%s.zip' % v); have = set(Z.namelist()); no = [p for p in S if p not in J or J[p][0] not in have]; more = set(J) - set(S); must(not no and not more, 'voice %s: without a sound %s, not asked for %s' % (v, no[:5], sorted(more)[:5])); t = ''
        if soundfile:
            for p in F.NAMES.values():
                if p in J: k = soundfile.info(io.BytesIO(Z.read(J[p][0]))); must(abs(k.frames / k.samplerate - J[p][1]) < .002, 'length of ' + p); t += ', %s %.2f s' % (p, J[p][1])
        print('   voice %s: %d pieces, every one with its file%s' % (v, len(J), t))
def made_up():
    print('5. fix_names.py on made-up files'); q = random.Random(5); d = tempfile.mkdtemp(); W, G = list(F.NAMES), list(F.NAMES.values()); n = 0; other = ['Broad Lane', 'Cook Risers', 'Overlambourne Grove', 'Deacon Grooves', 'Müller Straße', 'Beverly', 'Cook  Rise', '"quoted", Beverly Road', 'x']
    def tree(k=3):
        r = q.random(); s = lambda: q.choice(W + other) if q.random() < .8 else '%s, %s' % (q.choice(W), q.choice(other))
        return s() if r < .5 or not k else q.choice([1, 2.5, None, True, -7e-9]) if r < .6 else [tree(k - 1) for _ in range(q.randrange(5))] if r < .8 else {(q.choice(W) if q.random() < .5 else 'k%d' % i): tree(k - 1) for i in range(q.randrange(5))}
    want = lambda o: {want(k): want(v) for k, v in o.items()} if isinstance(o, dict) else [want(v) for v in o] if isinstance(o, list) else re.sub(r'(?<![A-Za-z])(%s)(?![A-Za-z])' % '|'.join(W), lambda m: F.NAMES[m[1]], o) if isinstance(o, str) else o
    for i in range(300):
        o = tree(4); kind = i % 5; b = json.dumps(o, ensure_ascii=q.random() < .5, indent=q.choice([None, 0, 2])).encode(); p = os.path.join(d, 'f%d' % i)
        if kind == 1: b = b.replace(b'\n', b'\r\n'); b = b'\xef\xbb\xbf' + b
        if kind == 2: b = gzip.compress(b)
        if kind == 3: R = [[q.choice(W + other) for _ in range(4)] for _ in range(9)]; s = io.StringIO(newline=''); csv.writer(s, lineterminator=q.choice(['\n', '\r\n'])).writerows(R); b = s.getvalue().encode()
        p += {0: '.json', 1: '.json', 2: '.json.gz', 3: '.csv', 4: '.txt'}[kind]; open(p, 'wb').write(b); F.main([p, '--here']) if 0 else subprocess.run([sys.executable, os.path.join(HERE, 'fix_names.py'), p, '--here'], capture_output=True, check=True); g = raw(p)
        got = list(csv.reader(io.StringIO(g.decode(), newline=''))) if kind == 3 else json.loads(g.decode('utf-8-sig')); must(got == want(R if kind == 3 else o), 'made-up file %d' % i); must(not F.WORD.search(g), 'left in made-up file %d' % i); n += 1
        kept = re.sub(r'(\.json\.gz|\.\w+)$', r'_before_names\1', p); must(os.path.exists(kept) == (raw(p) != (gzip.decompress(b) if kind == 2 else b)), 'the old file of %d' % i)
        if os.path.exists(kept): must(open(kept, 'rb').read() == b, 'the old file of %d is another one' % i)
        t = open(p, 'rb').read(); subprocess.run([sys.executable, os.path.join(HERE, 'fix_names.py'), p, '--here'], capture_output=True, check=True); must(open(p, 'rb').read() == t, 'the second time changes %d again' % i)
    for s, r in (('COOK RISE', 'COOKE RISE'), ('cook rise', 'cooke rise'), ('Off Cook Rise.', 'Off Cooke Rise.'), ('McCook Rise', 'McCook Rise'), ('Cook Rise2', 'Cooke Rise2'), ('Holyhook Close/Cook Rise', 'Hollyhook Close/Cooke Rise')): must(F.mend(s.encode()).decode() == r, 'spelling of ' + s)
    p = os.path.join(d, 'twice.json'); open(p, 'w').write('{"Cook Rise": 1, "Cooke Rise": 2}'); r = subprocess.run([sys.executable, os.path.join(HERE, 'fix_names.py'), p, '--here'], capture_output=True, text=True); must(r.returncode == 1 and open(p).read() == '{"Cook Rise": 1, "Cooke Rise": 2}' and 'LEFT ALONE' in r.stdout, 'a file with both names as keys'); print('   a file with both names as keys: ' + r.stdout.split('\n')[0].replace(d, '...'))
    p = os.path.join(d, 'other.bin'); open(p, 'wb').write(b'ABCD' * 9 + b'Cook Rise'); r = subprocess.run([sys.executable, os.path.join(HERE, 'fix_names.py'), p, '--here'], capture_output=True, text=True); must(open(p, 'rb').read() == b'ABCD' * 9 + b'Cook Rise', 'a strange binary was changed'); print('   a strange binary: ' + r.stdout.split('\n')[0].replace(d, '...')); print('   %d made-up files right, and the second time nothing changed' % n); shutil.rmtree(d)
if __name__ == '__main__': left(); rest(); sounds(*ways()); made_up(); print('\n' + ('all right' if not bad else '%d WRONG: %s' % (len(bad), '; '.join(bad[:9])))); sys.exit(bool(bad))
