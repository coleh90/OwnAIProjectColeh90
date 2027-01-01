"""The volumes of small parts whose lists held a missing number (a roof plant without a height: all windows and doors of that tile stayed away) are made anew without those rows.   Claude, 26 December 2026"""
import csv, glob, importlib, math, os, re, equal_r1 as q; importlib.reload(q); r3 = q.r3; m = q.m
TAGS = ('town19', 'town_n8', 'town_c3')
def bad(tag):
    """the tiles of this set with a missing number"""
    m.S['tag'] = tag; F = os.path.join(m.town().SRC, 'placements'); L = []
    for f in sorted(glob.glob(os.path.join(F, 'kit_E*_N*.csv'))):
        if re.search(r'(^|,)-?(nan|inf)(,|$)', open(f, encoding='utf-8').read(), re.I | re.M): L.append(os.path.basename(f)[4:-4])
    return L
def side(tag):
    def f():
        if tag.startswith('town_c'): m.crow()
        elif tag.startswith('town_n'): m.north()
        m.S['tag'] = tag; m.S['again'] = 'b'; U = {m.px() + ' kit ' + k for k in bad(tag)}; m.S['anew_of'] = tag; m.S['anew'] = U; m.say('volumes to make anew for %s: %d' % (tag, len(U)))
    f.__name__ = 'missing_numbers_' + tag; return f
def end(): m.S['again'] = ''; m.say('rows left out because a number was missing: %d' % m.S.get('no number', 0))
def no_paths():
    """Unreal's own path finding held 3.5 GB (an octree of everything with a collision, once for the editor and once more for the game); nothing here uses it: this map gets none"""
    m.in_new(); ws = m.unreal.get_editor_subsystem(m.unreal.UnrealEditorSubsystem).get_editor_world().get_world_settings(); was = ws.get_editor_property('navigation_system_config')
    if was is not None: ws.modify(); ws.set_editor_property('navigation_system_config', None)
    m.say('path finding of this map: was %s, is %s' % (type(was).__name__, ws.get_editor_property('navigation_system_config'))); m.save_some()
def run():
    m.S['no number'] = 0; J = [no_paths]
    for t in TAGS: J += [side(t), (t, ('drop', 'save', 'kit', 'save'))]
    r3.run(J + [end])
state = r3.state
