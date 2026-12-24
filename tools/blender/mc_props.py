# Things that move: door leaves, lift doors, the porters, plugs, the crank, the torch.
from mc_lib import *
P = []
def new(n): m = Mesh(n); P.append(m); return m
def leaf():  # one leaf of a pair, hinge at x 0, closing towards +x. .895 wide, 2.29 high
    M = new('leaf'); M.box((.4478, 1.15, 0), (.8944, 2.28, .05), 'wood', '#8a5a36', .006)
    for e in (1, -1):
        z = e * .026; q = lambda x0, x1, y0, y1, m, t, d=.004, b=.003: M.b2((x0, y0, min(z, z + e * d)), (x1, y1, max(z, z + e * d)), m, t, b); q(.03, .865, .03, .36, 'steel', STEEL, .003); q(.70, .84, 1.0, 1.42, 'brass', BRASS, .003); q(.03, .865, .78, .98, 'dark', '#22201e', .012, .005)
        M.lathe([(.17, 0), (.20, .004), (.205, .014), (.19, .02), (.165, .016)], 26, 'brass', BRASS, (.45, 1.62, z), (e * P2, 0, 0), capb=False, capt=False); V = Mesh('v'); V.lathe([(.17, 0), (.002, .001)], 26, 'glass', '#ffffff', capb=False, capt=False); 
        M.quad((.45, 1.62, z + e * .002), .34, .34, 'glass', [0, 0, 1, 1], (0, 0 if e > 0 else np.pi, 0), ao=1.); M.lathe([(.168, 0), (.001, .0005)], 24, 'dark', '#0c1012', (.45, 1.62, z), (e * P2, 0, 0), capb=False, capt=False)
        M.tube([(.77, 1.08, z + e * .003), (.77, 1.09, z + e * .045), (.77, 1.33, z + e * .045), (.77, 1.34, z + e * .003)], .012, 8, 'brass', BRASS)
    M.b2((.880, .012, -.02), (.8996, 2.288, .02), 'dark', BLK, .002)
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
def spline(P, n):  # Catmull-Rom through rows of numbers
    P = np.asarray(P, float); m = len(P) - 1; o = []
    for t in np.linspace(0, m, n): i = min(int(t), m - 1); u = t - i; a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, m)]; o.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(o)
def sweep(M, rows, n, k, mat, tint, out, cap=True, wob=None, gauge=1.):  # rows: x y z, half width, half thickness. out(p): which way the flat side looks. Texture runs along, in metres
    R = spline(rows, n); C = R[:, :3]; T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); G, U, s, ax = [], [], 0., {}
    for i in range(n):
        N = np.array(out(C[i], i / (n - 1)), float); N -= T[i] * (N @ T[i]); N /= np.linalg.norm(N); W = np.cross(T[i], N); a, b = R[i, 3:5]; e = 1.
        if cap: e = math.sqrt(max(0, 1 - max(0, (i / (n - 1) - .86) / .14) ** 2)) if i < n - 1 else .02
        if i: s += np.linalg.norm(C[i] - C[i - 1])
        per = math.pi * (a + b) if not U else per; row, ur = [], []
        for j in range(k + 1): t = j / k * 2 * math.pi; w = 1 + (wob(i / (n - 1), t) if wob else 0); c_, s_ = math.cos(t), math.sin(t); q = C[i] + W * (math.copysign(abs(c_) ** .8, c_) * a * e * w) + N * (math.copysign(abs(s_) ** .8, s_) * b * e * w); row.append(tuple(q)); ur.append((j / k * round(per / (.0062 * gauge)), s / (.0046 * gauge)))
        G.append(row); U.append(ur)
    def to(p): d = C - np.array(p); return -d[np.argmin((d ** 2).sum(1))]
    grid(M, G, mat, tint, to, U, 80)
def mitten():  # his right hand round the torch: up from below, fingers over the top, thumb beneath. Red wool, one of a pair on a string
    M = new('mitten'); RED_ = '#8e4038'; rod = lambda p, t: (p[0] + (.012 * (1 - t) if t < .45 else 0), p[1] + (.02 if t < .3 else 0), 0) if t > .28 else (1., .12, .05); lo = LO
    sweep(M, [(.064, -.098, .094, .031, .021), (.055, -.066, .068, .036, .021), (.045, -.030, .040, .041, .0185), (.036, .006, .014, .042, .0165), (.021, .033, -.004, .041, .0150), (-.003, .0395, -.014, .040, .0145), (-.027, .027, -.021, .038, .0140), (-.0365, .002, -.025, .035, .0130), (-.029, -.017, -.026, .030, .0105)], 54 if not lo else 22, 30 if not lo else 14, 'knit', RED_, rod, wob=lambda s, t: .020 * math.sin(s * 47) * math.sin(t * 2) * (s > .45) + .035 * math.exp(-((s - .52) / .06) ** 2) * math.cos(t * 8 + 1) * (math.sin(t) > .2))
    sweep(M, [(.052, -.060, .062, .016, .015), (.036, -.047, .040, .0165, .0150), (.012, -.0385, .014, .0155, .0140), (-.012, -.0345, -.012, .0145, .0130), (-.027, -.0255, -.036, .0130, .0115), (-.031, -.018, -.050, .0105, .0095)], 34 if not lo else 14, 20 if not lo else 10, 'knit', RED_, lambda p, t: (p[0], p[1] - .004, 0))
    d = np.array([.38, -.72, .56]); d /= np.linalg.norm(d); w = np.array([.063, -.096, .092])  # the forearm goes away along d
    sweep(M, [(*(w - d * .010), .0335, .0245), (*(w + d * .012), .0315, .0240), (*(w + d * .040), .0320, .0250), (*(w + d * .066), .0345, .0275)], 26 if not lo else 10, 64 if not lo else 24, 'knit', '#773530', lambda p, t: (1., .12, .05), cap=False, wob=lambda s, t: .030 * math.cos(t * 22))  # ribbed cuff
    S = [(*(w + d * a), b, c) for a, b, c in ((.014, .0400, .0330), (.020, .0440, .0370), (.040, .0450, .0385), (.09, .0465, .0410), (.17, .050, .046), (.27, .057, .054), (.42, .066, .064))]
    sweep(M, S, 56 if not lo else 18, 40 if not lo else 16, 'gown', '#33506e', lambda p, t: (1., .12, .05), cap=False, gauge=1., wob=lambda s, t: .045 * math.sin(s * 23 + 2.2 * math.sin(t + .6)) * ss(.03, .2, s) + .020 * math.sin(s * 51 + t * 3))
    sweep(M, [(*(w + d * a), b, c) for a, b, c in ((.015, .036, .029), (.012, .0425, .0355), (.024, .0468, .0395), (.0415, .0475, .0405), (.046, .0450, .038))], 14 if not lo else 6, 40 if not lo else 16, 'gown', '#b9b4a2', lambda p, t: (1., .12, .05), cap=False)
def ss(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def scarf():  # folded in four over the rail of the bed, both fringes down. Origin: the rail
    M = new('scarf'); RED_ = '#8e4038'; r = np.random.default_rng(3); n, k = (60, 18) if not LO else (24, 7)
    for l, (h0, h1, dx) in enumerate(((-.30, -.20, 0.), (-.22, -.27, .016))):
        G, U = [], []; o = .024 + .013 * l
        for i in range(n + 1):
            s = i / n * (abs(h0) + abs(h1) + math.pi * o); row, ur = [], []
            for j in range(k + 1):
                x = (j / k - .5) * .19 + dx + .006 * math.sin(s * 14 + l); wv = .006 * math.sin(j / k * 9 + s * 9 + l * 2) * ss(.02, .15, abs(s - abs(h0)))
                if s < abs(h0): p = (x, -(abs(h0) - s), o + wv)
                elif s < abs(h0) + math.pi * o: a = (s - abs(h0)) / o; p = (x, math.sin(a) * o, math.cos(a) * o)
                else: p = (x, -(s - abs(h0) - math.pi * o), -o - wv)
                row.append(p); ur.append((j / k * 30, s / .0046))
            G.append(row); U.append(ur)
        for e in (1, -1): grid(M, G if e > 0 else [[(q[0], q[1] - (.0 if q[1] > 0 else 0), q[2] - math.copysign(.0035, q[2])) for q in R] for R in G], 'knit', RED_ if l else '#843b34', lambda p, e=e: (0, e * max(0, p[1] + .01) * 20, e * p[2]), U, 80)
        if not LO:
            for j in range(19): x = (j / 18 - .5) * .185 + dx; [M.tube([(x, h + .004, z), (x + r.uniform(-.004, .004), h - .02, z + r.uniform(-.004, .004)), (x + r.uniform(-.008, .008), h - .048, z + r.uniform(-.006, .006))], .0022, 5, 'knit', '#97463d') for h, z in ((h0, o), (h1, -o))]
leaf(); cabdoor(); porter(); plug(); crank(); wing(); tap(); torch(); mitten(); scarf(); [m.bake(26 if not LO else 12, .8, -9., .35) for m in P]; out('props', P)
