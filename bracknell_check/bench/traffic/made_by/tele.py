import sys, re, pickle, collections
info = pickle.load(open('work/net/edges.pkl', 'rb'))['info']; c = collections.Counter(); why = collections.Counter()
for l in open(sys.argv[1]):
    if 'eleporting' in l:
        m = re.search(r"lane='([^']*)'", l); w = re.search(r"; ([^,.]*)", l)
        if m: c[m.group(1).rsplit('_', 1)[0]] += 1
        if w: why[w.group(1)[:40]] += 1
print(why.most_common(6))
for e, n in c.most_common(int(sys.argv[2]) if len(sys.argv) > 2 else 25):
    i = info.get(e); print(n, e, i and (i['nm'], i['cls'], 'rb' if i['rb'] else '', i['n'], round(i['len']), i['P'][-1].round().tolist()))
