"""How old the streets are (job 28), from HM Land Registry's Price Paid Data. Python 3.11, standard library only.

    python3 street_years.py get FOLDER          fetches the yearly files (5 GB pass through, a few MB stay) and keeps the area's rows in FOLDER/area.csv.gz
    python3 street_years.py make FILE [FILE]    writes street_years.csv from area.csv.gz, or from any file in the price paid format (pp-complete.csv, a yearly file)

FOLDER must lie outside this repository: area.csv.gz still has addresses and prices. street_years.csv has only totals for whole streets:
no house numbers, no postcodes, no prices, and no street with fewer than 3 sales or fewer than 3 homes sold.

Contains HM Land Registry data (c) Crown copyright and database right 2021. This data is licensed under the Open Government Licence v3.0.
(These are the words the Land Registry asks for, with the year they give: https://www.gov.uk/government/statistical-data-sets/price-paid-data-downloads)

`built`: before 1995 (no home sold as new since), about 1995 (still being sold as new in 1995 to 1998: the list begins in 1995, so the street may have begun a few years earlier),
since 1995 (at least 60 % of the homes sold were sold as new, new_first to new_last), or older, with new homes.

Columns of the price paid files, which have no heading:
0 id, 1 price, 2 date, 3 postcode, 4 type (D S T F O), 5 new (Y N), 6 tenure, 7 house, 8 flat, 9 street, 10 locality, 11 post town, 12 district, 13 county, 14 category (A B), 15 status (A C D)
"""
import collections, csv, gzip, json, os, re, sys, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
HOST = 'https://price-paid-data.publicdata.landregistry.gov.uk/pp-%d.csv'
YEARS = range(1995, 2027)
HEAD = ['street', 'place', 'parish', 'map_name', 'new_first', 'new_middle', 'new_last', 'new_homes', 'homes_sold', 'sales', 'detached', 'semi_detached', 'terraced', 'flats', 'built']


PARISH = dict(BRACKNELL='Bracknell', BINFIELD='Binfield', WARFIELD='Warfield', WINKFIELD='Winkfield', CROWTHORNE='Crowthorne')          # the five that were asked for; and the hamlets that belong to them:
PARISH.update({k: 'Warfield' for k in ('HAYLEY GREEN', 'NEWELL GREEN', 'MOSS END', 'NUPTOWN', 'WEST END')}); PARISH.update({k: 'Winkfield' for k in ('WINKFIELD ROW', 'NORTH ASCOT', 'CHAVEY DOWN', 'BROCK HILL', 'MAIDENS GREEN', 'CRANBOURNE')}); PARISH['AMEN CORNER'] = 'Binfield'
POST_TOWN = {'ASCOT': 'NORTH ASCOT', 'WINDSOR': 'WINKFIELD', 'WOKINGHAM': 'BRACKNELL'}          # the part of these post towns that lies in the borough
MOSTLY = {'RG12': 'BRACKNELL', 'RG42': 'BRACKNELL', 'RG45': 'CROWTHORNE'}


def wanted(r):
    """Bracknell, Binfield, Warfield, Winkfield and Crowthorne: the whole borough but Sandhurst, and the part of Crowthorne that belongs to Wokingham.
    The files have mistakes: sales in Bristol and Reading with the district Bracknell Forest, sales in Martins Heron with the district Wokingham. So the postcode decides: RG12, RG42 and RG45 always,
    RG40, SL4 and SL5 where the district is Bracknell Forest, others never (table() then drops the streets of RG12 and RG42 that lie mostly in the next borough)."""
    if len(r) < 14: return False
    out = r[3].split(' ')[0]; ours = r[12] == 'BRACKNELL FOREST'
    return out in MOSTLY or out in ('RG40', 'SL4', 'SL5') and ours or not out and ours and r[11] in ('BRACKNELL', 'CROWTHORNE', 'ASCOT', 'WINDSOR')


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
    """The files name a locality for some sales of a street and not for others. So: what most sales of the street there say, else what most of its postcode sector says, else the post town.
    Names that are no place of ours (an estate, another road) don't count. A sale without a postcode goes where most sales of its street are."""
    by_street, by_sector, n_street, n_sector = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter), collections.Counter(), collections.Counter()
    for r in rows:
        sec = r[3][:-2]; k = (r[9], r[11], sec); n_street[k] += 1; n_sector[r[11], sec] += 1
        if r[10] in PARISH and r[10] != r[11]: by_street[k][r[10]] += 1; by_sector[r[11], sec][r[10]] += 1
    def best(c, n):
        if c:
            name, k = min(c.items(), key=lambda x: (-x[1], x[0]))
            if 2 * k > n: return name
    out = {k: best(by_street[k], n_street[k]) or best(by_sector[k[1:]], n_sector[k[1:]]) or POST_TOWN.get(k[1], k[1] if k[1] in PARISH else 'BRACKNELL') for k in n_street}
    for k in n_street:
        same = [q for q in n_street if q[:2] == k[:2] and q[2]] if not k[2] else []
        if same: out[k] = out[max(same, key=lambda q: (n_street[q], q))]
    return out


def table(rows, names=None):
    """The rows of street_years.csv, and what was left out."""
    rows = [r for r in rows]; names = map_names() if names is None else names
    out = collections.Counter(); keep = []; mine = collections.defaultdict(lambda: [0, 0])
    for r in rows: mine[r[9], r[3][:-2]][r[12] == 'BRACKNELL FOREST'] += 1
    for r in rows:
        if not r[9].strip() or re.match(r'(LAND|PLOT|SITE) (ASSOCIATED|AT|ADJ|REAR|TO|OFF|ON|LYING)', r[9]): out['sales without a street'] += 1
        elif r[3].startswith(('RG12', 'RG42')) and mine[r[9], r[3][:-2]][0] >= mine[r[9], r[3][:-2]][1]: out['sales in streets of the next borough'] += 1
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
        years = sorted(s['new'].values()); k = len(years); h = len(s['homes'])
        if n < 3 or h < 3: out['streets with fewer than 3 sales or 3 homes'] += 1; continue          # one or two homes would be somebody's home, not a street
        built = 'before 1995' if not k else 'about 1995' if years[0] == 1995 and years[-1] <= 1998 and k >= .1 * h else 'since 1995' if k >= .6 * h else 'older, with new homes'
        lines.append([title(street), title(where), PARISH[where], names.get(plain(street), ''), years[0] if k else '', years[(k - 1) // 2] if k else '', years[-1] if k else '', k, h, n]
                     + ['%d%%' % round(100 * s['types'][t] / n) for t in 'DSTF'] + [built])
    lines.sort(key=lambda l: (l[1], l[0])); return lines, out


def make(paths, target=None):
    rows = [r for p in paths for r in rows_of(p)]; lines, out = table(rows); target = target or os.path.join(HERE, 'street_years.csv')
    with open(target, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(HEAD); w.writerows(lines)
    kinds = collections.Counter(l[-1] for l in lines); where = collections.Counter(l[2] for l in lines)
    print('%d sales, %d streets in %s' % (len(rows), len(lines), target)); print('  built:', dict(kinds)); print('  parishes:', dict(where.most_common())); print('  left out:', dict(out))
    print('  streets that the road data here know by name: %d' % sum(1 for l in lines if l[3]))
    return lines


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['get'] and len(a) == 2: get(a[1])
    elif a[:1] == ['make'] and len(a) > 1: make(a[1:])
    else: sys.exit(__doc__)
