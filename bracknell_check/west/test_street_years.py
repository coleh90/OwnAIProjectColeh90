"""python3 test_street_years.py: makes up towns whose streets, years and houses it knows, writes them the way the Land Registry does, and compares.
The expected table is worked out from the made-up streets, not from the sales, and without anything of street_years.py. No real address or price is in here."""
import csv, os, random, re, sys, tempfile
sys.dont_write_bytecode = True
import street_years as S
bad = 0


def check(name, ok, more=''):
    global bad; bad += not ok; print('%-86s %s %s' % (name, 'ok' if ok else 'WRONG', more))


def sale(R, date, post, typ, new, house, flat, street, loc, town, district, cat='A', status='A'):
    return ['{%032X}' % R.getrandbits(128), str(R.randrange(50, 900) * 1000), date + ' 00:00', post, typ, new, 'F', house, flat, street, loc, town, district, district, cat, status]


def town_of(seed, streets=160):
    """Streets with their truth: homes, each with its type, the year it was sold as new (or none) and its later sales."""
    R = random.Random(seed); rows = []; truth = {}; first = ['OAK', 'ELM', 'QUEENS', 'KINGS', 'ST MARYS', 'MILL', 'FOX', 'LARCH', 'HEATH', 'ABBEY']; last = ['CLOSE', 'WAY', 'ROAD', 'PINE', 'DRIVE', 'LANE', 'RIDE', 'GARDENS']
    areas = [('BRACKNELL', '', 'BRACKNELL FOREST', 'RG12 7', 'Bracknell'), ('BRACKNELL', 'BINFIELD', 'BRACKNELL FOREST', 'RG42 4', 'Binfield'), ('BRACKNELL', 'WARFIELD', 'BRACKNELL FOREST', 'RG42 3', 'Warfield'),
             ('CROWTHORNE', '', 'WOKINGHAM', 'RG45 6', 'Crowthorne'), ('WINDSOR', 'WINKFIELD', 'BRACKNELL FOREST', 'SL4 4', 'Winkfield')]
    names = ['%s %s%s' % (a, b, x) for a in first for b in last for x in ('', ' NORTH')]; R.shuffle(names); used = set()
    for i in range(streets):
        town, loc, district, sector, place = R.choice(areas); street = R.choice(names[:90])
        if (street, place) in used: continue
        used.add((street, place)); kind = R.choice(['old', 'old', 'new', 'mixed']); n = R.choice([1, 2, 3, 8, 25, 60]); y0 = R.randrange(1995, 2020); t = dict(D=0, S=0, T=0, F=0); new = []; sales = 0
        for h in range(n):
            typ = R.choice('DSTF'); post = '%s%s%s' % (sector, R.choice('ABDEFGH'), R.choice('JLNPQ')); house = str(h + 1); isnew = kind == 'new' or kind == 'mixed' and h < n * .3; dates = []
            if isnew: y = y0 + R.randrange(0, 6); new.append(y); dates.append((y, 'Y'))
            for _ in range(R.choice([0, 1, 1, 2, 4]) if isnew else R.choice([1, 1, 2, 4])): dates.append((R.randrange(dates[0][0] if isnew else 1995, 2027), 'N'))
            if isnew and R.random() < .05: dates.append((min(dates[0][0] + 1, 2026), 'Y'))                                     # sold twice as new
            for y, flag in dates:
                rows.append(sale(R, '%d-%02d-%02d' % (y, R.randrange(1, 13), R.randrange(1, 29)), post, typ, flag, house, '', street, loc if R.random() < .7 else '', town, district, R.choice('AAAB'))); t[typ] += 1; sales += 1
        truth[street, place] = dict(new=sorted(new), homes=n, sales=sales, types=t)
    # what mustn't count: Sandhurst, another town, a shop, land without a street, a sale taken back
    for _ in range(300):
        rows.append(sale(R, '2001-05-05', 'GU47 9AB', 'D', 'Y', '1', '', 'OAK CLOSE', 'OWLSMOOR', 'SANDHURST', 'BRACKNELL FOREST')); rows.append(sale(R, '2001-05-05', 'RG40 1AB', 'D', 'Y', '1', '', 'OAK CLOSE', '', 'WOKINGHAM', 'WOKINGHAM'))
        rows.append(sale(R, '2016-05-05', 'RG12 7AB', 'O', 'N', 'UNIT 1', '', 'OAK CLOSE', '', 'BRACKNELL', 'BRACKNELL FOREST', 'B')); rows.append(sale(R, '2016-05-05', 'RG12 7AB', 'D', 'N', 'THE LODGE', '', '', '', 'BRACKNELL', 'BRACKNELL FOREST'))
        rows.append(sale(R, '2016-05-05', 'RG12 7AB', 'D', 'Y', '1', '', 'OAK CLOSE', '', 'BRACKNELL', 'BRACKNELL FOREST', 'A', 'D'))
    R.shuffle(rows); return rows, truth


def expected(truth):
    out = {}
    for (street, place), t in truth.items():
        if t['sales'] < 3: continue
        y = t['new']; k = len(y)
        out[street, place] = [str(y[0]) if k else '', str(y[(k - 1) // 2]) if k else '', str(y[-1]) if k else '', str(k), str(t['homes']), str(t['sales'])] + ['%d%%' % round(100 * t['types'][c] / t['sales']) for c in 'DSTF']
    return out


with tempfile.TemporaryDirectory() as tmp:
    wrong = streets = sales = 0; example = ''; hidden = True
    for seed in range(1, 41):
        rows, truth = town_of(seed); a, b, out = os.path.join(tmp, 'a.csv'), os.path.join(tmp, 'b.csv'), os.path.join(tmp, 'out.csv')
        for p, part in ((a, rows[::2]), (b, rows[1::2])):
            with open(p, 'w', newline='', encoding='utf-8') as f: csv.writer(f, quoting=csv.QUOTE_ALL).writerows(part)
        so, sys.stdout = sys.stdout, open(os.devnull, 'w')
        try: S.make([a, b], out)
        finally: sys.stdout.close(); sys.stdout = so
        text = open(out, encoding='utf-8').read(); got = {(r['street'].upper(), r['place']): [r[c] for c in S.HEAD[3:13]] for r in csv.DictReader(text.splitlines())}; want = expected(truth)
        streets += len(want); sales += len(rows)
        for k in set(want) | set(got):
            if want.get(k) != got.get(k): wrong += 1; example = example or 'seed %d %s: %s, not %s' % (seed, k, got.get(k), want.get(k))
        hidden &= not re.search(r'\b[A-Z]{2}\d{1,2} \d[A-Z]{2}\b|\b\d{5,}\b|\{', text) and all(int(r['sales']) >= 3 for r in csv.DictReader(text.splitlines()))
    check('40 made-up towns: every street, year, number and share as they were made up', wrong == 0, '%d streets, %d sales, %d wrong %s' % (streets, sales, wrong, example))
    check('no postcode, no price, no id, no street with fewer than 3 sales in what is written', hidden)
    check('the head has only the columns that were asked for', S.HEAD == ['street', 'place', 'map_name', 'new_first', 'new_middle', 'new_last', 'new_homes', 'homes_sold', 'sales', 'detached', 'semi_detached', 'terraced', 'flats', 'built'])
    R = random.Random(9); rows = [sale(R, '1999-01-0%d' % d, 'RG12 0AA', 'T', 'N', str(d), '', "QUEENS PINE", '', 'BRACKNELL', 'BRACKNELL FOREST') for d in (1, 2, 3)]
    check("QUEENS PINE finds the map's name; Saint, dots and apostrophes don't matter", S.table(rows)[0][0][2] == S.map_names()[S.plain('Queens Pine')] and S.plain("Saint Mark's Rd.") == S.plain('ST MARKS RD'))
    rows = [sale(R, '%d-01-01' % (1996 + i % 9), p, 'D', 'N', str(i), '', 'LONDON ROAD', l, 'BRACKNELL', 'BRACKNELL FOREST') for i, (p, l) in enumerate([('RG12 2AA', '')] * 9 + [('RG42 4AA', 'BINFIELD')] * 6 + [('RG42 4AB', '')] * 3)]
    check('one road through two places gives two lines, though not every sale names the place', [l[1:2] + l[8:9] for l in S.table(rows)[0]] == [['Binfield', 9], ['Bracknell', 9]])
    rows = [sale(R, '%d-01-01' % (1996 + i), 'RG12 2AA', 'D', 'N', str(i), '', 'LONDON ROAD', 'WINKFIELD' if i == 4 else '', 'BRACKNELL', 'BRACKNELL FOREST') for i in range(10)]
    check('one sale with an odd place among ten does not move the street', [l[1:2] + l[8:9] for l in S.table(rows)[0]] == [['Bracknell', 10]])
    try: S.get(os.path.join(S.HERE, 'data')); check('the raw rows may not be kept inside the repository', False)
    except SystemExit: check('the raw rows may not be kept inside the repository', not os.path.exists(os.path.join(S.HERE, 'data')))
print('\nall right' if not bad else '\n%d WRONG' % bad); sys.exit(bool(bad))
