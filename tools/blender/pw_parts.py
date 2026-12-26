# Chapter 14: what moves or is carried (src/level/perfect/moving.js), each round its own origin: cake cakeOpen plate hands phone ball sapling stake tram; sash (round the chest joint of the assistants).
from pw_kit import *
from mathutils.bvhtree import BVHTree
import ev_nkit as EK
S = []; hi = not LO
def begin(n): M = Mesh(n); S.append(M); return M
def soft(M, c, d, tint, b=.004, rot=(0, 0, 0), mat='soft'): return M.box(c, d, mat, tint, b if hi else 0, rot)
# ---- a white card box from the bakery, tied with ribbon, a label by hand
M = begin('cake'); W_ = '#f3ead6'; RB = '#b8462e'
soft(M, (0, .068, 0), (.290, .136, .290), W_, .004); soft(M, (0, .138, 0), (.300, .044, .300), '#f7efdd', .005); M.b2((-.1505, .114, -.1505), (.1505, .117, .1505), 'soft', '#cfc4ac', 0)
for ax in (0, 1):
    f = (lambda x, y, z: (x, y, z)) if ax else (lambda x, y, z: (z, y, x)); b = lambda p, q: M.b2(np.minimum(f(*p), f(*q)), np.maximum(f(*p), f(*q)), 'gloss', RB, 0); b((-.012, .160, -.151), (.012, .1612, .151)); [b((-.012, 0, s * .1512), (.012, .161, s * .1500)) for s in (-1, 1)]
for s in (-1, 1):  # the bow: two loops and two ends
    n = 14 if hi else 7; c = np.array([s * .042, .178, s * .012]); P = [c + (-s * .042 * math.cos(a), .017 * math.sin(a) + .004 * math.cos(a), -s * .012 * math.cos(a)) for a in np.linspace(0, 6.28318, n)]
    for sg, t in ((1, RB), (-1, '#8a3222')): MC.grid(M, [[p - (p - c) * (0 if sg > 0 else .03) + (0, 0, w) for p in P] for w in (-.012, .012)], 'gloss', t, lambda p, c=c, sg=sg: ((p[0] - c[0]) * sg, (p[1] - c[1]) * sg, 0), ang=80)
    m = 7 if hi else 4; MC.grid(M, [[(s * (.006 + .085 * i / (m - 1)) + w * .5, .1625 + .012 * abs(math.sin(i * 6. / (m - 1))), .012 + .055 * i / (m - 1) + w) for i in range(m)] for w in (-.011, .011)], 'gloss', RB, (0, 1, 0), ang=80)
bump(M, (0, .169, 0), .013, 'gloss', RB, 10, .8); pc(M, (-.082, .1606, .092), .108, 'lemon', (-P2, 0, .06), tint='#ffffff'); pc(M, (.076, .067, .1455), .092, 'bibis', (0, 0, 0))
# ---- the cake: lemon icing that ran, piped rosettes, a J, two slices gone from it and lying beside it
def slice_(M, a0, a1, at=(0, 0, 0), R=.128, H=.088, y=.0, cut=True, seg=40, lay=0.):
    Q = Mesh('q'); n = max(2, int(seg * (a1 - a0) / 6.283)); A = np.linspace(a0, a1, n + 1); IC, SP = '#f6e58c', '#e8c878'; r = rr(3)
    MC.grid(Q, [[(rr_ * math.cos(a), h, rr_ * math.sin(a)) for a in A] for rr_, h in ((R, .004), (R + .002, .02), (R + .002, H - .012), (R - .004, H - .002), (R - .012, H))], 'soft', IC, lambda p: (p[0], .3, p[2]), ang=60); MC.grid(Q, [[(rr_ * math.cos(a), H, rr_ * math.sin(a)) for a in A] for rr_ in (R - .012, R * .5, .0005)], 'gloss', '#f8ea9c', (0, 1, 0))
    if cut:
        for a, s in ((a0, -1), (a1, 1)):
            nr = (-s * math.sin(a), 0, s * math.cos(a)); g = lambda r0, r1, y0, y1, t, e=0.: MC.grid(Q, [[(q * math.cos(a) + nr[0] * e, h, q * math.sin(a) + nr[2] * e) for q in np.linspace(r0, r1, 4)] for h in (y0, y1)], 'soft', t, nr); g(0, R, .004, H, SP); [g(0, R - .002, h, h + .006, '#fbf3cf', .0006) for h in (.028, .055)]; g(0, R, H - .008, H, IC, .0006); g(R - .008, R, .004, H, IC, .0007)
    k = max(1, round((a1 - a0) / .5236))
    for i in range(k): a = a0 + (a1 - a0) * (i + .5) / k; Q.lathe([(.017, -.002), (.018, .004), (.013, .010), (.008, .014), (.001, .020)], 8 if hi else 5, 'soft', '#fdf6d8', ((R - .022) * math.cos(a), H, (R - .022) * math.sin(a)))
    turn(M, Q, (at[0], at[1] + y, at[2]), (0, 0, lay)); return Q
M = begin('cakeOpen'); M.lathe([(.06, 0), (.10, .002), (.168, .008), (.172, .012), (.166, .012), (.10, .006), (.001, .006)], 36 if hi else 16, 'gloss', '#eef0ea', (0, 0, 0)); M.lathe([(.1695, .0118), (.172, .0124), (.170, .0126)], 36 if hi else 16, 'gloss', '#7fa39a', (0, 0, 0), capb=False, capt=False); g0 = 1.05
slice_(M, g0, 6.283, (0, .009, 0)); J = [(.022, 0, -.040), (.022, 0, .018), (.014, 0, .036), (-.004, 0, .042), (-.022, 0, .032), (-.024, 0, .018)]; M.tube([(z - .030, .100, -x + .012) for x, _, z in J], .0052, 7 if hi else 4, 'soft', '#c9573c'); M.tube([(-.070, .100, .010), (-.070, .100, -.032)], .0052, 7 if hi else 4, 'soft', '#c9573c')
for i, (x, z, yaw) in enumerate(((.255, -.02, .5), (.235, .215, 1.7))):
    M.lathe([(.05, 0), (.088, .008), (.092, .011), (.08, .008), (.001, .004)], 26 if hi else 12, 'gloss', '#eef0ea', (x, 0, z)); Q = Mesh('s'); slice_(Q, -.262, .262, (0, 0, 0)); q = Mesh('t'); turn(q, Q, (0, 0, 0), (P2, 0, 0)) if i else q.merge(Q); M.merge(q, (x - .055 * math.cos(yaw), .008 + (.030 if i else 0), z + .055 * math.sin(yaw)), yaw); M.box((x + .05, .013, z + .03), (.012, .003, .11), 'metal', '#dfe2e2', 0, (0, .5, 0))
M.box((-.06, .012, .205), (.030, .003, .17), 'metal', '#dfe2e2', 0, (0, 1.1, 0)); M.box((.075, .015, .15), (.022, .014, .11), 'soft', '#6a4024', .005, (0, 1.1, 0))
M = begin('plate'); M.lathe([(.055, 0), (.062, .002), (.098, .011), (.100, .013), (.094, .012), (.060, .005), (.001, .004)], 32 if hi else 14, 'gloss', '#eef0ea'); M.lathe([(.0965, .0125), (.0995, .0134), (.098, .0136)], 32 if hi else 14, 'gloss', '#7fa39a', capb=False, capt=False); [bump(M, (.05 * math.cos(a), .0065, .05 * math.sin(a)), .0035, 'gloss', '#f8fbfb', 6, .4) for a in (.3, 1.9, 4.)]
# ---- hands. A finger is a tube through its joints, thicker at the knuckles, with a nail
SK, NL, SL, CF = '#b58d74', '#d6b4a2', '#3a4650', '#d9d2c2'
def finger(M, P, r, nail=None):
    P = np.array(P, float); t = np.linspace(0, len(P) - 1, 13 if hi else 6); X = np.array([np.interp(t, range(len(P)), P[:, k]) for k in range(3)]).T
    for _ in range(2): X[1:-1] = X[1:-1] * .5 + (X[:-2] + X[2:]) * .25
    R_ = [r * (1.06 - .26 * u + .07 * math.cos(u * 6.283 * (len(P) - 1) / 1.0)) * (1 if u < .97 else .72) for u in t / t[-1]]; SI.loft(M, [(tuple(X[i]), R_[i], R_[i] * .94) for i in range(len(X))] + [(tuple(X[-1] + (X[-1] - X[-2]) / np.linalg.norm(X[-1] - X[-2]) * r * .42), r * .30, r * .28)], 'skin', SK, 12 if hi else 6)
    if nail is not None: d = X[-1] - X[-3]; d /= np.linalg.norm(d); n = np.array(nail, float); n -= d * (n @ d); n /= np.linalg.norm(n); c = X[-1] - d * r * .35 + n * r * .70; u = np.cross(d, n); MC.grid(M, [[c + d * r * a * 1.0 + u * b * r * .62 + n * r * (.10 - .16 * b * b - .05 * a * a) for b in np.linspace(-1, 1, 5)] for a in np.linspace(-1, .9, 4)], 'skin', NL, n, ang=70)
def sleeve(M, a, b, r0, r1, seed=0):  # coat cloth in folds, cuff, a line of shirt
    a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); u = np.cross(d, (0, 1, 0)); u /= np.linalg.norm(u); v = np.cross(u, d); n, m = (26, 20) if hi else (10, 6); r = rr(seed); ph = r.uniform(0, 6.28, 4); L_ = np.linalg.norm(b - a)
    G = [[a + d * L_ * j / m + (u * math.cos(t) + v * math.sin(t)) * ((r0 + (r1 - r0) * j / m) * (1 + .045 * math.sin(j * 1.9 + 1.3 * math.sin(t + ph[0]) + ph[1]) + .03 * math.sin(j * .9 + 2 * t + ph[2]))) for t in np.linspace(0, 6.28318, n + 1)] for j in range(m + 1)]; MC.grid(M, G, 'wool', SL, lambda p: np.asarray(p) - a - d * ((np.asarray(p) - a) @ d), ang=80); M.cyl(a - d * .000, a + d * .022, r0 * 1.10, n if hi else 10, 'wool', '#33404a', bev=0); M.cyl(a - d * .014, a + d * .004, r0 * .93, n if hi else 10, 'wool', CF)
M = begin('hands')
for s in (-1, 1):
    X = lambda x, y, z: (s * x, y, z)
    X = lambda x, y, z, s=s: (s * x, y + .034, z)
    SI.loft(M, [(X(.186, .060, .158), .024, .031), (X(.180, .064, .125), .020, .038), (X(.174, .066, .088), .017, .043), (X(.170, .066, .050), .015, .041), (X(.167, .064, .030), .010, .034)], 'skin', SK, 18 if hi else 8)
    for i, (y0, l, r_) in enumerate(((.099, .082, .0098), (.078, .092, .0102), (.056, .085, .0098), (.036, .066, .0086))): finger(M, [X(.171, y0, .052), X(.172, y0 + .002, .052 - l * .38), X(.166, y0 + .001, .052 - l * .72), X(.1605, y0, .052 - l)], r_, X(1, .1, 0))
    finger(M, [X(.180, .092, .122), X(.1815, .118, .100), X(.170, .137, .082), X(.146, .1385, .070)], .0125, X(.35, 1, 0)); LO or [finger(M, [X(.1875 - .001 * i, .094 - .020 * i, .100), X(.180, .098 - .021 * i, .060)], .0042) for i in range(3)]
    SI.loft(M, [(X(.185, .061, .148), .026, .033), (X(.190, .054, .180), .024, .029), (X(.198, .040, .225), .028, .032)], 'skin', SK, 16 if hi else 8); sleeve(M, X(.193, .046, .200), X(.236, -.084, .52), .044, .066, 3 + s)
# ---- a phone in the right hand: the glass itself stays free
M = begin('phone'); M.box((0, 0, 0), (.074, .150, .009), 'gloss', '#171b20', .0035, seg=2 if hi else 1); M.box((0, 0, .0003), (.0752, .1512, .0062), 'metal', '#8f979d', .002); [M.b2((.0372, y, -.0014), (.0384, y + .014, .0014), 'metal', '#aab0b4', 0) for y in (.030, .010)]; M.cyl((-.022, .055, -.0045), (-.022, .055, -.0062), .009, 14, 'gloss', '#0c0f12')
SI.loft(M, [((.030, -.118, .034), .030, .024), ((.024, -.092, .018), .038, .020), ((.014, -.060, -.016), .042, .016), ((.006, -.030, -.024), .038, .013)], 'skin', SK, 18 if hi else 8)
finger(M, [(.044, -.088, .016), (.052, -.060, .012), (.049, -.030, .010), (.030, -.012, .0135)], .0115, (.1, .2, 1))
for i, (y, r_) in enumerate(((.018, .0094), (-.004, .0098), (-.026, .0094), (-.047, .0082))): finger(M, [(.010, y - .016, -.026), (-.026, y - .006, -.023), (-.043, y, -.008), (-.0425, y + .002, .006)], r_)
SI.loft(M, [((.030, -.114, .032), .030, .025), ((.036, -.140, .048), .027, .023), ((.046, -.185, .078), .031, .028)], 'skin', SK, 16 if hi else 8); sleeve(M, (.041, -.160, .062), (.085, -.34, .20), .040, .062, 9)
# ---- a red ball with a white band, played with for years
M = begin('ball'); n, m = (28, 18) if hi else (14, 8); f = lambda i, j: (math.sin(math.pi * j / m) * math.cos(6.28318 * i / n), math.cos(math.pi * j / m), math.sin(math.pi * j / m) * math.sin(6.28318 * i / n))
for j0, j1, t in ((0, int(m * .42), '#c8442c'), (int(m * .42), int(m * .42) + max(1, m // 6), '#efe6d2'), (int(m * .42) + max(1, m // 6), m, '#c8442c')): MC.grid(M, [[tuple(.11 * q for q in f(i, j)) for i in range(n + 1)] for j in range(j0, j1 + 1)], 'soft', t, lambda p: p, ang=80)
# ---- the young lime and its stake
M = begin('sapling'); r = rr(6); P = [(0, 0, 0), (.012, .7, .004), (-.006, 1.4, -.008), (.010, 2.1, .006), (0, 2.75, 0), (.01, 3.15, .0)]; [M.cyl(P[i], P[i + 1], .024 - .0038 * i, 8 if hi else 5, 'bark', '#7a6a54', r2=.024 - .0038 * (i + 1)) for i in range(5)]
def spray(M, p, n, s, k, roll, tint, ao, nr):
    n = n / np.linalg.norm(n); u = np.cross((0, 1, 0), n); u = u / (np.linalg.norm(u) + 1e-6); v = np.cross(n, u); a, b = u * math.cos(roll) + v * math.sin(roll), v * math.cos(roll) - u * math.sin(roll); q = PL[k]; o = s / 2; V = [p - a * o - b * o, p + a * o - b * o, p + a * o + b * o, p - a * o + b * o]; U = [(q[0], q[1]), (q[2], q[1]), (q[2], q[3]), (q[0], q[3])]; C = np.sqrt(srgb(tint)); N = np.array(nr) / np.linalg.norm(nr); M.parts.setdefault('leaf', []).extend((np.array([V[i] for i in t]), np.array([N] * 3), np.array([U[i] for i in t], float), C, p, ao) for t in ((0, 1, 2), (0, 2, 3)))
for i in range(11 if hi else 7): a = i * 2.4; y = 1.95 + .105 * i * (1 if hi else 1.5); e = np.array([math.cos(a) * .42 * (1 - .4 * (y - 1.9)), .26, math.sin(a) * .42 * (1 - .4 * (y - 1.9))]); o = np.array([0, y, 0]); M.cyl(o, o + e, .008, 5 if hi else 3, 'bark', '#7a6a54', r2=.003); [spray(M, o + e * w + r.normal(0, .05, 3), r.normal(0, 1, 3) + (0, .5, 0), r.uniform(.34, .46) * (1 if hi else 1.3), f'lime{int(r.integers(4))}', r.uniform(-.6, .6), ('#ffffff', '#f0ffd8')[i % 2], .9, e + np.array([0, .3, 0])) for w in ((.45, .75, 1.0, 1.1) if hi else (.6, 1.))]
M.lathe([(.035, 1.42), (.037, 1.44), (.035, 1.46)], 10 if hi else 6, 'rubber', '#3a3128', (0, 0, 0)); [spray(M, np.array([r.normal(0, .25), .012, r.normal(0, .25)]), np.array([0, 1, 1e-3]), .11, f'fall{i % 2}', i, '#ffe08a', 1., (0, 1, 0)) for i in range(4)]
M = begin('stake'); M.cyl((0, 0, 0), (0, 1.68, 0), .024, 9 if hi else 5, 'veneer', '#a5835a', r2=.021); M.cyl((0, 1.68, 0), (0, 1.70, 0), .021, 9 if hi else 5, 'veneer', '#c9a878', r2=.012); LO or M.tube([(-.004, 1.43, .026), (-.05, 1.44, .030), (-.09, 1.45, .012), (-.05, 1.46, -.03), (.004, 1.45, -.026)], .006, 5, 'rubber', '#3a3128')
# ---- the number nine: green below, cream above, 12.4 m, warm inside and full
M = begin('tram'); GR, CR_ = '#2f6a54', '#efe4c8'; L, HW = 6.2, 1.25; Y0, YS, YW, YR = .42, 1.42, 2.46, 2.86
doors = [(-4.5, -3.1), (-.70, .70), (3.1, 4.5)]
for s in (-1, 1):
    z = s * HW; b = lambda x0, x1, y0, y1, o0, o1, t, m='gloss', bv=.0: M.b2((x0, y0, min(s * o0, s * o1)), (x1, y1, max(s * o0, s * o1)), m, t, bv if hi else 0)
    edge = [-5.55] + [q for d in doors for q in d] + [5.55]
    for x0, x1 in zip(edge[0::2], edge[1::2]):
        b(x0, x1, Y0, YS, HW - .05, HW, GR, bv=.012); b(x0, x1, YW, YR, HW - .06, HW - .01, CR_); b(x0, x1, YS - .02, YS + .03, HW - .06, HW + .012, CR_); b(x0, x1, .86, .885, HW, HW + .006, '#d9b45a', 'metal'); b(x0, x1, .50, .515, HW, HW + .006, '#d9b45a', 'metal'); n = max(1, round((x1 - x0) / 1.2)); [b(x0 + (x1 - x0) * i / n - (.0 if i == 0 else .05), x0 + (x1 - x0) * i / n + (0 if i == n else .05), YS, YW, HW - .06, HW - .008, CR_) for i in range(n + 1)]
        M.quad(((x0 + x1) / 2, (YS + YW) / 2, s * (HW - .035)), x1 - x0, YW - YS, 'glass', [0, 0, 1, 1], (0, 0 if s > 0 else np.pi, 0), ao=1.); b(x0, x1, YW - .26, YW - .235, HW - .05, HW - .015, CR_) if hi else None
    for x0, x1 in doors:
        c = (x0 + x1) / 2; [(M.quad(((p + q) / 2, 1.62, s * (HW - .05)), q - p - .14, 1.50, 'glass', [0, 0, 1, 1], (0, 0 if s > 0 else np.pi, 0), ao=1.), [b(e0, e1, y0, y1, HW - .07, HW - .03, GR) for e0, e1, y0, y1 in ((p, p + .07, Y0, YW), (q - .07, q, Y0, YW), (p, q, Y0, .88), (p, q, YW - .10, YW))], b(p if p != x0 else q - .10, (p if p != x0 else q - .10) + .03, 1.0, 1.5, HW - .03, HW - .01, BRS, 'metal')) for p, q in ((x0, c), (c, x1))]; b(x0, x1, YW, YR, HW - .06, HW - .01, CR_); b(x0, x1, Y0 - .10, Y0, HW - .10, HW + .03, '#3a3f42', 'metal')
    pc(M, (-1.65, 1.13, s * (HW + .008)), .40, 'nine', (0, 0 if s > 0 else np.pi, 0)); pc(M, (1.65, 1.13, s * (HW + .008)), .40, 'nine', (0, 0 if s > 0 else np.pi, 0)); pc(M, (2.35 * s, 2.66, s * (HW - .002)), 1.15, 'dest', (0, 0 if s > 0 else np.pi, 0))
for e in (-1, 1):  # rounded ends in five faces
    A = np.linspace(-1, 1, 6); pts = [(e * (5.55 + .65 * math.sqrt(max(0, 1 - (a * .92) ** 2)) if abs(a) < 1 else 5.55), a * HW) for a in A]; pts[0], pts[-1] = (e * 5.55, -HW), (e * 5.55, HW)
    g = lambda y0, y1, m, t, k=1., idx=range(6): MC.grid(M, [[(pts[i][0] * k, y, pts[i][1] * k) for i in idx] for y in (y0, y1)], m, t, (e, 0, 0), ang=25)
    g(Y0, YS, 'gloss', GR); g(YW, YR, 'gloss', CR_); g(YS, YW, 'glass', '#ffffff', .995); g(YS - .02, YS + .03, 'gloss', CR_, 1.004); g(.86, .885, 'metal', '#d9b45a', 1.003); [M.b2((p[0] * .992 - .03, YS, p[1] * .985 - .03), (p[0] * .992 + .03, YW, p[1] * .985 + .03), 'gloss', CR_, 0) for p in pts]
    pc(M, (e * 6.17, 2.655, 0), .86, 'dest', (0, e * P2, 0)); pc(M, (e * 6.19, 1.20, 0), .32, 'nine', (0, e * P2, 0)); [(M.cyl((e * 6.02, .82, q), (e * 6.12, .82, q), .11, 18 if hi else 9, 'metal', '#d9dcdc'), glow(M, 'one', lambda k, q=q: k.cyl((e * 6.11, .82, q), (e * 6.125, .82, q), .085, 16 if hi else 8, 'coat', '#ffffff'), '#fff0cc')) for q in (-.72, .72)]; M.b2((e * 6.02 - .10, .30, -.95), (e * 6.02 + .10, .44, .95), 'gloss', '#24282b', .02 if hi else 0)
MC.grid(M, [[(x, y, z) for x in (-5.75, 5.75)] for y, z in ((YR, -HW), (3.0, -1.10), (3.09, -.6), (3.11, 0), (3.09, .6), (3.0, 1.10), (YR, HW))], 'gloss', '#d9d2bc', (0, 1, 0), ang=50); [MC.grid(M, [[(e * 5.75, YR, -HW), (e * 5.75, YR, HW)], [(e * 5.75, 3.10, -.6), (e * 5.75, 3.10, .6)]], 'gloss', '#d9d2bc', (e, .2, 0)) for e in (-1, 1)]; [M.b2((x - .5, 3.08, -.45), (x + .5, 3.24, .45), 'gloss', '#c9c2ac', .02 if hi else 0) for x in (-3.6, 3.6)]; M.b2((-5.7, .40, -1.2), (5.7, .46, 1.2), 'gloss', '#6a4e38', 0); M.quad((0, 2.84, 0), 11.2, 2.3, 'gloss', [0, 0, 1, 1], (P2, 0, 0), '#efe4c8')
glow(M, 'one', lambda q: [q.b2((x - 1.0, 2.80, z - .05), (x + 1.0, 2.83, z + .05), 'coat', '#ffffff', 0) for x in (-4.2, -1.4, 1.4, 4.2) for z in (-.5, .5)], '#ffd9a0'); M.tube([(-.4, 3.24, 0), (.5, 3.70, 0), (-.3, 4.15, 0)], .03, 6 if hi else 4, 'metal', '#5a6064'); M.cyl((-.3, 4.17, -.7), (-.3, 4.17, .7), .02, 6, 'metal', '#5a6064')
for x in (-3.8, 3.8):  # bogies
    M.b2((x - 1.1, .24, -.98), (x + 1.1, .40, .98), 'gloss', '#1d2022', 0)
    for q in (-.75, .75): [M.cyl((x + q, .33, s * .66), (x + q, .33, s * .80), .33, 18 if hi else 10, 'metal', '#6a7074') for s in (-1, 1)]
def rider(M, x, y, z, yaw, tint, hair, sit=True, seed=0):
    Q = Mesh('p'); n = 10 if hi else 6; SI.loft(Q, [((0, 0, .02), .17, .13), ((0, .22, 0), .165, .115), ((0, .42, 0), .205, .11), ((0, .50, 0), .13, .08), ((0, .55, 0), .055, .055)], 'soft', tint, n); SI.loft(Q, [((0, .54, -.01), .05, .05), ((0, .64, -.02), .078, .092), ((0, .74, -.01), .074, .09), ((0, .80, 0), .03, .04)], 'soft', '#94735e', n); SI.loft(Q, [((0, .66, .025), .084, .088), ((0, .76, .01), .086, .098), ((0, .82, .005), .045, .055)], 'soft', hair, n)
    if sit: [SI.loft(Q, [((s * .09, .05, 0), .075, .075), ((s * .10, .05, -.40), .06, .06), ((s * .10, -.40, -.42), .045, .05)], 'soft', '#2f363c', 6 if hi else 4) for s in (-1, 1)]
    else: [SI.loft(Q, [((s * .08, .02, 0), .085, .09), ((s * .09, -.45, 0), .06, .065), ((s * .09, -.88, 0), .045, .05)], 'soft', '#2f363c', 6 if hi else 4) for s in (-1, 1)]; SI.loft(Q, [((.20, .44, 0), .05, .05), ((.25, .72, -.05), .042, .042), ((.22, 1.02, -.05), .035, .035)], 'soft', tint, 6 if hi else 4)
    M.merge(Q, (x, y, z), yaw)
r = rr(11); T_ = ('#3f5e70', '#8a5a3a', '#6a7a4a', '#7a3830', '#c9b48c', '#4a4658', '#a8583c'); H_ = ('#2a1e16', '#6a4a2c', '#b9b4aa', '#1c1a1a', '#8a5a34')
for i, x in enumerate(np.arange(-5.1, 5.3, .86)):
    for s in (-1, 1):
        if any(a - .35 < x < b_ + .35 for a, b_ in doors): continue
        M.b2((x - .22, .84, s * .62 - .40), (x + .22, .90, s * .62 + .40), 'soft', '#7c3a30', 0); M.b2((x + .18, .88, s * .62 - .40), (x + .24, 1.42, s * .62 + .40), 'soft', '#7c3a30', 0)
        if r.random() < .72: rider(M, x, .93, s * (.62 + r.uniform(-.14, .14)), P2, T_[int(r.integers(7))], H_[int(r.integers(5))])
for x, z in ((-3.8, .1), (.2, -.2), (3.7, .15)): M.cyl((x, .46, z), (x, 2.84, z), .018, 6, 'metal', BRS); rider(M, x + .28, 1.36, z, r.uniform(0, 6), T_[int(r.integers(7))], H_[int(r.integers(5))], False)
# ---- the sash of the assistants: over the left shoulder, across to the right hip, lying on the shell
M = begin('sash'); R_, par, at = EK.rig('sentinel', 0); T = np.concatenate([P for b in ('chest', 'bib', 'spine', 'clavL', 'clavR', 'hips') for _, P, *_ in R_.get(b, ())]); BV = BVHTree.FromPolygons([tuple(v) for v in T.reshape(-1, 3)], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(T))]); c = at['chest']; tc = np.concatenate([P for _, P, *_ in R_['chest']]).reshape(-1, 3); lo_, hi_ = tc.min(0), tc.max(0); print('chest', c.round(3), lo_.round(3), hi_.round(3)); mid = np.array([0, (lo_[1] + hi_[1]) / 2 - .02, (lo_[2] + hi_[2]) / 2])
ax = np.array([math.sin(.78), math.cos(.78), 0.]); e1 = np.array([math.cos(.78), -math.sin(.78), 0.]); e2 = np.array([0, 0, -1.]); n = 72 if hi else 28; W2 = .036; rows = 5 if hi else 2; D_ = np.zeros((rows, n + 1))
for j, w in enumerate(np.linspace(-W2, W2, rows)):
    for i, a in enumerate(np.linspace(0, 6.28318, n + 1)): d = e1 * math.cos(a) + e2 * math.sin(a); o = mid + ax * w; h = BV.ray_cast(tuple(o + d * .6), tuple(-d), .6); D_[j, i] = .6 - h[3] if h[0] is not None else .10
D = D_.max(0)[:-1]; D = np.array([max(D[(i + k) % n] - .004 * abs(k) for k in (range(-4, 5) if hi else range(-1, 2))) for i in range(n)])  # cloth goes straight over hollows
for _ in range(6 if hi else 1): D = np.maximum(D, (np.roll(D, 1) + np.roll(D, -1)) / 2)
G = [[mid + ax * w - c + (e1 * math.cos(a) + e2 * math.sin(a)) * (D[i % n] + .010) for i, a in enumerate(np.linspace(0, 6.28318, n + 1))] for w in np.linspace(-W2, W2, rows)]
MC.grid(M, G, 'soft', '#f4f1ea', lambda p: np.asarray(p) + c - mid, ang=80); MC.grid(M, [[p - (np.asarray(p) + c - mid) * .012 for p in g] for g in G], 'soft', '#d9d4c8', lambda p: -(np.asarray(p) + c - mid), ang=80)
r = PC['sash']; k0, k1 = int(n * .06), int(n * .44); acc = [0.]; mj = rows // 2  # the words across the front, right way up, as long as they are
for i in range(k0, k1): acc.append(acc[-1] + np.linalg.norm(np.array(G[0][i + 1]) - np.array(G[0][i])))
Lw = 2 * W2 * .92 * (r[2] - r[0]) / (r[3] - r[1]); fr_ = min(1., acc[-1] * .95 / Lw); Lw *= fr_; m0 = (acc[-1] - Lw) / 2; V, F, U = [], [], []
for i in range(k0, k1 + 1):
    u = (acc[i - k0] - m0) / Lw
    for q_, v in ((.5 - .46 * fr_, r[1]), (.5 + .46 * fr_, r[3])): p = np.array(G[0][i]) * (1 - q_) + np.array(G[-1][i]) * q_; q = p + c - mid; V.append(p + q / np.linalg.norm(q) * .0025); U.append((r[0] + (r[2] - r[0]) * u, v))
print('sash words', round(Lw, 3), 'of', round(acc[-1], 3)); f_ = [[2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1] for j in range(k1 - k0) if 0 <= (U[2 * j][0] - r[0]) and U[2 * j + 2][0] <= r[2]]
nrm = np.cross(np.array(V[f_[0][1]]) - V[f_[0][0]], np.array(V[f_[0][3]]) - V[f_[0][0]]) @ (np.array(V[f_[0][0]]) + c - mid); f_ = f_ if nrm > 0 else [q[::-1] for q in f_]; M.add(np.array(V), f_, 'cards', '#ffffff', uv=[[U[v] for v in q] for q in f_], ang=80)
# ---- a dent in the shin of one of them: a patch on the shell whose light falls inward, with the paint gone in the crease (round the left shin joint)
M = begin('dent'); c = at['shinL']; Ts = np.concatenate([P for _, P, *_ in R_['shinL']]); BS = BVHTree.FromPolygons([tuple(v) for v in Ts.reshape(-1, 3)], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(Ts))]); lo_, hi_ = Ts.reshape(-1, 3).min(0), Ts.reshape(-1, 3).max(0); ce = np.array([(lo_[0] + hi_[0]) / 2 + .006, lo_[1] + (hi_[1] - lo_[1]) * .56]); nr, na = (7, 22) if hi else (3, 10); PT, NT, CT = [], [], []
for i in range(nr + 1):
    q = i / nr; PT.append([]); NT.append([]); CT.append([])
    for j in range(na + 1):
        a = 6.28318 * j / na; k = 1 + .16 * math.sin(3 * a + 1) + .10 * math.sin(5 * a); x, y = ce[0] + .024 * q * k * math.cos(a + .3), ce[1] + .046 * q * k * math.sin(a + .3); h = BS.ray_cast((x, y, lo_[2] - .3), (0, 0, 1), 1.); P_ = np.array(h[0]) if h[0] is not None else np.array([x, y, PT[0][0][2] + c[2] if PT[0] else lo_[2]]); PT[-1].append(P_ - c - (0, 0, .0016 * (1 - q ** 4))); n_ = np.array(h[1]) if h[0] is not None else np.array([0, 0, -1.]); n_ = n_ if n_[2] < 0 else -n_
        n_ = n_ - np.array([math.cos(a + .3), math.sin(a + .3), 0]) * 1.1 * math.sin(math.pi * min(1, q)) ; NT[-1].append(n_ / np.linalg.norm(n_)); t = np.array([.86, .86, .85]) * (1 - .55 * max(0, 1 - q * 2.6)) * (1 - .25 * (abs(math.sin(a * 2 + 1)) > .97 and q > .3)); CT[-1].append(t)
for i in range(nr):
    for j in range(na):
        for t in (((i, j), (i + 1, j), (i + 1, j + 1)), ((i, j), (i + 1, j + 1), (i, j + 1))):
            V_ = np.array([PT[a][b] for a, b in t]); 
            if np.linalg.norm(np.cross(V_[1] - V_[0], V_[2] - V_[0])) < 1e-10: continue
            M.parts.setdefault('gloss', []).append((V_, np.array([NT[a][b] for a, b in t]), V_[:, :2] * 4, np.mean([CT[a][b] for a, b in t], 0), V_.mean(0), 1.))
TO['wood'] = 'veneer'; [fixw(q) for q in S]
for q in S: shade(q, ground=-9., floor=.5, dist={'tram': 1.2}.get(q.name, .06), rays=16 if hi else 8)
NAMES.add('bark'); out('parts', S)
