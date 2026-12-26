# The great machine on the mast: body (centre at the origin, 96 sockets where moving.js puts its lenses, 8 shoulders where the arms start), three arm bones (origin at the joint, +y, stretched to length by the code), grapple (wrist at the origin, fingers along +y). Run as said in tk_kit.py
from tk_kit import *
L_ = 'lord'; DK_, MID, PALE, BLK, OIL, HOT = '#24272b', '#3d4247', '#a3a6a4', '#0e0f11', '#1a1816', '#7a4a2a'; r = np.random.default_rng(96); B = Mesh('lordbody'); hi = not LO
cl_ = lambda x: min(1, max(0, x)); R = lambda y: 1.05 + 1.25 * cl_(1 - abs(y + 2.2) / 4.2)
def R_(y):  # the shell: just under the lenses, closed to a point above and below
    if y > 2: return max(.34, 1.05 - .52 * (y - 2)) - .10
    if y < -4.6: return max(.30, R(-4.6) - .85 * (-4.6 - y) ** 1.1) - .10
    return R(y) - .10
LENS = [(i * 2.39996, -4.6 + 6.6 * i / 96) for i in range(96)]; P = lambda a, y, q: np.array([math.sin(a) * q, y, math.cos(a) * q]); wrap = lambda a: (a + math.pi) % (2 * math.pi) - math.pi
def clear(a, y, m=.30): return all(math.hypot(wrap(a - b) * R(y), (y - c)) > m for b, c in LENS)
# inner body, seen in the gaps; then armour in rings of gores with open joints between them
B.lathe([(max(.05, R_(y) - .16), y) for y in np.linspace(-6.4, 3.6, 40 if hi else 16)], 40 if hi else 16, L_, BLK, ang=70)
YS = [-6.1, -5.35, -4.55, -3.55]; YT = [-1.75, -.75, .25, 1.2, 2.05, 2.85, 3.5]
for ys, n, off in ((YS, 16, 0.), (YT, 16, 0.)):
    for j, (y0, y1) in enumerate(zip(ys[:-1], ys[1:])):
        for k in range(n):
            a0, a1 = (k + off * j) * 2 * np.pi / n, (k + 1 + off * j) * 2 * np.pi / n; g = .022 / max(.3, R_((y0 + y1) / 2)); lift = .0 if (k + j) % 2 else .035; nn = 5 if hi else 2; mm = 4 if hi else 2; t = (DK_, MID, DK_, DK_, '#2e3135')[int(r.integers(5))]
            G = [[P(a, y, R_(y) + lift) for a in np.linspace(a0 + g, a1 - g, nn)] for y in np.linspace(y0 + .02, y1 - .02, mm)]; to = lambda p: (p[0], 0, p[2]); grid(B, G, L_, t, to, ang=60)
            if hi:  # turned edges, so that a plate has a thickness
                for E_ in ([G[0], [p * np.array([.94, 1, .94]) for p in G[0]]], [G[-1], [p * np.array([.94, 1, .94]) for p in G[-1]]]): y = E_[0][0][1]; grid(B, E_, L_, PALE if r.random() < .25 else t, (0, -1 if E_[0] is G[0] else 1, 0), ang=30)
                for q in (0, -1): e = [row[q] for row in G]; c = P(a0 if q == 0 else a1, 0, 1.) ; s = np.cross((0, 1, 0), c) * (-1 if q == 0 else 1); grid(B, [e, [p * np.array([.94, 1, .94]) for p in e]], L_, t, tuple(s), ang=30)
                for a in (a0 + g * 3.2, a1 - g * 3.2):
                    for y in (y0 + .10, y1 - .10):
                        if clear(a, y, .24): p = P(a, y, R_(y) + lift); B.cyl(p, p + P(a, 0, .016), .020, 6, L_, '#6a6e70')
# sockets: a turned ring, deep collar and a dark bowl behind each lens
for a, y in LENS:
    q = R(y); n = np.array([math.sin(a) * q, -.8, math.cos(a) * q]); n /= np.linalg.norm(n); c = P(a, y, q); M = Mesh('s'); pr = [(.200, -.26), (.255, -.16), (.262, -.02), (.250, .035), (.215, .045), (.200, .012), (.178, -.004)] if hi else [(.24, -.15), (.255, .02), (.185, .0)]; M.lathe(pr, 18 if hi else 8, L_, PALE if (int(y * 7) % 5 == 0) else MID, capb=False, capt=False, ang=35); M.lathe([(.190, -.03), (.002, -.05)], 14 if hi else 6, L_, BLK, capb=False, capt=False)
    if hi: [M.box((math.cos(t) * .245, .02, math.sin(t) * .245), (.035, .05, .06), L_, '#54585b', .006, (0, -t, 0)) for t in (.5, 2.6, 4.7)]
    d = np.array(n); u = np.cross((0, 1, 0), d); u /= np.linalg.norm(u); v = np.cross(d, u); RR = np.stack([u, d, -np.cross(u, d) if 0 else np.cross(u, d)], 1)
    for m, qq in M.parts.items(): B.parts.setdefault(m, []).extend((p @ RR.T + c, N @ RR.T, U, C, RR @ e + c, o) for p, N, U, C, e, o in qq)
# ribs of the shut umbrella: eight blades from the crown to the nose, broken where they would stand before a lens
for k in range(8):
    a = (k + .5) * np.pi / 4; ys = np.linspace(-6.7, 4.1, 109); run = []
    def fin(run):
        if len(run) < 5: return
        ys_ = run if hi else run[::4] + [run[-1]]; e = min(1, len(run) / 14.); G = []
        for i, y in enumerate(ys_): t = i / (len(ys_) - 1); h = (.05 + .23 * math.sin(np.pi * cl_(t * .92 + .04)) ** .5) * e; w = .085 * (.5 + .5 * math.sin(np.pi * t) ** .5); q = R_(y) + .02; s = np.array([math.cos(a), 0, -math.sin(a)]); G.append([P(a, y, q - .05) - s * w, P(a, y, q + h * .55) - s * w * .9, P(a, y, q + h) - s * .012, P(a, y, q + h) + s * .012, P(a, y, q + h * .55) + s * w * .9, P(a, y, q - .05) + s * w])
        grid(B, G, L_, PALE if e > .7 else MID, lambda p: tuple(P(a, 0, 1.)), ang=28)
    for y in ys:
        if clear(a, y, .34) and not -3.5 < y < -1.8: run.append(y)
        else: fin(run); run = []
    fin(run)
# belt and shoulders
n = 32
B.lathe([(2.02, -3.42), (2.34, -3.34), (2.46, -3.22), (2.46, -2.98), (2.38, -2.92), (2.38, -2.62), (2.46, -2.56), (2.46, -2.34), (2.34, -2.22), (2.1, -2.12)], 64 if hi else 20, L_, MID, ang=25)
for k in range(n if hi else 0):
    a = (k + .5) * 2 * np.pi / n
    if clear(a, -3.1, .36): p = P(a, -3.1, 2.46); B.box(p + P(a, 0, .02), (.24, .18, .07), L_, DK_, .015, (0, a, 0)); [B.cyl(P(a + s * .035, -3.1, 2.5), P(a + s * .035, -3.1, 2.525), .018, 6, L_, PALE) for s in (-1, 1)]
for i in range(8):
    a = i / 8 * 2 * np.pi; Q = Mesh('q'); w = .30  # local: +z out of the body, the joint at z 1.9
    for s in (-1, 1): Q.extrude([(1.45, -.62), (2.45, -.40), (2.72, -.10), (2.72, .22), (2.45, .46), (1.45, .52)], .13, L_, (DK_, PALE)[i % 2 if 0 else 0], (s * w * 1.45, 0, 0), (0, -P2, 0), b=.03); Q.cyl((s * .30, 0, 1.9), (s * .60, 0, 1.9), .24, 20 if hi else 8, L_, '#5b5f61', .02); Q.cyl((s * .60, 0, 1.9), (s * .66, 0, 1.9), .13, 6, L_, PALE, .01); hi and [Q.cyl((s * .60, .19 * math.cos(t), 1.9 + .19 * math.sin(t)), (s * .625, .19 * math.cos(t), 1.9 + .19 * math.sin(t)), .022, 6, L_, '#8a8d8d') for t in np.linspace(0, 5.5, 8)]
    Q.cyl((-.44, 0, 1.9), (.44, 0, 1.9), .33, 24 if hi else 10, L_, '#33373a', .03); Q.b2((-.42, .44, 1.5), (.42, .54, 2.35), L_, DK_, .03)
    for s in (-1, 1): Q.cyl((s * .20, .50, 1.55), (s * .20, 1.05, 1.30), .07, 10, L_, '#4a4f52'); Q.cyl((s * .20, .50, 1.55), (s * .20, .1, 2.2), .035, 10, 'metal', '#d5d8d8')
    m = Mesh('m'); m.parts = {k_: [(p + np.array([0, -2.2, 0]), N, U, C, e + np.array([0, -2.2, 0]), o) for p, N, U, C, e, o in v] for k_, v in Q.parts.items()}; B.merge(m, (0, 0, 0), a)
# the crown: collar, lifting eye, four hydraulic lines
B.lathe([(.62, 3.35), (.70, 3.45), (.70, 3.75), (.55, 3.85), (.42, 3.86), (.42, 4.25), (.50, 4.3), (.50, 4.5), (.30, 4.62)], 28 if hi else 10, L_, MID, ang=30); B.lathe([(.16, 4.5), (.16, 5.6), (.22, 5.64), (.22, 5.8)], 14 if hi else 6, L_, PALE); [B.cyl(P(a, 3.75, .55), P(a, 5.7, .19), .045, 8, 'metal', '#c9cccc') for a in np.arange(4) * P2 + .4]
for k in range(26 if hi else 8):  # hoses over the shoulders of the crown
    a = k * 2 * np.pi / (26 if hi else 8) + r.normal(0, .05); y1 = r.uniform(.6, 2.2)
    if clear(a, y1, .2): B.tube(fillet([P(a, 3.8, .5), P(a, 3.95, .95 + r.uniform(0, .12)), P(a, 3.1, R_(3.1) + .28), P(a, y1 + .4, R_(y1 + .4) + .14), P(a + .02, y1, R_(y1) + .0)], .3, 5 if hi else 2), r.uniform(.022, .042), 7, 'rubber' if k % 4 else L_, '#ffffff' if k % 4 else HOT)
# the skirt: cables from the belt to the nose, sagging, never across a lens
for k in range(120 if hi else 26):
    a = k * 2 * np.pi / (120 if hi else 26) + r.normal(0, .03); y1 = r.uniform(-6.7, -5.9); sag = r.uniform(.10, .42); tw = r.normal(0, .10); pts = [P(a + tw * t, -3.3 + (y1 + 3.3) * t - .25 * math.sin(np.pi * t) * sag, (2.36 * (1 - t) + .34 * t) + sag * math.sin(np.pi * t) * .8 + .05) for t in np.linspace(0, 1, 11 if hi else 6)]
    if all(math.hypot(wrap(math.atan2(p[0], p[2]) - b) * R(c), p[1] - c) > .20 or np.hypot(p[0], p[2]) > R(p[1]) + .55 for p in pts for b, c in LENS if c < -2.9) or r.random() < .16: B.tube(pts, r.uniform(.014, .036), 6 if hi else 3, 'rubber' if r.random() < .72 else L_, '#ffffff' if r.random() < .8 else HOT, caps=False)
for k in range(18 if hi else 5): a = r.uniform(0, 6.28); l = r.uniform(.5, 1.8); q = r.uniform(.2, .5); B.tube([P(a, -6.1, q), P(a + .1, -6.1 - l * .5, q + .10), P(a + .2, -6.1 - l, q + .04)], r.uniform(.010, .022), 5, 'rubber', '#ffffff')  # torn ones
# the nose: iris of blades and a spike
B.lathe([(.44, -5.95), (.50, -6.1), (.50, -6.35), (.40, -6.45), (.30, -6.8), (.24, -6.84), (.06, -7.6), (.004, -7.7)], 24 if hi else 10, L_, MID, ang=30)
for k in range(9 if hi else 0): a = k * 2 * np.pi / 9; B.strut(P(a, -6.2, .56), P(a + .35, -7.05, .20), .10, .03, L_, PALE, .008, tuple(P(a, 0, 1.)))
B.bake(26 if hi else 9, 1.0, None, .22)
# ---- bones. nominal lengths 4.2, 3.6, 2.8 m, then pressed to one metre along y
S_ = [B]
for k, (rad, ln) in enumerate(((.34, 4.2), (.26, 3.6), (.20, 2.8))):
    M = Mesh(f'lordseg{k}'); q = rad; s2 = (rad - .07) / rad
    M.cyl((-q * 1.12, 0, 0), (q * 1.12, 0, 0), q * .98, 22 if hi else 8, L_, '#33373a', q * .1); [M.cyl((s * q * 1.12, 0, 0), (s * q * 1.32, 0, 0), q * .62, 18 if hi else 6, L_, PALE, q * .06) for s in (-1, 1)]; hi and [M.cyl((s * q * 1.32, 0, 0), (s * q * 1.42, 0, 0), q * .30, 6, L_, '#6d7173', .01) for s in (-1, 1)]
    n = 9 if hi else 3; T_ = np.linspace(.05, .97, n); w = lambda t: q * (1.02 - .30 * t + .16 * math.sin(np.pi * t)); O = 14 if hi else 6
    loft(M, [((0, ln * t, -q * .05), w(t) * .62, w(t) * .66, 3.2) for t in T_], L_, DK_, O, ang=50)  # spine
    for s in (-1, 1):  # armour shells left and right, open along the middle
        G = [[(s * (w(t) * (.30 + .72 * math.sin(a))), ln * t, w(t) * 1.02 * math.cos(a)) for a in np.linspace(.12, np.pi - .35, 7 if hi else 3)] for t in np.linspace(.13, .80, 6 if hi else 2)]; grid(M, G, L_, (PALE, MID)[k == 1 and s > 0], lambda p: (s, 0, p[2] * .2), ang=40)
        if hi:
            for e, sg in ((0, -1), (-1, 1)): grid(M, [G[e], [np.array(p) * np.array([.86, 1, .86]) for p in G[e]]], L_, MID, (0, sg, 0), ang=30)
            for t in (.18, .47, .75): [M.cyl((s * w(t) * (.30 + .72 * math.sin(a)), ln * t, w(t) * 1.02 * math.cos(a)), (s * (w(t) * (.30 + .72 * math.sin(a)) + .02), ln * t, w(t) * 1.02 * math.cos(a)), .020, 6, L_, '#5a5e60') for a in (.9, 1.6, 2.2)]
        M.cyl((s * q * .34, ln * .06, q * .86), (s * q * .34, ln * .50, q * .80), q * .19, 12 if hi else 5, L_, '#4c5154', .01); M.cyl((s * q * .34, ln * .50, q * .80), (s * q * .22, ln * .955, q * .52), q * .10, 10 if hi else 5, 'metal', '#dadddd')
        if hi: M.cyl((s * q * .34, ln * .49, q * .80), (s * q * .34, ln * .51, q * .80), q * .23, 14, L_, PALE, .008); [M.tube([(s * q * (.25 + .13 * j), ln * .02, -q * .9), (s * q * (.35 + .15 * j), ln * .25, -q * (1.18 - .1 * j)), (s * q * (.30 + .12 * j), ln * .6, -q * (1.02 - .08 * j)), (s * q * (.18 + .1 * j), ln * .96, -q * .74)], .012 + .006 * (j % 2), 6, 'rubber' if j != 1 else L_, '#ffffff' if j != 1 else HOT, caps=False) for j in range(4)]
    if hi: [M.b2((-q * .5, ln * t - .025, -q * 1.22), (q * .5, ln * t + .025, -q * .6), L_, MID, .01) for t in (.24, .58)]; [M.b2((-q * .10, ln * t, q * .55), (q * .10, ln * (t + .05), q * .74), L_, BLK, .005) for t in np.arange(.16, .8, .09)]
    e = q * s2; [M.b2((s * e * .98 - e * .13, ln * .90, -e * .55), (s * e * .98 + e * .13, ln * 1.0, e * .55), L_, MID, .02) for s in (-1, 1)]
    M.bake(24 if hi else 9, .7, None, .26); [M.parts.__setitem__(m, [(p / np.array([1, ln, 1]), N, U, C, c / np.array([1, ln, 1]), o) for p, N, U, C, c, o in v]) for m, v in M.parts.items()]; S_.append(M)
# ---- the hand: a wrist that turns, three fingers of three bones, each ending in a ground edge
H = Mesh('lordhand'); H.lathe([(.12, -.36), (.19, -.32), (.19, -.14), (.24, -.10), (.27, -.02), (.27, .06), (.20, .13), (.10, .16)], 24 if hi else 9, L_, MID, ang=32); H.lathe([(.205, -.27), (.225, -.25), (.225, -.20), (.205, -.18)], 24 if hi else 8, L_, PALE, capb=False, capt=False); H.lathe([(.105, .13), (.105, .20), (.085, .215), (.07, .19)], 18 if hi else 8, L_, BLK); hi and [H.cyl((math.cos(t) * .235, .0, math.sin(t) * .235), (math.cos(t) * .235, .105, math.sin(t) * .235), .017, 6, L_, '#8d9090') for t in np.arange(12) * np.pi / 6]
for k in range(3):
    F_ = Mesh('f'); p = [np.array(v) for v in ((0, .02, .22), (0, .22, .47), (0, .55, .50), (0, .88, .20))]; W = (.080, .066, .050)
    for j in range(3):
        a, b = p[j], p[j + 1]; d = b - a; l = np.linalg.norm(d); u = np.array((1., 0, 0)); n = np.cross(d / l, u); w = W[j]; F_.cyl(a - u * w * 1.25, a + u * w * 1.25, w * .95, 16 if hi else 6, L_, '#33373a', .008); F_.cyl(a - u * w * 1.45, a + u * w * 1.45, w * .45, 8, L_, PALE, .004)
        G = []
        for t, f in ((.0, .8), (.18, 1.), (.7, .82), (1., .62)) if j < 2 else ((.0, .8), (.15, 1.), (.55, .80), (.85, .42), (1.0, .06)): c = a + d * t; h = w * f; G.append([c + u * h * x + n * h * y * 1.15 for x, y in ((-.62, 1), (.62, 1), (1, .35), (1, -.55), (.3 if j == 2 else .6, -1.05), (-.3 if j == 2 else -.6, -1.05), (-1, -.55), (-1, .35), (-.62, 1))])
        grid(F_, G, L_, (PALE, DK_, '#8f8b84')[j], lambda q_, a=a, d=d, l=l: q_ - (a + d * ((q_ - a) @ d) / l ** 2), ang=32)
        if j < 2 and hi: F_.cyl(a - n * w * 1.35 + d * .10, a - n * w * 1.25 + d * .62, .018, 8, 'metal', '#dadddd'); F_.tube([a + n * w * 1.1 + u * .03, (a + b) / 2 + n * w * 1.75 + u * .03, b + n * W[j + 1] * 1.1 + u * .03], .010, 5, 'rubber', '#ffffff')
        if j == 2 and hi: [F_.b2((-w * .5, a[1] + (d * t)[1] - .01, a[2] + (d * t)[2] - .09), (w * .5, a[1] + (d * t)[1] + .01, a[2] + (d * t)[2] - .03), L_, BLK, .003) for t in (.25, .4, .55)]
    H.merge(F_, (0, 0, 0), k * 2 * np.pi / 3); H.cyl((math.sin(k * 2.0944) * .12, -.05, math.cos(k * 2.0944) * .12), (math.sin(k * 2.0944) * .40, .24, math.cos(k * 2.0944) * .40), .022, 8, 'metal', '#dadddd')
H.bake(26 if hi else 9, .5, None, .26); S_.append(H); out('lord', S_)
