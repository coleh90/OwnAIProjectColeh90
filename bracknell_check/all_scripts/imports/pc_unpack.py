import os, json, hashlib, zipfile
W = os.path.dirname(os.path.abspath(__file__))
def go():
    J = json.load(open(os.path.join(W, 'packs', 'up_list.json'))); sha = lambda b: hashlib.sha256(b).hexdigest(); bad = []; parts = {}; done = 0
    for f, h in J['zips'].items():
        p = os.path.join(W, 'packs', f)
        if not os.path.exists(p) or sha(open(p, 'rb').read()) != h: bad.append('pack ' + f); continue
        with zipfile.ZipFile(p) as z:
            for q in z.namelist():
                b = z.read(q); base = q[:-4]
                if base in J['cut']:
                    parts.setdefault(base, {})[int(q[-3:])] = b
                    if len(parts[base]) < J['cut'][base]: continue
                    q = base; r = parts.pop(base); b = b''.join(r[i] for i in range(J['cut'][base]))
                if q not in J['files'] or '..' in q or sha(b) != J['files'][q][0]: bad.append(q); continue
                t = os.path.join(W, *q.split('/')); os.makedirs(os.path.dirname(t), exist_ok=True); open(t + '.new', 'wb').write(b); os.replace(t + '.new', t); done += 1
    if not bad:
        for f in J['zips']: os.remove(os.path.join(W, 'packs', f))
    print(done, 'of', len(J['files']), 'files brought; not right:', bad)
