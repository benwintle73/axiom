# Four mornings of one street. Names of the meshes say when they are seen: a digit for each of the four (0 1 2 3), then what it is; art_street.js reads the digits. Run as said in wh_kit.py
from wh_plan import *
S, W_ = [], {}
def G(w, c='a'):  # w: the mornings, c: which stretch of the street
    k = f'd{w}_{c}'
    if k not in W_: W_[k] = Mesh(k); S.append(W_[k])
    return W_[k]
def ch(z): return 's' if z > -34 else 'm' if z > -78 else 'n'
def on(M, a, b, y0, y1, d0, d1, mat, tint, bev=.006): return M.b2((a, y0, d0), (b, y1, d1), mat, tint, bev)
def cq(M, x, y, d, w, h, k, roll=0., t='#ffffff'): return M.quad((x, y, d), w, h, 'cards', CD[k], (0, 0, roll), t)
def lay_(M, x, z, w, d, k, y=.014, yaw=0., t='#ffffff'): return M.quad((x, y, z), w, d, 'cards', CD[k], (-P2, yaw, 0), t)
def cloth_(M, x0, x1, y, out, drop, tint, stripe=None, sag=.05, torn=0., seed=0):  # an awning on its irons
    n = max(4, round((x1 - x0) / .30)) if hi else max(3, round((x1 - x0) / .9)); w = (x1 - x0) / n; r = rg(seed)
    for i in range(n):
        if r.random() < torn: continue
        a, b = x0 + i * w, x0 + (i + 1) * w; c = stripe if stripe and i % 2 else tint; T = np.linspace(0, 1, 4 if hi else 2); f = lambda x, t: (x, y - drop * t - sag * np.sin(t * np.pi), .06 + (out - .06) * t); V = [f(x, t) for t in T for x in (a, b)]; F = [[2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1] for k in range(len(T) - 1)]; M.add(np.array(V), F + [q[::-1] for q in F], 'cloth', c, ang=60)
        e = [(a + (b - a) * t, y - drop - .17 - .05 * np.sin(t * np.pi) * (1 if not torn else r.uniform(-.6, 1)), out + .01) for t in np.linspace(0, 1, 4 if hi else 2)]; V = [(a, y - drop, out), (b, y - drop, out)] + e[::-1]; q = list(range(len(V))); M.add(np.array(V), [q, q[::-1]], 'cloth', c)
    M.cyl((x0, y - drop, out - .01), (x1, y - drop, out - .01), .016, 6, 'metal', '#3c4442'); [M.strut((x, y - drop, out - .02), (x, y - drop - .42, .06), .022, .022, 'metal', '#3c4442') for x in (x0 + .04, x1 - .04)]
CELL = [4, 5, 11]
def leaves(M, x, y, z, w, n, cols, seed, h=.34): r = rg(seed); [M.quad((x + r.uniform(-w / 2, w / 2), y + h * .36 + r.normal(0, .03), z + r.normal(0, .05)), h * 1.25, h, 'leafc', LC(CELL[int(r.integers(len(CELL)))]), (r.normal(0, .3), r.uniform(0, 6.28), 0), '#ffffff', 0, .85) for _ in range(n if hi else max(1, n // 2))]
def blooms(M, x, y, z, w, n, cell, seed, d=.10): r = rg(seed); [M.quad((x + r.uniform(-w / 2, w / 2) * .5, y + .05, z + r.normal(0, d) * .5), .46, .46, 'leafc', LC(cell), (r.normal(0, .15), 3.14 * k / max(1, n // 3) + r.normal(0, .3), 0), '#ffffff', 0, .95) for k in range(max(2, n // 3) if hi else 2)]
# ------------------------------------------------ house by house
for hi_, b in enumerate(H_ + [BAK]):
    L = parts(b); win = windows(b); sid, W = b['sign'], b['W']; r = rg(hi_ + 3); sh_ = [(p, q) for c, p, q in L if c in 'WD']; W3 = [(p, q) for c, p, q in L if c == 'W']; D3 = [(p, q) for c, p, q in L if c in 'D']; S3 = [(p, q) for c, p, q in L if c == 'S']; Q = {k: Mesh('q') for k in ('023', '1', '0', '2', '3', '23')}
    if sh_: x0, x1 = max(.1, min(p for p, _ in sh_) - .35), min(W - .1, max(q for _, q in sh_) + .35); xm = (x0 + x1) / 2
    if sid:
        rc = CD['p_' + sid]; asp_ = (rc[2] - rc[0]) * 2048 / ((rc[3] - rc[1]) * 1536); h = .66; w = h * asp_; on(Q['023'], xm - w / 2 - .04, xm + w / 2 + .04, 3.13, 3.87, .10, .13, 'wood', b['trim'], .008); cq(Q['023'], xm, 3.50, .137, w, h, 'p_' + sid); on(Q['1'], xm - w / 2 - .05, xm + w / 2 + .05, 3.12, 3.88, .10, .14, 'paint', '#efe8d6', .012); cq(Q['1'], xm, 3.50, .147, w, h, 'c_' + sid)
        if 'g_' + sid in CD and W3: p, q = max(W3, key=lambda t: t[1] - t[0]); rc = CD['g_' + sid]; asp_ = (rc[2] - rc[0]) * 2048 / ((rc[3] - rc[1]) * 1536); w = min(q - p - .7, 1.5); cq(Q['023'], (p + q) / 2, 1.62, -.062, w, w / asp_, 'g_' + sid)
    if b.get('aw') and sh_: cloth_(Q['23'], x0, x1, 3.06, 1.25, .56, b['aw'], '#e4dcc6', .055, 0, hi_); cloth_(Q['0'], x0, x1, 3.06, 1.2, .62, '#8a7f6e', '#5c564c', .11, .34 if hi_ % 2 else .12, hi_)
    if sh_: cloth_(Q['1'], x0, x1, 3.06, 1.25, .50, '#f0ead8', '#2f5b46', .0, 0, 1)
    # 1: the same box of the same flowers under every window
    M = Q['1']
    for p, q, y0, y1 in win:
        on(M, p - .02, q + .02, y0 - .34, y0 - .10, .08, .32, 'paint', '#f4f1e8', .012); on(M, p, q, y0 - .12, y0 - .095, .10, .30, 'dark', '#2a2018', 0); n = 3 if hi else 2; [M.quad((p + (q - p) * (i + .5) / n, y0 + .13, .15 + .08 * k), (q - p) / n * 1.15, .50, 'leafc', LC(12), (.12 * k, .2 * (k * 2 - 1), 0), '#ffffff', 0, .95) for i in range(n) for k in ((0, 1) if hi else (0,))]
    # 0: soot over the windows, boards, chalk; 2: put right by hands that do not tire; 3: half painted, half new
    M = Q['0']
    for i, (p, q, y0, y1) in enumerate(win):
        u = r.random()
        if u < .55: cq(M, (p + q) / 2 + r.normal(0, .1), y1 + .62, .03, (q - p) * r.uniform(1.3, 1.9), r.uniform(1.4, 2.0), 'soot0', 0, '#ffffff')
        if u < .20 or u > .72:
            for j, y in enumerate(np.linspace(y0 + .12, y1 - .14, 4 if hi else 3)): M.box(((p + q) / 2 + r.normal(0, .03), y, .045 + .01 * (j % 2)), (q - p + r.uniform(.2, .5), .19, .024), 'wood', ('#9a7f5c', '#7d664a', '#a88e6a')[int(r.integers(3))], 0 if LO else .003, rot=(0, 0, r.normal(0, .06)))
    for j, (p, q) in enumerate(W3):
        if (j + hi_) % 2 == 0 and b['id'] not in ('bake',):
            for i, x in enumerate(np.arange(p + .02, q - .05, .24)): r.random() < .9 and M.box((x + .11, 1.62 + r.normal(0, .06), .01 + .014 * (i % 2)), (.215, 2.1 + r.uniform(-.12, .1), .024), 'wood', ('#9a7f5c', '#7d664a', '#a88e6a', '#8c7250')[int(r.integers(4))], 0 if LO else .003, rot=(0, 0, r.normal(0, .012)))
            [M.box(((p + q) / 2, y, .045), (q - p + .1, .13, .03), 'wood', '#6e5a40', 0) for y in (1.0, 2.25)]
    for j, (p, q) in enumerate(D3 + S3):
        if (j + hi_) % 2: [M.box(((p + q) / 2, y, .03 + .01 * k), (q - p + .16, .2, .026), 'wood', ('#9a7f5c', '#7d664a')[k % 2], 0, rot=(0, 0, a)) for k, (y, a) in enumerate(((.6, .10), (1.15, -.06), (1.7, .12), (2.2, -.03)))]
        else:  # a hand bell on a bracket, with its cord
            x = p - .28 if p > .5 else q + .28; M.tube([(x, 2.36, 0), (x, 2.42, .16), (x, 2.38, .26)], .010, 5, 'dark', '#2a2c2c'); M.lathe([(.075, 0), (.066, .03), (.045, .09), (.030, .12), (.010, .135), (.012, .16)], 14, 'metal', '#c09a4c', (x, 2.21, .26)); M.lathe([(.001, -.018), (.014, 0), (.001, .014)], 7, 'dark', '#2a2c2c', (x, 2.21, .26)); M.tube([(x, 2.20, .26), (x + .01, 1.7, .27), (x, 1.35, .26)], .005, 4, 'cloth', '#d8c8a0')
    if b['mat'] != 'clap' and hi_ % 3 == 0: cq(M, W * .5, b['h'] - 1.8, .03, 2.8, 2.8, 'soot1', .4)
    M = Q['2']
    if b['mat'] != 'clap':
        for _ in range(3): x, y = r.uniform(.8, W - .8), r.uniform(4.1, b['h'] - 1.4); all(not (p - .5 < x < q + .5 and y0 - .5 < y < y1 + .5) for p, q, y0, y1 in win) and [on(M, x + (j % 2) * .12 - .4, x + .4 + (j % 2) * .12, y + .076 * j, y + .076 * j + .066, 0, .008, 'stone', '#e0d4c4', 0) for j in range(9 if hi else 0)]
    x = W - .22; M.cyl((x, .1, .05), (x, b['h'] - .9, .05), .020, 7, 'metal', '#b8bcbc'); M.b2((x - .12, 1.2, .0), (x + .12, 1.62, .10), 'paint', '#d4d8d6', .012); [M.b2((x - .035, y, 0), (x + .035, y + .03, .08), 'metal', '#8c9090', 0) for y in np.arange(2, b['h'] - 1, 1.3 if hi else 3)]
    if hi_ in (1, 5, 11, 12, 16):  # 3: a scaffold of poles and planks, a ladder, a sheet against the dust
        M = Q['3']; a, e = .3, min(W - .3, 7.6); X = np.arange(a, e + .1, (e - a) / max(2, round((e - a) / 2.1))); Hs = b['h'] - .6; Y = [y for y in (2.1, 4.05, 6.0, 7.9) if y < Hs]; T_ = '#a8b0b2'
        for x in X: [(M.cyl((x, 0, d), (x, Hs + .4, d), .024, 8, 'metal', T_), M.b2((x - .10, 0, d - .10), (x + .10, .03, d + .10), 'wood', '#8a7050', 0)) for d in (.32, 1.34)]
        for y in Y:
            [M.cyl((a - .2, y - .06, d), (e + .2, y - .06, d), .022, 7, 'metal', T_) for d in (.32, 1.34)]; [M.cyl((x, y - .03, .2), (x, y - .03, 1.45), .022, 7, 'metal', T_) for x in X]; [M.b2((a - .25 + r.uniform(0, .1), y, .40 + .225 * j), (e + .25 - r.uniform(0, .1), y + .038, .40 + .225 * j + .21), 'wood', ('#d8b888', '#c8a470', '#e0c498')[j % 3], .003) for j in range(4 if hi else 1)] if hi else M.b2((a - .2, y, .40), (e + .2, y + .038, 1.28), 'wood', '#d0b080', 0); [M.cyl((a - .2, y + q, 1.34), (e + .2, y + q, 1.34), .020, 7, 'metal', T_) for q in ((.5, 1.0) if hi else (1.0,))]
        [M.cyl((X[i], Y[0] + .1 if i % 2 else .1, 1.38), (X[i + 1], .1 if i % 2 else Y[0] + .1, 1.38), .02, 7, 'metal', T_) for i in range(len(X) - 1)]; M.ladder(a + .5, 1.55, 0, Y[0] + .9, 0, '#c8a066'); scan1(M, 'wooden_bucket_02', (e - .8, Y[0] + .04, .8), (0, 1, 0), .8, 300); [M.lathe([(.085, 0), (.09, .01), (.09, .16), (.08, .165)], 12, 'metal', c, (e - 1.4 - .24 * i, Y[-1] + .04, .7), capt=False) for i, c in enumerate(('#c8cccc', '#3c6a78', '#c8a040'))]
        k0 = len(X) // 2; V, F = [], []; n = 13 if hi else 5
        for j, t in enumerate(np.linspace(0, 1, 6 if hi else 3)): V += [(X[0] + (X[k0] - X[0]) * u, Hs + .3 - .06 * abs(np.sin(u * 6.28)) - (Hs - 1.6) * t * (.46 + .05 * np.sin(u * 5)), 1.42 + .07 * np.sin(u * 21 + t * 2) * (.25 + t)) for u in np.linspace(0, 1, n)]
        m = len(V) // n; F = [[j * n + i, (j + 1) * n + i, (j + 1) * n + i + 1, j * n + i + 1] for j in range(m - 1) for i in range(n - 1)]; b['id'] != 'bake' and M.add(np.array(V), F + [f[::-1] for f in F], 'cloth', '#d8d4c4', ang=80)
    elif hi_ % 3 == 2: M = Q['3']; Rl = Mesh('l'); Rl.ladder(0, 0, 0, 5.2, 0, '#d8b888'); turn(M, Rl, (W * .38, 0, 1.25), (-.21, 0, 0))
    if b['mat'] == 'clap': M = Q['3']; x0_, x1_ = .02, W * (.45 if hi_ % 2 else .6); n = 26 if hi else 6; E = [(x1_ + r.normal(0, .10), y) for y in np.linspace(TOP + .05, b['h'] - .8, n)]  # new paint as far as somebody got
    for k, q in Q.items():
        if not q.parts: continue
        if k in ('1', '0', '3', '23'): q.bake(14 if hi else 6, 1.0, 0., .45) if sum(map(len, q.parts.values())) else None
        put(G(k, ch((b['z0'] + b['z1']) / 2)), q, b)
# ------------------------------------------------ along the street
r = rg(77); KX = 6.2
def pots(M, x, z, tint, col, seed, s=1.): M.lathe([(.15 * s, 0), (.21 * s, .30 * s), (.235 * s, .30 * s), (.235 * s, .35 * s), (.20 * s, .35 * s), (.19 * s, .31 * s)], 16, 'paint', tint, (x, 0, z), capt=False); M.lathe([(.19 * s, .315 * s), (.001, .325 * s)], 12, 'dark', '#2a2018', (x, 0, z), capb=False); leaves(M, x, .33 * s, z, .2 * s, 5, ('#5a7038', '#6a8a48'), seed, .42 * s); col and blooms(M, x, .50 * s, z, .34 * s, 9, col, seed + 1, .1 * s)
def heap(M, x, z, w, h, mat, cols, piece, n, seed):  # things thrown on a heap
    q = rg(seed)
    for i in range(n if hi else n // 3): d = np.sqrt(q.random()) * .5; a = q.uniform(0, 6.28); u = h * (1 - 4 * d * d) ** 1. * q.uniform(.5, 1); M.box((x + w * d * np.cos(a), u + .03, z + w * d * np.sin(a)), np.array(piece) * q.uniform(.7, 1.15), mat, cols[int(q.integers(len(cols)))], .004 if hi else 0, rot=(q.normal(0, .3), q.uniform(0, 3), q.normal(0, .3)))
# ---- 0, 2, 3: the leaves; swept into heaps in 2
for s in (-1, 1):
    for i, z in enumerate(np.arange(-6, -118, -2.6 if hi else -5.2)):
        u = r.random()
        if -31 > z > -38: continue
        u < .75 and lay_(G('03', ch(z)), SX + s * (KX - .34 - r.uniform(0, .25)), z, 2.6, .62, 'leafrow', -.045, P2 + r.normal(0, .04)); u > .35 and lay_(G('03', ch(z)), SX + s * r.uniform(1.6, 9.5), z + r.uniform(-1, 1), r.uniform(1., 1.9), r.uniform(1., 1.9), ('leaf0', 'leaf1')[i % 2], .018, r.uniform(0, 6.3))
for i, (x, z) in enumerate(LIMES):
    [lay_(G('03', ch(z)), x + r.normal(0, .5), z + r.normal(0, .5), 2.3, 2.3, ('leaf0', 'leaf1')[k], .022 + .004 * k, r.uniform(0, 6.3)) for k in (0, 1)]; M = G('2', ch(z)); M.lathe([(.46, 0), (.34, .12), (.16, .22), (.001, .26)], 11, 'cloth', '#8a6a34', (x + .2, .0, z + 1.35), (0, i, 0)); [M.quad((x + .2 + r.normal(0, .16), .16 + .05 * k, z + 1.35 + r.normal(0, .14)), .7, .7, 'cards', CD['leaf1'], (-P2 + r.normal(0, .5), r.uniform(0, 6), 0)) for k in range(3 if hi else 1)]
# ---- 0: the pump by the kerb with its trough and buckets
M = G('0', 's'); P = Mesh('p'); T_ = '#39584c'; P.b2((-.55, 0, -.55), (.55, .05, .55), 'wood', '#7a644a', .006); [P.b2((-.62, .05, -.6 + .2 * i), (.62, .085, -.42 + .2 * i), 'wood', ('#8a7254', '#7a6448')[i % 2], .004) for i in range(6)]
P.lathe([(.17, .085), (.17, .11), (.11, .14), (.085, .20), (.085, .74), (.105, .78), (.125, .84), (.125, 1.12), (.14, 1.14), (.14, 1.18), (.06, 1.21), (.03, 1.24)], 20, 'metal', T_); P.cyl((0, 1.2, 0), (0, 1.44, 0), .012, 7, 'metal', '#8a9090'); P.tube([(0, .98, .10), (0, 1.0, .26), (0, .95, .36), (0, .86, .40)], .038, 10, 'metal', T_); P.strut((.05, 1.12, -.05), (.05, 1.42, -.05), .03, .05, 'metal', T_); P.tube([(.04, 1.46, .05), (.04, 1.40, -.18), (.04, 1.18, -.46), (.04, .88, -.60), (.04, .78, -.60)], .017, 8, 'metal', T_)
[P.b2(a, c, 'wood', '#7a6448', .006) for a, c in (((-.42, .085, .22), (.42, .10, .82)), ((-.42, .10, .22), (.42, .40, .26)), ((-.42, .10, .78), (.42, .40, .82)), ((-.42, .10, .22), (-.38, .40, .82)), ((.38, .10, .22), (.42, .40, .82)))]; P.b2((-.38, .30, .26), (.38, .31, .78), 'glassy', '#28343a', 0); scan1(P, 'wooden_bucket_02', (-.05, .40, .50) if 0 else (.72, 0, .3), (0, 1, 0), .95, 700); scan1(P, 'wooden_bucket_02', (.85, 0, -.2), (0, 2.4, 0), .9, 500); scan1(P, 'metal_jerrycan', (-.75, 0, .1), (0, .6, 0), 1., 500); P.bake(18 if hi else 8, .9, 0, .4); M.merge(P, (SX - 6.35, 0, -28.35), 0)
[scan1(M, 'wooden_bucket_02', (SX - 6.75 - .1 * (i % 2), 0, -22.1 - i * .95), (0, i, 0), .85, 260) for i in range(6)]; lay_(M, SX - 6.2, -27.6, 2.2, 2.2, 'stain0', .016)
# ---- 0: what a year without current puts on a street: wood, barrels for rain, hand carts, oil lamps, washing, beds of potatoes under the trees
for x, z, s in ((11.45, -8.2, 1), (-11.45, -17.5, -1), (11.45, -47, 1), (-11.45, -58, -1), (11.45, -71, 1), (-11.45, -87.5, -1), (11.45, -99.5, 1)):  # split wood stacked against the wall
    M = G('0', ch(z)); n = 7 if hi else 3; c = .12 if hi else .28
    for j in range(n):
        for i in range(int(2.2 / c)): a = r.uniform(0, 6); M.cyl((SX + x - .22, .08 + c * .93 * j, z - 1.1 + c * (i + .5 * (j % 2))), (SX + x + .30 * 1, .08 + c * .93 * j, z - 1.1 + c * (i + .5 * (j % 2))), c * .49, 6 if hi else 5, 'wood', ('#c8a878', '#a88860', '#8a6c4a', '#d0b48a')[int(r.integers(4))])
    [M.b2((SX + x - .24, 0, z + k - .03), (SX + x + .32, 1.02, z + k + .03), 'wood', '#5e4c38', 0) for k in (-1.2, 1.18)]
for i, (x, z) in enumerate(((11.5, -21.5), (-11.5, -8.8), (-11.45, -42.5), (11.45, -60.5), (-11.45, -77.6), (11.45, -112), (-11.45, -95))): M = G('0', ch(z)); scan1(M, ('Barrel_01', 'barrel_03')[i % 2], (SX + x, 0, z), (0, i, 0), .92, 700); scan1(M, 'wooden_bucket_02', (SX + x - np.sign(x) * .52, 0, z + .4), (0, i * 2, 0), .9, 260)
for i, (x, z) in enumerate(((11.3, -36.2 - 2.6), (-11.2, -29.2), (-11.2, -52.6), (11.2, -106.))): M = G('0', ch(z)); scan1(M, 'wooden_crate_02', (SX + x, 0, z), (0, .2 * i, 0), .9, 300); scan1(M, 'vintage_oil_lamp', (SX + x, .0 + .42, z), (0, i, 0), 1.1, 500) if hi else None
for x, z in LIMES[::2]:  # potatoes in the strip between the trees
    M = G('0', ch(z)); M.b2((x - .95, .0, z - 3.6), (x + .95, .16, z - 1.3), 'wood', '#6a563e', .006); M.b2((x - .88, .10, z - 3.53), (x + .88, .18, z - 1.37), 'dark', '#2a1f16', 0); [leaves(M, x - .5 + .5 * i, .17, z - 3.2 + .55 * j, .2, 4, ('#5a7038', '#6e7c3c', '#8a8a44'), i * 7 + j + int(-z), .36) for i in range(3) for j in range(4 if hi else 2)]
heap(G('0', 'm'), SX + 11., -44.4, 1.5, .5, 'brick', ('#ffffff', '#c8b0a4', '#8a7c74'), (.21, .07, .10), 90, 5); heap(G('0', 'n'), SX - 11., -98.6, 1.6, .55, 'brick', ('#ffffff', '#c8b0a4', '#6a5c54'), (.21, .07, .10), 90, 6)
M = G('0', 'm'); q = (SX - 11.55, 1.15, -65.4)  # the lamp somebody turns: a cage on the wall, a box with a crank at the height of an elbow
lit(M, 'crank', lambda k: k.lathe([(.001, -.105), (.036, -.09), (.05, -.045), (.026, 0)], 12, 'coat', '#ffffff', (SX - 11.6, 2.72, -66)), '#ffd8a0', 1.); M.lathe([(.17, -.02), (.15, .02), (.05, .07), (.03, .12)], 14, 'metal', '#3f4f48', (SX - 11.6, 2.74, -66), capb=False); M.tube([(SX - 12, 2.98, -66), (SX - 11.7, 3.02, -66), (SX - 11.6, 2.86, -66)], .012, 6, 'dark', '#1c1e20'); [M.tube([(SX - 11.6 + .07 * np.cos(a), 2.73, -66 + .07 * np.sin(a)), (SX - 11.6 + .075 * np.cos(a), 2.62, -66 + .075 * np.sin(a)), (SX - 11.6, 2.57, -66)], .003, 4, 'metal', '#8a9090') for a in np.arange(4) * P2]; M.tube([(SX - 11.98, 2.95, -66), (SX - 11.98, 1.9, -65.8), (SX - 11.95, 1.3, -65.45)], .008, 5, 'dark', '#1c1e20')
M.b2((SX - 12, .98, -65.62), (SX - 11.72, 1.30, -65.2), 'paint', '#5a6a4a', .012); M.cyl((SX - 11.72, 1.14, -65.41), (SX - 11.64, 1.14, -65.41), .022, 10, 'metal', '#9aa0a0'); M.strut((SX - 11.65, 1.14, -65.41), (SX - 11.65, .96, -65.33), .012, .028, 'metal', '#9aa0a0'); M.cyl((SX - 11.65, .96, -65.33), (SX - 11.53, .96, -65.33), .017, 9, 'wood', '#8a5a34'); M.b2((SX - 11.95, 0, -65.8), (SX - 11.35, .44, -65.0), 'wood', '#7a644a', .01)
def cart(M, x, z, yaw, load=None, t='#8a6c48', wh='#3a3c3c'):  # a handcart with two spoked wheels, its shafts on the ground
    Q = Mesh('c'); [Q.b2((-.52, .62, -.9 + .3 * i), (.52, .645, -.62 + .3 * i), 'wood', t, .004) for i in range(6)]; [Q.b2((s * .52 - .015, .64, -.9), (s * .52 + .015, .92, .9), 'wood', t, .005) for s in (-1, 1)]; Q.b2((-.52, .64, -.92), (.52, .92, -.89), 'wood', t, .005); [Q.strut((s * .44, .58, -.9), (s * .36, .34, 2.0), .05, .06, 'wood', '#6e5438') for s in (-1, 1)]; Q.cyl((-.42, .58, 1.55), (.42, .58, 1.55), .02, 7, 'wood', '#6e5438') if 0 else None; Q.cyl((-.64, .42, 0), (.64, .42, 0), .022, 8, 'metal', '#5c6062'); [Q.strut((s * .4, .42, 0), (s * .4, .62, 0), .06, .12, 'wood', '#6e5438') for s in (-1, 1)]
    for s in (-1, 1):
        n = 20 if hi else 9; A = np.arange(n + 1) * 2 * np.pi / n; [Q.strut((s * .61, .42 + .40 * np.cos(a), .40 * np.sin(a)), (s * .61, .42 + .40 * np.cos(c), .40 * np.sin(c)), .045, .04, 'wood', t, up=(1, 0, 0), caps=False) for a, c in zip(A[:-1], A[1:])]; [Q.cyl((s * .61, .42, 0), (s * .61, .42 + .39 * np.cos(a), .39 * np.sin(a)), .013, 5, 'wood', t) for a in np.arange(8 if hi else 4) * 2 * np.pi / (8 if hi else 4)]; Q.cyl((s * .56, .42, 0), (s * .67, .42, 0), .05, 10, 'metal', wh)
    if load: load(Q)
    Q.bake(12 if hi else 6, .8, 0, .45); M.merge(Q, (x, 0, z), yaw)
sacks = lambda Q: [bag(Q, (a, .74 + .15 * k, c), y_, ('#b7a983', '#a8997a')[k]) for a, c, y_, k in ((-.22, -.5, 1.5, 0), (.22, -.5, 1.6, 0), (-.2, .1, 1.5, 0), (.22, .1, 1.7, 0), (0, -.3, 0, 1))]
timber = lambda Q: [Q.b2((-.42 + .17 * (i % 5), .65 + .055 * (i // 5), -1.3 + .06 * (i % 3)), (-.27 + .17 * (i % 5), .695 + .055 * (i // 5), 1.2 - .1 * (i % 2)), 'wood', ('#e0c498', '#d4b484', '#e8d0a8')[i % 3], .003) for i in range(15)]
cart(G('0', 's'), SX + 10.8, -28.4, .15, sacks, '#7a6248'); cart(G('0', 'n'), SX - 10.9, -90.2, 3.0, None, '#7a6248')
# ---- 1: planters and clipped balls in one straight row, one bench like the other, nothing on the ground
for z in np.arange(-10, -118, -9.):
    if -30.8 > z > -38.4: continue
    for s in (-1, 1):
        if s > 0 and -78 > z > -92 and abs(z + 85) < 3: continue
        if s < 0 and abs(z + 110) < 3.4: continue
        M = G('1', ch(z)); x = SX + s * 10.95; M.b2((x - .3, 0, z - .3), (x + .3, .55, z + .3), 'paint', '#f4f1e8', .015); M.b2((x - .25, .5, z - .25), (x + .25, .553, z + .25), 'dark', '#2a2018', 0); M.cyl((x, .5, z), (x, .95, z), .022, 7, 'wood', '#6a543c'); q = rg(int(-z)); M.lathe([(.001, -.33), (.18, -.28), (.31, -.12), (.33, 0), (.30, .14), (.18, .28), (.001, .33)], 14 if hi else 8, 'cloth', '#3f6a34', (x, 1.22, z)); [(lambda n: M.quad(np.array((x, 1.22, z)) + n * .32, .42, .42, 'leafc', LC(2), (np.arcsin(-n[1]), np.arctan2(n[0], n[2]), k), '#ffffff', 0, .9))(np.array([np.sqrt(1 - y * y) * np.cos(k * 2.4), y, np.sqrt(1 - y * y) * np.sin(k * 2.4)])) for k in range(34 if hi else 10) for y in (1 - 2 * (k + .5) / (34 if hi else 10),)]
for x, z in LIMES:  # the strip under the trees: one colour
    M = G('1', ch(z)); M.b2((x - .98, .0, z - 4.0 if z not in (-26, -71) else z - 3.4), (x + .98, .10, z - 1.0), 'paint', '#f4f1e8', .01); M.b2((x - .92, .06, z - 3.94 if z not in (-26, -71) else z - 3.34), (x + .92, .11, z - 1.06), 'dark', '#2a2018', 0); zz = np.arange(z - 3.2, z - 1.2, .42 if hi else .8); [M.quad((x + a, .34, c), .50, .50, 'leafc', LC(12), (0, .5 * k + .2, 0), '#ffffff', 0, .95) for a in ((-.66, -.22, .22, .66) if hi else (-.5, 0, .5)) for k, c in enumerate(zz)]
# ---- 2: quiet work of machines: posts at the crossing, straight stacks, a crate of parts put away
M = G('2', 'm'); [(M.b2((SX + s * 5.7 - .06, 0, z - .06), (SX + s * 5.7 + .06, .96, z + .06), 'paint', '#d4d8d6', .02), M.b2((SX + s * 5.7 - .064, .80, z - .064), (SX + s * 5.7 + .064, .86, z + .064), 'paint', '#c87a34', 0)) for s in (-1, 1) for z in (-32.4, -36.6)]
[lay_(M, SX + s * (1.5 + .60 * i), -34.5, .36, 3.5, 'pic0', dip_ + .02, 0, '#ffffff') for s in () for i in range(8) for dip_ in (0,)]
for i, (x, z) in enumerate(((11.3, -11.8), (-11.3, -21.6), (11.3, -42), (-11.3, -47.4), (-11.3, -72.8), (11.3, -97), (-11.3, -99.4))): M = G('2', ch(z)); n = 5 if hi else 2; [M.b2((SX + x - .45, .10 + .66 / n * j, z - .9), (SX + x + .45, .10 + .66 / n * (j + 1) - .008, z + .9), 'wood', ('#d8bc90', '#ccb084')[j % 2], .004) for j in range(n)] if i % 2 else [M.b2((SX + x - .42, .08 + .40 * j, z - .6), (SX + x + .42, .46 + .40 * j, z + .6), 'paint', '#c4cac8', .02) for j in range(2)]; [M.b2((SX + x - .45, 0, z + k - .05), (SX + x + .45, .10, z + k + .05), 'wood', '#a89070', 0) for k in (-.6, .6)]; M.b2((SX + x - .47, .30, z - .02), (SX + x + .47, .80 if i % 2 else .9, z + .02), 'metal', '#8c9092', 0) if i % 2 else None
for x, z in LIMES[1::2]: M = G('2', ch(z)); [M.b2((x - .9, .42, z - 3.3 + .14 * i), (x + .9, .46, z - 3.19 + .14 * i), 'wood', '#d4b888', .004) for i in range(4)] and [M.b2((x + s * .75 - .04, 0, z - 3.3), (x + s * .75 + .04, .42, z - 2.77), 'metal', '#a8aeae', .006) for s in (-1, 1)]
# ---- 3: work: timber, carts, paint, bunting from house to house, parts of machines being mended on trestles, saplings waiting to be planted
cart(G('3', 's'), SX - 10.7, -14.6, 3.05, timber); cart(G('3', 'm'), SX + 10.7, -48.6, -.1, sacks); cart(G('3', 'n'), SX + 10.6, -95.2, .2, timber)
def trestle(M, x, z, yaw, what):
    Q = Mesh('t'); [Q.b2((-1.1, .78, -.36 + .245 * i), (1.1, .815, -.13 + .245 * i), 'wood', ('#dcc094', '#ccac7a', '#d8b888')[i], .004) for i in range(3)]; [Q.strut((s * .8 + q * .0, .78, 0), (s * .8, 0, q * .34), .05, .07, 'wood', '#b8966a') for s in (-1, 1) for q in (-1, 1)]; [Q.b2((s * .8 - .03, .34, -.24), (s * .8 + .03, .40, .24), 'wood', '#b8966a', 0) for s in (-1, 1)]
    if what: Q.b2((-.95, .815, -.30), (.35, .82, .32), 'cloth', '#c4b890', 0); part(Q, (-.75, .90, 0), (0, .1, P2 * .96), ARM('R'), 1); part(Q, (.62, .95, .05), (0, .5, 0), ['head'], 1); scan2(Q, 'tongue_groove_pliers', (.15, .82, .2), (0, .5, 0), 1., 300); scan2(Q, 'combination_wrench', (0, .82, -.2), (0, 1.9, 0), 1., 220); scan2(Q, 'can_rusted', (.9, .815, -.2), (0, .5, 0), 1., 200)
    else: [Q.lathe([(.085, 0), (.09, .01), (.09, .17), (.08, .175)], 12, 'metal', '#b8bcbc', (-.8 + .27 * i, .815, .06 * (-1) ** i), capt=False) and Q.lathe([(.08, .15), (.001, .152)], 12, 'glassy', c, (-.8 + .27 * i, .815, .06 * (-1) ** i), capb=False) for i, c in enumerate(('#2f6a78', '#c84c34', '#e0b040', '#4c7a44', '#e8e2d0', '#7a4c78'))]; [Q.box((.55 + .1 * k, .835, .1 - .14 * k), (.24, .015, .02), 'wood', '#c89a5a', .003, rot=(0, .4 + k, 0)) for k in range(3)]
    Q.bake(12 if hi else 6, .8, 0, .45); M.merge(Q, (x, 0, z), yaw)
trestle(G('3', 's'), SX + 10.9, -21.5, P2, True); trestle(G('3', 'm'), SX - 10.9, -57.2, P2, False); trestle(G('3', 'm'), SX + 10.9, -71.8, P2, True); trestle(G('3', 'n'), SX - 10.9, -88.8, P2, True)
for i, (x, z) in enumerate(((11.2, -9.2), (-11.2, -45.0), (11.2, -57.6), (-11.2, -73.5), (11.2, -112.5))):  # new boards against the wall and on the ground
    M = G('3', ch(z)); s = np.sign(x); [M.b2((SX + x - .35 + .02 * (j % 2), .06 + .05 * j, z - 1.7 + .05 * (j % 3)), (SX + x + .35 - .02 * (j % 3), .105 + .05 * j, z + 1.7), 'wood', ('#e0c498', '#d4b484', '#e8d0a8')[j % 3], .004) for j in range(7 if hi else 3)]; [M.strut((SX + x + s * .2, .02, z + 1.9 + .17 * j), (SX + x + s * .72, 2.6 + .1 * (j % 2), z + 1.95 + .17 * j), .035, .15, 'wood', ('#e0c498', '#d4b484')[j % 2], up=(1, 0, 0)) for j in range(4)]
for i, (x, z) in enumerate(LIMES):  # young trees in tubs between the old ones, flowers nobody chose together
    M = G('3', ch(z)); scan1(M, 'planter_box_01', (x, 0, z - 2.7), (0, P2 * 0, 0), .8, 300) if i % 3 == 0 else pots(M, x - .4, z - 2.4, '#b0603c', 12 + i % 4, i, 1.1); pots(M, x + .35, z - 3.0, ('#4c7a8a', '#c89a4a', '#b0603c')[i % 3], 12 + (i * 3 + 1) % 4, i + 30, .9)
    if i % 2: M.cyl((x + .5, 0, z - 1.9), (x + .52, 1.9, z - 1.9), .014, 6, 'wood', '#6a543c'); leaves(M, x + .52, 1.1, z - 1.9, .5, 9, ('#6a8a48', '#8aa050'), i + 60, .5); leaves(M, x + .52, 1.6, z - 1.9, .4, 7, ('#6a8a48', '#8aa050'), i + 61, .45); M.lathe([(.2, 0), (.22, .3), (.15, .34)], 11, 'cloth', '#a88c64', (x + .5, 0, z - 1.9))
COL = ('#c84c34', '#e0b040', '#3f7a8a', '#e8e2d0', '#5c8a4c', '#d87a4a', '#7a5a8a')
for k, (z, z2, y, y2) in enumerate(((-7, -11, 5.6, 6.1), (-19, -15.5, 6.2, 5.6), (-27.5, -29.5, 5.8, 6.2), (-40, -44, 6.0, 5.6), (-52, -49, 5.7, 6.1), (-62, -66, 6.2, 5.8), (-74, -73, 5.7, 6.3), (-97, -100.5, 5.6, 5.5), (-112, -108, 5.5, 6.2))):
    M = G('3', ch(z)); A, B_ = np.array((SX - 12, y, z)), np.array((SX + 12, y2, z2)); M.hang(A, B_, .8, .006, 14, mat='cloth', tint='#e0d8c0'); n = 44 if hi else 22
    for i in range(n): t = (i + .5) / n; p = A + (B_ - A) * t; p[1] -= 3.2 * t * (1 - t); d = (B_ - A) / np.linalg.norm(B_ - A) * (.17 if hi else .3); a = r.normal(0, .35); M.add(np.array([p - d, p + d, p + (0, -.36 if hi else -.44, 0) + np.array([0, 0, 1.]) * np.sin(a) * .25]), [[0, 2, 1], [0, 1, 2]], 'cloth', COL[(i * 3 + k) % 7])
lay_(G('3', 's'), SX - 8.6, -11, 1.1, 3.4, 'chalk', .016, .1); lay_(G('3', 'm'), SX + 8.4, -66, 1.1, 3.4, 'chalk', .016, 3.3)
# ---- children's pictures in the baker's window, 0 and 3
for k, x in (('pic0', 214.9), ('pic1', 214.4), ('pic2', 213.9)): G('03', 's').quad((x, 1.95 + .1 * (k == 'pic1'), -.02), .34, .42, 'cards', CD[k], (0, np.pi, .05 * (k == 'pic2')), '#ffffff')
# ---- the table and its two chairs are always there; a cloth in 1 and 3
M = G('0123', 's'); tx, tz = TABLE; Q = Mesh('t'); Q.lathe([(.44, .715), (.45, .725), (.45, .737), (.44, .74)], 32, 'wood', '#a87c50'); Q.lathe([(.22, 0), (.20, .02), (.045, .06), (.035, .12), (.035, .66), (.10, .715)], 18, 'metal', '#2c3230'); [Q.tube([(.04 * np.cos(a), .20, .04 * np.sin(a)), (.18 * np.cos(a), .10, .18 * np.sin(a)), (.30 * np.cos(a), .012, .30 * np.sin(a))], .014, 7, 'metal', '#2c3230') for a in np.arange(3) * 2.094 + .4]
for s in (-1, 1): wchair(Q, s * .95, 0, P2 * s, '#8a5c38', '#a8744a')
cups(Q, -.22, .74, .16, 1); cups(Q, .24, .74, -.12, 1); Q.bake(22 if hi else 8, .9, 0, .4); M.merge(Q, (tx, 0, tz), 0)
M = G('13', 's'); M.lathe([(.001, .7415), (.452, .7415), (.458, .73), (.47, .62), (.475, .55)], 32, 'cloth', '#f0ebdc', (tx, 0, tz), capb=False, capt=False) if hi else M.lathe([(.001, .7415), (.452, .7415), (.47, .55)], 16, 'cloth', '#f0ebdc', (tx, 0, tz), capb=False, capt=False)
for M in S: print(M.name, sum(map(len, M.parts.values())))
out13('dress', S, bake=[])
