"""The same eight as in ../people.py, now with MakeHuman's heads and hands (job 42, second round).  mh: what goes into mh.Human, and which skin, eyes, brows and hair they have; tint: (how bright, colour, how much of the picture's own colour goes) """
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import people
def smile(race, k, lids=.0): return {'expression/units/%s/mouth-corner-puller' % race: k, 'expression/units/%s/eye-left-slit' % race: lids, 'expression/units/%s/eye-right-slit' % race: lids}
MH = dict(
 woman_30=dict(years=31, races=dict(caucasian=1.), weight=.46, skin='young_lightskinned_female_diffuse2.png', tint=(.97, (1, .95, .91), 0), eye='green', brow='eyebrow006', lash='eyelashes01', hair='ponytail01', hairtint=(.95, (1, .93, .85), .15),
   shape={'head/head-oval': .5, 'cheek/cheek-bones-incr': .25, 'nose/nose-scale-horiz-decr': .2, 'nose/nose-point-up': .25, 'eyes/eye-scale-incr': .2, 'mouth/mouth-upperlip-height-incr': .15, **smile('caucasian', .30)}),
 man_36=dict(elbow=.12, years=36, races=dict(caucasian=1.), weight=.56, muscle=.55, skin='young_lightskinned_male_diffuse.png', eye='bluegreen', brow='eyebrow001', lash='eyelashes04', hair='short02', hairtint=(.95, (1, .93, .84), .1),
   shape={'head/head-rectangular': .25, 'chin/chin-width-incr': .2, 'nose/nose-hump-incr': .2, 'nose/nose-width2-incr': .15, 'chin/chin-prominent-incr': .1, 'ears/ear-wing-incr': .2, **smile('caucasian', .22)}),
 man_55=dict(years=58, races=dict(caucasian=1.), weight=.80, skin='middleage_lightskinned_male_diffuse.png', eye='grey', brow='eyebrow009', browtint=(1.9, (1, .96, .92), .8), lash='eyelashes04', hair='short04', hairtint=(3.0, (1, .97, .93), .9),
   shape={'head/head-round': .4, 'head/head-fat-incr': .30, 'neck/neck-double-incr': .5, 'nose/nose-volume-incr': .35, 'nose/nose-width1-incr': .2, 'chin/chin-prominent-decr': .2, 'ears/ear-scale-incr': .2, 'eyes/eye-bag-incr': .3, **smile('caucasian', .30, .1)}),
 woman_62=dict(years=63, races=dict(caucasian=1.), weight=.62, skin='old_lightskinned_female_diffuse.png', eye='lightblue', brow='eyebrow007', browtint=(1.4, (1, .97, .92), .6), lash='eyelashes01', hair='short03', comb=(.060, .30), hairtint=(2.1, (1, .985, .96), .9),
   shape={'head/head-round': .45, 'cheek/cheek-volume-incr': .25, 'nose/nose-scale-vert-decr': .25, 'mouth/mouth-laugh-lines-in': .2, 'chin/chin-height-decr': .2, **smile('caucasian', .45, .1)}),
 man_28=dict(elbow=.20, years=28, races=dict(african=1.), weight=.50, muscle=.62, skin='young_darkskinned_male_diffuse.png', eye='brown', brow='eyebrow004', lash='eyelashes04', hair='short01', hairtint=(.8, (1, .97, .93), .5),
   shape={'head/head-rectangular': .2, 'chin/chin-jaw-drop-decr': .1, 'nose/nose-scale-depth-decr': .1, 'eyes/eye-scale-incr': .1, **smile('african', .28)}),
 woman_42=dict(years=42, races=dict(caucasian=.55, asian=.15, african=.30), weight=.56, skin='middleage_lightskinned_female_diffuse.png', tint=(.70, (1., .875, .76), 0), eye='brown', brow='eyebrow002', lash='eyelashes02', hair='braid01', comb=(.058, .45), hairtint=(.8, (1, 1, 1), .3),
   shape={'head/head-oval': .35, 'cheek/cheek-volume-incr': .15, 'eyes/eye-scale-incr': .35, 'nose/nose-hump-incr': .12, 'mouth/mouth-lowerlip-volume-incr': .2, **smile('caucasian', .35)}),
 man_71=dict(years=74, races=dict(caucasian=1.), weight=.38, muscle=.4, skin='old_lightskinned_male_diffuse.png', eye='ice', brow='eyebrow010', browtint=(3.2, (1, 1, 1), .9), lash='eyelashes04', hair=None, ring=(196, 192, 186),
   shape={'head/head-fat-decr': .35, 'nose/nose-scale-vert-incr': .2, 'nose/nose-hump-incr': .3, 'ears/ear-scale-incr': .5, 'ears/ear-lobe-incr': .4, 'mouth/mouth-upperlip-height-decr': .3, **smile('caucasian', .35, .1)}),
 woman_25=dict(years=25, races=dict(asian=1.), weight=.42, skin='young_lightskinned_female_diffuse3.png', tint=(1., (1, .965, .91), 0), eye='brown', brow='eyebrow005', lash='eyelashes03', hair='long01', hairtint=(.38, (1, .95, .95), .5),
   shape={'head/head-round': .3, 'eyes/eye-scale-incr': .2, 'nose/nose-scale-horiz-decr': .1, 'chin/chin-width-decr': .2, **smile('asian', .32)}))
P = [dict(p, mh=MH[p['name']], **(dict(top=p['top'][:2]) if p['name'] == 'woman_42' else {}), **{k: MH[p['name']][k] for k in ('elbow',) if k in MH[p['name']]}) for p in people.P]          # her coat is closed: nothing shows in its opening
BY = {p['name']: p for p in P}
