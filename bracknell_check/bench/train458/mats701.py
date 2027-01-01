"""Materials of the ten-coach train: every colour stands here once (sRGB by eye from photos, SEEN.md), so another paint scheme is another table, never another shape.
INSIDE: name -> dict(col, rough, metal, gloss (share of mirror image head on), tex (picture made by pics701.py), size (metres of one repeat), glow (shines by itself), two)
PAINT: scheme -> colours of the outside.   'ri_signs:<name>' and the screens are places on a picture sheet"""
import r_core as R
L = R.lin
INSIDE = dict(
    ri_fabric=dict(col=L(52, 57, 92), rough=.95), ri_leather=dict(col=L(72, 76, 84), rough=.55), ri_seam=dict(col=L(28, 31, 52), rough=.9), ri_shell=dict(col=L(212, 210, 204), rough=.42), ri_handle=dict(col=L(16, 148, 214), rough=.28, gloss=.05), ri_under=dict(col=L(58, 60, 63), rough=.6),
    ri_wall=dict(col=L(160, 160, 157), rough=.5), ri_cream=dict(col=L(222, 219, 210), rough=.45), ri_ceil=dict(col=L(170, 172, 173), rough=.5), ri_slot=dict(col=L(116, 118, 120), rough=.6), ri_dado=dict(col=L(88, 90, 92), rough=.55), ri_frame=dict(col=L(146, 146, 143), rough=.45), ri_joint=dict(col=L(38, 38, 39), rough=.8),
    ri_steel=dict(col=L(186, 180, 170), rough=.32, metal=.9, gloss=.30), ri_alu=dict(col=L(176, 176, 172), rough=.45, metal=.8, gloss=.12), ri_metalgrey=dict(col=L(128, 128, 125), rough=.42, metal=.5, gloss=.05), ri_rail=dict(col=L(118, 120, 122), rough=.4, metal=.5, gloss=.05), ri_pole=dict(col=L(24, 28, 40), rough=.25, gloss=.05), ri_black=dict(col=L(20, 20, 22), rough=.6), ri_gloss=dict(col=L(14, 14, 16), rough=.18, gloss=.05),
    ri_floor=dict(col=L(50, 60, 88), rough=.62), ri_mat=dict(col=L(150, 156, 158), rough=.8), ri_mat2=dict(col=L(40, 41, 44), rough=.8), ri_yellow=dict(col=L(244, 200, 24), rough=.55), ri_wood=dict(col=L(222, 200, 164), rough=.4, gloss=.03), ri_edge=dict(col=L(112, 110, 106), rough=.45),
    ri_light=dict(col=(1., .93, .82), glow=1.7), ri_scr_big=dict(col=L(214, 230, 240), glow=.95), ri_scr_small=dict(col=L(190, 220, 240), glow=.95), ri_ring=dict(col=L(40, 90, 50), rough=.4))
INSIDE['ri_signs'] = dict(col=L(200, 200, 200), rough=.6)
for n, q in dict(socket=(40, 41, 43), arrows=(214, 212, 205), speaker=(46, 46, 48), green=(20, 122, 62), red=(196, 34, 34), exit=(20, 130, 66), litter=(236, 238, 238), map=(232, 234, 234), safety=(232, 232, 226), line=(236, 238, 238), rose=(150, 152, 153)).items(): INSIDE['ri_signs:' + n] = dict(col=L(*q), rough=.6)
GLASS = dict(ri_glass=(.86, .90, .89), ri_rackglass=(.90, .93, .92))
def grey(m, T=INSIDE):
    c = (T.get(m) or T[m.split(':')[0]])['col']; return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]


# ------------------------------------------------ outside: things that are the same in every scheme
OUTSIDE = dict(tr_rubber=dict(col=L(24, 24, 26), rough=.65), tr_seal=dict(col=L(104, 108, 112), rough=.4, metal=.5, gloss=.05), tr_dark=dict(col=L(26, 27, 30), rough=.7), tr_joint=dict(col=L(52, 56, 62), rough=.7), tr_joint2=dict(col=L(150, 156, 162), rough=.5), tr_metal=dict(col=L(158, 158, 154), rough=.4, metal=.8, gloss=.12), tr_yellow=dict(col=L(238, 200, 30), rough=.5), tr_green=dict(col=L(24, 130, 70), rough=.5), tr_white=dict(col=L(230, 230, 226), rough=.5),
    tr_amber=dict(col=L(226, 132, 26), rough=.3, gloss=.05), tr_led_side=dict(col=L(255, 176, 60), glow=.9), tr_slot=dict(col=L(40, 42, 44), rough=.8), tr_dome=dict(col=L(226, 228, 228), rough=.4), tr_sole=dict(col=L(32, 33, 36), rough=.75), tr_under=dict(col=L(44, 42, 40), rough=.85), tr_boxdark=dict(col=L(58, 57, 55), rough=.8), tr_boxpale=dict(col=L(176, 172, 160), rough=.7), tr_beam=dict(col=L(196, 188, 168), rough=.75),
    tr_wheel=dict(col=L(58, 46, 38), rough=.75), tr_tread=dict(col=L(176, 176, 176), rough=.25, metal=1., gloss=.4), tr_disc=dict(col=L(92, 88, 84), rough=.45, metal=.7, gloss=.08), tr_hub=dict(col=L(48, 46, 46), rough=.6), tr_bellow=dict(col=L(30, 30, 32), rough=.6), ri_folds=dict(col=L(122, 134, 126), rough=.7), tr_ring=dict(col=L(196, 60, 40), rough=.4), tr_gloss=dict(col=L(12, 13, 16), rough=.08, gloss=.05), tr_lamp_w=dict(col=(1., .97, .92), glow=4.), tr_lamp_r=dict(col=(1., .04, .03), glow=1.6), tr_lamp_off=dict(col=L(196, 202, 206), rough=.12, gloss=.10), tr_lamp_roff=dict(col=L(110, 16, 18), rough=.15, gloss=.06), tr_house=dict(col=L(34, 36, 40), rough=.35, gloss=.04), tr_led=dict(col=L(255, 168, 48), glow=.95), tr_skirt=dict(col=L(30, 31, 34), rough=.7), tr_cabwall=dict(col=L(118, 120, 122), rough=.7), tr_desk=dict(col=L(60, 62, 66), rough=.6), tr_seat=dict(col=L(38, 42, 58), rough=.9), tr_blue=dict(col=L(40, 96, 180), rough=.5))
# paint schemes: zone -> colour.  Colours only, no operator's marks anywhere
PAINT = dict(today=dict(tz_side=L(198, 209, 221), tz_band=L(17, 31, 58), tz_line=L(238, 216, 58), tz_roof=L(206, 213, 220), tz_door=L(17, 27, 48), tz_doorcab=L(198, 209, 221), tz_strip=L(48, 158, 222), tz_cab=L(18, 36, 66), tz_cap=L(18, 36, 66), tz_front=L(242, 214, 46), tz_valance=L(18, 34, 62)))
def outside(scheme='today'): T = dict(OUTSIDE); T.update({k: dict(col=c, rough=.22, gloss=.045) for k, c in PAINT[scheme].items()}); return T
for n, q in dict(warn=(244, 200, 30), mind=(236, 200, 40)).items(): INSIDE['ri_signs:' + n] = dict(col=L(*q), rough=.6)
GLASS.update(tr_glass=(.58, .62, .62), tr_glass_cab=(.34, .37, .38))
