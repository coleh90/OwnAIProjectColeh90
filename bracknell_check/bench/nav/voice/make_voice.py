"""Makes the spoken pieces of the sat-nav (job 34) and of the buses (job 35): one FLAC file a piece, mono, 24 kHz, 16 bit, all equally loud, in one zip, with a list.

    python make_voice.py C ../west/sentences_r3.json voice_C        -> voice_C.zip, voice_C.json
    python make_voice.py C words.txt voice_x                         (a text file: one piece a line; behind a tab, between strokes, its sounds, if they shall not come from the spelling)

Not for the game: this runs once, on any computer.  It needs (all free, all run without the internet afterwards):
    pip install kokoro-onnx==0.7.0 onnx soundfile pyloudnorm phonemizer espeakng-loader spacy ; pip install --no-deps misaki==0.7.4 ; the small English model of spaCy (en_core_web_sm)
    kokoro-v1.0.onnx and voices-v1.0.bin from https://github.com/thewh1teagle/kokoro-onnx/releases (model-files-v1.0; Kokoro-82M by hexgrad, Apache 2.0) in the folder KOKORO
A voice is a blend of Kokoro's own invented voices, nobody's real one.  How a name is said stands in names.py.

What Kokoro does badly with single words is mended here, not by hand but by one rule for all pieces (cut):
  - it lets a word that ends in a consonant run out in a little vowel ("Close-uh": a listener hears Closer), and it hums before a word that begins with F, S or K (Vayacross for Faircross);
  - the last sound of a piece is drawn out to half a second.
The model knows how long each of its sounds lasts; that value is read out of it (timed).  The sound itself runs 85 ms ahead of those times (measured).  From them it is known where the first and the
last sound are; where exactly they begin and end is looked for in the sound itself."""
import io, json, os, re, sys, time, warnings, zipfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import names
KOKORO = os.environ.get('KOKORO', '/home/claude/voice'); SR = 24000
VOICES = {'A': dict(bf_emma=1.0), 'B': dict(bm_daniel=.5, bm_george=.5), 'C': dict(bf_emma=.72, bm_lewis=.28)}          # C is the owner's choice
SPEED = .95; LOUD = -19.0          # LUFS
LAG = .085; HOP = .004; WIN = .016
HISS = 'sʃfθ'; CLAP = 'tkpʧ'; STOP = 'dbɡʤ'; HUM = 'nmŋlzvðʒ'; VOWEL = 'AIWYQɑɔuiəɜɪɛaʊʌɒᵊː'; MARKS = " .,ˈˌ!?;:"
MOST = {**{c: .18 for c in HISS + CLAP}, **{c: .15 for c in STOP}, **{c: .13 for c in 'nmŋl'}, **{c: .15 for c in 'zvðʒ'}, **{c: .28 for c in VOWEL}}          # s that the last sound may last from its true beginning
LEAST = {**{c: .09 for c in HISS}, **{c: .08 for c in CLAP}, **{c: .085 for c in STOP}, **{c: .07 for c in HUM}}          # and must
_g = _k = None
def sounds(text):
    """spelling -> the signs Kokoro was trained with (misaki, British).  A name that misaki's dictionary lacks goes through espeak-ng"""
    global _g
    if _g is None:
        import logging; warnings.filterwarnings('ignore'); logging.disable(logging.WARNING); import espeakng_loader
        os.environ['PHONEMIZER_ESPEAK_LIBRARY'] = espeakng_loader.get_library_path(); os.environ['ESPEAK_DATA_PATH'] = espeakng_loader.get_data_path()
        from phonemizer.backend.espeak.wrapper import EspeakWrapper
        EspeakWrapper.set_library(espeakng_loader.get_library_path())
        try: EspeakWrapper.set_data_path(espeakng_loader.get_data_path())
        except AttributeError: EspeakWrapper.data_path = espeakng_loader.get_data_path()
        from misaki import en, espeak
        _g = en.G2P(trf=False, british=True, fallback=espeak.EspeakFallback(british=True))
        for k, v in names.SAY.items(): d = _g.lexicon.golds; d[k] = v; d[k.lower()] = v if k[0].islower() else d.get(k.lower(), v)
    n = names.number(text)
    if n: return n
    p = _g(text)[0].replace('Aə', 'ɛː').replace('iə', 'ɪə')          # espeak's signs for FAIR and NEAR; Kokoro learnt them written like this (heard as Fay-er otherwise)
    return re.sub('ʃɪə(?![a-zəɪ])', 'ʃə', p) if 'shire' in text else p
def kokoro():
    """Kokoro with the length of every sound as a second output: the same file, only that one more of its inner values is named as an output"""
    global _k
    if _k is None:
        from kokoro_onnx import Kokoro
        f = os.path.join(KOKORO, 'kokoro-v1.0-timed.onnx')
        if not os.path.exists(f):
            import onnx; m = onnx.load(os.path.join(KOKORO, 'kokoro-v1.0.onnx')); m.graph.output.append(onnx.helper.make_tensor_value_info('/encoder/Cast_output_0', onnx.TensorProto.INT64, None)); onnx.save(m, f)
        _k = Kokoro(f, os.path.join(KOKORO, 'voices-v1.0.bin')); _k.has_timings = True
    return _k
def style(voice): return sum(kokoro().get_voice_style(n) * w for n, w in VOICES[voice].items()).astype(np.float32)
def timed(signs, sty, speed=SPEED):
    """-> (sound, [(sign, from, to) in samples])"""
    k = kokoro(); signs = ''.join(c for c in signs if c in k.tokenizer.vocab); tok = k._tokenize(signs); a, d = k._infer(tok, k._style_for(sty, len(tok)), speed); d = np.asarray(d).ravel(); e = np.r_[0, np.cumsum(d)] * (len(a) / d.sum()); return np.asarray(a, float), [(c, int(e[i]), int(e[i + 1])) for i, c in enumerate(' ' + signs + ' ')]
def bands(a):
    """every 4 ms: how loud it is, in dB, between 80 and 1200 Hz (voice), 400 and 2800 (vowels), above 3500 (hiss)"""
    n, h = int(WIN * SR), int(HOP * SR); w = np.hanning(n); F = np.fft.rfftfreq(n, 1 / SR); i = np.arange(0, max(1, len(a) - n), h); X = np.abs(np.fft.rfft(a[i[:, None] + np.arange(n)] * w, axis=1)) ** 2; db = lambda lo, hi: 10 * np.log10(X[:, (F >= lo) & (F < hi)].sum(1) + 1e-9); return (i + n / 2) / SR, db(80, 1200), db(400, 2800), db(3500, 12000)
def cut(a, t, note=None):
    S = [q for q in t if q[0] not in MARKS + 'ː']; c, u, v = S[-1]; u = u / SR - LAG; T, low, mid, high = bands(a); how = 'length'; f = .06 if c in VOWEL else .03
    lastv = next((q for q in reversed(S[:-1]) if q[0] in VOWEL), S[0]); peak = low[(T > lastv[1] / SR - LAG - .02) & (T < u)]; peak = peak.max() if len(peak) else low.max(); end = min(len(a) / SR, u + MOST.get(c, .2))
    if c in HISS:          # the end of the hiss
        k = np.flatnonzero((T > u - .06) & (T < u + .28)); h = high[k] - np.maximum(low[k], high[k].max() - 14); f = .014
        if len(k) and (h > 0).any():
            i = k[int(np.argmax(np.where(T[k] < u + .12, h, -99)))]
            while i + 1 < len(T) and high[i + 1] > low[i + 1] and high[i + 1] > high[k].max() - 16: i += 1
            end = min(end, max(T[i], u + .05)); how = 'the hiss is over'
    elif c in CLAP:          # voice comes back after the closure: the word was over before
        k = np.flatnonzero((T > u - .02) & (T < u + .30)); f = .012; dead = [i for i in k if low[i] < peak - 15]
        for i in range(dead[0], len(T)) if dead else ():
            if low[i] > peak - 13 and T[i] > u + LEAST[c]:
                if T[i] < end: end = T[i]; how = 'voice comes back'
                break
    elif c in STOP or c in HUM:          # voice goes on in these, but quieter between 400 and 2800 Hz than in a vowel
        k = np.flatnonzero((T > u + .015) & (T < u + .28)); lo = 1e9
        for i in k:
            if mid[i] < lo: lo, j = mid[i], i
            if mid[i] > lo + 7 and T[i] > u + LEAST[c]:
                if T[i] < end: end = max(T[j], T[i] - .012, u + LEAST[c] - .015); how = 'a new vowel'; f = .02
                break
    elif c in VOWEL:          # until its voice dies away: what follows is only breath
        if len(S) > 1 and S[-2][0] in VOWEL and u - (S[-2][1] / SR - LAG) < .16: u = S[-2][1] / SR - LAG; end = min(len(a) / SR, u + .36)
        k = np.flatnonzero((T > u + .02) & (T < end)); top = low[k].max() if len(k) else 0.0
        for i in k:
            if T[i] > u + .09 and low[i] < top - 15: end = T[i] + .012; how = 'voice dies away'; f = .04; break
    c0, u0, _ = S[0]; u0 = u0 / SR - LAG; start = u0 - .045; hum = 0
    if c0 in HISS + CLAP:          # the beginning: a voice before a sound that has none is a hum
        fv = next((q for q in S if q[0] in VOWEL), S[-1]); top = low[(T > fv[1] / SR - LAG) & (T < fv[2] / SR - LAG + .04)]; top = top.max() if len(top) else low.max(); k = np.flatnonzero((T > u0 - .05) & (T < fv[1] / SR - LAG + .06)); quiet = [i for i in k if low[i] < top - 24]
        if quiet and c0 in CLAP:          # t, k, p, ch begin with silence: that is where the hum is over
            i = min((i for i in k if T[i] < u0 + .06), key=lambda i: max(low[i], mid[i], high[i]) - 200 * (T[i] - u0) * (T[i] < u0))
            if T[i] > start and low[max(0, int((start - WIN / 2) / HOP)):i + 1].max() > top - 26: hum = T[i] - start; start = T[i]
        elif quiet:
            i = max(quiet, key=lambda i: high[i] - low[i])
            while i > 0 and low[i - 1] < top - 24 and T[i - 1] > u0 - .06: i -= 1
            if T[i] > start and low[max(0, i - 6):i + 1].max() > top - 26: hum = T[i] - start; start = T[i]
    if note is not None: note.append((how, c, round(float(end - u), 3), round(1000 * float(hum))))
    b = a[max(0, int(start * SR)):int(end * SR)].copy(); f = int(f * SR); b[-f:] *= np.linspace(1, 0, f) ** 1.2; f = int(.006 * SR); b[:f] *= np.linspace(0, 1, f); return b
def trim(a, signs='', keep=.018, floor=-46.0):
    """cuts the silence at both ends, keeps 18 ms with a soft edge.  Before a B, D, G, P, T, K there is nothing to hear but a faint murmur: there it begins at the burst"""
    first = next((c for c in signs if c not in MARKS), ''); hard = first in STOP + CLAP and first != ''; n = int(.005 * SR); e = np.array([np.sqrt(np.mean(a[i:i + n] ** 2) + 1e-12) for i in range(0, len(a) - n, n)]); on = np.flatnonzero(e > e.max() * 10 ** (floor / 20)); u = np.flatnonzero(e > e.max() * 10 ** ((-34.0 if hard else floor) / 20))[0]; a = a[max(0, u * n - int(keep * SR)):min(len(a), (on[-1] + 1) * n + int(keep * SR))].copy(); f = int(.008 * SR); a[:f] *= np.linspace(0, 1, f); a[-f:] *= np.linspace(1, 0, f); return a
def unhiss(a, signs):
    """a word that begins with M, N, L, R, W, Y or a vowel has no business beginning with a hiss ("Zmill Lane"): it goes"""
    first = next((c for c in signs if c not in MARKS), '')
    if not first or first not in 'mnlɹwj' + VOWEL: return a
    T, low, mid, high = bands(a); k = [i for i in range(min(len(T), 28)) if high[i] > low[i] + 2 and high[i] > high.max() - 24]
    if len(k) < 3 or k[-1] > 25: return a
    b = a[int(T[k[-1]] * SR):].copy(); f = int(.010 * SR); b[:f] *= np.linspace(0, 1, f); return b
def loudness(a):
    import pyloudnorm; warnings.filterwarnings('ignore'); return pyloudnorm.Meter(SR).integrated_loudness(np.tile(a, int(np.ceil(1.2 * SR / len(a)))))          # a short piece is measured several times over
def loud(a, target=LOUD): a = a * 10 ** ((target - loudness(a)) / 20); p = np.abs(a).max(); return a if p < .97 else a * .97 / p
def snug(a, most=.030, floor=-50.0):
    """never more than 30 ms under -50 dB at either end"""
    n = int(.004 * SR); e = np.array([np.sqrt(np.mean(a[i:i + n] ** 2) + 1e-14) for i in range(0, len(a) - n + 1, n)]); on = np.flatnonzero(20 * np.log10(e) > floor); u = max(0, on[0] * n - int(most * SR)); v = min(len(a), (on[-1] + 1) * n + int(most * SR)); a = a[u:v].copy(); f = int(.005 * SR); a[:f] *= np.linspace(0, 1, f); a[-f:] *= np.linspace(1, 0, f); return a
def goes_on(piece): return piece in ('onto', 'along', 'then', 'The next stop is') or piece.startswith('in ') or piece.endswith(' to')          # the voice stays up: more comes
def lead(a):
    """s of hiss before the voice begins"""
    T, low, _, high = bands(a); on = np.flatnonzero(low > low.max() - 20); return float(T[on[0]]) if len(on) else 0.0
def say(signs, sty, speed=SPEED, note=None):
    """signs -> the finished piece.  A first F, S, Sh or Th of which less than 55 ms is left (the hum lay over it) is tried in two more ways of writing; the clearest beginning is taken"""
    def one(s, note=None): a, t = timed(s, sty, speed); return snug(loud(unhiss(trim(cut(a, t, note), s), s)))
    a = one(signs, note); first = next((c for c in signs if c not in MARKS), '')
    if first and first in HISS and lead(a) < .055:
        for s in ('ˈ' + signs.replace('ˈ', '', 1), ', ' + signs):
            b = one(s)
            if lead(b) > lead(a) + .01: a = b
            if lead(a) >= .055: break
    return a
def piece(p, sty, speed=SPEED, note=None, mark=None):
    return say(sounds(p) + (mark or (',' if goes_on(p) else '.')), sty, speed, note)
def flac(a):
    import soundfile; f = io.BytesIO(); soundfile.write(f, a, SR, format='FLAC', subtype='PCM_16'); return f.getvalue()
def make(voice, pieces, out, tell=print, given=None):
    """-> out.zip and out.json: {voice, rate, pieces: {piece: [file in the zip, seconds, its sounds]}}.  What is there already and would sound the same is taken over"""
    import soundfile; sty = None; L = {}; t0 = time.time(); had = {}; n = 0
    if os.path.exists(out + '.zip') and os.path.exists(out + '.json'):
        J = json.load(open(out + '.json', encoding='utf-8')); same = (J['blend'], J['speed'], J['loudness']) == (VOICES[voice], SPEED, LOUD); old = zipfile.ZipFile(out + '.zip'); had = {(p, q[2]): (old.read(q[0]), q[1]) for p, q in J['pieces'].items() if len(q) > 2} if same else {}
    with zipfile.ZipFile(out + '.zip.part', 'w', zipfile.ZIP_STORED) as z:
        for i, p in enumerate(pieces):
            s = (given and given.get(p) or sounds(p)) + (',' if goes_on(p) else '.'); f = '%04d.flac' % i
            if (p, s) in had: b, sec = had[p, s]
            else: sty = style(voice) if sty is None else sty; a = say(s, sty); b, sec = flac(a), round(len(a) / SR, 3); n += 1
            z.writestr(zipfile.ZipInfo(f, (2026, 12, 31, 0, 0, 0)), b); L[p] = [f, sec, s]
            if i % 200 == 199: tell('%s: %d of %d after %.0f s' % (voice, i + 1, len(pieces), time.time() - t0), flush=True)
    os.replace(out + '.zip.part', out + '.zip'); json.dump(dict(voice=voice, blend=VOICES[voice], speed=SPEED, rate=SR, loudness=LOUD, pieces=L), open(out + '.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0); tell('%s: %d pieces (%d new), %.1f minutes, %.1f MB, made in %.0f s' % (voice, len(L), n, sum(v[1] for v in L.values()) / 60, os.path.getsize(out + '.zip') / 1e6, time.time() - t0), flush=True)
if __name__ == '__main__':
    voice, src, out = sys.argv[1:4]; P = json.load(open(src, encoding='utf-8'))['pieces'] if src.endswith('.json') else [l.strip() for l in open(src, encoding='utf-8') if l.strip()]; G = {q[0]: q[1].strip('/') for l in P for q in [l.split('\t')] if len(q) > 1}; make(voice, list(dict.fromkeys(l.split('\t')[0] for l in P)), out, given=G)
