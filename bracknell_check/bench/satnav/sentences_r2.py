"""Writes sentences_r2.json: every piece voice_r2 can need.   python3 sentences_r2.py"""
import json
import os

import route_r1
import voice_r1 as V1
import voice_r2 as V


def pieces():
    out = [d[1] for d in V.DISTANCES]
    out += list(V.DIRECTIONS.values()) + list(V.EXITS) + [V.AROUND, V.ONTO, V.ALONG, V.THEN, V.COMING, V.ARRIVED] + list(V.SIDES.values())
    names = {V.spoken(route_r1.label(w['tags'])) for w in V1._ways()}
    return out + sorted(names - {''} - set(out))


if __name__ == '__main__':
    p = pieces()
    with open(os.path.join(V1.HERE, 'sentences_r2.json'), 'w', encoding='utf-8') as f:
        json.dump({'count': len(p), 'pieces': p}, f, indent=0, ensure_ascii=False)
    old = set(json.load(open(os.path.join(V1.HERE, 'sentences.json'), encoding='utf-8'))['pieces'])
    print('%d pieces; new since sentences.json: %s; no longer used: %s' % (len(p), sorted(set(p) - old), sorted(old - set(p))))
