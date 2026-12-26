# What moves on the water and near it, each about its own zero: cake12 flame skiff search tern ternwing dinghy pair boat (three far hulls in one, uv.x says which). Models lw_sparts.
from lw_skit import *
r = np.random.default_rng(17); ALL = []; K_ = lambda a, b: a if not LO else b
def begin(n): M = Mesh(n); ALL.append(M); return M
# ---- a cake made in a galley: two layers that slid, icing with a knife's marks in it, drips, one candle
M = begin('cake12'); n, seg = K_(20, 7), K_(56, 14); A = np.arange(seg + 1) * 6.283185 / seg
M.lathe([(.0, -.004), (.12, -.004), (.175, .004), (.185, .012), (.178, .013), (.12, .004), (0, .004)], seg // 2 * 2, 'coat', '#7d95a0')
q = lambda a, k: .5 + .5 * math.sin(a * k + 1.3 * k); drip = lambda a: .035 + .075 * max(0, q(a, 7) * .55 + q(a, 13) * .45 - .35) * (1 + .5 * q(a, 2)) + .02 * q(a, 3)
def body(a, y): j = .010 * math.exp(-((y - .075) / .008) ** 2); R_ = .118 - .10 * max(0, y - .075) - j + .003 * math.sin(a * 5 + y * 40); return np.array((R_ * math.cos(a) + .10 * max(0, y - .07) + .004, .006 + y * (1 - .10 * math.cos(a - 2.6)), R_ * math.sin(a)))
Y = np.linspace(0, .148, K_(14, 5)); grd(M, [[body(a, y) for a in A] for y in Y], 'coat', lambda p: (p[0], 0, p[2]), '#c39a58', None, 75)
top = lambda a, u: body(a, .148) * (u, 1, u) + (.010 * (1 - u), .010 + .012 * (1 - u ** 4) + .004 * math.sin(u * 16 - a) * (1 - u) + .003 * math.sin(a * 3) * u, 0)
G = [[top(a, u) for a in A] for u in np.linspace(.0, .93, K_(12, 4))]; G += [[body(a, .148) + np.array((math.cos(a) * t, .006 - abs(t) * .4, math.sin(a) * t)) for a in A] for t in (.003, .008)]
for v in np.linspace(.08, 1, K_(9, 3)): G.append([(lambda p, a=a: p + np.array((math.cos(a), 0, math.sin(a))) * (.0085 if v < .95 else .001) * (1 - .3 * v))(body(a, .148 - drip(a) * v)) for a in A])
grd(M, G, 'coat', lambda p: (p[0], .06, p[2]) if p[1] < .150 else (0, 1, 0), '#f3f0e6', None, 80); c0, c1 = np.array((.030, .165, 0)), np.array((.0385, .282, .002)); M.cyl(c0, c1, .0058, K_(12, 5), 'coat', '#c8503c'); LO or [M.tube([c0 + (c1 - c0) * (t / 30) + .0062 * np.array((math.cos(t * .8 + s), 0, math.sin(t * .8 + s))) for t in range(31)], .0011, 4, 'coat', '#f3e8d8') for s in (0, 3.14)]; M.cyl(c1, c1 + (.0008, .014, 0), .0011, 5, 'coat', '#1a1512')
if not LO: [M.lathe([(0, 0), (.0032, .001), (.0028, .0035), (0, .0045)], 7, 'coat', ('#a83a34', '#4a7a94', '#c9963a')[i % 3], tuple(top(i * 2.39, .25 + .62 * (i * .618 % 1)) - (0, .0004, 0))) for i in range(26)]; [M.box((.13 + .018 * i, .012, .10 - .05 * i), (.009, .006, .008), 'coat', '#b98f50', .002, (i, i, 0)) for i in range(3)]
shade(M, None, K_(40, 12), .12, .42)
M = begin('flame'); M.lathe([(.0, -.036), (.006, -.031), (.0125, -.018), (.0140, -.006), (.0105, .012), (.005, .030), (.0, .044)], K_(12, 6), 'sflame', '#ffffff', (0, 0, 0), (0, 0, 0), 80)
# ---- the dinghy that one person steers: bow to -z, outboard at +z. 3.6 m over all, 1.34 wide
def shell(L0, L1, B, H, ns, nt, inset=0.):  # z L0 (bow) .. L1 (transom)
    def P(s, t, sd): f = (1 - max(0, 1 - s / .62) ** 2.3) * (1 - .14 * max(0, (s - .55) / .45)); sh = H + .15 * max(0, 1 - s / .8) ** 2; y = -.12 + (sh + .12) * t + .10 * max(0, 1 - s / .25) ** 2 * (1 - t); w = (B / 2) * max(f, .03) * (1 - (1 - t) ** 2.7) ** .55; return np.array((sd * max(0, w - inset), y + inset * (1 - t), L0 + (L1 - L0) * s - .10 * max(0, 1 - s / .2) * t))
    return P
M = begin('skiff'); P = shell(-1.78, 1.50, 1.34, .50, 0, 0); ns, nk = K_(22, 8), K_(7, 3); S_ = np.linspace(0, 1, ns); PI = shell(-1.78, 1.50, 1.34, .50, 0, 0, .022)
for sd in (-1, 1):
    for k in range(nk):  # lapped strakes, blistered paint outside, bare inside
        t0, t1 = k / nk, (k + 1) / nk + (.02 if k < nk - 1 else 0); lap = lambda t, o: [P(s, min(t, 1), sd) + np.array((sd * o, 0, 0)) for s in S_]; grd(M, [lap(t0, .012), lap((t0 + t1) / 2, .006), lap(t1, 0)], 'spaint', (sd, -.3, 0), '#a9bcb4' if k > 1 else '#7a4638', lambda p: (p[2], p[1] * 1.4), 40); lin = lambda t, o: [PI(s, min(t, 1), sd) - np.array((sd * o, 0, 0)) for s in S_]; grd(M, [lin(t0, 0), lin((t0 + t1) / 2, -.004), lin(t1, .007)], 'wood', (-sd, .5, 0), ('#8a7454', '#7c6749', '#937d5c')[k % 3], lambda p: (p[2], p[1] * 1.4 + k * .3), 40)
    E = [P(s, 1, sd) for s in S_]; [M.strut(a, b, .055, .034, 'wood', '#a88c64', K_(.006, 0)) for a, b in zip(E, E[1:])]
    if not LO:
        for s in np.linspace(.12, .95, 13): Q = [PI(s, t, sd) - np.array((sd * .010, -.004, 0)) for t in (.03, .12, .3, .55, .8, .97)]; [M.strut(a, b, .026, .016, 'wood', '#8f7855') for a, b in zip(Q, Q[1:])]
        E = [PI(s, .70, sd) - np.array((sd * .02, 0, 0)) for s in S_[2:]]; [M.strut(a, b, .018, .045, 'wood', '#9a8260') for a, b in zip(E, E[1:])]
    p = P(.50, 1, sd); M.b2((p[0] - .03, p[1], p[2] - .07), (p[0] + .03, p[1] + .05, p[2] + .07), 'wood', '#8a7050', K_(.008, 0)); LO or M.tube([(p[0], p[1] + .05, p[2]), (p[0], p[1] + .08, p[2] - .03), (p[0], p[1] + .13, p[2] - .035)], .007, 5, 'steel', GAL)
grd(M, [[(v * .55 * (.55 + .45 * t), -.10 + .60 * t, 1.50) for v in (-1, -.5, 0, .5, 1)] for t in (0, .3, .6, 1)], 'spaint', (0, 0, 1), '#a9bcb4', lambda p: (p[0], p[1])); grd(M, [[(v * .54 * (.55 + .45 * t), -.10 + .60 * t, 1.462) for v in (-1, 0, 1)] for t in (0, .5, 1)], 'wood', (0, 0, -1), '#87704f', lambda p: (p[0], p[1])); M.b2((-.56, .48, 1.45), (.56, .515, 1.515), 'wood', '#a88c64', K_(.006, 0)); M.strut((0, -.12, -1.80), (0, .69, -1.92), .05, .07, 'wood', '#8a7050', K_(.008, 0))
for i in range(K_(7, 3)): x = (i - (K_(7, 3) - 1) / 2) * K_(.125, .29); M.b2((x - K_(.056, .13), .045, -1.02 + .06 * abs(x) * 6), (x + K_(.056, .13), .062, 1.40), 'wood', ('#7d6a4e', '#8d7757', '#74624a')[i % 3], K_(.004, 0))
for z, w in ((-.78, .50), (.18, .625), (1.17, .575)): M.b2((-w, .30, z - .12), (w, .33, z + .12), 'wood', '#9c835e', K_(.007, 0)); LO or M.b2((-.018, .06, z - .03), (.018, .30, z + .03), 'wood', '#87704f', .004)
grd(M, [[(v * .30 * t, .52 + .09 * (1 - t), -1.74 + .52 * t) for v in (-1, 0, 1)] for t in (.05, .5, 1)], 'wood', (0, 1, 0), '#9c835e', lambda p: (p[2], p[0]))
Q = Mesh('q')  # the motor: clamp, leg, cowl with its cap, a tiller with a twist grip
Q.b2((-.10, -.10, -.075), (.10, .10, .05), 'coat', '#2b3033', K_(.02, 0)); LO or [Q.cyl((s * .055, -.03, -.075), (s * .055, -.03, -.125), .012, 8, 'steel', GAL) for s in (-1, 1)]; LO or [Q.strut((s * .055 - .03, -.03, -.125), (s * .055 + .03, -.03, -.125), .008, .014, 'steel', GAL) for s in (-1, 1)]; Q.strut((0, -.75, .13), (0, .06, .13), .07, .12, 'coat', '#30363a', K_(.02, 0))
prof = [(.0, 0), (.12, 0), (.155, .03), (.165, .12), (.150, .23), (.11, .29), (0, .31)]; T_ = Mesh('t'); T_.lathe(prof, K_(24, 8), 'coat', '#7e2f26', ang=55); Q.parts.setdefault('coat', []); turn(Q, T_, (0, .10, .10), (.05, 0, 0)); LO or Q.lathe([(.152, 0), (.168, .008), (.168, .022), (.152, .03)], 24, 'coat', '#d3d0c4', (0, .165, .103), (.05, 0, 0)); Q.lathe([(.05, 0), (.055, .02), (0, .03)], K_(14, 6), 'coat', '#1b1d1f', (0, .405, .115))
LO or Q.b2((-.03, .22, -.075), (.03, .25, -.055), 'coat', '#1b1d1f', .006); Q.strut((.0, .10, .0), (.02, .16, -.26), .030, .028, 'steel', '#8f979b', K_(.006, 0)); Q.cyl((.02, .16, -.26), (.03, .185, -.40), .019, K_(14, 6), 'coat', '#17191a'); LO or [Q.lathe([(.0205, 0), (.0215, .003), (.0205, .006)], 14, 'coat', '#101213', tuple(np.array((.02, .16, -.26)) + np.array((.01, .025, -.14)) * t), (-1.39, 0, 0)) for t in np.linspace(.1, .95, 9)]; turn(M, Q, (0, .53, 1.53), (0, 0, 0))
LO or M.tube(fillet([np.array(v, float) for v in ((-.05, .68, 1.50), (-.22, .50, 1.36), (-.30, .10, 1.30), (-.27, .09, 1.05))], .05, 4), .007, 6, 'coat', '#1b1d1f'); M.b2((-.42, .065, .80), (-.12, .27, 1.02), 'coat', '#8c3427', K_(.03, 0)); LO or M.lathe([(.022, 0), (.022, .03), (0, .034)], 10, 'coat', '#1b1d1f', (-.35, .27, .91))
for s, y in ((-1, .345), (1, .350)):  # oars along the thwarts
    a, b = np.array((s * .40, y + .02, 1.05)), np.array((s * .22, y + .05, -1.12)); M.cyl(a, b, .021, K_(10, 4), 'wood', '#b0956c'); M.strut(b + (b - a) * -.02, b + (b - a) * .22, .13, .016, 'wood', '#b0956c', K_(.005, 0)); LO or M.cyl(a + (b - a) * .42, a + (b - a) * .52, .025, 10, 'coat', '#4a3426')
coil(M, .05, .062, -.62, .17, 4, .012, 3); LO or M.tube([(.2, .08, -.62), (.12, .3, -1.1), (.02, .60, -1.7)], .010, 6, 'coat', ROPE); LO or (M.lathe([(.055, 0), (.055, .14), (.052, .14), (.051, .006), (0, .006)], 16, 'steel', '#a9afae', (.30, .068, .62), (0, 0, 1.3))); shade(M, None, K_(24, 8), .8, .34)
# ---- what the lights sit in: a drum with fins, a ring of bolts, a yoke. It looks to +z; the glass itself is made in moving.js
M = begin('search'); k = K_(36, 12); M.lathe([(.30, -.62), (.62, -.58), (.86, -.44), (.98, -.20), (1.0, .10), (1.0, .50)], k, 'coat', '#3c4448', rot=(P2, 0, 0), capt=False); M.lathe([(1.0, .44), (1.07, .45), (1.08, .60), (1.03, .64), (.80, .64), (.735, .60), (.72, .52)], k, 'coat', '#59625f', rot=(P2, 0, 0), capb=False, capt=False); grd(M, [[(R_ * math.cos(a), R_ * math.sin(a), z) for a in np.arange(k + 1) * 6.2832 / k] for R_, z in ((.72, .56), (.735, .60))], 'coat', (0, 0, 1), '#20262a')
if not LO:
    for a in np.arange(16) * math.pi / 8: c, s = math.cos(a), math.sin(a); M.cyl((c * .93, s * .93, .63), (c * .93, s * .93, .665), .030, 6, 'steel', '#9aa2a4')
    for i in range(7): z = -.46 + i * .085; R_ = .90 + .09 * min(1, (z + .46) / .25); M.lathe([(R_, -.012), (R_ + .10, -.010), (R_ + .10, .010), (R_, .012)], 36, 'coat', '#3c4448', (0, 0, z), (P2, 0, 0), capb=False, capt=False)
    for a in (.6, 2.54): M.strut((1.05 * math.cos(a), 1.05 * math.sin(a), .50), (1.14 * math.cos(a), 1.14 * math.sin(a), .50), .12, .16, 'steel', '#7f8789', .01)
    M.b2((-.22, -.24, -.86), (.22, .20, -.58), 'coat', '#4a5357', .03); [M.b2((-.17, -.18 + .07 * i, -.868), (.17, -.155 + .07 * i, -.855), 'coat', '#20262a', 0) for i in range(5)]; M.tube(fillet([np.array(v, float) for v in ((.1, -.2, -.8), (.1, -.7, -.95), (.25, -1.3, -.5), (.1, -1.62, 0))], .15, 4), .035, 8, 'coat', '#1b1f21'); M.b2((-.12, .95, -.1), (.12, 1.16, .1), 'steel', '#7f8789', .02)
for s in (-1, 1): M.cyl((s * .98, 0, 0), (s * 1.30, 0, 0), .13, K_(16, 6), 'steel', '#8a9294'); Q = [np.array(v, float) for v in ((s * 1.22, .16, 0), (s * 1.22, -.95, 0), (s * .80, -1.34, 0), (0, -1.38, 0))]; [M.strut(a, b, .16, .10, 'coat', '#59625f', K_(.012, 0)) for a, b in zip(Q, Q[1:])]
M.cyl((0, -1.46, 0), (0, -1.30, 0), .32, K_(20, 8), 'steel', '#7f8789'); shade(M, None, K_(24, 8), .7, .40)
# ---- a tern asleep, and one on the wing (beak to -z), about 34 cm of bird
def bird(M, wing):
    n = K_(12, 6); WH, GR, BL, RD = '#e4e8e8', '#a9b2b6', '#15171a', '#b23a24'; Z = [(-.165, .004, .012), (-.150, .024, .026), (-.125, .030, .034), (-.095, .026, .034), (-.05, .010, .048), (.01, 0, .054), (.07, .004, .046), (.13, .014, .026), (.19, .020, .008)]
    ring = lambda z, y, q: [(q * 1.02 * math.cos(a), y + q * .92 * math.sin(a), z) for a in np.arange(n + 1) * 6.2832 / n]; G = [ring(*v) for v in Z]; to = lambda p: (p[0], p[1] - .008, 0)
    for i in range(len(G) - 1):
        for j in range(n): a = (j + .5) * 6.2832 / n; up = math.sin(a); c = BL if Z[i][0] < -.10 and up > .12 else GR if up > .2 and i > 2 else WH; grd(M, [[G[i][j], G[i][j + 1]], [G[i + 1][j], G[i + 1][j + 1]]], 'splain', to, c, None, 85)
    M.lathe([(.010, 0), (.006, .025), (.0, .058)], K_(8, 4), 'splain', RD, (0, .006, -.160), (-P2 - .12, 0, 0)); [M.strut((s * .010, .016, .15), (s * .035, .016, .30), .014, .003, 'splain', WH) for s in (-1, 1)]
    for s in (-1, 1):
        W = [(.035, .020, -.055, .095), (.12, .045, -.075, .075), (.20, .050, -.060, .060), (.27, .036, -.015, .05), (.335, .018, .055, .075)] if wing else [(.030, .042, -.06, .03), (.052, .020, -.05, .10), (.048, -.002, -.02, .16), (.030, .018, .12, .245)]
        for o in (1, -1): grd(M, [[(s * x, y + o * .002, z0) for x, y, z0, z1 in W], [(s * x, y + o * .004, (z0 + z1) / 2) for x, y, z0, z1 in W], [(s * x, y, z1) for x, y, z0, z1 in W]], 'splain', (0, o, 0) if wing else (s * o, .4 * o, 0), GR if o > 0 else WH, None, 70)
        if wing: grd(M, [[(s * .295, .032, .005), (s * .37, .008, .10)], [(s * .27, .035, .05), (s * .345, .016, .115)]], 'splain', (0, 1, 0), BL)
M = begin('tern'); Q = Mesh('q'); bird(Q, False); turn(M, Q, (0, 0, 0), (0, math.pi, 0)); M = begin('ternwing'); bird(M, True)
# ---- small open boat with an engine (bow +x) and somebody in it, low and holding on
M = begin('dinghy'); Q = Mesh('q'); P = shell(-1.55, 1.42, 1.34, .42, 0, 0); PI = shell(-1.55, 1.42, 1.34, .42, 0, 0, .03); S_ = np.linspace(0, 1, K_(11, 5)); T_ = np.linspace(0, 1, K_(5, 3))
for sd in (-1, 1): grd(Q, [[P(s, t, sd) for s in S_] for t in T_], 'splain', (sd, -.3, 0), '#7f9096'); grd(Q, [[PI(s, t, sd) for s in S_] for t in T_], 'splain', (-sd, .5, 0), '#5c5a50'); E = [P(s, 1, sd) for s in S_]; [Q.strut(a, b, .05, .04, 'splain', '#3b3a36') for a, b in zip(E, E[1:])]
Q.b2((-.52, -.08, 1.38), (.52, .43, 1.43), 'splain', '#7f9096', 0); [Q.b2((-w, .24, z - .11), (w, .27, z + .11), 'splain', '#6e6350', 0) for z, w in ((-.6, .52), (.45, .60))]; Q.b2((-.10, .36, 1.40), (.10, .72, 1.66), 'splain', '#23282b', K_(.04, 0)); Q.b2((-.035, -.3, 1.48), (.035, .4, 1.58), 'splain', '#23282b', 0); Q.strut((0, .58, 1.42), (.04, .64, 1.05), .03, .03, 'splain', '#17191a'); turn(M, Q, (0, 0, 0), (0, -P2, 0)); shade(M, None, K_(16, 8), .6, .4)
M = begin('pair'); n = K_(10, 5)
def tubeR(pts, R_, c): V = [np.array(p, float) for p in pts]; [M.lathe([(a * .9, -.0), (a, .02), (b, float(np.linalg.norm(q - p)) - .02), (b * .9, float(np.linalg.norm(q - p)))], n, 'splain', c, tuple(p), rotto(q - p), 80) for p, q, a, b in zip(V, V[1:], R_, R_[1:])]
def rotto(d): d = d / np.linalg.norm(d); return (math.atan2(math.hypot(d[0], d[2]), d[1]) if 0 else math.acos(np.clip(d[1], -1, 1)), 0, 0) if abs(d[0]) < 1e-6 and d[2] >= 0 else tuple(euler(d))
def euler(d):  # some turn that takes +y to d, in the kit's order
    from scipy.optimize import minimize; f = lambda v: -float((Rm((v[0], 0, v[1])) @ np.array((0, 1., 0))) @ d); b = min((minimize(f, s, method='Nelder-Mead') for s in ((.3, .3), (-1, 1), (1.5, -1), (2.5, .2))), key=lambda o: o.fun); return (b.x[0], 0, b.x[1])
C1, C2 = '#c8932a', '#2c3338'; tubeR([(0, -.44, .06), (0, -.18, .10), (0, .12, .02), (0, .26, -.03)], [.19, .22, .20, .11], C1); M.lathe([(.0, -.13), (.08, -.11), (.118, -.02), (.112, .06), (.065, .13), (0, .15)], K_(12, 6), 'splain', C1, (0, .38, -.06), (-.35, 0, 0), 80); M.lathe([(0, -.075), (.055, -.05), (.066, .01), (.04, .06), (0, .08)], K_(9, 5), 'splain', '#9a7660', (0, .355, -.125), (-.2, 0, 0), 80)
for s in (-1, 1): tubeR([(s * .11, -.36, .02), (s * .14, -.16, -.36), (s * .13, -.52, -.40)], [.095, .080, .060], C2); tubeR([(s * .20, .16, .02), (s * .27, -.10, -.10), (s * .12, -.14, -.34)], [.075, .066, .048], C1)
M.b2((-.17, -.16, -.19), (.17, .14, -.12), 'splain', '#a5452a', K_(.04, 0)); shade(M, None, K_(16, 8), .4, .45)
# ---- the fleet far off: three hulls in one shape; the shader keeps one and drops two. uv = (which + .5, 1 where the paint is the boat's own colour, 2 where a pane is lit)
M = begin('boat')
def far(i, fn):
    Q = Mesh('q'); fn(Q)
    for m, q in Q.parts.items():
        for t in q: P_, N, U, C, ce, ao = t; k = 1. if m == 'paint' else 2. if m == 'lamp' else 0.; M.parts.setdefault('sfleet', []).append((P_, N, np.tile([i + .5, k + .5], (3, 1)), C, ce, 1.))
def hull3(Q, L_, B_, H_, bow, stern=.7, y0=-.7):
    S_ = np.linspace(0, 1, K_(9, 4)); f = lambda s: max(.02, (stern + (1 - stern) * min(1, s / .3)) * (1 - max(0, (s - .55) / .45) ** 2.2)); X = lambda s, t: -L_ / 2 + s * (L_ - .7 * (1 - t)); top = lambda s: H_ + bow * max(0, (s - .45) / .55) ** 2
    for sd in (-1, 1):
        for a, b, m, c in ((0, .52, 'coat', '#5a2a22'), (.52, .90, 'paint', '#ffffff'), (.90, 1, 'coat', '#b9b4a4')): grd(Q, [[(X(s, t), y0 + (top(s) - y0) * t, sd * B_ / 2 * f(s) * (.45 + .55 * t ** .6)) for s in S_] for t in (a, b)], m, (0, 0, sd), c, None, 80)
    grd(Q, [[(X(s, 1), top(s) - .16, v * B_ / 2 * f(s) * .97) for s in S_] for v in (-1, 1)], 'coat', (0, 1, 0), '#5c5140'); grd(Q, [[(-L_ / 2, y, v * B_ / 2 * stern * (.45 + .55 * ((y - y0) / (H_ - y0)) ** .6)) for v in (-1, 1)] for y in (y0, H_)], 'paint', (-1, 0, 0), '#ffffff')
def house(Q, x0, x1, y0, y1, w, c='#c9cbc2'):
    Q.b2((x0, y0, -w), (x1, y1, w), 'coat', c, 0); Q.b2((x0 - .1, y1, -w - .1), (x1 + .18, y1 + .07, w + .1), 'coat', '#6c706c', 0); y = y0 + (y1 - y0) * .72
    for z in ((-.55, .55) if not LO else (0,)): Q.quad((x1 + .012, y, z * w), w * K_(.75, 1.6), .34, 'lamp', [0, 0, 1, 1], (0, P2, 0), '#ffd9a0')
    for s in (-1, 1): Q.quad(((x0 + x1) / 2, y, s * (w + .012)), (x1 - x0) * .6, .32, 'lamp', [0, 0, 1, 1], (0, 0 if s > 0 else math.pi, 0), '#ffd9a0')
def trawler(Q): hull3(Q, 7.4, 2.5, .95, .75); house(Q, -2.7, -.9, .8, 2.45, .78); Q.cyl((-1.6, 2.4, 0), (-1.6, 4.6, 0), .05, K_(6, 3), 'coat', '#7a6a50'); Q.strut((-1.6, 3.2, 0), (2.0, 4.0, 0), .07, .07, 'coat', '#7a6a50'); LO or [Q.strut(a, b, .02, .02, 'coat', '#3a3d3e') for a, b in (((-1.6, 4.6, 0), (3.6, 1.7, 0)), ((-1.6, 4.6, 0), (-3.6, 1.0, 0)))]; LO or [Q.b2((x, .8, z - .3), (x + .6, 1.15, z + .3), 'coat', c, 0) for x, z, c in ((.4, .5, '#4a7a94'), (1.1, -.5, '#b2683c'), (-.5, -.3, '#59625f'))]; Q.b2((.2, .8, -.4), (1.4, 1.05, .4), 'coat', '#6e5e48', 0)
def openb(Q): hull3(Q, 6.6, 2.1, .72, .50, .86); LO or [Q.b2((x - .12, .52, -.85), (x + .12, .60, .85), 'coat', '#84704f', 0) for x in (-1.9, -.4, 1.0)]; Q.b2((-3.62, .35, -.18), (-3.15, 1.15, .18), 'coat', '#23282b', K_(.05, 0)); Q.b2((-1.9, .5, -.3), (-1.3, 1.3, .3), 'coat', '#c9cbc2', 0); Q.cyl((-1.6, 1.2, 0), (-1.6, 2.95, 0), .03, K_(6, 3), 'coat', '#7a6a50'); [Q.box((x, 1.0, z), (.36, .8, .42), 'coat', c, K_(.1, 0)) for x, z, c in ((.3, .4, '#c8932a'), (-.7, -.4, '#3d4a55'), (1.3, -.2, '#8a3a2a'))[:K_(3, 2)]]
def ferry(Q): hull3(Q, 7.8, 2.7, .85, .35, .9); house(Q, -3.0, 1.7, .7, 1.95, 1.06, '#d3d4ca'); house(Q, -2.3, -.9, 2.0, 2.75, .75, '#d3d4ca'); LO or [Q.strut((x, .9, s * 1.2), (x, 1.5, s * 1.2 * .9), .03, .03, 'coat', '#8a9294') for x in (2.1, 2.8) for s in (-1, 1)]; Q.b2((-2.75, 1.95, -.3), (-2.45, 3.0, .3), 'paint', '#ffffff', 0)
for i, f in enumerate((trawler, openb, ferry)): far(i, f)
M.ao = {m: np.ones((len(q), 3)) for m, q in M.parts.items()}
for M in ALL:
    if M.name in ('flame', 'tern', 'ternwing'): M.ao = {m: np.ones((len(q), 3)) for m, q in M.parts.items()}
out('sparts', ALL)
