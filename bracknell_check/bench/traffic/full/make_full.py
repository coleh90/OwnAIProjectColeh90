"""The fuller recordings, all in one (jobs 32 and 46).   python3 make_full.py [1730 0800 1400 0430 0540 1127 2020 2135 2210 2345]   -> traffic_<time>.bin and lights_<time>.bin in this folder

Lays the changed scripts of this folder over a copy of ../lights and runs them one after the other: the net with its new ways, the lights' programmes, the buses, SUMO, what the lights show, the cars as the game wants them; smooth_links.py mends those that slide to the side; at the end thin_out.py leaves out those that brush against others most often.
settings.json says for every time which share of the journeys drives (share), what the full junctions get at most (cap), how the lights react (how), which greens and offsets they have where that differs from l3_plan.py (plan), and the seed.
base_<time>.rou.xml.gz are the journeys, all of the count (f0_demand.py made them; that takes a pool of 100 MB and half an hour, so they lie here).
Needs numpy, scipy and eclipse-sumo from pip, 4 GB of memory and about 22 minutes for each time.  WORK names a folder for the big files in between (else work/ here).  The same settings give the same files again."""
import glob, gzip, json, os, shutil, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); TR = os.path.dirname(HERE); WORK = os.path.abspath(os.environ.get('WORK') or os.path.join(HERE, 'work')); S = os.path.join(WORK, 'traffic', 's'); MINE = ('l1_lines.py', 'l2_net.py', 'l3_plan.py', 'l4_run.py', 'l5_export.py', 'plans.py')
def run(*a, **env):
    t = time.time(); r = subprocess.run([sys.executable, os.path.join(S, a[0]), *map(str, a[1:])], cwd=S, env=dict(os.environ, TRAFFIC=os.path.dirname(S), LIGHTS_WORK=os.path.join(WORK, 'files'), **env), stdout=open(os.path.join(WORK, 'make.log'), 'a'), stderr=subprocess.STDOUT)
    print('   %-14s %s %4.0f s' % (a[0], ' '.join(map(str, a[1:])), time.time() - t), flush=True)
    if r.returncode: raise SystemExit('%s failed, see %s' % (a[0], os.path.join(WORK, 'make.log')))
def folder():
    os.makedirs(S, exist_ok=True); os.makedirs(os.path.join(WORK, 'files'), exist_ok=True)
    for f in glob.glob(os.path.join(TR, 'lights', '*')):
        if os.path.isfile(f) and not f.endswith('.bin'): shutil.copy(f, S)
    for f in MINE: shutil.copy(os.path.join(HERE, f), S)
    for d in ('odd', 'now', 'hours', 'lights', 'unreal_drive', 'unreal.py'):
        if not os.path.lexists(os.path.join(os.path.dirname(S), d)): os.symlink(os.path.join(TR, d), os.path.join(os.path.dirname(S), d))
    for f in glob.glob(os.path.join(HERE, 'base_*.rou.xml.gz')): open(os.path.join(WORK, 'files', os.path.basename(f)[:-3]), 'wb').write(gzip.open(f).read())
def main(labels):
    folder(); Q = json.load(open(os.path.join(HERE, 'settings.json'))); F = os.path.join(WORK, 'files')
    for f in ('town.net.xml',):          # (l1_lines.py takes the one that is there)
        if os.path.exists(os.path.join(F, f)): os.remove(os.path.join(F, f))
    run('l2_net.py'); run('l3_plan.py'); run('l3_buses.py')
    for l in labels:
        q = Q[l]; f = os.path.join(F, 'plan_%s.json' % l); P = json.load(open(f)); [P['controllers'][c].update(v) for c, v in q['plan'].items()]; json.dump(P, open(f, 'w'))
        run('l4_run.py', l, 3600, q['share'], q['seed'], LESS='{}', SLOW='1.0', HOW=json.dumps(q['how']), CAP=json.dumps(q['cap']), LC=q['lc']); run('l6_lights.py', l); run('l5_export.py', l); import thin_out as TH; f = os.path.join(F, 'traffic_%s.bin' % l); os.rename(f, f + '.all'); import smooth_links as SL; SL.main(f + '.all', f + '.even'); Y = os.path.join(TR, 'lights', 'traffic_%s.bin'); TH.main(f + '.even', f, Y % (l if os.path.exists(Y % l) else '1400'));          # how often two may be in one place: as in job 30's file, or as in its two o'clock for the seven times without one
        run('l5_export.py', 'ranks', f)
        for n in ('traffic_%s.bin' % l, 'lights_%s.bin' % l): shutil.copy(os.path.join(F, n), HERE); print('   %s %.2f MB' % (n, os.path.getsize(os.path.join(HERE, n)) / 1e6), flush=True)
if __name__ == '__main__': main(sys.argv[1:] or ['1730', '0800', '1400'])
