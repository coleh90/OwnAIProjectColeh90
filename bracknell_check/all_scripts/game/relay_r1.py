"""One windowless import worker after another (workers_r1.py, relay).     Claude, 25 December 2026, for Project Bracknell.
python relay_r1.py <set> <cores> <meshes per worker> <lane> <lanes>       ends when a worker finds nothing more to make, or when workers\\stop_workers.txt appears"""
import ctypes, os, subprocess, sys, time
tag, cores, each, k, n = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5]
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = r'C:\Town'; OUT = os.path.join(PROJ, 'Saved', 'Claude_2026-12-24', 'workers')
EXE = r'C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'; STOP = os.path.join(OUT, 'stop_workers.txt'); LOG = os.path.join(OUT, '%s_%s_of_%s.txt' % (tag, k, n))
class M(ctypes.Structure): _fields_ = [('l', ctypes.c_ulong), ('load', ctypes.c_ulong)] + [(q, ctypes.c_ulonglong) for q in ('tp', 'ap', 'tpf', 'apf', 'tv', 'av', 'ae')]
def free(): m = M(); m.l = ctypes.sizeof(M); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.apf / 2 ** 30
def say(s): open(LOG, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + 'relay: ' + s + '\n')
last = 'nothing yet'
for turn in range(200):
    t0 = time.time()
    while free() < 11 and not os.path.exists(STOP) and time.time() - t0 < 1800: time.sleep(5)          # waits for room
    if os.path.exists(STOP): say('stopped, there is a stop file'); break
    size = os.path.getsize(LOG) if os.path.exists(LOG) else 0
    a = '"%s" "%s" -run=pythonscript -script="%s part %s %s %s" -nullrhi -corelimit=%s -unattended -nosplash -nopause -nosound -stdout -FullStdOutLogOutput -abslog="%s"' % (EXE, os.path.join(PROJ, 'Bracknell.uproject'), os.path.join(HERE, 'workers_r1.py').replace('\\', '/'), tag, k, n, cores, os.path.join(OUT, '%s_relay_%s.log' % (tag, k)))
    p = subprocess.Popen(a, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=0x08000000 | 0x00004000, env=dict(os.environ, LM_EACH=each)); p.wait()
    with open(LOG, encoding='utf-8') as f: f.seek(size); new = f.read()
    if 'DONE made 0' in new: say('all made after %d turns' % (turn + 1)); break
    if 'DONE' not in new: say('a worker ended without DONE (code %s), %s' % (p.returncode, new.strip()[-200:])); bad = last == 'bad'; last = 'bad'; 
    else: last = 'good'; bad = False
    if bad: say('twice in a row: giving up'); break
