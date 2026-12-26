# The street of kitchenware: eleven blocks of shops under signs and small canopies, their wet roofs, two iron stairs, the hall of machines, everything that stands in the street. Run as said in tk_kit.py
from tk_kit import *
r = np.random.default_rng(31); B, G, F, V, H_ = Mesh('k_block'), Mesh('k_goods'), Mesh('k_floor'), Mesh('k_street'), Mesh('k_hall'); PLATE = ('#e9e6dc', '#dfe6e6', '#31507a', '#7a3a2c', '#2e3a34', '#c9a66a', '#e6d8c4', '#8fa9a4'); LMP = {'w': {}, 'e': {}}
for l in LAY['lights']:
    if l['id'].startswith('ka') and l['id'][2:].isdigit(): LMP['w' if l['p'][0] < -6 else 'e'][l['p'][2]] = (l['p'][1], l['color'])
hi = not LO; sg = {'w': 1, 'e': -1}
def lth(M, sd, pl, u, y, d, prof, mat='gloss', tint='#e9e6dc', seg=12, rot=(0, 0, 0)):
    if not hi and len(prof) > 3: q = max(prof, key=lambda t: t[0]); prof = [prof[0], q, (prof[-1][0], max(prof[-1][1], q[1]))]
    M.lathe(prof, int(seg * (.72 if d > -1.2 else .5)) if hi else 5, mat, tint, wp(sd, pl, u, y, d), rot, ang=45)
def goods(sd, pl, a, b, kind, y, d):  # one board of a shelf, filled
    u = a + .12
    while u < b - .12:
        w = .3
        if kind == 'plates':
            t = PLATE[int(r.integers(8))]; k = r.random()
            if k < .45: R = r.uniform(.09, .15); w = R * 2; n = int(r.integers(4, 14)); lth(G, sd, pl, u + R, y, d, [q for i in range(min(n, 3) if hi else 1) for q in ((R * .5, i * .022), (R, i * .022 + .016))] + [(R * .9, (min(n, 3) if hi else 4) * .022), (.004, (min(n, 3) if hi else 4) * .022 - .012)], tint=t)
            elif k < .75: R = r.uniform(.06, .09); w = R * 2; [lth(G, sd, pl, u + R, y + i * .045, d, [(R * .4, 0), (R * .8, .03), (R, .075), (R * .94, .075), (.004, .02)], tint=t) for i in range(int(r.integers(1, 3)) if hi else 1)]
            else: R = r.uniform(.12, .17); w = R * 2; f = FACE[FC[sd]]; lth(G, sd, pl, u + R, y + R + .01, d - .06, [(R * .5, 0), (R, .018), (R * .96, .024), (R * .55, .008), (.004, .008)], tint=t, seg=18, rot=(P2 - .22, 0, 0) if sd in 'ns' else (0, 0, -sg[sd] * (P2 - .22)))
        elif kind == 'pans':
            R = r.uniform(.10, .18); w = R * 2 + .02; h = r.uniform(.10, .30); m, t = (('metal', '#c4c8c8'), ('metal', '#b8875a'), ('iron', '#3a3c3e'))[int(r.choice(3, p=[.6, .22, .18]))]; lth(G, sd, pl, u + R, y, d, [(R * .96, 0), (R, .02), (R, h), (R * 1.04, h + .008), (R * .96, h + .008), (R * .94, .02), (.004, .02)] if r.random() < .5 else [(R * .96, 0), (R, .02), (R, h), (R * 1.04, h + .01), (R * .5, h + .045), (.02, h + .05), (.03, h + .08), (.004, h + .085)], m, t, 16)
            if hi: [G.tube([wp(sd, pl, u + R + s * R, y + h * .8, d - .03), wp(sd, pl, u + R + s * (R + .035), y + h * .82, d - .02), wp(sd, pl, u + R + s * (R + .035), y + h * .82, d + .02), wp(sd, pl, u + R + s * R, y + h * .8, d + .03)], .006, 5, m, t) for s in (-1, 1)]
        elif kind == 'food':  # wax food in bowls and on plates, tilted to the glass
            R = r.uniform(.09, .13); w = R * 2 + .02; k = int(r.integers(4)); lth(G, sd, pl, u + R, y, d, [(R * .45, 0), (R, .05 if k else .015), (R * .95, .055 if k else .02), (R * .8, .04 if k else .012), (.004, .04 if k else .012)], tint=('#a02c22', '#e9e6dc', '#22262a')[int(r.integers(3))]); t = ('#b8682a', '#d8b23c', '#7a3a1c', '#d8d2b0')[k]; lth(G, sd, pl, u + R, y + .03, d, [(R * .75, 0), (R * .6, .035), (.004, .05)], 'gloss', t)
            for _ in range(5 if hi else 0): p = np.array(wp(sd, pl, u + R + r.uniform(-.5, .5) * R, y + .065, d + r.uniform(-.5, .5) * R)); G.lathe([(.02, -.012), (.026, 0), (.018, .014), (.003, .018)], 7, 'gloss', ('#c23a24', '#e8e2c8', '#3f7a34', '#d88a3c', '#e8b040')[int(r.integers(5))], p)
        elif kind == 'boxes': w = r.uniform(.2, .42); h = r.uniform(.14, .32); onwall(G, sd, pl, u, u + w - .015, y, y + h, d - .13, d + .10, 'coat', ('#b0906a', '#a98760', '#d8d4c8', '#7a8a94')[int(r.integers(4))], .006)
        else: w = .5
        u += w + (r.uniform(.0, .05) if hi else r.uniform(.12, .35))
def shop(sd, pl, a, b, kind, sign, reg='nishi'):  # a front of glass with a lit window behind; two metres deep
    y1 = 2.75; T_ = ('#d9d4c6', '#c4cbc8', '#cfc6b2')[int(r.integers(3))]; D = -1.7
    for u, s in ((a, 1), (b, -1)): onwall(G, sd, pl, min(u, u + s * .05), max(u, u + s * .05), 0, y1, D, 0, 'coat', T_, 0)
    onwall(G, sd, pl, a, b, 0, y1, D - .05, D, 'coat', T_, 0); onwall(G, sd, pl, a, b, y1, y1 + .05, D, 0, 'coat', '#e2e0d8', 0); onwall(G, sd, pl, a, b, -.02, .03, D, 0, 'coat', '#8f8a80', 0); [lit(B, reg, lambda q: onwall(q, sd, pl, a + .4, b - .4, y1 - .05, y1 - .02, d - .03, d + .03, 'coat', '#ffffff', 0), '#eaf2ff', .8) for d in (-.5, -1.2)]
    n = max(2, round((b - a) / 1.15)); e = np.linspace(a, b, n + 1)
    onwall(B, sd, pl, a, b, .03, .10, -.12, -.02, 'metal', '#a4a9a8', .004); onwall(B, sd, pl, a, b, y1 - .30, y1 - .24, -.12, -.02, 'metal', '#a4a9a8', .004); onwall(B, sd, pl, a, b, .10, y1 - .3, -.075, -.065, 'tk_glass', '#ffffff', 0); onwall(B, sd, pl, a, b, y1 - .24, y1, -.075, -.065, 'tk_glass', '#ffffff', 0); [onwall(B, sd, pl, c - .03, c + .03, .03, y1, -.12, -.02, 'metal', '#a4a9a8', .004) for c in e]
    for q in e[1:-1]: onwall(B, sd, pl, q + .06, q + .09, .9, 1.3, -.03, .015, 'metal', '#d5d8d8', .004)
    if kind == 'knives':
        onwall(G, sd, pl, a + .2, b - .2, .8, 2.3, D, D + .06, 'wood', '#6d5138', .006); u = a + .4
        while u < b - .35: l = r.uniform(.22, .42); y = r.uniform(1.75, 1.95); G.add([wp(sd, pl, u, y - l, D + .10), wp(sd, pl, u + .05, y - l + .05, D + .10), wp(sd, pl, u + .055, y, D + .10), wp(sd, pl, u, y, D + .10)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'metal', '#d8dcdc'); onwall(G, sd, pl, u + .008, u + .038, y, y + .13, D + .085, D + .115, 'wood', '#8a6a48', .004); u += .11 if hi else .33
        onwall(G, sd, pl, a + .3, b - .3, .03, .85, -1.0, -.45, 'wood', '#8a7050', .01); goods(sd, pl, a + .35, b - .35, 'boxes', .85, -.72)
    else:
        for y in (.32, .82, 1.32, 1.82):
            onwall(G, sd, pl, a + .1, b - .1, y - .03, y, D + .02, D + .42, 'wood' if kind != 'pans' else 'metal', '#b08a5c' if kind != 'pans' else '#b0b4b2', .004); goods(sd, pl, a + .12, b - .12, 'boxes' if y > 1.5 and r.random() < .4 else kind, y, D + .22)
        for y, d in ((.45, -.62), (.70, -.88)): onwall(G, sd, pl, a + .15, b - .15, .03, y, d - .18, d + .16, 'fabric', '#b8c0bc' if kind == 'food' else '#5a2c28', .008); goods(sd, pl, a + .2, b - .2, kind, y, d)
    awn(sd, pl, a, b, kind); w = min(b - a - .5, 3.6); k = CD[sign]; h = min(.66, w * (k[3] - k[1]) / (k[2] - k[0])); w = h * (k[2] - k[0]) / (k[3] - k[1]); onwall(B, sd, pl, a, b, 2.80, 3.62, -.1, .05, 'metal', '#7c8283', .01); f = P2 * sg[sd]; boxsign(B, wp(sd, pl, (a + b) / 2, 3.24, .16), w, h, .18, sign, reg, f, 1)
import warnings; warnings.simplefilter('error', RuntimeWarning)
def awn(sd, pl, a, b, kind):  # canopy of cloth or of corrugated plastic on rods
    if kind in ('food', 'knives', 'plates'):
        c1, c2 = {'food': ('#a83a2c', '#d8d2c2'), 'knives': ('#28405e', '#28405e'), 'plates': ('#3a6a4a', '#d8d2c2')}[kind]; n = max(3, int((b - a) / .42)) if hi else 5; e = np.linspace(a + .08, b - .08, n + 1)
        for i in range(n): t = c1 if i % 2 else c2; q = [wp(sd, pl, e[i], 2.98, .02), wp(sd, pl, e[i + 1], 2.98, .02), wp(sd, pl, e[i + 1], 2.60, 1.05), wp(sd, pl, e[i], 2.60, 1.05), wp(sd, pl, e[i + 1], 2.40, 1.07), wp(sd, pl, e[i], 2.40, 1.07)]; G.add(q, [[0, 1, 2, 3], [3, 2, 1, 0], [3, 2, 4, 5], [5, 4, 2, 3]], 'fabric', t)
        [B.tube([wp(sd, pl, u, 2.97, .03), wp(sd, pl, u, 2.59, 1.04)], .014, 6, 'metal', '#b9bdbc') for u in (a + .1, (a + b) / 2, b - .1)]; B.tube([wp(sd, pl, a + .08, 2.59, 1.04), wp(sd, pl, b - .08, 2.59, 1.04)], .014, 6, 'metal', '#b9bdbc')
    else:
        q = [wp(sd, pl, a, 2.95, .02), wp(sd, pl, b, 2.95, .02), wp(sd, pl, b, 2.72, 1.6), wp(sd, pl, a, 2.72, 1.6)]; B.add(q, [[0, 1, 2, 3], [3, 2, 1, 0]], 'corr', '#8fa6a4'); onwall(B, sd, pl, a, b, 2.64, 2.76, 1.56, 1.62, 'metal', '#9aa19f', .006)
        for u in np.linspace(a + .15, b - .15, max(2, round((b - a) / 2)) + 1): B.strut(wp(sd, pl, u, 2.90, .02), wp(sd, pl, u, 2.68, 1.58), .05, .05, 'metal', '#8a9290'); B.tube([wp(sd, pl, u, 4.0, .04), wp(sd, pl, u, 2.76, 1.55)], .010, 5, 'metal', '#b9bdbc')
def shutter(sd, pl, a, b, t, sign=None):
    onwall(B, sd, pl, a, b, 0, 2.75, -.14, -.08, 'shut', t, 0); [onwall(B, sd, pl, c - .04, c + .04, 0, 2.75, -.1, .0, 'metal', '#8a908e', .006) for c in (a + .04, b - .04)]; onwall(B, sd, pl, a, b, 2.72, 3.10, -.1, .10, 'metal', '#8a908e', .01); onwall(B, sd, pl, a + .1, b - .1, .0, .07, -.1, -.03, 'metal', '#a4a9a8', .004); drips(B, sd, pl, a, b, 2.7, 1.8, 3, int(a * 10) & 1023, d=-.07)
    onwall(B, sd, pl, a, b, 3.10, 3.75, -.1, .02, 'metal', '#5c6467', .008); sign and card(B, sd, pl + sg[sd] * .02, (a + b) / 2, 3.42, min(b - a - .4, 2.6), sign, d=.008); r.random() < .6 and card(B, sd, pl - sg[sd] * .08, a + (b - a) * .7, 1.5, 1.0, 'closed', d=.012)
def window(sd, pl, a, b, y0, y1, on, reg='nishi'):
    onwall(B, sd, pl, a, b, y0, y1, -.24, -.20, 'gloss', '#0b0f13', 0)
    if on: lit(B, reg, lambda q: onwall(q, sd, pl, a + .05, b - .05, y0 + .05, y1 - .05, -.20, -.19, 'coat', '#ffffff', 0), ('#ffcf96', '#dfeaff', '#ffb070')[int(r.integers(3))], .03)
    else: onwall(B, sd, pl, a + .04, a + (b - a) * r.uniform(.2, .5), y0 + .04, y1 - .04, -.20, -.185, 'fabric', ('#c9c2ae', '#8a9aa0', '#a8875a')[int(r.integers(3))], 0)
    m = (a + b) / 2; [onwall(B, sd, pl, c, d, e, f, -.20, -.10, 'metal', '#b0b5b3', .004) for c, d, e, f in ((a, a + .05, y0, y1), (b - .05, b, y0, y1), (a, b, y0, y0 + .05), (a, b, y1 - .05, y1), (m - .03, m + .03, y0, y1))]; onwall(B, sd, pl, a - .06, b + .06, y0 - .07, y0, -.1, .07, 'metal', '#9aa09e', .006)
    if r.random() < .4 and hi: [onwall(B, sd, pl, c - .008, c + .008, y0 + .05, y0 + .75, .10, .116, 'metal', '#8a908e', 0) for c in np.arange(a, b + .01, .11)]; [onwall(B, sd, pl, a - .02, b + .02, y, y + .03, .09, .125, 'metal', '#8a908e', 0) for y in (y0 + .03, y0 + .75)]; [onwall(B, sd, pl, c - .012, c + .012, y0 + .3, y0 + .33, 0, .1, 'metal', '#8a908e', 0) for c in (a, b)]
def ac(M, p, yaw=0, y=0):  # outdoor unit .8 x .3 x .55, looks to +z
    Q = Mesh('q'); Q.b2((-.4, .06, -.15), (.4, .60, .15), 'coat', '#c9c7ba', .02); Q.lathe([(.21, 0), (.21, .006), (.17, .008), (.004, .004)], 16, 'dark', '#23272a', (-.10, .33, .15), (P2, 0, 0)); hi and [Q.lathe([(R, 0), (R + .006, .004), (R, .008)], 16, 'metal', '#b9bdbc', (-.10, .33, .158), (P2, 0, 0), capb=False, capt=False) for R in (.05, .10, .15, .20)]; [Q.b2((s * .3 - .03, 0, -.15), (s * .3 + .03, .06, .15), 'coat', '#4c5052', 0) for s in (-1, 1)]; M.merge(Q, p, yaw)
FACES = {'w': ('plas', 'tile', 'corr'), 'e': ('tile', 'plas', 'wall')}; KN = ['plates', 'pans', 'food', None, 'pans', 'knives', 'plates', None, 'food', 'pans']; SGN = {'plates': ['chubo2', 'gyomu'], 'pans': ['chubo2', 'gyomu'], 'food': ['shoku2'], 'knives': ['chubo2']}; VS = {'plates': 'chubo', 'pans': 'chubo', 'food': 'shoku', 'knives': 'hocho', None: 'eigyo'}
NOTCH = {0: (103.16, 109.8), 10: (26.2, 32.64)}; cnt = 0
for i, (x0, x1, z0, z1, H, s) in enumerate(LAY['ROOFS']):
    sd = 'w' if s < 0 else 'e'; pl = x1 if s < 0 else x0; back = x0 if s < 0 else x1; f = P2 * sg[sd]; mt = FACES[sd][i % 3]; tn = {'plas': ('#c2b8a4', '#a8a498', '#b8a890'), 'tile': ('#b8a48e', '#8fa09a', '#a87f68'), 'corr': ('#9fb0a8', '#a89a84', '#8b9aa4'), 'wall': ('#bdb8ac',) * 3}[mt][(i // 3) % 3]; a, b = z0, z1; N_ = NOTCH.get(i)
    if N_: a, b = ((z0, N_[0]) if s < 0 else (N_[1], z1))
    m = max(2, round((b - a) / 4.4)); e = np.linspace(a, b, m + 1); holes = []; W_ = []
    for c, d in zip(e[:-1], e[1:]):
        holes.append((c + .16, d - .16, 0, 3.6)); w = 1.5; k = 2 if d - c > 3.8 else 1
        for q in np.linspace(c, d, k + 2)[1:-1]: W_.append((q - w / 2, q + w / 2, 4.75, min(H - .7, 6.05))); holes.append(W_[-1])
    wall(B, sd, pl, a, b, H, holes, mt, tn, 0, .24, 1.2)
    for c, d, y0, y1 in W_: window(sd, pl, c, d, y0, y1, r.random() < .5)
    for j, (c, d) in enumerate(zip(e[:-1], e[1:])):
        k = KN[cnt % len(KN)]; cnt += 1
        if k: shop(sd, pl, c + .16, d - .16, k, SGN[k][cnt % len(SGN[k])])
        else: shutter(sd, pl, c + .16, d - .16, ('#8f9a98', '#9aa08a', '#a0948a')[cnt % 3], ('gyomu', 'nishi', 'chubo2')[cnt % 3])
    near = [(z, y, c) for z, (y, c) in LMP[sd].items() if z0 - .3 < z < z1 + .3]
    for z, y, c in near:  # the sign that gives each lamp its colour hangs out over the pavement where the lamp is
        g = {'#4fd8ff': 'pachiv', '#ffa43c': 'glyph', '#ff5a86': 'pachi', '#ffc07a': 'shoku', '#6dff9c': 'chubo2', '#ff4a34': 'gyomu'}[c]; g = 'hocho' if g == 'pachiv' else 'glyph' if g == 'pachi' else g; k = CD[g]; asp_ = (k[3] - k[1]) / (k[2] - k[0]); w = min(.95, 1.75 / asp_); boxsign(B, wp(sd, pl, z, y + .55, .75), w, w * asp_, .16, g, 'nishi', 0, 2, '#3a3c40'); [B.tube([wp(sd, pl, z, y + .55 + q * w * asp_ * .4, 0), wp(sd, pl, z, y + .55 + q * w * asp_ * .4, .30)], .02, 6, 'metal', '#7c8283') for q in (-1, 1)]
        lit(B, 'nishi', lambda q: [q.tube([wp(sd, pl, z + s_ * .13, y + .55 - w * asp_ / 2 - .03, .3), wp(sd, pl, z + s_ * .13, y + .55 - w * asp_ / 2 - .03, 1.2)], .012, 6, 'coat', '#ffffff') for s_ in (-1, 1)], c, 1.6)
    # upper wall: units, pipes, a mast of cables, a vertical sign at the corner
    for q in np.arange(a + 1.2, b - .8, 3.4 if hi else 6.8): z = q + r.uniform(-.3, .3); ac(B, wp(sd, pl, z, 3.86, .22), f); hi and pipe(B, [wp(sd, pl, z + .45, 4.1, .10), wp(sd, pl, z + .62, 4.1, .06), wp(sd, pl, z + .62, H - .1, .06)], .022, '#c9c4b2', 'coat', flange=9)
    [pipe(B, [wp(sd, pl, u, H - .05, .08), wp(sd, pl, u, .05, .08)], .045, '#8a8e88', 'coat', flange=9) for u in (a + .07, b - .07)]; onwall(B, sd, pl, a, b, H - .02, H + .12, -.25, .12, 'metal', '#7f8583', .01); onwall(B, sd, pl, a - .02, b + .02, 3.62, 3.74, -.05, .14, 'metal', '#6c7270', .01); drips(B, sd, pl, a, b, H - .05, 2.2, int((b - a) / 1.6), i * 7 + 3)
    # other three sides and the roof
    X = (min(pl, back), max(pl, back)); [wall(B, q, p, *X, H, [], mt if q == 'n' else 'plas', '#8f8a80', 0, .1, 2.4) for q, p in (('n', z1), ('s', z0))]; hi and [drips(B, q, p, *X, H - .1, 3, 4, i * 11 + (q == 'n')) for q, p in (('n', z1), ('s', z0))]; wall(B, 'e' if s < 0 else 'w', back, z0, z1, H, [], 'plas', '#8f8a80', 0, .1, 3.)
    for (u0, u1, w0, w1) in ([(X[0], X[1], z0, z1)] if not N_ else [(X[0], X[0] + 10, z0, z1), (X[0] + 10, X[1], z0, N_[0])] if s < 0 else [(X[0] + 2, X[1], z0, z1), (X[0], X[0] + 2, N_[1], z1)]): plane(B, (u0, H, w1), (u1 - u0, 0, 0), (0, 0, w0 - w1), 'wall', ('#6f7a78', '#7c786e', '#5e6e68')[i % 3], 2.4)
    for p, q in (((X[0], H, z0), (X[1], H + .12, z0 + .16)), ((X[0], H, z1 - .16), (X[1], H + .12, z1))): B.b2(p, q, 'metal', '#7f8583', .01) if not N_ or q[2] != (110 if s < 0 else 26.16) else None
    if N_:  # the stairwell cut out of the block
        xi = pl - sg[sd] * 2.0; wall(B, sd, xi, *N_, H, [], 'plas', '#a29c8e', 0, .1, 1.6); wall(B, 'n' if s < 0 else 's', N_[0] if s < 0 else N_[1], min(xi, pl), max(xi, pl), H - .02, [], 'plas', '#a29c8e', 0, .1, 1.6); st = [b_ for b_ in boxes('fire11') if (b_['x'] < 0) == (s < 0)]; xa, xb = st[0]['x'] - .9, st[0]['x'] + .9; dz = -1 if s < 0 else 1; za = st[0]['z'] - dz * .16
        for b_ in st: y = b_['y'] + b_['hy']; B.b2((xa + .05, y - .045, b_['z'] - .19), (xb - .05, y, b_['z'] + .19), 'tread', '#b8bcba', .004); hi and B.b2((xa + .05, y - .05, b_['z'] - dz * .19 - .012), (xb - .05, y + .003, b_['z'] - dz * .19 + .012), 'coat', '#c2a02e', 0)
        for x in (xa + .02, xb - .02): B.strut((x, .02, za), (x, 7.0, za + dz * 6.4), .05, .26, 'iron', '#5b6a62'); P = [np.array((x, .35 + .92, za + dz * .1)), np.array((x, 7. + .92, za + dz * 6.3))]; [B.tube([p + (0, h, 0) for p in P], .021, 8, 'iron', '#8a9a90') for h in (0, -.42)]; [B.tube([P[0] * (1 - t) + P[1] * t, P[0] * (1 - t) + P[1] * t - (0, 1.0, 0)], .018, 6, 'iron', '#8a9a90') for t in np.linspace(0, 1, 6)]
        card(B, sd, xi, (N_[0] + N_[1]) / 2, 2.6 if s < 0 else 6., 1.2, 'ashi'); card(B, sd, xi, (N_[0] + N_[1]) / 2 + 1.6, 2.6, .9, 'tachi')
    # things on the roof
    far = back + (1.2 if s < 0 else -1.2)
    for z in np.arange(z0 + 1.4, z1 - 1, 1.15 if hi else 3.4): ac(B, (far, H, z), f)
    zt = (z0 + z1) / 2; tr = (back + (3.0 if s < 0 else -3.0)); [B.tube([(tr + q, H + .14, z0 + .5), (tr + q, H + .14, z1 - .5)], .035, 7, 'metal', '#9aa19f') for q in ((0, .12, .24) if hi else (0,))]; [B.b2((tr - .1, H, z - .05), (tr + .34, H + .10, z + .05), 'wall', '#8a867c', .01) for z in np.arange(z0 + 1, z1, 2.4)]
    ax, az = back + (2. if s < 0 else -2.), z1 - 1.2; B.cyl((ax, H, az), (ax, H + 3.2, az), .02, 6, 'metal', '#b9bdbc'); [B.tube([(ax - .5 + .1 * k, H + 2.4 + .12 * k, az), (ax + .5 - .1 * k, H + 2.4 + .12 * k, az)], .006, 4, 'metal', '#c9cccc') for k in range(5 if hi else 2)]
    B.lathe([(.16, 0), (.16, .5), (.26, .52), (.28, .62), (.16, .74), (.02, .78)], 14 if hi else 7, 'metal', '#a4a9a8', (back + (4.4 if s < 0 else -4.4), H, zt)); 
    if i % 3 == 1 and hi: xl = back + (5. if s < 0 else -5.); [B.cyl((xl, H, z), (xl, H + 1.8, z), .025, 7, 'metal', '#b9bdbc') for z in (zt - 1.4, zt + 1.4)]; [B.tube([(xl, H + y, zt - 1.6), (xl, H + y, zt + 1.6)], .014, 6, 'metal', '#c9cccc') for y in (1.35, 1.72)]
for b in boxes('plank'): (x0, y0, z0), (x1, y1, z1) = lo_hi(b); [B.b2((x0 + k * .335, y0, z0), (x0 + k * .335 + .32, y1 - .008 * (k == 1), z1), 'wood', '#7d6a50', .006) for k in range(3)]; [B.b2((x0 + .02, y0 - .30, z - .06), (x1 - .02, y0, z + .06), 'wood', '#5c4c38', .008) for z in (z0 + .1, z1 - .1)]
for b in boxes('tank11'):  # panel tank on a frame of angle iron
    (x0, y0, z0), (x1, y1, z1) = lo_hi(b); B.b2((x0 + .03, y0 + .20, z0 + .03), (x1 - .03, y1, z1 - .03), 'plas', '#c4cbc2', .02); [B.b2((x, y0 + .2, z0), (x + .035, y1 + .02, z1), 'coat', '#a8b0a6', .004) for x in np.linspace(x0, x1 - .035, 4)]; [B.b2((x0, y, z0), (x1, y + .035, z1), 'coat', '#a8b0a6', .004) for y in (y0 + .2, (y0 + .2 + y1) / 2, y1 - .02)]; [B.b2((x0, y0, z), (x1, y0 + .2, z + .1), 'iron', '#5b6a62', .006) for z in (z0 + .05, z1 - .15)]; B.lathe([(.25, 0), (.25, .05), (.2, .07)], 16, 'coat', '#8a94a0', ((x0 + x1) / 2 + .3, y1, b['z'])); pipe(B, [(x1 - .2, y0 + .3, z1 - .02), (x1 - .2, y0 + .3, z1 + .22), (x1 - .2, y0 + .08, z1 + .22), (x0 - .4, y0 + .08, z1 + .22)], .03, '#9aa19f', 'metal', flange=9)
# the cook on the roof: a head of painted plaster five metres high, hat and all, on a frame
def cook(x, y, z, yaw):
    Q = Mesh('c'); S_ = 44 if hi else 14; el = lambda c, R, mat, t, n=22, rot=(0, 0, 0), flat=(1, 1, 1): (lambda q: Q.merge(q))((lambda q: (q.lathe([(max(.002, math.sin(a)), -math.cos(a)) for a in np.linspace(0, np.pi, n if hi else 7)], max(8, S_ if R[0] > .5 else 18 if hi else 8), mat, t, capb=False, capt=False), q.parts.update({m: [((p * np.array(R)) @ Rm(rot).T + np.array(c), (lambda N_: N_ / np.maximum(1e-6, np.linalg.norm(N_, axis=-1, keepdims=True)))(N / np.array(R)) @ Rm(rot).T, U, C, (e * np.array(R)) @ Rm(rot).T + np.array(c), o) for p, N, U, C, e, o in v] for m, v in q.parts.items()}), q)[-1])(Mesh('e')))
    SK, HAIR = '#d8a27c', '#2a201c'; el((0, 1.75, 0), (1.22, 1.45, 1.20), 'plas', SK, 34); el((0, .95, .28), (.86, .62, .86), 'plas', SK); el((0, 1.62, 1.24), (.23, .27, .28), 'plas', '#d09070'); [el((s * 1.2, 1.72, -.02), (.16, .32, .24), 'plas', '#cf9470') for s in (-1, 1)]; [el((s * .46, 1.96, 1.045), (.19, .10, .07), 'gloss', '#f2efe6') for s in (-1, 1)]; [el((s * .44, 1.95, 1.10), (.085, .092, .05), 'gloss', '#17120f') for s in (-1, 1)]; [Q.tube([(s * .22, 2.20, 1.13), (s * .46, 2.32, 1.06), (s * .74, 2.22, .92)], .055, 9, 'coat', HAIR) for s in (-1, 1)]; [el((s * .72, 1.35, .82), (.26, .22, .16), 'plas', '#dc9478') for s in (-1, 1)]
    Q.tube([(-.42, 1.17, 1.08), (-.22, 1.06, 1.15), (0, 1.03, 1.17), (.22, 1.06, 1.15), (.42, 1.17, 1.08)], .035, 8, 'coat', '#7a2a22'); [el((s * 1.0, 2.1, -.25), (.30, .60, .62), 'coat', HAIR) for s in (-1, 1)]; el((0, 1.95, -.42), (1.17, 1.05, .92), 'coat', HAIR)
    Q.lathe([(1.20, 2.55), (1.23, 2.62), (1.21, 3.45), (1.18, 3.5)], S_, 'plas', '#ece8dc', ang=40)
    for k in range(9): a = k * 2 * np.pi / 9; el((math.sin(a) * .78, 3.92 + .08 * math.sin(k * 2.3), math.cos(a) * .78), (.66, .62, .66), 'plas', '#ece8dc', 16)
    el((0, 4.2, 0), (1.05, .62, 1.05), 'plas', '#ece8dc'); hi and [Q.tube([(math.sin(a) * 1.225, 2.66, math.cos(a) * 1.225), (math.sin(a) * 1.215, 3.44, math.cos(a) * 1.215)], .022, 6, 'plas', '#d4d0c4', caps=False) for a in np.arange(0, 6.28, .22)]; Q.lathe([(1.0, .0), (1.05, .06), (.9, .5), (.6, .75)], S_, 'plas', '#ece8dc'); Q.tube([(math.sin(a) * .98, .34 - .16 * math.cos(a), math.cos(a) * .92) for a in np.linspace(0, 6.283, 25)], .10, 10, 'coat', '#a83a2c', caps=False); [Q.strut((sx * .9, -.5, sz * .9), (sx * .8, .15, sz * .8), .09, .09, 'iron', '#5b6a62') for sx in (-1, 1) for sz in (-1, 1)]; [Q.b2((-1.15, -.55, s * .9 - .06), (1.15, -.45, s * .9 + .06), 'iron', '#5b6a62', 0) for s in (-1, 1)]
    for t, mm in (('stain', 1.3),): cd(Q, (0, 3.05, 1.24), .8, 'drip', (0, 0, 0), .9)
    M = Mesh('m'); turn(M, Q, (x, y, z), (0, yaw, 0), 1.12); B.merge(M); [lit(B, 'nishi', lambda q: q.lathe([(.12, 0), (.10, .03)], 12, 'coat', '#ffffff', (x + 2.2, y - .42, z + s * 1.2), (0, 0, .5)), '#ffe2b8') for s in (-1, 1)]
cook(-15.9, 7.4 + .62, 30.6, .75)
# ---- the hall of machines
x0, x1, z0, z1, C_ = -24.8, -13.2, 54.4, 69.6, 3.58; M = H_
wall(M, 'w', x0, z0, z1, C_, [], 'plas', '#6a2a34', 0, .1, 2.); wall(M, 'n', z0, x0, x1, C_, [], 'plas', '#6a2a34', 0, .1, 2.); wall(M, 's', z1, x0, x1, C_, [], 'plas', '#6a2a34', 0, .1, 2.); wall(M, 'e', x1, z0, z1, C_, [(60, 64, 0, 2.6)], 'plas', '#6a2a34', 0, .2, 2.); fl(F, x0, x1 + .4, z0, z1, 0.004, 'flino', '#7a5a4c', 1.6); ceil(M, x0, x1, z0, z1, C_, 'coat', '#25282c', 2.)
for x in np.arange(x0 + 1, x1, 1.6): lit(M, 'nishi', lambda q: q.b2((x - .03, C_ - .05, z0 + .3), (x + .03, C_ - .02, z1 - .3), 'coat', '#ffffff', 0), ('#ffd8f0', '#d8e8ff')[int(x) % 2], .55); M.b2((x - .10, C_ - .03, z0), (x + .10, C_ - .004, z1), 'metal', '#9aa09e', 0)
def row(sd, pl, a, b, stools=True):  # fronts of machines, elbow to elbow
    n = int((b - a) / .56); w = (b - a) / n; onwall(M, sd, pl, a, b, 0, .62, 0, .05, 'coat', '#2a2c30', 0); onwall(M, sd, pl, a, b, .62, .70, 0, .22, 'metal', '#8a8e90', .008); onwall(M, sd, pl, a, b, 1.72, 1.9, 0, .10, 'metal', '#a8894a', .008); lit(M, 'nishi', lambda q: onwall(q, sd, pl, a, b, 1.66, 1.70, .04, .08, 'coat', '#ffffff', 0), '#ff9ad0', .7)
    for i in range(n):
        u = a + (i + .5) * w; card(M, sd, pl, u, 1.18, w - .07, f'pin{int(r.integers(6))}', .92, .055, reg='nishi'); onwall(M, sd, pl, u - w / 2 - .03, u - w / 2 + .03, .70, 1.72, 0, .09, 'metal', ('#c9ccca', '#a8894a')[i % 2], .006); lit(M, 'nishi', lambda q: onwall(q, sd, pl, u - .10, u + .10, 1.76, 1.86, .10, .115, 'coat', '#ffffff', 0), ('#ff4a34', '#4fd8ff', '#ffe04a', '#6dff9c')[int(r.integers(4))], .5)
        if hi: M.lathe([(.045, 0), (.05, .02), (.035, .05), (.004, .055)], 12, 'metal', '#c9cccc', wp(sd, pl, u + .16, .80, .055), (0, 0, -sg[sd] * P2) if sd in 'we' else ((P2, 0, 0) if sd == 'n' else (-P2, 0, 0)))
        if stools and (hi or i % 2): p = wp(sd, pl, u, 0, .34); M.lathe([(.12, 0), (.12, .015), (.03, .03), (.03, .40), (.165, .41), (.175, .44), (.165, .47), (.004, .475)], 16 if hi else 6, 'coat', '#8a2430', p)
for b in boxes('machines'): (p, _, q), (u, _, v) = lo_hi(b); M.b2((p + .02, 0, q), (u - .02, 1.9, v), 'coat', '#25282c', .006); row('w', u - .05, q + .05, v - .05); row('e', p + .05, q + .05, v - .05); M.b2((p, 1.9, q), (u, 1.94, v), 'metal', '#a8894a', .008); [boxsign(M, (b['x'], 1.35, w_ ), .55, .84, .06, f'pin{k}', 'nishi', 0, 2, '#a8894a') for k, w_ in ((0, q - .035), (3, v + .035))]
row('w', x0, z0 + .5, z1 - .5, False); [boxsign(M, (-19, 2.95, z), 3.2, .73, .12, 'shin', 'nishi', 0, 2, '#a8894a') for z in (58.6, 65.4)]
[M.b2((x - .16, 0, z - .16), (x + .16, C_, z + .16), 'metal', '#a8894a', .02) for x, z in ()]
# its front
sd, pl, H = 'w', -12.8, 7.6; wall(M, sd, pl, 54.2, 69.8, H, [(60, 64, 0, 2.6)], 'tile', '#3a2c40', 0, .45, 1.2); [wall(M, q, p, -25, -12.8, H, [], 'plas', '#8f8a80', 0, .1, 2.4) for q, p in (('n', 69.98), ('s', 54.02))]; wall(M, 'e', -25.2, 54, 70, H, [], 'plas', '#8f8a80', 0, .1, 3.); plane(M, (-25.2, H, 70), (12.4, 0, 0), (0, 0, -16), 'wall', '#5e6466', 2.4); onwall(M, sd, pl, 54.1, 69.9, H - .02, H + .14, -.3, .14, 'metal', '#a8894a', .01)
[onwall(M, sd, pl, a, b, y0, y1, 0, .12, 'metal', '#a8894a', .012) for a, b, y0, y1 in ((59.8, 60, 0, 2.8), (64, 64.2, 0, 2.8), (59.8, 64.2, 2.6, 2.8))]; [onwall(M, sd, pl, a, b, .4, 2.6, .02, .05, 'gloss', '#161a20', .004) for a, b in ((55, 59.4), (64.6, 69))]
for a, b in ((55, 59.4), (64.6, 69)): [card(M, sd, pl, u, 1.5, .98, f'pin{k % 6}', 1.62, .06, reg='nishi') for k, u in enumerate(np.linspace(a + .55, b - .55, 4))]
boxsign(M, (pl + .34, 5.3, 62), 8.6, 1.84, .3, 'pachi', 'nishi', P2, 1, '#22161c'); boxsign(M, (pl + .3, 3.72, 62), 4.4, .92, .24, 'shin', 'nishi', P2, 1, '#a8894a'); [boxsign(M, (pl + .75, 4.9, z), .95, 3.3, .2, 'pachiv', 'nishi', 0, 2, '#22161c') for z in (55.1, 68.9)]; [boxsign(M, (pl + .3, 5.3, z), 1.5, 1.5, .2, 'glyph', 'nishi', P2, 1, '#22161c') for z in (56.7, 67.3)]
M.b2((-12.8, 2.80, 59.4), (-11.5, 2.98, 64.6), 'metal', '#a8894a', .02); lit(M, 'nishi', lambda q: [q.b2((-12.6 + k * .4, 2.785, 59.6), (-12.5 + k * .4, 2.802, 64.4), 'coat', '#ffffff', 0) for k in range(3)], '#fff0c8', .5); [M.tube([(-12.8, 4.1, z), (-11.55, 2.98, z)], .012, 5, 'metal', '#c9cccc') for z in (59.6, 64.4)]
if hi: lit(M, 'nishi', lambda q: [q.lathe([(.035, 0), (.045, .03), (.03, .06), (.004, .07)], 8, 'coat', '#ffffff', (pl + .50, 5.3 + sy * 1.02, 62 + u), (0, 0, -P2)) for sy in (-1, 1) for u in np.linspace(-4.3, 4.3, 26)], '#ffd070')
for z in (59.4, 64.6): [M.lathe([(.16, 0), (.17, .3), (.14, .34)], 14, 'plas', '#e0dccc', (-12.3, 0, z)), M.lathe([(.12, .34), (.24, .6), (.16, .9), (.02, 1.05)], 9, 'coat', '#3f5a2c', (-12.3, 0, z))]
# ---- the street
fl(F, -11.1, -.9, 26, 110, 0, 'fasph', '#ffffff', 2.4 if hi else 8.); [fl(F, a, b, 26, 110, 0.0, 'fplaza', '#a8a59c', 2.4 if hi else 8.) for a, b in ((-13, -11.1), (-.9, 1))]
for lo_, h_, p, q in ((-25.2, -13, None, None), (1, 13.2, None, None)):
    R_ = sorted([(z0, z1) for x0, x1, z0, z1, H, s in LAY['ROOFS'] if (s < 0) == (lo_ < -13)] + ([(54, 70)] if lo_ < -13 else [])); e = 26.
    for a, b in R_ + [(110, 110)]:
        if a - e > .05: fl(F, lo_, h_, e, a, 0, 'fasph', '#c9c4b8', 2.); c = lo_ + .3 if lo_ < -13 else h_ - .3; B.b2((c - .03, 0, e), (c + .03, 3.2, a), 'corr', '#8b9a94', 0)
        e = max(e, b)
for i_ in (0, 10): a, b = NOTCH[i_]; fl(F, *((-15, -13) if i_ == 0 else (1, 3)), a, b + .2 if i_ == 0 else b, 0, 'fasph', '#c9c4b8', 2.)
for x, w in ((-10.9, .12), (-1.1, .12)): V.b2((x - w / 2, 0, 26.2), (x + w / 2, .003, 109.8), 'coat', '#b9b7ae', 0)
[V.b2((-6.07, 0, z), (-5.93, .003, z + 2.6), 'coat', '#b9b7ae', 0) for z in np.arange(27, 108, 5.2)]; [V.b2((x - .15, 0, 26.2), (x + .15, .006, 109.8), 'coat', '#b0922e', 0) for x in (-11.75, -.25)]
for x in (-11.0, -1.0):  # gutter with lids
    for z in np.arange(26.2, 109.6, .62 if hi else 7.): V.b2((x - .16, 0, z), (x + .16, .010, z + (.60 if hi else 6.9)), 'wall', '#8f8b82', 0); 
    hi and [V.b2((x - .12, .010, z + k * .05), (x + .12, .014, z + k * .05 + .02), 'iron', '#5b5f5e', 0) for z in np.arange(30, 108, 8.) for k in range(10)]
[V.lathe([(.32, 0), (.32, .008), (.29, .012), (.27, .006), (.10, .006), (.08, .012), (.004, .012)], 28 if hi else 12, 'iron', '#6a5e54', (x, 0, z)) for x, z in ((-4, 100), (-8, 84), (-4.6, 63), (-7.4, 41), (-3.4, 31))]
for z in (98, 60, 36):  # crossings, half worn away
    for x in np.arange(-10.4, -1.6, .9): V.b2((x, 0, z - 1.4), (x + .45, .003, z + 1.4), 'coat', '#aeaca4', 0)
def wheel(M, p, R=.27, w=.16, s=1): M.lathe([(R * .62, -w / 2), (R * .96, -w / 2), (R, -w * .3), (R, w * .3), (R * .96, w / 2), (R * .62, w / 2)], 22 if hi else 9, 'rubber', '#ffffff', p, (0, 0, P2), capb=False, capt=False); M.lathe([(.004, 0), (R * .3, .0), (R * .55, -.03), (R * .64, .02)], 16 if hi else 7, 'metal', '#b4b8b6', (p[0] + s * w * .42, p[1], p[2]), (0, 0, -s * P2))
def kei(t):  # tiny van, nose to -z: 1.44 x 3 x 1.75
    Q = Mesh('v'); loft(Q, [((0, .62, z), w, h, 6) for z, w, h in ((-1.5, .60, .24), (-1.46, .66, .32), (-1.2, .70, .37), (0, .71, .38), (1.3, .70, .38), (1.49, .66, .34))], 'gloss', t, 28 if hi else 12, ang=40); loft(Q, [((0, y, c), w, l, 7) for y, w, l, c in ((.95, .69, 1.38, .06), (1.35, .665, 1.27, .14), (1.62, .62, 1.17, .19), (1.72, .54, 1.06, .20), (1.75, .3, .8, .2))], 'gloss', t, 32 if hi else 12, ang=40)
    for s in (-1, 1): [Q.add([(s * .693, 1.0, a), (s * .693, 1.0, b), (s * .640, 1.52, b2), (s * .640, 1.52, a2)], [[0, 1, 2, 3][::-s]], 'gloss', '#0d1115') for a, b, a2, b2 in ((-.98, -.28, -.78, -.28), (-.20, .55, -.20, .55), (.63, 1.28, .63, 1.2))]; [wheel(Q, (s * .62, .27, z), s=s) for z in (-1.0, 1.0)]; [Q.b2((s * .705 - .012, .5, z), (s * .705 + .012, 1.5 if 0 else .95, z + .008), 'dark', '#101214', 0) for z in (-1.0 + .55, .59)]; Q.b2((s * .72 - .05, 1.02, -1.04), (s * .78 + .02, 1.18, -.94), 'coat', '#1c1e20', .02); Q.lathe([(.10, 0), (.09, .03), (.004, .045)], 16, 'metal', '#d5d8d8', (s * .48, .66, -1.47), (-P2, 0, 0)); Q.b2((s * .60 - .05, .68, 1.47), (s * .60 + .05, .92, 1.50), 'gloss', '#8a1c18', .01)
    Q.add([(-.60, 1.0, -1.335), (.60, 1.0, -1.335), (.55, 1.52, -1.03), (-.55, 1.52, -1.03)], [[0, 1, 2, 3][::-1]], 'gloss', '#0d1115'); Q.add([(-.56, 1.05, 1.455), (.56, 1.05, 1.455), (.52, 1.5, 1.37), (-.52, 1.5, 1.37)], [[0, 1, 2, 3]], 'gloss', '#0d1115'); Q.b2((-.66, .28, -1.52), (.66, .44, -1.42), 'coat', '#2a2c2e', .02); Q.b2((-.66, .28, 1.42), (.66, .44, 1.52), 'coat', '#2a2c2e', .02); [Q.b2((-.17, .46, s * 1.50 - .008), (.17, .62, s * 1.50 + .008), 'coat', '#d0b23a', .003) for s in (-1, 1)]; Q.b2((-.55, .16, -1.3), (.55, .34, 1.3), 'dark', '#141517', 0); return Q
def truck(t, sign):  # two-tonne box van, nose to -z: 2.1 x 4.8 x 2.3
    Q = Mesh('v'); loft(Q, [((0, y, c), w, l, 7) for y, w, l, c in ((.42, .86, .68, -1.70), (.55, .92, .72, -1.68), (1.05, .93, .70, -1.68), (1.55, .89, .58, -1.60), (1.86, .83, .50, -1.55), (1.92, .6, .4, -1.55))], 'gloss', t, 32 if hi else 12, ang=40); Q.add([(-.80, 1.10, -2.395), (.80, 1.10, -2.395), (.76, 1.66, -2.165), (-.76, 1.66, -2.165)], [[3, 2, 1, 0]], 'gloss', '#0d1115')
    for s in (-1, 1): Q.add([(s * .938, 1.10, -2.2), (s * .938, 1.10, -1.22), (s * .895, 1.62, -1.22), (s * .895, 1.62, -2.02)], [[0, 1, 2, 3][::-s]], 'gloss', '#0d1115'); wheel(Q, (s * .82, .33, -1.72), .33, .2, s); wheel(Q, (s * .82, .33, 1.25), .33, .3, s); Q.b2((s * .98 - .06, 1.15, -2.30), (s * .98 + .06, 1.48, -2.22), 'coat', '#1c1e20', .02); Q.b2((s * .62 - .16, .62, -2.42), (s * .62 + .16, .78, -2.36), 'metal', '#d5d8d8', .02); Q.b2((s * 1.0 - .03, .75, -.95), (s * 1.0 + .03, 2.3, 2.4), 'metal', '#c4c8c4', .006); hi and [Q.b2((s * 1.035 - .01, .80, z), (s * 1.035 + .01, 2.26, z + .03), 'metal', '#b0b4b0', 0) for z in np.arange(-.85, 2.35, .30)]; cd(Q, (s * 1.049, 1.62, .72), 1.9, sign, (0, s * P2, 0)); Q.b2((s * .85 - .08, .74, 2.38), (s * .85 + .08, .92, 2.42), 'gloss', '#8a1c18', .01); Q.b2((s * .95 - .02, .38, -.8), (s * .95 + .02, .66, .75), 'metal', '#8a908e', .005)
    Q.b2((-1., .75, -.98), (1., 2.3, -.92), 'metal', '#c4c8c4', 0); Q.b2((-1.02, 2.26, -1.0), (1.02, 2.30, 2.4), 'metal', '#b8bcb8', .01); Q.b2((-.98, .80, 2.36), (.98, 2.26, 2.39), 'shut', '#b0b4b0', 0); Q.b2((-1.03, .62, -.98), (1.03, .76, 2.4), 'iron', '#4b4e4c', .01); Q.b2((-.95, .34, 2.30), (.95, .46, 2.40), 'iron', '#4b4e4c', .01); Q.b2((-.45, .4, -2.2), (.45, .64, 2.3), 'iron', '#33373a', 0); Q.b2((-.9, .36, -2.42), (.9, .56, -2.34), 'coat', '#2a2c2e', .02); Q.b2((-.17, .40, -2.435), (.17, .54, -2.42), 'coat', '#d8d8d0', .003); [Q.b2((-.55 + k * .4 - .1, .82, -2.41), (-.55 + k * .4 + .2, .85, -2.395), 'dark', '#141517', 0) for k in range(3)]; return Q
def stall(k):  # table on trestles with a cloth, full of ware; 1.4 x 3.4 x 1.1
    global G; Q = Mesh('s'); Q.b2((-.66, .60, -1.66), (.66, .66, 1.66), 'wood', '#8a7050', .008); [Q.b2((sx * .6 - .03, 0, sz * 1.5 - .03), (sx * .6 + .03, .6, sz * 1.5 + .03), 'metal', '#8a908e', .005) for sx in (-1, 1) for sz in (-1, 1)]; [Q.add([(s * .68, .67, -1.68), (s * .68, .67, 1.68), (s * .70, .16, 1.68), (s * .70, .16, -1.68)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'fabric', ('#a83a2c', '#28405e', '#3a6a4a')[k % 3]) for s in (-1, 1)]; Q.b2((-.68, .66, -1.68), (.68, .675, 1.68), 'fabric', ('#a83a2c', '#28405e', '#3a6a4a')[k % 3], 0); K0 = G; G = Q
    try:
        for d, y in ((-.47, .675), (-.16, .675), (.16, .675), (.47, .675)): goods('w', 0, -1.62, 1.62, ('plates', 'pans', 'food')[k % 3], y, d)
    finally: G = K0
    for sz in (-1, 1): Q.b2((-.3, .16, sz * 1.0 - .3), (.3, .45, sz * 1.0 + .3), 'coat', '#b0906a', .01)
    if hi: Q.b2((-.16, .68, -.02), (.16, .92, .0), 'coat', '#f0ecdc', .004); cd(Q, (0, .80, .008), .12, 'eigyo', (0, 0, 0))
    return Q
def crates(k):  # three stacks of beer crates and a pallet of boxes; 2 x 1.2 x 1.2
    Q = Mesh('c'); Q.b2((-.95, 0, -.55), (.95, .13, .55), 'wood', '#8a7050', .006)
    for i, x in enumerate((-.66, -.18)):
        for j in range(3):
            for z in (-.28, .28): t = ('#a8342a', '#c9a22c')[(i + k) % 2]; y = .13 + j * .33; Q.b2((x - .23, y, z - .25), (x + .23, y + .31, z + .25), 'coat', t, .012); hi and [Q.b2((x - .235, y + .20, z - .10), (x + .235, y + .26, z + .10), 'dark', '#1c1412', .0), Q.b2((x - .24, y + .285, z - .26), (x + .24, y + .31, z + .26), 'coat', t, .006)]; hi and j == 2 and [Q.lathe([(.03, 0), (.03, .10), (.012, .16), (.013, .2)], 8, 'gloss', '#4a2a14', (x - .15 + .1 * u, y + .12, z - .16 + .11 * v)) for u in range(4) for v in range(4)]
    for y, h, x in ((.13, .42, .52), (.55, .36, .50), (.91, .27, .55)): Q.b2((x - .36, y, -.5), (x + .36, y + h - .01, .5), 'coat', '#b0906a', .008); Q.b2((x - .365, y + h * .5 - .03, -.505), (x + .365, y + h * .5 + .03, .505), 'coat', '#c9b48c', 0)
    return Q
def vend(k):  # drinks machine, front to +x: .76 deep, 1 m wide
    Q = Mesh('v'); t = ('#d8dad6', '#a8342a')[k % 2]; Q.b2((-.38, .08, -.5), (.36, 1.85, .5), 'coat', t, .025); Q.b2((-.34, 0, -.46), (.32, .08, .46), 'dark', '#1c1e20', 0); lit(Q, 'nishi', lambda q: q.b2((.36, .98, -.44), (.366, 1.74, .44), 'coat', '#ffffff', 0), '#eaf4ff', .28); Q.b2((.37, .96, -.46), (.375, 1.76, .46), 'tk_glass', '#ffffff', 0)
    for j in range(3):
        Q.b2((.36, 1.0 + j * .25, -.44), (.37, 1.02 + j * .25, .44), 'metal', '#c4c8c8', 0)
        for i in range(9): z = -.39 + i * .0975; c = ('#a8342a', '#28508a', '#3a7a4a', '#c9a22c', '#e6e2d4', '#5a3a24')[int(r.integers(6))]; Q.cyl((.385, 1.05 + j * .25, z), (.385, 1.19 + j * .25, z), .028, 8 if hi else 4, 'gloss', c); lit(Q, 'nishi', lambda q: q.b2((.37, 1.025 + j * .25, z - .02), (.374, 1.04 + j * .25, z + .02), 'coat', '#ffffff', 0), '#4fd8ff', .6)
    Q.b2((.355, .30, -.36), (.372, .52, .20), 'dark', '#15171a', .01); Q.b2((.355, .62, .24), (.375, .90, .42), 'metal', '#8a908e', .006); return Q
for b in boxes('truck11', 'kei', 'stall', 'crates11', 'vending'):
    k = b['kind']; y = b.get('yaw', 0) or 0; i = int(abs(b['z'])); Q = kei(('#c9ccc4', '#6a8a9a')[i % 2]) if k == 'kei' else truck(('#c4c8c4', '#5a7a8a', '#8a9a7a', '#c4c8c4')[i % 4], ('gyomu', 'chubo2', 'shoku2')[i % 3]) if k == 'truck11' else stall(i) if k == 'stall' else crates(i) if k == 'crates11' else vend(i)
    M = Mesh('m'); turn(M, Q, (b['x'], 0, b['z']), (0, y + (0 if k != 'vending' else 0 if b['x'] < -6 else np.pi), 0)); V.merge(M)
# poles, transformers, wires; the two street lamps on their span wires
POL = [(-12.72, 97.0), (-12.72, 83.2), (-12.72, 40.8), (.72, 95.3), (.72, 65.2), (.72, 37.3)]
for x, z in POL:
    s = 1 if x < -6 else -1; V.cyl((x, 0, z), (x, 12.6, z), .17, 14 if hi else 7, 'wall', '#a8a59c', r2=.11); V.b2((x - .18, .9, z - .12), (x + .18, 1.5, z + .12), 'coat', '#c9a22c', .02) if hi else None; [V.b2((x - .06, y - .05, z - .9), (x + .06, y + .05, z + .9), 'metal', '#8f9593', .006) for y in (11.2, 12.1)]; [V.lathe([(.03, 0), (.055, .03), (.03, .06), (.05, .09), (.02, .13)], 8 if hi else 5, 'gloss', '#d8dad4', (x, y + .05, z + q)) for y in (11.2, 12.1) for q in (-.8, -.35, .35, .8)]
    V.lathe([(.27, 0), (.29, .03), (.29, .78), (.25, .84), (.08, .88)], 18 if hi else 8, 'iron', '#8a918e', (x + s * .1, 9.6, z + .48)); V.b2((x - .2, 9.5, z - .1), (x + .3, 9.6, z + .8), 'metal', '#7c8283', 0); hi and [V.cyl((x + .19 * (1 if k % 2 else -1), 2.4 + .45 * k, z), (x + .30 * (1 if k % 2 else -1), 2.4 + .45 * k, z), .012, 5, 'metal', '#8f9593') for k in range(14)]; V.b2((x - s * .02 - .15, 2.0, z - .34), (x - s * .02 + .15, 2.6, z - .16), 'coat', '#b0b5ac', .01); card(V, 'n', z + .121, x, 1.9, .30, 'nishi', d=.06)
    for _ in range(7 if hi else 2): u = z + r.uniform(-9, 9); side_ = r.random() < .6; X = pl_ = (-13. if x < -6 else 1.) if side_ else (1. if x < -6 else -13.); V.hang((x, r.uniform(8.6, 10.8), z), (X, r.uniform(5.2, 6.6), np.clip(u, 27, 109)), r.uniform(.15, .5), .011, 8, seg=4, mat='rubber', tint='#ffffff')
for s in (-1, 1):
    Z = sorted([p for p in POL if (p[0] < -6) == (s < 0)], key=lambda p: -p[1]); Z = [(Z[0][0], 124.)] + Z + [(Z[0][0], 12.)]
    for (xa, a), (xb, b) in zip(Z[:-1], Z[1:]):
        [V.hang((xa, y, a + q), (xb, y, b + q), abs(a - b) * .018, .012, 9 if hi else 5, seg=4, mat='rubber', tint='#ffffff') for y in (11.36, 12.26) for q in ((-.8, -.35, .35, .8) if hi else (-.8, .8))]; [V.hang((xa, y, a), (xb, y, b), abs(a - b) * .03, .03, 9 if hi else 5, seg=5, mat='rubber', tint='#ffffff') for y in ((8.4, 8.75) if hi else (8.4,))]
for z in (92, 50):
    V.hang((-13, 8.4, z), (1, 8.4, z), .35, .012, 13, seg=5, mat='metal', tint='#9aa19f'); V.cyl((-6, 7.72, z), (-6, 8.08, z), .02, 6, 'metal', '#9aa19f'); V.lathe([(.36, .0), (.34, .06), (.18, .24), (.10, .32)], 20 if hi else 9, 'metal', '#8f9593', (-6, 7.42, z), capb=False); lit(V, 'nishi', lambda q: q.lathe([(.01, -.09), (.18, -.06), (.31, .0)], 16, 'coat', '#ffffff', (-6, 7.45, z), capt=False), '#e8f2ff')
# hoardings: boards at the north end beside the steps and at the south end (this side of it)
for a, b in ((-25, -12.4), (.4, 13)):
    for sd_, p in (('n', 26.2), ('s', 25.8)): wall(B, sd_, p, a, b, 9, [], 'corr', '#c4c8c4', 0, .02, 3.); hi and [onwall(B, sd_, p, x, x + .08, 0, 9, 0, .04, 'metal', '#9aa19f', 0) for x in np.arange(a, b, 1.8)]
    B.b2((a, 8.96, 25.76), (b, 9.06, 26.24), 'metal', '#8a908e', 0)
[cd(B, (x, 1.0, 26.215), 4., 'hazard', (0, 0, 0), .32) for x in (-14.6, 2.6)]; card(B, 'n', 26.2, -15, 1.9, 1.7, 'tachi', d=.02); boxsign(B, (-6, 9.6, 25.9), 2.9, .86, .14, 'nishi', 'one', 0, 2) if 0 else card(B, 'n', 26.2, 3.1 + .6, 8.1, 1.9, 'sumida', d=.02)
for a, b in ((-26, -12.6), (1.4, 13)): wall(B, 's', 109.8, a, b, 5, [], 'corr', '#c4c8c4', 0, .02, 3.); B.b2((a, 4.96, 109.76), (b, 5.05, 110.2), 'metal', '#8a908e', 0)
SHOW = dict(metal=1., iron=1.)
S0 = [t for q in G.parts.values() for t in q]; G.parts.clear(); G.parts['show'] = S0
for M, n, d, fr in ((B, 9 if hi else 6, 1.5, .32), (G, 8 if hi else 5, .5, .4), (V, 14 if hi else 7, 1.0, .3), (H_, 14 if hi else 7, 1.2, .35)): M.bake(n, d, 0, fr)
aofloor(F, [V, H_], 12 if hi else 7, 1.2, .35); out('kappa', [B, G, V, H_, F])
