"""How old every street is, as far as anything here can say (job 28). Python 3.11, standard library only.

    python3 street_ages.py        writes street_ages.csv

It joins three things, the surest first:
1. street_years.csv: homes sold as new since 1995 (street_years.py makes it from the Land Registry's data). It dates the newer streets to the year and says of the others that they are older;
2. ages_from_documents.csv, the streets that a council, parish or other document names;
3. the same file's neighbourhoods, for streets that nothing names. A street belongs to the neighbourhood of its nearest bus stop (../10_street_names.md), so some are wrong.
   Neighbourhoods built at one go pass their age on; mixed ones (Priestwood, Bullbrook, Easthampstead) only to streets that the Land Registry shows as older than 1995.
A street that lies in several neighbourhoods inherits nothing. A road through several places has a line for each. Empty years mean: not known. They are no guess.

from, to: the years in which most of the street was built. Only `to`: it is older than that year, how much isn't known.
how_sure: A homes sold as new, or a year or a short span in a document; B a decade in a document, or "older than 1995" because the Land Registry knows no home sold as new there
(wrong for 3 to 9 in 100 streets: homes built for rent or shared ownership aren't marked as new); C Wikipedia alone, or taken over from the neighbourhood.
in_map: yes if the name stands in ../10_street_names.md (the road data there end at E 484,900, so Binfield's west is missing)
"""
import collections, csv, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
HEAD = ['street', 'place', 'from', 'to', 'how_sure', 'why', 'looks_like', 'source', 'in_map']
SPELT = {'PHEONIXRISE': 'PHOENIXRISE', 'BEVERLYROAD': 'BEVERLEYROAD', 'COOKRISE': 'COOKERISE', 'DEACONGROOVE': 'DEACONGROVE', 'FERARDCONER': 'FERARDCORNER', 'LITTLEWODDPLACE': 'LITTLEWOODPLACE', 'HOLYHOOKCLOSE': 'HOLLYHOOKCLOSE', 'LAMBOURNEGROVE': 'LAMBOURNGROVE'}          # the map's list -> the Land Registry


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


def line_of(name, places, lr, facts, hoods):
    """one line; lr: the Land Registry's line for this street and place, or None"""
    place = ', '.join(places) or (lr['place'] if lr else ''); hood = hoods.get(places[0]) if len(places) == 1 else None; look = facts[0]['looks_like'] if facts else ''; built = lr['built'] if lr else ''; new = ''
    if built == 'since 1995' and facts and facts[0]['to'] and int(facts[0]['to']) < 1995:          # both are right: the list knows only homes that were sold, and the old ones weren't
        f = facts[0]; return [f['place'], f['from'], f['to'], 'B', 'named: %s; besides %s new homes %s to %s' % (f['what_it_says'], lr['new_homes'], lr['new_first'], lr['new_last']), look, '%s %s, HM Land Registry' % (f['source'], f['page'])]
    if built == 'since 1995': return [place, lr['new_first'], lr['new_last'], 'A', '%s of %s homes sold since 1995 were new' % (lr['new_homes'], lr['homes_sold']), look or (hood['looks_like'] if hood and hood['passes_on'] == 'yes' else ''), 'HM Land Registry']
    if built == 'about 1995': return [place, '', lr['new_last'], 'A', 'still sold as new in 1995, when the list begins: %s homes until %s' % (lr['new_homes'], lr['new_last']), look, 'HM Land Registry']
    old = built in ('before 1995', 'older, with new homes'); clip = lambda y: '1994' if old and y and int(y) > 1994 else y
    if built == 'older, with new homes': new = '; %s new homes %s' % (lr['new_homes'], lr['new_first'] if lr['new_first'] == lr['new_last'] else '%s to %s' % (lr['new_first'], lr['new_last']))
    if facts and (not old or not facts[0]['from'] or int(facts[0]['from']) < 1995):
        f = facts[0]; to = clip(f['to']) or ('1994' if old else ''); return [f['place'], f['from'], to, f['how_sure'] or ('B' if old else ''), 'named: ' + f['what_it_says'] + new, f['looks_like'], ' '.join(x for x in (f['source'], f['page']) if x) or ('HM Land Registry' if old else '')]
    if hood and hood['from'] and (hood['passes_on'] == 'yes' or hood['passes_on'] == 'if older than 1995' and old) and not (old and int(hood['from']) > 1994):
        return [place, hood['from'], clip(hood['to']), 'C', 'taken over from %s: %s' % (places[0], hood['what_it_says']) + new, hood['looks_like'], ' '.join(x for x in (hood['source'], hood['page']) if x)]
    if old: return [place, '', '1994', 'B', 'no home sold as new since 1995' if not new else 'most homes older than 1995' + new, look, 'HM Land Registry']
    return [place, '', '', '', '', '', '']


def table(streets, facts, years):
    named = collections.defaultdict(list); hoods = {}; sold = collections.defaultdict(list); out = []; seen = set()
    for f in facts:
        if f['kind'] == 'street': named[key(f['name'])].append(f)
        elif f['kind'] == 'neighbourhood': hoods[f['place']] = f
    for y in years: sold[key(y['street'])].append(y)
    for name, places in streets.items():
        k = key(name); lr = sold.get(SPELT.get(k, k), []); seen.add(SPELT.get(k, k)); F = named.get(k, [])
        if len(lr) < 2: out.append([name] + line_of(name, places, lr[0] if lr else None, F, hoods) + ['yes'])
        else: out += [[name] + line_of(name, [], y, F if y['parish'] == 'Bracknell' else [], hoods) + ['yes'] for y in lr]
    for k, lr in sold.items():
        if k not in seen: out += [[y['street']] + line_of(y['street'], [], y, named.get(k, []), hoods) + [''] for y in lr]
    return sorted(out, key=lambda l: (l[0].upper(), l[1]))


def main():
    years = read('street_years.csv'); lines = table(streets_of_map(), read('ages_from_documents.csv'), years)
    with open(os.path.join(HERE, 'street_ages.csv'), 'w', encoding='utf-8', newline='') as f: w = csv.writer(f, lineterminator='\n'); w.writerow(HEAD); w.writerows(lines)
    for t, L in (('names of the map', [l for l in lines if l[8]]), ('streets beyond it', [l for l in lines if not l[8]])):
        c = collections.Counter('both years known' if l[2] and l[3] else 'only "older than"' if l[3] else 'not known' for l in L); print('%s: %d lines: %s; how sure: %s' % (t, len(L), dict(c), dict(sorted(collections.Counter(l[4] or 'none' for l in L).items()))))
    return lines


if __name__ == '__main__': main()
