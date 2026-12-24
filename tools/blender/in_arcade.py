# The Lantern Arcade: x -18..18, z -56..-98, 6 m high. Hall between the shop fronts at x +-9. run: /opt/bl/v/bin/python tools/blender/in_arcade.py /tmp/layout.json ; LO=1 again for phones
from in_lib import *
H = 6.0; GAPS = [(-93, -90.4), (-85, -82.4), (-76, -73.4), (-65, -62.4)]; CROSS = [-67.5, -78, -88]; BAY = [(-67.38, -56.2), (-77.88, -67.62), (-87.88, -78.12), (-97.7, -88.12)]
SHOP = {-1: [('secname', '#2f4a5c', '#7d8a92'), ('fable', '#3a2c26', '#b9a48c'), ('bloom', '#30483a', '#a3b09a'), ('tilda', '#7a3f34', '#c2a896')], 1: [('orbit', '#274a78', '#c9b27a'), ('cloth', '#2b3034', '#a9acaa'), ('morrow', '#d6dbdb', '#9fb4b8'), ('ink', '#4a2f22', '#8f7a62')]}
def pane(G, x, z0, z1, y0, y1, broken=0.): G.add([(x, y0, z0), (x, y0, z1), (x, y1, z1), (x, y1, z0)], [[0, 1, 2, 3]], 'cglass', (broken ** 2, 1., 1.), uv=[[(0, 0), (1, 0), (1, 1), (0, 1)]], ao=1.)
def build(P):
    M, S, G = Mesh('w_hall'), Mesh('w_shops'), Mesh('w_panes'); q = np.random.default_rng(6)
    for s in (-1, 1):
        f, fi, X = ('e', 'w', -9) if s < 0 else ('w', 'e', 9); face = X - s * .12; sg = -s
        for k, ((a, b), (nm, fas, wall)) in enumerate(zip(BAY, SHOP[s])):
            g = next(g for g in GAPS if a < g[0] < b); segs = [(a, g[0]), (g[1], b)]; frost = nm == 'secname'
            for z0, z1 in segs:
                n = max(1, round((z1 - z0) / 1.75)); zs = np.linspace(z0, z1, n + 1); M.b2((X - .13, 0, z0), (X + .13, .38, z1), 'stone', '#8f9290', .012); M.b2((X - .15, .36, z0), (X + .15, .42, z1), 'steel', '#8a8272', .006)
                for i, (u, v) in enumerate(zip(zs[:-1], zs[1:])): r = q.random(); br = 0 if r < .45 else q.uniform(.15, .55) if r < .8 else q.uniform(.6, .8); pane(G, X, u + .03, v - .03, .42, 2.75, br); br > .3 and [dec(M, (X - s * .75, .006 + .001 * i, (u + v) / 2), 1.7, 1.7, 'shards', 'u', q.uniform(0, 6)), dec(S, (X + s * .7, .006, (u + v) / 2), 1.2, 1.2, 'shards', 'u', q.uniform(0, 6))]
                for z in zs: M.b2((X - .07, .4, z - .03), (X + .07, 2.76, z + .03), 'steel', '#8a8272', .006)
                M.b2((X - .07, 2.70, z0), (X + .07, 2.78, z1), 'steel', '#8a8272', .006)
                if frost: [M.quad((X - s * .02, 1.1, (u + v) / 2), v - u - .06, .9, 'coat', [0, 0, 1, .6], (0, sg * P2, 0), tint='#9fb6c0') for u, v in zip(zs[:-1], zs[1:])]
            for z in g: M.b2((X - .15, 0, z - .06), (X + .15, 2.72, z + .06), 'steel', '#8a8272', .01)
            M.b2((X - .15, 2.66, g[0]), (X + .15, 2.76, g[1]), 'steel', '#8a8272', .008); M.b2((X - .13, 0, g[0]), (X + .13, .015, g[1]), 'steel', '#6c6656', 0); M.strut((X + s * .10, .02, g[0] + .10), (X + s * .10, 2.6, g[0] + .10), .05, .04, 'steel', '#8a8272')  # sliding leaf pushed back
            # fascia with cut letters
            M.b2((min(face, face - s * .22), 2.78, a), (max(face, face - s * .22), 3.52, b), 'coat', fas, .02); (neon if nm in ('fable', 'bloom', 'orbit', 'morrow', 'ink') else name)(M, (face - s * .22, 3.14, (a + b) / 2), .56 if nm != 'ink' else .46, nm, f, dict(fable='#ffd9a0', bloom='#ff9ab0', orbit='#ffd060', morrow='#a8e4ff', ink='#ffc890').get(nm, '#ffffff'), off=.02); M.sw((face - s * .10, 2.775, (a + b) / 2), (.05, .012, b - a - .4), 'warm' if nm in ('orbit', 'fable', 'ink') else 'cool' if nm == 'morrow' else 'red' if nm == 'secname' else 'black')
            M.b2((X - .11, 2.78, a), (X + .12, 5.96, b), 'coat', '#c9cac4', 0)
            # upper storey: ledge with balustrade, pilasters, dark windows
            M.b2((min(face, face - s * .95), 3.52, a - .12), (max(face, face - s * .95), 3.72, b + .12), 'stone', '#cdc6b8', .015); M.b2((min(face - s * .90, face - s * .95), 3.50, a - .12), (max(face - s * .90, face - s * .98), 3.74, b + .12), 'wood', '#a97c52', .006)
            G.quad((face - s * .86, 4.22, (a + b) / 2), b - a, .92, 'glass', [0, 0, 1, 1], (0, P2, 0)); M.cyl((face - s * .86, 4.70, a - .12), (face - s * .86, 4.70, b + .12), .024, 8, 'steel', '#b0a894'); n = 6
            for i in range(n): z = a + (b - a) * (i + .5) / n; w = (b - a) / n * .72; y1 = 5.55; M.b2((min(face, face - s * .05), 3.72, z - w / 2 - .06), (max(face, face - s * .05), y1 + .06, z + w / 2 + .06), 'coat', '#e3dfd2', .01); M.quad((face - s * .054, 4.64, z), w, 1.78, 'dark', [0, 0, 1, 1], (0, sg * P2, 0), tint='#0e1417'); M.b2((min(face - s * .05, face - s * .08), 3.76, z - .02), (max(face - s * .05, face - s * .08), y1, z + .02), 'coat', '#e3dfd2', 0); M.b2((min(face - s * .05, face - s * .08), 4.9, z - w / 2), (max(face - s * .05, face - s * .08), 4.94, z + w / 2), 'coat', '#e3dfd2', 0)
            for i in range(5): z = a + .8 + (b - a - 1.6) * i / 4; P('arcade', 'pot', X - s * .55, 3.72, z, i, .62, .62, .62) if i % 2 else leafs(M, (X - s * .98, 3.45, z), (.10, .22, .5), 5, (3,), .7, i + k * 7 + (s > 0) * 50)
            # inside: back wall, side walls, bare ceiling with ducts, a rug of light at the window
            xb = s * 17.8; panels(S, f, xb, a, b, .12, 3.4, 1.7, 'coat', wall, .03); S.b2((min(xb, xb - s * .02), 3.4, a), (max(xb, xb - s * .02), 5.98, b), 'coat', '#4a4e50', 0); S.b2((min(xb, xb - s * .05), 0, a), (max(xb, xb - s * .05), .12, b), 'dark', INK, 0)
            for z, ff in ((a, 's'), (b, 'n')):
                gp = (15, 17) if (z in (a,) and k < 3) or (z == b and k > 0) else None; xs = sorted((s * 9.12, s * 17.8)); d = 1 if ff == 's' else -1
                for x0, x1 in (((s * 9.12, s * 15), (s * 17, s * 17.8)) if gp else ((s * 9.12, s * 17.8),)): x0, x1 = sorted((x0, x1)); S.b2((x0, 0, min(z, z + d * .03)), (x1, 3.4, max(z, z + d * .03)), 'coat', wall, 0)
                S.b2((xs[0], 3.4, min(z, z + d * .02)), (xs[1], 5.98, max(z, z + d * .02)), 'coat', '#4a4e50', 0)
                if gp: x0, x1 = sorted((s * 15, s * 17)); S.b2((x0, 2.7, min(z, z + d * .03)), (x1, 3.4, max(z, z + d * .03)), 'coat', wall, 0); [S.b2((x - .05, 0, z - .16 * d if 0 else min(z, z - d * .13)), (x + .05, 2.72, max(z + d * .05, z - d * .13)), 'wood', '#6e5138', .006) for x in (x0, x1)]; S.b2((x0, 2.67, min(z + d * .05, z - d * .13)), (x1, 2.75, max(z + d * .05, z - d * .13)), 'wood', '#6e5138', .006)
            S.b2((min(s * 9.12, xb), 5.96, a), (max(s * 9.12, xb), 6.0, b), 'coat', '#3a3e40', 0); zc = (a + b) / 2; S.cyl((s * 15.6, 5.35, a), (s * 15.6, 5.35, b), .22, 14, 'steel', '#7c8386'); [S.cyl((s * 15.6, 5.35, z - .02), (s * 15.6, 5.35, z + .02), .24, 14, 'steel', '#8f969a') for z in np.arange(a + 1, b, 1.8)]; [S.b2((s * x - .03, 4.2, a), (s * x + .03, 4.26, b), 'dark', '#1a1d1f', 0) for x in (10.6, 13)]
            [S.lathe([(.05, 0), (.07, .14)], 10, 'dark', '#1a1d1f', (s * x, 4.05, z), (.5, 0, 0)) for x in (10.6, 13) for z in np.arange(a + 1.4, b - .8, 2.2)]
            # window display: plinths and who stands on them
            for z0, z1 in segs:
                if frost or z1 - z0 < 1.2: continue
                c, L = (z0 + z1) / 2, z1 - z0; S.b2((min(s * 9.2, s * 10.5), 0, z0 + .12), (max(s * 9.2, s * 10.5), .30, z1 - .12), 'wood' if nm in ('fable', 'ink') else 'coat', '#8b6a4a' if nm in ('fable', 'ink') else '#d9d6cc', .015)
                S.sw((s * 9.45, 2.64, c), (.05, .03, L - .5), 'cool' if nm == 'morrow' else 'warm' if nm in ('fable', 'orbit', 'ink') and z0 != segs[1][0] or nm == 'orbit' else 'black')
                pos = np.arange(z0 + .75, z1 - .5, 1.25); sy = sg * P2
                for i, z in enumerate(pos):
                    jt = q.normal(0, .25); x = s * 9.85 + q.normal(0, .12)
                    if nm == 'fable': P('arcade', ['manA', 'manF', 'manB', 'manD'][i % 4], x, .30, z, sy + jt)
                    if nm == 'cloth': P('arcade', ['manC', 'manE', 'manD', 'manC', 'manE'][(i + (z0 == segs[1][0])) % 5], x, .30, z, sy + jt)
                    if nm == 'morrow': P('arcade', 'help' if i % 3 != 2 else 'robotbox', s * 9.85, .30, z, sy)
                    if nm == 'tilda': S.b2((s * 9.85 - .22, .3, z - .22), (s * 9.85 + .22, .3 + .35 * (1 + i % 3), z + .22), 'coat', '#e0b8a4', .01); P('arcade', 'case' if i % 2 else 'bust', s * 9.85, .3 + .35 * (1 + i % 3), z, sy + jt)
                    if nm == 'bloom': P('arcade', ['pot', 'flowers', 'flowers'][i % 3], x, .30, z, i); P('arcade', 'flowers', x + s * .4, .30, z + .5, i, 1.3, 1.4, 1.3)
                    if nm == 'ink': S.b2((s * 9.85 - .35, .3, z - .45), (s * 9.85 + .35, .95, z + .45), 'wood', '#6e4a30', .01); dec(S, (s * 9.85 - s * .1, 1.12, z), .85, .30, 'books', f); S.b2((s * 9.85 - s * .09, .95, z - .42), (s * 9.85 + s * .2, 1.22, z + .42), 'coat', '#4a4038', 0)
                    if nm == 'orbit' and z0 == segs[0][0]: P('arcade', ['ship', 'gifts', 'ship'][i % 3], s * 9.85, .30, z, i * 1.7, 1, 1.1, 1)
                if nm == 'orbit' and z0 != segs[0][0]:  # somebody's sixth birthday
                    P('arcade', 'cake', s * 9.95, .30, c, 0); P('arcade', 'gifts', s * 9.8, .30, c - 1.25, -P2); P('arcade', 'gifts', s * 9.85, .30, c + 1.35, 1.9); P('arcade', 'balloons', s * 10.1, .55, c - 1.9, 0); P('arcade', 'balloons', s * 10.1, .35, c + 2.1, 2); P('arcade', 'ship', s * 9.9, .30, c + 2.4, 0, .9, .9, .9); scr(S, (s * 10.55, 2.05, c), 2.1, 1.18, 'six', f, bez='#e8dcc0', d=.05)
                    for i in range(17): z = z0 + .3 + (L - .6) * i / 16; y = 2.55 - .22 * abs(np.sin(i * np.pi / 5.33)); S.add([(s * 9.35, y, z - .12), (s * 9.35, y, z + .12), (s * 9.35, y - .24, z)], [[0, 1, 2], [2, 1, 0]], 'cloth', ['#d8404e', '#3f98ac', '#ecb93c', '#e8e4da'][i % 4])
                    [S.sw((s * 9.3, .34, z), (.05, .04, .05), 'warm') for z in np.arange(z0 + .3, z1 - .2, .5)]
            if nm == 'orbit': import in_toys; in_toys.orbit(S, s, a, b, wall)
            if nm in ('fable', 'cloth'): [P('arcade', 'rack', s * x, 0, z, y) for x, z, y in ((15.6, zc + 1.6, .2), (11.8, a + 1.4, P2), (15.9, zc - 2.6, .9))]; P('arcade', 'manFall', s * 11.4, 0, g[0] + 1.2, s * 1.9)
            if nm == 'morrow': P('arcade', 'help', s * 16.9, 0, zc + 2.2, -s * P2); P('arcade', 'help', s * 16.9, 0, zc + .8, -s * P2); P('arcade', 'help', s * 16.9, 0, zc - .6, -s * P2 + .5); scr(S, (s * 17.76, 2.2, zc), 3.0, 1.0, 'pz', f)
            if nm == 'ink': [(S.b2((min(xb, xb - s * .36), 0, z - 1.0), (max(xb, xb - s * .36), 2.6, z + 1.0), 'wood', '#5c3c28', .01), [dec(S, (xb - s * .362, y, z), 1.9, .42, 'books', f) for y in (.45, .95, 1.45, 1.95, 2.4)]) for z in (a + 1.6, zc, b - 2.6)]
            if nm == 'bloom': [P('arcade', 'pot', s * x, 0, z, i, 1.3, 1.5, 1.3) for i, (x, z) in enumerate(((16.8, a + 1.2), (17.1, zc), (16.6, zc + 1.3), (11.6, b - 1), (12, a + 1)))]; dec(S, (s * 12.4, .006, zc), 2.4, 2.4, 'petals', 'u', 1); dec(S, (s * 10.8, .006, a + 2), 2.2, 2.2, 'petals', 'u', 4)
        for z in CROSS: M.b2((X - .16 if s > 0 else X - .15, 0, z - .16), (X + .15 if s > 0 else X + .16, 5.96, z + .16), 'stone', '#cdc6b8', .015)
        for z in (-56.35, -97.85): M.b2((X - .15, 0, z - .15), (X + .15, 5.96, z + .15), 'stone', '#cdc6b8', .01)
    # security post
    sx = -17.76; [S.b2((-17.8, .1 if i % 1 else .1, -61.2 - i * .82), (-17.3, 2.0, -60.42 - i * .82), 'coat', '#4f6472', .012) for i in range(5)]; [S.b2((-17.3, 1.55 + j * .08, -61.0 - i * .82), (-17.29, 1.58 + j * .08, -60.62 - i * .82), 'dark', INK, 0) for i in range(5) for j in range(3)]; scr(S, (-14.4, 2.35, -56.24), 2.4, 1.35, 'cctv', 'n', d=.06); scr(S, (-11.6, 2.2, -56.24), 1.4, .8, 'pz', 'n', d=.06); scr(S, (sx, 2.6, -58.4), 1.5, .28, 'secu', 'e'); P('arcade', 'chair', -14.6, 0, -57.3, 2.9); P('arcade', 'case', -11.2, 0, -57.0, .4); P('arcade', 'ext', -10.4, .2, -56.24, np.pi); dec(S, (-12.6, .006, -60.6), 1.6, 1.6, 'papers', 'u', .7); P('arcade', 'cups', -13.2, 0, -57.4)
    # south and north ends
    for x0, x1 in ((-8.85, -1.9), (1.9, 8.85)): panels(M, 'n', -56.2, x0, x1, .14, 5.96, 1.16, 'stone', '#cdc6b8', rows=3); panels(M, 's', -97.7, x0 - (.1 if x0 < 0 else -.1), x1 - (.1 if x0 < 0 else -.1), .14, 5.96, 1.16, 'stone', '#cdc6b8', rows=3); M.b2((x0, 0, -56.26), (x1, .14, -56.2), 'dark', INK, 0); M.b2((x0, 0, -97.7), (x1, .14, -97.64), 'dark', INK, 0)
    M.b2((-1.9, 3.0, -56.26), (1.9, 5.96, -56.2), 'stone', '#cdc6b8', .01); M.b2((-2.0, 3.0, -97.7), (2.0, 5.96, -97.62), 'stone', '#cdc6b8', .01); scr(M, (-5.4, 2.6, -56.26), 1.6, 2.6, 'pzv', 'n', d=.08); scr(M, (5.4, 2.6, -56.26), 1.6, 2.6, 'ad_ax', 'n', d=.08); scr(M, (-5.4, 2.3, -97.64), 1.6, 2.6, 'ad_sky', 's', d=.08); scr(M, (5.6, 2.3, -97.64), 1.4, 2.3, 'pzv', 's', d=.08)
    for s in (-1, 1): M.b2((s * 2.0 - .10, 0, -97.72), (s * 2.0 + .10, 3.0, -97.52), 'steel', '#8a9296', .01)
    M.b2((-2.3, 3.0, -97.72), (2.3, 3.55, -97.25), 'steel', '#8a9296', .02); dec(M, (0, 3.27, -97.25), 4.4, .30, 'hazard', 's'); M.b2((2.35, 1.0, -97.66), (2.65, 1.5, -97.56), 'coat', YEL, .01); M.sw((2.5, 1.36, -97.555), (.06, .06, .01), 'red'); M.quad((2.5, 1.16, -97.555), .16, .16, 'sign', 'btn_up'); M.tube([(2.5, 1.5, -97.62), (2.5, 3.1, -97.62)], .016, 6, 'steel')
    # ceiling: vault of timber ribs, a long skylight with panes missing, moon behind it
    for s in (-1, 1): M.b2((min(s * 4.6, s * 8.9), 5.94, -97.7), (max(s * 4.6, s * 8.9), 6.0, -56.2), 'coat', '#b9b6aa', 0)
    M.b2((-4.6, 5.94, -70.6), (4.6, 6.0, -56.2), 'coat', '#b9b6aa', 0); M.b2((-4.6, 5.94, -97.7), (4.6, 6.0, -84.6), 'coat', '#b9b6aa', 0)
    for z in np.arange(-57.4, -97.6, -1.6): M.b2((-8.8, 5.68, z - .05), (8.8, 5.94, z + .05), 'wood', '#a97c52', .006) if not -84.6 < z < -70.6 else [M.b2((min(s * 4.7, s * 8.8), 5.68, z - .05), (max(s * 4.7, s * 8.8), 5.94, z + .05), 'wood', '#a97c52', .006) for s in (-1, 1)]
    for s in (-1, 1): M.b2((s * 4.6 - .12, 5.70, -84.7), (s * 4.6 + .12, 6.3, -70.5), 'steel', '#6a6f70', .01)
    for z in (-70.5, -84.7): M.b2((-4.6, 5.70, z - .1), (4.6, 6.3, z + .1), 'steel', '#6a6f70', .01)
    for z in np.arange(-72.2, -84, -1.75): M.b2((-4.5, 6.16, z - .035), (4.5, 6.28, z + .035), 'steel', '#5c6162', 0)
    for x in (-2.7, -.9, .9, 2.7): M.b2((x - .035, 6.16, -84.6), (x + .035, 6.28, -70.6), 'steel', '#5c6162', 0)
    M.quad((0, 6.30, -77.6), 9.2, 14.2, 'sign', 'moon', (P2, 0, 0)); [dec(M, (x, 6.15, z), 1.7, 1.7, c, 'd', r, .0) for x, z, c, r in ((-1.8, -74, 'starB', 0), (1.7, -80, 'star', 1), (3.5, -76, 'soot', 0), (-3.4, -82, 'soot', 1))]
    # dead escalator, bottom step at the north, up to a broken bridge at the south. fills the box 3 x 9.2 x 3.4
    zt, zb = -67.4, -76.6; T0, T1, ST = -69.2, -75.6, 3.40; n = 18
    for s in (-1, 1):
        M.extrude([(-zt, 0), (-zb, 0), (-zb, .95), (-T1, 1.0), (-T0, ST), (-zt, ST)][::-1] if 0 else [(-zt, 0), (-zb, 0), (-zb, .30), (-T1, .30), (-T0, ST), (-zt, ST)], .10, 'coat', '#e0dccf', (s * 1.44, 0, 0), (0, P2, 0), .01)
        M.add([(s * 1.30, .3, zb), (s * 1.30, 1.0, zb), (s * 1.30, 1.05, T1), (s * 1.30, 3.4 + .02, T0 - 1.1 if 0 else T0), (s * 1.30, 3.40, zt), (s * 1.30, ST - .02, zt)][:0] or [(s * 1.32, .28, zb + .1), (s * 1.32, .28, T1), (s * 1.32, ST, T0), (s * 1.32, ST, zt), (s * 1.32, 3.4 + .0, zt)][:3], [[0, 1, 2], [2, 1, 0]], 'glass', ao=1.) if 0 else None
        M.tube(fillet([(s * 1.38, .55, zb + .02), (s * 1.38, .98, zb + .05), (s * 1.38, 1.0, T1 + .05), (s * 1.38, ST + .02, T0 - .55), (s * 1.38, ST + .02, zt - .3)], .3), .045, 7, 'dark', '#111416'); V = [(s * 1.38, .3, zb + .1), (s * 1.38, .3, T1), (s * 1.38, .97, T1), (s * 1.38, .95, zb + .1)]; M.add(V, [[0, 1, 2, 3], [3, 2, 1, 0]], 'dark', '#2a3236'); M.add([(s * 1.38, .3, T1), (s * 1.38, ST, T0), (s * 1.38, ST, T0 - .55), (s * 1.38, .97, T1)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'dark', '#2a3236')
        M.sw((s * 1.27, .34, (zb + T1) / 2), (.02, .03, .9), 'red')
    for i in range(n): y = .22 + (ST - .22) * (i + 1) / n; z1 = T1 + (T0 - T1) * (i + .5) / n; M.b2((-1.30, max(0, y - .35), z1 - .20), (1.30, y, z1 + .20), 'steel', '#8a8f90' if i % 2 else '#7e8384', 0); M.b2((-1.30, y - .02, z1 - .205), (1.30, y + .003, z1 - .185), 'coat', YEL, 0)
    M.b2((-1.30, 0, zb), (1.30, .22, T1 + .2), 'steel', '#8a8f90', .01); M.b2((-1.5, ST - .25, T0), (1.5, ST, zt), 'stone', '#cdc6b8', .01); M.b2((-1.38, .0, zt - .10), (1.38, ST - .25, zt - .02), 'coat', '#3a3e40', 0); scr(M, (0, 1.72, zt - .02), 2.72, 1.53, 'pz', 's', d=.03, b=.03); M.b2((-1.5, 0, zt - .12), (1.5, .75, zt - .0), 'wood', '#a97c52', .012); M.b2((-1.5, 2.66, zt - .12), (1.5, ST, zt - .0), 'wood', '#a97c52', .012)
    # the bridge: whole to the west, gone to the east
    M.b2((-8.05, 3.20, -69.0), (-1.5, 3.40, -67.5), 'stone', '#cdc6b8', .015); M.b2((-8.05, 3.02, -68.45), (-1.5, 3.2, -68.05), 'steel', '#6a6f70', .01); [G.quad((-4.8, 3.92, z), 6.4, .9, 'glass', [0, 0, 1, 1]) for z in (-67.55, -68.95)]; [M.cyl((-8.0, 4.4, z), (-1.5, 4.4, z), .024, 8, 'steel', '#b0a894') for z in (-67.55, -68.95)]; [M.b2((x - .02, 3.4, z - .02), (x + .02, 4.4, z + .02), 'steel', '#b0a894', 0) for x in (-7.9, -5.8, -3.7, -1.6) for z in (-67.55, -68.95)]
    M.b2((1.5, 3.20, -69.0), (2.7, 3.40, -67.5), 'stone', '#cdc6b8', .02); [rebar(M, (2.7, 3.28, z), (1, -.5, 0), .9) for z in np.linspace(-68.9, -67.6, 6)]; M.b2((7.1, 3.20, -69.0), (8.05, 3.40, -67.5), 'stone', '#cdc6b8', .02); [rebar(M, (7.1, 3.28, z), (-1, -.6, 0), .8) for z in np.linspace(-68.9, -67.6, 5)]; plate(M, (7.55, 2.2, -68.2) if 0 else (8.0, .75, -68.4), 1.3, 1.5, .2, (.15, .1, 1.25), bars=6); litter(M, 5.6, 8.6, -70, -66.8, 26, 4, (.05, .26), '#cdc6b8'); dec(M, (7.2, .006, -68.4), 2.8, 2.8, 'gravel', 'u'); dec(M, (6.4, .007, -68.6), 2.6, 2.6, 'dust', 'u')
    # paper lanterns: most dark, a few still on their own batteries
    r = np.random.default_rng(17)
    for i in range(46):
        x, z = r.uniform(-6.6, 6.6), r.uniform(-96, -57.5); y = r.uniform(3.6, 5.1)
        if -70 < z < -66.5: y = max(y, 4.7)
        if -84.6 < z < -70.6 and abs(x) < 3.2: continue
        on = i % 6 == 0; k = r.uniform(.8, 1.35); P('arcade', 'lanternlit' if on else 'lantern', x, y, z, r.uniform(0, 6), k, k, k); M.cyl((x, y + .24 * k, z), (x, 5.7, z), .004, 4, 'dark', INK)
    for x, z in ((-2.6, -62.2), (6.9, -77.2), (-6.2, -88.2), (2.3, -94.6)): P('arcade', 'lantern', x, .20, z, x, 1, .82, 1)
    # floor inlay, dropped things
    for s in (-1, 1): M.b2((s * 6.7 - .09, 0, -97.6), (s * 6.7 + .09, .004, -56.4), 'dark', '#3a3a36', 0)
    for z in np.arange(-60, -97, -5.2): M.b2((-6.6, 0, z - .06), (6.6, .004, z + .06), 'dark', '#3a3a36', 0)
    for n, x, z, y in (('pram', 2.2, -61.4, .6), ('case', -2.4, -59.2, 1), ('casefall', 1.9, -78.6, 2), ('phone', -2.8, -78.4, 1), ('cups', -5.6, -66.4, 0), ('bin', 7.7, -59.4, 0), ('bin', -7.7, -80.6, 0), ('case', 6.6, -92.4, 2), ('casefall', -6.8, -70.8, .5), ('potfall', 7.2, -86, 2), ('gatedown', 0, 0, 0)): n != 'gatedown' and P('arcade', n, x, 0 if n != 'phone' else .004, z, y)
    for x, z, s, c, a in ((4.6, -62.4, 2.4, 'confetti', 0), (7.6, -60.4, 2.2, 'confetti', 1), (-1.6, -60.4, 1.6, 'papers', 0), (3.2, -84, 1.7, 'papers', 1), (-1.6, -87, 3, 'shards', 0), (.5, -77.8, 3.2, 'shards', 1), (2.6, -75, 2.8, 'shards', 2), (-3.4, -80.4, 3, 'dust', 0), (0, -92, 3.4, 'stain', 0), (4.6, -70, 3, 'stain', 1), (-6.4, -76.6, 2, 'petals', 0), (6, -90.6, 2, 'petals', 1), (3, -57.8, 2, 'dust', 2)): dec(M, (x, .006, z), s, s, c, 'u', a)
    litter(M, -8, 8, -97, -57, 40, 8, (.02, .09), '#cdc6b8')
    occ = boxes('kiosk', 'planter', 'bench', 'shelf', 'secdesk', z=(-98, -56)); bakez(M, occ, 16, 1.5); bakez(S, occ, 14, 1.8); G.bake(1, .1, None); return [M, S, G]
from in_lib import fillet
if __name__ == '__main__': P = Place(); S = build(P); out('arcade', S); places('arcade', P)
