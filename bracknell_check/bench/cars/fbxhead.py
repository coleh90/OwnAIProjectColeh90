"""Small binary FBX reader (own code): header settings, model transforms, geometry bounds, layers, materials. Memory-light."""
import struct, zlib, sys, os, json, array
def read(path, want_arrays=True):
    d = open(path, 'rb').read(); assert d[:18] == b'Kaydara FBX Binary', path
    ver = struct.unpack_from('<I', d, 23)[0]; big = ver >= 7500
    def node(p):
        if big: end, n, l = struct.unpack_from('<QQQ', d, p); p += 24
        else: end, n, l = struct.unpack_from('<III', d, p); p += 12
        nl = d[p]; p += 1; name = d[p:p+nl].decode('latin1'); p += nl
        if end == 0: return None, p
        props = []; q = p
        for _ in range(n):
            t = chr(d[q]); q += 1
            if t in 'YCIFDL':
                f, s = {'Y': ('<h', 2), 'C': ('<?', 1), 'I': ('<i', 4), 'F': ('<f', 4), 'D': ('<d', 8), 'L': ('<q', 8)}[t]
                props.append(struct.unpack_from(f, d, q)[0]); q += s
            elif t in 'SR':
                L = struct.unpack_from('<I', d, q)[0]; q += 4; v = d[q:q+L]; q += L; props.append(v.decode('utf8', 'replace') if t == 'S' else v)
            elif t in 'fdlib':
                cnt, enc, cl = struct.unpack_from('<III', d, q); q += 12
                if want_arrays:
                    raw = d[q:q+cl]; raw = zlib.decompress(raw) if enc else raw
                    props.append(array.array({'f': 'f', 'd': 'd', 'l': 'q', 'i': 'i', 'b': 'b'}[t], raw))
                else: props.append(('array', t, cnt))
                q += cl
            else: raise ValueError(t)
        ch = []; p += l
        while p < end:
            c, p = node(p)
            if c is None: break
            ch.append(c)
        return (name, props, ch), end
    p = 27; top = []
    while p < len(d) - 200:
        c, p = node(p)
        if c is None: break
        top.append(c)
    return ver, top
def find(ns, n): return [c for c in ns if c[0] == n]
def props70(n):
    out = {}
    for c in n[2]:
        if c[0] == 'Properties70':
            for q in c[2]: out[q[1][0]] = q[1][4:]
    return out
if __name__ == '__main__':
    for f in sys.argv[1:]:
        ver, top = read(f); print('==', f, os.path.getsize(f), 'version', ver)
        gs = props70(find(top, 'GlobalSettings')[0]); print('  settings', {k: gs[k][0] for k in ('UpAxis', 'UpAxisSign', 'FrontAxis', 'FrontAxisSign', 'CoordAxis', 'CoordAxisSign', 'UnitScaleFactor', 'OriginalUnitScaleFactor') if k in gs})
        hd = find(top, 'FBXHeaderExtension')
        for h in hd:
            for c in h[2]:
                if c[0] == 'Creator': print('  creator', c[1])
        ob = find(top, 'Objects')[0]; models = find(ob[2], 'Model'); geos = find(ob[2], 'Geometry'); mats = find(ob[2], 'Material')
        print('  models', len(models), 'geometries', len(geos), 'materials', len(mats), [m[1][1].split('\x00')[0] for m in mats][:12], 'other', sorted({c[0] for c in ob[2]}))
        for m in models[:3]:
            pr = props70(m); print('   model', m[1][1].split('\x00')[0], m[1][2], {k: pr[k] for k in ('Lcl Translation', 'Lcl Rotation', 'Lcl Scaling', 'PreRotation', 'GeometricScaling', 'RotationActive', 'InheritType') if k in pr})
        for g in geos[:3]:
            v = find(g[2], 'Vertices')[0][1][0]; mn = [min(v[i::3]) for i in range(3)]; mx = [max(v[i::3]) for i in range(3)]
            idx = find(g[2], 'PolygonVertexIndex')[0][1][0]; polys = sum(1 for i in idx if i < 0)
            print('   geo', g[1][1].split('\x00')[0], 'verts', len(v)//3, 'polys', polys, 'tris', len(idx) - 2*polys, 'raw min', [round(a, 3) for a in mn], 'max', [round(a, 3) for a in mx])
            print('     layers', [(c[0], [str(x[1][0]) for x in c[2] if x[0] in ('Name', 'MappingInformationType', 'ReferenceInformationType')]) for c in g[2] if c[0].startswith('LayerElement')])
            for c in g[2]:
                if c[0] == 'LayerElementColor':
                    a = find(c[2], 'Colors')[0][1][0]; print('     colour ranges', [(round(min(a[i::4]), 4), round(max(a[i::4]), 4)) for i in range(4)], 'distinct', len(set(a[0::4])))
                if c[0] == 'LayerElementUV':
                    a = find(c[2], 'UV')[0][1][0]; print('     uv', round(min(a[0::2]), 3), round(max(a[0::2]), 3), round(min(a[1::2]), 3), round(max(a[1::2]), 3))
