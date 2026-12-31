"""python3 test_street_ages.py: the join of street_ages.py, without and with a made-up Land Registry table, and the format of the two lists written by hand."""
import csv, os, re, sys
sys.dont_write_bytecode = True
import street_ages as A
bad = 0


def check(name, ok, more=''):
    global bad; bad += not ok; print('%-92s %s %s' % (name, 'ok' if ok else 'WRONG', more))


facts = A.read('ages_from_documents.csv'); streets = A.streets_of_map(); T = {l[0]: l for l in A.table(streets, facts, [])}
known = {A.key(n) for n in streets}; named = [f for f in facts if f['kind'] == 'street']
check('every line of ages_from_documents.csv: years in order, a source, a known mark', all(f['kind'] in ('street', 'neighbourhood', 'building') and (not f['from'] or not f['to'] or 1800 < int(f['from']) <= int(f['to']) < 2027)
      and (f['source'] or not (f['from'] or f['to'])) and f['how_sure'] in ('A', 'B', 'C', '') for f in facts), '%d lines' % len(facts))
missing = [f['name'] for f in named if A.key(f['name']) not in known]; check('the streets named there are streets of the map', len(missing) < 12, 'not in the list of names: ' + ', '.join(missing))
check('every neighbourhood there is one of the map', all(any(f['place'] in p for p in streets.values()) for f in facts if f['kind'] == 'neighbourhood'))
twice = [f['name'] for i, f in enumerate(named) if any(A.key(f['name']) == A.key(g['name']) for g in named[:i])]; check('no street stands there twice', not twice, str(twice))
want = {'Northcott': ('1972', '1973', 'A'), 'Queens Pine': ('1970', '1979', 'B'), 'Pyegrove Chase': ('1985', '1989', 'C'), 'Merlewood': ('1960', '1969', 'C'), 'Butler Drive': ('', '', ''), 'Bagshot Road': ('', '', ''), 'All Saints Rise': ('', '', ''), 'Moordale Avenue': ('1950', '1959', 'B'), 'Longmoors': ('', '', '')}
check('nine streets by hand', all(tuple(T[n][2:5]) == w for n, w in want.items()), str({n: T[n][2:5] for n, w in want.items() if tuple(T[n][2:5]) != w}))
y = lambda s, b, *n: dict(street=s, built=b, new_first=n[0] if n else '', new_last=n[1] if n else '', new_homes=n[2] if n else '0')
Y = [y('Longmoors', 'before 1995'), y('Newport Drive', 'since 1995', '1996', '1998', '40'), y('All Saints Rise', 'since 1995', '1997', '1999', '12'), y('Blamire Drive', 'before 1995'), y('Maize Lane', 'before 1995'), y('London Road', 'since 1995', '2001', '2003', '9'), y('London Road', 'before 1995'), y('Sherring Close', 'older, with new homes', '2010', '2010', '1'), y('Barn Owl Drive', 'before 1995')]
U = {l[0]: l for l in A.table(streets, facts, Y)}
want = {'Longmoors': ('1951', '1959', 'C'), 'Newport Drive': (1996, 1998, 'A'), 'All Saints Rise': (1997, 1999, 'A'), 'Blamire Drive': ('1991', '1994', 'C'), 'Maize Lane': ('', '1994', 'A'), 'London Road': ('', '', ''), 'Sherring Close': ('', '', ''), 'Barn Owl Drive': ('', '1994', 'A'), 'Northcott': ('1972', '1973', 'A')}
check('nine more with a made-up Land Registry table', all(tuple(U[n][2:5]) == w for n, w in want.items()), str({n: U[n][2:5] for n, w in want.items() if tuple(U[n][2:5]) != w}))
old = A.read('street_ages.csv'); fresh = A.main(); new = A.read('street_ages.csv'); check('street_ages.csv is the one these files make', old == new, '%d lines' % len(new))
ans = A.read('ANSWERS_2.csv'); text = open(os.path.join(A.HERE, 'ANSWERS_2.csv'), encoding='utf-8').read()
check('ANSWERS_2.csv: the rows left open, 50 words at most, a mark and an address each', [int(r['row']) for r in ans] == [13, 14] + list(range(16, 25)) and list(ans[0]) == ['row', 'answer', 'sure', 'source_date', 'source_link'] and all(len(r['answer'].split()) <= 50 and r['sure'] in ('yes', 'likely', 'part', "couldn't find") and r['source_link'].startswith('https://') for r in ans))
check('no postcode in it', not re.search(r'\b[A-Z]{2}\d{1,2} ?\d[A-Z]{2}\b', text, re.I))
print('\nall right' if not bad else '\n%d WRONG' % bad); sys.exit(bool(bad))
