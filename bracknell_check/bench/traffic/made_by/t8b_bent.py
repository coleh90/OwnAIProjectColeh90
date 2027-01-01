"""plan of a street where lanes were bent round parked cars: the game's lane lines (work/lanes.pkl, white), the parked cars of the town (orange = bent round, red = on the take-out list, grey = not in a lane)
python -I scripts/t8b_bent.py [x y]   -> look/plan_bent_lane.png"""
import sys, os, pickle, glob, csv, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import tcommon as T, numpy as np, cv2
B = [(float(r['x_town_m']), float(r['y_town_m'])) for r in csv.DictReader(open(T.OUT + '/parked_cars_bent_round.csv'))]; TK = {(round(float(r['x_town_m']), 1), round(float(r['y_town_m']), 1)) for r in csv.DictReader(open(T.OUT + '/parked_cars_to_take_out.csv'))}; BS = {(round(x, 1), round(y, 1)) for x, y in B}
if len(sys.argv) > 2: cx, cy = float(sys.argv[1]), float(sys.argv[2])
else:
    A = np.array(B); from scipy.spatial import cKDTree
    n = cKDTree(A).query_ball_point(A, 40.0, return_length=True); cx, cy = A[int(np.argsort(n)[int(len(n) * .9)])]
R = 60.0; px = 9.0; W = int(2 * R * px); im = np.full((W, W, 3), 70, np.uint8)
def q(P): P = np.asarray(P, float); return np.stack([(P[:, 0] - cx + R) * px, (cy + R - P[:, 1]) * px], 1).astype(np.int32)
L = pickle.load(open(T.WORK + '/lanes.pkl', 'rb'))['lanes']
for n, v in L.items():
    P = v['P']
    if abs(P[0, 0] - cx) > R + 300 or abs(P[0, 1] - cy) > R + 300: continue
    cv2.polylines(im, [q(P[:, :2])], False, (110, 110, 110), int(1.8 * px), cv2.LINE_AA)
for n, v in L.items():
    P = v['P']
    if abs(P[0, 0] - cx) > R + 300 or abs(P[0, 1] - cy) > R + 300: continue
    cv2.polylines(im, [q(P[:, :2])], False, (255, 255, 255) if n[0] != ':' else (200, 200, 230), 1, cv2.LINE_AA)
K = json.load(open(T.ROOT + '/../cars/out/unreal_drive/drive_kinds.json'))['kinds']
for gdir, dy in (('/home/claude/bracknell/houses/work/ground_tile_w2', 0.0), ('/home/claude/bracknell/houses_n/work/ground_tile_w1', 5000.0)):
    f = gdir + '/g_%d_%d.pkl' % (int(cx // 1000) * 1000, int((cy - dy) // 1000) * 1000)
    if not os.path.exists(f) or (dy > 0) != (cy >= 5000): continue
    for c in pickle.load(open(f, 'rb')).get('cars') or []:
        x, y, yaw = float(c[1]), float(c[2]) + dy, float(c[4])
        if abs(x - cx) > R or abs(y - cy) > R: continue
        b = K.get(c[0], K['hatch'])['box']; hl = b['length'] / 200; hw = b['width'] / 200; ca, sa = math.cos(yaw), math.sin(yaw); k = (round(x, 1), round(y, 1))
        cv2.fillPoly(im, [q([(x + ca * u - sa * w, y + sa * u + ca * w) for u, w in ((hl, hw), (hl, -hw), (-hl, -hw), (-hl, hw))])], (0, 150, 255) if k in BS else (60, 60, 230) if k in TK else (150, 150, 150), cv2.LINE_AA)
cv2.putText(im, 'lanes bent round parked cars at x %d y %d (120 m square): white = lane lines, grey band = a car\'s width; orange = bent round, red = to take out' % (cx, cy), (8, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (255, 255, 255), 1, cv2.LINE_AA)
cv2.imwrite(T.ROOT + '/look/plan_bent_lane.png', im); print('plan at', cx, cy)
