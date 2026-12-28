"""The third round of the cars one drives: the face of the screen as a mesh, one more hidden part for each ready car (drive_r1.prepare() of the new drive_new\\drive_r1.py).   Claude, 28 December 2026.   NOT RUN YET."""
import unreal, os, sys, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE); sys.path[:0] = [p for p in (os.path.join(UP, 'unreal_scripts_r16', 'new_1229'), HERE, os.path.join(UP, 'w1'), os.path.join(UP, 'w2')) if p not in sys.path]
H = '/Game/Bracknell_v3/Town_v4_3/Drive_20261228'; E = unreal.EditorAssetLibrary
def check():
    import drive_r1 as d; importlib.reload(d); print('script', d.VERSION, '| map lines there', os.path.exists(os.path.join(os.path.dirname(d.__file__), 'satnav.bin')), '| paints missing', [n for n in ['M_T43_drive_screen'] + list(d.CABIN.values()) if not E.does_asset_exist(H + '/' + n)], '| map on the screen', bool(d.NAV))
def screen():
    import w9_signals as sg; was, sg.H = sg.H, H; w, h = 10.9, 6.3; a, b, c, e = (0., -w, h), (0., w, h), (0., w, -h), (0., -w, -h); uv = {a: (0., 0.), b: (1., 0.), c: (1., 1.), e: (0., 1.)}
    T = [[a, b, e], [b, c, e]]          # its face looks towards -x, where the driver sits
    try: sm, o, K, n = sg.mesh('SM_Drive_screen', dict(screen=(T, [[uv[p] for p in t] for t in T])), dict(screen=unreal.load_asset(H + '/M_T43_drive_screen')), False, False, False)
    finally: sg.H = was
    q = sm.get_bounding_box(); print('screen made', E.does_asset_exist(H + '/SM_Drive_screen'), 'faces', n, 'size', [round(v, 1) for v in (q.max.x - q.min.x, q.max.y - q.min.y, q.max.z - q.min.z)])
def ready():
    import drive_r1 as d; importlib.reload(d); n = d.prepare(); L = {a.get_actor_label() for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}; print('parts added', n, '| screens in the map', sum(l in L for i in range(d.SETS) for l in d._labels(i, (d.SCREEN,))), 'of', d.SETS)
