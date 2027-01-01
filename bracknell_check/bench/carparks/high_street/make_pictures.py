"""Three pictures for High Street's materials (job 48), reckoned, not photographed.     python make_pictures.py     needs numpy, Pillow
  pictures/waffle_colour.jpg, waffle_normal.jpg   0.90 x 0.90 m: one deep square hollow in the underside of a deck, ribs 0.16 m wide round it.  Relief with green down, as Unreal wants it.  They repeat without a seam
  pictures/fin_mask.png                           0.10 x 0.10 m: round holes of 0.036 m, every 0.05 m, each row half a step on: white is metal, black is a hole"""
import os
import numpy as np
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pictures'); os.makedirs(OUT, exist_ok=True); rng = np.random.default_rng(48)
def grain(n, scale):
    """noise that repeats without a seam, between -1 and 1; scale: how many times a tile"""
    f = np.fft.fftfreq(n) * n; r = np.hypot(*np.meshgrid(f, f)); a = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n))) * np.exp(-(r / scale) ** 2)).real; return a / np.abs(a).max()
def waffle(n=1024, tile=.90, rib=.16, slope=.075, deep=.30):
    x = (np.arange(n) + .5) / n * tile - tile / 2; X, Y = np.meshgrid(x, x); q = np.maximum(np.abs(X), np.abs(Y)); edge = (tile - rib) / 2; t = np.clip((edge - q) / slope, 0, 1)          # 0 on the ribs, 1 on the ceiling of the hollow
    inner = edge - slope; near = np.minimum(inner - np.abs(X), inner - np.abs(Y)); corner = np.clip(near / .12, 0, 1); light = np.where(t <= 0, 1.0, np.where(t < 1, .70 - .30 * t, .40 + .16 * corner))          # the light comes from below: the deeper, the darker
    which = np.where(np.abs(X) > np.abs(Y), np.where(X > 0, .05, -.03), np.where(Y > 0, -.05, .03)); light = light + which * ((t > 0) & (t < 1)); rim = np.exp(-((q - edge) / .006) ** 2); light = light * (1 - .12 * rim)
    stain = .055 * grain(n, 5) + .035 * grain(n, 22) + .03 * grain(n, 240); pores = np.clip(grain(n, 150) - .55, 0, 1) * .5; c = np.array([160, 158, 152]) * ((light + stain * light - pores * light)[..., None]); Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'waffle_colour.jpg'), quality=90)
    h = -deep * t + .0012 * grain(n, 200) + .0015 * grain(n, 30); s = tile / n; gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * s); gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * s); g = np.hypot(gx, gy); k = np.minimum(1, 1.6 / np.maximum(g, 1e-9)); gx, gy = gx * k, gy * k; l = np.sqrt(1 + gx ** 2 + gy ** 2)          # no steeper than 58 degrees, or the picture breaks up
    N = np.stack([-gx / l, -gy / l, 1 / l], -1); Image.fromarray(((N * .5 + .5) * 255).round().astype(np.uint8)).save(os.path.join(OUT, 'waffle_normal.jpg'), quality=92)          # rows go down the picture, so y down means green down
def fin(n=256, tile=.10, step=.05, hole=.036):
    x = (np.arange(n) + .5) / n * tile; X, Y = np.meshgrid(x, x); row = np.floor(Y / step); u = (X + (row % 2) * step / 2) % step - step / 2; v = Y % step - step / 2; d = np.hypot(u, v) - hole / 2; a = np.clip(d / (tile / n) + .5, 0, 1); Image.fromarray((a * 255).astype(np.uint8)).save(os.path.join(OUT, 'fin_mask.png')); return 1 - a.mean()
if __name__ == '__main__': waffle(); print('holes: %.0f %% of the sheet' % (100 * fin())); print({f: os.path.getsize(os.path.join(OUT, f)) // 1024 for f in sorted(os.listdir(OUT))}, 'kB')
