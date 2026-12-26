# Regent Street's houses, both sides, and the outside of the hotel at its end. Every house is built looking to +z with its left foot at 0 and then set in its place. Run as said in wn_okit.py
from wn_okit import *
BRK, BUF, STN, TER, DRK, PNT = '#eedcd4', '#e6dccb', '#e4ddcf', '#ddd2bd', '#23282a', '#b9b5a4'; PAINTS = ('#27392f', '#3a2420', '#26323e', '#4a4438', '#31302d')
rr = lambda s: np.random.default_rng(s)
def win(Q, x, y0, w, h, seed, trim=TER, frame=PNT, kind='sash', d=.20, sill=True, head=True, snow=True, ply=None, wallm='brick', wt=BRK):  # returns its hole
    r = rr(seed); a, b, y1 = x - w / 2, x + w / 2, y0 + h; ply = r.random() < .10 if ply is None else ply; dead = r.random() < .16 and not ply; e = .012 if LO else -d
    if not LO:
        for o, u, v in (((a, y0, 0), (0, 0, -d), (0, h, 0)), ((b, y0, -d), (0, 0, d), (0, h, 0)), ((a, y1, -d), (w, 0, 0), (0, 0, d))): sheet(Q, o, u, v, wallm, wt, 9, at=(o[0], o[1]))
    if sill: Q.b2((a - .10, y0 - .13, -d if not LO else 0), (b + .10, y0, .11), 'stone', trim, .018)
    if sill and snow: ledge(Q, (a - .08, y0 - .004, e + .02), (b + .08, y0 - .004, e + .02), (0, 0, 1), 0, .09 - e, .10 + .07 * r.random(), seed, .42)
    if head: Q.b2((a - .14, y1, -.01), (b + .14, y1 + .22, .035), 'stone', trim, .012); LO or Q.b2((x - .10, y1 - .01, 0), (x + .10, y1 + .26, .075), 'stone', trim, .012)
    fr = lambda p, q, c, g, z0, z1: Q.b2((p, c, z0), (q, g, z1), 'coat', frame, 0)
    if ply:
        n = 3
        for k in range(n): u = y0 + h * k / n; Q.b2((a + .01, u + .005, e), (b - .01, u + h / n - .005, e + .05), 'wood', ('#8a7a62', '#9a8a70', '#7d705c')[int(r.integers(3))], 0)
        return (a, b, y0, y1)
    pane(Q, (x, (y0 + y1) / 2, e + (.0 if not LO else .006)), w, h, seed, 0, dead, r.random() < .5); f = .055
    if LO: fr(a, b, y0 + h * .52 - .03, y0 + h * .52 + .03, 0, .05); return (a, b, y0, y1)
    [fr(p, q, y0, y1, e - .01, e + .07) for p, q in ((a, a + f), (b - f, b))]; fr(a, b, y0, y0 + .06, e - .01, e + .07); fr(a, b, y1 - .06, y1, e - .01, e + .07)
    if kind == 'sash': m = y0 + h * .52; fr(a, b, m - .035, m + .035, e, e + .09); w > 1.0 and fr(x - .014, x + .014, m, y1, e, e + .04)
    elif kind == 'tri':  # wide middle light, a narrow sash each side
        for p in (a + w * .26, b - w * .26): fr(p - .05, p + .05, y0, y1, e, e + .10)
        for p, q in ((a, a + w * .26), (b - w * .26, b)): fr(p, q, y0 + h * .5 - .03, y0 + h * .5 + .03, e, e + .08)
        fr(a, b, y1 - h * .24, y1 - h * .24 + .05, e, e + .06)
    elif kind == 'grid': [fr(a + w * k / 4 - .014, a + w * k / 4 + .014, y0, y1, e, e + .05) for k in (1, 2, 3)]; [fr(a, b, y0 + h * k / 4 - .014, y0 + h * k / 4 + .014, e, e + .05) for k in (1, 2, 3)]
    if r.random() < .5: q = a + f + (w - .1) * r.random() * .5; [Q.add([(q, y0 + .06, e + .012), (q + .16, y0 + .06, e + .012), (q + .05, y0 + .06 + r.uniform(.1, .3), e + .012)], [[0, 1, 2]], 'coat', '#7d929c', uv=[[(0, 0), (1, 0), (.5, 1)]])] if dead else None
    if sill and seed % 3 == 0: icicles(Q, (a, y0 - .12, .10), (b, y0 - .12, .10), 4, .32, seed)
    return (a, b, y0, y1)
def belt(Q, a, b, y0, y1, d, t=TER, snow=.13, seed=1, step=2.2, bev=.02):
    n = max(1, int((b - a) / step)) if not LO else 1; [Q.b2((a + (b - a) * k / n + .002, y0, -.05), (a + (b - a) * (k + 1) / n - .002, y1, d), 'stone', t, bev) for k in range(n)]
    snow and ledge(Q, (a, y1 - .003, 0), (b, y1 - .003, 0), (0, 0, 1), 0, d, snow, seed, .55)
def cornice(Q, a, b, y, t=TER, d=.55, h=.9, seed=1, mod=.62, metal=False):  # frieze, brackets, crown with a winter on it
    m = 'coat' if metal else 'stone'; Q.b2((a, y, -.05), (b, y + h * .30, .07), m, t, .015); LO or Q.b2((a, y + h * .30, -.05), (b, y + h * .38, .13), m, t, .02)
    for x in np.arange(a + .12, b - .2, mod * (2.2 if LO else 1)): Q.b2((x, y + h * .38, 0), (x + .20, y + h * .70, d * .72), m, t, .015)
    Q.b2((a - .05, y + h * .70, -.05), (b + .05, y + h * .84, d * .9), m, t, .03); Q.b2((a - .08, y + h * .84, -.05), (b + .08, y + h, d), m, t, .04); ledge(Q, (a - .08, y + h - .003, 0), (b + .08, y + h - .003, 0), (0, 0, 1), 0, d, .30, seed, .5); icicles(Q, (a, y + h * .71, d * .85), (b, y + h * .71, d * .85), int((b - a) * 2.4), .7, seed)
def shop(Q, a, b, H, card=None, seed=0, tint=None, kind='win', awn=False, wall_='stone', wt=STN):  # one shop front between a and b; the wall behind it is left open from 0 to H - .75
    r = rr(seed + 90); tint = tint or PAINTS[seed % 5]; w = b - a; top = H - .80; c = (a + b) / 2; Q.b2((a, -.6, -.30), (a + .32, H, .10), wall_, wt, .02); Q.b2((b - .32, -.6, -.30), (b, H, .10), wall_, wt, .02); A, B = a + .32, b - .32
    Q.b2((A, top, -.10), (B, H - .06, .12), 'coat', tint, .02); Q.b2((a + .1, H - .08, -.02), (b - .1, H + .06, .30), 'coat', tint, .02); ledge(Q, (a + .1, H + .057, 0), (b - .1, H + .057, 0), (0, 0, 1), 0, .30, .20, seed, .45); LO or icicles(Q, (a + .15, H - .07, .27), (b - .15, H - .07, .27), int(w * 2), .45, seed)
    if card: k = CD[card]; cw = min(w - .9, .60 * (k[2] - k[0]) / (k[3] - k[1])); cd(Q, (c, (top + H) / 2 - .03, .126), cw, card)
    back = -.9
    if kind == 'shut':
        n = int((top - .1) / .11) if not LO else 8; Q.b2((A, top - .32, -.18), (B, top, .06), 'coat', '#5a5c58', .02); G = [[(x, y, -.10 + (.022 if j % 2 else 0)) for x in (A, B)] for j, y in enumerate(np.linspace(-.3, top - .3, n * 2 + 1))]; grid(Q, G, 'metal', '#8a8c88', (0, 0, 1), ang=30); cd(Q, (c - w * .1, 1.5, -.066), min(2.2, w * .5), ('rust', 'nopark', 'scuff')[0], (0, 0, 0), 2.); Q.b2((c - .3, .55, -.09), (c + .3, .62, -.04), 'coat', '#2b2c2b', .01); return
    if kind == 'ply':
        x = A
        while x < B - .05: q = min(B, x + r.uniform(.9, 1.22)); Q.b2((x + .006, -.3, -.14), (q - .006, top - .02 - .3 * (r.random() < .3), -.10 + .02 * r.random()), 'wood', ('#8f7d62', '#a08d70', '#7f705a', '#94846c')[int(r.integers(4))], 0); x = q
        cd(Q, (c + w * .14, 1.55, -.066), .62, 'paper' if seed % 2 else 'nopark'); cd(Q, (c - w * .2, 1.7, -.066), 1.6, 'streak', (0, 0, 0), 2.4); return
    dw = 1.05; D0, D1 = (c - dw / 2 - .28, c + dw / 2 + .28) if w > 5 else (B - dw - .3, B)  # recessed door
    segs = [(p, q) for p, q in ((A, D0), (D1, B)) if q - p > .4]; ty = top - .62
    for i, (p, q) in enumerate(segs):
        Q.b2((p, -.6, -.30), (q, .55, .02), 'coat', tint, .015); LO or [Q.b2((p + .10 + (q - p - .1) * k / 3, .08, .02), (p + (q - p - .1) * (k + 1) / 3, .47, .035), 'coat', tint, .01) for k in range(3)]; Q.b2((p, .55, -.30), (q, .62, .05), 'stone', STN, .012)
        n = max(1, round((q - p) / 1.9)); pd = r.random() < .25
        for k in range(n): u, v = p + (q - p) * k / n, p + (q - p) * (k + 1) / n; pane(Q, ((u + v) / 2, (.62 + ty) / 2, -.06), v - u, ty - .62, seed + k + i, 0, pd, k % 2 == 1); Q.b2((u, .62, -.08), (u + .05, top, .0), 'coat', '#7c6a48', 0); pane(Q, ((u + v) / 2, (ty + top) / 2, -.06), v - u, top - ty, seed + k, 0, False, k % 2 == 0)
        Q.b2((q - .05, .62, -.08), (q, top, 0), 'coat', '#7c6a48', 0); Q.b2((p, ty - .05, -.08), (q, ty + .05, .02), 'coat', '#7c6a48', 0); ledge(Q, (p, .617, -.05), (q, .617, -.05), (0, 0, 1), 0, .09, .10, seed + i, .4)
        if i == 0 and not LO: s = p if 0 else (q if len(segs) > 1 or True else p); pane(Q, (s, (.62 + ty) / 2, back / 2 - .04), -back - .06, ty - .62, seed, P2, False); Q.b2((s - .03, -.6, back), (s + .03, .62, -.02), 'coat', tint, 0)
        elif not LO: pane(Q, (p, (.62 + ty) / 2, back / 2 - .04), -back - .06, ty - .62, seed, -P2, False); Q.b2((p - .03, -.6, back), (p + .03, .62, -.02), 'coat', tint, 0)
    c2 = (D0 + D1) / 2; Q.b2((D0, -.3, back - .05), (D1, top, back), 'coat', '#1a1c1b', 0); Q.b2((c2 - dw / 2, -.1, back), (c2 + dw / 2, 2.3, back + .05), 'coat', tint, .01); pane(Q, (c2, 1.42, back + .054), dw - .30, 1.3, seed + 3); Q.b2((c2 - dw / 2 + .16, .95, back + .05), (c2 + dw / 2 - .16, 1.0, back + .10), 'metal', '#8f7a48', .01); Q.b2((D0, 2.3, back - .02), (D1, 2.42, back + .06), 'coat', tint, 0); pane(Q, (c2, 2.6 + (top - 2.7) / 2, back + .03), D1 - D0, top - 2.5, seed + 1); sheet(Q, (D0, top - .01, back), (D1 - D0, 0, 0), (0, 0, -back), 'coat', '#4a463c', 9)
    ledge(Q, (D0, .02, back + .2), (D1, .02, back + .2), (0, 0, 1), 0, 1.4, .5, seed, .4)
    if awn:  # iron of an awning, with what is left of the cloth
        n = 4 if not LO else 2; y1, y0, z = top + .16, top - .62, 1.35; X = np.linspace(a + .4, b - .4, n)
        for x in X: Q.tube([(x, y1, .12), (x, y0, z), (x, y0 - .22, z)], .016, 6, 'coat', DRK); Q.tube([(x, y0 - .1, .05), (x, y0, z)], .013, 5, 'coat', DRK)
        Q.tube([(X[0], y0, z), (X[-1], y0, z)], .017, 6, 'coat', DRK); LO or Q.tube([(X[0], (y0 + y1) / 2, .72), (X[-1], (y0 + y1) / 2, .72)], .012, 6, 'coat', DRK); cl = ('#5a2a24', '#2f4a3e', '#6a624c')[seed % 3]
        for k in range(n - 1):
            if r.random() < .3: continue
            m = 5 if not LO else 2; G = [[(X[k] + (X[k + 1] - X[k]) * u, y1 + (y0 - y1) * v - .10 * math.sin(u * 3.14) * (.3 + v) - .06 * r.random(), .12 + (z - .12) * v) for u in np.linspace(0, 1, m + 1)] for v in np.linspace(0, r.uniform(.75, 1), m + 1)]; grid(Q, G, 'fabric', cl, (0, 1, .5), ang=70); grid(Q, [[(p[0], p[1] - .012, p[2]) for p in w_] for w_ in G], 'fabric', cl, (0, -1, -.5), ang=70); grid(Q, [[(p[0], p[1] + (.16 if 0 < i < m and 0 < j < m else .004), p[2]) for i, p in enumerate(w_)] for j, w_ in enumerate(G)], 'snow', SNW, (0, 1, .5), ang=80)
def escape(Q, x, ys, w=2.6, seed=0):  # iron fire escape: landings, rails, ladders
    T = '#2c2b2a'; s = 1 if not LO else 2
    for i, y in enumerate(ys):
        z = 1.05; n = 12 if not LO else 1; [Q.b2((x - w / 2 + w * k / n + (.03 if not LO else 0), y - .03, .02), (x - w / 2 + w * (k + 1) / n - (.03 if not LO else 0), y, z), 'coat', T, 0) for k in range(n)]; [Q.b2((x - w / 2, y - .09, q), (x + w / 2, y, q + .05), 'coat', T, 0) for q in (.02, z - .05)]
        for h in (.95, .5): Q.tube([(x - w / 2, y + h, .02), (x - w / 2, y + h, z), (x + w / 2, y + h, z), (x + w / 2, y + h, .02)], .016, 5, 'coat', T)
        for p in np.linspace(-w / 2, w / 2, 9 if not LO else 3): Q.cyl((x + p, y, z), (x + p, y + .95, z), .009 if not LO else .016, 4, 'coat', T)
        [Q.strut((x + p, y - .05, z - .05), (x + p, y - .75, .02), .04, .04, 'coat', T) for p in (-w / 2 + .1, w / 2 - .1)]; ledge(Q, (x - w / 2 + (.7 if i % 2 else 0), y, .08), (x + w / 2 - (0 if i % 2 else .7), y, .08), (0, 0, 1), 0, z - .14, .16, seed + i, .4)
        if i + 1 < len(ys):
            u, v = (x - w / 2 + .35, x + w / 2 - .4) if i % 2 else (x + w / 2 - .35, x - w / 2 + .4); Y = ys[i + 1]; [Q.strut((u, y, q), (v, Y, q), .02, .12, 'coat', T) for q in (.35, .85)]; [Q.b2((u + (v - u) * t - .09, y + (Y - y) * t, .36), (u + (v - u) * t + .09, y + (Y - y) * t + .02, .84), 'coat', T, 0) for t in np.linspace(.08, .95, 10 if not LO else 4)]
    y = ys[0]; [Q.strut((x + p, y - 2.2, 1.0), (x + p, y + .9, 1.0), .035, .015, 'coat', T) for p in (-.22, .22)]; [Q.cyl((x - .22, k, 1.0), (x + .22, k, 1.0), .011, 5, 'coat', T) for k in np.arange(y - 2.1, y + .8, .3 * s)]
def body(Q, W, H, D, y0=-1.5, mat='brick', tint=BRK, sides=(1, 1), par=.8, roof=True, seed=0):  # flanks, a roof below its parapet, snow on it
    a = 3.5
    if sides[0]: sheet(Q, (0, y0, -D), (0, 0, D), (0, H - y0, 0), mat, tint, a, at=(seed, 0))
    if sides[1]: sheet(Q, (W, y0, 0), (0, 0, -D), (0, H - y0, 0), mat, tint, a, at=(seed + 3, 0))
    if roof:
        sheet(Q, (W, y0, -D), (-W, 0, 0), (0, H - y0, 0), mat, tint, 9); T = '#a8a294'
        for lo, hi in (((0, H - .02, -.42), (W, H + .10, .06)), ((0, H - .02, -D), (W, H + .10, -D + .4)), ((-.03, H - .02, -D), (.4, H + .10, 0)), ((W - .4, H - .02, -D), (W + .03, H + .10, 0))): Q.b2(lo, hi, 'stone', T, .02)
        ledge(Q, (0, H + .097, -.42), (W, H + .097, -.42), (0, 0, 1), 0, .46, .30, seed, .6); ledge(Q, (.0, H + .097, -D), (.0, H + .097, 0), (1, 0, 0), 0, .4, .30, seed + 1, .8); ledge(Q, (W, H + .097, -D), (W, H + .097, 0), (-1, 0, 0), 0, .4, .30, seed + 2, .8); r = rr(seed)
        k = 7 if not LO else 3; grid(Q, [[(.4 + (W - .8) * i / k, H - par + .25 + .35 * float(fb(i * .7 + seed, j * .6)), -D + .4 + (D - .8) * j / k) for i in range(k + 1)] for j in range(k + 1)], 'snow', SNW, (0, 1, 0), ang=80)
        x, z = W * r.uniform(.3, .7), -D * .5; Q.b2((x - 1.4, H - par, z - 1.2), (x + 1.4, H + 1.5, z + 1.2), 'brick', tint, 0); Q.b2((x - 1.5, H + 1.5, z - 1.3), (x + 1.5, H + 1.85, z + 1.3), 'snow', SNW, .08); 0 if LO else [Q.cyl((x + q, H - par, z + 2.2), (x + q, H + 1.0 + .4 * q, z + 2.2), .09, 8, 'metal', '#6a6a66') for q in (1.9, 2.5)]
def tank(Q, x, y, z):  # a water tank on legs
    [Q.strut((x + p * 1.25, y, z + q * 1.25), (x + p * 1.05, y + 3.1, z + q * 1.05), .12, .12, 'coat', '#2c2b2a') for p in (-1, 1) for q in (-1, 1)]; [Q.strut((x - s * 1.2, y + .4, z + 1.2), (x + s * 1.1, y + 2.8, z + 1.1), .05, .05, 'coat', '#2c2b2a') for s in (-1, 1)]; n = 18 if not LO else 9
    Q.lathe([(1.55, 3.1), (1.62, 3.2), (1.60, 5.9), (1.66, 5.95)], n, 'wood', '#7a6450', (x, y, z)); [Q.lathe([(1.63, h), (1.63, h + .07)], n, 'coat', '#3a3836', (x, y, z), capb=False, capt=False) for h in ((3.5, 4.2, 4.9, 5.6) if not LO else (4.2,))]; Q.lathe([(1.85, 5.85), (1.80, 6.05), (1.2, 6.62), (.5, 7.05), (.02, 7.18)], n, 'snow', SNW, (x, y, z), capb=True)
def vsign(Q, x, y0, y1, text, w=.95, tint='#5a1f1a', cap_=None):  # upright sign that stands out from the wall, letter under letter
    Q.b2((x - .13, y0, .35), (x + .13, y1, .35 + w), 'coat', tint, .03); n = len(text); h = (y1 - y0 - .3) / n; [Q.b2((x - .10, y, 0), (x + .10, y + .08, .4), 'coat', DRK, 0) for y in (y0 + .5, y1 - .6)]; ledge(Q, (x - .13, y1 - .003, .35), (x - .13, y1 - .003, .35 + w), (1, 0, 0), 0, .26, .22, 4, .3)
    for i, c in enumerate(text):
        for s in (-1, 1): glyph(Q, c, (x + s * .134, y1 - .15 - h * (i + .5), .35 + w / 2), min(h * .80, w * .72), s * P2)
    if not LO: Q.tube([(x, y0 + .1, .35 + w + .02), (x, y1 - .1, .35 + w + .02)], .012, 5, 'coat', '#b8b0a0'); icicles(Q, (x, y0, .4), (x, y0, .3 + w), 6, .5, 3)
GL = dict(R='P K', E='', G='', N='', T='')
def glyph(Q, c, at, h, yaw, tint='#cfc7b0', r=.022, neon=True):  # letters bent from tube, unlit
    w = h * .62; S = dict(T=[[(0, 1), (1, 1)], [(.5, 1), (.5, 0)]], H=[[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(0, .5), (1, .5)]], E=[[(1, 1), (0, 1), (0, 0), (1, 0)], [(0, .5), (.8, .5)]], R=[[(0, 0), (0, 1), (.7, 1), (.95, .88), (.95, .66), (.7, .52), (0, .52)], [(.5, .52), (1, 0)]], G=[[(1, .82), (.75, 1), (.25, 1), (0, .75), (0, .25), (.25, 0), (.75, 0), (1, .2), (1, .45), (.6, .45)]], N=[[(0, 0), (0, 1), (1, 0), (1, 1)]], O=[[(.25, 0), (0, .25), (0, .75), (.25, 1), (.75, 1), (1, .75), (1, .25), (.75, 0), (.25, 0)]], P=[[(0, 0), (0, 1), (.7, 1), (.95, .88), (.95, .64), (.7, .5), (0, .5)]], U=[[(0, 1), (0, .25), (.25, 0), (.75, 0), (1, .25), (1, 1)]], M=[[(0, 0), (0, 1), (.5, .4), (1, 1), (1, 0)]], L=[[(0, 1), (0, 0), (.9, 0)]])[c]
    A = Rm((0, yaw, 0)); [Q.tube([np.array(at) + A @ np.array([(u - .5) * w, (v - .5) * h, .03]) for u, v in s], r if not LO else r * 1.3, 6, 'coat', tint) for s in S]
def house(W, F, bays, style='brick', seed=0, shops=(), wallm='brick', wt=BRK, trim=TER, D=13., sides=(1, 1), win_=('sash', 1.15, 1.85), esc=None, corn=True, pier=False, top_=True, ply=.10):  # F: heights of the floors, the first is the shops'
    Q = Mesh('h'); H = sum(F); hol = []; r = rr(seed); y = F[0]; bw = W / bays; kind, ww, wh = win_
    for f, h in enumerate(F[1:]):
        for i in range(bays):
            x = bw * (i + .5); hh = min(wh, h - 1.15); last = f == len(F) - 2; k2 = kind if not (last and kind == 'tri') else 'sash'
            if pier and k2 == 'sash' and bw > 2.6: [hol.append(win(Q, x + s * bw * .20, y + .78, ww * .92, hh, seed * 97 + f * 31 + i * 5 + (s > 0), trim, kind='sash', wallm=wallm, wt=wt, ply=r.random() < ply)) for s in (-1, 1)]
            elif last and kind == 'tri': [hol.append(win(Q, x + s * bw * .27, y + .78, bw * .20, hh, seed * 97 + f * 31 + i * 5 + s, trim, kind='sash', wallm=wallm, wt=wt, ply=r.random() < ply)) for s in (-1, 0, 1)]
            else: hol.append(win(Q, x, y + .78, ww, hh, seed * 97 + f * 31 + i * 5, trim, kind=k2, wallm=wallm, wt=wt, ply=r.random() < ply))
        y += h
    sheet(Q, (0, F[0] - .1, 0), (W, 0, 0), (0, H - F[0] + .1, 0), wallm, wt, 2.2, [(a, b, c - F[0] + .1, d - F[0] + .1) for a, b, c, d in hol] if not LO else (), at=(seed * 1.7, 0))
    belt(Q, 0, W, F[0] - .02, F[0] + .26, .20, trim, .16, seed); Q.b2((0, -1.5, -1.06), (W, F[0] + .1, -1.0), 'coat', '#101213', 0); Q.b2((0, F[0] - .2, -1.0), (W, F[0] - .05, -.05), 'coat', '#1a1c1b', 0)
    if not shops: sheet(Q, (0, -2, 0), (W, 0, 0), (0, F[0] + 2, 0), wallm, wt, 2.4, at=(seed, 0))
    if pier:
        for i in range(bays + 1): x = min(max(bw * i, .22), W - .22); Q.b2((x - .22, F[0] + .26, -.02), (x + .22, H + .5, .16), wallm, wt, .01); Q.b2((x - .27, H + .5, -.3), (x + .27, H + .75, .24), 'stone', trim, .03); ledge(Q, (x - .27, H + .747, -.3), (x + .27, H + .747, -.3), (0, 0, 1), 0, .54, .22, i, .3)
        y = F[0]
        for f, h in enumerate(F[1:]):
            y += h
            for i in range(bays): f < len(F) - 2 and Q.b2((bw * i + .24, y - .34, -.02), (bw * (i + 1) - .24, y + .5, .05), 'stone', trim, .02); LO or f < len(F) - 2 and [Q.b2((bw * i + .24 + (bw - .48) * (k + .15) / 4, y - .24, .05), (bw * i + .24 + (bw - .48) * (k + .85) / 4, y + .38, .075), 'stone', trim, .012) for k in range(4)]
    if corn and not pier: cornice(Q, 0, W, H - 1.0, trim, seed=seed, metal=seed % 2 == 0)
    elif len(F) > 3: belt(Q, 0, W, H - .55, H - .30, .14, trim, .12, seed + 5)
    A = 0
    for (w, card, k, awn) in shops: shop(Q, A, A + w, F[0], card, seed * 3 + int(A), None, k, awn, 'stone', trim); A += w
    esc is not None and escape(Q, esc, [sum(F[:i + 1]) + .55 for i in range(len(F) - 1)], seed=seed); body(Q, W, H, D, tint=wt, mat=wallm, sides=sides, seed=seed); return Q
# ---- the houses. West side looks east: yaw P2, its left foot is at the southern... at +z; east side looks west
SW, SN = Mesh('b_south'), Mesh('b_north'); X0, X1 = 20.02, 59.98
def west(Q, z1, M=None): M = M or (SW if z1 > -148 else SN); M.merge(Q, (X0, road(z1) - .05, z1), P2)      # local x runs to -z
def east(Q, z0, M=None): M = M or (SW if z0 > -148 else SN); M.merge(Q, (X1, road(z0) - .05, z0), -P2)    # local x runs to +z
q = house(12.4, [4.4, 3.6, 3.5, 3.5, 3.6], 5, seed=3, shops=((7.2, 's_drug', 'win', True), (5.2, 's_barb', 'win', False)), esc=8.7, sides=(0, 1)); west(q, -106.4)
def theatre():
    Q = Mesh('t'); W, H = 14., 15.6; T = '#d8c9a8'; wm = 'plaster'; hol = [(4.0, 10.0, 7.2, 12.2)]; sheet(Q, (0, -1, 0), (W, 0, 0), (0, H + 1, 0), 'stone', T, 1.6, [(1.6, 12.4, 0, 4.9), (4.0, 10.0, 8.2, 13.2)] if not LO else ()); pane(Q, (7, 9.7, -.3 if not LO else .02), 6, 5, 1)
    for x in (1.0, 3.2, 10.8, 13.0): Q.b2((x - .42, 5.6, -.05), (x + .42, 14.0, .28), 'stone', '#e0d4b8', .03); LO or [Q.b2((x - .30 + .22 * k, 6.1, .28), (x - .18 + .22 * k, 13.4, .32), 'stone', '#e0d4b8', .01) for k in range(3)]; Q.b2((x - .55, 14.0, -.05), (x + .55, 14.5, .42), 'stone', '#e0d4b8', .04)
    LO or [Q.b2((4 + 6 * k / 6 - .05, 7.2, -.32), (4 + 6 * k / 6 + .05, 12.2, -.2), 'coat', '#4a3a2c', 0) for k in range(1, 6)]; [Q.b2((4, y - .05, -.32), (10, y + .05, -.2 if not LO else .06), 'coat', '#4a3a2c', 0) for y in ((8.4, 9.7, 11.) if not LO else (9.7,))]; Q.b2((3.8, 7.0, -.3), (10.2, 7.2, .25), 'stone', '#e0d4b8', .03); ledge(Q, (3.8, 7.197, -.2), (10.2, 7.197, -.2), (0, 0, 1), 0, .45, .2, 2)
    if not LO:
        for o, u, v in (((4, 7.2, 0), (0, 0, -.3), (0, 5, 0)), ((10, 7.2, -.3), (0, 0, .3), (0, 5, 0)), ((4, 12.2, -.3), (6, 0, 0), (0, 0, .3))): sheet(Q, o, u, v, 'stone', T, 9)
        [Q.lathe([(.30, 0), (.34, .05), (.24, .09), (.10, .12)], 14, 'stone', '#e0d4b8', (x, 13.05, 0), (P2, 0, 0)) for x in (4.6, 5.8, 7, 8.2, 9.4)]
    cornice(Q, 0, W, H - 1.1, '#e0d4b8', .7, 1.1, 21, .5); Q.b2((3, H, -.5), (11, H + 1.5, .1), 'stone', T, .03); Q.b2((5, H + 1.5, -.5), (9, H + 2.4, .15), 'stone', T, .04); ledge(Q, (5, H + 2.397, -.5), (9, H + 2.397, -.5), (0, 0, 1), 0, .65, .3, 8); [ledge(Q, (a, H + 1.497, -.5), (b, H + 1.497, -.5), (0, 0, 1), 0, .6, .3, 8) for a, b in ((3, 5), (9, 11))]
    # canopy with the letters somebody left up; doors under it
    Q.b2((1.2, 4.15, .0), (12.8, 5.15, 3.0), 'coat', '#3c1a17', .05); [Q.b2((1.14, y, 0), (12.86, y + .09, 3.06), 'metal', '#8a7444', .02) for y in (4.08, 5.12)]; cd(Q, (7, 4.65, 3.006), 8.6, 'marq'); [cd(Q, (x, 4.65, 1.5), 2.6, 'orph', (0, s * P2, 0)) for x, s in ((1.194, -1), (12.806, 1))]; cap(Q, 1.2, 12.8, .0, 3.0, lambda x, z: np.zeros_like(x) + 5.2, .42, step=.5, seed=6); icicles(Q, (1.3, 4.1, 2.98), (12.7, 4.1, 2.98), 34, .8, 4); [Q.strut((x, 5.2, 2.6), (x, 8.2, .1), .03, .03, 'coat', DRK) for x in (2.4, 11.6)]
    for i in range(6 if not LO else 3): n = 6 if not LO else 3; [lampof(Q, 'fail', lambda q: None)]; [Q.lathe([(.05, 0), (.045, -.05), (.02, -.07)][::-1], 8, 'coat', '#b8b09a', (1.8 + 10.4 * i / (n - 1), 4.08, z)) for z in ((.6, 1.4, 2.2) if not LO else ())]
    Q.b2((1.6, -.5, -1.3), (12.4, 4.1, -1.2), 'coat', '#1b1817', 0); [sheet(Q, (x, -.5, -1.25 if s > 0 else 0), (0, 0, 1.25 * s), (0, 4.6, 0), 'stone', T, 2) for x, s in ((12.4, 1), (1.6, -1))] if 0 else None
    for i in range(6): x = 2.2 + 1.62 * i + (.4 if i > 2 else 0); Q.b2((x, -.4, -1.2), (x + 1.35, 2.45, -1.12), 'coat', '#5a2a22', .015); pane(Q, (x + .675, 1.55, -1.112), .95, 1.25, i, 0, i == 4); LO or Q.b2((x + .1, .92, -1.12), (x + 1.25, .98, -1.05), 'metal', '#8f7a48', .01)
    for x, k in ((1.62, 'pic0'), (12.38, 'pic1')): Q.b2((x - .02, -.5, -1.25), (x + .02, 4.1, 0), 'stone', T, 0)
    Q.b2((6.35, -.5, -1.15), (7.65, 2.7, .1), 'coat', '#6a4a2c', .03); pane(Q, (7, 1.7, .104), 1.0, 1.1, 2); Q.b2((6.25, 2.7, -1.15), (7.75, 2.85, .2), 'metal', '#8f7a48', .02); ledge(Q, (1.7, .0, -1.1), (12.3, .0, -1.1), (0, 0, 1), 0, 2.4, .55, 3, .5); sheet(Q, (1.6, 4.1, -1.2), (10.8, 0, 0), (0, 0, 1.25), 'plaster', '#8f8878', 3)
    vsign(Q, .9, 6.2, 14.6, 'ORPHEUM', 1.1, '#6a221c'); body(Q, W, H, 16., mat='brick', sides=(1, 1), seed=5); return Q
west(theatre(), -118.8)
def modern():  # what the forties put into a gap: glass, thin metal, a sign that needs power
    Q = Mesh('g'); W, H = 9.2, 19.; F = 3.4; n = 6; c = '#4c5256'; Q.b2((0, -1, -.4), (W, H, -.2), 'coat', '#14181a', 0)
    for f in range(5):
        for i in range(n): w = W / n; f or i in (2,) or True; pane(Q, (w * (i + .5), .35 + F * f + F / 2 + (.45 if f == 0 else .45), -.02), w, F - .5 + (.5 if f == 0 else 0), f * 3 + i, 0, (f * 7 + i * 3) % 11 == 0, i % 2 == 0)
        Q.b2((0, F * (f + 1) + .30 - .05, -.05), (W, F * (f + 1) + .85, .06), 'coat', '#7d8486', .01); ledge(Q, (0, F * (f + 1) + .847, -.02), (W, F * (f + 1) + .847, -.02), (0, 0, 1), 0, .10, .10, f, .6)
    for i in range(n + 1): x = min(max(W * i / n, .04), W - .04); Q.b2((x - .04, -1, -.03), (x + .04, H - .3, .14), 'coat', c, 0)
    Q.b2((0, H - 1.05, -.4), (W, H, .1), 'coat', '#7d8486', .02); ledge(Q, (0, H - .003, -.4), (W, H - .003, -.4), (0, 0, 1), 0, .5, .3, 9); Q.b2((.3, 3.35, .05), (W - .3, 4.05, .55), 'coat', '#1c1f21', .02); cd(Q, (W / 2, 3.7, .556), 4.6, 's_cafe'); ledge(Q, (.3, 4.047, .05), (W - .3, 4.047, .05), (0, 0, 1), 0, .5, .26, 6); icicles(Q, (.4, 3.36, .5), (W - .4, 3.36, .5), 18, .5, 7)
    Q.b2((3.2, -.5, -.1), (4.4, 2.5, .1), 'coat', '#2a2e30', .02); pane(Q, (3.8, 1.3, .104), 1.0, 2.2, 1); body(Q, W, H, 12., mat='stone', tint='#8f918e', sides=(1, 1), seed=2); return Q
west(modern(), -132.8)
def bank():
    Q = Mesh('k'); W, H = 15., 12.4; T = '#d9d2c4'; hol = []; X = [3.0, 6., 9., 12.]; Q.b2((0, -1, -.1), (W, 1.1, .30), 'stone', '#c4bdae', .04); ledge(Q, (0, 1.097, .0), (W, 1.097, .0), (0, 0, 1), 0, .3, .16, 1)
    for i, x in enumerate((4.5, 10.5)): hol += [win(Q, x, 1.9, 1.7, 5.6, 900 + i, T, '#5a4a34', 'grid', .45, True, False, True, False, 'stone', T)]
    for i, x in enumerate((1.4, 13.6)): hol += [win(Q, x, 2.2, 1.0, 2.2, 910 + i, T, '#5a4a34', 'sash', .3, True, True, True, False, 'stone', T)]
    hol += [(6.4, 8.6, 1.0, 5.2)]; sheet(Q, (0, -1, 0), (W, 0, 0), (0, H + 1, 0), 'stone', T, 1.8, [(a, b, c + 1, d + 1) for a, b, c, d in hol] if not LO else ())
    for x in X: Q.lathe([(.62, 1.1), (.62, 1.3), (.54, 1.42), (.58, 1.55), (.47, 1.7), (.465, 5.), (.40, 8.6), (.46, 8.7), (.42, 8.85), (.58, 9.15), (.62, 9.2), (.62, 9.45)], 24 if not LO else 9, 'stone', T, (x, 0, .28)); pack(Q, x, .28, 1.6, 8.4, .47, x, 1.9, .7, .05)
    Q.b2((1.9, 9.45, -.1), (13.1, 10.0, .82), 'stone', T, .04); Q.b2((1.95, 10.0, -.1), (13.05, 10.9, .74), 'stone', T, .02); cd(Q, (7.5, 10.45, .745), 6.6, 's_bank'); cornice(Q, 1.6, 13.4, 10.9, T, 1.25, .8, 31, .5); Q.b2((0, 10.9, -.1), (W, 11.5, .35), 'stone', T, .04); Q.b2((0, 11.5, -.4), (W, H, .1), 'stone', T, .02); ledge(Q, (0, H - .003, -.4), (W, H - .003, -.4), (0, 0, 1), 0, .5, .3, 3)
    Q.b2((6.3, -.2, -.6), (8.7, 5.2, -.5), 'coat', '#17140f', 0); [Q.b2((7.5 + s * .04 if s > 0 else 6.55, .1, -.5), (8.45 if s > 0 else 7.46, 3.9, -.42), 'metal', '#6a5634', .02) for s in (-1, 1)]; LO or [Q.b2((7.5 + s * .5 - .32, y, -.42), (7.5 + s * .5 + .32, y + .8, -.38), 'metal', '#7d6640', .02) for s in (-1, 1) for y in (.4, 1.4, 2.4)]; [Q.b2((x, 0, -.55), (x + .25, 4.3, .14), 'stone', T, .02) for x in (6.2, 8.55)]; Q.b2((6.0, 4.2, -.5), (9.0, 4.55, .34), 'stone', T, .04); ledge(Q, (6., 4.547, -.4), (9., 4.547, -.4), (0, 0, 1), 0, .74, .24, 5)
    [Q.b2((5.4 - .3 * k, -.2, .2), (9.6 + .3 * k, .84 - .21 * k, .9 + .34 * k), 'stone', '#c4bdae', .02) for k in range(4)]; ledge(Q, (5.5, .84, .3), (6.9, .84, .3), (0, 0, 1), 0, .6, .2, 7); body(Q, W, H, 14., mat='brick', sides=(1, 1), seed=8); return Q
west(bank(), -142.); q = house(13.6, [4.5, 3.6, 3.5, 3.5, 3.5], 4, seed=8, shops=((7.4, 's_hard', 'shut', False), (6.2, 's_diner', 'win', True)), wt='#e6cec4', pier=True, trim='#cfc6b4', win_=('sash', 1.2, 1.9), sides=(1, 1)); tank(q, 9.5, 17.9, -8); west(q, -157.)
q = house(19.2, [4.6, 3.7, 3.6, 3.7], 5, seed=4, shops=((6.4, 's_book', 'win', True), (6.4, 's_laun', 'ply', False), (6.4, 's_flor', 'win', False)), wallm='obuff', wt='#efe6d6', trim='#d2c8b2', win_=('tri', 2.7, 2.0), sides=(1, 0)); west(q, -170.6)
q = house(15.6, [4.6, 3.6, 3.5, 3.5, 3.6], 4, seed=5, shops=((8.2, 's_music', 'win', True), (7.4, 's_tail', 'shut', False)), wallm='obuff', wt='#e6d8c4', trim='#c9bfa8', win_=('tri', 2.6, 2.0), sides=(0, 1), pier=False); east(q, -122.)
q = house(15.7, [4.4, 3.5, 3.4, 3.4], 5, seed=6, shops=((5.4, 's_pawn', 'win', False), (5.2, None, 'ply', False), (5.1, None, 'win', True)), esc=11.0, sides=(1, 0)); cd(q, (0.0 - .012, 9.4, -6.2), 9., 'ghost', (0, -P2, 0), None, '#d8cfc0'); east(q, -137.7)
def yardfront(z0, W, sign=None, dock=None, seed=0):  # one storey that closes the yard, .8 thick, looked at from both sides
    Q = Mesh('y'); H = 5.4; T = '#dcc4ba'
    for s in (0, 1):
        o = Mesh('o'); hol = [(dock[0], dock[1], -1, 4.1)] if dock else []; sheet(o, (0, -1, 0), (W, 0, 0), (0, H + 1, 0), 'brick', T, 1.8, hol if not LO or 1 else (), at=(seed + s, 0))
        for x in np.arange(.3, W, 3.1): o.b2((x - .26, -1, -.02), (x + .26, H - .3, .09), 'brick', T, .01)
        belt(o, 0, W, H - .32, H - .10, .13, TER, .10, seed); Q.merge(o, (0, 0, 0) if s == 0 else (W, 0, -.76), 0 if s == 0 else np.pi)
    Q.b2((-.04, H - .04, -.86), (W + .04, H + .14, .10), 'stone', TER, .03); ledge(Q, (-.04, H + .137, -.86), (W + .04, H + .137, -.86), (0, 0, 1), 0, .96, .34, seed, .5); [Q.b2((x - .01, -1, -.78), (x + .01, H, .02), 'brick', T, 0) for x in (0, W)]
    if dock:
        a, b = dock; [Q.b2((x, -1, -.8), (x + .12, 4.1, .04), 'coat', '#4a4c48', .01) for x in (a - .06, b - .06)]; Q.b2((a - .3, 4.05, -.8), (b + .3, 4.4, .08), 'coat', '#4a4c48', .02); n = 34 if not LO else 7
        for s in (1, -1): grid(Q, [[(x, y, -.38 + s * (.03 + (.02 if j % 2 else 0))) for x in (a, b)] for j, y in enumerate(np.linspace(-.6, 4.1, n + 1))], 'metal', '#8b908c', (0, 0, s), ang=30)
        ledge(Q, (a - .3, 4.397, 0), (b + .3, 4.397, 0), (0, 0, 1), 0, .10, .14, 3)
    if sign: cd(Q, (W / 2 if not dock else W * .5, 4.72, .012), min(W - 1.4, 7.4), sign)
    return Q
q = yardfront(-148., 9.7, 'freight', (2.6, 7.4), 1); east(q, -148., SW); q = yardfront(-166., 11.7, 'freight2', None, 2); east(q, -165.7, SN)
# posts of the yard's gate, a beam over it, one leaf of iron still on its hinge
for z in (-148.25, -153.75): SW.b2((59.7, 11.4, z - .32), (61.1, 17.9, z + .32), 'stone', '#b8b0a2', .03); SW.b2((59.6, 17.9, z - .42), (61.2, 18.1, z + .42), 'stone', TER, .04); flatcap(SW, 59.6, 61.2, z - .42, z + .42, 18.09, .26, step=.25, seed=int(z)); skirt(SW, rect(60.4, z, .72, .34), .6, .35, int(z))
SW.truss((60.4, 17.3, -148.4), (60.4, 17.3, -153.6), .4, .6, 5, 'coat', '#3a3836', .06, .04); ledge(SW, (60.2, 17.6, -153.5), (60.2, 17.6, -148.5), (1, 0, 0), 0, .4, .2, 3); SW.b2((59.98, 16.6, -152.6), (60.06, 17.5, -149.4), 'coat', '#2a3a4a', .01); cd(SW, (59.97, 17.05, -151), 3.0, 'parcel', (0, -P2, 0))
def leaf(M, at, yaw, w=2.4, h=3.0):
    Q = Mesh('l'); T = '#2e2d2c'; [Q.b2((x, 0, -.03), (x + .06, h, .03), 'coat', T, 0) for x in (0, w - .06)]; [Q.b2((0, y, -.03), (w, y + .06, .03), 'coat', T, 0) for y in (.05, 1.5, h - .06)]; [Q.cyl((x, .1, 0), (x, h + .16, 0), .012, 5, 'coat', T) for x in np.arange(.2, w - .1, .16 if not LO else .5)]; ledge(Q, (0, h - .01, -.03), (w, h - .01, -.03), (0, 0, 1), 0, .06, .08, 2); M.merge(Q, at, yaw)
leaf(SW, (61.2, 12.7, -148.6), -.12); leaf(SW, (61.3, 12.65, -153.4), .35)
q = house(11.9, [4.5, 3.6, 3.5, 3.5, 3.5], 4, seed=7, shops=((6.2, None, 'win', True), (5.7, None, 'shut', False)), pier=True, wt='#e2c6bc', trim='#d2c8b4', win_=('sash', 1.1, 1.8), sides=(1, 1)); tank(q, 6, 17.7, -8.5); east(q, -178.)
q = house(11.6, [4.5, 3.6, 3.5, 3.4], 4, seed=9, shops=((5.6, 's_cafe', 'ply', False), (6.0, None, 'win', False)), wallm='obuff', wt='#d8ccb8', esc=8.6, sides=(0, 0)); east(q, -189.6)
# two corner houses where the street narrows into the avenue: the street sees their flank, the hill their front
def corner(W, D, F, seed, bays, bd, flip):  # W along x, D along z; front to +z (the street), flank along the avenue
    Q = house(W, F, bays, seed=seed, shops=((W, None, 'win', True),), wt='#e2ccc2', trim='#d6ccb8', win_=('sash', 1.1, 1.8), sides=(0, 0), D=D); H = sum(F); return Q, H
def flank(W, F, bays, seed): Q = house(W, F, bays, seed=seed, shops=((W, None, 'win', False),), wt='#e2ccc2', trim='#d6ccb8', win_=('sash', 1.05, 1.8), sides=(0, 0), D=.5); return Q
CN = Mesh('b_corner'); F = [4.4, 3.5, 3.4, 3.4]
q, H = corner(11.5, 12., F, 12, 4, 3, 0); CN.merge(q, (19.75, 12.95, -189.58), 0); q = house(12., F, 4, seed=13, shops=((12., None, 'ply', False),), wt='#e2ccc2', trim='#d6ccb8', win_=('sash', 1.1, 1.8), sides=(0, 0), D=.6); CN.merge(q, (31.24, 12.95, -189.6), P2); q = house(11.5, F, 4, seed=14, shops=(), wt='#e2ccc2', trim='#d6ccb8', sides=(0, 0), D=.6); CN.merge(q, (31.24, 12.95, -201.6), np.pi)
F = [4.4, 3.5, 3.4, 3.4, 3.3]; q = house(12., F, 4, seed=15, shops=((12., None, 'win', True),), wallm='obuff', wt='#e2d6c2', win_=('sash', 1.1, 1.8), sides=(0, 0), D=12.); CN.merge(q, (58.72, 12.95, -201.6), -P2); q = house(12., F, 4, seed=16, shops=(), wallm='obuff', wt='#e2d6c2', sides=(0, 0), D=.6); CN.merge(q, (70.7, 12.95, -201.6), np.pi); Q = Mesh('w'); sheet(Q, (0, -1, 0), (2, 0, 0), (0, sum(F) + 1, 0), 'obuff', '#e2d6c2', 3); Q.cyl((1.3, .3, .12), (1.3, 16.5, .12), .07, 9, 'coat', '#5c6460'); CN.merge(Q, (58.72, 12.95, -189.59))
for x, z, m, t in ((31.10, -189.72, 'brick', '#e2ccc2'), (31.10, -201.46, 'brick', '#e2ccc2'), (58.86, -189.74, 'obuff', '#e2d6c2'), (58.86, -201.46, 'obuff', '#e2d6c2')): CN.b2((x - .16, 11.5, z - .16), (x + .16, 27.2, z + .16), m, t, .01)
# hotel: its front, the narrow house on its left, the gap on its right
HO = Mesh('b_hotel'); FR, EN = LAY['FRONT'], LAY['ENTRY']; ZF = -106.25; top = 32.4; Q = Mesh('h')  # local: x = 58 - X, looks to +z = -Z
lx = lambda x: 58 - x; holes = [(lx(b), lx(a), .85, 3.3) for a, b in FR] + [(lx(EN[1]), lx(EN[0]), 0., 2.6)]; T = '#ddd3c0'; WB = '#ecd0c4'
sheet(Q, (0, -.6, 0), (30, 0, 0), (0, 5.1, 0), 'stone', T, 1.5, [(a, b, c + .6 - (1. if c == 0 else 0), d + .6) for a, b, c, d in holes])
for a, b, c, d in holes[:-1]:
    d_ = .20
    for o, u, v in (((a, c, 0), (0, 0, -d_), (0, d - c, 0)), ((b, c, -d_), (0, 0, d_), (0, d - c, 0)), ((a, d, -d_), (b - a, 0, 0), (0, 0, d_))): sheet(Q, o, u, v, 'stone', T, 9)
    Q.b2((a - .16, c - .16, -.24), (b + .16, c, .14), 'stone', T, .025); ledge(Q, (a - .14, c - .004, -.14), (b + .14, c - .004, -.14), (0, 0, 1), 0, .27, .20, int(a * 3), .3); [Q.b2((p, c, -.02), (p + .16, d + .16, .07), 'stone', T, .02) for p in (a - .16, b)]; Q.b2((a - .16, d, -.02), (b + .16, d + .16, .07), 'stone', T, .02); Q.b2(((a + b) / 2 - .16, d - .02, 0), ((a + b) / 2 + .16, d + .34, .15), 'stone', T, .03); LO or icicles(Q, (a, c - .15, .12), (b, c - .15, .12), 7, .35, int(a))
Q.b2((0, -.8, -.02), (30, .62, .10), 'stone', '#b9b0a0', .02) if 0 else [Q.b2((a, -.8, -.02), (b, .58, .10), 'stone', '#b4ab9b', .02) for a, b in ((0, lx(EN[1]) - .5), (lx(EN[0]) + .5, 30))]
belt(Q, 0, 30, 4.1, 4.55, .30, T, .22, 77); ew = [(a, b) for a, b in ((lx(EN[1]), lx(EN[0])),)][0]
# front door: pilasters, a hood of iron and glass with the name on it
for x in (ew[0] - .42, ew[1] + .42): Q.b2((x - .34, -.5, -.02), (x + .34, 3.1, .24), 'stone', T, .03); Q.b2((x - .40, 3.1, -.02), (x + .40, 3.4, .32), 'stone', T, .04); Q.b2((x - .42, -.5, -.02), (x + .42, .4, .30), 'stone', '#b4ab9b', .03)
Q.b2((ew[0], 2.6, -.25), (ew[1], 3.4, .06), 'stone', T, .02); hx0, hx1 = ew[0] - 1.0, ew[1] + 1.0; [Q.strut((x, 5.6, .05), (x, 3.75, 2.2), .03, .03, 'coat', DRK) for x in (hx0 + .2, hx1 - .2)]; Q.b2((hx0, 3.45, .05), (hx1, 3.56, 2.45), 'coat', '#2a2c2b', .02); [Q.b2(l, h, 'coat', '#2a2c2b', .02) for l, h in (((hx0, 3.42, 2.38), (hx1, 4.0, 2.48)), ((hx0, 3.42, .1), (hx0 + .08, 4.0, 2.4)), ((hx1 - .08, 3.42, .1), (hx1, 4.0, 2.4)))]
cd(Q, ((hx0 + hx1) / 2, 3.72, 2.486), 3.7, 'regent'); cap(Q, hx0 + .05, hx1 - .05, .08, 2.42, lambda x, z: np.zeros_like(x) + 3.95, .40, step=.3, seed=9); icicles(Q, (hx0, 3.44, 2.44), (hx1, 3.44, 2.44), 22, .7, 2); [icicles(Q, (x, 3.44, .3), (x, 3.44, 2.3), 8, .4, 5) for x in (hx0 + .04, hx1 - .04)]; LO or [Q.b2((hx0 + .3 + k * .62, 3.40, .2), (hx0 + .36 + k * .62, 3.46, 2.4), 'coat', DRK, 0) for k in range(7)]
# upper floors: ten bays, three windows wide in the middle, brick with buff quoins and a crown
ys = [4.9, 8.4, 11.9, 15.4]; hol = []
for f, y in enumerate(ys):
    for i in range(10):
        x = 1.6 + i * 2.978; hol.append(win(Q, x, y + .75, 1.25, 2.0 if f < 3 else 1.7, 2000 + f * 40 + i, T, wt=WB, ply=(f * 7 + i * 3) % 17 == 2)); f == 0 and not LO and Q.b2((x - .8, y + 2.98, 0), (x + .8, y + 3.10, .16), 'stone', T, .02)
sheet(Q, (0, 4.5, 0), (30, 0, 0), (0, 16, 0), 'brick', WB, 2.2, [(a, b, c - 4.5, d - 4.5) for a, b, c, d in hol] if not LO else ()); belt(Q, 0, 30, 15.0, 15.28, .16, T, .14, 78); cornice(Q, 0, 30, 19.2, T, .85, 1.25, 79, .7)
for x in (0, 30):
    for k in range(18 if not LO else 0): w = .62 if k % 2 else .42; Q.b2((x if x < 1 else x - w, 4.6 + k * .58, -.02), (x + w if x < 1 else x, 4.6 + k * .58 + .55, .05), 'stone', T, .012)
Q.b2((11, 20.45, -.5), (19, 21.9, .06), 'brick', WB, .02); Q.b2((10.8, 21.9, -.6), (19.2, 22.15, .16), 'stone', T, .04); ledge(Q, (10.8, 22.147, -.6), (19.2, 22.147, -.6), (0, 0, 1), 0, .76, .34, 6)
vsign(Q, 24.3, 8.0, 18.2, 'REGENT', 1.25, '#1f2a30'); vsign(Q, 24.3, 6.2, 7.9, 'THE', .8, '#1f2a30') if 0 else None; Q.cyl((.5, .4, .12), (.5, 19, .12), .07, 9, 'coat', '#5c6460'); Q.lathe([(.30, -.1), (.22, .08), (.12, .24), (.07, .34)], 9, 'ice', '#dcebf2', (.5, .1, .3), capt=False)
body(Q, 30, 20.6, 26., y0=-1, sides=(1, 1), tint=WB, seed=17); tank(Q, 7, 20.2, -14); HO.merge(Q, (58, 12, ZF), np.pi)
q = house(8.1, [4.4, 3.5, 3.4, 3.4], 3, seed=18, shops=((8.1, None, 'ply', True),), wt='#dec4ba', win_=('sash', 1.05, 1.8), sides=(1, 0), D=10.); HO.merge(q, (28.05, 12, -106.42), np.pi)
Q = Mesh('g'); Q.b2((-.35, -1, -3), (0.02, 14.4, .02), 'brick', BRK, 0); Q.b2((2.38, -1, -3), (2.42, 14.4, .02), 'brick', BRK, 0); Q.b2((2.38, -1, -.2), (2.8, 14.4, .02), 'brick', BRK, 0); sheet(Q, (0, -1, 0), (2.4, 0, 0), (0, 15.5, 0), 'brick', BRK, 2.2); Q.b2((.55, -.4, -.05), (1.75, 2.35, .05), 'coat', '#3a4a44', .02); Q.b2((.45, 2.35, -.02), (1.85, 2.6, .10), 'stone', T, .02); ledge(Q, (.45, 2.597, 0), (1.85, 2.597, 0), (0, 0, 1), 0, .1, .1, 2); cd(Q, (1.15, 1.6, .056), .6, 'd3'); Q.b2((0, 14.4, -10), (2.4, 14.6, .1), 'stone', T, .02); ledge(Q, (0, 14.597, -.5), (2.4, 14.597, -.5), (0, 0, 1), 0, .6, .3, 3); HO.merge(Q, (60.4, 12, -106.42), np.pi)
S = [SW, SN, CN, HO]
for M in S: M.bake(18 if not LO else 8, 1.3, None, .30)
out('regent', S, cell=.09)
