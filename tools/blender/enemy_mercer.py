"""The bare one: a man's height, a man's stoop, nothing over the metal. Same skeleton as the Sentinel. glow = the right lamp, heat = the left lamp, so either can brighten alone.
python enemy_mercer.py [preview [head|hand|foot|back]]"""
import sys; from enemy_bare import *
J = dict(hips=(0, 0, .985), spine=(0, -.014, 1.095), chest=(0, -.030, 1.255), neck=(0, -.028, 1.470), head=(0, .026, 1.560), clavR=(.028, .006, 1.425), uarmR=(.186, .004, 1.402), thighR=(.092, 0, .940), shinR=(.104, .016, .512), footR=(.112, -.012, .100))
u = V(.52, .06, -.85).normalized(); f = V(.42, .36, -.83).normalized(); J['farmR'] = tuple(V(J['uarmR']) + u * .285); J['handR'] = tuple(V(J['farmR']) + f * .258)
for k in list(J):
    if k[-1] == 'R': J[k[:-1] + 'L'] = (-J[k][0], *J[k][1:])
PAR = dict(hips=None, spine='hips', chest='spine', neck='chest', head='neck', clavL='chest', uarmL='clavL', farmL='uarmL', handL='farmL', clavR='chest', uarmR='clavR', farmR='uarmR', handR='farmR', thighL='hips', shinL='thighL', footL='shinL', thighR='hips', shinR='thighR', footR='shinR', gun=None, mag='gun', bib='chest', padL='clavL', padR='clavR', cuisL='thighL', cuisR='thighR', eyeL='head', armR='farmR')
G = (0, .75, 1.2); J.update(gun=G, mag=(0, .85, 1.18), bib=(0, .085, 1.32), padR=(.215, .002, 1.43), padL=(-.215, .002, 1.43), cuisR=(.105, .055, .74), cuisL=(-.105, .055, .74), eyeL=(-.031, .118, 1.672), armR=tuple(V(J['farmR']) + f * .11))
SHIFT = dict(bib=(0, .9, .55), padR=(.75, 0, .2), padL=(-.75, 0, .2), cuisR=(.7, .1, 0), cuisL=(-.7, .1, 0), armR=(.6, .5, -.1))
K = Bare('mercer', {b: (PAR[b], J[b]) for b in PAR}, SHIFT); K.lean = .70; L, C, B, X, T_, Lt = K.loft, K.cyl, K.box, K.plate, K.tube, K.lathe; R = dict(mir=True); sm = dict(small=True)
grow = lambda S_, e: [(a, b, c, d + e, g + e, *h) for a, b, c, d, g, *h in S_]
def nut(c, ax, bone, r=.009, **k): Lt([(r * 1.3, 0), (r * 1.3, .0016), (r, .0020), (r, r * .9), (r * .5, r * 1.05), (r * .42, r * 1.45), (0, r * 1.5)][1:], c, ax, bone, k.pop('mat', 'turned'), n=6, sharp=25, **{**sm, **k})
def bead(pts, bone, r=.0026, nv=30, **k): T_(pts, r, bone, 'weld', n=5, nv=round(nv * .62), **k)
def sinew(a, b, off, r, bone, mats, bow=(0, 0, 0), nv=7, n=6, spread=1., eyes=True, **k):  # a flat bundle from one anchor to another, bellied in the middle
    a, b, bow = V(a), V(b), V(bow)
    for (d, m) in zip(off, mats): d = V(d); pts = [a.lerp(b, t) + bow * math.sin(math.pi * t) + d * (.55 + .45 * spread * math.sin(math.pi * t)) for t in (0, .12, .3, .5, .7, .88, 1)]; K.hold.append(T_([tuple(p) for p in pts], r, bone, m, n=n, nv=nv, **k))
    if eyes:
        ax = (b - a).normalized(); w = max((V(d).length for d in off), default=0) * .6 + r
        for p, q in ((a, 1), (b, -1)): Lt([(w * .8, -.004), (w, 0), (w, .017), (w * .7, .020)][1:], tuple(p - ax * q * .004), tuple(ax * q), bone, 'turned', n=10, **k)
# ---------------- pelvis: one casting, two hip drums
L([(0, .004, .850, .024, .030, 2.2), (0, .003, .872, .046, .054, 2.4), (0, 0, .910, .076, .080, 2.6), (0, -.006, .955, .104, .090, 2.8), (0, -.008, .992, .112, .088, 2.8), (0, -.009, 1.012, .102, .080, 2.7), (0, -.009, 1.018, .088, .068, 2.6)], 'hips', 'cast', nu=32, nv=17)
C((-.128, 0, .940), (.128, 0, .940), .037, 'hips', 'turned', n=18)
X([(0, -.004, .895, .070, .079, 2.6), (0, -.004, .940, .097, .0915, 2.7), (0, -.007, .985, .115, .0915, 2.8), (0, -.008, 1.004, .112, .087, 2.8)], [(-16, 16), (-34, 34), (-58, 58), (-62, 62)], 'hips', 'brushed', nu=26, nv=12, th=.006, roll=.004)
for x in (-.062, .062): K.screw((x, .0815 - abs(x) * .16, .984), (x * 3, 1, 0), 'hips', r=.0052)
X([(0, -.006, .900, .072, .080, 2.6), (0, -.006, .945, .100, .0925, 2.7), (0, -.009, 1.000, .113, .0885, 2.8)], [(166, 194), (146, 214), (138, 222)], 'hips', 'sheet', nu=22, nv=10, th=.006, roll=.004)
for x in (-.040, .040): nut((x, -.0965, .972), (0, -1, 0), 'hips', r=.0062)
Lt([(.060, -.006), (.072, -.002), (.072, .012), (.066, .018), (.050, .020)], (0, -.012, 1.016), (0, 0, 1), 'hips', 'turned', n=32)
# ---------------- waist: a spine one can count, a pump where a stomach would be, sinews to each side
C((0, -.052, 1.015), (0, -.062, 1.225), .019, 'spine', 'turned', n=12)
for i in range(5):
    z = 1.046 + i * .040; y = -.054 - i * .0022; Lt([(.026, -.013), (.034, -.010), (.036, 0), (.034, .010), (.026, .013)], (0, y, z), (0, -.05, 1), 'spine', 'cast', n=16); K.prism([(y - .030, z - .010), (y - .046, z - .012), (y - .050, z - .004), (y - .046, z + .004), (y - .030, z + .011)], -.0065, .0065, 'spine', 'iron', bevel=.002)
    for s_ in (1,): B((.041, y - .008, z), (.010, .007, .0055), 'spine', 'cast', bevel=.002, small=True, **R)
Lt([(.030, -.076), (.050, -.070), (.058, -.058), (.0585, -.046), (.0555, -.043), (.0555, .037), (.0585, .040), (.058, .054), (.050, .066), (.034, .072)], (0, .014, 1.118), (0, -.06, 1), 'spine', 'sheet', n=34); [K.ring((0, .014 - .0036 * i, 1.118 + z), (0, -.06, 1), .0560, .0030, 'spine', 'turned', n=30, m=6) for i, z in enumerate((-.030, .022))]
Lt([(.019, 0), (.019, .006), (.015, .009), (.015, .014), (0, .015)], (0, .0655, 1.120), (0, 1, .06), 'spine', 'brass', n=18); T_([(.0, .080, 1.120), (.012, .092, 1.116), (.040, .086, 1.104), (.066, .058, 1.078), (.070, .030, 1.052)], .0048, 'spine', 'braid', n=7, nv=14)
T_([(-.034, .060, 1.160), (-.052, .062, 1.176), (-.062, .050, 1.200), (-.060, .034, 1.225)], .0052, 'spine', 'cu', n=8, nv=10); B((-.030, .056, 1.156), (.009, .010, .008), 'spine', 'brass', bevel=.002, small=True)
X([(0, -.010, 1.034, .112, .078, 2.4), (0, -.012, 1.075, .117, .083, 2.4), (0, -.016, 1.125, .117, .084, 2.4), (0, -.020, 1.178, .119, .084, 2.4), (0, -.022, 1.198, .119, .083, 2.4)], [(66, 96), (58, 112), (56, 116), (58, 118), (66, 108)], 'spine', 'sheet', nu=14, nv=12, th=.0045, roll=.004, **R); [K.screw((x, y, z), (1, y * 6, 0), 'spine', r=.0046, small=False, **R) for x, y, z in ((.1155, .010, 1.066), (.1175, .008, 1.180), (.1130, -.050, 1.176))]
sinew((.080, .034, 1.018), (.104, .030, 1.216), [(-.010, .008, 0), (0, .004, 0), (.007, -.006, 0), (-.004, -.010, 0)], .0062, 'spine', ('cable', 'black', 'cable', 'braid'), bow=(.004, .008, 0), **R)
sinew((.074, -.044, 1.018), (.092, -.060, 1.216), [(-.008, 0, 0), (.004, .004, 0), (.007, -.008, 0)], .0060, 'spine', ('black', 'cable', 'black'), bow=(.006, -.006, 0), **R)
K.ram((.046, .054, 1.026), (.058, .058, 1.212), .0092, 'spine', t=.60, **R)
# ---------------- chest: a cast cage with its ribs showing
CG = [(0, -.022, 1.205, .098, .074, 2.4), (0, -.024, 1.235, .118, .088, 2.5), (0, -.028, 1.290, .134, .100, 2.5), (0, -.030, 1.350, .138, .104, 2.5), (0, -.026, 1.400, .128, .094, 2.5), (0, -.018, 1.436, .098, .072, 2.4), (0, -.014, 1.452, .062, .050, 2.2)]
L(grow(CG, -.014), 'chest', 'iron', nu=24, nv=11)
for i, z in enumerate((1.222, 1.256, 1.290, 1.324, 1.358)):  # ribs: from the spine round to the breastplate, dropping as they come forward
    c = [float(np.interp(z, [q_[2] for q_ in CG], [q_[k_] for q_ in CG])) for k_ in (0, 1, 3, 4)]; pts = []
    for a in np.linspace(172, 34, 11): t = math.radians(a); p = 2 / 2.5; pts.append((c[0] + abs(math.sin(t)) ** p * (c[2] + .002), c[1] + math.copysign(abs(math.cos(t)) ** p, math.cos(t)) * (c[3] + .002), z + .020 - .040 * (1 - abs(a - 90) / 90) * (1 if a < 90 else .4) - .004 * (a < 60), .0085, .0055, 2.6))
    L(pts, 'chest', 'cast', nu=6, nv=12, up=(0, 0, 1), **R)
for i, z in enumerate((1.238, 1.272, 1.306, 1.340)): T_([(.118, -.060, z + .016), (.134, -.022, z + .004), (.126, .024, z - .006), (.100, .056, z - .010)], .0056, 'chest', 'black' if i % 2 else 'cable', n=6, nv=8, small=True, **R)
for i in range(5): z = 1.246 + i * .037; y = -.104 - .016 * math.sin(i / 4 * math.pi) + .004 * i; Lt([(.022, -.013), (.030, -.010), (.032, 0), (.030, .010), (.022, .013)], (0, y, z), (0, .02 * i, 1), 'chest', 'cast', n=14); K.prism([(y - .024, z - .010), (y - .042, z - .013), (y - .047, z - .005), (y - .042, z + .003), (y - .024, z + .011)], -.0065, .0065, 'chest', 'iron', bevel=.002)
C((0, -.100, 1.225), (0, -.080, 1.440), .016, 'chest', 'turned', n=10)
# shoulder blades: two bent sheets, one patched
X([(.0, -.034, 1.268, .128, .098, 2.5), (.0, -.036, 1.320, .143, .1095, 2.5), (.0, -.036, 1.375, .143, .1085, 2.5), (.0, -.028, 1.420, .122, .092, 2.5)], [(148, 156), (128, 160), (114, 161), (112, 158)], 'chest', 'brushed', nu=18, nv=12, th=.006, roll=.005, **R)
for p in ((.045, -.1465, 1.392), (.104, -.110, 1.396), (.066, -.1375, 1.302)): K.screw(p, (p[0] * 5, -1, 0), 'chest', r=.0050, **R)
B((-.071, -.1445, 1.350), (.022, .0022, .015), 'chest', 'sheet', bevel=.001, rot=Matrix.Rotation(.36, 3, 'Z') @ Matrix.Rotation(.12, 3, 'Y'))
# the fall of the neck into the shoulders: what makes a man of it from behind
for i, (a, b, bw) in enumerate((((.030, -.062, 1.530), (.146, -.020, 1.436), (.0, -.004, -.016)), ((.026, -.070, 1.512), (.122, -.044, 1.430), (.0, -.008, -.014)), ((.022, -.074, 1.492), (.092, -.066, 1.418), (.0, -.008, -.010)), ((.034, -.044, 1.528), (.150, .004, 1.440), (.0, .004, -.018)))): sinew(a, b, [(0, 0, 0)], .0092 - .0008 * i, 'chest', ('cable' if i % 2 else 'black',), bow=bw, nv=8, n=7, eyes=False, **R); C(b, tuple(V(b) + (V(b) - V(a)).normalized() * .020), .0115 - .0008 * i, 'chest', 'turned', n=10, **R)
# collar bones and shoulder castings
L([(.018, .052, 1.428, .010, .012, 2.6), (.060, .054, 1.436, .010, .011, 2.4), (.110, .040, 1.434, .010, .011, 2.4), (.150, .018, 1.426, .014, .016, 2.6)], 'clavR', 'cast', nu=12, nv=9, up=(0, 0, 1), **R); K.ball((.022, .053, 1.429), .0145, 'clavR', 'turned', n=12, **R)
L([(.108, -.006, 1.412, .030, .030, 2.6), (.140, 0, 1.408, .036, .035, 2.6), (.168, .003, 1.404, .036, .037, 2.6)], 'clavR', 'cast', nu=16, nv=5, up=(0, 0, 1), **R); K.joint2(J['uarmR'], (0, 1, 0), .044, .046, 'clavR', n=24, **R)
# breastplate: one sheet, cut down the middle and welded shut again, sagging a little as a chest does
BP = [(0, -.020, 1.176, .092, .078, 2.4), (0, -.022, 1.212, .112, .092, 2.5), (0, -.025, 1.262, .131, .113, 2.6), (0, -.028, 1.302, .139, .1225, 2.6), (0, -.029, 1.345, .143, .1195, 2.6), (0, -.025, 1.388, .137, .1080, 2.6), (0, -.018, 1.418, .118, .0880, 2.5)]
K.hold.append(X(BP, [(-9, 9), (-24, 24), (-44, 44), (-56, 56), (-60, 60), (-56, 56), (-46, 46)], 'bib', 'brushed', nu=38, nv=24, th=.006, roll=.005))
bead([(-.001 + .0014 * math.sin(i * 2.1), y, z) for i, (y, z) in enumerate([(.0590, 1.185), (.0705, 1.212), (.0885, 1.262), (.0950, 1.302), (.0912, 1.345), (.0835, 1.388), (.0715, 1.412)])], 'bib', r=.0030, nv=44)
for x, z in ((.095, 1.372), (.100, 1.312), (.064, 1.244), (.074, 1.404)):
    y = float(np.interp(z, [b_[2] for b_ in BP], [b_[1] + b_[4] * max(0, 1 - (x / b_[3]) ** 2.6) ** (1 / 2.6) for b_ in BP])); K.screw((x, y - .0005, z), (x * 7, 1, 0), 'bib', r=.0062, small=False, **R)
by = lambda x, z: float(np.interp(z, [b_[2] for b_ in BP], [b_[1] + b_[4] * (1 - (abs(x) / b_[3]) ** 2.6) ** (1 / 2.6) for b_ in BP])); PN = V(-(by(-.044, 1.330) - by(-.056, 1.330)) / .012, 1, -(by(-.050, 1.342) - by(-.050, 1.318)) / .024).normalized(); PC = V(-.050, by(-.050, 1.330), 1.330) + PN * .0022; PF = frame(PN, (0, 0, 1))
B(tuple(PC), (.028, .018, .0022), 'bib', 'sheet', bevel=.001, rot=PF); [K.screw(tuple(PC + PF @ V(x, y, .0016)), tuple(PN), 'bib', r=.0036) for x in (-.022, .022) for y in (-.012, .012)]
Lt([(.058, -.012), (.058, .004), (.048, .008), (.048, -.006)], (0, .045, 1.312), (0, 1, 0), 'chest', 'turned', n=28); Lt([(.046, -.004), (.046, .010), (.030, .016), (.012, .016), (.010, .022), (0, .022)], (0, .045, 1.312), (0, 1, 0), 'chest', 'cu', n=24); [B((.050 * math.cos(a), .056, 1.312 + .050 * math.sin(a)), (.006, .007, .006), 'chest', 'iron', bevel=.0015, small=True) for a in np.arange(6) * math.pi / 3]
# ---------------- neck: a column, a throat of cables, and at the back a socket with its plug
nq = lambda t: V(0, -.030, 1.440).lerp(V(0, .020, 1.580), t)
L([(*nq(t), r, r * 1.05, 2) for t, r in ((0, .034), (.3, .030), (.7, .029), (1, .032))], 'neck', 'black', nu=18, nv=6); [K.ring(tuple(nq(t)), tuple(nq(1) - nq(0)), .0315, .0046, 'neck', 'turned', n=22, m=6) for t in (.18, .34, .50, .66, .82)]
for a, b, m, r in (((.020, .036, 1.440), (.041, .030, 1.590), 'cable', .0080), ((.030, .026, 1.440), (.040, .012, 1.590), 'black', .0070), ((.040, .004, 1.446), (.034, -.006, 1.590), 'cable', .0066), ((.012, .032, 1.444), (.022, .066, 1.578), 'braid', .0046)): sinew(a, b, [(0, 0, 0)], r, 'neck', (m,), bow=(.004, .002, 0), nv=8, n=8, eyes=False, **R)
Lt([(.034, -.006), (.036, 0), (.036, .010), (.033, .014)], tuple(nq(.0)), tuple(nq(1) - nq(0)), 'chest', 'cast', n=24)
sk, sd = V(0, -.050, 1.532), V(0, -.90, .30).normalized(); sp = lambda t: tuple(sk + sd * t)
B(tuple(sk + sd * -.004), (.029, .023, .012), 'neck', 'cast', bevel=.005, rot=frame(sd, (0, 0, 1))); K.hold.append(Lt([(.0255, .002), (.0275, .005), (.0275, .016), (.0245, .019), (.0205, .019), (.0205, .008)], sp(0), tuple(sd), 'neck', 'brass', n=26)); [K.screw(tuple(sk + sd * .008 + frame(sd, (0, 0, 1)) @ V(x, y, 0)), tuple(sd), 'neck', r=.0042) for x in (-.023, .023) for y in (-.017, .017)]
K.hold.append(Lt([(.0190, .010), (.0190, .022), (.0230, .024), (.0230, .044), (.0205, .047), (.0165, .049), (.0165, .053), (.0185, .055), (.0175, .058), (.0160, .060), (.0178, .063), (.0165, .066), (.0150, .068), (.0168, .071), (.0155, .074), (.0130, .078)], sp(0), tuple(sd), 'neck', 'rubber2', n=22)); [B(tuple(sk + sd * .034 + frame(sd, (0, 0, 1)) @ (Matrix.Rotation(i * math.pi / 4, 3, 'Z') @ V(.0228, 0, 0))), (.0014, .0024, .008), 'neck', 'rubber2', bevel=.0006, rot=frame(sd, (0, 0, 1)) @ Matrix.Rotation(i * math.pi / 4, 3, 'Z'), small=True) for i in range(8)]
K.hold.append(T_([sp(.070), sp(.110), tuple(sk + sd * .150 + V(0, 0, .010)), tuple(sk + sd * .185 + V(0, 0, .034))], .0125, 'neck', 'cable', n=15, nv=9))
# ---------------- head: a skull's size, a plain plate, two lamps
HD = [(0, .030, 1.566, .034, .044, 2.1), (0, .030, 1.580, .049, .064, 2.2), (0, .030, 1.606, .0600, .0800, 2.25), (0, .026, 1.645, .0670, .0905, 2.25), (0, .020, 1.690, .0710, .0960, 2.2), (0, .014, 1.732, .0700, .0935, 2.1), (0, .008, 1.768, .0585, .0790, 2.05), (0, .004, 1.788, .0390, .0530, 2), (0, .002, 1.7965, .018, .025, 2), (0, .002, 1.7985, .0005, .0007, 2)]
F_ = cat(np.array(HD), 181); hd = lambda z: [float(np.interp(z, F_[:, 2], F_[:, c])) for c in range(6)]
def skin(z, a, e=0): x, y, _, rx, ry, p = hd(z); c, q = math.sin(math.radians(a)), math.cos(math.radians(a)); return (x + math.copysign(abs(c) ** (2 / p), c) * (rx + e), y + math.copysign(abs(q) ** (2 / p), q) * (ry + e), z)
zz = np.array([1.566, 1.572, 1.580, 1.592, 1.606, 1.625, 1.645, 1.667, 1.690, 1.712, 1.732, 1.752, 1.768, 1.780, 1.789, 1.795, 1.7985]); zz = np.interp(np.linspace(0, len(zz) - 1, 22), range(len(zz)), zz); hv = [skin(z, a) for z in zz for a in np.arange(32) * 11.25]
K.hold.append(K.add(hv, [(i * 32 + j_, i * 32 + (j_ + 1) % 32, (i + 1) * 32 + (j_ + 1) % 32, (i + 1) * 32 + j_) for i in range(len(zz) - 1) for j_ in range(32)] + [tuple(range(32))[::-1]], 'head', 'brushed'))
for a in (63, -63): bead([skin(z, a + 1.5 * math.sin(z * 90), -.0004) for z in np.linspace(1.590, 1.772, 14)], 'head', r=.0021, nv=36)
bead([skin(z, 180 + 1.0 * math.sin(z * 120), -.0004) for z in np.linspace(1.640, 1.786, 12)], 'head', r=.0021, nv=30)
# the plate: flat enough to be a plate, curved enough to be a face; a brow bent into its upper edge
FP = [(0, .030, 1.572, .0500, .0720, 2.7), (0, .030, 1.590, .0585, .0850, 2.9), (0, .029, 1.622, .0660, .0945, 3.0), (0, .027, 1.655, .0700, .0985, 3.1), (0, .025, 1.682, .0725, .1015, 3.1), (0, .023, 1.700, .0730, .1055, 3.1), (0, .021, 1.716, .0730, .1040, 2.9), (0, .017, 1.742, .0710, .0980, 2.6), (0, .013, 1.762, .0640, .0880, 2.4)]
K.hold.append(X(FP, [(-34, 34), (-46, 46), (-54, 54), (-58, 58), (-60, 60), (-60, 60), (-58, 58), (-50, 50), (-36, 36)], 'head', 'sheet', nu=32, nv=24, th=.006, roll=.0035))
fy = lambda z, x: (lambda q: q[1] + q[4] * max(0, 1 - (abs(x) / q[3]) ** q[5]) ** (1 / q[5]))([float(np.interp(z, [r_[2] for r_ in FP], [r_[k_] for r_ in FP])) for k_ in range(6)])
for x, z in ((.049, 1.733), (.047, 1.603), (.0635, 1.668)): K.screw((x, fy(z, x) - .0008, z), (x * 11, 1, 0), 'head', r=.0044, small=False, **R)
EZ, EX = 1.6740, .0315
for s_, bone, ch in ((1, 'head', 'glow'), (-1, 'eyeL', 'heat')):
    c = (s_ * EX, fy(EZ, EX) - .003, EZ); ax = (s_ * .10, 1, -.05); K.hold.append(Lt([(.0165, -.004), (.0165, .0030), (.0152, .0052), (.0128, .0052), (.0118, .0036), (.0118, .0006)], c, ax, bone, 'turned', n=22, full=1)); Lt([(.0119, .0008), (.0100, .0024), (0, .0034)], c, ax, bone, ch, n=22)
K.joint2((.0690, .012, 1.664), (1, 0, 0), .0175, .010, 'head', mat='cast', n=20, **R); K.hold.append(T_([(.074, .004, 1.652), (.079, -.010, 1.628), (.068, -.022, 1.600), (.046, -.026, 1.582), (.026, -.022, 1.572)], .0044, 'head', 'cable', n=8, nv=13, **R))
L([(0, .010, 1.556, .034, .046, 2.2), (0, .014, 1.570, .045, .060, 2.2), (0, .020, 1.584, .049, .066, 2.2)], 'head', 'cast', nu=24, nv=5)
L([(*skin(z, a, -.001), r_, .0075, 2.4) for z, a, r_ in ((1.578, 0, .0095), (1.580, 28, .0095), (1.588, 52, .0095), (1.604, 74, .0095), (1.632, 92, .0085))], 'head', 'cast', nu=10, nv=14, up=(0, 0, 1), **R)
for i in range(3): B(skin(1.650 + i * .011, 180, -.0006), (.019 - .002 * i, .002, .0026), 'head', 'iron', bevel=.0008, small=True)
# ---------------- arm: bone, sinew and two rams. The elbow and wrist are hinges one could take apart
q = lambda b, d, t: tuple(V(J[b]) + d * t); on = lambda b, d, t, o: tuple(V(J[b]) + d * t + V(o)); aw = V(.94, -.02, .34); aw = (aw - u * aw.dot(u)).normalized(); af = u.cross(aw) * -1; af = af if af.y > 0 else -af  # outwards, forwards
o2 = lambda t, a, b: tuple(V(J['uarmR']) + u * t + aw * a + af * b)
C(q('uarmR', u, 0), q('uarmR', u, .275), .0185, 'uarmR', 'turned', n=12, **R); Lt([(.030, 0), (.038, .004), (.040, .012), (.038, .028), (.030, .036), (.024, .040)], q('uarmR', u, .028), u, 'uarmR', 'cast', n=22, **R); Lt([(.022, 0), (.030, .006), (.032, .018), (.028, .028)], q('uarmR', u, .222), u, 'uarmR', 'cast', n=20, **R)
sinew(o2(.066, .002, .024), o2(.226, 0, .020), [(-.010, .004, 0), (.002, .008, 0), (.012, .004, 0)], .0082, 'uarmR', ('cable', 'black', 'cable'), bow=tuple(af * .015), spread=1.25, **R)
sinew(o2(.064, .002, -.024), o2(.226, 0, -.018), [(-.009, -.004, 0), (.004, -.006, 0), (.012, 0, 0)], .0078, 'uarmR', ('black', 'cable', 'braid'), bow=tuple(af * -.013), spread=1.2, **R)
K.ram(o2(.060, .026, 0), o2(.240, .020, .002), .0096, 'uarmR', t=.62, **R)
X([(*q('uarmR', u, t), rx, ry, p) for t, rx, ry, p in ((.092, .041, .043, 2.3), (.130, .0455, .0475, 2.3), (.180, .0425, .0445, 2.3), (.212, .0365, .0385, 2.2))], [(60, 118), (46, 134), (50, 130), (62, 116)], 'uarmR', 'brushed', nu=14, nv=10, th=.0045, roll=.004, up=tuple(af), **R)
K.joint2(J['farmR'], (.12, .92, .1), .0330, .034, 'farmR', n=24, **R)
fw = V(.86, -.30, .30); fw = (fw - f * fw.dot(f)).normalized(); ff = f.cross(fw); ff = ff if ff.y > 0 else -ff; o3 = lambda t, a, b, s_=1: tuple((V(J['farmR']) + f * t + fw * a + ff * b) * 1 if s_ > 0 else V(-(J['farmR'][0] + f.x * t + fw.x * a + ff.x * b), J['farmR'][1] + f.y * t + fw.y * a + ff.y * b, J['farmR'][2] + f.z * t + fw.z * a + ff.z * b))
C(o3(.018, .010, 0), o3(.236, .010, 0), .0105, 'farmR', 'turned', n=10, **R); C(o3(.018, -.012, .002), o3(.236, -.010, 0), .0088, 'farmR', 'turned', n=10, **R)
Lt([(.026, 0), (.032, .005), (.033, .018), (.027, .026)], q('farmR', f, .022), f, 'farmR', 'cast', n=20, **R); Lt([(.020, 0), (.0270, .004), (.0275, .018), (.0245, .024), (.0245, .030), (.0265, .032), (.0265, .042), (.021, .045)], q('farmR', f, .198), f, 'farmR', 'cast', n=22, **R)
sinew(o3(.046, .004, .021), o3(.200, 0, .015), [(-.009, .002, 0), (0, .006, 0), (.009, .002, 0)], .0070, 'farmR', ('black', 'cable', 'black'), bow=tuple(ff * .011), n=7, spread=1.1, **R)
sinew(o3(.046, .004, -.021), o3(.200, 0, -.014), [(-.008, 0, 0), (.003, -.005, 0), (.010, .001, 0)], .0066, 'farmR', ('cable', 'braid', 'cable'), bow=tuple(ff * -.010), n=7, spread=1.1, **R)
sinew(o3(.046, .024, 0), o3(.200, .016, 0), [(0, -.006, 0), (.002, .006, 0)], .0064, 'farmR', ('cable', 'black'), bow=tuple(fw * .008), n=7, **R)
FS = [(*q('farmR', f, t), rx, ry, p) for t, rx, ry, p in ((.040, .0400, .0410, 2.3), (.075, .0455, .0450, 2.35), (.120, .0440, .0430, 2.35), (.165, .0385, .0370, 2.3), (.192, .0345, .0330, 2.3))]
for side, bone in ((1, 'armR'), (-1, 'farmL')):  # the sleeve: whole on the right, where it can be lost; shorter on the left
    S_ = [(side * a, b, c, d, e, p) for a, b, c, d, e, p in FS]; g = lambda lo, hi: (lo, hi) if side > 0 else (-hi, -lo); X(S_ if side > 0 else S_[:4], [g(-128, 118), g(-140, 134), g(-140, 136), g(-134, 130), g(-120, 112)][:5 if side > 0 else 4], bone, 'brushed', nu=30 if side > 0 else 26, nv=14, th=.005, roll=.004, up=(side * .6, -.5, .5))
    up_ = V(side * .6, -.5, .5)
    for t in (.062, .150): F0 = frame((side * f.x, f.y, f.z), up_); e_ = .0455 if t < .1 else .0400; a = math.radians(118 * side); c0 = V(side * (J['farmR'][0] + f.x * t), J['farmR'][1] + f.y * t, J['farmR'][2] + f.z * t); d0 = F0.col[0] * math.sin(a) + F0.col[1] * math.cos(a); K.screw(tuple(c0 + d0 * e_), tuple(d0), bone, r=.0044)
# caps over the shoulders: bent sheet, one seam
PD = [(.205, .003, 1.316, .0420, .0480, 2.2), (.205, .003, 1.350, .0500, .0560, 2.2), (.200, .003, 1.392, .0545, .0610, 2.2), (.189, .003, 1.426, .0500, .0570, 2.1), (.175, .003, 1.449, .0360, .0420, 2), (.165, .003, 1.458, .012, .015, 2)]
K.hold.append(X(PD, [(20, 158), (4, 174), (-10, 188), (-20, 198), (-28, 208), (-28, 208)], 'padR', 'brushed', nu=28, nv=18, th=.006, roll=.005, **R))
nut((.2535, .003, 1.396), (1, 0, .10), 'padR', r=.0085, small=False, **R); [K.screw((.205 + .040, .003 + y, 1.350), (1, y * 12, 0), 'padR', r=.0046, **R) for y in (-.030, .030)]
# hand: a palm, four fingers with three joints each, a thumb, a cord on the back for every finger. Closed round whatever it holds
hf = V(f); hu = V(0, 1, 0); hu = (hu - hf * hu.dot(hf)).normalized(); hn = hu.cross(hf); W = V(J['handR']); H = lambda a, b, c: tuple(W + hf * a + hu * b + hn * c); HR = Matrix((hf, hu, hn)).transposed()
K.joint2(H(-.004, 0, 0), tuple(hu), .0175, .021, 'handR', n=18, **R)
K.prism([(.012, -.018), (.030, -.031), (.080, -.036), (.084, -.030), (.084, .032), (.078, .037), (.040, .032), (.012, .019)], -.006, .009, 'handR', 'cast', plane='xy', bevel=.0035, seg=2, xf=Matrix.Translation(W) @ Matrix((hf, hu, -hn)).transposed().to_4x4(), **R)
K.prism([(.022, -.018), (.036, -.026), (.070, -.028), (.070, .026), (.040, .024), (.022, .014)], .008, .0125, 'handR', 'brushed', plane='xy', bevel=.0010, xf=Matrix.Translation(W) @ Matrix((hf, hu, -hn)).transposed().to_4x4(), small=True, **R); [K.screw(H(a, b, -.0123), tuple(hn * -1), 'handR', r=.0030, **R) for a, b in ((.034, -.019), (.034, .017), (.063, -.022), (.063, .020))]
for i, (uy, k_) in enumerate(((-.0290, .88), (-.0095, 1.), (.0100, 1.04), (.0290, .96))):
    A_ = (-84, -30, 32, 88); rr = .0345 * k_; ctr = (.0825, .0320); pts = [(ctr[0] + rr * math.cos(math.radians(a)), ctr[1] + rr * math.sin(math.radians(a))) for a in A_]
    for s_, (p, n_) in enumerate(zip(pts, pts[1:])):
        a_, b_ = V(H(p[0], uy, p[1])), V(H(n_[0], uy * (1 - .03 * s_), n_[1])); r0 = .0082 - .0008 * s_; ln = (b_ - a_).length; Lt([(r0 * .55, .0), (r0 * .96, .008), (r0 * .90, ln * .62), (r0 * .5, ln)], tuple(a_), tuple(b_ - a_), 'handR', 'brushed' if s_ == 0 else 'turned', n=8, small=s_ == 2, **R)
        Lt([(.0064, -.0076), (.0078, -.0050), (.0078, .0050), (.0064, .0076)], tuple(a_), tuple(hu), 'handR', 'iron', n=8, small=s_ > 0, **R)
    e = V(H(pts[3][0], uy * .91, pts[3][1])); K.ball(tuple(e), .0074, 'handR', 'rubber2', n=8, small=True, **R)
    T_([H(.018, uy * .45, -.0135), H(.050, uy * .9, -.0150), H(.078, uy, -.0140), H(pts[1][0] + .004, uy, pts[1][1] - .009)], .0019, 'handR', 'cable', n=5, nv=7, small=True, **R)
K.ball(H(.030, .034, .004), .0135, 'handR', 'cast', n=12, **R); tp = [H(.030, .036, .006), H(.052, .047, .028), H(.078, .043, .046), H(.094, .034, .054)]
for s_, (a, b) in enumerate(zip(tp, tp[1:])): ln = (V(b) - V(a)).length; r0 = .0100 - .0010 * s_; Lt([(r0 * .6, 0), (r0 * .96, .006), (r0 * .88, ln * .62), (r0 * .62, ln)], a, tuple(V(b) - V(a)), 'handR', ('cast', 'brushed', 'turned')[s_], n=10, small=s_ == 2, **R); K.ball(b, r0 * .86, 'handR', 'iron' if s_ < 2 else 'rubber2', n=8, small=s_ == 2, **R)
# a paper tag on a string, left wrist
wl = V(-J['farmR'][0] - f.x * .236, J['farmR'][1] + f.y * .236, J['farmR'][2] + f.z * .236); fl = V(-f.x, f.y, f.z); K.ring(tuple(wl), tuple(fl + V(.10, .1, .05)), .0285, .0014, 'farmL', 'string', n=26, m=5); tk = wl + V(-.0290, -.004, -.006); T_([tuple(tk), tuple(tk + V(-.012, -.004, -.012)), tuple(tk + V(-.022, -.008, -.030)), tuple(tk + V(-.0275, -.010, -.050))], .0012, 'farmL', 'string', n=5, nv=8); K.ball(tuple(tk), .0030, 'farmL', 'string', n=6, small=True)
TG = tk + V(-.0285, -.010, -.086); tr = Matrix.Rotation(-.06, 3, 'X') @ Matrix.Rotation(.10, 3, 'Y')
g_ = []; ny, nz = 7, 9
for e in (-.0005, .0005):
    for i in range(nz):
        for j_ in range(ny): z_ = -.043 + .086 * i / (nz - 1); w_ = .024 * (1 if z_ < .030 else 1 - (z_ - .030) / .013 * .45); y_ = -w_ + 2 * w_ * j_ / (ny - 1); g_.append(TG + tr @ V(e + .0035 * math.sin(z_ * 45) + .010 * (y_ / .024) ** 2 * .25 - .004 * max(0, -z_ - .02) / .02, y_, z_))
n_ = ny * nz; fc = [(i * ny + j_, i * ny + j_ + 1, (i + 1) * ny + j_ + 1, (i + 1) * ny + j_) for i in range(nz - 1) for j_ in range(ny - 1)]; K.add(g_, [tuple(a) for a in fc] + [tuple(n_ + b for b in a[::-1]) for a in fc] + [(j_, n_ + j_, n_ + j_ + 1, j_ + 1) for j_ in range(ny - 1)] + [((nz - 1) * ny + j_ + 1, n_ + (nz - 1) * ny + j_ + 1, n_ + (nz - 1) * ny + j_, (nz - 1) * ny + j_) for j_ in range(ny - 1)] + [((i + 1) * ny, n_ + (i + 1) * ny, n_ + i * ny, i * ny) for i in range(nz - 1)] + [(i * ny + ny - 1, n_ + i * ny + ny - 1, n_ + (i + 1) * ny + ny - 1, (i + 1) * ny + ny - 1) for i in range(nz - 1)], 'farmL', 'paper', sharp=60, tex=3)
K.ring(tuple(TG + V(-.0002, 0, .036)), (1, 0, -.1), .0042, .0011, 'farmL', 'brass', n=12, m=5, small=True)
# ---------------- thigh
T, N_, A = V(J['thighR']), V(J['shinR']), V(J['footR']); td = (N_ - T).normalized(); K.joint2(tuple(T), (1, 0, 0), .050, .044, 'thighR', n=26, **R); C(tuple(T.lerp(N_, .05)), tuple(T.lerp(N_, .97)), .0245, 'thighR', 'turned', n=14, **R)
th = lambda t, x, y: tuple(T.lerp(N_, t) + V(x, y, 0))
L([(*th(.10, 0, 0), .040, .044, 2.6), (*th(.17, .002, 0), .044, .048, 2.6), (*th(.23, .002, 0), .036, .040, 2.4), (*th(.27, 0, 0), .028, .030, 2.2)], 'thighR', 'cast', nu=20, nv=7, **R); L([(*th(.80, 0, 0), .028, .030, 2.2), (*th(.86, 0, 0), .036, .040, 2.4), (*th(.93, 0, -.002), .038, .042, 2.6)], 'thighR', 'cast', nu=20, nv=5, **R)
sinew(th(.17, -.016, -.038), th(.90, -.010, -.034), [(-.012, 0, 0), (0, -.006, 0), (.012, -.002, 0)], .0100, 'thighR', ('cable', 'black', 'cable'), bow=(0, -.020, 0), nv=8, n=6, spread=1.35, **R)
sinew(th(.17, .026, -.030), th(.90, .022, -.030), [(-.006, -.004, 0), (.007, .002, 0)], .0092, 'thighR', ('black', 'braid'), bow=(.006, -.016, 0), nv=8, n=6, spread=1.3, **R)
sinew(th(.16, -.038, .012), th(.88, -.032, .006), [(0, -.010, 0), (-.004, .004, 0), (0, .016, 0)], .0092, 'thighR', ('black', 'cable', 'black'), bow=(-.010, .004, 0), nv=8, n=6, spread=1.3, **R)
K.ram(th(.14, .046, .004), th(.92, .040, .002), .0130, 'thighR', t=.58, **R)
TH = [(.104, .010, .552, .043, .050, 2.3), (.103, .010, .585, .0485, .0590, 2.35), (.101, .008, .66, .0560, .0690, 2.4), (.098, .005, .75, .0620, .0755, 2.4), (.096, .003, .82, .0610, .0740, 2.4), (.096, .001, .868, .0540, .0640, 2.3)]
X(TH, [(-34, 34), (-52, 50), (-62, 58), (-66, 62), (-60, 62), (-34, 56)], 'cuisR', 'brushed', nu=28, nv=20, th=.006, roll=.005, **R)
for x, z in ((.034, .840), (-.030, .800), (.034, .610), (-.034, .610)):
    r_ = [float(np.interp(z, [b_[2] for b_ in TH], [b_[k_] for b_ in TH])) for k_ in range(5)]; K.screw((r_[0] + x, r_[1] + r_[4] * (1 - (abs(x) / r_[3]) ** 2.4) ** (1 / 2.4) - .0005, z), (x * 11, 1, 0), 'cuisR', r=.0058, small=False, **R)
bead([(.101 + .001 * math.sin(i * 2), y + .0002, z) for i, (y, z) in enumerate([(.0600, .553), (.0690, .585), (.0770, .660), (.0805, .750), (.0770, .820), (.0650, .866)])], 'cuisR', r=.0024, nv=34, **R)
# ---------------- knee and right shin
def knee(s_, bone, w):
    k_ = V(s_ * N_.x, N_.y, N_.z); K.joint2(tuple(k_), (1, 0, 0), .0415, w, bone, n=28)
    Lt([(.0, .020), (.016, .019), (.028, .014), (.034, .006), (.034, 0), (.030, -.002)][::-1], tuple(k_ + V(0, .040, .004)), (0, 1, .10), bone, 'cast', n=24); nut(tuple(k_ + V(0, .058, .006)), (0, 1, .10), bone, r=.0085, small=False)
    for x in (-1, 1): B(tuple(k_ + V(x * .026, .030, -.006)), (.005, .020, .010), bone, 'iron', bevel=.002, small=True)
knee(1, 'shinR', .046); knee(-1, 'shinL', .050)
sh = lambda t, x, y, s_=1: (lambda p: (s_ * (p.x + x), p.y + y, p.z))(N_.lerp(A, t))
C(sh(.05, 0, .006), sh(.98, 0, .004), .0190, 'shinR', 'turned', n=14); L([(*sh(.08, 0, 0), .036, .040, 2.6), (*sh(.15, 0, 0), .040, .044, 2.6), (*sh(.21, 0, .002), .030, .034, 2.4), (*sh(.25, 0, .004), .023, .025, 2.2)], 'shinR', 'cast', nu=20, nv=7); L([(*sh(.80, 0, .003), .021, .023, 2.2), (*sh(.86, 0, .002), .028, .031, 2.4), (*sh(.94, 0, .002), .030, .032, 2.5)], 'shinR', 'cast', nu=18, nv=5)
sinew(sh(.14, 0, -.036), sh(.90, .002, -.036), [(-.018, .004, 0), (-.006, -.004, 0), (.006, -.004, 0), (.018, .004, 0)], .0092, 'shinR', ('cable', 'black', 'cable', 'black'), bow=(0, -.016, 0), nv=8, n=6, spread=1.3)
T_([sh(.16, .030, -.020), sh(.34, .044, -.026), sh(.58, .036, -.018), sh(.86, .026, -.008)], .0085, 'shinR', 'black', n=8, nv=10); T_([sh(.16, -.030, -.020), sh(.34, -.042, -.026), sh(.58, -.034, -.018), sh(.86, -.024, -.008)], .0085, 'shinR', 'cable', n=8, nv=10); K.ram(sh(.20, 0, -.042), sh(.97, 0, -.040), .0100, 'shinR', t=.55)
SN = [(.1110, -.006, .160, .0315, .0400, 2.3), (.1105, -.006, .205, .0360, .0465, 2.3), (.1090, -.006, .290, .0450, .0560, 2.35), (.1070, -.002, .370, .0500, .0600, 2.4), (.1055, .006, .432, .0465, .0540, 2.4), (.1045, .010, .458, .0400, .0460, 2.3)]
X(SN, [(-38, 38), (-52, 52), (-62, 64), (-66, 68), (-60, 62), (-40, 42)], 'shinR', 'brushed', nu=28, nv=20, th=.0055, roll=.0045); bead([(.1095 + .0009 * math.sin(i * 2), y, z) for i, (y, z) in enumerate([(.0343, .163), (.0408, .205), (.0503, .290), (.0583, .370), (.0603, .432), (.0562, .456)])], 'shinR', r=.0022, nv=30); [K.screw((.108 + x, y, z), (x * 14, 1, 0), 'shinR', r=.0052, small=False) for x, y, z in ((.030, .0440, .410), (-.030, .0440, .410), (.024, .0300, .200), (-.022, .0300, .200))]
# ---------------- left shin: another leg's worth of metal, square, bolted, with its own supply
l = lambda t, x, y: (lambda p: (-(p.x + x), p.y + y, p.z))(N_.lerp(A, t))
C(l(.05, 0, 0), l(.98, 0, 0), .0260, 'shinL', 'turned', n=14)
LS = [(-.1115, -.004, .150, .0455, .0500, 3.4), (-.1110, -.006, .172, .0500, .0560, 3.6), (-.1095, -.010, .270, .0560, .0660, 3.6), (-.1075, -.010, .360, .0600, .0710, 3.6), (-.1060, -.004, .430, .0560, .0640, 3.4), (-.1050, .002, .462, .0460, .0520, 3.0)]
L(LS, 'shinL', 'cast', nu=32, nv=16)
X(grow(LS[1:5], .0045), [(-34, 34), (-42, 42), (-42, 42), (-30, 30)], 'shinL', 'brushed', nu=22, nv=14, th=.007, roll=.004); [K.screw((x, y, z), (0, 1, 0), 'shinL', r=.0066, small=False) for x, y, z in ((-.082, .0632, .345), (-.133, .0632, .345), (-.087, .0545, .215), (-.134, .0545, .215))]
for z in (.196, .398): r_ = [float(np.interp(z, [b_[2] for b_ in LS], [b_[k_] for b_ in LS])) for k_ in range(5)]; L([(r_[0], r_[1], z - .010, r_[3] + .0035, r_[4] + .0065, 3.6), (r_[0], r_[1], z - .008, r_[3] + .0070, r_[4] + .0100, 3.6), (r_[0], r_[1], z + .008, r_[3] + .0070, r_[4] + .0100, 3.6), (r_[0], r_[1], z + .010, r_[3] + .0035, r_[4] + .0065, 3.6)], 'shinL', 'iron', nu=32, nv=4, sharp=30); B((r_[0] - r_[3] - .010, r_[1], z), (.009, .014, .0115), 'shinL', 'iron', bevel=.002); nut((r_[0] - r_[3] - .010, r_[1] + .013, z), (0, 1, 0), 'shinL', r=.0062, small=False)
for y in (-.030, .010): K.ram((-.182, y, .384), (-.170, y * .8 - .002, .118), .0105, 'shinL', t=.52)
B((-.176, -.010, .388), (.012, .034, .012), 'shinL', 'iron', bevel=.003)
# supply at the ankle, back and outside: a finned box, two posts, a red lead and a black one
bx = V(-.1135, -.092, .218); B(tuple(bx), (.040, .032, .058), 'shinL', 'iron', bevel=.005, seg=2); B(tuple(bx + V(0, -.0315, -.004)), (.031, .0025, .040), 'shinL', 'brushed', bevel=.0015); [B(tuple(bx + V(0, -.002, -.050 + i * .0105)), (.0435, .0275, .0022), 'shinL', 'iron', bevel=.0008, small=i % 2 > 0) for i in range(9)]
X([(-.1135, -.066, .262, .0445, .068, 4.5), (-.1135, -.066, .282, .0445, .068, 4.5)], (118, 242), 'shinL', 'sheet', nu=24, nv=3, th=.004, roll=.002); [K.screw(tuple(bx + V(x, -.0335, z)), (0, -1, 0), 'shinL', r=.0040) for x in (-.026, .026) for z in (-.036, .028)]
for x, m in ((-.019, 'red'), (.019, 'black')): Lt([(.0085, 0), (.0085, .005), (.0055, .006), (.0055, .013), (.0072, .013), (.0072, .018), (0, .0185)], tuple(bx + V(x, .004, .058)), (0, 0, 1), 'shinL', 'brass', n=12); T_([tuple(bx + V(x, .004, .070)), tuple(bx + V(x * 1.4, -.010, .088)), tuple(bx + V(x * 2.0, .008, .116)), tuple(bx + V(x * 2.1, .044, .142)), tuple(bx + V(x * 1.5, .070, .158))], .0050, 'shinL', m, n=8, nv=16)
Lt([(.0075, 0), (.0075, .003), (.0060, .004), (0, .0045)], tuple(bx + V(.016, -.0335, .016)), (0, -1, 0), 'shinL', 'glass', n=12, small=True)
# ---------------- feet: sole, instep, cuff, five toes with a joint in each
def foot(s_, bone, g, h):
    X_ = lambda x, y, z: (s_ * (.114 + x * g), y * (1 if g == 1 else 1.06), z); ax = V(s_ * A.x, A.y, A.z); K.joint2(tuple(ax), (1, 0, 0), .029 * (1.18 if g > 1 else 1), .038 * g, bone, n=24)
    L([(*X_(0, -.092, .010), .012 * g, .007, 3), (*X_(0, -.088, .010), .028 * g, .0098, 4), (*X_(0, -.060, .010), .0365 * g, .0100, 4), (*X_(0, -.010, .010), .0370 * g, .0100, 4), (*X_(.002, .050, .010), .0430 * g, .0100, 4), (*X_(.002, .096, .010), .0470 * g, .0100, 4), (*X_(.002, .104, .010), .0450 * g, .0090, 4)], bone, 'rubber2', up=(0, 0, 1), nu=20, nv=14)
    L([(*X_(0, -.088, .032), .018 * g, .012, 2.4), (*X_(0, -.080, .036), .029 * g, .018 * h, 2.8), (*X_(0, -.052, .040), .0345 * g, .023 * h, 3), (*X_(0, -.010, .044), .0345 * g, .027 * h, 3), (*X_(.001, .040, .038), .0395 * g, .021 * h, 3), (*X_(.002, .080, .030), .0440 * g, .0135, 3), (*X_(.002, .098, .026), .0440 * g, .0095, 3)], bone, 'cast', up=(0, 0, 1), nu=24, nv=18)
    X([(*X_(0, y, z), rx * g, rz * h, 3) for y, z, rx, rz in ((-.002, .0445, .0350, .0300), (.030, .0400, .0385, .0265), (.070, .0325, .0435, .0190), (.090, .0285, .0450, .0145))], [(-44, 44), (-56, 56), (-60, 60), (-56, 56)], bone, 'brushed', up=(0, 0, 1), nu=22, nv=12, th=.004, roll=.003)
    zt = lambda y: float(np.interp(y, (-.002, .030, .070, .090), (.0445 + .030 * h, .040 + .0265 * h, .0325 + .019 * h, .0285 + .0145 * h))); [K.screw(X_(x, y, zt(y) - .0014), (x * s_ * 4, .25, 1), bone, r=.0044) for x, y in ((-.020, .016), (.020, .016), (-.026, .074), (.028, .074))]
    B(X_(0, .046, zt(.046) - .0002), (.014 * g, .014, .0012), bone, 'sheet', bevel=.0006, rot=Matrix.Rotation(-.20, 3, 'X'), small=True)
    Lt([(.026, -.012), (.037, -.010), (.039, -.004), (.039, .010), (.037, .013), (.030, .014)], tuple(ax + V(0, 0, -.022)), (0, 0, 1), bone, 'iron', n=26, **({'xf': None})); [nut(tuple(ax + V(s_ * .0385 * math.cos(a), .0385 * math.sin(a), -.019)), (s_ * math.cos(a), math.sin(a), 0), bone, r=.0050) for a in (.3, 1.2, 1.94, 2.84)]
    for x in (-.022, .022): K.ram(X_(x, -.066, .062 * h), tuple(ax + V(s_ * x * g, -.036, .030)), .0062, bone, t=.55)
    for i, (x, r, ln) in enumerate(((-.034, .0122, .062), (-.0125, .0094, .060), (.0060, .0090, .055), (.0230, .0086, .048), (.0385, .0082, .040))):
        a = V(X_(x, .098 - .006 * (i == 4), .0185)); r *= g ** .8; m_ = a + V(s_ * .001 * (i - 1), ln * .46, .004); b_ = a + V(s_ * .0015 * (i - 1), ln, -.0045); Lt([(r * .75, -r * .92), (r * .95, -r * .70), (r * .95, r * .70), (r * .75, r * .92)], tuple(a), (1, 0, 0), bone, 'iron', n=9, small=i > 2)
        for p0, p1, k0, m in ((a, m_, 1, 'brushed'), (m_, b_, .94, 'turned')): lg = (p1 - p0).length; Lt([(r * .55 * k0, 0), (r * k0, .007), (r * .94 * k0, lg - .006), (r * .6 * k0, lg)], tuple(p0), tuple(p1 - p0), bone, m, n=9)
        Lt([(r * .8, -r * .8), (r * .8, r * .8)], tuple(m_), (1, 0, 0), bone, 'iron', n=8, small=True); K.ball(tuple(b_), r * .92, bone, 'rubber2', n=8)
foot(1, 'footR', 1, 1); foot(-1, 'footL', 1.20, 1.22)
B((-.114, -.030, .012), (.052, .074, .012), 'footL', 'iron', bevel=.004); [B((-.114 - x, -.030, .034), (.007, .060, .012), 'footL', 'iron', bevel=.003) for x in (-.046, .046)]; [nut((-.114 - x * 1.14, y, .034), (-x, 0, 0), 'footL', r=.0060) for x in (-.046, .046) for y in (-.070, .010)]
# ---------------- a carbine with nothing on it
gx = lambda pts, w, m, bone='gun', **k: K.prism([(G[1] + a, G[2] + b) for a, b in pts], -w, w, bone, m, **k)
gx([(-.045, -.020), (.165, -.020), (.180, .000), (.180, .058), (-.060, .058), (-.060, .000)], .0175, 'cast', bevel=.004); gx([(-.056, .058), (.300, .058), (.300, .070), (-.056, .070)], .0105, 'iron', bevel=.002); [B((0, G[1] - .040 + i * .030, G[2] + .073), (.0105, .006, .003), 'gun', 'iron', bevel=.001, small=True) for i in range(11)]
gx([(-.030, -.016), (.012, -.018), (-.006, -.118), (-.020, -.126), (-.052, -.116)], .0140, 'rubber2', bevel=.006); K.ring((0, G[1] + .038, G[2] - .030), (1, 0, 0), .022, .0028, 'gun', 'iron', n=16, m=5, a0=90, a1=270, small=True); gx([(.030, -.022), (.036, -.022), (.034, -.044), (.028, -.040)], .0030, 'turned', bevel=.001, small=True)
for z in (.012, .040): C((0, G[1] - .056, G[2] + z), (0, G[1] - .300, G[2] + z - .010), .0062, 'gun', 'turned', n=8)
gx([(-.322, -.058), (-.304, -.062), (-.294, .046), (-.312, .050)], .0150, 'sheet', bevel=.003); C((0, G[1] + .176, G[2] + .030), (0, G[1] + .420, G[2] + .030), .0098, 'gun', 'turned', n=12); L([(0, G[1] + .180, G[2] + .026, .0215, .0225, 3), (0, G[1] + .335, G[2] + .027, .0195, .0205, 3)], 'gun', 'sheet', nu=16, nv=4, up=(0, 0, 1)); Lt([(.013, 0), (.0150, .004), (.0150, .050), (.0125, .056), (.007, .056), (.007, .044)], (0, G[1] + .416, G[2] + .030), (0, 1, 0), 'gun', 'iron', n=14); B((.0180, G[1] + .070, G[2] + .034), (.0018, .040, .012), 'gun', 'brushed', bevel=.001); bead([(.0178, G[1] + .140, G[2] + z) for z in np.linspace(-.014, .052, 6)], 'gun', r=.0022, nv=10)
gx([(.084, -.150), (.142, -.160), (.152, -.018), (.092, -.018)], .0115, 'sheet', bone='mag', bevel=.004); gx([(.080, -.160), (.146, -.171), (.145, -.152), (.082, -.143)], .0135, 'iron', bone='mag', bevel=.003, small=True)
# ---------------- where it was hot, what is written on it, what was cut
HT = [((-.105, .060, 1.365), .070, 'bib'), ((.062, .085, 1.240), .036, 'bib'), ((-.111, .058, .205), .062, None), ((-.150, .030, .300), .050, None), ((.112, .042, .240), .046, None), ((.075, -.122, 1.350), .050, None), ((.205, .02, 1.20), .040, None), ((-.046, .122, 1.722), .030, None), ((.045, .078, .990), .034, None)]
HT += [(tuple(p), r_ * (.62 + .38 * math.sin(i * 2.7 + p[2] * 60)), b) for pts, r_, b in (([(0, y, z) for y, z in ((.066, 1.200), (.080, 1.236), (.090, 1.270), (.094, 1.302), (.0925, 1.335), (.086, 1.375), (.076, 1.402))], .024, 'bib'), ([(.101, y, z) for y, z in ((.066, .575), (.074, .625), (.079, .690), (.080, .750), (.077, .810), (.070, .850))], .021, 'cuisR'), ([(.1095, y, z) for y, z in ((.038, .185), (.045, .235), (.051, .290), (.056, .345), (.059, .400), (.058, .440))], .020, None), ([skin(z, 63) for z in (1.615, 1.655, 1.695, 1.735)], .018, None), ([skin(z, 180) for z in (1.700, 1.735, 1.765)], .020, None), ([(.234, .004, 1.4285), (.215, .044, 1.4285), (.215, -.038, 1.4285)], .022, 'padR')) for i, p in enumerate(pts)]; HT += [(tuple(V(J['farmR']) + f * .16 + fw * .03), .055, 'armR'), ((-.36, .06, .96), .050, None)]
K.decal(text([('MERCER.', 150, 60, 70), ('For comment.', 96, 62, 300)], 900, 520, bold=False), tuple(TG + V(0, 0, -.006)), .0375, .0217, 'x', (.05, .055, .12), side=-1)
K.decal(text([('L. LOWER  REV 14', 96, 40, 40), ('24 V   KEEP DRY', 84, 40, 190)], 960, 320), tuple(bx + V(0, -.034, -.012)), .052, .0173, 'y', (.03, .03, .032), side=-1)
K.groove((0, 0, 1.6605), (0, 0, 1), (0, -.09, 1.66), .070, .0008); K.used = .85
# the stoop: the whole cage tips forward over the waist, the arms hang from where it went, the head goes further still
CB = V(J['chest']); RS = Matrix.Translation(CB) @ Matrix.Rotation(math.radians(-8), 4, 'X') @ Matrix.Translation(-CB); g1 = lambda p: V(p) + V(0, .013, -.020); dA = RS @ V(J['uarmR']) - V(J['uarmR']); dA.x = 0; dN = RS @ V(J['neck']) - V(J['neck'])
GR = lambda b: 'arm' if b[:-1] in ('uarm', 'farm', 'hand', 'arm') else 'cage' if b in ('chest', 'bib') or b[:-1] in ('clav', 'pad') else 'neck' if b == 'neck' else 'head' if b in ('head', 'eyeL') else None
def go(p, g, z=None):
    p = V(p)
    if g == 'cage': return RS @ p
    if g == 'arm': return p + dA
    if g == 'neck': w_ = min(max((p.z - 1.462) / .10, 0), 1); return p + dN + V(0, .013, -.020) * w_
    if g == 'head': return p + dN + V(0, .013, -.020)
    return p
for p in K.parts:
    g = GR(p['bone'])
    if g:
        for v_ in p['o'].data.vertices: v_.co = go(v_.co, g)
for b in list(K.bones): K.bones[b] = (K.bones[b][0], go(K.bones[b][1], GR(b)))
K.decals = [(i_, go(c, 'arm') if ax == 'x' else c, *o) for i_, c, w_, h_, ax, *q_ in K.decals for o in ((w_, h_, ax, *q_),)]; K.grooves = [(go(p, 'head'), n, go(c, 'head'), r_, w_) for p, n, c, r_, w_ in K.grooves]
for c, r, b in HT: K.heat(go(c, GR(b) if b else 'head' if c[2] > 1.5 else 'arm' if abs(c[0]) > .2 else 'cage' if c[2] > 1.2 else None), r, b)
if __name__ == '__main__':
    if 'preview' in sys.argv:
        shots = dict(head=('mercer_head', (0, 35, 90, 180), dict(c=(0, .06, 1.57), ortho=.46, res=(620, 620))), hand=('mercer_hand', (0, 60, 120, 200), dict(c=(.41, .12, .90), ortho=.34, res=(620, 620))), foot=('mercer_foot', (0, 40, -60, 180), dict(c=(0, 0, .19), ortho=.52, res=(620, 620)))); w = [s for s in shots if s in sys.argv]
        for s in w: preview(K, shots[s][0], shots[s][1], **shots[s][2]); 
        if not w: [D.objects.remove(p['o']) for p in K.parts if p['bone'] in ('gun', 'mag')]; K.parts = [p for p in K.parts if p['bone'] not in ('gun', 'mag')]; preview(K, 'mercer_clay', (0, 40, 90, 180), c=(0, 0, .90), ortho=1.95)
        sys.exit()
    m = lambda s: [round(x, 5) for v in ((hf, hu, hn) if s == 'R' else [V(-q.x, q.y, q.z) for q in (hf, hu, hn)]) for x in v]
    build(K, 2048, 34000, 6000, dust=0, extras=dict(hand_R=m('R'), hand_L=m('L')))
