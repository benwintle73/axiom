"""House A of the suburb, realistic: gable to the street, a porch across the whole front. Measures are those of A() in sb_houses.py, so it stands where the old one stood.
run: /opt/bl/v/bin/python tools/blender/ue_home_a.py A2     -> $HOMES_WORK/A2.npz (then ue_home_out.py)"""
import sys; from ue_home_parts import *
W, D, DP, H, RISE, FL, CE = 9, 11, 2.0, 5.3, 3.5, .5, 2.9; K_ = RISE / (W / 2); OV, FR = .42, .32; E = W / 2 + OV; YE = H - OV * K_ + .16; YR = H + RISE + .16; SL = np.hypot(E, YR - YE); LR = D + 2 * FR
WINS = dict(p=[(.8, 1.15, 2.0, 2.55), (2.6, 1.15, 3.8, 2.55), (7.3, 1.35, 8.2, 2.55)], f=[(1.3, 3.5, 2.5, 4.9), (3.9, 3.5, 5.1, 4.9), (6.5, 3.5, 7.7, 4.9), (4.05, H + .75, 4.95, H + 1.75)], r=[(3.4, 1.1, 4.8, 2.4), (7.2, 1.3, 8.4, 2.4), (1.4, 3.6, 2.6, 4.8), (6.4, 3.6, 7.6, 4.8)], l=[(2.4, 1.1, 3.8, 2.4), (6.3, 1.1, 7.5, 2.4), (2.6, 3.6, 3.8, 4.8), (7.8, 3.6, 9, 4.8)], b=[(1, 1.1, 2.6, 2.4), (6.6, 1.3, 7.6, 2.4), (1.4, 3.6, 2.6, 4.8), (6, 3.6, 7.2, 4.8), (4.05, H + .75, 4.95, H + 1.75)])
DOOR = (5.7, 6.7, FL, FL + 2.1); BACK = (4.1, 5.1, .42, 2.5); GATE = (5.5, 6.9)
F = dict(f=Frame((-W / 2, 0, D / 2), (1, 0, 0), name='f'), r=Frame((W / 2, 0, D / 2), (0, 0, -1), name='r'), b=Frame((W / 2, 0, -D / 2), (-1, 0, 0), name='b'), l=Frame((-W / 2, 0, -D / 2), (0, 0, 1), name='l'), p=Frame((-W / 2, 0, D / 2 - DP), (1, 0, 0), name='p'))
OPT = dict(A2=dict(seed=11, sol=-1, tint='#e6dcc6', door='#5b2a24', numbers=('1', '9', '13'), moss=1.))
def roof_y(x, z): return YR - abs(x) * K_
def numbers(name): return {n: (lambda s: (number(s, F['p'], (DOOR[0] + DOOR[1]) / 2, DOOR[3] + .066, n), weather(s, F))[1])(Bag(5)) for n in OPT[name]['numbers']}  # one small file each: the same house stands at several addresses
def build(name):
    o = OPT[name]; s = Bag(o['seed']); rng = s.rng; sol = o['sol']; wide = lambda q, m=.055: (q[0] - m, q[1] - .02, q[2] + m, q[3] + m)
    # ---- walls: sheathing you see where a board is gone, then boards
    gab = lambda b: (max(0., (b - H) / RISE * W / 2), min(W, W - (b - H) / RISE * W / 2)) if b > H else (0., W)
    def skin(k, a0, a1, b0, b1, holes, gable=False):
        f = F[k]; s.sheet(f, a0, a1, b0, b1, -.0125, 'felt', .6, holes); 
        if gable: s.solid('felt', f([0, W, W / 2], [H, H, H + RISE], [-.0125] * 3), [(0, 1, 2)]) if not gable == 'win' else [s.solid('felt', f([gab(p)[0], gab(p)[1], gab(q)[1], gab(q)[0]], [p, p, q, q], [-.0125] * 4), [(0, 1, 2, 3)]) for p, q in ((H, H + .75), (H + 1.75, H + RISE))] + [s.solid('felt', f([gab(H + .75)[0], 4.05, 4.05, gab(H + 1.75)[0]], [H + .75, H + .75, H + 1.75, H + 1.75], [-.0125] * 4), [(0, 1, 2, 3)]), s.solid('felt', f([4.95, gab(H + .75)[1], gab(H + 1.75)[1], 4.95], [H + .75, H + .75, H + 1.75, H + 1.75], [-.0125] * 4), [(0, 1, 2, 3)])]
    doorhole = (DOOR[0] - .055, DOOR[2] - .1, DOOR[1] + .055, DOOR[3] + .055); backhole = (BACK[0] - .055, BACK[2] - .1, BACK[1] + .055, BACK[3] + .055); C = .098  # corner boards take 10 cm
    low = lambda k: [q for q in WINS[k] if q[3] < 2.8]; high = lambda k: [q for q in WINS[k] if q[1] > 2.8]
    skin('p', 0, W, FL - .1, CE, [q for q in WINS['p']] + [(DOOR[0], 0, DOOR[1], DOOR[3])]); siding(s, F['p'], FL + .10, CE - .10, .02, W - .02, [wide(q) for q in WINS['p']] + [doorhole], loose=[(3, 8.7, .006, 1)])
    skin('f', 0, W, 2.80, H, high('f')[:3], 'win'); siding(s, F['f'], 2.95, H - .09, C, W - C, [wide(q) for q in WINS['f']], loose=[(9, 8.2, .035, 1), (4, 6.2, .012, -1)]); siding(s, F['f'], H + .06, H + RISE - .02, 0, W, [wide(WINS['f'][3])], ends=lambda b: (gab(b)[0] - .10, gab(b)[1] + .10))
    skin('b', 0, W, .44, H, [q for q in WINS['b'][:4]] + [(BACK[0], 0, BACK[1], BACK[3])], 'win'); siding(s, F['b'], .53, H - .09, C, W - C, [wide(q) for q in WINS['b']] + [backhole], gone=[(1, 2, 7.6, 9)], loose=[(6, 7.4, .009, 1), (19, 5.0, .04, 1)]); siding(s, F['b'], H + .06, H + RISE - .02, 0, W, [wide(WINS['b'][4])], ends=lambda b: (gab(b)[0] - .10, gab(b)[1] + .10))
    skin('r', DP, D, .44, CE, low('r')); skin('r', 0, D, CE - .1, H + .05, high('r')); skin('l', 0, D - DP, .44, CE, low('l')); skin('l', 0, D, CE - .1, H + .05, high('l'))
    siding(s, F['r'], .53, 2.87, DP + C, D - C, [wide(q) for q in WINS['r']], loose=[(8, 5.6, .009, 1)]); siding(s, F['r'], 2.87, H + .02, C, D - C, [wide(q) for q in WINS['r']]); siding(s, F['l'], .53, 2.87, C, D - DP - C, [wide(q) for q in WINS['l']], gone=[(2, 3, 4.2, 6.0), (0, 1, 1.2, 3.)], loose=[(3, 5.0, .009, 1), (15, 2.2, .03, -1)]); siding(s, F['l'], 2.87, H + .02, C, D - C, [wide(q) for q in WINS['l']], loose=[(12, 5.9, .03, 1)])
    # corner boards, belts, frieze
    k = dict(bev=.004, step=.3, wob=.002); T = .0195
    for w, a, y0, y1 in (('f', 0, 2.70, H + .02), ('f', W - .11, 2.70, H + .02), ('r', 0, 2.70, H - .05), ('r', D - .11, .50, H - .05), ('b', 0, .5, H + .02), ('b', W - .11, .5, H + .02), ('l', 0, .5, H - .05), ('l', D - .11, 2.70, H - .05), ('r', DP, .5, 2.88), ('l', D - DP - .11, .5, 2.88), ('p', .0, FL, CE), ('p', W - .09, FL, CE)): s.box(F[w], a - (T if a == 0 and w in 'fb' else 0), a + .11 + (T if a > 1 and w in 'fb' else 0), y0, y1, -.012, T, 'trim', axis='b', wall=w, dmg=.06, **k)
    for w in 'fb': s.box(F[w], -T, W + T, H - .09, H + .06, -.012, .027, 'trim', wall=w, **k); s.box(F[w], -T, W + T, H + .06, H + .078, -.012, .042, 'trim', wall=w, **k)
    for w, a0, a1 in (('b', -T, BACK[0] - .11), ('b', BACK[1] + .11, W + T), ('r', DP - .01, D + T), ('l', -T, D - DP + .01)): s.box(F[w], a0, a1, .435, .525, -.012, .0185, 'trim', wall=w, dmg=.2, **k); s.solid('flash', F[w]([a0, a1, a1, a0], [.527] * 4, [.0195, .0195, -.01, -.01]), [(0, 1, 2, 3)])
    s.box(F['p'], .09, DOOR[0] - .11, FL, FL + .105, -.012, .018, 'trim', wall='p', dmg=.25, **k); s.box(F['p'], DOOR[1] + .11, W - .09, FL, FL + .105, -.012, .018, 'trim', wall='p', dmg=.25, **k); s.box(F['p'], .02, W - .02, CE - .11, CE, -.012, .016, 'trim', wall='p', **k)
    # ---- foundation: poured concrete with board marks, crawl vents, a skirt of slats under the porch
    for w, a0, a1 in (('r', DP, D), ('b', 0, W), ('l', 0, D - DP)):
        cs = {'r': [3.0, 6.1, 9.6], 'b': [1.8, 7.4], 'l': [1.4, 4.9, 8.2]}[w]; conc(s, F[w], a0, a1, -.25, .44, -.2, -.004, step=.22, wob=.004); [crawlvent(s, F[w], c, .20, broken=(w, c) == ('l', 4.9)) for c in cs]
    # ---- porch: floor of painted boards running out from the house, stairs let into it so that nothing stands before the old edge
    f = F['f']; zi = D / 2 - DP; g0, g1 = GATE; sx0, sx1 = g0 + .115, g1 - .115; dk = Frame((-W / 2, FL, D / 2), (1, 0, 0), (0, 0, -1)); n = int(round(W / .1)); bw = W / n; stair = .60
    for i in range(n):
        a = i * bw; m = a + bw / 2; q = rng.normal(0, .0012); st = stair if sx0 < m < sx1 else -.012; cup = rng.normal(0, .001); s.box(dk, a + .0018, a + bw - .0018, st, DP - .003, -.028, -.002 + q, 'deck', axis='b', bev=.003, step=.22, wob=.0016, dmg=.18 + .25 * ss(1.4, .1, abs(m - 6.2)) + rng.normal(0, .08) + (.3 if st > 0 else 0), dirt=.1, zone='out'); [s.lathe('nail', [(.0042, 0), (.0035, .0008), (0, .001)], dk(m + e, y, -.0026 + q), dk.n, 6, dmg=.6) for y in (.06, .7, 1.3, 1.92) for e in (-.028, .028) if y > st]
    for y in (.1, .7, 1.3, 1.9): s.box(dk, .04, W - .04, y - .02, y + .02, -.18, -.029, 'wood', step=.8) if y > stair else [s.box(dk, *q, y - .02, y + .02, -.18, -.029, 'wood', step=.8) for q in ((.04, sx0), (sx1, W - .04))]
    for a0, a1 in ((0, sx0), (sx1, W)): s.box(f, a0, a1, FL - .19, FL - .032, -.055, -.022, 'trim', wall='f', dmg=.15, **k)
    x = .03
    while x < W - .03:  # skirt slats, a few gone or loose
        w = .088
        if not (sx0 - .10 < x < sx1 + .01):
            r = rng.random()
            if r > .045: G = f.at(x + w / 2, FL - .19, -.045).turn(rng.normal(0, .5) if r > .10 else rng.uniform(-9, 9), 'n'); s.box(G, -w / 2, w / 2, -FL + .20 + rng.uniform(0, .03), 0, -.018, 0, 'trim', axis='b', bev=.002, dmg=.3, dirt=.25)
        x += w + .022
    s.box(f, 0, sx0, .015, .06, -.066, -.046, 'wood'); s.box(f, sx1, W, .015, .06, -.066, -.046, 'wood'); s.sheet(f, 0, W, -.2, FL - .03, -.62, 'dark'); s.sheet(f, 0, W, .0, .01, -.62, 'dark')
    for w in 'rl': G = F[w]; a0, a1 = (0, DP) if w == 'r' else (D - DP, D); s.box(G, a0, a1, FL - .19, FL - .032, -.03, -.004, 'trim', wall=w, dmg=.15, **k); [s.box(G, x, x + .088, .02 + rng.uniform(0, .03), FL - .19, -.030, -.012, 'trim', axis='b', bev=.002, dmg=.3, dirt=.25) for x in np.arange(a0 + .02, a1 - .08, .11)]
    for a in (sx0 - .035, sx1): s.box(f, a, a + .035, -.05, FL - .032, -stair - .02, -.012, 'trim', axis='b', dmg=.3)
    for i in range(2):  # two steps: 28 cm deep, 17 high
        y = FL / 3 * (i + 1); d1 = -.012 - i * .28; s.box(f, sx0, sx1, y - FL / 3 - (.05 if i == 0 else 0), y - .036, d1 - .055, d1 - .035, 'trim', dmg=.4, dirt=.2); [s.box(f, sx0 + .001, sx1 - .001, y - .036, y - rng.uniform(0, .002), d1 - .143 * (j + 1) + .003, d1 - .143 * j, 'deck', step=.2, wob=.002, bev=.006, dmg=.5, dirt=.2) for j in range(2)]
    s.box(f, sx0, sx1, FL / 3 * 2 - .01, FL - .030, -stair - .02, -stair - .002, 'trim', dmg=.4, dirt=.2)
    P = [.075, g0, g1, W - .075]  # posts with base and cap mouldings
    def post(G, a, y0, y1, w=.15): h = w / 2; s.box(G, a - h, a + h, y0, y1, -w, 0, 'trim', axis='b', step=.25, bev=.005, wall='f', dmg=.05); [s.box(G, a - h - e, a + h + e, p, q, -w - e, e, 'trim', bev=.004, dmg=dm) for p, q, e, dm in ((y0, y0 + .135, .016, .3), (y0 + .135, y0 + .155, .008, .3), (y1 - .30, y1 - .28, .010, 0), (y1 - .08, y1 - .035, .012, 0), (y1 - .035, y1, .022, 0))]
    [post(f, a, FL, CE - .24) for a in P]; [s.box(f, a - .07, a + .07, -.1, FL - .03, -.145, -.012, 'concrete', axis='b') for a in P]
    s.box(f, 0, W, CE - .24, CE - .04, -.16, -.004, 'trim', step=.3, bev=.006, bend=(-.010, 0), wall='f', dmg=.04); s.box(f, -T, W + T, CE - .05, CE + .055, -.02, .0175, 'trim', wall='f', **k)
    for w in 'rl': a0, a1 = (.0, DP) if w == 'r' else (D - DP, D); s.box(F[w], a0, a1, CE - .24, CE - .04, -.16, -.004, 'trim', step=.3, bev=.006, wall=w); s.box(F[w], a0 + (0 if w == 'r' else -.0), a1, CE - .05, CE + .055, -.02, .0175, 'trim', wall=w, **k)
    cl = Frame((-W / 2, CE + .008, zi), (1, 0, 0), (0, 0, 1)); m = int((DP - .12) / .085); [s.box(cl, .14, W - .14, i * .085 + .0012, (i + 1) * .085 - .0012, 0 + rng.normal(0, .0006), .014, 'ceilpaint', bev=.003, step=.35, dmg=.04 + .5 * max(0, noise([[i * .3, 1, 2]], 1, 5)[0] - .6), zone='out') for i in range(m)]; s.box(cl, .14, W - .14, 0, .03, -.03, 0, 'trim')
    def rail(G, a0, a1, y, h=.86, d=-.075, gone=()):
        s.box(G, a0, a1, y + h - .042, y + h, d - .047, d + .047, 'trim', bev=.009, bend=(-.004, 0), step=.2, dmg=.22); s.box(G, a0, a1, y + h - .082, y + h - .042, d - .019, d + .019, 'trim', step=.3); s.box(G, a0, a1, y + .085, y + .125, d - .022, d + .022, 'trim', step=.3, dmg=.15); n = max(1, round((a1 - a0) / .118))
        for i in range(1, n):
            x = a0 + (a1 - a0) * i / n
            if i in gone: continue
            q = G.at(x, y + .125, d).turn(rng.normal(0, .35), 'n'); s.box(q, -.0165, .0165, 0, h - .207, -.0165, .0165, 'trim', axis='b', bev=.003, step=.3, dmg=.08)
    rail(f, P[0] + .075, P[1] - .075, FL, gone=(27,)); rail(f, P[2] + .075, P[3] - .075, FL); rail(F['r'], .15, DP - .01, FL); rail(F['l'], D - DP + .01, D - .15, FL, gone=(6,))
    # the gate: pickets on two rails, a Z brace, hinges and a latch; it has dropped a little on the latch side
    G = f.at(P[1] + .080, 0, -.012).turn(-.7, 'n'); gw = P[2] - P[1] - .165; [s.box(G, .01, gw, y - .035, y + .035, -.050, -.026, 'trim', dmg=.25) for y in (.36, 1.02)]; L = np.hypot(gw, .62); B = G.at(.02, .37, -.052).turn(np.degrees(np.arctan2(.62, gw - .04)), 'n'); s.box(B, 0, L - .08, -.03, .03, -.020, 0, 'trim', dmg=.25); nn = 12
    for i in range(nn): x = .012 + i * (gw - .012) / nn; w = (gw - .012) / nn - .024; y1 = 1.19 + rng.normal(0, .004); s.box(G, x, x + w, .20, y1, -.026, -.007, 'trim', axis='b', bev=.004, dmg=.3 + rng.normal(0, .08))
    for y in (.36, 1.02): s.box(G, -.03, .20, y - .016, y + .016, -.007, -.004, 'iron', bev=.001, dmg=.6); s.lathe('iron', [(.008, -.022), (.008, .022)], G(-.008, y, .001), G.v, 8, dmg=.6)
    s.box(G, gw - .10, gw + .05, 1.005, 1.03, -.006, .004, 'iron', bev=.002, dmg=.5); s.tube('iron', G([gw - .06, gw - .06, gw - .02, gw - .02], [1.0, .95, .95, 1.0], [0, .02, .02, 0]), .0035, 6, dmg=.5); s.box(f, g0 + .085, g1 - .085, .02, .195, -.03, -.005, 'wood', dmg=.3)  # and the flood board
    # ---- windows and doors
    B2 = {'top': [None, None], 'low': [(.62, .55), (.30, .42)]}; hang = dict(p=['curtain+sheer', 'fallen', 'blind:1:48'], f=['curtain:.3:.34+sheer', 'blind:.45:20', 'shut', ''], r=['sheer', 'blind:.7:12', 'curtain', 'blind:1:62'], l=['curtain:.2:.42', 'curtain+sheer', 'blind:1:55', 'curtain:.45:.2'], b=['blind:.35:30', '', 'shut', 'curtain', ''])
    for w in 'pfrlb':
        for i, q in enumerate(WINS[w]): attic = q[1] > H; b = {('p', 1): B2}.get((w, i)); window(s, F[w], *q, hang=hang[w][i], bars=1, scr=(w, i) not in (('p', 1), ('f', 3), ('b', 4)), torn=.45 if (w, i) == ('p', 0) else .3 if (w, i) == ('r', 0) else 0, broken=b, open_=.16 if (w, i) == ('r', 3) else 0, sillrun=.5 if w == 'p' else 1.1)
    door(s, F['p'], *DOOR); door(s, F['b'], BACK[0], BACK[1], BACK[2], BACK[3], wall='b'); s.box(F['b'], BACK[0] - .12, BACK[1] + .12, -.1, .40, -.18, .012, 'concrete')
    mat = Frame((1.7, FL, zi + .42), (1, 0, 0), (0, 0, -1)).turn(4, 'n'); s.box(mat, -.38, .38, -.23, .23, .0, .013, 'coir', bev=.004, step=.08, wob=.004, dirt=.5)
    lamp(s, F['p'], 5.38, 2.32); mailbox(s, F['p'], 7.0, 1.12); s.box(F['p'], 6.94 - .012, 6.94 + .012, 1.62, 1.68, .008, .020, 'plastic', bev=.003) if 0 else s.box(F['p'], 5.50, 5.525, 1.50, 1.565, .022, .032, 'plastic', bev=.003); s.lathe('brass', [(.007, 0), (.007, .003), (.004, .005), (.0, .005)], F['p'](5.5125, 1.532, .032), F['p'].n, 12)
    leaves(s, dk, .2, W - .2, .1, DP - .08, 0, 170, 1.); leaves(s, dk, 7.4, W - .1, 1.0, DP - .05, 0, 70, .6); leaves(s, dk, .15, 1.2, .9, DP - .05, 0, 60, .6)
    # ---- services, on the shady side and the back
    meter(s, F['r'], 2.62, 1.52, 4.98); gasmeter(s, F['r'], 5.75, .66); tap(s, F['r'], 6.55, .78); dryervent(s, F['l'], 1.45, 1.35); s.tube('dark', F['b']([8.6, 8.6, 8.55, 8.2, 7.9, 7.85], [H - .2, 3.2, 2.95, 2.9, 2.75, 2.6], [.016] * 5 + [-.03]), .0042, 6); s.box(F['b'], 8.45, 8.75, 1.45, 1.80, .012, .09, 'plastic', bev=.006, dirt=.2); s.tube('dark', F['b']([8.6] * 3, [1.8, 2.4, H - .2], [.022, .018, .018]), .005, 6)
    # ---- roof: a deck that has sagged between its rafters, shingles, ridge caps, edges, soffits
    S = 1 if o['moss'] else 0; q_ = SL / 43
    def sagf(a, b): return -.016 * np.sin(np.pi * np.clip(b / SL, 0, 1)) * (.35 + .65 * np.sin(np.pi * np.clip(a / LR, 0, 1))) + (noise(np.c_[np.ravel(a) * 1.64, np.ravel(b) * .45, np.zeros(np.size(a)) + 3], 1, 31) - .5).reshape(np.shape(a)) * .009
    R = {1: Frame((E, YE, D / 2 + FR), (0, 0, -1), (-E, YR - YE, 0)), -1: Frame((-E, YE, -D / 2 - FR), (0, 0, 1), (E, YR - YE, 0))}; holes = {1: [(1.5, 1.0, .55, .32), (1.95, 1.42, .28, .16), (9.7, 2.6, .5, .2), (6.3, 2.2, .16, .1)], -1: [(10.4, 1.2, .55, .28), (10.9, 4.6, .32, .15), (.55, 3.3, .4, .22)]}
    cz = -2.2; cx = -1.4 * sol; chs = int(np.sign(cx)); ca = (D / 2 + FR - cz) if chs > 0 else (cz + D / 2 + FR); cb = (E - abs(cx)) / E * SL; cw, cd = .36, .36 * SL / E
    for sg in (1, -1):
        H_ = holes[sg]; sd = 'n' if sg == 1 else 's'; r = R[sg]
        def gone(a, b): return any(((a - p) / (w * (1 + .6 * (noise([[a * 3, b * 3, 1]], 1, 9)[0] - .5)))) ** 2 + ((b - q) / h) ** 2 < 1 for p, q, w, h in H_) or (sg == chs and abs(a - ca) < cw and abs(b - cb) < cd)
        ab = np.stack(np.meshgrid(np.linspace(0, LR, 41), np.linspace(0, SL, 21), indexing='ij'), -1).reshape(-1, 2); i = (np.arange(40)[:, None] * 21 + np.arange(20)).ravel(); s.add('felt', r(ab[:, 0], ab[:, 1], -.007 + sagf(ab[:, 0], ab[:, 1])), np.concatenate([np.c_[i, i + 21, i + 22], np.c_[i, i + 22, i + 1]]), ab, zone='roof' + sd, dirt=.2)
        shingles(s, r, LR, SL - .012, sagf, gone, sd)
        for p, q, w, h in H_:  # torn stubs, bare boards and nails where the wind took the tabs
            if w > .3: s.box(r, p - w * .45, p + w * .30, q - h * .5, q - h * .5 + .135, -.012, -.0045, 'wood', dmg=.2); [s.lathe('nail', [(.005, 0), (.0045, .001), (0, .0014)], r(p + rng.uniform(-w, w) * .8, q + rng.uniform(-h, h) * .7, -.004), r.n, 6, dmg=.9) for _ in range(int(w * 26))]
            for _ in range(int(w * 9)): t = rng.uniform(0, 6.28); g = r.at(p + np.cos(t) * w * .9, q + np.sin(t) * h * .85, .004).turn(rng.uniform(-60, 60), 'n').turn(rng.uniform(2, 14), 'a'); s.box(g, 0, rng.uniform(.05, .16), 0, rng.uniform(.03, .1), 0, .004, 'shingle', bev=0, zone='roof' + sd, var=rng.random())
        # soffit boards under the overhang, with a vent strip, and under the rakes
        th = -.135; [s.box(r, .035, LR - .035, y0 + .002, y1 - .002, th - .012, th, 'trim', step=.5, bev=.003, dmg=.05, zone='out') for y0, y1 in ((.02, .17), (.27, .42), (.42, .56))]; s.sheet(r, .035, LR - .035, .16, .28, th - .001, 'dark', back=True, step=9)
        for a in np.arange(.04, LR - .1, .8): b_ = min(a + .8, LR - .04); [s.box(r, a, b_, y, y + .010, th - .012, th - .008, 'metal', bev=0, step=1, dirt=.3) for y in np.arange(.175, .268, .0165)]; s.box(r, a, a + .03, .17, .27, th - .013, th - .002, 'trim')
        for a0, a1 in ((.03, FR - .0), (LR - FR, LR - .03)): [s.box(r, a0, a1, y, y + .1185, th - .012 + rng.normal(0, .0008), th, 'trim', bev=.003, step=.2, dmg=.05, zone='out') for y in np.arange(.56, SL - .12, .12)]
        # barge boards, fascia, drip edges
        for a0, a1, dd in ((-.001, .034, -1), (LR - .034, LR + .001, 1)): s.box(r, a0, a1, -.02, SL + .02, -.175, -.012, 'trim', axis='b', step=.3, bev=.004, bend=(.004, -.010), dmg=.18, zone='out'); s.box(r, a0 - .016 * (dd < 0), a1 + .016 * (dd > 0), -.02, SL + .01, -.052, -.012, 'trim', axis='b', step=.3, bev=.004, bend=(.0, -.010), dmg=.18, zone='out'); x0, x1 = (-.022, .055) if dd < 0 else (LR - .055, LR + .022); s.box(r, x0, x1, -.01, SL, -.012, -.0098, 'flash', axis='b', step=.6, bev=0, bend=(0, -.010)); e = x0 if dd < 0 else x1 - .0016; s.box(r, e, e + .0016, -.01, SL, -.045, -.0105, 'flash', axis='b', step=.6, bev=0, bend=(0, -.010))
        fc = Frame((E * sg, YE - .012, 0), (0, 0, -sg)); s.box(fc, -LR / 2 + .02, LR / 2 - .02, -.165, .0, -.026, -.002, 'trim', step=.3, bev=.004, wob=.004, dmg=.15, zone='out'); s.box(fc, -LR / 2, LR / 2, -.055, .002, -.001, .001, 'flash', bev=0, step=1)
    # ridge caps, each over the last, starting from the back
    n = int(LR / .145); ridge = lambda z: YR + float(sagf(np.array([LR / 2 - z]), np.array([SL]))[0]) * .5 - .010 * np.sin(np.pi * (z + LR / 2) / LR)
    for i in range(n):
        z0 = -LR / 2 - .008 + i * LR / n; ln = .30; v = np.clip(rng.normal(.45, .2), 0, 1); w = .145 + rng.normal(0, .004); cu = rng.exponential(.0018); z = np.array([z0 + LR / n + .012, z0 + LR / n + .004, z0 - .02, z0 - .13]) if 0 else np.array([z0 + .155, z0 + .10, z0, z0 - .12]); lift = np.array([.0135 + cu, .0125, .010, .006]); ang = np.array([-1, -.98, -.5, -.12, 0, .12, .5, .98, 1]); V = []; uv = []
        for zz, up in zip(z, lift):
            for t in ang: d = abs(t) * w; V.append((np.sign(t) * d * E / SL, min(ridge(zz), YR) - d * K_ * E / SL + up * SL / E - .012 * np.exp(-(d / .02) ** 2) + (cu * abs(t) if up > .012 else 0), zz)); uv.append((t * w, zz))
        V = np.array(V).reshape(4, 9, 3); s.grid('shingle', V, np.array(uv) + s.r(0, 9), zone='roofn', var=v, h=np.repeat([0, .3, .8, 1], 9)); e = V[0]; q = np.r_[e - (0, .005, 0), e]; i_ = np.arange(8); s.add('shingle', q, np.concatenate([np.c_[i_, i_ + 1, i_ + 10], np.c_[i_, i_ + 10, i_ + 9]]), np.c_[q[:, 0], q[:, 1]], v, .1, .2, zone='roofn')
    # what stands on it
    chimney(s, cx, cz, 6.6, 9.3, roof=roof_y); a1, a2, b1, b2 = .12 * LR, .88 * LR, .2 * SL, .86 * SL; solar(s, R[sol], a1, a2, b1, b2, 5, 4, bad={(4, 3): -1.4}); s.tube('steel', R[sol]([a2 + .02, a2 + .10, a2 + .10], [b1 + .1, b1 + .1, .05], [.05, .03, .03]), .0125, 8, zone='roof')
    o_ = -sol; pt = lambda sg, z, x: A(x * sg, roof_y(x, z), z); pipevent(s, pt(o_, -4.1, 2.3), .040, .34, n=R[o_].n); pipevent(s, pt(o_, .6, 2.9), .030, .28, n=R[o_].n); zb = [2.6, -1.0 if abs(cx) else 0]; [boxvent(s, R[o_], (D / 2 + FR - z) if o_ > 0 else z + D / 2 + FR, SL - .75) for z in (3.4, .8)]
    # gutters: the one on the shady side has lost its front hangers and hangs; both drop to a pipe at the back
    x = E + .001; hang_ = lambda t: -.135 * (np.logaddexp(0, (t - 8.75) / .07) * .07) - .02 * np.exp(-((t - 8.7) / .25) ** 2) + .010 * np.sin(t * 1.3); mild = lambda t: .010 * np.sin(t * 1.1) - .012 * np.sin(np.pi * t / LR); y = YE - .020
    for sg in (1, -1): u = (0, 0, 1); gutter(s, (x * sg, y - .02, -LR / 2), u, LR, (sg, 0, 0), sag=hang_ if sg == o_ else mild); zc = [-LR / 2, LR / 2]; [s.solid('metal', [(x * sg, y - .02 + dy, z), (x * sg, y - .125 + dy, z), (x * sg + sg * .078, y - .125 + dy, z), (x * sg + sg * .125, y - .043 + dy, z), (x * sg + sg * .125, y - .025 + dy, z)], [(0, 1, 2, 3, 4)]) for z, dy in ((zc[0], hang_(0) if sg == o_ else mild(0)), (zc[1], hang_(LR) if sg == o_ else mild(LR)))]
    for sg in (1, -1): zz = -5.3; X_ = lambda v: sg * v; downpipe(s, [(X_(E + .055), YE - .13, zz), (X_(E + .055), YE - .24, zz), (X_(W / 2 + .052), YE - .52, zz), (X_(W / 2 + .052), .30, zz), (X_(W / 2 + .052), .13, zz + .02)], straps=(4.2, 2.6, 1.0), n=(sg, 0, 0)); s.streaks.append(('r' if sg > 0 else 'l', 10.7 if sg > 0 else .1, 10.95 if sg > 0 else .3, 4.9, 3.5, .45))
    s.streaks += [('r' if o_ > 0 else 'l', .15, 1.3, 5.2, 3.4, .75), ('f', .1, .6, 5.2, 2.2, .5), ('f', 8.2, 8.9, 5.2, 2.4, .6), ('r', 5.0, 5.6, 5.2, 1.8, .45), ('l', 4.6, 5.1, 5.2, 2.0, .45), ('f', 0, 9, 2.75, .35, .3), ('b', 0, 9, 5.2, .5, .3)]
    if o['moss']:  # cushions in the laps on the shady side, thick towards the eave, thin on the sunny one
        for sg, N in ((1, 1050), (-1, 60)):
            r = R[sg]; c = rng.integers(0, 40, N * 5); a = rng.uniform(.05, LR - .05, N * 5); b = c * SL / 43 + rng.normal(-.004, .006, N * 5); f_ = noise(np.c_[a * .5, b * .5, np.full(len(a), 7.)], 1, 41, 3) + .25 * noise(np.c_[a * 2.5, b * 2.5, b * 0], 1, 42) - .20 * b / SL - (.12 if sg < 0 else 0); ok = np.argsort(-(f_ + rng.uniform(0, .22, len(a))))[:N]
            for i in ok:
                if any(((a[i] - p) / w) ** 2 + ((b[i] - q) / h) ** 2 < 1 for p, q, w, h in holes[sg]) or b[i] < .01: continue
                z = float(sagf(np.array([a[i]]), np.array([b[i]]))[0]); big_ = 1 + 2.2 * max(0, f_[i] - .5); moss(s, r(a[i], b[i], .006 + z), r.n, np.clip(rng.lognormal(np.log(.055), .5) * big_, .02, .22), np.clip(rng.lognormal(np.log(.031), .3) * big_ ** .5, .016, .07), rng.uniform(.009, .018) * big_ ** .4)
    # ---- inside: shallow rooms, as the water left them
    y0, y1, u0, u1 = FL + .02, 2.80, 2.98, 5.20; I = W / 2 - .16; J = D / 2 - .16; Z = zi - .16; w_ = lambda fr, q: (lambda p, r: (p, q[1], r, q[3]))(*[(-W / 2 + v if fr in 'fp' else W / 2 - v if fr == 'b' else D / 2 - v if fr == 'r' else -D / 2 + v) for v in (q[0], q[2])]); wn = {k_: [w_(k_, q) for q in v] for k_, v in WINS.items()}; s.zone = 'in'
    room(s, -I, .55, -.55, Z, y0, y1, dict(f=wn['p'][:2], l=wn['l'][1:2]), 'wall', 'carpet', .55); room(s, .65, 2.62, -.55, Z, y0, y1, dict(f=[(-W / 2 + DOOR[0], 0, -W / 2 + DOOR[1], DOOR[3])]), 'wall', 'floor', .5); room(s, 2.72, I, -.55, Z, y0, y1, dict(f=wn['p'][2:], r=wn['r'][:1]), 'wall', 'floor', .3)
    room(s, .9, I, -J, -.65, y0, y1, dict(b=wn['b'][:1], r=wn['r'][1:2]), 'wall', 'floor', .75); room(s, -.85, .8, -J, -.65, y0, y1, dict(b=[(W / 2 - BACK[0], 0, W / 2 - BACK[1], BACK[3])]), 'wall', 'floor', .5); room(s, -I, -.95, -J, -.65, y0, y1, dict(b=wn['b'][1:2], l=wn['l'][:1]), 'wall', 'carpet', .15)
    room(s, -I, -1.3, 1.4, J, u0, u1, dict(f=wn['f'][:1], l=wn['l'][3:]), 'wall', 'carpet', .2); room(s, -1.2, 1.2, 2.6, J, u0, u1, dict(f=wn['f'][1:2]), 'wall', 'floor', .8); room(s, 1.3, I, 1.4, J, u0, u1, dict(f=wn['f'][2:3], r=wn['r'][2:3]), 'wall', 'carpet', .65); room(s, 1.3, I, -J, -.2, u0, u1, dict(b=wn['b'][2:3], r=wn['r'][3:]), 'wall', 'carpet', .4); room(s, -I, -1.0, -J, -.2, u0, u1, dict(b=wn['b'][3:4], l=wn['l'][2:3]), 'wall', 'carpet', .9)
    for sg in (1, -1): room(s, -1.6, 1.6, *((2.2, J) if sg > 0 else (-J, -2.2)), H + .15, H + 1.95, {'f' if sg > 0 else 'b': [(-.45, H + .75, .45, H + 1.75)]}, 'wood', 'wood', .5, False)
    for ya, z0, z1 in ((2.805, -J, Z), (2.925, Z, J)): s.box(Frame((0, 0, 0), (1, 0, 0)), -I - .02, I + .02, ya, u0 - .01, z0, z1, 'dark', bev=0, step=9)
    put(s, 'sofa_02', (-2.9, y0, .55), 12, k=1.1); put(s, 'modern_arm_chair_01', (-.45, y0, .75), 215, (0, 0, 0)); put(s, 'side_table_01', (-1.7, y0, 1.9), 40, (0, 0, 96)); put(s, 'wooden_bookshelf_worn', (-1.2, y0, -.25), 0); put(s, 'hanging_picture_frame_01', (-3.0, 1.35, -.53), 0, (0, 0, 3)); put(s, 'modern_ceiling_lamp_01', (-2.0, 1.85, 1.6)); rubbish(s, -4.1, .4, -.3, 3.1, y0, 26); put(s, 'potted_plant_04', (-3.9, 1.12, 1.4), k=1.3)
    put(s, 'painted_wooden_cabinet', (3.6, y0, -.2), 0); put(s, 'side_table_01', (3.5, y0, 1.9), 20); rubbish(s, 2.9, 4.2, 0, 3.1, y0, 9); put(s, 'hanging_picture_frame_01', (1.6, 1.35, -.53), 0); rubbish(s, .8, 2.5, 0, 3, y0, 10)
    kf = Frame((I, 0, -J), (0, 0, 1)); [s.box(Frame((0, 0, 0), (1, 0, 0)), *q, 'trim', bev=.004, zone='in') for q in ((2.0, 3.7, y0 + .1, y0 + .86, -J, -J + .58), (1.0, 1.95, y0 + .1, y0 + .86, -J, -J + .58), (1.0, 1.5, 1.6, 2.4, -J, -J + .34))]; s.box(Frame((0, 0, 0), (1, 0, 0)), .95, 3.75, y0 + .86, y0 + .90, -J, -J + .62, 'floor', zone='in'); put(s, 'dining_table', (2.4, y0, -2.4), 80, k=.8); rubbish(s, 1, 4.2, -5, -1, y0, 14); put(s, 'painted_wooden_cabinet', (-3.5, y0, -1.0), 180); rubbish(s, -4.2, -1, -5, -1, y0, 14)
    bed(s, -3.35, 2.65, u0, 90); put(s, 'hanging_picture_frame_01', (-2.9, 4.1, 1.42), 0); bed(s, 3.4, 3.0, u0, -90, 1.1); put(s, 'painted_wooden_cabinet', (0, u0, 2.95), 0); bed(s, 3.2, -1.4, u0, 180); put(s, 'side_table_01', (-2.2, u0, -3.4), 10)
    [s.box(Frame((x_, H + .15, z_), (np.cos(t), 0, np.sin(t))), -a / 2, a / 2, 0, h, -b / 2, b / 2, 'paper', bev=.004, zone='in') for x_, z_, t, a, b, h in ((-.5, 4.4, .3, .5, .4, .4), (.3, 4.5, -.2, .6, .45, .5), (-.4, 4.4, .1, .4, .3, .85), (.2, -4.5, .5, .5, .4, .75))]
    s.zone = 'out'
    def cover(V): x, y, z = V.T; por = ((z < D / 2 - .1) & (z > zi - .05) & (y > FL - .02) & (y < CE)) * np.clip(1 - (z - zi) / (DP * 1.6), .25, 1); eav = ((np.abs(x) < W / 2 + .06) & (np.abs(z) < D / 2 + .06)) * .75 * ss(4.2, 5.3, y - (np.abs(z) > D / 2 - .06) * np.maximum(0, (W / 2 - np.abs(x))) * K_); return np.clip(np.maximum(por, eav), 0, 1)
    return s, weather(s, F, cover=cover)
if __name__ == '__main__':
    import time, pickle; t = time.time(); n = sys.argv[1]; s, G = build(n); WK = os.environ.get('HOMES_WORK', '/tmp/homes/work/'); pickle.dump(G, open(WK + n + '.pkl', 'wb'), 4); c = s.tris(); print({k: v for k, v in sorted(c.items(), key=lambda q: -q[1])}); print(sum(c.values()), 'triangles', round(time.time() - t, 1), 's')
    a = np.concatenate([v[0] for v in G.values()]); print('from', a.min(0).round(3), 'to', a.max(0).round(3), 'bad', sum(int((~np.isfinite(v[0])).sum()) for v in G.values()))
