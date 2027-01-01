"""Where the recorded people walk, as plans (job 47).     python3 draw_walkers.py [1400 ...] [--at 1800]      -> look/plan_<time>.jpg          needs numpy, matplotlib, shapely
Left the whole drawn town, right the town centre.  Thin lines: where somebody walks in that hour (the darker, the more often); dots: who is where at one moment."""
import os, sys
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection, PolyCollection
import check_walkers as CK, ways as WY
HERE = os.path.dirname(os.path.abspath(__file__)); A = [a for a in sys.argv[1:] if a.isdigit() and len(a) == 4 and a != (sys.argv[sys.argv.index('--at') + 1] if '--at' in sys.argv else '')]; AT = float(sys.argv[sys.argv.index('--at') + 1]) if '--at' in sys.argv else 1800.0
KIND = dict(town=('about in the town', '#1f4e79'), centre=('shopping', '#c55a11'), talk=('standing and talking', '#7f6000'), bus=('by bus', '#2e7d32'), train=('by train', '#7b1fa2'))
def draw(label, W, folder=None):
    P = CK.People(os.path.join(folder or os.environ.get('WALKERS', HERE), 'walkers_%s.bin' % label), 1.0); kind = [k for k, n in P.h['kinds'].items() for _ in range(n)] if False else None; fig, axs = plt.subplots(1, 2, figsize=(17, 9.6), gridspec_kw=dict(width_ratios=[1, 1.25]))
    roads = [np.array(L.coords) for L, t in W.road]; tracks = [np.c_[P.x[i], P.y[i]][~np.isnan(P.x[i])][::3] for i in range(P.N)]; tracks = [t for t in tracks if len(t) > 1]; k = int(AT); x, y, a = P.x[:, k], P.y[:, k], P.a[:, k]; go = P.st[:, k] != 1; here = ~np.isnan(x)
    for ax, (x0, x1, y0, y1), name in ((axs[0], (-3300, 1750, 1950, -3450), 'The drawn town'), (axs[1], (-1260, -700, -900, -1560), 'The town centre')):
        ax.set_facecolor('#f6f4ef'); ax.add_collection(LineCollection(roads, colors='#d9d4c7', linewidths=1.2 if ax is axs[0] else 6)); ax.add_collection(PolyCollection([np.array(q.exterior.coords) for q, _ in W.areas], facecolors='#ece3d0', edgecolors='none')); ax.add_collection(LineCollection(tracks, colors='#1f4e79', alpha=.10 if ax is axs[1] else .22, linewidths=.9))
        ax.plot(x[here & go], y[here & go], 'o', ms=3.2 if ax is axs[0] else 6, color='#c00000', mec='white', mew=.4, label='walking'); ax.plot(x[here & ~go], y[here & ~go], 's', ms=2.8 if ax is axs[0] else 5, color='#202020', mec='white', mew=.4, label='standing')
        ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([]); ax.set_title(name, loc='left', fontsize=12, color='#333333'); [s.set_visible(False) for s in ax.spines.values()]; L = 1000 if ax is axs[0] else 100; ax.plot([x0 + (x1 - x0) * .04, x0 + (x1 - x0) * .04 + L], [y0 - (y0 - y1) * .03] * 2, color='#333333', lw=2); ax.text(x0 + (x1 - x0) * .04, y0 - (y0 - y1) * .04, '%d m' % L, fontsize=9, color='#333333')
    axs[1].legend(loc='lower right', frameon=False, fontsize=10); m = int(round(P.h['clock'] + AT)) // 60; fig.suptitle('%s:%s to one hour later: %d people in the file, %d of them out at %02d:%02d.  The game shows half of them.' % (label[:2], label[2:], P.N, here.sum(), m // 60 % 24, m % 60), x=.02, ha='left', fontsize=14, color='#222222'); fig.text(.02, .015, 'Roads and paths (c) OpenStreetMap contributors, ODbL 1.0.  Blue lines: where somebody walks in that hour.  Made-up people.', fontsize=9, color='#555555'); fig.tight_layout(rect=(0, .03, 1, .97)); os.makedirs(os.path.join(HERE, 'look'), exist_ok=True); f = os.path.join(HERE, 'look', 'plan_%s.jpg' % label); fig.savefig(f, dpi=95, pil_kwargs=dict(quality=84)); plt.close(fig); print(f, os.path.getsize(f) // 1024, 'kB')
if __name__ == '__main__':
    W = WY.Ways(say=lambda *a: None)
    for l in A or ['0800', '1400', '1730', '2135']: draw(l, W)
