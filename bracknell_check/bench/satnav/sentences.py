"""Writes sentences.json: every piece the voice can need.   python3 sentences.py"""
import json
import os

import route_r1
import voice_r1 as V


def pieces():
    out = [d[1] for d in V.DISTANCES]
    out += list(V.DIRECTIONS.values()) + list(V.EXITS) + [V.AROUND, V.ONTO, V.THEN, V.COMING, V.ARRIVED]
    names = {V.spoken(route_r1.label(w['tags'])) for w in V._ways()}
    return out + sorted(names - {''} - set(out))


if __name__ == '__main__':
    p = pieces()
    with open(os.path.join(V.HERE, 'sentences.json'), 'w', encoding='utf-8') as f:
        json.dump({'count': len(p), 'pieces': p}, f, indent=0, ensure_ascii=False)
    print('%d pieces' % len(p))
