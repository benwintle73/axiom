"""A second shell for the Hunter's skeleton, straight from the bench: a blank nose, one lamp in the chest, an open frame, sheet metal with the marking-out still on it.
python enemy_hunter9.py [preview]"""
import sys; from enemy_bare import *
J = dict(body=(0, .16, .66), rump=(0, -.16, .65), head=(0, .44, .70), tail=(0, -.40, .70), aFR=(.135, .27, .64), bFR=(.185, .13, .405), cFR=(.170, .275, .150), aBR=(.125, -.33, .62), bBR=(.180, -.175, .395), cBR=(.170, -.44, .205), scapR=(.115, .22, .74), back=(0, -.10, .76))
for k in list(J):
    if k[-1] == 'R': J[k[:-1] + 'L'] = (-J[k][0], *J[k][1:])
PAR = dict(body=None, rump='body', head='body', tail='rump', aFL='body', bFL='aFL', cFL='bFL', aFR='body', bFR='aFR', cFR='bFR', aBL='rump', bBL='aBL', cBL='bBL', aBR='rump', bBR='aBR', cBR='bBR', scapL='body', scapR='body', back='rump')
K = Bare('hunter9', {b: (PAR[b], J[b]) for b in PAR}, dict(scapR=(.7, 0, .3), scapL=(-.7, 0, .3), back=(0, 0, .8))); K.used = .10; K.fine = .21; K.lean = .60
S, L, C, B, X, T_, Lt = K.shell, K.loft, K.cyl, K.box, K.plate, K.tube, K.lathe; R = dict(mir=True); UP = dict(up=(0, 0, 1)); Y = (0, 1, 0); sm = dict(small=True)
K.tint['shell'] = ((.80, .81, .80), .30, 0, .25, (.42, .43, .43))
def hinge(c, ax, r, w, bone, mat='cast', n=18, both=False, **k):  # a drum and the nut one sees
    c = V(c); a = V(ax).normalized(); K.hold.append(Lt([(r * .72, -w), (r, -w * .74), (r, w * .74), (r * .72, w)], tuple(c), tuple(a), bone, mat, n=n, full=1, **k))
    for q in (-1, 1) if both else (1,): K.hold.append(Lt([(r * .70, 0), (r * .62, .0050), (r * .30, .0055), (0, .0125)], tuple(c + a * q * (w - .001)), tuple(a * q), bone, 'turned', n=12, full=1, **k))
K.joint2 = hinge
def bolt(c, ax, bone, r=.0058, **k): Lt([(r * 1.12, 0), (r, r * .95), (0, r * 1.0)], c, ax, bone, 'turned', n=6, sharp=25, **{**sm, **k})
def wire(pts, r, bone, m='cable', nv=12, n=6, **k): T_(pts, r, bone, m, n=n, nv=nv, **k)
# ---------------- frame: four bulkheads on four rails, and one can see between them
BH = [(.335, .665, .078, .084), (.215, .655, .092, .100), (.095, .660, .082, .088), (.020, .672, .058, .064)]
for i, (y, z, a, b) in enumerate(BH):
    n = 26; an = np.linspace(0, 2 * math.pi, n, endpoint=False); q = lambda k, e: (math.copysign(abs(math.sin(k)) ** .72, math.sin(k)) * (a - e), y, z + math.copysign(abs(math.cos(k)) ** .72, math.cos(k)) * (b - e)); v = [(p[0], p[1] + d, p[2]) for d, e in ((-.0055, 0), (.0055, 0), (.0055, .017), (-.0055, .017)) for p in (q(k, e) for k in an)]
    (K.add(v, [(r_ * n + k, r_ * n + (k + 1) % n, ((r_ + 1) % 4) * n + (k + 1) % n, ((r_ + 1) % 4) * n + k) for r_ in range(4) for k in range(n)], 'body', 'cast'))
for (x, dz) in ((.052, .062), (.060, -.052)):
    T_([(x * a / .092, y, z + dz * b / .1) for y, z, a, b in BH], .0088, 'body', 'turned', n=8, nv=6, **R)
    for y, z, a, b in BH: Lt([(.0145, -.010), (.0145, .010)], (x * a / .092, y, z + dz * b / .1), Y, 'body', 'cast', n=10, **R)
# what is inside: a pack of cells in its tray, a drive, a loom tied with string
B((0, .155, .640), (.040, .052, .038), 'body', 'sheet', bevel=.004); B((0, .155, .681), (.036, .048, .0035), 'body', 'black', bevel=.0015)
for y in (.122, .155, .188): Lt([(.0100, 0), (.0100, .009), (0, .011)], (-.018, y, .683), (0, 0, 1), 'body', 'brass', n=12, small=y > .15); Lt([(.0100, 0), (.0100, .009), (0, .011)], (.018, y, .683), (0, 0, 1), 'body', 'cu', n=12, small=y > .15)
B((.0412, .155, .640), (.0012, .034, .024), 'body', 'paper', bevel=.0003)
Lt([(.030, -.036), (.036, -.032), (.036, .030), (.030, .036)], (0, .275, .640), Y, 'body', 'cu', n=22); [K.ring((0, .275 + d, .640), Y, .0362, .0024, 'body', 'turned', n=22, m=5, small=True) for d in (-.024, .0, .024)]
wire([(.024, .30, .676), (.030, .22, .712), (.026, .13, .722), (.020, .04, .715), (.018, -.06, .706), (.022, -.16, .712)], .0052, 'body', 'red', nv=16, **R); wire([(.012, .31, .682), (.014, .20, .722), (.010, .10, .728), (.008, .0, .720), (.010, -.10, .712)], .0046, 'body', 'black', nv=16, **R)
for y, z in ((.215, .7165), (.095, .7255), (.02, .7155)): K.ring((0, y, z - .004), Y, .031, .0022, 'body', 'string', n=16, m=5, small=True)
# waist: two bellows rings and a pair of rams
for i in range(4): Lt([(.034, -.014), (.050, -.009), (.050, .009), (.034, .014)], (0, .004 - i * .036, .672), Y, 'body' if i < 2 else 'rump', 'rubber2', n=20)
K.ram((.050, .055, .638), (.054, -.135, .634), .0088, 'body', **R)
# ---------------- the lamp: where a chest would be
LC = V(0, .388, .588); LX = V(0, 1, -.02).normalized(); lp = lambda d: tuple(LC + LX * d)
for s_ in (1,): L([(.040, .325, .622, .010, .012, 2.4), (.044, .372, .600, .009, .010, 2.4)], 'body', 'turned', nu=10, nv=3, **UP, **R)
K.hold.append(Lt([(.020, -.044), (.046, -.036), (.057, -.012), (.059, .010), (.056, .016), (.050, .016), (.046, .008)], lp(0), tuple(LX), 'body', 'brushed', n=34, full=1)); K.hold.append(Lt([(.0465, .006), (.0440, .001), (.030, -.010), (.012, -.016), (0, -.017)], lp(0), tuple(LX), 'body', 'turned', n=30, full=1))
Lt([(.0350, -.004), (.0330, .004), (.0230, .012), (.0100, .0165), (0, .0175)], lp(0), tuple(LX), 'body', 'glow', n=28)
F0 = frame(LX, (0, 0, 1))
for i in range(3): a = i * 2 * math.pi / 3 + math.pi / 2; d = F0.col[0] * math.cos(a) + F0.col[1] * math.sin(a); T_([tuple(LC + d * .053 + LX * .012), tuple(LC + d * .040 + LX * .022), tuple(LC + d * .012 + LX * .0275), tuple(LC + LX * .028)], .0022, 'body', 'turned', n=6, nv=7)
for i in range(6): a = i * math.pi / 3; d = F0.col[0] * math.cos(a) + F0.col[1] * math.sin(a); bolt(tuple(LC + d * .053 + LX * .016), tuple(LX), 'body', r=.0040)
wire([(.012, .345, .590), (.030, .322, .605), (.030, .290, .612), (.020, .262, .628)], .0050, 'body', 'cable', nv=12)
# belly pan, held on by three bolts of six
X([(0, .055, .600, .050, .040, 2.8), (0, .16, .588, .074, .050, 2.8), (0, .27, .590, .070, .050, 2.8), (0, .325, .600, .056, .044, 2.8)], [(140, 220), (128, 232), (128, 232), (138, 222)], 'body', 'sheet', nu=22, nv=12, th=.0045, roll=.004, **UP)
for x, y in ((.030, .075), (-.036, .285), (.036, .285)): z, rx, rz = (float(np.interp(y, (.055, .16, .27, .325), c)) for c in ((.600, .588, .590, .600), (.050, .074, .070, .056), (.040, .050, .050, .044))); bolt((x, y, z - rz * (1 - (abs(x) / rx) ** 2.8) ** (1 / 2.8) + .0015), (x * 4, 0, -1), 'body')
# ---------------- rump: a drum gearbox and its two motors
L([(0, -.125, .668, .050, .052, 2.6), (0, -.150, .664, .070, .068, 2.6), (0, -.175, .660, .078, .074, 2.6), (0, -.190, .658, .078, .074, 2.6)], 'rump', 'cast', nu=26, nv=5, **UP); L([(0, -.188, .656, .070, .066, 2.4), (0, -.36, .652, .072, .066, 2.4), (0, -.405, .662, .054, .050, 2.4), (0, -.420, .668, .036, .034, 2.2)], 'rump', 'iron', nu=26, nv=6, **UP)
for i in range(6): K.ring((0, -.214 - i * .023, .656), Y, .0745, .0046, 'rump', 'cast', n=28, m=4, small=i % 2 > 0)
B((0, -.27, .600), (.038, .060, .014), 'rump', 'sheet', bevel=.004); [bolt((x, y, .586), (0, 0, -1), 'rump') for x in (-.026, .026) for y in (-.225, -.315)]
Lt([(.040, 0), (.040, .010), (.030, .014), (.026, .010), (0, .010)], (0, -.418, .668), (0, -1, 0), 'rump', 'turned', n=22)
wire([(.040, -.17, .720), (.062, -.24, .716), (.070, -.31, .700), (.090, -.335, .660)], .0050, 'rump', 'red', nv=12, **R)
# ---------------- shoulder leaves: one pressing each, white enamel, edges still bright
LF = [(.118, .335, .690, .030, .060, 2.4), (.128, .27, .735, .034, .105, 2.4), (.122, .17, .765, .030, .100, 2.4), (.105, .06, .762, .020, .060, 2.4), (.090, .0, .748, .008, .022, 2)]
K.hold.append(S(LF, 'scapR', 'shell', arc=(-30, 165), th=.0055, nu=15, nv=10, **UP, **R)); T_([(x + rx * math.cos(math.radians(8)) * .2, y, z + rz * .985 + .001) for x, y, z, rx, rz, *_ in LF], .0030, 'scapR', 'brushed', n=6, nv=18, **R)
for y, z in ((.27, .800), (.15, .820)): bolt((.158, y, z - .055), (1, 0, .25), 'scapR', r=.0070, small=False, **R)
B((.098, .245, .700), (.010, .030, .012), 'scapR', 'cast', bevel=.003, **R)
# the back sheet: folded, not painted
K.hold.append(X([(0, -.04, .735, .070, .036, 2.6), (0, -.09, .733, .096, .050, 2.6), (0, -.20, .722, .116, .060, 2.6), (0, -.33, .712, .102, .058, 2.6), (0, -.41, .706, .070, .042, 2.6)], [(-56, 56), (-72, 72), (-80, 80), (-74, 74), (-58, 58)], 'back', 'brushed', nu=24, nv=11, th=.005, roll=.004, **UP)); B((0, -.205, .7835), (.034, .054, .0022), 'back', 'black', bevel=.0008); [B((0, -.17 - i * .023, .7862), (.026, .0055, .0022), 'back', 'sheet', bevel=.0008, small=True) for i in range(4)]
for x, y in ((.074, -.115), (.082, -.305)): bolt((x, y, .7645 - (.004 if y < -.2 else 0)), (x * 3, 0, 1), 'back', r=.0062, **R)
# ---------------- the nose: a blank. Nothing has been cut into it
C((0, .372, .700), (0, .455, .705), .0230, 'head', 'turned', n=16); K.joint2((0, .432, .704), (1, 0, 0), .031, .038, 'head', n=18, both=True)
NS = [(0, .452, .712, .029, .033, 2.3), (0, .468, .713, .044, .050, 2.4), (0, .500, .715, .052, .058, 2.5), (0, .545, .714, .050, .055, 2.5), (0, .590, .710, .042, .045, 2.4), (0, .624, .7055, .030, .032, 2.2), (0, .645, .7025, .017, .018, 2.1), (0, .653, .701, .005, .006, 2)]
K.hold.append(L(NS, 'head', 'shell', nu=38, nv=14, **UP)); K.ring((0, .4685, .713), Y, .0475, .0030, 'head', 'brushed', n=30, m=6)
T_([(0, y, z - rz * 1.0 + .0004) for _, y, z, rx, rz, *_ in NS[1:7]], .0016, 'head', 'weld', n=5, nv=16)
wire([(.018, .455, .678), (.024, .42, .655), (.020, .37, .668)], .0046, 'head', 'black', nv=9, **R)
# ---------------- tail: a stub with its ends not joined to anything
C((0, -.40, .70), (0, -.462, .728), .0165, 'tail', 'cast', n=14); Lt([(.0195, 0), (.0210, .003), (.0210, .014), (.0170, .017), (.012, .017), (.012, .008), (0, .008)], (0, -.460, .727), (0, -.92, .40), 'tail', 'brass', n=20)
for i, (x, m, e) in enumerate(((-.0055, 'red', .032), (.0055, 'black', .020), (0, 'cable', .046))): a = V(x, -.468, .7305 + .004 * (i == 2)); T_([tuple(a), tuple(a + V(x * 1.2, -.030, .012)), tuple(a + V(x * 2.4, -.052, .012 + e * .4)), tuple(a + V(x * 3, -.066, e))], .0036, 'tail', m, n=7, nv=8); b = a + V(x * 3, -.066, e); C(tuple(b), tuple(b + V(x * .3, -.005, .012)), .0019, 'tail', 'cu', n=6, small=True)
# ---------------- front leg: two rods, a ram, a drum at each joint
a, b, c = V(J['aFR']), V(J['bFR']), V(J['cFR'])
def limb(p, q, bone, r, wide, ax=(1, 0, 0)):  # two side plates with a web, cut from sheet: light, and one sees through it
    p, q = V(p), V(q); d = (q - p).normalized(); s_ = V(ax); s_ = (s_ - d * s_.dot(d)).normalized(); n_ = s_.cross(d)
    for e in (-1, 1): L([(*(p.lerp(q, t) + s_ * r * e), .0036, w * wide, 3) for t, w in ((.06, .80), (.25, 1.), (.60, .78), (.94, .58))], bone, 'brushed', nu=12, nv=6, up=tuple(n_), **R)
    for t in (.30, .55, .78): C(tuple(p.lerp(q, t) - s_ * r), tuple(p.lerp(q, t) + s_ * r), .0068, bone, 'turned', n=10, **R); bolt(tuple(p.lerp(q, t) + s_ * (r + .0034)), tuple(s_), bone, r=.0052, **R)
K.joint2(tuple(a), (1, 0, 0), .047, .036, 'aFR', 'iron', n=16, **R); limb(a, b, 'aFR', .0205, .030); K.ram(tuple(a.lerp(b, .15) + V(0, -.050, -.0)), tuple(a.lerp(b, .88) + V(0, -.034, 0)), .0092, 'aFR', **R)
S([(*a.lerp(b, .10), .040, .052, 2.6), (*a.lerp(b, .38), .044, .058, 2.6), (*a.lerp(b, .70), .036, .046, 2.6)], 'aFR', 'shell', arc=(20, 160), th=.0045, nu=11, nv=6, up=(0, 1, .5), **R)
K.joint2(tuple(b), (1, 0, 0), .034, .030, 'bFR', 'iron', n=16, **R); C(tuple(b), tuple(c), .0145, 'bFR', 'turned', n=14, **R); C(tuple(b.lerp(c, .16)), tuple(b.lerp(c, .52)), .0205, 'bFR', 'cast', n=18, **R); K.ring(tuple(b.lerp(c, .53)), tuple(c - b), .0195, .0030, 'bFR', 'brass', n=18, m=6, **R); K.ram(tuple(b.lerp(c, .12) + V(0, -.028, -.020)), tuple(c + V(0, -.020, .018)), .0068, 'bFR', **R); wire([tuple(b + V(.018, .020, .01)), tuple(b.lerp(c, .3) + V(.018, .022, .012)), tuple(b.lerp(c, .7) + V(.014, .018, .010)), tuple(c + V(.016, .006, .016))], .0036, 'bFR', 'red', nv=10, **R)
K.joint2(tuple(c), (1, 0, 0), .0235, .024, 'cFR', n=16, **R); x = c.x
K.prism([(.255, .150), (.292, .155), (.330, .075), (.352, .012), (.345, .0), (.318, .004), (.285, .070)], x - .010, x + .010, 'cFR', 'cast', bevel=.0035, **R); K.hold.append(K.prism([(.270, .215), (.318, .170), (.366, .095), (.402, .004), (.352, .0), (.322, .080), (.292, .150)], x - .0032, x + .0032, 'cFR', 'brushed', bevel=.0014, **R)); [bolt((x + .010, y, z), (1, 0, 0), 'cFR', r=.0044, **R) for y, z in ((.290, .128), (.322, .062))]; B((x, .305, .016), (.024, .036, .013), 'cFR', 'rubber2', bevel=.005, **R)
# ---------------- back leg
a, b, c = V(J['aBR']), V(J['bBR']), V(J['cBR']); K.joint2(tuple(a), (1, 0, 0), .055, .038, 'aBR', 'iron', n=16, **R); limb(a, b, 'aBR', .0235, .040); K.ram(tuple(a.lerp(b, .2) + V(0, -.055, -.048)), tuple(b + V(0, -.034, -.030)), .0120, 'aBR', **R)
S([(*a.lerp(b, .06), .046, .070, 2.5), (*a.lerp(b, .30), .051, .084, 2.5), (*a.lerp(b, .62), .043, .062, 2.5)], 'aBR', 'shell', arc=(22, 158), th=.0050, nu=12, nv=6, up=(0, -1, -.6), **R)
h0, h1 = a.lerp(b, .30) + V(0, .046, .030), a.lerp(b, .82) + V(0, .032, .024); n = 26; T_([tuple(h0.lerp(h1, i / n) + V(.0115 * math.cos(i * 2.2), .0085 * math.sin(i * 2.2), .0075 * math.sin(i * 2.2))) for i in range(n + 1)], .0026, 'aBR', 'turned', n=4, nv=48, **R); C(tuple(h0), tuple(h1), .0058, 'aBR', 'iron', n=8, **R)
K.joint2(tuple(b), (1, 0, 0), .038, .032, 'bBR', 'iron', n=16, **R); C(tuple(b), tuple(c), .0155, 'bBR', 'turned', n=14, **R); C(tuple(b.lerp(c, .12)), tuple(b.lerp(c, .46)), .0225, 'bBR', 'cast', n=18, **R); K.ring(tuple(b.lerp(c, .47)), tuple(c - b), .0212, .0032, 'bBR', 'brass', n=18, m=6, **R); K.ram(tuple(b.lerp(c, .10) + V(0, .022, -.032)), tuple(c + V(0, .016, -.026)), .0074, 'bBR', **R)
K.joint2(tuple(c), (1, 0, 0), .0255, .026, 'cBR', n=16, **R); K.prism([(-.462, .200), (-.425, .222), (-.392, .110), (-.360, .030), (-.350, .0), (-.415, .0), (-.424, .060)], x - .013, x + .013, 'cBR', 'cast', bevel=.004, **R); [bolt((x + .013, y, z), (1, 0, 0), 'cBR', r=.0046, **R) for y, z in ((-.428, .150), (-.398, .060))]; B((x, -.378, .015), (.028, .046, .014), 'cBR', 'rubber2', bevel=.005, **R)
# marking-out: pencil and scriber, a number, a paper label
INK = (.10, .14, .24)
def centre(d): d.ellipse((60, 60, 196, 196), outline=255, width=9); d.line((20, 128, 236, 128), fill=255, width=7); d.line((128, 20, 128, 236), fill=255, width=7)
K.decal(text([centre], 256, 256), (.86, .20, 1.065), .062, .062, 'x', INK); K.decal(text([('9', 210, 40, 0)], 220, 240), (.0, -.105, 1.57), .055, .060, 'z', INK)
K.decal(text([('TOP', 96, 12, 60)], 240, 220), (0, .545, .768), .046, .042, 'z', INK); K.groove((.8, .20, 1.05), (0, 1, .10), (.82, .20, 1.05), .16)
if __name__ == '__main__':
    if 'preview' in sys.argv: preview(K, 'hunter9_clay', (0, 40, 90, 200), c=(0, 0, .5), ortho=1.5, res=(620, 560)); sys.exit()
    build(K, 2048, 14000, 3200, dust=0)
