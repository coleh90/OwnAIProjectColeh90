"""The signal programmes of all 72 sites (job 30).  Real stage plans aren't public: these are sensible ones, chosen from what crosses what in the net and from which lights the town shows green together.

STAGES: per site a list of controllers; a controller is a list of stages; a stage the approaches that have green together (s1.0 = approach s1, leg 0).  '*' = a light without a road in the net.
Everything that is not here is a crossing for walkers: CROSS says which of its lines turn red together (a crossing over a dual carriageway is walked in two halves, each with its own button).
British order: green, amber 3 s, all red 2 s, red with amber 2 s, green."""
AMBER, ALLRED, REDAMBER = 3.0, 2.0, 2.0
CYCLE = (60.0, 90.0)          # shortest and longest round of a junction
LONGEST = {'martins_heron': 120.0, 'coral_reef': 120.0}          # crossroads with three stages: with 90 s a quarter of the round is lost in changing
WALK = dict(red=20.0, every=(120.0, 240.0))          # crossings: how long red, how often
STAGES = {
 # roundabouts with lights: at each entry the ring and the entry in turn
 'horse_groom': [[['s8.0'], ['s7.0']], [['s0.0', 's5.0'], ['s1.0']]],
 'sports_centre': [[['s3.0'], ['s2.0']], [['s0.0'], ['s1.0']]],
 'met_office': [[['s0.0'], ['s1.0']], [['s3.0'], ['s2.0']], [['s6.0'], ['s7.0']], [['s10.0'], ['s11.0']], [['s8.0'], ['s9.0']], [['s5.0'], ['s4.0']]],
 'twin_bridges': [[['s0.0'], ['s1.0']], [['s2.0'], ['s3.0']], [['s4.0'], ['s5.0']], [['s9.0'], ['s8.0']], [['s12.0'], ['s13.0']], [['s10.0'], ['s11.0']], [['s6.0'], ['s7.0']]],
 # the A322 runs straight through this one; its two crossings of the ring, then two plain entries
 'birch_hill_rab': [[['s1.0', 's4.0', 's0.0'], ['s7.0', 's9.0']], [['s8.0', 's6.0', 's11.0'], ['s12.0', 's3.0']], [['s13.0'], ['s5.0']], [['s10.0'], ['s2.0']]],
 # its last one has three stages: the ring (s7.0) and the entry s6.0 both cross in front of the entry s8.0; s5.0 is only in the ring's way
 'hanworth': [[['s10.0'], ['s0.0']], [['s1.0'], ['s4.0']], [['s2.0'], ['s9.0', 's3.0']], [['s7.0'], ['s6.0', 's5.0'], ['s8.0', 's5.0']]],
 'station_rbt': [[['s0.0'], ['s1.0', 's2.0']]],
 # junctions
 'market_high': [[['s4.0', 's2.0', 's1.0'], ['s5.0']]],
 'millennium': [[['s0.0', 's2.0'], ['s0.0', 's1.0*']]],
 'downshire_high': [[['s1.0'], []]],
 'old_brack_lane': [[['s1.0', 's2.0'], ['s0.0']]],
 'rail_bridge': [[['s0.0'], ['s1.0']]],
 'pitts_bridge': [[['s0.0'], ['s1.0']]],
 'martins_heron': [[['x2.0', 's5.0'], ['x1.0'], ['s4.0']]],          # crossroads: the main road's two sides together (who turns right waits in the middle for a gap), the side roads one after the other where many turn right
 'mill_slip': [[['s1.0'], ['s0.0']]],
 'bus_underpass': [[['s0.0'], []]],
 'crowthorne_ringmead': [[['s0.0', 's1.0'], ['s2.0*', 's3.0*']]],
 'coral_reef': [[['s0.0', 's4.0', 's5.0'], ['s1.0'], ['s6.0']]],
 'nine_mile_crowthorne': [[['s0.0', 's2.0', 'x9.0'], ['x8.0', 's3.0']]],
 'plough': [[['s1.0', 's2.0'], ['s3.0', 's0.0']]],
 'three_legged': [[['s1.0', 's2.0', 's4.0'], ['s0.0', 's1.0']]],
 'chavey_down': [[['s5.0', 's0.0'], ['s2.0', 's6.0']]],
 'swinley_priory': [[['s5.0'], []]],
 'dukes_new_wok': [[['s0.0', 's2.0'], ['s5.0', 's4.0']]],
 'pinehill': [[['s3.0', 's4.0'], ['s2.0']]],
 'hanworth_ringmead': [[['n1.0', 'n0.0*'], ['n2.0']]],
}
# these run in step, a round of 60 s: the big roundabouts and what lies between them on the A322, A329 and A3095
STEP = {'horse_groom', 'sports_centre', 'met_office', 'twin_bridges', 'birch_hill_rab', 'hanworth', 'station_rbt', 'millennium', 'downshire_high'}
LONG_WAY = {'rail_bridge': 6.0, 'pitts_bridge': 5.0}          # one lane over the bridge, one direction at a time: so much longer all red, until the last one is across
OFF = {'wildridings_rab'}          # switched off for good
WAY = {'horse_groom/s5.0'}          # an entry whose ring has no light on the map: the ring waits when it is green (l2_net)
# exits of two lanes that the net feeds from the ring's outer lane only (netconvert's guess): so that the next lane may leave too, its curve is bent over from the ring (l2_net.exits).  [road in the ring, exit]
EXITS = [('L2372', 'L2161'), ('L2178', 'L2481'), ('L2160', 'L946p0'), ('L2398', 'L2291'), ('L2158', 'L952'), ('L2113', 'L2117'), ('L2121', 'L1851'), ('L3668', 'L3703p0'), ('L3673', 'L3435'), ('L3434', 'L3455p0'), ('L3098', 'L3055'), ('L3135', 'L3066'), ('L3325', 'L3264'),
         ('L2542', 'L2407'), ('L1090', 'L945p0'), ('L2489', 'L2474'), ('L9902', 'L9907'), ('L2487', 'L2292'), ('L1094', 'L1113'), ('L4595', 'L4617'), ('L4593', 'L4620'), ('L3678', 'L3431'), ('L2599', 'L2404p0'), ('L4338', 'L3459'), ('L9', 'L14'), ('L3608', 'L3449p0'), ('L1004', 'L5006'),
         ('L3342', 'L3263'), ('L2546', 'L2413'), ('L1160', 'L1376'), ('L2663', 'L2664'), ('L2871', 'L2936'), ('L4347', 'L4306'), ('L1197', 'L1372'), ('L3586', 'L3719'), ('L2873', 'L2725'), ('L7674', 'L7681'), ('L961', 'L956'), ('L3582', 'L3721'), ('L7678', 'L7829')]          # (the second and third row: job 32, exits where more leave than go on)
OUTER = [('L3328', 'L2289'), ('L3331', 'L3093p0'), ('L3198', 'L2123p0'), ('L3669', 'L3485')]          # exits of two lanes where the ring's outer lane led into the inner one, and the outer one only served the entry before: now the second lane takes the inner one and the outer lane the outer one
# a ring marked as a spiral (Twin Bridges): behind an exit the outer lane, which only leaves there, opens again, and each lane goes over into the next one outside.  (lane, next lane, the curve it begins on, the curve it ends on); each curve is named by the two lanes it joins
SPIRAL = [('L2482_0', 'L2180_1', ('L2482_0', 'L2180_0'), ('L2482_1', 'L2180_1')), ('L2482_1', 'L2180_2', ('L2482_1', 'L2180_1'), ('L2179_2', 'L2180_2')), ('L2373_0', 'L2320_1', ('L2373_0', 'L2320_0'), ('L2373_1', 'L2320_1'))] + [
    x for a, b in (('L2398', 'L2399'), ('L2158', 'L2159'), ('L2160', 'L2371'), ('L2372', 'L2370')) for x in ((a + '_1', b + '_0', (a + '_1', b + '_1'), (a + '_0', b + '_0')), (a + '_2', b + '_1', (a + '_2', b + '_2'), (a + '_1', b + '_1')))]
# the same at the Met Office and at the Horse and Groom: behind each exit of two lanes every lane goes over into the next one outside
MORE = [('L3668', 'L3669'), ('L3669', 'L3670'), ('L3434', 'L3697'), ('L3673', 'L3696'), ('L3328', 'L3198'), ('L3198', 'L3327'), ('L3325', 'L3329'), ('L3331', 'L3326')]
SPIRAL += [x for a, b in MORE for x in ((a + '_1', b + '_0', (a + '_1', b + '_1'), (a + '_0', b + '_0')), (a + '_2', b + '_1', (a + '_2', b + '_2'), (a + '_1', b + '_1')))]
# entries of two lanes where hardly anybody takes the first exit: they lead into the ring's second and third lane.  (entry, ring, the ring before it)
INNER = [('L3581', 'L3671', 'L3670'), ('L3603', 'L3434', 'L3672'), ('L2322', 'L3325', 'L3327')]
SPIRAL += [('%s_%d' % (a, k), '%s_%d' % (b, k + 1), ('%s_%d' % (a, k), '%s_%d' % (b, k)), ('%s_%d' % (c, k + 1), '%s_%d' % (b, k + 1))) for a, b, c in INNER for k in (1, 0)]
SPIRAL = [x for x in SPIRAL if x[0] != 'L2372_2']          # (there the entry's second lane needs the way straight on)
# lines between the lanes of these rings that nobody crosses inwards: in a spiral the inner lane behind an exit is empty, and drivers went over into it because it was quicker, and then had no way out
RINGS = ['L3667', 'L3668', 'L3669', 'L3670', 'L3671', 'L3672', 'L3434', 'L3697', 'L3673', 'L3696', 'L3674',   'L3326', 'L3328', 'L3198', 'L3327', 'L3325', 'L3329', 'L3330', 'L3331']          # not Twin Bridges: there it costs 4 in 100 cars (17:30, .62 of the count: 89 instead of 93 % come through), and only 60 an hour lose their way without it
# ways out that the net leaves out.  At Martins Heron who comes from the east and turns right to the north had to change lanes in the middle of the crossroads, on 20 cm; instead he drove once round it, across everybody's way.
# The others are roundabouts where who comes in from one entry is in the ring's inner lane and has no road to change on before his exit: he may leave from there, and who goes on in the outer lane lets him out
TURNS = [(a, b, (a, c), (d, b)) for a, b, c, d in (('L6406_1', 'L4641_0', 'L4655_1', 'L6406_0'), ('L4_1', 'L17_0', 'L5_1', 'L4_0'), ('L2046_1', 'L1920_1', 'L1988_0', 'L2046_0'), ('L3719_1', 'L3572_0', 'L3720_1', 'L3719_0'), ('L3588_1', 'L3648_1', 'L3589_1', 'L3588_0'),
         ('L3326_1', 'L3206_0', 'L3328_1', 'L3326_0'), ('L1092_1', 'L957_1', 'L1093_1', 'L1092_0'), ('L1162_1', 'L1377_0', 'L1163_1', 'L1162_0'), ('L4591_1', 'L4616_0', 'L4592_1', 'L4591_0'), ('L2092_1', 'L1970_0', 'L2044_1', 'L2092_0'), ('L963_1', 'L901_0', 'L964_1', 'L963_0'), ('L2553_1', 'L2565_0', 'L2596_1', 'L2553_0'))]
STILL = {'L3582', 'L2871', 'L3586', 'L2372'}          # exits above where who is in the outer lane may go on in it as well: at the last one (Twin Bridges) the entry from the A329 has two lanes, one third leaves at once, and everybody else stood in one lane
CLOSED = [(a + k, b + k) for a, b in MORE for k in ('_1', '_2')] + [(a + '_1', b + '_1') for a, b, c in INNER] + [('L2372_1', 'L2370_0'), ('L2373_1', 'L2320_1'), ('L2373_1', 'L2320_3'), ('L2398_1', 'L2399_1'), ('L2158_1', 'L2159_1'), ('L2160_1', 'L2371_1'),
          ('L2046_0', 'L1920_1'), ('L3588_0', 'L3648_1'), ('L1092_0', 'L957_1')]          # links that only buses may use then: with them two lanes would run into one
APART = {'broad_lane_w', 'peel', 'coral_crossing', 'binfield_n', 'all_saints', 'old_wokingham', 'millennium', 'horse_groom'}          # crossings walked in halves: x0 and x1 have their own buttons
def crossings(site, names):
    """the lines of a crossing that turn red together: [[...], ...]"""
    out = {}
    for n in names: out.setdefault(n.split('.')[0] if site in APART else 'all', []).append(n)
    return list(out.values())
def controllers(groups):
    """[dict(id, site, kind 'stages' or 'walk', stages [[group numbers]], red)] for the groups of groups.json"""
    by = {}; out = []
    for i, g in enumerate(groups): by.setdefault(g['site'], {})[g['id'].split('/')[1]] = i
    for site, N in by.items():
        used = set()
        if site in OFF: continue
        for k, S in enumerate(STAGES.get(site, [])):
            st = [[N[a.rstrip('*')] for a in s] for s in S]; used |= {i for s in st for i in s}; out.append(dict(id='%s:%d' % (site, k), site=site, kind='stages', stages=st, allred=ALLRED + LONG_WAY.get(site, 0.0)))
        rest = [n for n, i in N.items() if i not in used]
        for k, c in enumerate(crossings(site, rest) if rest else []): out.append(dict(id='%s:walk%d' % (site, k), site=site, kind='walk', stages=[[N[n] for n in c], []], allred=ALLRED))
    return out
