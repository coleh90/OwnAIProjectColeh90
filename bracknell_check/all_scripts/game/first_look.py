"""Claude, 25 Dec 2026: the first pictures of the joined map (editor view, nothing is saved)."""
import unreal, shots_r10 as s
R = lambda yaw, pitch=0.0: unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw)
A = dict(
 pye1=dict(eye=(37360, 104760, 8540), target=(38500, 104600, 8630), fov=74), pye2=dict(eye=(33490, 105150, 8650), rot=R(-171.2, 2), fov=78),
 ride=dict(eye=(-40100, 185900, 10565), rot=R(53.3, 0), fov=74), ride2=dict(eye=(-16550, 217050, 10688), rot=R(-125.4, 2), fov=74), bend=dict(eye=(-35400, 216150, 11507), rot=R(126.4, 10.9), fov=74),
 manor=dict(eye=(-65930, -131380, 8435), rot=R(-124.7, 5), fov=76), trinity=dict(eye=(-65850, -128770, 8365), rot=R(157.5, 6.9), fov=78), college=dict(eye=(-68220, -131260, 8493), rot=R(-9.6, 7), fov=80),
 bull=dict(eye=(-102500, -136450, 7490), rot=R(-126, 6.9), fov=78), union=dict(eye=(-93079, -135407, 7787), rot=R(-79.8, 4), fov=78), princess=dict(eye=(-96840, -118460, 7704), rot=R(120.9, 4.2), fov=78), station=dict(eye=(-113781, -95373, 7765), rot=R(-19.1, 7.8), fov=78), busst=dict(eye=(-103300, -100650, 7958), rot=R(-71.1, 1), fov=78),
 park=dict(eye=(-92417, 113307, 8130), rot=R(78.2, 6.9), fov=76), lawn=dict(eye=(-91899, 124854, 8142), rot=R(-97.2, 4.2), fov=76), royal=dict(eye=(-116140, -3590, 7843), rot=R(147.1, 9.7), fov=76), michaels=dict(eye=(-170210, 36410, 7915), rot=R(-19.7, 12), fov=78), square=dict(eye=(22330, -20670, 8171), rot=R(-22.1, 7), fov=78), leisure=dict(eye=(-75240, 29160, 8125), rot=R(122.2, 6.4), fov=78), lookout=dict(eye=(-28970, 188170, 10550), rot=R(128.2, 5.2), fov=78), heron=dict(eye=(68245, -45701, 7366), rot=R(7.8, 2.5), fov=78),
 west=dict(eye=(-296500, 137900, 8240), rot=R(180, 0), fov=84), north=dict(eye=(-69500, -196500, 8160), rot=R(-90, 0), fov=84), east=dict(eye=(196500, -92000, 8560), rot=R(0, 0), fov=84), south=dict(eye=(-231400, 296500, 10975), rot=R(90, 0), fov=84),
 reef1=dict(eye=(-12000, 168000, 9600), target=(-4000, 153000, 9400), fov=78), reef_air=dict(eye=(-30000, 190000, 16000), target=(-4000, 153000, 9000), fov=60),
 air_pye=dict(eye=(22000, 122000, 13500), target=(38000, 100000, 8200), fov=64), air_all=dict(eye=(-50000, 520000, 260000), target=(-50000, 60000, 8000), fov=60), air_centre=dict(eye=(-125000, -95000, 19000), target=(-92000, -140000, 7600), fov=60))
def go(*names, tag='', ticks=60, size=(1600, 1000)):
    L = [dict(A[n], name=(tag + '_' if tag else '') + n, size=size, ticks=ticks) for n in (names or A)]; s.shots(L); print(len(L), 'pictures ordered')
