"""python3 scripts_files.py > SCRIPTS_files.md     which of the files that SCRIPTS.md lists under "reads" a script reads, and which it writes (job 21)

SCRIPTS.md takes every file name in a script for one that it reads.  Here the syntax tree says how a name is used: in open(..., 'w'), 'a', 'wb', in something called dump,
save or write, or in a variable that goes there: written.  In open() without that, load, isfile, exists, listdir, an import task: read.  Neither: only named."""
import ast, collections, os, re
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'all_scripts'); END = re.compile(r'[^\s]*\.(?:json|csv|gz|bin|npz|npy|txt|png|jpg|fbx|obj|glb|tif|tiff|asc|xml|ini|wav|ogg)$')
def names(node): return {n.value.replace('\\', '/').split('/')[-1] for n in ast.walk(node) if isinstance(n, ast.Constant) and isinstance(n.value, str) and END.match(n.value)}
def use(src):
    tree = ast.parse(src); var = collections.defaultdict(set); R, W = set(), set(); all_ = names(tree)
    for n in ast.walk(tree):          # which variable holds which file
        if isinstance(n, ast.Assign):
            for t in n.targets:
                T, V = (t.elts, n.value.elts) if isinstance(t, ast.Tuple) and isinstance(n.value, ast.Tuple) and len(t.elts) == len(n.value.elts) else ([t], [n.value])
                for a, b in zip(T, V):
                    if isinstance(a, ast.Name): var[a.id] |= names(b)
        if isinstance(n, ast.keyword) and n.arg: var[n.arg] |= names(n.value) if n.arg in ('log', 'out') else set()
    def of(a): return names(a) | {f for x in ast.walk(a) if isinstance(x, ast.Name) for f in var.get(x.id, ())}
    for n in ast.walk(tree):
        if not isinstance(n, ast.Call): continue
        f = n.func.attr if isinstance(n.func, ast.Attribute) else n.func.id if isinstance(n.func, ast.Name) else ''; A = [a for a in n.args] + [k.value for k in n.keywords]
        if f == 'open' and n.args:
            m = next((a.value for a in A[1:] if isinstance(a, ast.Constant) and isinstance(a.value, str) and re.match(r'^[rwaxbt+U]{1,3}$', a.value)), 'r'); (W if m[0] in 'wax' or '+' in m else R).update(of(n.args[0]))
        elif f in ('dump', 'save', 'savez', 'savez_compressed', 'tofile', 'write_text', 'write_bytes', 'imwrite', 'rename', 'replace') and n.args:
            for a in n.args: W.update(names(a) if not (isinstance(a, ast.Call)) else set())
        elif f in ('isfile', 'exists', 'load', 'imread', 'loadtxt', 'getmtime', 'getsize', 'read_text', 'read_bytes', 'J', 'jload', 'fromfile') and n.args: R.update(of(n.args[0]))
        elif f == 'dict' or f == 'set_editor_property': R.update(x for k in n.keywords if k.arg == 'filename' for x in of(k.value))
    return all_, R, W
def main():
    rows, n = [], collections.Counter()
    for part in ('game', 'imports'):
        for f in sorted(os.listdir(os.path.join(ROOT, part))):
            if not f.endswith('.py'): continue
            try: a, r, w = use(open(os.path.join(ROOT, part, f), encoding='utf-8', errors='replace').read())
            except SyntaxError: continue
            n['names'] += len(a); only = sorted(w & a - r); n['only written'] += len(only); both = sorted(w & r & a); n['read and written'] += len(both); n['read'] += len(r & a - w); rest = sorted(a - r - w); n['only named'] += len(rest)
            if only or both: rows.append('| %s/%s | %s | %s |' % (part, f[:-3], ', '.join(only) or '-', ', '.join(both) or '-'))
    print('# Files that scripts write, not read\n\n`SCRIPTS.md` lists every file name in a script under "reads". Of the %d names %d are only read, %d are read and written, **%d are only written** (logs, lists for the next step), and for %d the code doesn\'t show it in one step (names put together elsewhere). Made by `python3 scripts_files.py` from the syntax trees.\n\n| script | only writes | reads and writes |\n|---|---|---|' % (n['names'], n['read'], n['read and written'], n['only written'], n['only named'])); print('\n'.join(rows))
if __name__ == '__main__': main()
