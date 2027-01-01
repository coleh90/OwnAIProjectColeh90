"""Colours of the older trains (sRGB by eye from open photos, SEEN.md): the present train's table (mats701.py, unchanged copy) and what is new.
PAINT: scheme -> colour of every zone tz_...; a scheme is a table, never another shape.  Colours only: no operator's marks anywhere."""
import mats701 as MT, r_core as R
L = R.lin; INSIDE = dict(MT.INSIDE); OUTSIDE = dict(MT.OUTSIDE); GLASS = dict(MT.GLASS)
OUTSIDE.update(tr_frame=dict(col=L(66, 60, 54), rough=.85), tr_black=dict(col=L(18, 18, 20), rough=.5), tr_lining2=dict(col=L(126, 128, 126), rough=.7), tr_exhaust=dict(col=L(70, 62, 54), rough=.8), tr_led5=dict(col=L(255, 168, 48), glow=.95))
INSIDE.update(ro_red=dict(col=L(150, 28, 36), rough=.95), ro_blue=dict(col=L(52, 50, 92), rough=.95), ro_shell=dict(col=L(166, 168, 170), rough=.45), ro_cream=dict(col=L(214, 210, 200), rough=.5), ro_white=dict(col=L(220, 219, 212), rough=.5), ro_dado=dict(col=L(38, 44, 104), rough=.55), ro_floor=dict(col=L(52, 56, 72), rough=.85), ro_floor2=dict(col=L(104, 106, 110), rough=.8), ro_mat=dict(col=L(92, 94, 98), rough=.8),
    ro_pole=dict(col=L(240, 150, 26), rough=.32, gloss=.05), ro_pole2=dict(col=L(176, 200, 220), rough=.35, gloss=.05), ro_loop=dict(col=L(206, 208, 206), rough=.4), ro_table=dict(col=L(196, 198, 198), rough=.4, gloss=.03), ro_gold=dict(col=L(214, 160, 70), rough=.6), ro_line=dict(col=L(228, 230, 232), rough=.6))
GLASS.update(tr_glass=(.52, .57, .56), tr_glass_cab=(.50, .60, .58))
PAINT = dict(
    white2008=dict(tz_side=L(232, 234, 232), tz_foot=L(34, 48, 92), tz_foot2=L(40, 86, 160), tz_line=L(206, 92, 44), tz_winband=L(62, 66, 76), tz_door=L(198, 30, 42), tz_cant=L(86, 96, 156), tz_roof=L(152, 154, 156), tz_module=L(140, 146, 166), tz_end=L(60, 62, 68), tz_red=L(212, 30, 44), tz_orange=L(240, 146, 30), tz_front=L(252, 198, 10), tz_cap=L(212, 215, 216), tz_lampb=L(158, 164, 170)),
    blue2008=dict(tz_side=L(40, 43, 108), tz_foot=L(30, 32, 78), tz_door=L(180, 32, 78), tz_roof=L(180, 182, 182), tz_end=L(44, 44, 52), tz_wave1=L(206, 36, 120), tz_wave2=L(76, 172, 222), tz_wave3=L(226, 226, 234), tz_front=L(246, 178, 12), tz_band5=L(32, 32, 78), tz_guard=L(34, 50, 120), tz_gold=L(214, 168, 52), tz_cantl=L(222, 110, 52)))
def outside(scheme): T = dict(OUTSIDE); T.update({k: dict(col=c, rough=.24, gloss=.045) for k, c in PAINT[scheme].items()}); T.update({k: dict(T[k], rough=.6, gloss=0.) for k in ('tz_roof', 'tz_end', 'tz_module') if k in T}); return T
def table(scheme): return {**INSIDE, **outside(scheme)}
def grey(m, T):
    c = (T.get(m) or T.get(m.split(':')[0]) or dict(col=(.5, .5, .5)))['col']; return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]
