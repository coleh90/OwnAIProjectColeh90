"""A stand-in for Unreal for the screen in the car, written anew for job 21.  It counts every call, notes every text and line of the last drawing,
can be told to fail at a given call, and draws with Pillow when asked.  Nothing of nav_look.py or test_nav.py is used."""
import sys, types
from PIL import Image, ImageDraw, ImageFont
CALLS = {}; WARN = []; TEXTS = []; LINES = []; FAIL = dict(what=None, left=0); PIC = dict(on=False, im=None); TIME = [0.0]
def _n(k):
    CALLS[k] = CALLS.get(k, 0) + 1
    if FAIL['what'] == k:
        if FAIL['left'] == 0: raise RuntimeError('stand-in: %s fails' % k)
        FAIL['left'] -= 1
class Vector2D:
    __slots__ = ('x', 'y')
    def __init__(s, x=0.0, y=0.0): s.x, s.y = float(x), float(y)
class LinearColor:
    __slots__ = ('r', 'g', 'b', 'a')
    def __init__(s, r=0.0, g=0.0, b=0.0, a=1.0): s.r, s.g, s.b, s.a = float(r), float(g), float(b), float(a)
def _rgb(c): f = lambda v: int(255 * max(0.0, min(1.0, 12.92 * v if v < .0031308 else 1.055 * v ** (1 / 2.4) - .055))); return f(c.r), f(c.g), f(c.b)
_F = {}
def _font(k):
    n = max(6, int(round(12 * k * .92)))
    if n not in _F: _F[n] = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', n)          # wider than Roboto: what fits here fits there
    return _F[n]
class Canvas:
    def draw_line(s, a, b, thickness=1.0, color=None):
        _n('draw_line'); LINES.append((a.x, a.y, b.x, b.y, thickness))
        if a.x != a.x or b.x != b.x or a.y != a.y or b.y != b.y: raise ValueError('a line that is no number')
        if PIC['on']: ImageDraw.Draw(PIC['im']).line([(a.x, a.y), (b.x, b.y)], fill=_rgb(color), width=max(1, int(round(thickness))))
    def clipped_text_size(s, font, text, scale): _n('clipped_text_size'); w = _font(scale.x).getlength(text) if text else 0.0; return Vector2D(w, 14.0 * scale.y)
    def draw_text(s, font, text, pos, scale, color, kerning, shadow, offset, cx, cy, outlined, oc):
        _n('draw_text')
        if not isinstance(text, str): raise TypeError('draw_text: %r' % (text,))
        w = _font(scale.x).getlength(text); TEXTS.append((text, pos.x, pos.y, pos.x + w, pos.y + 14.0 * scale.y))
        if PIC['on']: ImageDraw.Draw(PIC['im']).text((pos.x, pos.y), text, fill=_rgb(color), font=_font(scale.x))
class RenderingLibrary:
    @staticmethod
    def create_render_target2d(w, a, b, f): _n('create_render_target2d'); return types.SimpleNamespace(size=(a, b))
    @staticmethod
    def clear_render_target2d(w, rt, c):
        _n('clear_render_target2d'); TEXTS.clear(); LINES.clear()
        if rt is None: raise TypeError('no render target')
        if PIC['on']: PIC['im'] = Image.new('RGB', (640, 370), _rgb(c))
    @staticmethod
    def begin_draw_canvas_to_render_target(w, rt): _n('begin'); return Canvas(), Vector2D(640, 370), 'ctx'
    @staticmethod
    def end_draw_canvas_to_render_target(w, c): _n('end')
class _Mid:
    def set_texture_parameter_value(s, n, t): _n('set_texture'); assert n == 'Screen' and t is not None
class Screen:
    """the mesh of the screen in one car"""
    def __init__(s, name): s.name = name; s.mids = 0
    def get_path_name(s): _n('get_path_name'); return s.name
    def create_dynamic_material_instance(s, i, m): _n('create_mid'); s.mids += 1; return _Mid()
class World:
    def __init__(s, name='w'): s.name = name
    def get_path_name(s): _n('get_path_name'); return s.name
class GameplayStatics:
    @staticmethod
    def get_time_seconds(w): _n('get_time_seconds'); return TIME[0]
U = types.ModuleType('unreal')
for _k in (Vector2D, LinearColor, RenderingLibrary, GameplayStatics): setattr(U, _k.__name__, _k)
U.TextureRenderTargetFormat = types.SimpleNamespace(RTF_RGBA8=2)
def _load(outer, path): _n('load_object'); return path
U.load_object = _load; U.log_warning = lambda s: WARN.append(str(s)); U.log = lambda s: None
sys.modules['unreal'] = U
sys.modules['ride_r2'] = types.SimpleNamespace(_clock=lambda w: 14 * 3600 + 5 * 60.0)
sys.modules['places_r1'] = types.SimpleNamespace(street=lambda x, y: 'Some Street, Bracknell')
def cross_texts():
    """texts over each other or outside the screen, in the last drawing"""
    bad = [t for t in TEXTS if t[0] and (t[1] < 0 or t[2] < 0 or t[3] > 640 or t[4] > 370)]
    for i, a in enumerate(TEXTS):
        for b in TEXTS[i + 1:]:
            if a[0] and b[0] and a[1] < b[3] - .5 and b[1] < a[3] - .5 and a[2] < b[4] - .5 and b[2] < a[4] - .5: bad.append((a[0], b[0]))
    return bad
