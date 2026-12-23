# BREAKER 12: a door opener that also fires. Blunt steel jaw to lean on a lock, a sprung stock that eats the blow, safety yellow where hands must not be.
from weapons_lib import *
import weapons_lib as W

SIGHT_Z = 96.0
SIGHT_Y = 40.0
BZ = 14.0    # barrel axis
TZ = -20.0   # magazine tube axis


def shell(p, d, part, hull='hull', n=18):  # 12 gauge: 18.5 mm x 62 mm, brass head at p, pointing along d
    d = Vector(d).normalized(); p = Vector(p); o = [lathe('head', p, d, [(0, 10.6), (2, 10.6), (2, 9.6), (15, 9.6)], 'brass', n, .5, 1, part), lathe('hull', p + d * 15, d, [(0, 9.3), (43, 9.3), (46, 8), (45, 3)], hull, n, .5, 1, part)]; cyl('primer', p + d * -.2, p + d * 1, 3, 'steel', 12, .2, 1, part); return o


def build():
    W.BURNS[:] = [(0, 566, 14, 120), (28, 90, 14, 60), (0, 300, 40, 60)]
    # ---- receiver: one thick rounded block, plates bolted to its flanks
    r = skin('recv', [(-114, 24, -36, 26, 4.5), (-96, 30, -42, 37, 5), (-60, 32.5, -44, 43, 5.5), (140, 32.5, -44, 43, 5.5), (166, 29, -41, 39, 5)], 'slab', 0, 26, 40)
    port = prism('s', pill(20, 114, 12, 25), 14, 50, 'dark', 0, part=None); load = box('s', (0, 82, -44), (30, 88, 40), 'dark', 0, part=None); cut(r, port, load); bevel(r, 2, 3, 40)
    box('liner', (10, 66, 12), (6, 92, 26), 'dark', .5); box('lifter', (0, 82, -25), (24, 86, 3), 'steel', 1, 2, 'lifter', rot=(-4, 0, 0))
    ringprism_z('loadlip', rrect(21, 50, 7, 3, 0, 82), rrect(15.5, 44, 5, 3, 0, 82), -48, -39, 'paint', 1.5)
    def side():
        o = [prism('plate', [(-90, 28), (10, 28), (20, 20), (20, -20), (8, -32), (-66, -32), (-90, -12)], -31, -36, 'gunmetal', 2, 2, taper=2)]
        o += [prism('rail', pill(-50, 158, 35, 9), -29, -34.5, 'rubber', 2, 3, taper=1), prism('lug', curve([(128, 26), (160, 24), (163, 0), (158, -30), (134, -34), (126, 0)], 4), -31, -37, 'slab', 2.4, 3, taper=2)]
        o += [screw((-35.6, y, z), (-1, 0, 0), 4.2, h=2) for y, z in ((-80, 18), (-60, -23), (6, -20), (8, 18))] + [screw((-36.6, y, z), (-1, 0, 0), 4, h=2) for y, z in ((144, 16), (144, -24))]
        return o
    both(side)
    # two spare rounds in a yellow clip on the left flank, brass towards the hand
    box('clip', (-36, 72, 1), (6, 40, 54), 'paint', 2.4, 3); [ringprism('cl', [(x - 43, z + q) for x, z in rrect(13, 12.6, 9, 4)], [(x - 43, z + q) for x, z in rrect(9.8, 9.8, 9, 4)], 58, 84, 'rubber', 1.4, 2) for q in (-13, 14)]; [shell((-43, 38, q), (0, 1, 0), 'body', 'hull', 18) for q in (-13, 14)]
    # ---- lower, guard for a gloved hand, grip
    lo = prism('lower', curve([(-116, -32), (0, -36), (140, -38), (146, -46), (124, -53), (40, -53), (14, -60), (-50, -62), (-86, -52), (-116, -44)], 4), -23, 23, 'polymer', 0); cut(lo, box('s', (0, 82, -44), (31, 90, 50), 'dark', 0, part=None)); bevel(lo, 3, 3, 40)
    sidering('guard', curve([(46, -50), (47, -82), (34, -99), (-16, -99), (-33, -86), (-38, -52)], 4), curve([(39, -50), (39.5, -79), (30, -92), (-13, -92), (-26, -82), (-31, -52)], 4), -10, 10, 'slab', 2.4, 3); lathe('safety', (-22, 24, -46), (-1, 0, 0), [(0, 6.4), (5, 6.4), (6, 5)], 'paint', 20, .5)
    g = []
    for t, w, d, off in ((0, 17, 28, 0), (.12, 18, 26, -1), (.3, 19, 25.5, 1), (.5, 18.5, 25, .5), (.7, 19, 25.5, .8), (.88, 19.5, 26.5, 0), (1, 20, 27.5, -1)):
        z = -54 - t * 112; cy = -50 - t * 44 + off; g.append([(x, y + cy, z - (y / d) * 4) for x, y in rrect(w, d, 12, 5)])
    loft('grip', g, 'stipple', 1.5, 2, ang=40); loft('gripcap', [[(x, y - 95, -164 - (y / 26) * 4) for x, y in rrect(21.5, 29, 12, 5)], [(x, y - 98, -176 - (y / 26) * 4) for x, y in rrect(20, 27, 11, 5)]], 'rubber', 3, 3, ang=40)
    prism('beaver', curve([(-60, -42), (-100, -36), (-118, -44), (-108, -55), (-88, -62), (-66, -80)], 4), -14, 14, 'polymer', 4, 3)
    # ---- sprung stock: a piston in a coil between the block and a fat rubber butt
    cyl('piston', (0, -108, 2), (0, -338, 2), 9, 'steel', 24, .6); cyl('sleeve', (0, -108, 2), (0, -150, 2), 19, 'gunmetal', 28, 2); cyl('sleeve2', (0, -262, 2), (0, -336, 2), 19, 'slab', 28, 2.4)
    n = 8 * 22; pts = [Vector((14.5 * math.cos(2 * math.pi * k / 22), -150 - 112 * k / n, 2 + 14.5 * math.sin(2 * math.pi * k / 22))) for k in range(n + 1)]; rg = []
    for k, p in enumerate(pts): t = (pts[min(k + 1, n)] - pts[max(k - 1, 0)]).normalized(); rad = Vector((p.x, 0, p.z - 2)).normalized(); w = t.cross(rad); rg.append([p + (rad * math.cos(a) + w * math.sin(a)) * 2.7 for a in np.linspace(0, 2 * math.pi, 9)[:-1]])
    loft('coil', rg, 'paint', 0)
    both(lambda: prism('strut', curve([(-108, -34), (-200, -52), (-330, -88), (-340, -80), (-200, -40), (-108, -22)], 4), -6, -13, 'gunmetal', 2, 2))
    prism('butt', curve([(-330, 30), (-348, 34), (-356, -30), (-352, -104), (-334, -106), (-324, -60)], 5), -20, 20, 'slab', 4, 3); prism('pad', curve([(-346, 38), (-368, 32), (-378, -34), (-368, -110), (-346, -110), (-352, -34)], 5), -25, 25, 'rubber', 7, 4)
    skin('comb', [(-332, 15, 14, 30, 3), (-318, 18, 14, 33, 3), (-190, 18, 14, 33, 3), (-176, 15, 14, 30, 3)], 'rubber', 2, 10, 20)
    # ---- square barrel housing with big round reliefs, tube, and the jaw
    tube('barrel', (0, 160, BZ), (0, 500, BZ), 12.6, 9.4, 'dark', 28, .8)
    sh = skin('shroud', [(160, 23, -7, 41, 6), (420, 23, -7, 41, 6), (456, 25, -10, 43, 6)], 'slab', 0, 60, 36); cut(sh, *[cyl('v', (-60, y, 17), (60, y, 17), 9.5, 'dark', 20, 0, part=None) for y in range(196, 432, 36)], *[cyl('v', (0, y, 28), (0, y, 60), 6.5, 'dark', 18, 0, part=None) for y in range(214, 432, 36)]); bevel(sh, 1.4, 2, 40)
    cyl('tube', (0, 160, TZ), (0, 456, TZ), 13.4, 'gunmetal', 28, .8); prism('hazard', [(436, 46), (456, 46), (456, -40), (436, -40)], -28, 28, 'paint', 3, 3); cyl('cap', (0, 454, TZ), (0, 474, TZ), 12, 'steel', 28, 2)
    jaw = skin('jaw', [(454, 27, -12, 41, 6), (468, 33, -19, 47, 6), (556, 33, -19, 47, 6)], 'gunmetal', 0, 100, 40)
    cut(jaw, cyl('bo', (0, 420, BZ), (0, 600, BZ), 10.4, 'dark', 28, 0, part=None), *[box('t', c, s, 'dark', 0, part=None) for c, s in (((0, 552, BZ), (15, 28, 90)), ((0, 552, BZ), (90, 28, 15)))], *[prism('t', vpill(y, BZ, 9, 36, 0), -60, 60, 'dark', 0, part=None) for y in (494, 514)]); bevel(jaw, 2, 2, 34)
    skin('collar', [(474, 34, -20, 48, 6), (483, 34, -20, 48, 6)], 'paint', 1.2, 9, 40)
    # ---- caged sight and round counter
    Z = SIGHT_Z; prism('smount', curve([(4, 40), (20, 62), (26, 74), (56, 74), (66, 62), (92, 40)], 4), -15, 15, 'gunmetal', 3, 2)
    q = lambda w, h, e=4.4: sup(w, Z - h, Z + h, e, 36); ringprism('cage', q(29.4, 26.4), q(23, 20), SIGHT_Y - 14, SIGHT_Y + 16, 'slab', 2.2, 3); ringprism('cage2', q(30.4, 27.4), q(27, 24), SIGHT_Y - 5, SIGHT_Y + 1, 'paint', 1, 2); ringprism('cage3', q(31.4, 28.4), q(26, 23), SIGHT_Y + 8, SIGHT_Y + 20, 'rubber', 2.4, 3)
    both(lambda: prism('roll', curve([(40, 104), (58, 114), (74, 104), (112, 62), (140, 42), (120, 40), (96, 56), (64, 88)], 5), -20, -27, 'slab', 2.6, 3))
    o = q(23.4, 20.4); new('lens', [(x, SIGHT_Y, z) for x, z in o], [tuple(range(len(o)))], 'black', 'lens')
    pod = skin('pod', [(-93, 23, 34, 67, 5), (-74, 24.5, 34, 70, 5), (-48, 23.5, 34, 68, 5), (-36, 19, 34, 58, 4)], 'rubber', 0, 10, 36); cut(pod, box('w', (-2, -94.5, 51.5), (32, 16, 21), 'dark', 2, 2, part=None, rot=(-12, 0, 0))); bevel(pod, 1.8, 2, 40)
    ringprism('podb', [(x - 2, z) for x, z in rrect(20.6, 14.6, 5, 4, 0, 51.4)], [(x - 2, z) for x, z in rrect(16.2, 10.4, 3, 4, 0, 51.4)], -95.6, -90, 'paint', 1.2, 2)
    box('scrback', (-2, -86, 51), (33, 3, 23), 'black', .3, 1, rot=(-12, 0, 0)); box('scr', (-2, -87.8, 51), (30, .6, 19), 'black', 0, part='screen', rot=(-12, 0, 0))
    skin('toprib', [(66, 9, 38, 46, 4), (158, 9, 38, 46, 4)], 'rubber', 1, 100, 24)
    # ---- moving parts: a sled with finger waves and a yellow stop in front of the hand
    oc = lambda y: (y, 30.5 - 3.4 * (.5 - .5 * math.cos((y - 272) / 25.5 * 2 * math.pi)), -47 + 3 * (.5 - .5 * math.cos((y - 272) / 25.5 * 2 * math.pi)), 6, 3.6)
    skin('pump', [(260, 25, -40, 3, 3.6), *[oc(y) for y in np.arange(268, 402, 4.25)], (408, 31, -47, 6, 3.6)], 'polymer2', 1, 4.3, 36, 'pump', 1); skin('stop', [(404, 32, -54, 9, 4), (412, 35.5, -60, 11, 4.4), (424, 35.5, -60, 11, 4.4), (430, 32, -55, 8, 4)], 'paint', 2, 5, 40, 'pump')
    for s in (-1, 1): box('bar', (s * 18, 214, -22), (3.4, 120, 9), 'steel', .8, 2, 'pump')
    box('bolt', (7, 66, 12), (24, 84, 22), 'steel', 2.4, 3, 'bolt'); box('ext', (19.6, 46, 15), (2, 26, 6), 'dark', .6, 1, 'bolt'); [box('br', (19.4, y, 12), (1.6, 3.4, 16), 'dark', .5, 1, 'bolt') for y in (84, 92)]
    prism('trig', curve([(10, -52), (-3, -52), (-5, -66), (-11, -78), (-6, -81), (3, -69)], 4), -5.5, 5.5, 'paint', 1.8, 2, 'trigger')
    shell((0, -30, 0), (0, 1, 0), 'shell', n=24)
    # ---- markings: hazard bars, plain instructions
    L = Sheet(-390, 640, -190, 130, True); R = Sheet(-390, 640, -190, 130)
    for s in (L, R):
        for i in range(-3, 8): s.poly([(434 + i * 11 - 30, -40), (439.5 + i * 11 - 30, -40), (439.5 + i * 11 + 6, 44), (434 + i * 11 + 6, 44)], s.PNT)
        for i in range(8): s.poly([(-86 + i * 13 + 6, -31), (-79.5 + i * 13 + 6, -31), (-74 + i * 13 + 6, -20), (-80.5 + i * 13 + 6, -20)], s.YEL)
        s.text(-82, 8.5, '12', 27, s.YEL); s.text(-40, 15, 'BREAKER', 10.4); s.text(-40, 3.5, 'DOOR AND LOCK TOOL', 4.2); s.text(-40, -4, 'STAND CLEAR OF JAW', 4.2); s.text(28, 25, 'FIRE RESCUE 09', 5, s.YEL) if s is R else None
        s.text(486, 38, 'SEAT ON LOCK', 5.4); s.text(300, 35, 'HOT', 6, s.YEL)
    return {'L': L.save('bk_L'), 'R': R.save('bk_R')}


ANCHORS = dict(sight=(0, SIGHT_Y, SIGHT_Z), muzzle=(0, 558, BZ), eject=(24, 66, 12), screen=(-2, -88.2, 51), load=(0, 82, -44), pump=(0, 345, -20), trigger=(0, -2, -58))
