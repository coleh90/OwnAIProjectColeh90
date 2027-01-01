"""python3 test_street_ages.py: the join of street_ages.py, without the Land Registry, with a made-up table of it and with the real one; the documents against the Land Registry; the format of the lists written by hand."""
import collections, csv, os, re, sys
sys.dont_write_bytecode = True
import street_ages as A
bad = 0


def check(name, ok, more=''):
    global bad; bad += not ok; print('%-92s %s %s' % (name, 'ok' if ok else 'WRONG', more))


facts = A.read('ages_from_documents.csv'); streets = A.streets_of_map(); T = {l[0]: l for l in A.table(streets, facts, [])}; years = A.read('street_years.csv')
known = {A.key(n) for n in streets} | {A.key(y['street']) for y in years}; named = [f for f in facts if f['kind'] == 'street']
check('every line of ages_from_documents.csv: years in order, a source, a known mark', all(f['kind'] in ('street', 'neighbourhood', 'building') and (not f['from'] or not f['to'] or 1800 < int(f['from']) <= int(f['to']) < 2027)
      and (f['source'] or not (f['from'] or f['to'])) and f['how_sure'] in ('A', 'B', 'C', '') for f in facts), '%d lines' % len(facts))
missing = [f['name'] for f in named if A.key(f['name']) not in known]; check('the streets named there are streets of the map or of the Land Registry', len(missing) < 5, 'not there: ' + ', '.join(missing))
check('every neighbourhood there is one of the map', all(any(f['place'] in p for p in streets.values()) for f in facts if f['kind'] == 'neighbourhood'))
twice = [f['name'] for i, f in enumerate(named) if any(A.key(f['name']) == A.key(g['name']) for g in named[:i])]; check('no street stands there twice', not twice, str(twice))
def by_hand(name, got, want): check(name, all(tuple(map(str, got[n][2:5])) == w for n, w in want.items()), str({n: got[n][2:5] for n, w in want.items() if tuple(map(str, got[n][2:5])) != w}))
by_hand('nine streets by hand, without the Land Registry', T, {'Northcott': ('1972', '1973', 'A'), 'Queens Pine': ('1970', '1979', 'B'), 'Pyegrove Chase': ('1985', '1989', 'C'), 'Merlewood': ('1960', '1969', 'C'), 'Peacock Lane': ('', '', ''), 'Bagshot Road': ('', '', ''), 'All Saints Rise': ('', '', ''), 'Moordale Avenue': ('1950', '1959', 'B'), 'Longmoors': ('', '', '')})
y = lambda s, b, a='', z='', n='0', p='Bracknell': dict(street=s, place=p, parish=p, built=b, new_first=a, new_last=z, new_homes=n, homes_sold='50')
Y = [y('Longmoors', 'before 1995'), y('Seddon Hill', 'since 1995', '1996', '1998', '40'), y('All Saints Rise', 'about 1995', '1995', '1996', '12', 'Warfield'), y('Blamire Drive', 'before 1995'), y('Maize Lane', 'older, with new homes', '2001', '2002', '4', 'Warfield'), y('London Road', 'since 1995', '2001', '2003', '9', 'Binfield'),
     y('London Road', 'before 1995'), y('Barn Owl Drive', 'before 1995'), y('Phoenix Rise', 'since 1995', '1999', '1999', '18', 'Crowthorne'), y('Nowhere Street', 'before 1995')]
got = A.table(streets, facts, Y); U = {l[0]: l for l in got}
by_hand('nine more with a made-up table of it', U, {'Longmoors': ('1951', '1959', 'C'), 'Seddon Hill': ('1996', '1998', 'A'), 'All Saints Rise': ('', '1996', 'A'), 'Blamire Drive': ('1991', '1994', 'C'), 'Maize Lane': ('', '1994', 'B'), 'Barn Owl Drive': ('', '1994', 'B'), 'Northcott': ('1972', '1973', 'A'), 'Pheonix Rise': ('1999', '1999', 'A'), 'Nowhere Street': ('', '1994', 'B')})
check('a road through two places has a line for each', sorted(l[1:4] for l in got if l[0] == 'London Road') == [['Binfield', '2001', '2003'], ['Bracknell', '', '1994']])
if years:
    # what the documents say against what was really sold as new
    sold = collections.defaultdict(list); [sold[A.key(q['street'])].append(q) for q in years]; good = []; off = []
    def agrees(a, b, q):
        k, n = int(q['new_homes']), int(q['homes_sold'])
        if a >= 1995: return q['built'] in ('since 1995', 'about 1995') and int(q['new_first']) <= b + 1 and int(q['new_last']) >= a
        if b < 1994: return k < .6 * n
        return q['built'] != 'since 1995' or int(q['new_first']) <= b + 1
    for f in named:
        for q in sold.get(A.key(f['name']), []):
            if f['from'] and f['to'] and len(sold[A.key(f['name'])]) == 1: (good if agrees(int(f['from']), int(f['to']), q) else off).append('%s: %s to %s, but %s, %s of %s new, %s to %s' % (f['name'], f['from'], f['to'], q['built'], q['new_homes'], q['homes_sold'], q['new_first'], q['new_last']))
    check('streets that a document dates, against the Land Registry', len(off) <= .15 * len(good), '%d agree, %d do not' % (len(good), len(off))); [print('      ' + o) for o in off]
    for h in (f for f in facts if f['kind'] == 'neighbourhood' and f['from']):
        L = [q for n, p in streets.items() if p == [h['place']] and A.key(n) not in {A.key(f['name']) for f in named} for q in sold.get(A.key(n), [])]; g = sum(agrees(int(h['from']), int(h['to']), q) for q in L); print('      %-20s %s to %s: %3d of %3d streets fit' % (h['place'], h['from'], h['to'], g, len(L)))
old = A.read('street_ages.csv'); fresh = A.main(); new = A.read('street_ages.csv'); check('street_ages.csv is the one these files make', old == new, '%d lines' % len(new))
ans = A.read('ANSWERS_2.csv'); text = open(os.path.join(A.HERE, 'ANSWERS_2.csv'), encoding='utf-8').read()
check('ANSWERS_2.csv: the rows left open, 50 words at most, a mark and an address each', [int(r['row']) for r in ans] == [13, 14] + list(range(16, 25)) and list(ans[0]) == ['row', 'answer', 'sure', 'source_date', 'source_link'] and all(len(r['answer'].split()) <= 50 and r['sure'] in ('yes', 'likely', 'part', "couldn't find") and r['source_link'].startswith('https://') for r in ans))
check('no postcode in any of the lists', not any(re.search(r'\b(RG|SL)\d{1,2} ?\d[A-Z]{2}\b', open(os.path.join(A.HERE, n), encoding='utf-8').read(), re.I) for n in ('ANSWERS_2.csv', 'street_ages.csv', 'street_years.csv', 'ages_from_documents.csv')))
print('\nall right' if not bad else '\n%d WRONG' % bad); sys.exit(bool(bad))
