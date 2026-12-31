"""Tests the recorded pieces of the sat-nav's voice (job 34).   python test_voice.py C            (in the environment of make_voice.py, with faster-whisper; small.en)

1. every piece of ../west/sentences_r3.json is there, once, and nothing else; mono, 24 kHz, 16 bit; as long as the list says
2. equally loud, no silence over 40 ms at either end, no click, none empty, none cut off
3. 40 sentences of real ways through the town, put together as the game plays them, read back by a speech recogniser"""
import collections, difflib, io, json, math, os, random, re, sys, zipfile
import numpy as np, soundfile
HERE = os.path.dirname(os.path.abspath(__file__)); BENCH = os.path.join(HERE, '..', '..'); sys.path[:0] = [HERE, os.path.join(BENCH, 'satnav')]; import make_voice as M, names
SR = 24000; GAP = .06          # s between two pieces
def pieces(voice, src=os.path.join(HERE, '..', 'west', 'sentences_r3.json'), folder=HERE):
    J = json.load(open(os.path.join(folder, 'voice_%s.json' % voice), encoding='utf-8')); Z = zipfile.ZipFile(os.path.join(folder, 'voice_%s.zip' % voice)); want = json.load(open(src, encoding='utf-8'))['pieces']; return J, Z, want
def edges(a, floor=-50.0):
    """s of silence at both ends: 4 ms windows under -50 dB full scale"""
    n = int(.004 * SR); e = np.array([np.sqrt(np.mean(a[i:i + n] ** 2) + 1e-14) for i in range(0, len(a) - n + 1, n)]); on = np.flatnonzero(20 * np.log10(e) > floor); return on[0] * n / SR, (len(a) - (on[-1] + 1) * n) / SR
def check(voice, folder=HERE):
    J, Z, want = pieces(voice, folder=folder); L = J['pieces']; F = {i.filename for i in Z.infolist()}; print('voice %s: %d pieces wanted, %d in the list, %d files; %.1f MB, %.1f minutes' % (voice, len(want), len(L), len(F), sum(i.file_size for i in Z.infolist()) / 1e6, sum(q[1] for q in L.values()) / 60)); bad = collections.defaultdict(list); S = {}; loud = []; ends = []; pace = []
    for p in set(want) - set(L): bad['missing'].append(p)
    for p in set(L) - set(want): bad['nobody asked for it'].append(p)
    if len({q[0] for q in L.values()}) != len(L) or {q[0] for q in L.values()} != F: bad['list and zip differ'].append('')
    for p, q in L.items():
        with soundfile.SoundFile(io.BytesIO(Z.read(q[0]))) as f:
            if (f.samplerate, f.channels, f.subtype, f.format) != (SR, 1, 'PCM_16', 'FLAC'): bad['form'].append(p)
            a = f.read()
        S[p] = a
        if abs(len(a) / SR - q[1]) > .002: bad['length'].append(p)
        l = M.loudness(a); loud.append(l); pk = np.abs(a).max()
        if abs(l - J['loudness']) > .3 and pk < .96: bad['loudness'].append((p, round(l, 1)))
        u, v = edges(a); ends += [u, v]
        if max(u, v) > .040: bad['silence at an end'].append((p, round(u, 3), round(v, 3)))
        if max(abs(a[0]), abs(a[-1])) > .01 or max(np.abs(np.diff(a[:24])).max(), np.abs(np.diff(a[-24:])).max()) > .05: bad['click'].append(p)
        n = sum(c not in M.MARKS + 'ː' for c in q[2]); pace.append((len(a) / SR / n, p))
        if len(a) / SR < .2 or not .035 < len(a) / SR / n < .24: bad['too short or too long for its sounds'].append((p, round(len(a) / SR, 2), n))
    pace.sort(); print('   loudness %.2f to %.2f LUFS; silence at the ends %.0f ms on average, %.0f at most; seconds a sound: %.3f (%s) to %.3f (%s)' % (min(loud), max(loud), 1000 * np.mean(ends), 1000 * max(ends), pace[0][0], pace[0][1], pace[-1][0], pace[-1][1])); [print('   FAULT', k, len(v), v[:12]) for k, v in bad.items()]; return S, not bad
def ways(n, seed=3):
    """sentences that the game says on real ways between places drawn at random"""
    import route_r1 as RT, voice_r2 as VO; RT.load(os.path.join(HERE, '..', 'west', 'route.bin')); VO._load(); q = random.Random(seed); out = []
    while len(out) < n:
        a, b = [(q.uniform(484300, 490600), q.uniform(165300, 170900)) for _ in range(2)]; r = RT.find(a[0], a[1], q.uniform(0, 360), b[0], b[1])
        if r is None or not r['turns'] or r['metres'] < 1500: continue
        steps = VO._prepare(r); g = q.choice(steps['groups']); s = VO.sentence([r['turns'][k] for k in g]); far = q.choice([d[1] for d in VO.DISTANCES]); s = ([far] if q.random() < .6 and s[0] != VO.COMING else []) + s
        if len(s) > 1 and s not in out: out.append(s)
    return out
SAME = {'to': 'two', 'too': 'two', 'for': 'four', 'fore': 'four', 'write': 'right', 'baer': 'bear', 'bare': 'bear', 'pair': 'bear'}
def words(s):
    s = re.sub(r'\b([ab]) ?-?((\d ?)+)\b', lambda m: m[1] + ' ' + ' '.join(re.sub(r'\D', '', m[2])), s.lower().replace("'", '').replace('-', ' ')); N = dict(zip('0123456789', 'oh one two three four five six seven eight nine'.split())); s = re.sub(r'(\d+) (yards|miles?)', lambda m: {'50': 'fifty', '100': 'one hundred', '150': 'one hundred and fifty', '200': 'two hundred', '300': 'three hundred', '400': 'four hundred', '500': 'five hundred', '600': 'six hundred', '1': 'one', '2': 'two', '3': 'three'}.get(m[1], m[1]) + ' ' + m[2], s); s = re.sub(r'\d', lambda m: ' ' + N[m[0]] + ' ', s); return [SAME.get(w, w) for w in re.findall(r'[a-z]+', s)]
def read_back(voice, S, T, say=print):
    import faster_whisper, subprocess; R = faster_whisper.WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=2); ok = 0; tell = []; right = total = 0
    for s in T:
        x = np.concatenate([np.zeros(6000)] + [y for p in s for y in (S[p], np.zeros(int(GAP * SR)))] + [np.zeros(6000)]); y = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-f', 'f32le', '-ar', '16000', '-ac', '1', '-'], input=x.astype('<f4').tobytes(), capture_output=True, check=True).stdout; g = ' '.join(q.text.strip() for q in R.transcribe(np.frombuffer(y, '<f4').copy(), language='en', beam_size=5, condition_on_previous_text=False)[0]); a, b = words(' '.join('one hundred yards'.join(p.split('100 yards')) for p in s)), words(g); m = difflib.SequenceMatcher(None, a, b); k = sum(z.size for z in m.get_matching_blocks()); right += k; total += len(a); wrong = [(' '.join(a[i:j]), ' '.join(b[u:v])) for t, i, j, u, v in m.get_opcodes() if t != 'equal']
        wrong = [w for w in wrong if w[0].replace(' ', '') != w[1].replace(' ', '')]; ok += not wrong
        if wrong: tell.append((' '.join(s), g, wrong))
    say('voice %s: %d sentences read back, %d without a fault, %.1f %% of the words right; the others:' % (voice, len(T), ok, 100 * right / total)); [say('   said: %s\n     heard: %s' % (a, b)) for a, b, w in tell]; return ok
if __name__ == '__main__':
    folder = os.environ.get('FOLDER', HERE); good = True; T = ways(40)
    for v in sys.argv[1:] or ['C']: S, g = check(v, folder); good &= g; read_back(v, S, T)
    print('names to listen to: %s' % '; '.join('%s (%s)' % q for q in sorted(names.DOUBT.items()))); print('OK' if good else 'FAULTS')
