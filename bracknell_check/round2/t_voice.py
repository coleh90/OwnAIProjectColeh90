"""python3 t_voice.py voice_r1 [trips] [seed]     what the voice says on random trips, for job 21: counts what a person would not say, and prints 100 sentences at random to be read"""
import collections, importlib, json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'bench', 'satnav')]
import raw, route_r1 as RT
NAME = sys.argv[1] if len(sys.argv) > 1 else 'voice_r1'; VO = importlib.import_module(NAME)
YARDS = {t: y for y, t in VO.DISTANCES}
def text(p):
    s = ', '.join(p)
    for w in ('onto', 'along'): s = s.replace(', %s, ' % w, ' %s ' % w)
    return s.replace(', then, ', ', then ')
def main(trips, seed):
    RT.load(os.path.join(HERE, '..', 'bench', 'nav', 'route.bin')); VO._load(); P = raw.places(); q = random.Random(seed); S = []; done = 0; lead = []; never = short = turns = near0 = 0
    known = set(json.load(open(os.path.join(raw.SAT, 'sentences.json' if NAME == 'voice_r1' else 'sentences_r2.json')))['pieces'])
    while done < trips:
        a, b = q.sample(P, 2); r = RT.find(a['east'], a['north'], q.uniform(0, 360), b['east'], b['north'])
        if not r or r['metres'] < 200: continue
        done += 1; L = raw.Line(r['points']); m = now = 0.0; pace = q.choice((.7, 1.0, 1.0, 1.3)); when = {}; passed = {}
        while m <= r['metres'] + .1:
            e, n, h = L.at(m); v = max(VO.limit_at(e, n, h), 5) * RT.MPH * pace; p = VO.say(r, m, v / RT.MPH, now)
            for i, t in enumerate(r['turns']):
                if i not in passed and t['at'] <= m: passed[i] = now
            if p:
                g = r['_voice']['log'][-1]; [when.setdefault(i, now) for i in g[3]]
                S.append((p, m, now, [r['turns'][i] for i in g[3]], r))
            m += v * .1; now += .1
        for i, t in enumerate(r['turns']):
            turns += 1; w, z = when.get(i), passed.get(i, now)
            if w is None: never += 1; continue
            if z - w < 4.0:
                if z < 4.5: near0 += 1
                else: short += 1
    n = len(S); c = collections.Counter(1 + s[0].count('then') for s in S); early = [(YARDS[s[0][0]] * .9144, s[3][0]['at'] - s[1], s[0]) for s in S if s[0][0] in YARDS]; off = [abs(a - b) / b for a, b, _ in early]
    def after(s, word): i = s.index(word); return s[i + 1:i + 2] == ['onto']
    R = [('three or more names of roads in one sentence', sum(sum(s[0].count(w) for w in ('onto', 'along')) > 2 for s in S)),
         ('four turns or more in one sentence', sum(k for t, k in c.items() if t > 3)),
         ('over 12 seconds long', sum(VO.seconds_to_play(s[0]) > 12 for s in S)),
         ('"turn round when you can onto" the road he is on', sum('turn round when you can' in s[0] and after(s[0], 'turn round when you can') for s in S)),
         ('"carry straight on onto"', sum('carry straight on' in s[0] and after(s[0], 'carry straight on') for s in S)),
         ('"the ... exit onto Twin Bridges Roundabout"', sum(any('Roundabout' in p for p in s[0]) for s in S)),
         ('distance over 25 %% wrong (of %d with a distance)' % len(early), sum(o > .25 for o in off)),
         ('a piece that is not in the list', sum(p not in known for s in S for p in s[0]))]
    print('%s: %d trips, %d turns, %d sentences; turns in a sentence %s; the distance is %.0f %% wrong on average, %.0f %% at worst' % (NAME, done, turns, n, dict(sorted(c.items())), 100 * sum(off) / len(off), 100 * max(off)))
    print('  never said %d, said under 4 s before the turn %d (and %d that lie under 4.5 s from the start)' % (never, short, near0))
    for k, v in R: print('  %-62s %5d' % (k, v))
    print('\n100 sentences at random (metres to the first turn):'); [print('  %3d. %s   (%d m)' % (i + 1, text(s[0]), (s[3][0]['at'] if s[3] else s[4]['metres']) - s[1])) for i, s in enumerate(q.sample(S, 100))]
if __name__ == '__main__': main(int(sys.argv[2]) if len(sys.argv) > 2 else 400, int(sys.argv[3]) if len(sys.argv) > 3 else 21)
