"""python3 run_all.py [-j 4] [name ...]   every bench and test of the jobs as one table; last.json keeps the run before.
name: only the rows with this in their name.  "first": jobs 1 to 19 alone, as they were; "later": the others.  All of them: 16 to 23 minutes on two cores with -j 2.
Some tests have a limit in milliseconds, which a busy machine misses: what fails is run once more at the end, alone.
A row passes when its command ends with exit code 0 and (where given) its last lines contain the word it should.
Long tests run on a part of their trips here (marked 'part'); RESULTS.md of each job has the full run."""
import json, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(HERE, 'bench')
# name, folder, command, word in the last lines (or None), environment, timeout s
JOBS = [
    ('1 route (part: 5 starts)', 'satnav', 'python3 test_route.py 5', None, {}, 240),
    ('2 traffic compare', 'traffic', 'python3 compare.py traffic_r1.py traffic_fast.py', 'OK', {}, 300),
    ('2 traffic bench', 'traffic', 'python3 bench.py traffic_fast.py', None, {}, 300),
    ('3 cars fuzz (part: 300)', 'cars', 'python3 fuzz.py 300', None, {'DRIVE': 'drive_fixed.py'}, 300),
    ('3 cars dt', 'cars', 'python3 dt.py new flat hatch', None, {'DRIVE': 'drive_fixed.py'}, 200),
    ('3 cars crash', 'cars', 'python3 crash.py new', None, {'DRIVE': 'drive_fixed.py'}, 200),
    ('3 cars misc', 'cars', 'python3 misc.py', None, {'DRIVE': 'drive_fixed.py'}, 200),
    ('5 voice (part: 100)', 'satnav', 'python3 test_voice.py 100', None, {}, 240),
    ('6 walk (part: 10 starts)', 'satnav', 'python3 test_walk.py 10', 'OK', {}, 240),
    ('7 buses', 'buses', 'python3 test_bus.py 200', 'OK', {}, 240),
    ('8 place facts', 'satnav', 'python3 place_facts.py', None, {}, 120),
    ('9 aboard fuzz (part: 1000)', 'aboard', 'python3 fuzz_aboard.py aboard_fixed 1000', None, {}, 300),
    ('9 walk t701', 'aboard', 'python3 walk_fixed.py t701', 'FINE', {}, 120),
    ('9 walk t458', 'aboard', 'python3 walk_fixed.py t458', 'FINE', {}, 120),
    ('9 walk t165B', 'aboard', 'python3 walk_fixed.py t165B', 'FINE', {}, 120),
    ('10 bus lion', 'aboard', 'python3 walk_bus.py lion', 'FINE', {}, 120),
    ('10 bus south', 'aboard', 'python3 walk_bus.py south', 'FINE', {}, 120),
    ('10 bus brack', 'aboard', 'python3 walk_bus.py brack', 'FINE', {}, 120),
    ('11 seam', 'seam', 'python3 test_seam.py', None, {}, 120),
    ('12 grass compare', 'grass', 'python3 compare.py', None, {}, 300),
    ('14 signals', 'signals', 'python3 test_signals.py rail_signals_fixed', None, {}, 300),
    ('16 check names', '..', 'python3 tools/check_names.py import_scripts', None, {}, 120),
    ('19 nav (part: 12 drives)', 'nav', 'python3 test_nav.py 12', None, {}, 300),
]
# the later jobs.  They need what requirements.txt names; those with a * read shapes with Blender's module (bpy)
LATER = [
    ('22 aboard, ten buses', 'aboard', 'python3 t_bus_r3.py 400', None, {}, 600),
    ('23 where to? (part: 60)', 'nav', 'python3 test_choose.py 60', None, {}, 600),
    ('24 Q and the waits', 'next', 'python3 test_next.py', None, {}, 900),
    ('25 weekend buses, files', 'buses/weekend', 'python3 test_weekend.py', 'all right', {}, 600),
    ('27 opening times', 'open', 'python3 test_open.py', 'OK', {}, 300),
    ('29 smooth cars', 'traffic/odd', 'python3 test_r2.py', None, {}, 900),
    ('30 lights, three hours', 'traffic/lights', 'python3 test_lights.py 0800 1400 1730', None, {}, 900),
    ('31 cars and buses', 'traffic/pc', 'python3 test_buses.py ride same', None, {}, 900),
    ('32 leaving cars out', 'traffic/full', 'python3 test_share.py', 'all right', {}, 900),
    ('33 sat-nav in the west', 'nav/west', 'python3 test_west.py quick', 'all right', {}, 900),
    ('34 voice of the sat-nav', 'nav/voice', 'python3 test_nav_voice.py 12 1', None, {}, 600),
    ('35 voice of the buses', 'buses/voice', 'python3 test_bus_voice.py 80 1', None, {}, 600),
    ('36 eight street names', '../round4/names', 'python3 test_names.py', 'all right', {}, 900),
    ('37 installer (part: quick)', '../round4/install', 'python3 test_install.py quick', 'all right', {}, 1800),
    ('37 the whole game, roughly', '../round4/install', 'python3 rough.py', 'all right', {}, 900),
    ('41 the old 458 *', 'train458', 'python3 test_r2.py', 'all right', {}, 1200),
    ('42 three walkers read back *', 'people/rocketbox', 'python3 test_rb.py', 'ALL RIGHT', {}, 600),
    ('43 drum', 'carparks/drum', 'python3 ../kit_test.py . 60000 0', 'all right', {}, 600),
    ('43 drum by the laser', 'carparks', 'python3 kit_laser_r2.py drum/out/drum_r2.json.gz in/laser_drum.csv.gz slats not=486706.3,169418.5,486717.3,169421.9', 'all right', {}, 600),
    ('44 High Street', 'carparks/high_street', 'python3 ../kit_test.py . 75000 980', 'all right', {}, 600),
    ('44 High Street by the laser', 'carparks', 'python3 kit_laser_r2.py high_street/out/high_street_r2.json.gz in/laser_high_street.csv.gz', 'all right', {}, 600),
    ('43 to 50 feet, drum', 'carparks', 'python3 kit_under.py drum in/ground_drum.csv.gz', 'all right', {}, 600),
    ('51 Princess Square inside', 'princess_square', 'python3 test_princess.py', 'all right', {}, 600),
    ('High Street shut: nobody gets in', 'carparks/high_street', 'python3 test_closed.py', 'all right', {}, 600),
    ('43 to 50 feet, High Street', 'carparks', 'python3 kit_under.py high_street in/ground_high_street.csv.gz', 'all right', {}, 600),
    ('43 to 50 feet, The Avenue', 'carparks', 'python3 kit_under.py avenue in/ground_avenue.csv.gz also=avenue_outside_r2.json.gz', 'all right', {}, 600),
    ('45 The Avenue', 'carparks/avenue', 'python3 ../kit_test.py . 90000 1194', 'all right', {}, 600),
    ('50 The Avenue outside', 'carparks/avenue', 'python3 ../kit_test.py . 60000 0 solid file=avenue_outside_r2.json.gz', 'all right', {}, 600),
    ('50 The Avenue, both together', 'carparks/avenue', 'python3 ../kit_test.py . 150000 1194 also=avenue_outside_r2.json.gz', 'all right', {}, 600),
    ('50 The Avenue, ways left free', 'carparks/avenue', 'python3 test_outside.py', 'all right', {}, 600),
    ('50 The Avenue by the laser', 'carparks/avenue', 'python3 ../kit_laser_r2.py out/avenue_r2.json.gz ../in/laser_avenue.csv.gz also=avenue_outside_r2.json.gz not=486985,169514,486996.2,169526.5 not=487077.5,169505,487085.6,169517.5', 'all right', {}, 600),
    ('47 people, the files', 'walkers', 'python3 check_walkers.py 2135', None, {}, 1200),
    ('47 people, in the game', 'walkers', 'python3 test_walkers.py 2135', 'all right', {}, 1800),
]
def run(job):
    name, folder, cmd, word, env, limit = job; t = time.perf_counter()
    try:
        p = subprocess.run(cmd, shell=True, cwd=os.path.normpath(os.path.join(B, folder)), capture_output=True, text=True, timeout=limit, env=dict(os.environ, **env)); code, out = p.returncode, (p.stderr + '\n' + p.stdout)
    except subprocess.TimeoutExpired as e: code, out = 'timeout', str(e.stdout or '')
    secs = time.perf_counter() - t; tail = [l for l in out.strip().splitlines() if l.strip()][-15:]
    ok = code == 0 and (word is None or any(word in l for l in tail))
    return dict(name=name, ok=ok, code=code, secs=round(secs, 1), last=(tail[-1] if tail else '')[:90])
TRACES = ['satnav/walk.bin', 'satnav/route.bin', 'satnav/long_ways_back.txt', 'cars/work/drive_flat_hatch.json', 'nav/look_5_nodest.png'] + ['nav/look_%s.png' % q for q in ('1_0', '2_off', '3_3', '4_5')]          # what some tests write beside their scripts: put back at the end as it was
def main():
    a = sys.argv[1:]; j = 4
    if '-j' in a: i = a.index('-j'); j = int(a[i + 1]); del a[i:i + 2]
    jobs = [x for L, n in ((JOBS, 'first'), (LATER, 'later')) for x in L if not a or n in a or any(s in x[0] for s in a if s not in ('first', 'later'))]
    was = {f: open(f, 'rb').read() if os.path.exists(f) else None for f in (os.path.normpath(os.path.join(B, q)) for q in TRACES)}
    if os.path.exists(os.path.join(B, 'satnav')) and not os.path.exists(os.path.join(B, 'satnav', 'walk.bin')): subprocess.run('python3 walk_route_r1.py', shell=True, cwd=os.path.join(B, 'satnav'))
    t0 = time.perf_counter()
    with ThreadPoolExecutor(j) as ex: res = list(ex.map(run, jobs))
    for i, r in enumerate(res):
        if not r['ok']: res[i] = dict(run(jobs[i]), again=True)
    for f, b in was.items():
        if b is not None: open(f, 'wb').write(b)
        elif os.path.exists(f): os.remove(f)
    path = os.path.join(HERE, 'last.json'); old = {r['name']: r for r in json.load(open(path))} if os.path.exists(path) else {}
    print('%-28s %-8s %7s  %-30s %s' % ('name', 'passed', 'seconds', 'since the last run', 'last line'))
    for r in res:
        o = old.get(r['name']); ch = 'new' if o is None else ('now passes' if r['ok'] and not o['ok'] else 'NOW FAILS' if o['ok'] and not r['ok'] else '')
        if o and not ch: ch = ('time %+d%%' % round(100 * (r['secs'] - o['secs']) / max(o['secs'], .1))) if abs(r['secs'] - o['secs']) > max(.3 * o['secs'], 2) else ('last line changed' if r['last'] != o['last'] else 'same')
        print('%-28s %-8s %7.1f  %-30s %s' % (r['name'], ('yes, 2nd' if r.get('again') else 'yes') if r['ok'] else 'NO (%s)' % r['code'], r['secs'], ch, r['last']))
    print('\n%d of %d passed in %.0f s (%d at a time)' % (sum(r['ok'] for r in res), len(res), time.perf_counter() - t0, j))
    keep = dict(old); keep.update({r['name']: r for r in res}); json.dump(list(keep.values()), open(path, 'w'), indent=1)          # a run of a few rows keeps the others
if __name__ == '__main__': main()
