# Things that move: door leaves, lift doors, the porters, plugs, the crank, the torch.
from mc_lib import *
P = []
def new(n): m = Mesh(n); P.append(m); return m
def leaf():  # one leaf of a pair, hinge at x 0, closing towards +x. .895 wide, 2.29 high
    M = new('leaf'); M.box((.4475, 1.15, 0), (.885, 2.28, .05), 'wood', '#8a5a36', .006)
    for e in (1, -1):
        z = e * .026; q = lambda x0, x1, y0, y1, m, t, d=.004, b=.003: M.b2((x0, y0, min(z, z + e * d)), (x1, y1, max(z, z + e * d)), m, t, b); q(.03, .865, .03, .36, 'steel', STEEL, .003); q(.70, .84, 1.0, 1.42, 'brass', BRASS, .003); q(.03, .865, .78, .98, 'dark', '#22201e', .012, .005)
        M.lathe([(.17, 0), (.20, .004), (.205, .014), (.19, .02), (.165, .016)], 26, 'brass', BRASS, (.45, 1.62, z), (e * P2, 0, 0), capb=False, capt=False); V = Mesh('v'); V.lathe([(.17, 0), (.002, .001)], 26, 'glass', '#ffffff', capb=False, capt=False); 
        M.quad((.45, 1.62, z + e * .002), .34, .34, 'glass', [0, 0, 1, 1], (0, 0 if e > 0 else np.pi, 0), ao=1.); M.lathe([(.168, 0), (.001, .0005)], 24, 'dark', '#0c1012', (.45, 1.62, z), (e * P2, 0, 0), capb=False, capt=False)
        M.tube([(.77, 1.08, z + e * .003), (.77, 1.09, z + e * .045), (.77, 1.33, z + e * .045), (.77, 1.34, z + e * .003)], .012, 8, 'brass', BRASS)
    M.b2((.880, .02, -.02), (.895, 2.27, .02), 'dark', BLK, .004)
def cabdoor():
    M = new('cabdoor'); M.box((0, 1.2, 0), (.85, 2.4, .06), 'steel', '#9aa3a6', .006)
    for e in (1, -1): [M.b2((x - .012, .06, e * .03 - .004), (x + .012, 2.34, e * .03 + .004), 'steel', '#7d868a', .003) for x in (-.28, 0, .28)]; M.b2((-.40, .05, e * .03 - .003), (.40, .62, e * .03 + .003), 'steel', '#868f92', .004)
def porter():
    M = new('porter'); sq = 4.6; C = [(.10, .285, .455), (.13, .305, .485), (.20, .312, .497), (.30, .312, .498), (.60, .308, .494), (.95, .303, .487), (1.14, .297, .478), (1.24, .286, .464), (1.31, .262, .436), (1.345, .222, .392), (1.355, .16, .32)]
    loft(M, [((0, y, 0), a, b, sq) for y, a, b in C], 'enamel', '#ece4cc', 44, 60); M.b2((-.27, .07, -.44), (.27, .12, .44), 'dark', BLK, .02); loft(M, [((0, y, 0), a, b, sq) for y, a, b in ((.20, .312, .497), (.21, .335, .520), (.30, .335, .520), (.31, .312, .498))], 'dark', '#26282a', 44, 40, False)  # rubber all round, so that nobody is hurt
    for x in (-.2, .2):
        for z in (-.34, .34): caster(M, x, z, .055)
    f = -.4935
    loft(M, [((0, y, 0), a + .004, b + .005, sq) for y, a, b in ((1.02, .301, .484), (1.03, .301, .484), (1.13, .2975, .479), (1.14, .297, .478))], 'gloss', '#0e1518', 44, 60, False)  # a dark band to look out of
    for k in range(5): M.b2((-.10, .80 + k * .022, f + .001), (.10, .81 + k * .022, f + .012), 'dark', '#1a1c1e', .002)  # it speaks from here
    M.quad((-.0, .66, f - .0015), .16, .08, 'print', CARD['badge'], (0, np.pi, 0)); M.b2((-.085, .617, f), (.085, .703, f + .01), 'steel', STEEL, .003)
    for x in (-.155, .155): M.lathe([(.062, 0), (.066, .012), (.058, .02), (.05, .014)], 20, 'steel', STEEL, (x, .44, f + .004), (-P2, 0, 0), capt=False)
    for s in (-1, 1):  # three drawers a side
        for y0, y1 in ((.36, .54), (.56, .74), (.76, .98)): w = .30; M.b2((s * .306 - .006, y0, -w), (s * .306 + .006, y1, w + .06), 'enamel', '#e2d9be', .006); M.tube([(s * .311, y1 - .05, -.08), (s * .334, y1 - .05, -.07), (s * .334, y1 - .05, .13), (s * .311, y1 - .05, .14)], .007, 7, 'steel', STEEL)
    M.tube([(-.24, 1.18, .46), (-.24, 1.20, .56), (.24, 1.20, .56), (.24, 1.18, .46)], .014, 9, 'steel', STEEL)
    # towels, a kidney dish, a jug on the top; a rail so that they stay there
    M.tube([(.19, 1.41, -.33), (-.19, 1.41, -.33), (-.22, 1.41, -.30), (-.22, 1.41, .30), (-.19, 1.41, .33), (.19, 1.41, .33), (.22, 1.41, .30), (.22, 1.41, -.30), (.19, 1.41, -.33)], .007, 7, 'steel', STEEL, caps=False); [M.cyl((x, 1.33, z), (x, 1.41, z), .006, 6, 'steel', STEEL) for x in (-.21, .21) for z in (-.28, 0, .28)]; [M.box((-.05, 1.385 + i * .05, .13), (.26, .046, .30), 'cloth', (SHEET, '#c9d4d0', SHEET)[i], .02, (0, .04 * i, 0), seg=2) for i in range(3)]
    M.lathe([(.04, 0), (.055, .03), (.05, .12), (.055, .15), (.05, .15), (.045, .01)], 16, 'enamel', '#dfe6e4', (.09, 1.355, -.20)); loft(M, [((-.09, 1.36 + y, -.20), a, b) for y, a, b in ((0, .05, .08), (.035, .065, .10))], 'steel', STEEL, 18, caps=True)
    E = new('porter_eye'); [loft(E, [((x, .44, f + .012 - d), a, a) for d, a in ((0, .05), (.008, .048), (.016, .03), (.019, .002))], 'eye', '#ffffff', 18, 80, False) for x in (-.155, .155)]
    A = new('porter_arm')  # one padded arm, hinge at the origin, lying back along +z; it only ever holds a sleeve
    A.cyl((0, -.05, 0), (0, .05, 0), .024, 12, 'steel', STEEL); A.strut((0, 0, 0), (0, 0, .52), .02, .05, 'steel', STEEL, .006); A.box((0, 0, .36), (.045, .085, .36), 'dark', '#2a2c2e', .02, seg=2); A.box((-.012, 0, .54), (.06, .10, .06), 'dark', '#2a2c2e', .024, seg=2)
def plug():  # in its socket: pins to -z ... body towards +z, a lamp in it
    M = new('plug'); M.lathe([(.036, 0), (.040, .01), (.040, .05), (.032, .07), (.028, .12), (.016, .14)], 16, 'coat', RED, (0, 0, 0), (P2, 0, 0)); M.b2((-.012, .036, .02), (.012, .05, .05), 'steel', STEEL, .003); M.lathe([(.010, 0), (.008, .008), (.001, .010)], 10, 'lume', '#ff9a40', (0, .05, .04)); 
def crank():  # turns about z; handle grip 0.24 out
    M = new('crank'); M.lathe([(.055, 0), (.055, .09), (.04, .10)], 16, 'steel', STEEL, (0, 0, 0), (P2, 0, 0)); M.strut((0, 0, .06), (0, -.27, .08), .045, .022, 'steel', STEEL, .006); M.cyl((0, -.26, .08), (0, -.26, .30), .012, 10, 'steel', STEEL); M.lathe([(.014, 0), (.02, .01), (.022, .08), (.02, .16), (.012, .17)], 14, 'wood', OAK, (0, -.26, .115), (P2, 0, 0))
def wing():  # pump handle, turns about z
    M = new('pumpbar'); M.strut((-.02, 0, 0), (.38, .10, 0), .018, .03, 'steel', STEEL, .004); M.lathe([(.013, 0), (.018, .02), (.018, .12), (.01, .13)], 12, 'wood', OAK, (.34, .09, 0), (0, 0, -P2 + .25))
def tap(): M = new('tap'); M.strut((-.075, 0, 0), (.075, 0, 0), .022, .014, 'coat', RED, .004); M.lathe([(.014, -.03), (.018, 0), (.01, .012)], 10, 'brass', BRASS)
def torch():  # grandfather's torch: ribbed, brass and black, glass to -z
    M = new('torch'); M.lathe([(.004, -.10), (.016, -.10), (.0175, -.095), (.0175, .055), (.020, .068), (.029, .088), (.030, .108), (.027, .110), (.026, .098)], 26, 'dark', '#1c1e20', (0, 0, 0), (-P2, 0, 0), ang=35, capt=False); [M.lathe([(.0178, y), (.0190, y + .003), (.0178, y + .006)], 24, 'dark', '#121314', (0, 0, 0), (-P2, 0, 0), capb=False, capt=False) for y in np.arange(-.085, .03, .010)]; [M.lathe([(a, y - .004), (a + .0015, y), (a, y + .004)], 24, 'brass', BRASS, (0, 0, 0), (-P2, 0, 0), capb=False, capt=False) for a, y in ((.0178, .052), (.030, .104), (.0176, -.092))]; M.b2((-.005, .0165, -.028), (.005, .0215, -.008), 'brass', BRASS, .0015)
    L_ = new('torch_lens'); L_.lathe([(.0265, .101), (.018, .104), (.001, .106)], 24, 'lens', '#ffffff', (0, 0, 0), (-P2, 0, 0), capb=False, capt=False)
def scarf(): pass
leaf(); cabdoor(); porter(); plug(); crank(); wing(); tap(); torch(); [m.bake(26 if not LO else 12, .8, -9., .35) for m in P]; out('props', P)
