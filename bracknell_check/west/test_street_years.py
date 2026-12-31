"""python3 test_street_years.py [area.csv.gz]: makes up towns whose streets, years and houses it knows, writes them the way the Land Registry does, and compares.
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
             ('CROWTHORNE', '', 'WOKINGHAM', 'RG45 6', 'Crowthorne'), ('WINDSOR', 'WINKFIELD', 'BRACKNELL FOREST', 'SL4 4', 'Winkfield'), ('ASCOT', '', 'BRACKNELL FOREST', 'SL5 8', 'North Ascot')]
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
        if t['sales'] < 3 or t['homes'] < 3: continue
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
        text = open(out, encoding='utf-8').read(); got = {(r['street'].upper(), r['place']): [r[c] for c in S.HEAD[4:14]] for r in csv.DictReader(text.splitlines())}; want = expected(truth)
        streets += len(want); sales += len(rows)
        for k in set(want) | set(got):
            if want.get(k) != got.get(k): wrong += 1; example = example or 'seed %d %s: %s, not %s' % (seed, k, got.get(k), want.get(k))
        hidden &= not re.search(r'\b[A-Z]{2}\d{1,2} \d[A-Z]{2}\b|\b\d{5,}\b|\{', text) and all(int(r['sales']) >= 3 for r in csv.DictReader(text.splitlines()))
    check('40 made-up towns: every street, year, number and share as they were made up', wrong == 0, '%d streets, %d sales, %d wrong %s' % (streets, sales, wrong, example))
    check('no postcode, no price, no id, no street with fewer than 3 sales in what is written', hidden)
    check('the head has only the columns that were asked for', S.HEAD == ['street', 'place', 'parish', 'map_name', 'new_first', 'new_middle', 'new_last', 'new_homes', 'homes_sold', 'sales', 'detached', 'semi_detached', 'terraced', 'flats', 'built'])
    R = random.Random(9); rows = [sale(R, '1999-01-0%d' % d, 'RG12 0AA', 'T', 'N', str(d), '', "QUEENS PINE", '', 'BRACKNELL', 'BRACKNELL FOREST') for d in (1, 2, 3)]
    check("QUEENS PINE finds the map's name; Saint, dots and apostrophes don't matter", S.table(rows)[0][0][3] == S.map_names()[S.plain('Queens Pine')] and S.plain("Saint Mark's Rd.") == S.plain('ST MARKS RD'))
    rows = [sale(R, '%d-01-01' % (1996 + i % 9), p, 'D', 'N', str(i), '', 'LONDON ROAD', l, 'BRACKNELL', 'BRACKNELL FOREST') for i, (p, l) in enumerate([('RG12 2AA', '')] * 9 + [('RG42 4AA', 'BINFIELD')] * 6 + [('RG42 4AB', '')] * 3)]
    check('one road through two places gives two lines, though not every sale names the place', [l[1:2] + l[9:10] for l in S.table(rows)[0]] == [['Binfield', 9], ['Bracknell', 9]])
    rows = [sale(R, '%d-01-01' % (1996 + i), 'RG12 2AA', 'D', 'N', str(i), '', 'LONDON ROAD', 'WINKFIELD' if i == 4 else '', 'BRACKNELL', 'BRACKNELL FOREST') for i in range(10)]
    check('one sale with an odd place among ten does not move the street', [l[1:2] + l[9:10] for l in S.table(rows)[0]] == [['Bracknell', 10]])
    # quirks that the real files have (seen on 31 December 2026)
    go = lambda rows: [l[:3] + l[4:10] + l[14:] for l in S.table([r for r in rows if S.wanted(r)], {})[0]]; many = lambda n, *a, **k: [sale(R, '%d-01-01' % (1996 + i), a[0], 'D', 'N', str(i), '', *a[1:]) for i in range(n)]
    check('Bristol and Reading with the district Bracknell Forest stay out', go(many(5, 'BS4 4AA', 'WELLS ROAD', '', 'BRISTOL', 'BRACKNELL FOREST') + many(5, 'RG6 4AA', 'WELLS ROAD', 'LOWER EARLEY', 'READING', 'BRACKNELL FOREST')) == [])
    check('a street of the next borough stays out, though two sales say Bracknell Forest', go(many(9, 'RG42 6AA', 'HILL TOP', 'WARFIELD', 'BRACKNELL', 'WINDSOR AND MAIDENHEAD') + many(2, 'RG42 6AA', 'HILL TOP', 'WARFIELD', 'BRACKNELL', 'BRACKNELL FOREST')) == [])
    check('a street of ours keeps the sales that name a wrong district', go(many(4, 'RG12 9AA', 'NEW RIDE', '', 'BRACKNELL', 'WOKINGHAM') + many(6, 'RG12 9AB', 'NEW RIDE', '', 'BRACKNELL', 'BRACKNELL FOREST')) == [['New Ride', 'Bracknell', 'Bracknell', '', '', '', 0, 10, 10, 'before 1995']])
    check('a sale without a postcode goes with its street', [l[1] for l in S.table([r for r in many(5, 'RG42 4AA', 'OLD RIDE', 'BINFIELD', 'BRACKNELL', 'BRACKNELL FOREST') + many(1, '', 'OLD RIDE', '', 'BRACKNELL', 'BRACKNELL FOREST') if S.wanted(r)], {})[0]] == ['Binfield'])
    check('the edge of the borough: Ascot is North Ascot in Winkfield, Wokingham is Bracknell, a hamlet has its parish', [l[1:3] for l in go(many(4, 'SL5 8AA', 'A LANE', '', 'ASCOT', 'BRACKNELL FOREST') + many(4, 'RG40 3AA', 'B LANE', 'WOKINGHAM', 'WOKINGHAM', 'BRACKNELL FOREST') + many(4, 'RG42 6AA', 'C LANE', 'NEWELL GREEN', 'BRACKNELL', 'BRACKNELL FOREST'))] == [['Bracknell', 'Bracknell'], ['Newell Green', 'Warfield'], ['North Ascot', 'Winkfield']])
    check('"Land associated with" is no street; two homes sold six times are no street either', go(many(5, 'RG12 7AA', 'LAND ASSOCIATED WITH', '', 'BRACKNELL', 'BRACKNELL FOREST') + many(2, 'RG12 7AA', 'E LANE', '', 'BRACKNELL', 'BRACKNELL FOREST') * 3) == [])
    new = lambda *ys: [sale(R, '%d-01-01' % y, 'RG42 3AA', 'D', 'Y' if n else 'N', str(i), '', 'F LANE', 'WARFIELD', 'BRACKNELL', 'BRACKNELL FOREST') for i, (y, n) in enumerate(ys)]
    check('about 1995, since 1995, older with new homes', [go(new(*x))[0][-1] for x in ([(1995, 1), (1996, 1), (2001, 0), (2002, 0), (2003, 0)], [(1996, 1), (1997, 1), (2001, 0)], [(2010, 1), (2001, 0), (2002, 0), (2003, 0)], [(1995, 1)] + [(2001, 0)] * 11, [(1995, 1), (1995, 1), (2004, 1), (1999, 0)])] == ['about 1995', 'since 1995', 'older, with new homes', 'older, with new homes', 'since 1995'])
    try: S.get(os.path.join(S.HERE, 'data')); check('the raw rows may not be kept inside the repository', False)
    except SystemExit: check('the raw rows may not be kept inside the repository', not os.path.exists(os.path.join(S.HERE, 'data')))
if len(sys.argv) > 1:          # the real rows: every street that has one line only, counted once more in the plainest way, by its name
    raw = {}; lines = list(csv.DictReader(open(os.path.join(S.HERE, 'street_years.csv'), encoding='utf-8'))); names = [l['street'].upper() for l in lines]; wrong = []; n = 0
    for r in S.rows_of(sys.argv[1]): raw.setdefault(r[9], []).append(r)
    for l in lines:
        q = [r for r in raw.get(l['street'].upper(), []) if r[4] != 'O']
        if names.count(l['street'].upper()) > 1 or not q: continue
        n += 1; first = {}
        for r in sorted(q, key=lambda r: r[2]):
            if r[5] == 'Y': first.setdefault((r[3], r[7], r[8]), r[2][:4])
        y = sorted(first.values()); got = [l[c] for c in ('new_first', 'new_last', 'new_homes', 'sales', 'flats')]; want = [y[0] if y else '', y[-1] if y else '', str(len(y)), str(len(q)), '%d%%' % round(100 * sum(r[4] == 'F' for r in q) / len(q))]
        if got != want: wrong.append((l['street'], l['place'], got, want))
    check('street_years.csv against the real rows, counted again by name', len(wrong) <= n * .02, '%d streets, %d not the same %s' % (n, len(wrong), wrong[:12]))
print('\nall right' if not bad else '\n%d WRONG' % bad); sys.exit(bool(bad))
