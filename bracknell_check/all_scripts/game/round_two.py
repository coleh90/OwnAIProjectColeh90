"""Round two on the owner's PC while the editor is closed: the rest of the meshes with four small workers, the last steps, then the editor again.     Claude, 25 December 2026, for Project Bracknell.
Started by the open editor just before it closes (with Unreal's own python.exe).  To have Unreal back at once: put a file hand_back.txt into Saved\\Claude_2026-12-24\\workers."""
import ctypes, os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = r'C:\Town'; OUT = os.path.join(PROJ, 'Saved', 'Claude_2026-12-24', 'workers'); LOG = os.path.join(OUT, 'round_two.txt')
EXE = r'C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'; BACK = os.path.join(OUT, 'hand_back.txt'); STOP = os.path.join(OUT, 'stop_workers.txt'); QUIET = 0x08000000
def say(s): open(LOG, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + s + '\n')
def running(name): return subprocess.run(['tasklist', '/fi', 'imagename eq ' + name, '/fo', 'csv', '/nh'], capture_output=True, text=True, creationflags=QUIET).stdout.count(name)
def back(): return os.path.exists(BACK)
def wait_all(P):
    while any(p.poll() is None for p in P):
        if back() and not os.path.exists(STOP): open(STOP, 'w').write('hand back'); say('asked to hand back: workers stop')
        time.sleep(1)
def relay(tag, lanes, cores, each):
    if back(): return
    if os.path.exists(STOP): os.remove(STOP)
    t = time.time(); say('meshes of %s, %d at a time' % (tag, lanes))
    wait_all([subprocess.Popen([sys.executable, os.path.join(HERE, 'relay_r1.py'), tag, str(cores), str(each), str(k), str(lanes)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=QUIET | 0x4000) for k in range(lanes)]); say('meshes of %s done in %.0f s' % (tag, time.time() - t))
def single(mode, tag):
    if back(): return
    t = time.time(); a = '"%s" "%s" -run=pythonscript -script="%s %s %s" -nullrhi -corelimit=12 -unattended -nosplash -nopause -nosound -stdout -FullStdOutLogOutput -abslog="%s"' % (EXE, os.path.join(PROJ, 'Bracknell.uproject'), os.path.join(HERE, 'workers_r1.py').replace('\\', '/'), mode, tag, os.path.join(OUT, '%s_%s_unreal.log' % (tag, mode)))
    p = subprocess.Popen(a, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=QUIET | 0x4000); p.wait(); say('%s %s: %.0f s, code %s' % (mode, tag, time.time() - t, p.returncode))
say('START'); t0 = time.time()
while running('UnrealEditor.exe') and time.time() - t0 < 180: time.sleep(1)
say('editor closed: %s' % (not running('UnrealEditor.exe')))
relay('town12', 3, 7, 60)
while running('UnrealEditor-Cmd.exe') and time.time() - t0 < 900 and not back(): time.sleep(1)          # the landmarks
relay('town_n2', 3, 7, 60)          # (no new materials in this one)
for tag in ('town12', 'town_n2'): single('finish', tag)
subprocess.Popen(['cmd', '/c', os.path.join(HERE, 'open_bracknell_with_real_light_r2.cmd')], creationflags=QUIET); say('editor started again after %.0f s' % (time.time() - t0))
