"""plan of a piece of the network (lanes, signals), optionally with cars: python -I scripts/tplan.py x0 y0 x1 y1 out.png"""
import sys, os, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import tcommon as T, numpy as np, cv2
_net = None
def net():
    global _net
    if _net is None:
        import sumolib; _net = sumolib.net.readNet(T.WORK + '/net/town.net.xml', withInternal=True)
    return _net
def plan(x0, y0, x1, y1, out, cars=None, px=None, title=''):
    px = px or min(6.0, 1100 / max(x1 - x0, y1 - y0)); W = int((x1 - x0) * px); H = int((y1 - y0) * px); im = np.full((H, W, 3), 235, np.uint8)
    def q(P): P = np.asarray(P, float); return np.stack([(P[:, 0] - x0) * px, (y1 - P[:, 1]) * px], 1).astype(np.int32)
    n = net()
    for e in n.getEdges(withInternal=True):
        bb = e.getBoundingBox()
        if bb[2] < x0 or bb[0] > x1 or bb[3] < y0 or bb[1] > y1: continue
        for l in e.getLanes():
            P = q([p[:2] for p in l.getShape()]); cv2.polylines(im, [P], False, (120, 120, 120) if not e.getID().startswith(':') else (160, 150, 150), max(1, int(l.getWidth() * px)), cv2.LINE_AA)
    for e in n.getEdges(withInternal=True):
        bb = e.getBoundingBox()
        if bb[2] < x0 or bb[0] > x1 or bb[3] < y0 or bb[1] > y1: continue
        for l in e.getLanes():
            P = q([p[:2] for p in l.getShape()]); cv2.polylines(im, [P], False, (200, 200, 200) if not e.getID().startswith(':') else (190, 170, 170), 1, cv2.LINE_AA)
            if not e.getID().startswith(':') and len(P) > 1: cv2.arrowedLine(im, tuple(int(v) for v in P[-2]), tuple(int(v) for v in P[-1]), (90, 90, 200), 1, cv2.LINE_AA, tipLength=0.5)
    for nd in n.getNodes():
        x, y = nd.getCoord()
        if x0 < x < x1 and y0 < y < y1 and nd.getType() in ('traffic_light', 'traffic_light_right_on_red'): cv2.circle(im, tuple(int(v) for v in q([(x, y)])[0]), 5, (0, 160, 255), 2)
    for c in cars or []:
        x, y, h, L, w, col = c; ch, sh = np.cos(h), np.sin(h); B = np.array([[0, w / 2], [0, -w / 2], [-L, -w / 2], [-L, w / 2]]); B = np.stack([x + B[:, 0] * ch - B[:, 1] * sh, y + B[:, 0] * sh + B[:, 1] * ch], 1)
        cv2.fillPoly(im, [q(B)], col, cv2.LINE_AA); cv2.polylines(im, [q(B)], True, (30, 30, 30), 1, cv2.LINE_AA)
    if title: cv2.putText(im, title, (8, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 0), 1, cv2.LINE_AA)
    cv2.imwrite(out, im)
if __name__ == '__main__':
    a = sys.argv; plan(float(a[1]), float(a[2]), float(a[3]), float(a[4]), a[5])
