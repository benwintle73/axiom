"""A laboratory machine that has been in daily use for years: cream enamel, rubber gloves for hands, labels in five people's handwriting.
python enemy_bench.py [preview]"""
from enemy_frame9 import *
K = machine('bench', hide=('arm', 'shin', 'skull', 'hoops')); L, C, B, X, T_, Lt = K.loft, K.cyl, K.box, K.plate, K.tube, K.lathe; K.used = .55; K.clean = .55
E = 'shell'; K.tint[E] = ((.76, .66, .45), .27, 0, .42, (.075, .080, .078)); K.tint['glove'] = ((.31, .105, .058), .62, 0, 0, (.2, .08, .05)); K.tint['accent'] = ((.052, .150, .120), .32, 0, .5, (.30, .30, .29))
# ---------------- body: a cabinet with a door in front and louvres behind
for s in 'RL': cover(K, TR, (50, 180), 'chest', E, s, nu=22, nv=16, th=.007, roll=.006)
cover(K, cut(grow(TR, .0042), 1.176, 1.198, 4), (48, 312), 'chest', 'accent', 'B', nu=40, nv=5, th=.007, roll=.004); cover(K, cut(grow(TR, .0042), 1.470, 1.492, 4), (48, 312), 'chest', 'accent', 'B', nu=40, nv=5, th=.007, roll=.004)
DR = cut(grow(TR, .0015), 1.186, 1.490, 9); cover(K, DR, (-47, 47), 'bib', E, 'B', nu=26, nv=16, th=.008, roll=.007)
rim = [at_(K, grow(TR, .0045), z, a)[0] for z, a in [(1.206, -40), (1.206, -20), (1.206, 0), (1.206, 20), (1.206, 40), (1.260, 41.5), (1.340, 42), (1.420, 41.5), (1.468, 40), (1.468, 20), (1.468, 0), (1.468, -20), (1.468, -40), (1.420, -41.5), (1.340, -42), (1.260, -41.5)]]; K.hold.append(T_(rim + rim[:1], .0032, 'bib', 'brushed', n=5, nv=44))
for z in (1.248, 1.420): p, n = at_(K, grow(TR, .004), z, 47.5); C(tuple(V(p) + V(0, 0, -.018)), tuple(V(p) + V(0, 0, .018)), .0068, 'bib', 'turned', n=12); [C(tuple(V(p) + V(0, 0, d)), tuple(V(p) + V(0, 0, d + .003)), .0078, 'bib', 'brass', n=12, small=True) for d in (-.0065, .0035)]
p, n = at_(K, grow(TR, .004), 1.330, -38); T_([tuple(V(p) + V(0, 0, z) + V(n) * e) for z, e in ((-.038, -.004), (-.037, .014), (-.028, .021), (0, .023), (.028, .021), (.037, .014), (.038, -.004))], .0050, 'bib', 'turned', n=9, nv=18)
# a dial that shows how warm it is, a switch, a pilot lamp
DC = V(.0, .1115, 1.388); K.hold.append(Lt([(.034, -.006), (.036, 0), (.036, .009), (.033, .012), (.030, .011), (.0295, .004)], tuple(DC), (0, 1, .02), 'bib', 'turned', n=32, full=1)); Lt([(.030, .004), (0, .0045)], tuple(DC), (0, 1, .02), 'bib', 'paper', n=26, tex=3); K.hold.append(K.parts[-1]['o']); K.prism([(-.0012, -.006), (.0012, -.006), (.0005, .022), (-.0005, .022)], DC.y + .0055, DC.y + .0065, 'bib', 'red', plane='xz', bevel=0, xf=Matrix.Translation((0, 0, DC.z)) @ Matrix.Rotation(math.radians(-38), 4, 'Y')); Lt([(.0035, .004), (.0035, .008), (0, .009)], tuple(DC), (0, 1, .02), 'bib', 'brass', n=10)
sw = V(-.030, .106, 1.232); B(tuple(sw), (.014, .006, .009), 'bib', 'black', bevel=.002); B(tuple(sw + V(-.002, .006, 0)), (.0085, .0035, .0055), 'bib', 'red', bevel=.0015, rot=Matrix.Rotation(.22, 3, 'Z')); Lt([(.0085, -.004), (.0085, .006), (.0065, .008), (.0060, .006)], (.030, .108, 1.232), (0, 1, -.1), 'bib', 'turned', n=18); Lt([(.0062, .004), (.0045, .0095), (0, .0115)], (.030, .108, 1.232), (0, 1, -.1), 'bib', 'glow', n=14)
for i in range(6): p = at_(K, TR, 1.262 + i * .019, 180)[0]; B((0, p[1] - .0005, p[2]), (.052, .0042, .0052), 'chest', 'black', bevel=.0015); L([(x, p[1] - .0045, p[2] + .0052, .0032, .0075, 2.2) for x in (-.054, -.050, 0, .050, .054)], 'chest', E, nu=8, nv=5, up=(0, 0, 1))
for x, z in ((.105, 1.225), (.118, 1.435)): p, n = at_(K, TR, z, 146 if z < 1.3 else 140); K.screw(p, n, 'chest', r=.0062, small=False, **R)
# hips: one deep pan, and in the small of the back the socket its cord runs from
cover(K, PV, (-180, 180), 'hips', E, nu=46, nv=12, th=.007, roll=.005); K.hold.append(L(cut(grow(PV, .0034), .998, 1.014, 3), 'hips', 'accent', nu=44, nv=3))
SO = V(0, -.112, .966); B(tuple(SO), (.032, .012, .026), 'hips', 'black', bevel=.005); B(tuple(SO + V(0, -.0125, 0)), (.027, .002, .021), 'hips', 'sheet', bevel=.001); [K.screw(tuple(SO + V(x, -.0145, 0)), (0, -1, 0), 'hips', r=.0036) for x in (-.023, .023)]
CD = [(0, -.128, .966), (0, -.170, .963), (.004, -.205, .940), (.010, -.222, .890), (.014, -.222, .830), (.010, -.212, .770), (.004, -.214, .730)]; K.hold.append(Lt([(.0165, 0), (.0175, .004), (.0175, .020), (.0125, .026), (.0115, .044), (.0085, .050)], CD[0], (0, -1, -.05), 'hips', 'rubber2', n=20)); [K.ring((0, -.150 - i * .0065, .9645 - i * .0004), (0, -1, -.06), .0118 - i * .0008, .0017, 'hips', 'rubber2', n=16, m=5, small=True) for i in range(5)]
K.hold.append(T_(CD, .0068, 'hips', 'braid', n=8, nv=26)); PG = V(CD[-1]); K.hold.append(L([(PG.x, PG.y, PG.z + .014, .0085, .0085, 2), (PG.x, PG.y, PG.z + .002, .011, .010, 2.2), (PG.x, PG.y, PG.z - .012, .0175, .012, 2.8), (PG.x, PG.y, PG.z - .034, .0190, .0125, 3), (PG.x, PG.y, PG.z - .040, .0175, .0115, 3)], 'hips', 'black', nu=20, nv=9)); [B((PG.x + x, PG.y, PG.z - .052), (.0032, .0010, .013), 'hips', 'brass', bevel=.0004) for x in (-.0070, .0070)]
# ---------------- head: a housing like a wireless set, with rounded shoulders and a cloth of slots
for s in 'RL': cover(K, cut(HD, 1.672, 1.774, 5), (41, 180), 'head', E, s, nu=20, nv=8, th=.006, roll=.0045)
cover(K, cut(HD, 1.623, 1.6695, 5), (0, 360), 'head', E, 'B', nu=44, nv=8, th=.006, roll=.004); K.hold.append(L(cut(HD, 1.7765, 1.8478, 12), 'head', E, nu=48, nv=11))
FZ = cut(HD, 1.672, 1.774, 5); X([(x, y, z, rx - .010, ry - .010, p) for x, y, z, rx, ry, p in FZ], (-44, 44), 'head', 'black', nu=22, nv=8, th=.004, roll=.002)
fr = [at_(K, grow(HD, -.001), z, a)[0] for z, a in [(1.674, -39), (1.674, -20), (1.674, 0), (1.674, 20), (1.674, 39), (1.700, 41), (1.746, 41), (1.772, 39), (1.772, 20), (1.772, 0), (1.772, -20), (1.772, -39), (1.746, -41), (1.700, -41)]]; K.hold.append(T_(fr + fr[:1], .0030, 'head', 'turned', n=5, nv=42)); C((0, .002, 1.6235), (0, .002, 1.630), .056, 'head', 'black', n=24)
for s, b in ((1, 'head'), (-1, 'eyeL')): c = (s * .0300, .0860, 1.7225); K.hold.append(Lt([(.0215, -.010), (.0245, -.004), (.0245, .008), (.0220, .011), (.0195, .010), (.0190, .003)], c, (0, 1, 0), 'head', 'brushed', n=30, full=1)); K.hold.append(Lt([(.0188, .003), (.0175, .0070), (.0110, .0110), (0, .0125)], c, (0, 1, 0), b, 'glow', n=24))
for i in range(9): p = at_(K, HD, 1.648, (i - 4) * 5.2)[0]; B((p[0], p[1] + .0002, p[2]), (.0019, .0022, .0105), 'head', 'black', bevel=.0008)
K.hold.append(Lt([(.028, -.008), (.030, -.002), (.030, .006), (.026, .010), (.014, .010), (.012, .013), (0, .014)], (.0810, .000, 1.722), (1, 0, 0), 'head', 'accent', n=28, **R)); K.ring((.0830, 0, 1.722), (1, 0, 0), .0295, .0022, 'head', 'brushed', n=28, m=5, **R)
# ---------------- limbs: enamel sleeves with a bright band at each end, concertinas where they bend
cover(K, PD, [(4, 176), (-10, 190), (-20, 200), (-28, 208), (-30, 210), (-30, 210)], 'padR', E, nu=42, nv=17, th=.008, roll=.006)
for S, b, upv in ((UA, 'uarmR', UPA), (FA, 'farmR', UPF)):
    rows = [S[0], S[1], S[2], S[3]]; K.hold.append(X(rows, (-180, 180), b, E, nu=32, nv=10, th=.006, roll=.0045, up=upv, **R)); [K.hold.append(L([(*(V(S[i][:3]) + (V(S[j][:3]) - V(S[i][:3])).normalized() * e), S[i][3] + g_, S[i][4] + g_, S[i][5]) for e, g_ in ((.0085, .0010), (.0100, .0026), (.0170, .0026), (.0185, .0010))], b, 'accent', nu=26, nv=4, up=upv, **R)) for i, j in ((0, 1), (3, 2))]
def gaiter(a, b, r0, r1, bone, n=5):
    a, b = V(a), V(b); ln = (b - a).length; pr = [(r0 * .7, 0)]
    for i in range(n): t0, t1 = i / n, (i + .5) / n; r = r0 + (r1 - r0) * t0; pr += [(r * .86, ln * t0), (r, ln * (t0 + .4 / n))]
    Lt(pr + [(r1 * .7, ln)], tuple(a), tuple(b - a), bone, 'rubber2', n=17, **R)
gaiter(q('farmR', f, .204), q('farmR', f, .250), .034, .0315, 'farmR', 4); T0, N0, A0 = V(J['thighR']), V(J['shinR']), V(J['footR']); gaiter(tuple(A0 + V(0, 0, .024)), tuple(A0 + V(-.001, 0, .066)), .0400, .0375, 'shinR', 3); gaiter(q('uarmR', u, .222), q('uarmR', u, .254), .0400, .0370, 'uarmR', 3)
K.hold.append(X(TH, (-180, 180), 'cuisR', E, nu=36, nv=13, th=.007, roll=.005, **R)); K.hold.append(X(SH, (-180, 180), 'shinR', E, nu=34, nv=15, th=.007, roll=.005, **R))
K.hold.append(L(cut(grow(SH, .0032), .176, .188, 3), 'shinR', 'accent', nu=30, nv=3, **R)); K.hold.append(X(cut(grow(TH, .0032), .606, .618, 3), (-180, 180), 'cuisR', 'accent', nu=34, nv=4, th=.005, roll=.001, **R))
cover(K, [(.109, .012, .474, .046, .052, 2.6), (.109, .016, .500, .051, .058, 2.7), (.109, .016, .532, .050, .056, 2.7), (.108, .010, .558, .043, .048, 2.5)], [(-44, 44), (-62, 62), (-60, 60), (-40, 40)], 'shinR', E, nu=22, nv=14, th=.008, roll=.007); K.hold.append(shoe(K, E))
# ---------------- hands: household rubber gloves, rolled at the cuff
K.hold.append(L([(*H(a, b, c), r1, r2, 2.4) for a, b, c, r1, r2 in ((-.030, 0, 0, .0360, .0350), (-.010, 0, 0, .0325, .0315), (.008, 0, 0, .0300, .0275), (.026, 0, -.001, .0345, .0235), (.050, 0, -.002, .0420, .0210), (.074, 0, -.001, .0425, .0185), (.088, 0, .001, .0370, .0140), (.094, 0, .002, .0260, .0070))], 'handR', 'glove', nu=22, nv=18, up=tuple(hn), **R)); K.hold.append(K.ring(H(-.030, 0, 0), tuple(hf), .0350, .0052, 'handR', 'glove', n=26, m=7, **R))
for i, (b0, ln, r) in enumerate(((-.0315, .066, .0090), (-.0105, .076, .0098), (.0105, .072, .0096), (.0305, .058, .0084))):
    an = np.linspace(8, 88 + 6 * (i == 3), 9); p = V(H(.082, b0 * .92, .001)); pts = [p]
    for a in an: d = hf * math.cos(math.radians(a)) + hn * math.sin(math.radians(a)) + hu * (b0 * 1.6); p = p + d.normalized() * ln / 9; pts.append(p)
    K.hold.append(L([(*p, r * w, r * w, 2) for p, w in zip(pts, (1.02, 1.06, 1.0, .96, 1.05, 1.0, .94, .99, .90, .42))], 'handR', 'glove', nu=9, nv=13, up=tuple(hu), **R))
th = [H(*p) for p in ((.018, .024, .004), (.034, .044, .014), (.052, .054, .028), (.070, .056, .042), (.084, .054, .054), (.090, .053, .058))]; K.hold.append(L([(*p, r, r, 2) for p, r in zip(th, (.0130, .0135, .0112, .0112, .0095, .0040))], 'handR', 'glove', nu=9, nv=11, up=tuple(hu), **R))
# ---------------- labels: paper, tape, ink
INK, BLUE, PEN, REDI = (.018, .018, .022), (.030, .055, .28), (.09, .09, .10), (.42, .025, .020)
def label(S, z, a, w, h, bone, mat='paper', e=.0024):  # a slip that follows what it is stuck to
    p, n = at_(K, S, z, a); r = cut(S, z, z, 1)[0]; da = math.degrees(w / 2 / ((r[3] + r[4]) / 2)); K.hold.append(X(cut(grow(S, e), z - h / 2, z + h / 2, 4), (a - da, a + da), bone, mat, nu=12, nv=6, th=.0008, roll=.0004, tex=3.2)); return V(p)
sh = lambda b: V(SHIFT[b])
p = label(TR, 1.303, 6, .104, .056, 'bib', e=.0036); K.decal(written(['DO NOT TOUCH', 'STILL HOT'], 5, w=640, h=340, size=88, pen=11, loose=.42, gap=1.16, lead=1.45), tuple(V(p.x, p.y, 1.303) + sh('bib')), .100, .053, 'y', REDI)
mL = lambda S: [(-r[0], *r[1:]) for r in S]
p = label(TH, .800, 3, .086, .034, 'cuisR'); K.decal(written(['SMALL SCREWS'], 21, w=700, h=200, size=78, pen=8, loose=.22, gap=1.16), tuple(p + sh('cuisR')), .083, .0237, 'y', INK)
p = label(mL(TH), .800, -3, .096, .036, 'cuisL'); K.decal(written(['SMALLER SCREWS'], 34, w=800, h=200, size=78, pen=7, slant=.22, loose=.30, gap=1.12), tuple(p + sh('cuisL')), .091, .0228, 'y', BLUE)
p = label(HD, 1.808, 0, .074, .024, 'head', e=.0018); K.decal(written(['NOT A MUG'], 8, w=620, h=180, size=96, pen=13, loose=.34, gap=1.14), (0, p.y, 1.808), .070, .0203, 'y', INK)
p = label(TR, 1.432, 184, .092, .040, 'chest', e=.0020); K.decal(written(['ASK PRIYA'], 13, w=620, h=250, size=92, pen=7, slant=-.10, loose=.50, gap=1.22), (p.x, p.y, 1.432), .088, .0355, 'y', PEN, side=-1)
def dial(d): c = 128; [d.line((c + math.sin(a) * r0, c - math.cos(a) * r0, c + math.sin(a) * 116, c - math.cos(a) * 116), fill=255, width=w) for i, a in enumerate(np.linspace(-2.2, 2.2, 21)) for r0, w in [((86, 7) if i % 5 == 0 else (100, 4))]]
K.decal(text([dial], 256, 256), tuple(DC + sh('bib')), .056, .056, 'y', INK)
if __name__ == '__main__':
    if 'preview' in sys.argv: preview(K, 'bench_clay', (0, 40, 90, 180), c=(0, 0, .95)); sys.exit()
    if 'count' in sys.argv: count(K); sys.exit()
    build(K, 2048, 34000, 6000, dust=.12, extras=hands())
