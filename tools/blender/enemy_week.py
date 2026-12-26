"""The same bones, off the line too early: bare sheet, no paint, half of its covers never fitted.
python enemy_week.py [preview]"""
from enemy_frame9 import *
K = machine('week', lean=.76); L, C, B, X, T_, Lt = K.loft, K.cyl, K.box, K.plate, K.tube, K.lathe; K.used = .22; claw(K)
mL = lambda S: [(-r[0], *r[1:]) for r in S]; put = lambda *a, **k: cover(K, *a, **{**dict(th=.0045, roll=.003), **k})
def bolts(S, zs, as_, bone, r=.0054, side='B', e=.0005, small=False):
    for z in zs:
        for a in as_: p, n = at_(K, S, z, a); s = -1 if side == 'L' else 1; nut(K, (s * p[0], *p[1:]), (s * n[0], *n[1:]), bone[:-1] + 'L' if side == 'L' else bone, r=r, small=small, **(R if side == 'B' and bone[-1] == 'R' else {}))
def bead(pts, bone, r=.0024, nv=22, **k): T_(pts, r, bone, 'weld', n=5, nv=nv, **k)
# ---------------- what was fitted: the front, one flank, one shoulder, one thigh, one shin, half a head
DR = cut(grow(TR, .0010), 1.196, 1.488, 8); put(DR, [(-43, 43), (-46, 46), (-48, 48), (-49, 49), (-49, 49), (-49, 49), (-47, 47), (-40, 40)], 'bib', 'brushed', nu=26, nv=16, th=.005); bolts(DR, (1.222, 1.345, 1.462), (-41, 41), 'bib')
bead([at_(K, grow(DR, .0008), z, 0)[0] for z in np.linspace(1.200, 1.486, 9)], 'bib', nv=40); p, n = at_(K, DR, 1.330, 20); K.ring(p, n, .024, .0018, 'bib', 'iron', n=22, m=5)
put(cut(TR, 1.190, 1.470, 7), [(62, 150), (56, 158), (54, 164), (54, 168), (56, 170), (60, 166), (66, 150)], 'chest', 'sheet', 'L', nu=20, nv=14)
for z, a in ((1.222, 68), (1.440, 70), (1.222, 144), (1.440, 150), (1.330, 160)): p, n = at_(K, TR, z, a); nut(K, (-p[0], p[1], p[2]), (-n[0], n[1], n[2]), 'chest', r=.0058, small=False)
put(cut(TR, 1.380, 1.488, 5), (112, 176), 'chest', 'brushed', 'R', nu=18, nv=8); [nut(K, *at_(K, TR, z, a), 'chest', r=.0054, small=False) for z, a in ((1.400, 122), (1.470, 122), (1.400, 166), (1.470, 166))]
put(PV, [(150, 210), (138, 222), (126, 234), (122, 238), (126, 234)], 'hips', 'sheet', nu=26, nv=12); put(cut(PV, .905, 1.012, 5), [(-20, 20), (-34, 34), (-44, 44), (-48, 48), (-46, 46)], 'hips', 'brushed', nu=20, nv=10); [nut(K, *at_(K, PV, z, a), 'hips', r=.0054, small=False) for z, a in ((.990, 36), (.990, -36), (.995, 136), (.995, 224), (.900, 180))]
bead([at_(K, grow(PV, .0006), 1.0, a)[0] for a in np.linspace(140, 220, 7)], 'hips', nv=26)
# left shoulder cap; on the right only the bracket and two studs
put([(r[0], *r[1:]) for r in PD], [(4, 176), (-8, 188), (-18, 198), (-26, 206), (-30, 210), (-30, 210)], 'padR', 'brushed', 'L', nu=40, nv=17, th=.006, roll=.005); [K.ring((-.206 - x, -.018, z), (-1, 0, .1), .0085, .0016, 'padL', 'iron', n=12, m=5, small=True) for x, z in ((.078, 1.450), (.076, 1.484))]
L([(.206, -.066, 1.500, .009, .0030, 3), (.246, -.060, 1.505, .009, .0030, 3), (.262, -.018, 1.507, .009, .0030, 3), (.246, .026, 1.505, .009, .0030, 3), (.206, .032, 1.500, .009, .0030, 3)], 'padR', 'sheet', nu=8, nv=13, up=(0, 0, 1)); [nut(K, (.250, y, 1.508), (.1, 0, 1), 'padR', r=.0062, small=False) for y in (-.050, .016)]
# arms: a half sleeve on each, not the same half
for S, b, upv, arc, side, m in ((UA, 'uarmR', UPA, (-100, 100), 'R', 'brushed'), (UA, 'uarmR', UPA, (60, 236), 'L', 'sheet'), (FA, 'farmR', UPF, (-120, 60), 'R', 'sheet'), (FA, 'farmR', UPF, (-165, 165), 'L', 'brushed')): put(S, arc, b, m, side, nu=22, nv=9, up=upv)
# legs: the right thigh is covered, the left shin
put(TH, [(-150, 150), (-160, 160), (-164, 164), (-160, 160), (-140, 140)], 'cuisR', 'brushed', 'R', nu=30, nv=14, th=.005, roll=.004); [nut(K, *at_(K, TH, z, a), 'cuisR', r=.0060, small=False) for z, a in ((.640, 60), (.640, -60), (.870, 58), (.870, -58))]; bead([at_(K, grow(TH, .0006), z, 90)[0] for z in np.linspace(.61, .90, 8)], 'cuisR', nv=36)
put(cut(TH, .700, .860, 4), (-52, 52), 'cuisR', 'sheet', 'L', nu=18, nv=8); [nut(K, (-p[0], p[1], p[2]), (-n[0], n[1], n[2]), 'cuisL', r=.0060, small=False) for p, n in (at_(K, TH, z, a) for z in (.722, .840) for a in (-40, 40))]
put(SH, [(-128, 128), (-140, 140), (-146, 146), (-146, 146), (-134, 134), (-110, 110)], 'shinR', 'brushed', 'L', nu=28, nv=14, th=.005); [nut(K, (-p[0], p[1], p[2]), (-n[0], n[1], n[2]), 'shinL', r=.0056, small=False) for p, n in (at_(K, SH, z, a) for z in (.200, .400) for a in (-52, 52))]
put(cut(SH, .300, .440, 5), [(-20, 20), (-40, 40), (-46, 46), (-42, 42), (-24, 24)], 'shinR', 'sheet', 'R', nu=18, nv=9); [nut(K, *at_(K, SH, z, 0), 'shinR', r=.0056, small=False) for z in (.322, .420)]
[put([(.109, .012, .474, .046, .052, 2.6), (.109, .016, .500, .051, .058, 2.7), (.109, .016, .532, .050, .056, 2.7), (.108, .010, .558, .043, .048, 2.5)], [(-40, 40), (-58, 58), (-56, 56), (-36, 36)], 'shinR', 'turned', s, nu=18, nv=9, th=.007, roll=.005) for s in 'R']; K.hold.append(shoe(K, 'sheet', 'L', nu=22, nv=16)); [B((.117 + x, .105, .040), (.0045, .052, .012), 'footR', 'sheet', bevel=.002) for x in (-.030, .030)]; C((.080, .128, .042), (.156, .128, .042), .0060, 'footR', 'turned', n=10)
# head: the brow and one cheek; the rest is cage
K.hold.append(L(cut(HD, 1.7790, 1.8478, 10), 'head', 'brushed', nu=40, nv=10)); bead([at_(K, grow(HD, .0004), 1.7785, a)[0] for a in np.linspace(-180, 180, 25)], 'head', nv=60, r=.0020)
put(cut(HD, 1.640, 1.7765, 6), [(40, 128), (44, 136), (46, 140), (46, 140), (46, 140), (44, 138)], 'head', 'sheet', 'L', nu=18, nv=11); [nut(K, (-p[0], p[1], p[2]), (-n[0], n[1], n[2]), 'head', r=.0044, small=False) for p, n in (at_(K, HD, z, a) for z in (1.660, 1.758) for a in (54, 126))]
for a in (64, 118, 160, 200): T_([at_(K, grow(HD, -.006), z, a)[0] for z in (1.780, 1.740, 1.690, 1.645, 1.632)], .0036, 'head', 'turned', n=7, nv=7)
T_([at_(K, grow(HD, -.006), 1.640, a)[0] for a in np.linspace(40, 260, 15)], .0036, 'head', 'turned', n=7, nv=26)
# ---------------- a carbine with nothing on it
gx = lambda pts, w, m, bone='gun', **k: K.prism([(G[1] + a, G[2] + b) for a, b in pts], -w, w, bone, m, **k)
gx([(-.045, -.020), (.165, -.020), (.180, .000), (.180, .058), (-.060, .058), (-.060, .000)], .0175, 'cast', bevel=.004); gx([(-.056, .058), (.300, .058), (.300, .070), (-.056, .070)], .0105, 'iron', bevel=.002); [B((0, G[1] - .040 + i * .046, G[2] + .073), (.0105, .009, .003), 'gun', 'iron', bevel=0, small=True) for i in range(7)]
gx([(-.030, -.016), (.012, -.018), (-.006, -.118), (-.020, -.126), (-.052, -.116)], .0140, 'rubber2', bevel=.006); K.ring((0, G[1] + .038, G[2] - .030), (1, 0, 0), .022, .0028, 'gun', 'iron', n=14, m=5, a0=90, a1=270, small=True)
for z in (.012, .040): C((0, G[1] - .056, G[2] + z), (0, G[1] - .300, G[2] + z - .010), .0062, 'gun', 'turned', n=8)
gx([(-.322, -.058), (-.304, -.062), (-.294, .046), (-.312, .050)], .0150, 'sheet', bevel=.003); C((0, G[1] + .176, G[2] + .030), (0, G[1] + .420, G[2] + .030), .0098, 'gun', 'turned', n=12); L([(0, G[1] + .180, G[2] + .026, .0215, .0225, 3), (0, G[1] + .335, G[2] + .027, .0195, .0205, 3)], 'gun', 'brushed', nu=16, nv=3, up=(0, 0, 1)); Lt([(.013, 0), (.0150, .004), (.0150, .050), (.0125, .056), (.007, .056), (.007, .044)], (0, G[1] + .416, G[2] + .030), (0, 1, 0), 'gun', 'iron', n=14); C((0, G[1] + .11, G[2] + .073), (0, G[1] + .14, G[2] + .073), .0050, 'gun', 'glow', n=8)
gx([(.084, -.150), (.142, -.160), (.152, -.018), (.092, -.018)], .0115, 'sheet', bone='mag', bevel=.004); gx([(.080, -.160), (.146, -.171), (.145, -.152), (.082, -.143)], .0135, 'iron', bone='mag', bevel=.003, small=True)
# ---------------- what may be bolted on: a face guard, a screen, a long barrel, a rack of tubes, a mast
for z, h_ in ((1.655, .030), (1.785, .050)): K.prism([(-.078, z - h_), (.078, z - h_), (.086, z - h_ + .012), (.086, z + h_ - .012), (.078, z + h_), (-.078, z + h_), (-.086, z + h_ - .012), (-.086, z - h_ + .012)], .108, .116, 'plate', 'sheet', plane='xz', bevel=.002)
for x in (-1, 1): B((x * .080, .060, 1.724), (.005, .056, .070), 'plate', 'sheet', bevel=.002); [nut(K, (x * .070, .116, z), (0, 1, 0), 'plate', r=.0060) for z in (1.648, 1.760, 1.812)]
B((0, .104, 1.7105), (.056, .003, .0060), 'plate', 'glow', bevel=0); B((0, .050, 1.836), (.074, .064, .004), 'plate', 'brushed', bevel=.002)
C((0, 1.18, 1.233), (0, 1.62, 1.233), .0115, 'long', 'turned', n=12); Lt([(.020, 0), (.024, .010), (.024, .09), (.018, .10), (.010, .10)], (0, 1.60, 1.233), (0, 1, 0), 'long', 'iron', n=14); [K.ring((0, 1.27 + i * .08, 1.233), (0, 1, 0), .018, .005, 'long', 'cast', n=14, m=5, small=i % 2 > 0) for i in range(4)]; Lt([(.020, 0), (.026, .02), (.026, .15), (.033, .19), (.033, .24), (.026, .24)], (0, .66, 1.335), (0, 1, 0), 'long', 'sheet', n=18); Lt([(.027, 0), (.020, .006), (0, .009)], (0, .892, 1.335), (0, 1, 0), 'long', 'glow', n=14); B((0, .77, 1.300), (.008, .06, .016), 'long', 'cast')
B((0, -.165, 1.40), (.075, .026, .070), 'drum', 'sheet', bevel=.004)
for x in (-.062, 0, .062): a, b = V(x, -.215, 1.40), V(x, -.150, 1.68); C(tuple(a), tuple(b), .029, 'drum', 'brushed' if x else 'sheet', n=16); d_ = (b - a).normalized(); K.ring(tuple(b - d_ * .015), tuple(d_), .030, .0045, 'drum', 'iron', n=16, m=5); Lt([(.024, 0), (.018, .008), (0, .010)], tuple(b - d_ * .004), tuple(d_), 'drum', 'heat', n=12)
C((-.10, -.12, 1.46), (-.115, -.15, 1.98), .0070, 'mast', 'turned', n=8); C((-.10, -.12, 1.42), (-.103, -.125, 1.56), .015, 'mast', 'cast', n=10); [B((-.1125, -.146, 1.80 + i * .055), (.055 - i * .012, .0035, .0055), 'mast', 'brushed', bevel=.001) for i in range(3)]; K.ball((-.1155, -.151, 2.00), .017, 'mast', 'glow', n=9)
SC = J['shield']; row = lambda z, r=.60: (0, SC[1] - .55, z, r, r - .05, 2)
K.shell([row(.74), row(1.10), row(1.48)], 'shield', 'brushed', arc=(-31, 31), th=.008, nu=16, nv=6); [K.shell([row(1.58), row(1.84)], 'shield', 'sheet', arc=a, th=.008, nu=n_, nv=3) for a, n_ in (((-31, -4), 8), ((4, 31), 8))]; K.shell([row(1.475, .604), row(1.585, .604)], 'shield', 'sheet', arc=(-31, -17), th=.010, nu=5, nv=2); K.shell([row(1.475, .604), row(1.585, .604)], 'shield', 'sheet', arc=(17, 31), th=.010, nu=5, nv=2)
for x in (-1, 1): K.shell([row(.76, .606), row(1.82, .606)], 'shield', 'glow', arc=(x * 29.6 - .7, x * 29.6 + .7), th=.005, nu=2, nv=5); [nut(K, (math.sin(math.radians(x * 25)) * .603, SC[1] - .55 + math.cos(math.radians(x * 25)) * .553, z), (x * .42, .9, 0), 'shield', r=.0085, small=False) for z in (.80, 1.12, 1.44, 1.62, 1.79)]
C((-.09, SC[1] - .06, 1.2), (.09, SC[1] - .06, 1.2), .014, 'shield', 'rubber2', n=10); [B((x, SC[1] - .035, 1.2), (.012, .034, .02), 'shield', 'cast') for x in (-.10, .10)]; B((0, SC[1] - .040, 1.2), (.13, .008, .16), 'shield', 'sheet')
# ---------------- crayon, scriber, heat
sh = lambda b: V(SHIFT.get(b, (0, 0, 0))); WAX = (.32, .045, .020); PEN = (.05, .055, .08)
p = at_(K, DR, 1.428, 0)[0]; K.decal(written(['HOLD'], 77, w=360, h=200, size=110, pen=12, loose=.40, gap=1.2), tuple(V(p) + sh('bib')), .088, .049, 'y', WAX); p = at_(K, TH, .770, 0)[0]; K.decal(text([('R', 150, 20, 10)], 160, 180), tuple(V(p) + sh('cuisR')), .040, .045, 'y', PEN); K.decal(text([('L', 150, 20, 10)], 160, 180), (-.111, .055, .335), .036, .040, 'y', PEN)
for z in (1.20, 1.26, 1.33, 1.40, 1.47): K.heat(at_(K, DR, z, 0)[0], .024, 'bib')
for z in (.63, .70, .77, .84): K.heat(at_(K, TH, z, 90)[0], .022, 'cuisR')
for a in (150, 180, 210): K.heat(at_(K, PV, 1.0, a)[0], .026)
for a in (0, 70, 140, 210, 290): K.heat(at_(K, HD, 1.779, a)[0], .017)
if __name__ == '__main__':
    if 'preview' in sys.argv: preview(K, 'week_clay', (0, 40, 90, 180), c=(0, 0, .95)); sys.exit()
    if 'count' in sys.argv: count(K); sys.exit()
    build(K, 2048, 34000, 6000, dust=0, extras=hands())
