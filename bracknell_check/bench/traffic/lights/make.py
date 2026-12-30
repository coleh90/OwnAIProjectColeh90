"""From the trips to the game's files, all in one (job 30).   python3 make.py [0800 1400 1730]   -> traffic_*.bin, lights_*.bin and lines.json here

Needs numpy, scipy and eclipse-sumo from pip.  The big files in between go to the folder that LIGHTS_WORK names (else work/ here).  The same seeds give the same files again."""
import os, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.environ.setdefault('LIGHTS_WORK', os.path.join(HERE, 'work'))
SEED = {'0800': 3, '1400': 3, '1730': 2}          # of three tried for each time, the one with the shortest queues
def run(*a): print('--', *a, flush=True); subprocess.run([sys.executable, os.path.join(HERE, a[0]), *map(str, a[1:])], check=True, cwd=HERE, stdout=open(os.path.join(WORK, 'make.log'), 'a'), stderr=subprocess.STDOUT)
def main(labels):
    os.makedirs(WORK, exist_ok=True)
    for f in ('l0_trips.py', 'l2_net.py', 'l3_plan.py', 'l3_buses.py'): run(f)          # trips joined, lights into the net, times of the programmes, buses on their lanes
    for x in labels:
        run('l4_run.py', x, 3600, 1.0, SEED.get(x, 2)); run('l6_lights.py', x); run('l5_export.py', x)          # SUMO; what the lights show; the cars as the game wants them
        for f in ('traffic_%s.bin' % x, 'lights_%s.bin' % x): shutil.copy(os.path.join(WORK, f), HERE); print('   %s %.2f MB' % (f, os.path.getsize(os.path.join(HERE, f)) / 1e6), flush=True)
if __name__ == '__main__': main(sys.argv[1:] or list(SEED))
