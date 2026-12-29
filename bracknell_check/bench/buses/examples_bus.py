"""python3 examples_bus.py > EXAMPLES_BUS.md"""
import json
import bus_r1 as B
B.load(); P = {p['name']: p for p in json.load(open('../satnav/places.json', encoding='utf-8'))}
T = [('Crown Wood shops, the bus stop', 'Bus station', '08:00'), ('Crown Wood shops, the bus stop', 'Bus station', '12:30'), ('Crown Wood shops, the bus stop', 'Bus station', '17:15'),
     ('Bracknell station', 'Garth Hill College', '08:10'), ('Meadow Vale Primary School', 'M&S, The Lexicon', '10:00'), ('Bus station', "Sainsbury's", '13:00'),
     ('The Golden Retriever', 'Bus station', '07:30'), ('Garth Hill College', 'Crown Wood shops, the bus stop', '15:20'), ('Bus station', 'Tesco, Martins Heron', '18:00'), ('Bus station', 'The Look Out', '11:00')]
print('# Which bus to take: ten trips (bus_r1, one recorded weekday)\n')
print('Made by `python3 examples_bus.py`. "leaves" and "off at" are the times the buses really ran that day. Walking uses walk_route_r1 (1.35 m/s).\n')
for a, b, t in T:
    r = B.trip((P[a]['east'], P[a]['north']), (P[b]['east'], P[b]['north']), int(t[:2]) * 3600 + int(t[3:]) * 60)
    print('## %s → %s, at %s\n' % (a, b, t)); [print('- ' + s) for s in B.words(r)]; print()
h, m = B.join_report(); print('## Stops that could not be joined by name\n\n%s: %s' % (h, ', '.join('%s (%d candidates)' % q for q in m)))
