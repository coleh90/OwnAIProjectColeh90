"""shared: paths, python path for the SUMO tools, the region (whole model: town and Crowthorne).      crow_moving helper, 26 Dec 2026, after next/traffic/scripts/tcommon.py
WHICH REGION: environment variable REGION: all (town and Crowthorne; work/, out/) or town (the town alone, on its own net and simulation of 25 December, only new heights, bends and filters; work_town/, out_town/).
WHICH GROUND: environment variable GDIR (default ground_tile_ks), as in ../buses."""
import os, sys, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGION = os.environ.get('REGION', 'all'); WORK = ROOT + '/' + (os.environ.get('CARS_WORK') or ('work_town' if REGION == 'town' else 'work'));          # CARS_WORK: another work folder, for trials
OUT = ROOT + ('/out_town' if REGION == 'town' else '/out'); OLDT = '/home/claude/bracknell/next/traffic'; LIB = OLDT + '/lib'          # SUMO 1.29.0.1 is installed there; it is only used, not copied
SUMO_HOME = LIB + '/sumo'; os.environ['SUMO_HOME'] = SUMO_HOME
BIN = SUMO_HOME + '/bin'
BUSES = ROOT + '/../buses'
for p in (LIB, SUMO_HOME + '/tools'):
    if p not in sys.path: sys.path.insert(0, p)
if BUSES + '/scripts' not in sys.path: sys.path.append(BUSES + '/scripts')
import bl                                       # drawn(x, y, m), TILES, tile_file(), load(): the bus helper's part of this folder
XMIN, YMIN, XMAX, YMAX = -3000.0, -2000.0, 5000.0, 7000.0          # the box round everything drawn (Crowthorne: x < 0 or y < 0)
RECTS = [(0.0, 0.0, 5000.0, 7000.0), (-3000.0, -2000.0, 2000.0, 0.0), (-1000.0, 0.0, 0.0, 1000.0)]          # the drawn parts: town, Crowthorne, the square of Buckler's Park
TIMES = ['0430', '0540', '0800', '1400', '1730', '2020', '2135', '2210', '2345']
NETPKL = BUSES + '/work/net_all.pkl'; TRACKS = BUSES + '/out/tracks_for_traffic.pkl'
if REGION == 'town': XMIN, YMIN = 0.0, 0.0; RECTS = RECTS[:1]
def drawn(x, y):
    """inside what the model draws, of the region worked on"""
    if REGION != 'town': return bl.drawn(x, y)
    x = np.asarray(x, float); y = np.asarray(y, float); return (x >= 0) & (x < XMAX) & (y >= 0) & (y < YMAX)
def region():
    import shapely
    return shapely.unary_union([shapely.box(*r) for r in RECTS])
_R = None
def edge_dist(x, y):
    """metres to the outer edge of what is drawn (the old edge between the town and Crowthorne does not count)"""
    global _R
    import shapely
    if _R is None: _R = region().boundary; shapely.prepare(_R)
    return float(_R.distance(shapely.Point(x, y)))
DRIVE_KINDS = '/home/claude/bracknell/next/cars/out/unreal_drive/drive_kinds.json'
def parked_lists():
    """the parked cars of every ground square: (part and file, dx, dy, list); own metres + (dx, dy) = town metres.  Kept small in work/parked_<ground>.pkl, the squares are big."""
    import pickle, glob
    f = ROOT + '/work/parked_%s.pkl' % bl.GDIR
    if not os.path.exists(f):
        L = []
        for (tx, ty) in sorted(bl.TILES):
            p, dx, dy = bl.tile_file('g', tx, ty); G = bl.load(p); L.append((bl.TILES[(tx, ty)][0] + '/' + os.path.basename(p), dx, dy, [tuple(c[:5]) for c in (G.get('cars') or [])])); del G
        pickle.dump(L, open(f, 'wb'))
    L = pickle.load(open(f, 'rb')); return L if REGION != 'town' else [q for q in L if q[0][0] != 'C']
