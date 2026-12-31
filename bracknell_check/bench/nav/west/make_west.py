"""Both halves of the town for the sat-nav, the car's stops and the walkers' map (job 33).   python3 make_west.py [folder for the working copy]

The scripts are the ones that are there, unchanged: ../nav, ../satnav and ../buses are copied into a working folder, the roads and paths there are joined with those of the west, and then route_r1.build, walk_route_r2.build,
car_stops.py, place_facts_r2.py and sentences_r2.py run in the copy.  What they write comes here, under the names the game knows (in brackets: what it was made by before):
  roads.json.gz (satnav), route.bin (nav), car_stops.json (nav), paths.json.gz and walk_r2.bin (satnav), place_facts_r3.json (place_facts_r2.json), sentences_r3.json (sentences_r2.json), new_names.txt (the pieces sentences_r2.json didn't have)"""
import gzip, json, os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); BENCH = os.path.join(HERE, '..', '..')
def read(f): return json.load(gzip.open(f, 'rt', encoding='utf-8'))
def write(J, f):
    with open(f, 'wb') as h, gzip.GzipFile(filename='', mode='wb', fileobj=h, mtime=0, compresslevel=9) as z: z.write(json.dumps(J, ensure_ascii=False, separators=(',', ':')).encode('utf-8'))          # (mtime 0: the same input gives the same file to the byte)
def copy(to):
    """a working copy with the joined roads and paths; the maps made anew"""
    if os.path.exists(to): shutil.rmtree(to)
    for d in ('nav', 'satnav', 'buses'): shutil.copytree(os.path.join(BENCH, d), os.path.join(to, 'bench', d), ignore=shutil.ignore_patterns('west', '*.png', '__pycache__', 'walk.bin'))
    os.makedirs(os.path.join(to, 'bench', 'sound', 'sound2')); shutil.copy(os.path.join(BENCH, 'sound', 'sound2', 'trains.bin'), os.path.join(to, 'bench', 'sound', 'sound2')); shutil.copytree(os.path.join(BENCH, '..', 'round2'), os.path.join(to, 'round2'), ignore=shutil.ignore_patterns('__pycache__'))
    for old, west in (('roads.json.gz', 'roads_west.json.gz'), ('paths.json.gz', 'paths_west.json.gz')):
        A, B = read(os.path.join(BENCH, 'satnav', old)), read(os.path.join(HERE, west)); have = {w['id'] for w in A['ways']}; twice = [w['id'] for w in B['ways'] if w['id'] in have]; assert not twice, (old, 'in both halves', twice[:5])
        write(dict(what=A['what'] + ' + ' + B['what'], ways=A['ways'] + B['ways']), os.path.join(to, 'bench', 'satnav', old)); print('%s: %d and %d ways' % (old, len(A['ways']), len(B['ways'])))
    code = "import sys; sys.path[:0] = ['.', '../nav']\nimport route_r1 as R, walk_route_r2 as W\nR.build('roads.json.gz', '../nav/route.bin'); W.build('paths.json.gz', 'walk_r2.bin', 'roads.json.gz')"
    subprocess.run([sys.executable, '-c', code], cwd=os.path.join(to, 'bench', 'satnav'), check=True); return to
def main(to):
    copy(to); run = lambda d, *a: subprocess.run([sys.executable, *a], cwd=os.path.join(to, 'bench', d), check=True)
    run('nav', 'car_stops.py'); run('satnav', 'place_facts_r2.py'); run('satnav', 'sentences_r2.py'); b = os.path.join(to, 'bench')
    for f, n in (('satnav/roads.json.gz', None), ('satnav/paths.json.gz', None), ('nav/route.bin', None), ('nav/car_stops.json', None), ('satnav/walk_r2.bin', None), ('satnav/place_facts_r2.json', 'place_facts_r3.json'), ('satnav/sentences_r2.json', 'sentences_r3.json')): shutil.copy(os.path.join(b, f), os.path.join(HERE, n or os.path.basename(f)))
    old = json.load(open(os.path.join(BENCH, 'satnav', 'sentences_r2.json'), encoding='utf-8'))['pieces']; new = json.load(open(os.path.join(HERE, 'sentences_r3.json'), encoding='utf-8'))['pieces']; more = [p for p in new if p not in set(old)]
    with open(os.path.join(HERE, 'new_names.txt'), 'w', encoding='utf-8', newline='\n') as f: f.write('\n'.join(more) + '\n')
    print('sentences_r3.json: %d pieces, %d of them new, %d of sentences_r2.json no longer there: %s' % (len(new), len(more), len(set(old) - set(new)), sorted(set(old) - set(new))[:10]))
    for f in sorted(os.listdir(HERE)): print('   %-22s %8.1f kB' % (f, os.path.getsize(os.path.join(HERE, f)) / 1000))
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(tempfile.gettempdir(), 'west_work'))
