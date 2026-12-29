"""python3 run_all.py [-j 4] [name ...]   every bench and test of the jobs, in under 10 minutes, as one table; last.json keeps the run before.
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
def run(job):
    name, folder, cmd, word, env, limit = job; t = time.perf_counter()
    try:
        p = subprocess.run(cmd, shell=True, cwd=os.path.normpath(os.path.join(B, folder)), capture_output=True, text=True, timeout=limit, env=dict(os.environ, **env)); code, out = p.returncode, (p.stdout + p.stderr)
    except subprocess.TimeoutExpired as e: code, out = 'timeout', str(e.stdout or '')
    secs = time.perf_counter() - t; tail = [l for l in out.strip().splitlines() if l.strip()][-15:]
    ok = code == 0 and (word is None or any(word in l for l in tail))
    return dict(name=name, ok=ok, code=code, secs=round(secs, 1), last=(tail[-1] if tail else '')[:90])
def main():
    a = sys.argv[1:]; j = 4
    if a[:1] == ['-j']: j = int(a[1]); a = a[2:]
    jobs = [x for x in JOBS if not a or any(s in x[0] for s in a)]
    if os.path.exists(os.path.join(B, 'satnav')) and not os.path.exists(os.path.join(B, 'satnav', 'walk.bin')): subprocess.run('python3 walk_route_r1.py', shell=True, cwd=os.path.join(B, 'satnav'))
    t0 = time.perf_counter()
    with ThreadPoolExecutor(j) as ex: res = list(ex.map(run, jobs))
    path = os.path.join(HERE, 'last.json'); old = {r['name']: r for r in json.load(open(path))} if os.path.exists(path) else {}
    print('%-28s %-6s %7s  %-30s %s' % ('name', 'passed', 'seconds', 'since the last run', 'last line'))
    for r in res:
        o = old.get(r['name']); ch = 'new' if o is None else ('now passes' if r['ok'] and not o['ok'] else 'NOW FAILS' if o['ok'] and not r['ok'] else '')
        if o and not ch: ch = ('time %+d%%' % round(100 * (r['secs'] - o['secs']) / max(o['secs'], .1))) if abs(r['secs'] - o['secs']) > max(.3 * o['secs'], 2) else ('last line changed' if r['last'] != o['last'] else 'same')
        print('%-28s %-6s %7.1f  %-30s %s' % (r['name'], 'yes' if r['ok'] else 'NO (%s)' % r['code'], r['secs'], ch, r['last']))
    print('\n%d of %d passed in %.0f s (%d at a time)' % (sum(r['ok'] for r in res), len(res), time.perf_counter() - t0, j))
    keep = dict(old); keep.update({r['name']: r for r in res}); json.dump(list(keep.values()), open(path, 'w'), indent=1)          # a run of a few rows keeps the others
if __name__ == '__main__': main()
