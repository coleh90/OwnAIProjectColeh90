"""python3 examples_walk.py > EXAMPLES_WALK.md   ten walks in words"""
import json, sys, time
import walk_route_r1 as W
W.load('walk.bin'); P = {p['name']: p for p in json.load(open('places.json', encoding='utf-8'))}
def pick(s): return P.get(s) or next(p for n, p in P.items() if n.startswith(s))
TRIPS = [('Crown Wood shops', 'The Look Out'), ('Bracknell station', 'Garth Hill College'), ('Meadow Vale Primary School', 'M&S, The Lexicon'),
         ('Bus station', 'Bracknell station'), ("Sainsbury's", 'Martins Heron station'), ('Garth Hill College', 'Meadow Vale Primary School'),
         ('Bracknell station', 'Crown Wood shops'), ('Martins Heron station', 'Tesco, Martins Heron'), ('The Golden Retriever', "Sainsbury's"), ('Bracknell station', 'The Look Out')]
def yards(m): return '%d yards' % (round(m / .9144 / 10) * 10) if m < 800 else '%.1f miles' % (m / 1609.344)
print('# Ten walks (walk_route_r1, 1.35 m/s)\n')
print('Made by `python3 examples_walk.py`. Distances are rounded. "the path beside X" means an unnamed path that runs within about 20 m of road X and parallel to it.\n')
for a, b in TRIPS:
    A, B = pick(a), pick(b); r = W.find(A['east'], A['north'], 0.0, B['east'], B['north'])
    print('## %s → %s\n' % (A['name'], B['name']))
    if r is None: print('No way found.\n'); continue
    s = W.find(A['east'], A['north'], 0.0, B['east'], B['north'], steps=False)
    print('%s, about %d minutes.%s\n' % (yards(r['metres']), round(r['metres'] / W.SPEED / 60), '' if s is None else ' Without steps: %s.' % yards(s['metres'])))
    for i, t in enumerate(r['turns']):
        gap = t['at'] - r['turns'][i - 1]['at'] if i else 0
        print('%d. %s%s' % (i + 1, ('after %s, ' % yards(gap)) if i else '', t['text']))
    print()
