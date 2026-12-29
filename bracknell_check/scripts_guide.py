"""python3 scripts_guide.py > /tmp/guide.md   the machine-read part of SCRIPTS.md: per script what/keys/files/callers/changes, the call graph, unused ones and repeats"""
import ast, os, re, sys, hashlib, collections
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'all_scripts')
FILES = {}
for part in ('game', 'imports'):
    for f in sorted(os.listdir(os.path.join(ROOT, part))):
        if f.endswith('.py'): FILES[f[:-3]] = (part, os.path.join(ROOT, part, f))
SRC = {m: open(p, encoding='utf-8', errors='replace').read() for m, (_, p) in FILES.items()}
KEYRE = re.compile(r"(?:_down|_key|_pressed|key_down|just_pressed|Key|_keys?)\w*\(\s*(?:pc\s*,\s*)?'([A-Za-z][A-Za-z0-9_]{0,20})'")
KEYNAME = re.compile(r"key_name'\s*,\s*'([A-Za-z0-9_]+)'")
FILERE = re.compile(r"'([^'\s]*\.(?:json|csv|gz|bin|npz|npy|txt|png|jpg|fbx|obj|glb|tif|tiff|asc|xml|ini|wav|ogg))'")
ASSET = re.compile(r"'(/Game/[^'\s]+)'")
CHANGE = {'spawn': re.compile(r'spawn_actor\w*'), 'destroy': re.compile(r'destroy_actor|destroy_component'), 'save': re.compile(r'save_(?:loaded_)?asset\w*|save_current_level|save_map|save_directory|save_package\w*'),
          'import': re.compile(r'import_asset_tasks|AssetImportTask'), 'set property': re.compile(r'set_editor_propert'), 'move actors': re.compile(r'set_actor_(?:location|transform|rotation)|attach_to_actor'),
          'materials': re.compile(r'set_material|create_dynamic_material'), 'console': re.compile(r'execute_console_command'), 'delete asset': re.compile(r'delete_asset|delete_directory'), 'new asset': re.compile(r'create_asset|duplicate_asset')}
def doc(m):
    try: d = ast.get_docstring(ast.parse(SRC[m])) or ''
    except SyntaxError: d = ''
    d = ' '.join(d.split()); s = re.split(r'(?<=[.!?])\s', d, 1)[0] if d else ''
    return (s[:220] + '…') if len(s) > 220 else s
imports = collections.defaultdict(set)
for m, s in SRC.items():
    for n in FILES:
        if n == m: continue
        if re.search(r'\bimport\s+(?:[\w.]+(?:\s+as\s+\w+)?\s*,\s*)*%s\b|\bfrom\s+%s\s+import\b' % (re.escape(n), re.escape(n)), s) or re.search(r"sys\.modules\.get\('%s'\)|import_module\('%s'\)|__import__\('%s'\)|reload\(%s\)" % ((re.escape(n),) * 4), s): imports[m].add(n)
callers = collections.defaultdict(set)
for a, bs in imports.items():
    for b in bs: callers[b].add(a)
UEKEYS = set('ABCDEFGHIJKLMNOPQRSTUVWXYZ') | {'Zero', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'LeftShift', 'RightShift', 'LeftControl', 'RightControl', 'LeftAlt', 'SpaceBar', 'Escape', 'Enter', 'Tab', 'BackSpace', 'Up', 'Down', 'Left', 'Right', 'PageUp', 'PageDown', 'Home', 'End', 'MouseScrollUp', 'MouseScrollDown', 'LeftMouseButton', 'RightMouseButton'} | {'F%d' % i for i in range(1, 13)}
def keys(s):
    k = set(KEYRE.findall(s)) | set(KEYNAME.findall(s))
    if 'is_input_key_down' in s or 'was_input_key_just_pressed' in s or 'unreal.Key()' in s: k |= {x for x in re.findall(r"'([A-Za-z0-9_]+)'", s) if x in UEKEYS or x.startswith('Gamepad_')}
    return sorted(x for x in k if x not in ('w', 'x', 'y', 'z', 'key_name') and (len(x) <= 14))
out = []
for part in ('game', 'imports'):
    out.append('\n### %s\n' % part)
    for m in [m for m in FILES if FILES[m][0] == part]:
        s = SRC[m]; fl = sorted(set(FILERE.findall(s)))[:6]; ast_n = len(set(ASSET.findall(s))); ch = [k for k, r in CHANGE.items() if r.search(s)]; k = keys(s)
        out.append('**%s** (%d lines)  \n%s  \nkeys: %s  \nreads: %s%s  \ncalled by: %s  \nchanges: %s\n' % (m, s.count('\n') + 1, doc(m) or '(no docstring)', ', '.join(k) if k else '-', ', '.join(fl) if fl else '-', ('; %d /Game/ assets' % ast_n) if ast_n else '', ', '.join(sorted(callers[m])) or '-', ', '.join(ch) or 'nothing found'))
print('\n'.join(out))
print('\n## Who calls whom (imports and sys.modules lookups)\n')
for m in sorted(imports):
    if imports[m]: print('- %s → %s' % (m, ', '.join(sorted(imports[m]))))
print('\n## Game scripts nobody calls, while a newer version of the same name exists\n')
base = lambda m: re.sub(r'_(?:r|c|v)\d+\w*$', '', m)
groups = collections.defaultdict(list)
for m in FILES: groups[(FILES[m][0], base(m))].append(m)
for (part, b), ms in sorted(groups.items()):
    if len(ms) < 2: continue
    ms.sort(key=lambda m: [int(x) for x in re.findall(r'\d+', m)] or [0])
    old = [m for m in ms[:-1] if not callers[m]]
    if old: print('- %s/%s: %s superseded by %s' % (part, b, ', '.join(old), ms[-1]))
print('\n## Game scripts that no other script imports (entry points or unused)\n')
print(', '.join(m for m in FILES if FILES[m][0] == 'game' and not callers[m]))
print('\n## Functions written twice (same body in different files)\n')
bodies = collections.defaultdict(list)
for m, s in SRC.items():
    try: tree = ast.parse(s)
    except SyntaxError: continue
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            seg = ast.get_source_segment(s, node) or ''
            if seg.count('\n') >= 2 or len(seg) > 160: bodies[hashlib.md5(re.sub(r'\s+', '', seg).encode()).hexdigest()].append((m, node.name, node.lineno))
dups = sorted((v for v in bodies.values() if len({m for m, _, _ in v}) > 1), key=lambda v: -len(v))
for v in dups[:30]: print('- %s: %s' % (v[0][1], ', '.join('%s:%d' % (m, l) for m, _, l in v)))
print('\n(%d functions are repeated word for word in more than one file)' % len(dups))
