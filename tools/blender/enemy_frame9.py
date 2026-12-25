"""One frame, two machines: the bare bones under enemy_bench.py and enemy_week.py, on the Sentinel's skeleton. Covers are cut from one table, so either can wear any of them.
from enemy_frame9 import *; K = machine('name')"""
import sys; from enemy_bare import *
J = dict(hips=(0, 0, 1.0), spine=(0, -.012, 1.12), chest=(0, -.018, 1.29), neck=(0, -.022, 1.53), head=(0, 0, 1.622), clavR=(.03, .01, 1.478), uarmR=(.200, -.018, 1.462), thighR=(.098, 0, .955), shinR=(.108, .014, .515), footR=(.116, -.012, .108))
u = V(.60, .03, -.80).normalized(); f = V(.48, .30, -.82).normalized(); J['farmR'] = tuple(V(J['uarmR']) + u * .285); J['handR'] = tuple(V(J['farmR']) + f * .262)
for k in list(J):
    if k[-1] == 'R': J[k[:-1] + 'L'] = (-J[k][0], *J[k][1:])
PAR = dict(hips=None, spine='hips', chest='spine', neck='chest', head='neck', clavL='chest', uarmL='clavL', farmL='uarmL', handL='farmL', clavR='chest', uarmR='clavR', farmR='uarmR', handR='farmR', thighL='hips', shinL='thighL', footL='shinL', thighR='hips', shinR='thighR', footR='shinR', gun=None, mag='gun',
           bib='chest', padL='clavL', padR='clavR', cuisL='thighL', cuisR='thighR', eyeL='head', plate='head', shield=None, long='gun', drum='chest', mast='chest')
G = (0, .75, 1.2); J.update(gun=G, mag=(0, .85, 1.18), bib=(0, .10, 1.36), padR=(.235, -.01, 1.50), padL=(-.235, -.01, 1.50), cuisR=(.11, .05, .76), cuisL=(-.11, .05, .76), eyeL=(-.028, .085, 1.70), plate=(0, .07, 1.70), shield=(0, 2.9, 1.2), long=(0, 1.20, 1.233), drum=(0, -.17, 1.42), mast=(-.10, -.12, 1.5))
SHIFT = dict(bib=(0, .9, .55), padR=(.75, 0, .2), padL=(-.75, 0, .2), cuisR=(.7, .1, 0), cuisL=(-.7, .1, 0), plate=(0, .7, .75), drum=(-.0, -.8, .2), mast=(-.4, -.8, 0), long=(0, .45, 0))
R = dict(mir=True); sm = dict(small=True); q = lambda b, d, t: tuple(V(J[b]) + d * t); UPA, UPF = (.8, .25, .6), (.6, -.5, .5)
hf = V(f); hu = V(0, 1, 0); hu = (hu - hf * hu.dot(hf)).normalized(); hn = hu.cross(hf); W = V(J['handR']); H = lambda a, b, c: tuple(W + hf * a + hu * b + hn * c); HR = Matrix((hf, hu, hn)).transposed()
hands = lambda: {f'hand_{s}': [round(x, 5) for v in ((hf, hu, hn) if s == 'R' else [V(-p.x, p.y, p.z) for p in (hf, hu, hn)]) for x in v] for s in 'RL'}
def machine(name, lean=.80, hide=()):
    K = Bare(name, {b: (PAR[b], J[b]) for b in PAR}, SHIFT); K.lean = lean; frame9(K, hide); return K
def nut(K, c, ax, bone, r=.0066, **k): K.lathe([(r * 1.3, 0), (r * 1.3, .0014), (r, .0018), (r, r * .9), (r * .5, r * 1.05), (0, r * .8)], c, ax, bone, k.pop('mat', 'turned'), n=6, sharp=25, **{**sm, **k})
# ---------------- covers: rows of (x, y, z, rx, ry, power) and the arc that is there
TR = [(0, -.020, 1.172, .092, .088, 2.8), (0, -.021, 1.205, .114, .104, 2.9), (0, -.022, 1.290, .145, .122, 3.0), (0, -.023, 1.380, .164, .128, 3.0), (0, -.023, 1.450, .160, .118, 3.0), (0, -.022, 1.498, .128, .094, 2.8), (0, -.021, 1.520, .092, .072, 2.5)]
PV = [(0, .000, .856, .046, .062, 2.4), (0, .000, .885, .074, .086, 2.6), (0, -.003, .930, .104, .102, 2.8), (0, -.006, .985, .114, .104, 2.8), (0, -.008, 1.018, .104, .094, 2.6)]
PD = [(.206, -.017, 1.402, .064, .064, 2.3), (.214, -.017, 1.432, .072, .074, 2.4), (.214, -.018, 1.472, .072, .076, 2.4), (.205, -.018, 1.507, .060, .066, 2.2), (.194, -.018, 1.528, .040, .047, 2), (.184, -.018, 1.537, .014, .018, 2)]
UA = [(*q('uarmR', u, t), a, b, p) for t, a, b, p in ((.058, .0500, .0535, 2.4), (.110, .0520, .0560, 2.5), (.170, .0490, .0520, 2.4), (.226, .0430, .0450, 2.2))]
FA = [(*q('farmR', f, t), a, b, p) for t, a, b, p in ((.048, .0455, .0455, 2.4), (.098, .0500, .0480, 2.5), (.155, .0460, .0435, 2.5), (.200, .0410, .0390, 2.4))]
TH = [(.108, .007, .590, .0540, .0610, 2.4), (.106, .008, .660, .0640, .0730, 2.5), (.104, .006, .770, .0730, .0840, 2.5), (.107, .003, .855, .0745, .0850, 2.4), (.114, .002, .918, .0640, .0720, 2.3)]
SH = [(.115, -.002, .162, .0400, .0450, 2.4), (.1145, -.002, .215, .0440, .0510, 2.5), (.113, -.010, .295, .0525, .0620, 2.5), (.111, -.013, .365, .0570, .0690, 2.5), (.110, -.006, .425, .0540, .0640, 2.4), (.109, .001, .458, .0470, .0550, 2.3)]
HD = [(0, .002, 1.622, .056, .068, 3.0), (0, .003, 1.634, .070, .083, 3.2), (0, .003, 1.670, .0790, .0930, 3.4), (0, .002, 1.725, .0810, .0950, 3.5), (0, .000, 1.775, .0800, .0940, 3.5), (0, -.003, 1.815, .0730, .0870, 3.3), (0, -.005, 1.838, .0580, .0720, 3.0), (0, -.006, 1.848, .0340, .0470, 2.6)]
grow = lambda S, e: [(a, b, c, d + e, g + e, *h) for a, b, c, d, g, *h in S]
def cut(S, z0, z1, n=6):  # the rows of a cover between two heights (or lengths along it, 0..1)
    A = np.array(S); t = A[:, 2]; o = np.argsort(t); return [tuple(float(np.interp(z, t[o], A[o, c])) for c in range(6)) for z in np.linspace(z0, z1, n)]
def cover(K, rows, arc, bone, mat, side='B', nu=24, nv=14, up=(0, 1, 0), th=.006, roll=.0045, hold=True, **k):  # side: R, L or both
    arcs = [arc] * len(rows) if isinstance(arc[0], (int, float)) else arc
    if side == 'L': rows = [(-r[0], *r[1:]) for r in rows]; arcs = [(-b, -a) for a, b in arcs]; up = (-up[0], *up[1:]); bone = bone[:-1] + 'L' if bone[-1] == 'R' else bone
    o = K.plate(rows, arcs, bone, mat, nu=nu, nv=nv, up=up, th=th, roll=roll, **(R if side == 'B' and bone[-1] == 'R' else {}), **k); hold and K.hold.append(o); return o
def at_(K, S, z, a, e=0.):  # a point on a cover, and the way out of it
    x, y, _, rx, ry, p = cut(S, z, z, 1)[0]; g = lambda a, e: V(x + math.copysign(abs(math.sin(a)) ** (2 / p), math.sin(a)) * (rx + e), y + math.copysign(abs(math.cos(a)) ** (2 / p), math.cos(a)) * (ry + e), z); a = math.radians(a); return tuple(g(a, e)), tuple((g(a, .01) - g(a, 0)).normalized())
def count(K):
    n = {}
    for p in K.parts: k = 'lamp' if p['mat'] in ('glow', 'heat') else 'held' if p['o'] in K.hold else 'small' if p['small'] or max(p['o'].dimensions) < .034 else 'big'; a = n.setdefault(k, {}); a[p['bone']] = a.get(p['bone'], 0) + sum(len(f.vertices) - 2 for f in p['o'].data.polygons) * (1 + p['mir'])
    for k, a in n.items(): print(k, sum(a.values()), a)
def frame9(K, hide=()):
    L, C, B, X, T_, Lt = K.loft, K.cyl, K.box, K.plate, K.tube, K.lathe
    # pelvis and waist
    L([(0, .002, .868, .030, .040, 2.4), (0, .001, .892, .054, .062, 2.6), (0, -.002, .935, .084, .076, 2.8), (0, -.006, .985, .096, .080, 2.8), (0, -.008, 1.012, .084, .070, 2.6)], 'hips', 'cast', nu=28, nv=13); C((-.132, 0, .955), (.132, 0, .955), .036, 'hips', 'turned', n=18)
    Lt([(.050, -.004), (.078, 0), (.080, .003), (.080, .011), (.072, .015), (.050, .017)], (0, -.008, 1.018), (0, 0, 1), 'hips', 'turned', n=34); [nut(K, (.064 * math.sin(a), -.008 + .064 * math.cos(a), 1.034), (0, 0, 1), 'hips', r=.0048) for a in np.arange(8) * math.pi / 4 + .3]
    C((0, -.030, 1.03), (0, -.030, 1.24), .021, 'spine', 'turned', n=14)
    for i in range(4): z = 1.066 + i * .036; Lt([(.030, -.013), (.043, -.010), (.045, 0), (.043, .010), (.030, .013)], (0, -.030, z), (0, 0, 1), 'spine', 'cast', n=20); K.prism([(-.066, z - .010), (-.086, z - .012), (-.091, z - .003), (-.086, z + .005), (-.066, z + .011)], -.007, .007, 'spine', 'iron', bevel=.002)
    K.ram((.052, .040, 1.040), (.066, .044, 1.205), .0105, 'spine', t=.58, **R); K.ram((.046, -.076, 1.040), (.060, -.080, 1.205), .0085, 'spine', t=.58, **R)
    strands(K, [(.030, .030, 1.030, 1), (.044, .044, 1.080, 1.2), (.034, .046, 1.140, 1.2), (.030, .034, 1.210, 1)], [(0, 0, 0), (-.011, .003, 0), (-.022, 0, 0), (-.034, .002, 0), (-.046, 0, 0)], .0050, 'spine', ('red', 'black', 'cable', 'black', 'cable'), n=6, nv=11)
    # chest: a barrel of hoops round a core; the lamp burns behind the door
    L([(0, -.020, 1.180, .062, .058, 2.6), (0, -.020, 1.225, .086, .068, 2.8), (0, -.020, 1.330, .104, .074, 2.8), (0, -.020, 1.430, .102, .070, 2.8), (0, -.021, 1.500, .062, .050, 2.6)], 'chest', 'iron', nu=24, nv=11)
    if 'hoops' not in hide:
        for z in (1.200, 1.262, 1.324, 1.440):
            r = cut(grow(TR, -.017), z, z, 1)[0]; pts = []
            for a in np.linspace(52, 308, 25): t = math.radians(a); pts.append((math.copysign(abs(math.sin(t)) ** (2 / 3), math.sin(t)) * r[3], r[1] + math.copysign(abs(math.cos(t)) ** (2 / 3), math.cos(t)) * r[4], z, .0085, .0045, 3))
            L(pts, 'chest', 'cast' if z != 1.440 else 'turned', nu=8, nv=26, up=(0, 0, 1))
        for a in (62, 118, 160): L([(*at_(K, grow(TR, -.0135), z, a)[0], .0095, .0032, 3) for z in np.linspace(1.19, 1.455, 7)], 'chest', 'sheet', nu=8, nv=9, up=(*[c for c in at_(K, TR, 1.33, a)[1][:2]], 0), **R); [nut(K, at_(K, grow(TR, -.0100), z, a)[0], at_(K, TR, z, a)[1], 'chest', r=.0044, **R) for z in (1.200, 1.262, 1.324, 1.440)]
    Lt([(.064, -.010), (.066, -.004), (.066, .014), (.056, .021), (.047, .018), (.047, .006)], (0, .058, 1.365), (0, 1, 0), 'chest', 'turned', n=30); Lt([(.046, 0), (.046, .010), (.032, .018), (0, .021)], (0, .060, 1.365), (0, 1, 0), 'chest', 'heat', n=24); [nut(K, (.0605 * math.sin(a), .072, 1.365 + .0605 * math.cos(a)), (0, 1, 0), 'chest', r=.0042) for a in np.arange(6) * math.pi / 3]
    for i in range(7): a = i * math.pi / 3.5 + .4; T_([(.046 * math.cos(a), .084, 1.365 + .046 * math.sin(a)), (0, .0865, 1.365)], .0011, 'chest', 'turned', n=4, nv=3, small=True)
    B((-.050, .046, 1.262), (.030, .014, .022), 'chest', 'sheet', bevel=.003); [Lt([(.0065, 0), (.0065, .009), (.004, .012), (0, .012)], (-.066 + i * .016, .060, 1.268), (0, 1, 0), 'chest', 'brass', n=9, small=i % 2 > 0) for i in range(3)]; B((.052, .044, 1.258), (.024, .016, .026), 'chest', 'black', bevel=.003); B((.052, .0605, 1.258), (.018, .0008, .015), 'chest', 'paper', bevel=.0002)
    T_([(-.066, .070, 1.268), (-.062, .092, 1.290), (-.058, .078, 1.325), (-.052, .068, 1.340)], .0045, 'chest', 'red', n=6, nv=9); T_([(-.050, .070, 1.268), (-.018, .090, 1.258), (.022, .084, 1.262), (.050, .064, 1.272)], .0042, 'chest', 'cable', n=6, nv=9); T_([(-.034, .070, 1.268), (-.006, .080, 1.236), (.012, .060, 1.205)], .0042, 'chest', 'black', n=6, nv=9)
    # neck, skull
    Lt([(.074, -.026), (.078, -.018), (.078, -.004), (.070, .002), (.050, .004)], (0, -.021, 1.530), (0, .05, 1), 'chest', 'cast', n=30); C((0, -.022, 1.525), (0, -.006, 1.640), .024, 'neck', 'turned', n=14); [Lt([(.034, -.006), (.045, -.003), (.045, .003), (.034, .006)], (0, -.0205 + i * .0030, 1.546 + i * .0145), (0, .14, 1), 'neck', 'rubber2', n=20, small=i % 2 > 0) for i in range(5)]
    if 'skull' not in hide:
        L([(0, .000, 1.634, .048, .054, 2.8), (0, .000, 1.655, .060, .066, 3), (0, -.002, 1.720, .063, .072, 3), (0, -.004, 1.780, .061, .070, 3), (0, -.006, 1.812, .044, .052, 2.8)], 'head', 'cast', nu=24, nv=13); B((0, .070, 1.722), (.056, .006, .035), 'head', 'black', bevel=.004); B((0, .071, 1.659), (.036, .004, .011), 'head', 'sheet', bevel=.002); [B((-.026 + i * .0104, .0755, 1.659), (.0022, .0012, .0075), 'head', 'black', bevel=.0005, small=True) for i in range(6)]
        for s, b in ((1, 'head'), (-1, 'eyeL')): c = (s * .0285, .0755, 1.7225); Lt([(.0190, -.002), (.0215, .001), (.0215, .007), (.0195, .0095), (.0172, .0095), (.0165, .003)], c, (0, 1, 0), 'head', 'turned', n=26); Lt([(.0163, .001), (.0155, .0045), (.0100, .0080), (0, .0095)], c, (0, 1, 0), b, 'glow', n=20)
        Lt([(.026, -.006), (.026, .006), (.020, .009), (.018, .005), (0, .005)], (.062, -.008, 1.722), (1, 0, 0), 'head', 'turned', n=20, **R); T_([(.034, -.066, 1.770), (.040, -.092, 1.730), (.034, -.088, 1.670), (.022, -.062, 1.610), (.018, -.056, 1.560)], .0050, 'head', 'red', n=6, nv=12); T_([(-.034, -.066, 1.770), (-.038, -.090, 1.735), (-.032, -.088, 1.675), (-.020, -.064, 1.610), (-.016, -.056, 1.560)], .0050, 'head', 'cable', n=6, nv=12)
    # arm
    L([(.030, -.014, 1.470, .026, .026, 2.8), (.100, -.016, 1.470, .029, .029, 2.8), (.158, -.018, 1.464, .033, .035, 2.6)], 'clavR', 'cast', nu=16, nv=6, up=(0, 0, 1), **R); K.joint2(J['uarmR'], (0, 1, 0), .046, .050, 'clavR', n=24, **R)
    C(q('uarmR', u, .02), q('uarmR', u, .270), .0205, 'uarmR', 'turned', n=14, **R)
    if 'arm' not in hide: K.ram(tuple(V(q('uarmR', u, .055)) + V(.020, -.026, .020)), tuple(V(q('uarmR', u, .235)) + V(.016, -.022, .016)), .0100, 'uarmR', **R); [Lt([(.022, -.007), (.031, -.005), (.031, .005), (.022, .007)], q('uarmR', u, t), u, 'uarmR', 'cast', n=16, **R) for t in (.075, .215)]
    ax = V(.12, .92, .1).normalized(); K.joint2(J['farmR'], tuple(ax), .0385, .040, 'farmR', n=22, **R)
    C(q('farmR', f, .03), q('farmR', f, .250), .0165, 'farmR', 'turned', n=14, **R)
    if 'arm' not in hide: [Lt([(.018, -.006), (.030, -.004), (.030, .004), (.018, .006)], q('farmR', f, t), f, 'farmR', 'cast', n=16, **R) for t in (.060, .190)]
    e1 = V(UPF); e1 = (e1 - f * e1.dot(f)).normalized(); e2 = f.cross(e1)
    for i in range(3 if 'arm' not in hide else 0): o = (e1 * math.cos(i * 2.1 + .4) + e2 * math.sin(i * 2.1 + .4)) * .0225; C(tuple(V(q('farmR', f, .056)) + o), tuple(V(q('farmR', f, .196)) + o), .0052, 'farmR', 'brushed' if i else 'cu', n=8, **R)
    Lt([(.020, 0), (.030, .003), (.030, .014), (.027, .017), (.018, .018)], q('farmR', f, .214), f, 'farmR', 'cast', n=20, **R); T_([tuple(V(J['farmR']) + V(-.008, .044, .004)), tuple(V(J['farmR']) + V(-.002, .058, -.010)), tuple(V(J['farmR']) + V(.004, .058, -.026)), tuple(V(q('farmR', f, .05)) + V(.004, .042, 0)), tuple(V(q('farmR', f, .11)) + V(.0, .020, 0))], .0050, 'farmR', 'black', n=6, nv=13, **R)
    # leg
    T, N_, A = V(J['thighR']), V(J['shinR']), V(J['footR']); K.joint2(tuple(T), (1, 0, 0), .053, .046, 'thighR', n=24, **R)
    L([(*T.lerp(N_, t), a, b, 3.2) for t, a, b in ((.07, .030, .036), (.20, .034, .042), (.55, .028, .034), (.93, .026, .031))], 'thighR', 'sheet', nu=18, nv=8, **R); [L([(*T.lerp(N_, t), a, b, 3.2) for t, a, b in ((t0 - .012, .0350, .0425), (t0 + .012, .0350, .0425))], 'thighR', 'cast', nu=18, nv=3, **R) for t0 in (.26, .78)]
    K.ram(tuple(T.lerp(N_, .16) + V(0, -.054, 0)), tuple(T.lerp(N_, .90) + V(0, -.040, 0)), .0135, 'thighR', **R); T_([tuple(T.lerp(N_, .14) + V(.030, .030, 0)), tuple(T.lerp(N_, .5) + V(.036, .026, 0)), tuple(T.lerp(N_, .80) + V(.034, .024, 0)), tuple(T.lerp(N_, .90) + V(.028, .018, 0)), tuple(T.lerp(N_, .95) + V(.014, .008, 0))], .0052, 'thighR', 'red', n=6, nv=14, **R)
    K.joint2(tuple(N_), (1, 0, 0), .0465, .048, 'shinR', n=24, **R)
    C(tuple(N_.lerp(A, .05)), tuple(N_.lerp(A, .97)), .0215, 'shinR', 'turned', n=14, **R)
    if 'shin' not in hide: [Lt([(.022, -.008), (.034, -.006), (.034, .006), (.022, .008)], tuple(N_.lerp(A, t)), tuple(A - N_), 'shinR', 'cast', n=18, **R) for t in (.17, .80)]; [C(tuple(N_.lerp(A, .17) + V(x, y, 0)), tuple(N_.lerp(A, .80) + V(x, y, 0)), .0058, 'shinR', 'brushed', n=8, **R) for x, y in ((.026, .006), (-.026, .006))]; K.ram(tuple(N_.lerp(A, .22) + V(0, -.044, 0)), tuple(N_.lerp(A, .95) + V(0, -.040, 0)), .0105, 'shinR', **R)
    K.joint2(tuple(A), (1, 0, 0), .0315, .037, 'footR', n=20, **R); K.prism([(-.090, .024), (-.080, .046), (-.030, .070), (.030, .072), (.080, .040), (.132, .030), (.138, .022)], .1165 - .022, .1165 + .022, 'footR', 'cast', bevel=.004, **R)
    L([(x, y, .0115, rx, rz, p) for x, y, rx, rz, p in ((.117, -.112, .012, .006, 3), (.117, -.106, .031, .0112, 4), (.117, -.070, .041, .0115, 4), (.118, 0, .0435, .0115, 4), (.120, .070, .0490, .0115, 4), (.121, .125, .0500, .0115, 4), (.119, .160, .043, .0115, 4), (.117, .180, .028, .011, 4), (.116, .187, .010, .006, 3))], 'footR', 'rubber2', up=(0, 0, 1), nu=18, nv=12, **R)
def shoe(K, mat, side='B', nu=26, nv=18, **k):
    m = -1 if side == 'L' else 1; return K.loft([(m * x, y, z, rx, rz, p) for x, y, z, rx, rz, p in ((.117, -.106, .038, .014, .014, 2.4), (.117, -.100, .040, .030, .026, 2.8), (.117, -.070, .044, .0385, .034, 3), (.118, -.030, .046, .0405, .037, 3), (.118, .020, .045, .0425, .036, 3), (.120, .075, .038, .0475, .028, 3), (.121, .122, .032, .0480, .0215, 2.9), (.119, .155, .028, .0410, .0165, 2.6), (.117, .172, .026, .0270, .0125, 2.4), (.116, .179, .025, .010, .007, 2))], 'footL' if side == 'L' else 'footR', mat, up=(0, 0, 1), nu=nu, nv=nv, **(R if side == 'B' else {}), **k)
def claw(K):  # the grip of the working hand: a palm of sheet, three jointed fingers, a thumb
    C, B = K.cyl, K.box; C(H(-.012, 0, 0), H(.022, 0, 0), .0205, 'handR', 'turned', n=14, **R); B(H(.048, -.002, -.006), (.032, .038, .012), 'handR', 'cast', bevel=.005, rot=HR, **R); B(H(.046, -.002, -.0205), (.025, .031, .0022), 'handR', 'brushed', bevel=.001, rot=HR, **R); [K.screw(H(.046 + a, -.002 + b, -.0232), tuple(-hn), 'handR', r=.0036, **R) for a in (-.018, .018) for b in (-.024, .024)]
    for i, uy in enumerate((-.028, -.002, .024)):
        p_ = [(.082 + .034 * math.cos(math.radians(a)), .031 + .034 * math.sin(math.radians(a))) for a in (-88, -25, 42, 108)]
        for s_, (p, n_) in enumerate(zip(p_, p_[1:])): C(H(p[0], uy, p[1]), H(n_[0], uy, n_[1]), .0095 - .001 * s_, 'handR', ('sheet', 'turned', 'sheet')[s_], n=9, **R); K.lathe([(.0070, -.0100), (.0105, -.0085), (.0105, .0085), (.0070, .0100)], H(p[0], uy, p[1]), tuple(hu), 'handR', 'iron', n=10, **R)
        K.ball(H(*[(p_[-1][0]), uy, p_[-1][1]]), .0090, 'handR', 'rubber2', n=8, **R)
    C(H(.040, .034, .0), H(.056, .048, .030), .0108, 'handR', 'sheet', n=9, **R); K.ball(H(.056, .048, .030), .0112, 'handR', 'iron', n=8, **R); C(H(.056, .048, .030), H(.088, .040, .056), .0090, 'handR', 'turned', n=9, **R); K.ball(H(.088, .040, .056), .0092, 'handR', 'rubber2', n=8, **R)
# ---------------- letters drawn with one line, so that five people can write them. Points on a 4 x 6 field
AB = {'A': '00-26-40 12-32', 'C': '45-36-16-05-01-10-30-41', 'D': '00-06-26-44-42-20-00', 'E': '46-06-00-40 03-33', 'G': '45-36-16-05-01-10-30-41-43-23', 'H': '00-06 46-40 03-43', 'I': '20-26', 'K': '00-06 46-03-40', 'L': '06-00-40', 'M': '00-06-23-46-40', 'N': '00-06-40-46', 'O': '16-05-01-10-30-41-45-36-16', 'P': '00-06-36-45-44-33-03', 'R': '00-06-36-45-44-33-03 23-40', 'S': '45-36-16-05-04-13-33-42-41-30-10-01', 'T': '06-46 26-20', 'U': '06-01-10-30-41-46', 'W': '06-10-24-30-46', 'Y': '06-23-46 23-20', ',': '11-0m', '!': '26-22 20-20'}
def written(lines, seed, w=640, h=256, size=70, pen=9, slant=0., loose=.35, gap=1.32, lead=1.5):
    gap += .18; pen *= .9
    r = np.random.default_rng(seed); im = Image.new('L', (w * 2, h * 2), 0); d = ImageDraw.Draw(im); s = size * 2 / 6; n = len(lines); wide = lambda ln: sum(4 * gap * (1 if ch != ' ' else .75) * (.45 if ch in 'I,' else 1) for ch in ln); s = min(s, w * 2 * .88 / max(wide(ln) for ln in lines)); tall = min(size * 2 / 6, s * 1.5); y = h - size * (1 + (n - 1) * lead) + size * 2
    for ln in lines:
        x = w - wide(ln) * s / 2 + s * (gap - 1) * 2 + r.uniform(-s, s) * .5; dy = r.uniform(-.04, .04)
        for i, ch in enumerate(ln):
            if ch in AB:
                k = r.uniform(.90, 1.10)
                for st in AB[ch].split():
                    P = [(int(a), -1.2 if b == 'm' else int(b)) for a, b in (p for p in st.split('-'))]; P = [(a * k + r.normal(0, loose * .45), b + r.normal(0, loose * .45)) for a, b in P]
                    pts = [(x + (a - (1.1 if ch == 'I' else 0)) * s + slant * (b - 3) * s, y - b * tall + dy * (x - w)) for a, b in P]; c = cat([(*p, 0) for p in pts], 6 * len(pts)) if len(pts) > 2 and loose > .3 else [(*p, 0) for p in pts]; c = [(float(a), float(b)) for a, b, _ in c]; d.line(c, fill=255, width=round(pen * 2), joint='curve')
                    for a, b in (c[0], c[-1]): d.ellipse((a - pen, b - pen, a + pen, b + pen), fill=255)
            x += s * 4 * gap * (1 if ch != ' ' else .75) * (.45 if ch in 'I,' else 1)
        y += size * 2 * lead
    i = im.resize((w, h), Image.LANCZOS); p = f'{WORK}/w{seed}.png'; i.convert('RGB').save(p); i = D.images.load(p); i.colorspace_settings.name = 'Non-Color'; return i
