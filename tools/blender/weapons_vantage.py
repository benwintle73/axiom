# VK-7 VANTAGE: the city's police carbine. One flowing white ceramic shell over a dark keel, a swan-neck that carries a frameless sight glass,
# a loop stock grown out of the same line. Meant to look reassuring. Now chipped, sooted and handled.
from weapons_lib import *
import weapons_lib as W

SIGHT_Z = 117.0   # optic axis above bore
SIGHT_Y = 62.0    # lens plane
BZ = 6.0          # barrel axis
RECV = [(-128, 21, -4, 35, 2.8), (-92, 27, -11, 46, 3.1), (-30, 30.5, -16, 54, 3.4), (110, 31.5, -16, 56, 3.6), (236, 31, -16, 54, 3.6)]
FORE = [(229, 31, -16, 54.3, 3.6), (330, 30, -14, 51, 3.4), (420, 27, -9, 43, 3.1), (462, 21.5, -5, 31, 2.7)]


def build():
    W.BURNS[:] = [(0, 650, 6, 150), (-30, 462, 18, 95), (30, 130, 30, 75), (-20, -20, 82, 42), (24, -96, 34, 70), (-34, -300, 30, 90)]
    # ---- shells: dark liner first, then the white ceramic in two pieces with a hairline between them
    slot = lambda: prism('s', pill(48, 158, 26, 13), -50, -19, 'dark', 0, part=None); port = lambda: prism('s', pill(28, 108, 25, 24), 15, 50, 'dark', 0, part=None)
    gills = lambda: [prism('g', vpill(y + 6, 21 - (y - 262) * .03, 10.5, h, .34), a, b, 'dark', 0, part=None) for a, b in ((-60, -20), (20, 60)) for y, h in zip(range(262, 420, 19), (25, 24, 22.5, 21, 19, 17, 14.5, 12, 9.5))]
    inset = lambda K, d: [(y, w - d, a + d, b - d, e) for y, w, a, b, e in K]
    li = skin('liner', inset(RECV[:-1], 2.2) + inset(FORE, 2.2), 'dark', 0, 14); cut(li, slot(), port(), *gills())
    a = skin('recv', RECV, 'ceramic', 0, 9, y1=227); cut(a, slot(), port()); bevel(a, 1.3, 2, 40)
    b = skin('fore', FORE, 'ceramic', 0, 9, y0=229.4); cut(b, *gills()); bevel(b, 1.1, 2, 40)
    box('portliner', (11, 67, 25), (8, 78, 23), 'dark', .5); box('slotliner', (-17.5, 103, 26), (3, 106, 12), 'dark', .4)
    cyl('core', (0, 240, 18), (0, 440, 14), 19, 'dark', 24, 1); [lathe('fin', (0, y, 17), (0, 1, 0), [(0, 21.5), (2.2, 21.5)], 'steel', 24, .3, 1) for y in range(254, 424, 7)]
    # dark spine let into the crown, running the whole length under the sight
    skin('spine', [(18, 8.5, 40, 58, 5), (110, 8.5, 40, 58.4, 5), (236, 8, 40, 56.8, 5), (330, 7.4, 36, 53.6, 5), (420, 6.2, 30, 45.6, 5), (446, 4.5, 26, 38.6, 4)], 'polymer', 1, 12, 20)
    for y in range(110, 226, 14): box('sp', (0, y, 58.2), (9, 6, 1.6), 'rubber', .6, 2)
    prism('post', curve([(428, 42), (436, 53), (442, 54), (446, 40)], 4), -1.6, 1.6, 'steel', .6, 1)
    # ---- keel: magazine well, trigger frame, all one dark sweep under the shell
    l = prism('keel', curve([(-120, -4), (40, -2), (226, -4), (232, -24), (170, -34), (143, -44), (137, -76), (126, -84), (60, -84), (49, -76), (43, -55), (20, -50), (-8, -50), (-30, -57), (-58, -52), (-84, -30), (-120, -20)], 5), -25.5, 25.5, 'polymer', 0); well = box('w', (0, 91, -60), (34, 62, 80), 'dark', 0, part=None); cut(l, well); bevel(l, 5, 3, 40)
    ringprism_z('collar', rrect(28.5, 41, 10, 4, 0, 92), rrect(18, 32, 3, 4, 0, 91), -90, -74, 'ceramic2', 3, 3)
    skin('grip2', [(232, 29, -40, -6, 3.4), (262, 33, -47, -6, 3.6), (390, 32, -46, -6, 3.4), (440, 21, -30, -3, 2.8)], 'polymer', 1.2, 8, 28)
    for y in range(270, 402, 11): skin('gr', [(y, 33.2, -48.2, -14, 3.6), (y + 6, 33.2, -48.2, -14, 3.6)], 'rubber', 1.2, 6, 28)
    def side():
        o = [prism('pad', pill(-66, 24, -24, 22), -25, -28.6, 'polymer2', 1.4, 2, taper=1.4), lathe('pin', (-25, 150, -20), (-1, 0, 0), [(0, 5.4), (1.6, 5.4), (2.2, 4.4), (1, 3.2)], 'steel', 20, .3), lathe('pin', (-25, -92, -14), (-1, 0, 0), [(0, 5.4), (1.6, 5.4), (2.2, 4.4), (1, 3.2)], 'steel', 20, .3)]
        o += [lathe('pin2', (-29.4, y, z), (-1, 0, 0), [(0, 3.6), (1.6, 3.6), (2, 3), (1, 2.2)], 'steel', 16, .2) for y, z in ((-74, 24), (206, 4), (206, 42))]
        return o
    both(side)
    # controls: a round selector set in a dish, a long press bar for the magazine
    lathe('seldish', (-25.5, -30, -24), (-1, 0, 0), [(0, 11), (3.6, 11), (4.4, 10)], 'ceramic2', 24, .5); lathe('sel', (-29, -30, -24), (-1, 0, 0), [(0, 7.4), (3.4, 7.4), (4.4, 6.2)], 'steel', 24, .5); box('selp', (-33.6, -26, -22), (2.4, 12, 3), 'dark', .9, 2, rot=(20, 0, 0)); both(lambda: prism('magbar', pill(30, 62, -38, 9), -25, -29.4, 'steel', 1.2, 2, taper=1))
    # ---- trigger loop, grip
    sidering('guard', curve([(52, -54), (50, -78), (34, -90), (4, -90), (-14, -80), (-20, -54)], 5), curve([(46, -54), (44.4, -75), (31.5, -84.4), (6, -84.4), (-9.4, -75.6), (-14.6, -54)], 5), -7.5, 7.5, 'polymer2', 2.2, 3)
    g = []
    for t, w, d, off in ((0, 16.5, 27, 0), (.12, 17.5, 25, -1), (.3, 18.5, 24.5, 1.5), (.5, 18, 24, .5), (.7, 18.5, 24.5, 1), (.88, 19, 25.5, 0), (1, 19.5, 26.5, -1)):
        z = -50 - t * 112; cy = -36 - t * 40 + off; g.append([(x, y + cy, z - (y / d) * 4) for x, y in rrect(w, d, 12, 5)])
    loft('grip', g, 'stipple', 1.5, 2, ang=40); loft('gripcap', [[(x, y - 77, -160 - (y / 26) * 4) for x, y in rrect(20.3, 27.3, 12, 5)], [(x, y - 80, -169 - (y / 26) * 4) for x, y in rrect(19, 25.5, 11, 5)]], 'ceramic2', 3, 3, ang=40)
    prism('beaver', curve([(-50, -40), (-84, -30), (-104, -38), (-96, -50), (-76, -58), (-56, -74)], 5), -13, 13, 'polymer', 4, 3)
    # ---- loop stock: the shell's line carries on, opens into a teardrop and comes back
    st = prism('stock', curve([(-112, 32), (-190, 39), (-300, 45), (-342, 40), (-352, 8), (-352, -56), (-343, -94), (-322, -98), (-290, -78), (-246, -44), (-196, -22), (-116, -10)], 7), -20, 20, 'ceramic', 0)
    cut(st, prism('s', curve([(-196, 14), (-250, 20), (-304, 20), (-322, 2), (-322, -40), (-316, -62), (-298, -58), (-262, -34), (-206, -6)], 7), -40, 40, 'dark', 0, part=None)); bevel(st, 7, 4, 40)
    skin('gasket', [(-134, 24.6, -14, 42, 3), (-116, 26.4, -14.5, 45, 3)], 'rubber', 1.4, 6)
    prism('pad', curve([(-342, 44), (-356, 40), (-363, 0), (-363, -56), (-355, -98), (-342, -98), (-350, -56), (-350, 4)], 5), -20.5, 20.5, 'rubber', 4, 3); prism('cheek', curve([(-190, 34), (-230, 44.5), (-300, 49), (-330, 44), (-300, 38), (-230, 34)], 5), -15, 15, 'rubber', 3, 3)
    # ---- barrel and a smooth muzzle can with three slanted ports
    cyl('barrel', (0, 452, BZ), (0, 560, BZ), 11.5, 'dark', 28, .8); lathe('collar2', (0, 456, 9), (0, 1, 0), [(0, 19), (8, 17.5), (12, 14)], 'gunmetal', 32, 1.2)
    can = lathe('can', (0, 536, BZ), (0, 1, 0), [(0, 12), (5, 16.5), (14, 18.4), (84, 18.4), (98, 17.2), (102, 15)], 'gunmetal', 36, 0); cut(can, *[prism('p', vpill(y + 5, BZ, 8.5, 24, .34), -40, 40, 'dark', 0, part=None) for y in (560, 580, 600)], cyl('bo', (0, 500, BZ), (0, 660, BZ), 7.5, 'dark', 20, 0, part=None)); bevel(can, 1, 2, 34)
    lathe('band', (0, 552, BZ), (0, 1, 0), [(0, 18.9), (4, 18.9)], 'ceramic', 36, .6, closed=False)
    # ---- readout cowl: swells out of the crown, sheared so the glass faces the eye
    co = skin('cowl', [(-79, 26.5, 40, 78, 4.4), (-50, 28.5, 40, 84, 4.2), (-14, 27.5, 40, 83, 3.8), (16, 22, 40, 71, 3.2), (40, 12, 40, 58, 2.8)], 'ceramic', 0, 7, 40)
    for v in co.data.vertices: t = min(1, max(0, (-20 - v.co.y) / 59)); v.co.y += (v.co.z - 58) * .404 * t
    cut(co, box('win', (0, -76, 62.6), (44, 24, 23), 'dark', 2.4, 3, part=None, rot=(-22, 0, 0))); bevel(co, 1.3, 2, 40)
    box('bezel', (0, -64.4, 62.8), (45, 3, 24), 'black', .3, 1, rot=(-22, 0, 0)); box('scr', (0, -66.4, 63.2), (41, .6, 19.6), 'black', 0, part='screen', rot=(-22, 0, 0))
    for y in (-34, -26, -18): box('cvent', (0, y, 83.9), (24 - (y + 34) * .4, 3, 1.4), 'black', .6, 2)
    # ---- swan neck: two arms sweep forward from the cowl to a thin hoop
    Z = SIGHT_Z
    both(lambda: prism('arm', curve([(-40, 70), (-4, 82), (28, 93), (48, 106), (54, 122), (62, 131), (71, 126), (72, 108), (60, 92), (34, 80), (0, 68), (-40, 58)], 5), -26.5, -33.5, 'ceramic', 2.6, 3))
    prism('neck', curve([(34, 52), (44, 76), (52, 92), (70, 92), (74, 76), (88, 52)], 5), -7, 7, 'gunmetal', 2, 2)
    H_ = lambda w, h, e=3.0: sup(w, Z - h, Z + h, e, 44); ringprism('hoop', H_(33, 27.8), H_(29.4, 24.2), 50, 74, 'polymer', 1.2, 2); ringprism('hoop2', H_(33.8, 28.6), H_(31, 26), 57, 67, 'gunmetal', .9, 2)
    lathe('em', (0, 52, Z - 26), (0, -1, .5), [(0, 3.4), (2.4, 3.4), (3, 2.6)], 'dark', 14, .2, 1)
    q = H_(29.8, 24.6); new('lens', [(x, SIGHT_Y, z) for x, z in q], [tuple(range(len(q)))], 'black', 'lens')
    # ---- fixings and small parts on the big smooth faces, so they read as made of pieces
    for x, y, z in ((-19, -44, 81.6), (19, -44, 81.6), (-17.6, -4, 80.2), (17.6, -4, 80.2)): screw((x, y, z), (x * .006, 0, 1), 3.1, h=1.1)
    both(lambda: [lathe('pivot', (-33.2, -16, 71.5), (-1, 0, 0), [(0, 6.6), (1.5, 6.6), (2.1, 5.8), (1.3, 3.4)], 'steel', 28, .3), screw((-34, -16, 71.5), (-1, 0, 0), 3, h=1.5), lathe('pivot2', (-33.2, 58, 116), (-1, 0, 0), [(0, 3.6), (1.2, 3.6), (1.6, 2.8)], 'steel', 20, .25)])
    both(lambda: prism('inlay', curve([(2, 74.6), (26, 83.4), (44, 95.4), (49, 104), (46, 104.6), (40.6, 97.4), (24.6, 86.6), (1, 77.4)], 4), -33.0, -34.1, 'rubber', .4, 2))
    both(lambda: [screw((-31.0, y, z), (-1, 0, 0), 2.7, h=1.0) for y, z in ((-22, 38), (8, 2), (222, 8), (222, 34))])
    ringprism('seal', [(x, z) for x, z in rrect(25.4, 14.6, 4.4, 4, 0, 62.6)], [(x, z) for x, z in rrect(22.6, 11.8, 3, 4, 0, 62.6)], -75.6, -72.4, 'rubber', .7, 2)
    # ---- status light: one fine line on each flank
    for s in (-1, 1): prism('glow', pill(168, 222, 38.6, 2.6), s * 27, s * 31.0, 'black', .5, 1, part='glow'); prism('glowb', pill(164, 226, 38.6, 6), s * 24, s * 30.4, 'black', .6, 1)
    # ---- moving parts
    box('bolt', (8, 68, 25), (22, 74, 19), 'steel', 2.4, 3, 'bolt'); box('boltcut', (19.4, 52, 27), (1.4, 26, 8), 'dark', .5, 1, 'bolt')
    box('hslide', (-21, 130, 26), (8, 40, 9), 'steel', 1.6, 2, 'handle'); lathe('hknob', (-24, 139, 26), (-30, 3, 1), [(0, 5), (8, 5), (11, 7.8), (27, 8.6), (31, 7.4), (32, 5)], 'ceramic2', 24, .8, 2, 'handle'); lathe('hband', (-24, 139, 26), (-30, 3, 1), [(19, 8.9), (22.5, 9.1)], 'paint', 24, .4, 1, 'handle')
    prism('trig', curve([(24, -48), (12, -48), (9, -62), (3, -74), (8, -77), (17, -66)], 4), -4.5, 4.5, 'steel', 1.6, 2, 'trigger')
    # magazine: a smooth swept blade with one long window
    M = lambda y0, y1, z, w, sl=0, e=5: [(x, y, z - (y - 91) * sl) for x, y in sup(w, y0, y1, e, 28)]
    mg = loft('mag', [M(62, 120, -26, 15.5), M(62, 120, -84, 15.5), M(63, 122, -116, 15.6, .04), M(66, 126, -146, 15.7, .10), M(71, 132, -176, 15.8, .16), M(77, 139, -204, 15.9, .20), M(81, 144, -224, 15.9, .22)], 'polymer2', 0, part='mag', ang=34)
    cut(mg, *[prism('w', curve([(101, -106), (109, -106), (114, -150), (123, -196), (113, -197), (105, -150)], 4), a, b, 'dark', 0, part=None) for a, b in ((-40, -12.5), (12.5, 40))]); bevel(mg, 1, 2, 40)
    loft('magbase', [M(76, 149, -216, 18, .22), M(77, 151, -224, 18.6, .22), M(78, 152, -234, 17.4, .22)], 'ceramic', 1.6, 2, 'mag', ang=40)
    for i in range(10):
        z = -109 - i * 9; y = 107 + i * i * .09 + i * .35; [cyl('rnd', (x, y - 14, z), (x, y + 8, z), 3.6, 'brass', 10, .4, 1, 'mag') for x in (-11.4, 11.4)]
    for x, z in ((-4, -22), (4, -26)): lathe('top', (x, 64, z), (0, 1, 0), [(0, 5), (34, 5), (38, 3.6), (44, 3.6), (52, 1)], 'brass', 12, .3, 1, 'mag')
    # ---- markings
    L = Sheet(-370, 650, -240, 130, True); R = Sheet(-370, 650, -240, 130)
    for s in (L, R):
        s.text(-52, 21, 'VK-7', 19, s.PNT); s.text(-51, 3.5, 'VANTAGE', 7.6, s.PNT); s.text(-296, 31, 'CITY SAFETY', 5.4, s.PNT); s.text(168, 14, 'CAL 7   SER 2065-0417', 3.3, s.ENG); s.text(168, 6, 'KEEP THE PEACE', 3.3, s.PNT)
        s.line([(20, 32), (20, -2), (26, -8), (150, -8), (157, -2), (157, 10)] if s is L else [(20, 40), (20, -2), (26, -8), (116, -8), (122, -2), (122, 40)], .8, s.ENG); s.line([(-118, -1), (-60, -3)], .7, s.ENG)
        s.text(-42, -40, 'S   1   A', 4.2, s.PNT); s.text(84, -104, '30', 7, s.PNT); s.poly([(-224, 34), (-208, 34), (-212, 26), (-228, 26)], s.YEL)
        for i in range(3): s.poly([(176 + i * 7, -5), (179.4 + i * 7, -5), (176.4 + i * 7, 1), (173 + i * 7, 1)], s.PNT)
        s.text(560, 6, 'HOT', 7, s.PNT)
        s.text(-42, 34, 'CERAMIC SHELL  NO SOLVENT', 2.5, s.PNT); s.text(60, 6, 'UNIT 0417   INSPECT 09-65', 2.6, s.PNT); s.text(-240, 29, 'PROPERTY OF THE CITY', 2.8, s.PNT)
        for i, w in enumerate((1, .5, 1.6, .5, .8, 1.4, .5, 1, .5, 2, .6, .6, 1.3, .5, 1, .5, 1.6)): s.poly([(60 + i * 2, 10), (60 + i * 2 + w, 10), (60 + i * 2 + w, 16), (60 + i * 2, 16)], s.PNT)
        s.poly([(240, 41), (247, 41), (243.5, 47)], s.YEL); s.text(250, 44, 'HOT SURFACE', 2.8, s.PNT); s.line([(238, -9), (404, -5)], .5, s.ENG)
    T = Sheet(-60, 60, -100, 60)   # seen from above by the eye behind the gun
    T.line([(-14, -50), (-10, -54), (10, -54), (14, -50), (14, -41), (10, -38), (-10, -38), (-14, -41), (-14, -50)], .5, T.ENG); T.text(-11.4, -43.4, 'VK-7 OPTIC UNIT', 2.5, T.PNT); T.text(-11.4, -47, 'NO PARTS TO SERVICE', 1.7, T.PNT); T.text(-11.4, -50, 'KEEP THE PEACE', 1.7, T.PNT)
    T.poly([(-3, 1), (3, 1), (0, 6)], T.YEL); T.line([(-21, -30), (-21, 6)], .45, T.ENG); T.line([(21, -30), (21, 6)], .45, T.ENG)
    return {'L': L.save('vk_L'), 'R': R.save('vk_R'), 'T': T.save('vk_T')}


# Named frames in gun millimetres, consumed by the grasp solver and by src/weapons.
ANCHORS = dict(sight=(0, SIGHT_Y, SIGHT_Z), muzzle=(0, 640, BZ), eject=(24, 66, 26), screen=(0, -66.8, 63.2), mag=(0, 91, -84), handle=(-46, 141, 27), trigger=(0, 12, -52))
