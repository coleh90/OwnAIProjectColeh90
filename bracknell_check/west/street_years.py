"""How old the streets are (job 28), from HM Land Registry's Price Paid Data. Python 3.11, standard library only.

    python3 street_years.py get FOLDER          fetches the yearly files (5 GB pass through, a few MB stay) and keeps the area's rows in FOLDER/area.csv.gz
    python3 street_years.py make FILE [FILE]    writes street_years.csv from area.csv.gz, or from any file in the price paid format (pp-complete.csv, a yearly file)

FOLDER must lie outside this repository: area.csv.gz still has addresses and prices. street_years.csv has only totals for whole streets:
no house numbers, no postcodes, no prices, and no street with fewer than 3 sales.

Contains HM Land Registry data (c) Crown copyright and database right 2021. This data is licensed under the Open Government Licence v3.0.
(These are the words the Land Registry asks for, with the year they give: https://www.gov.uk/government/statistical-data-sets/price-paid-data-downloads)

Columns of the price paid files, which have no heading:
0 id, 1 price, 2 date, 3 postcode, 4 type (D S T F O), 5 new (Y N), 6 tenure, 7 house, 8 flat, 9 street, 10 locality, 11 post town, 12 district, 13 county, 14 category (A B), 15 status (A C D)
"""
import collections, csv, gzip, io, json, os, sys, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
HOST = 'https://price-paid-data.publicdata.landregistry.gov.uk/pp-%d.csv'
YEARS = range(1995, 2027)
HEAD = ['street', 'place', 'map_name', 'new_first', 'new_middle', 'new_last', 'new_homes', 'homes_sold', 'sales', 'detached', 'semi_detached', 'terraced', 'flats', 'built']


def wanted(r):
    """Bracknell, Binfield, Warfield, Winkfield and Crowthorne: the whole borough but Sandhurst, and the part of Crowthorne that belongs to Wokingham."""
    if len(r) < 14 or r[11] == 'SANDHURST' or r[3].startswith('GU'): return False
    return r[12] == 'BRACKNELL FOREST' or r[11] in ('BRACKNELL', 'CROWTHORNE')


def rows_of(path):
    f = gzip.open(path, 'rt', encoding='utf-8', newline='') if path.endswith('.gz') else open(path, encoding='utf-8', newline='')
    with f:
        for r in csv.reader(f):
            if wanted(r) and not (len(r) > 15 and r[15] == 'D'): yield r


def get(folder):
    folder = os.path.abspath(folder); repo = os.path.dirname(os.path.dirname(HERE))
    if os.path.commonpath([folder, repo]) == repo: sys.exit('Choose a folder outside the repository: the rows still have addresses and prices.')
    os.makedirs(folder, exist_ok=True); out = os.path.join(folder, 'area.csv.gz'); n = 0
    with gzip.open(out + '.part', 'wt', encoding='utf-8', newline='') as g:
        w = csv.writer(g, quoting=csv.QUOTE_ALL)
        for y in YEARS:
            k = seen = 0
            with urllib.request.urlopen(HOST % y, timeout=120) as web:
                for line in web:
                    seen += 1
                    if b'BRACKNELL' in line or b'CROWTHORNE' in line:
                        r = next(csv.reader([line.decode('utf-8')]))
                        if wanted(r): w.writerow(r); k += 1
            if not seen: sys.exit('%d: the file is empty' % y)
            n += k; print('%d: %d of %d sales' % (y, k, seen), flush=True)
    os.replace(out + '.part', out); print('%d sales in %s' % (n, out))


def plain(name):
    """One spelling for the Land Registry's QUEENS PINE and the map's Queen's Pine."""
    s = name.upper().replace("'", '').replace('\u2019', '').replace('.', '').replace('-', ' ').replace('&', 'AND').split()
    return ' '.join('ST' if w == 'SAINT' else w for w in s)


def title(s):
    small = {'OF', 'THE', 'AND', 'ON', 'IN', 'BY', 'AT', 'TO'}
    return ' '.join(w.lower() if i and w in small else w[:1] + w[1:].lower() for i, w in enumerate(s.split()))


def map_names():
    """The spelling of the streets in the road data here (it ends at E 484,900, so Binfield's west isn't in it)."""
    p = os.path.join(HERE, '..', 'bench', 'satnav', 'roads.json.gz'); d = {}
    if os.path.exists(p):
        with gzip.open(p, 'rt', encoding='utf-8') as f:
            for w in json.load(f)['ways']:
                n = w['tags'].get('name')
                if n: d.setdefault(plain(n), n)
    return d


def places(rows):
    """The files name a locality for some sales of a street and not for others. So: what most sales of the street there say, else what most of its postcode sector says, else the post town."""
    by_street, by_sector, n_street, n_sector = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter), collections.Counter(), collections.Counter()
    for r in rows:
        sec = r[3][:-2]; k = (r[9], r[11], sec); n_street[k] += 1; n_sector[r[11], sec] += 1
        if r[10] and r[10] != r[11] and r[10] != r[9]: by_street[k][r[10]] += 1; by_sector[r[11], sec][r[10]] += 1
    def best(c, n):
        if c:
            name, k = min(c.items(), key=lambda x: (-x[1], x[0]))
            if 2 * k > n: return name
    return {k: best(by_street[k], n_street[k]) or best(by_sector[k[1:]], n_sector[k[1:]]) or k[1] for k in n_street}


def table(rows, names=None):
    """The rows of street_years.csv, and what was left out."""
    rows = [r for r in rows]; names = map_names() if names is None else names
    out = collections.Counter(); keep = []
    for r in rows:
        if not r[9].strip(): out['sales without a street'] += 1
        elif r[4] not in 'DSTF': out['sales of shops, land and the like (type O)'] += 1
        else: keep.append(r)
    place = places(keep); st = collections.defaultdict(lambda: dict(types=collections.Counter(), homes=set(), new={}))
    for r in keep:
        s = st[r[9], place[r[9], r[11], r[3][:-2]]]; home = (r[3], r[7], r[8]); y = int(r[2][:4])
        s['types'][r[4]] += 1; s['homes'].add(home)
        if r[5] == 'Y': s['new'][home] = min(y, s['new'].get(home, 9999))          # a home counts as new once, the first time
    lines = []
    for (street, where), s in st.items():
        n = sum(s['types'].values())
        if n < 3: out['streets with fewer than 3 sales'] += 1; continue
        years = sorted(s['new'].values()); k = len(years); h = len(s['homes'])
        built = 'before 1995' if not k else 'since 1995' if k >= .6 * h else 'older, with new homes'
        lines.append([title(street), title(where), names.get(plain(street), ''), years[0] if k else '', years[(k - 1) // 2] if k else '', years[-1] if k else '', k, h, n]
                     + ['%d%%' % round(100 * s['types'][t] / n) for t in 'DSTF'] + [built])
    lines.sort(key=lambda l: (l[1], l[0])); return lines, out


def make(paths, target=None):
    rows = [r for p in paths for r in rows_of(p)]; lines, out = table(rows); target = target or os.path.join(HERE, 'street_years.csv')
    with open(target, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(HEAD); w.writerows(lines)
    kinds = collections.Counter(l[-1] for l in lines); where = collections.Counter(l[1] for l in lines)
    print('%d sales, %d streets in %s' % (len(rows), len(lines), target)); print('  built:', dict(kinds)); print('  places:', dict(where.most_common())); print('  left out:', dict(out))
    print('  streets that the road data here know by name: %d' % sum(1 for l in lines if l[2]))
    return lines


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['get'] and len(a) == 2: get(a[1])
    elif a[:1] == ['make'] and len(a) > 1: make(a[1:])
    else: sys.exit(__doc__)
