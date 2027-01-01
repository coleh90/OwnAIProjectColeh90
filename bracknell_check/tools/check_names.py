"""python3 tools/check_names.py file.py ...
Every unreal.X, method and property name of a script, compared with all_scripts (which have all run).
Prints names that are new, and calls with a number of arguments seen nowhere else, with the line."""
import ast, builtins, glob, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLAIN = set()          # methods of Python's own types and common modules: not Unreal's business
for t in (str, bytes, list, dict, set, tuple, int, float, type(open(__file__))):
    PLAIN.update(dir(t))
for t in (os, os.path, sys, builtins):          # also when a script gets them through a star import
    PLAIN.update(dir(t))


def chain(n):
    """'unreal.A.b' for an attribute chain that starts at unreal, else None"""
    parts = []
    while isinstance(n, ast.Attribute):
        parts.append(n.attr); n = n.value
    return '.'.join(['unreal'] + parts[::-1]) if isinstance(n, ast.Name) and n.id == 'unreal' else None


def base(n):
    while isinstance(n, (ast.Attribute, ast.Subscript, ast.Call)):
        n = n.func if isinstance(n, ast.Call) else n.value
    return n.id if isinstance(n, ast.Name) else None


def scan(path):
    """-> {(kind, name): [line]}, {call name: [(number of arguments, line)]}"""
    with open(path, encoding='utf-8-sig', errors='replace') as f:
        tree = ast.parse(f.read(), path)
    modules, own = set(), set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            modules.update(a.asname or a.name.split('.')[0] for a in n.names)
        elif isinstance(n, ast.ImportFrom):
            modules.update(a.asname or a.name for a in n.names)
        elif isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            own.add(n.name)
    modules.discard('unreal')
    names, calls = {}, {}

    def add(kind, name, line):
        names.setdefault((kind, name), []).append(line)

    for n in ast.walk(tree):
        if isinstance(n, ast.Attribute):
            full = chain(n)
            if full:
                add('unreal', full, n.lineno)
        if not isinstance(n, ast.Call) or not isinstance(n.func, ast.Attribute):
            continue
        meth = n.func.attr; full = chain(n.func)
        starred = any(isinstance(a, ast.Starred) for a in n.args) or any(k.arg is None for k in n.keywords)
        if not full:
            if base(n.func) in modules or meth in PLAIN or meth in own:
                continue
            add('method', meth, n.lineno)
        if meth in ('get_editor_property', 'set_editor_property') and n.args and isinstance(n.args[0], ast.Constant):
            add('property', str(n.args[0].value), n.lineno)
        if not starred:
            calls.setdefault(full or '.' + meth, []).append((len(n.args) + len(n.keywords), n.lineno))
    return names, calls


def known(skip):
    names, calls = set(), {}
    for p in glob.glob(os.path.join(ROOT, 'all_scripts', '**', '*.py'), recursive=True):
        if os.path.realpath(p) in skip:
            continue
        try:
            nm, cl = scan(p)
        except SyntaxError as e:
            print('not read (syntax): %s: %s' % (p, e), file=sys.stderr); continue
        names.update(nm)
        # a method is also known when it was only named, e.g. handed to another function
        names.update(('method', k[1].rsplit('.', 1)[1]) for k in nm if k[0] == 'unreal' and k[1].count('.') > 1)
        for k, v in cl.items():
            seen = {q[0] for q in v}
            calls.setdefault(k, set()).update(seen)
            if not k.startswith('.'):
                calls.setdefault('.' + k.rsplit('.', 1)[1], set()).update(seen)
    return names, calls


def check(paths):
    files = []
    for p in paths:
        files += sorted(glob.glob(os.path.join(p, '*.py'))) if os.path.isdir(p) else [p]
    names0, calls0 = known({os.path.realpath(p) for p in files})
    out = []
    for p in files:
        try:
            names, calls = scan(p)
        except SyntaxError as e:
            out.append((p, e.lineno or 0, 'does not compile: %s' % e.msg)); continue
        for key, lines in names.items():
            if key not in names0:
                out.append((p, min(lines), 'new %s: %s%s' % (key[0], key[1], ' (also line %s)' % ', '.join(map(str, sorted(set(lines))[1:])) if len(set(lines)) > 1 else '')))
        for name, L in calls.items():
            seen = calls0.get(name)
            if not seen:
                continue
            for count, line in L:
                if count not in seen:
                    out.append((p, line, '%s called with %d arguments; elsewhere %s' % (name.lstrip('.'), count, ', '.join(map(str, sorted(seen))))))
    return files, sorted(set(out))


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    files, found = check(sys.argv[1:])
    for p, line, what in found:
        print('%s:%d  %s' % (os.path.relpath(p), line, what))
    print('%d files, %d to look at' % (len(files), len(found)))
