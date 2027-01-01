"""what the screen shows, drawn with Pillow through the same calls"""
import os, sys, types, math; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]; import numpy as np
from PIL import Image, ImageDraw, ImageFont
U = types.ModuleType('unreal'); IM = [None]
class V2:
    def __init__(s, x=0., y=0.): s.x, s.y = x, y
class Col:
    def __init__(s, *c): s.c = c
g = lambda c: tuple(int(255 * (12.92 * v if v < .0031308 else 1.055 * v ** (1 / 2.4) - .055)) for v in c.c[:3])
F = lambda k: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', max(6, int(12 * k * .8)))
class Canvas:
    def draw_line(s, a, b, t=1., c=None): ImageDraw.Draw(IM[0]).line([(a.x, a.y), (b.x, b.y)], fill=g(c), width=max(1, int(round(t))))
    def clipped_text_size(s, f, t, k): b = F(k.x).getbbox(t); return V2(b[2], 14 * k.y)
    def draw_text(s, f, t, p, k, c, *r): assert len(r) == 7; ImageDraw.Draw(IM[0]).text((p.x, p.y), t, fill=g(c), font=F(k.x))
class RL:
    create_render_target2d = staticmethod(lambda w, a, b, f: 'rt')
    clear_render_target2d = staticmethod(lambda w, rt, c: IM.__setitem__(0, Image.new('RGB', (640, 370), g(c))))
    begin_draw_canvas_to_render_target = staticmethod(lambda w, rt: (Canvas(), V2(640, 370), 'ctx')); end_draw_canvas_to_render_target = staticmethod(lambda w, c: None)
class Mid:
    def set_texture_parameter_value(s, a, b): assert a == 'Screen'
class Comp:
    def get_path_name(s): return 'c'
    def create_dynamic_material_instance(s, i, m): return Mid()
U.Vector2D = V2; U.LinearColor = Col; U.RenderingLibrary = RL; U.load_object = lambda o, p: p; U.TextureRenderTargetFormat = types.SimpleNamespace(RTF_RGBA8=1); U.log_warning = lambda s: print('WARN', s); sys.modules['unreal'] = U
import nav_r1 as N, time
sys.modules['ride_r2'] = types.SimpleNamespace(_clock=lambda w: 8 * 3600 + 27 * 60.); W = types.SimpleNamespace(get_path_name=lambda: 'w'); names = {}
sys.modules['places_r1'] = types.SimpleNamespace(street=lambda x, y: names[(x, y)]); out = Image.new('RGB', (1300, 760), (40, 40, 40)); L = [('Ringmead', 486900., 167030., 30.), ('Station Roundabout', 487010., 168940., 100.), ('New Forest Ride', 488745., 167384., 200.), ('Skimped Hill Lane', 486800., 169210., 10.)]
for i, (n, e, no, yaw) in enumerate(L):
    x, y = (e - 488000) * 100, (168000 - no) * 100; names[(x, y)] = n + ', somewhere'; N.S['t'] = 0; t = time.perf_counter(); N.tick(W, Comp(), x, y, yaw, 13.2, .4); dt = time.perf_counter() - t; print(n, len(N.lines(x, y, yaw)), 'lines, %.2f ms with Pillow' % (dt * 1000), 'bad', N.S['bad']); out.paste(IM[0], (8 + (i % 2) * 648, 8 + (i // 2) * 378))
t = time.perf_counter(); [N.lines(x, y, a) for a in range(200)]; print('sums alone %.2f ms a drawing' % ((time.perf_counter() - t) * 5)); out.save('look_old.png')
