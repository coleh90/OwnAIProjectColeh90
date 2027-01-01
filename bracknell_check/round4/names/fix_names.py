"""Puts eight street names right that OpenStreetMap misspells (job 36).  Python 3.11, standard library only.

    python fix_names.py FILE [FILE or FOLDER ...]                  only says what is wrong in them
    python fix_names.py FILE [FILE or FOLDER ...] --to NEW_FOLDER   writes the files that change into that folder, under the same names
    python fix_names.py FILE [FILE or FOLDER ...] --here            puts them right where they are; the old file stays beside it as name_before_names.ext

Any .json, .csv, .txt, .md, .gz with one of these inside, and our own route.bin and walk_r2.bin.  Scripts (.py) are left alone.  Only these names change, letter for letter: spaces, line ends, order and everything else stay.
Before anything is written it is read again and compared; a file that would get the same key twice, or that can't be read afterwards, is left as it is, and that is said."""
import argparse, csv, gzip, io, json, os, re, struct, sys
NAMES = {'Pheonix Rise': 'Phoenix Rise', 'Beverly Road': 'Beverley Road', 'Cook Rise': 'Cooke Rise', 'Deacon Groove': 'Deacon Grove', 'Ferard Coner': 'Ferard Corner', 'Littlewodd Place': 'Littlewood Place', 'Holyhook Close': 'Hollyhook Close', 'Lambourne Grove': 'Lambourn Grove'}
KINDS = ('.json', '.csv', '.txt', '.md', '.gz', '.bin'); LOOK = {k.lower().encode(): v.encode() for k, v in NAMES.items()}
WORD = re.compile(rb'(?<![A-Za-z])(' + b'|'.join(re.escape(k.encode()) for k in NAMES) + rb')(?![A-Za-z])', re.I)
def like(old, new):
    """the new name in the same dress: COOK RISE, cook rise or Cook Rise"""
    return new.upper() if old.isupper() else new.lower() if old.islower() else new
def mend(b, seen=None):
    def f(m):
        if seen is not None: seen[LOOK[m[1].lower()].decode()] = seen.get(LOOK[m[1].lower()].decode(), 0) + 1
        return like(m[1], LOOK[m[1].lower()])
    return WORD.sub(f, b)
class Twice(Exception): pass
def _pairs(p):
    d = dict(p)
    if len(d) != len(p): raise Twice(', '.join(sorted({repr(k) for i, (k, _) in enumerate(p) if k in [q[0] for q in p[:i]]})))
    return d
def _text(o):
    """the same thing with the names put right, for comparing"""
    if isinstance(o, str): return mend(o.encode()).decode()
    if isinstance(o, dict): return {_text(k): _text(v) for k, v in o.items()}
    return [_text(v) for v in o] if isinstance(o, list) else o
def _is_json(b):
    if b.lstrip(b'\xef\xbb\xbf \r\n\t')[:1] not in (b'{', b'['): return False
    try: json.loads(b.decode('utf-8-sig')); return True
    except (ValueError, UnicodeDecodeError): return False
def inner(b, name, seen):
    """contents -> the contents put right; raises if that would spoil them"""
    if b[:2] == b'\x1f\x8b': return gzip.compress(inner(gzip.decompress(b), name[:-3] if name.endswith('.gz') else name, seen), 9, mtime=0) if WORD.search(gzip.decompress(b)) else b
    if name.endswith('.bin'): return route(b, seen)
    new = mend(b, seen)
    if new == b: return b
    if _is_json(b):
        old = json.loads(b.decode('utf-8-sig')); got = json.loads(new.decode('utf-8-sig'), object_pairs_hook=_pairs)
        if got != _text(old): raise ValueError('reads differently afterwards')
    elif name.endswith('.csv'):
        A, B = (list(csv.reader(io.StringIO(q.decode('utf-8-sig'), newline=''))) for q in (b, new))
        if [[_text(c) for c in r] for r in A] != B: raise ValueError('reads differently afterwards')
    return new
def route(b, seen):
    """route.bin and walk_r2.bin: five letters and a line end, the length of a head, the head {names: length of the list of names, ...}, that list, numbers"""
    if b[:6] not in (b'BKRT1\n', b'BKWK2\n'): raise ValueError('not one of our route files')
    n = struct.unpack('<I', b[6:10])[0]; old = b[10:10 + n]; head = json.loads(old); a = 10 + n; text = b[a:a + head['names']]; names = json.loads(text); new = mend(text, seen)
    if new == text: return b
    if json.loads(new) != _text(names): raise ValueError('reads differently afterwards')
    again = {k: len(new) if k == 'names' else v for k, v in head.items()}; h = json.dumps(again).encode()
    if json.dumps(head).encode() != old: raise ValueError('its head has another form')
    return b[:6] + struct.pack('<I', len(h)) + h + new + b[a + len(text):]
def files(P):
    for p in P:
        if os.path.isdir(p):
            for d, _, F in os.walk(p): yield from (os.path.join(d, f) for f in sorted(F) if f.lower().endswith(KINDS) and '_before_names' not in f)
        else: yield p
def main(argv=None):
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); q.add_argument('files', nargs='+'); g = q.add_mutually_exclusive_group(); g.add_argument('--to'); g.add_argument('--here', action='store_true'); a = q.parse_args(argv); done = bad = 0
    for p in files(a.files):
        seen = {}
        try: b = open(p, 'rb').read(); new = inner(b, os.path.basename(p).lower(), seen)
        except Twice as e: print('LEFT ALONE  %s: it has the right name already beside the wrong one, as a key: %s' % (p, e)); bad += 1; continue
        except (OSError, ValueError, EOFError) as e:
            if os.path.isdir(a.files[0]) and str(e) == 'not one of our route files': continue          # (some other .bin in a folder)
            print('LEFT ALONE  %s: %s' % (p, e)); bad += 1; continue
        if new == b: continue
        done += 1; print('%s  %s' % (p, ', '.join('%s %d' % z for z in sorted(seen.items()))))
        if a.to:
            t = os.path.join(a.to, os.path.basename(p))
            if os.path.exists(t) and open(t, 'rb').read() != new: print('   NOT WRITTEN: there is another %s already' % t); bad += 1; continue
            os.makedirs(a.to, exist_ok=True); open(t, 'wb').write(new)
        elif a.here:
            r, e = os.path.splitext(p); r, e = (os.path.splitext(r)[0], os.path.splitext(r)[1] + e) if e == '.gz' else (r, e); old = r + '_before_names' + e
            if not os.path.exists(old): open(old, 'wb').write(b)
            open(p + '.new', 'wb').write(new); os.replace(p + '.new', p)
    print('%d file%s %s%s' % (done, '' if done == 1 else 's', 'written' if a.to else 'put right' if a.here else 'to put right', ', %d left alone' % bad if bad else '')); return 1 if bad else 0
if __name__ == '__main__': sys.exit(main())
