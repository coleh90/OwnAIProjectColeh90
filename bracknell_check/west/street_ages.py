"""How old every street of the map is, as far as anything here can say (job 28). Python 3.11, standard library only.

    python3 street_ages.py        writes street_ages.csv

It joins three things, the surest first:
1. street_years.csv, if it is there: homes sold as new since 1995 (street_years.py makes it from the Land Registry's data);
2. ages_from_documents.csv, the streets that a council, parish or other document names;
3. the same file's neighbourhoods, for streets that nothing names. A street belongs to the neighbourhood of its nearest bus stop (../10_street_names.md), so some are wrong.
   Neighbourhoods built at one go pass their age on; mixed ones (Priestwood, Bullbrook, Easthampstead) only to streets that the Land Registry shows as older than 1995.
A street that lies in several neighbourhoods inherits nothing. An empty line means: not found. It is no guess.

how_sure: A a year or a short span in a document, or the Land Registry; B a decade in a document; C Wikipedia alone, or taken over from the neighbourhood.
"""
import collections, csv, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
HEAD = ['street', 'place', 'from', 'to', 'how_sure', 'why', 'looks_like', 'source']


def key(name): return re.sub(r"[^A-Z0-9]", '', name.upper().replace('SAINT ', 'ST '))          # Flint Grove and Flintgrove, Queen's Pine and QUEENS PINE


def read(name, folder=HERE):
    p = os.path.join(folder, name)
    if not os.path.exists(p): return []
    with open(p, encoding='utf-8', newline='') as f: return list(csv.DictReader(f))


def streets_of_map(path=os.path.join(HERE, '..', '10_street_names.md')):
    """street -> its neighbourhoods. Ponds, 'section 3' and the like are no neighbourhoods."""
    out = collections.OrderedDict(); place = ''
    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line.startswith('## '): place = line[3:]; place = '' if re.match(r'\(|section |the (?!Parks)[a-z]', place) else place
            elif line and not line.startswith('#') and ';' in line or line and place and not line.startswith('#'):
                for n in line.split(';'):
                    if n.strip(): out.setdefault(n.strip(), set()).add(place)
    return {n: sorted(p for p in ps if p) for n, ps in out.items()}


def table(streets, facts, years):
    named = collections.defaultdict(list); hoods = {}; sold = collections.defaultdict(list); out = []
    for f in facts:
        if f['kind'] == 'street': named[key(f['name'])].append(f)
        elif f['kind'] == 'neighbourhood': hoods[f['place']] = f
    for y in years: sold[key(y['street'])].append(y)
    for name, places in sorted(streets.items()):
        k = key(name); lr = sold.get(k, []); built = {y['built'] for y in lr}; old = built == {'before 1995'}; place = ', '.join(places); hood = hoods.get(places[0]) if len(places) == 1 else None
        clip = lambda y: '1994' if old and y and int(y) > 1994 else y
        if built == {'since 1995'}:
            a, b = min(int(y['new_first']) for y in lr), max(int(y['new_last']) for y in lr)
            out.append([name, place, a, b, 'A', '%d homes sold as new' % sum(int(y['new_homes']) for y in lr), next((f['looks_like'] for f in named.get(k, [])), hood['looks_like'] if hood and hood['passes_on'] == 'yes' else ''), 'HM Land Registry']); continue
        if named.get(k):
            f = named[k][0]; out.append([name, f['place'], f['from'], clip(f['to']), f['how_sure'], 'named: ' + f['what_it_says'], f['looks_like'], ' '.join(x for x in (f['source'], f['page']) if x)]); continue
        if hood and hood['from'] and (hood['passes_on'] == 'yes' or hood['passes_on'] == 'if older than 1995' and old) and not (old and int(hood['from']) > 1994):
            out.append([name, place, hood['from'], clip(hood['to']), 'C', 'taken over from %s: %s' % (places[0], hood['what_it_says']), hood['looks_like'], ' '.join(x for x in (hood['source'], hood['page']) if x)]); continue
        if old: out.append([name, place, '', '1994', 'A', 'no home sold as new since 1995', '', 'HM Land Registry']); continue
        out.append([name, place, '', '', '', '', '', ''])
    return out


def main():
    lines = table(streets_of_map(), read('ages_from_documents.csv'), read('street_years.csv'))
    with open(os.path.join(HERE, 'street_ages.csv'), 'w', encoding='utf-8', newline='') as f: w = csv.writer(f, lineterminator='\n'); w.writerow(HEAD); w.writerows(lines)
    c = collections.Counter(l[4] or 'not found' for l in lines); print('%d names in the map: %s' % (len(lines), ', '.join('%s %d' % x for x in sorted(c.items()))), '| Land Registry table:', 'used' if read('street_years.csv') else 'not there yet')
    return lines


if __name__ == '__main__': main()
