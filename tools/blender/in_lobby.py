# Lobby of Linden Tower, half crushed: x -11..11, z 28..41, 5 m high. run: /opt/bl/v/bin/python tools/blender/in_lobby.py /tmp/layout.json ; LO=1 again for phones
from in_lib import *
H = 5.0; HX, HZ, HR = 3.7, 36.5, 2.35  # the hole in the ceiling
def hole(a, r=HR): return HX + r * 1.15 * np.cos(a) * (1 + .13 * np.sin(3 * a + 1) + .07 * np.sin(7 * a)), HZ + r * np.sin(a) * (1 + .13 * np.sin(3 * a + 1) + .07 * np.sin(7 * a))
def build(P):
    M, A = Mesh('w_lobby'), Mesh('w_lobby_up')
    # west wall: stone, a living wall, a screen
    panels(M, 'e', -10.8, 28.3, 40.8, .14, 1.5, 1.56, 'stone', STN); panels(M, 'e', -10.8, 28.3, 32.4, 1.5, 4.98, 1.37, 'stone', STN, rows=2); panels(M, 'e', -10.8, 38.2, 40.8, 1.5, 4.98, 1.3, 'stone', STN, rows=2); M.b2((-10.8, 0, 28.3), (-10.74, .14, 40.8), 'dark', INK, .004)
    M.b2((-10.8, 1.5, 32.42), (-10.72, 4.6, 38.18), 'concrete', '#2c3226', 0); [M.b2((-10.8, y, 32.4), (-10.62, y + .08, 38.2), 'wood', '#8b6a4a', .01) for y in (1.5, 4.55)]; [M.b2((-10.8, 1.5, z - .04), (-10.62, 4.6, z + .04), 'wood', '#8b6a4a', .01) for z in (32.44, 38.16)]
    q = np.random.default_rng(3)
    for i in range(150 if not LO else 90): k = int(q.choice([0, 1, 2, 3], p=[.36, .3, .16, .18])); s = q.uniform(.55, .85); u0, v0 = (k % 2) * .5, .5 - (k // 2) * .5; M.quad((-10.62 + q.uniform(0, .18), q.uniform(1.7, 4.4), q.uniform(32.7, 37.9)), s, s, 'leaf', [u0 + .004, v0 + .004, u0 + .496, v0 + .496], (q.uniform(-.5, .1), P2 + q.normal(0, .45), q.normal(0, .5) if k != 3 else 0), '#e6ece0', ao=q.uniform(.5, 1))
    scr(M, (-10.76, 2.7, 39.55), 1.1, 1.95, 'pzv', 'e', d=.06); scr(M, (-10.76, 2.7, 30.3), 1.1, 1.95, 'ad_tree', 'e', d=.06); dec(M, (-10.72, 2.9, 30.45), 1.5, 1.5, 'star', 'e', .4, .012)
    # back wall: slatted timber behind the desk, two lifts, letters
    M.b2((-10.8, 0, 40.74), (10.8, .14, 40.8), 'dark', INK, .004); M.b2((-9.6, .14, 40.76), (2.0, 4.98, 40.8), 'dark', '#2a211a', 0)
    n = 74 if not LO else 37
    for i in range(n): x = -9.6 + 11.6 * (i + .5) / n; w = 11.6 / n * .62; y1 = 4.98 if x < .4 else 4.98 - max(0, x - .4) * rng.uniform(.6, 1.4); M.b2((x - w / 2, .14, 40.69), (x + w / 2, y1, 40.765), 'wood', '#b98a5c', 0)
    panels(M, 'n', 40.8, -10.8, -9.62, .14, 4.98, 1.2, 'stone', STN, rows=3); panels(M, 'n', 40.8, 2.02, 10.8, 2.7, 4.98, 1.25, 'stone', STN, rows=2, miss=((3, 1), (4, 1), (3, 0))); M.b2((2.0, 2.7, 40.79), (10.8, 4.98, 40.8), 'concrete', '#a39e92', 0)
    neon(M, (-6.9, 3.35, 40.69), .52, 'tower', 'n', '#d9b27a', .03); M.sw((-6.9, 3.02, 40.68), (3.3, .02, .03), 'warm'); scr(M, (-2.6, 2.75, 40.70), 2.9, 1.63, 'pz', 'n', d=.07); dec(M, (-1.7, 3.2, 40.61), 1.1, 1.1, 'starB', 'n', 1., .012)
    M.b2((2.0, .14, 40.76), (2.92, 2.7, 40.8), 'stone', STN, .008); M.b2((9.28, .14, 40.76), (10.8, 2.7, 40.8), 'stone', STN, .008); M.b2((-10.8, 4.62, 32.38), (-10.76, 4.98, 38.22), 'stone', STN, .008); M.b2((-10.8, .14, 32.38), (-10.77, 1.5, 38.22), 'stone', STN, 0)
    for i, x in enumerate((4.5, 7.7)):  # lifts, one jammed open on a dark shaft
        for a, b in ((x - 1.6, x - .75), (x + .75, x + 1.6)): M.b2((max(a, 2.02), .14, 40.76), (min(b, 10.8), 2.7, 40.8), 'stone', STN, .008)
        M.b2((x - .75, 2.35, 40.74), (x + .75, 2.7, 40.8), 'stone', STN, .008); M.b2((x - .82, 0, 40.70), (x - .72, 2.42, 40.8), 'steel', '#b9c0c2', .01); M.b2((x + .72, 0, 40.70), (x + .82, 2.42, 40.8), 'steel', '#b9c0c2', .01); M.b2((x - .82, 2.33, 40.70), (x + .82, 2.43, 40.8), 'steel', '#b9c0c2', .01); M.b2((x - .72, 0, 40.79), (x + .72, 2.34, 40.8), 'dark', '#050607', 0)
        for s in (-1, 1): o = (.0 if i == 0 else .40 if s < 0 else .22); M.b2((x + s * .012 + (s * o), .02, 40.75), (x + s * min(.72, .72 + 0), 2.33, 40.785), 'steel', '#a9b1b3', .006)
        M.quad((x, 2.53, 40.735), .26, .15, 'sign', 'lift_g' if i == 0 else 'ar_x', (0, np.pi, 0))
    # east wall: cracked, scorched, bare in places
    panels(M, 'w', 10.8, 28.3, 40.8, .14, 4.98, 1.56, 'stone', STN, rows=3, jit=.012, miss=((3, 2), (4, 2), (4, 1), (2, 2), (5, 2))); M.b2((10.795, 0, 28.3), (10.8, 4.98, 40.8), 'concrete', '#a39e92', 0); [dec(M, (10.75, y, z), s, s, 'crackA', 'w', r) for y, z, s, r in ((2.2, 36.6, 2.6, .3), (1.4, 31.2, 1.9, 2.))]; dec(M, (10.75, 3.4, 35), 3, 3, 'soot', 'w')
    # glass front (seen from inside): deep fins, crazed panes that hold the fire outside like embers
    xs = [-10.8, -8.95, -7.1, -5.2, -1.6, .2, 2.0, 3.8, 5.6, 7.4, 9.1, 10.8]
    for a, b in zip(xs[:-1], xs[1:]):
        door = a == -5.2
        for y0, y1 in (((3.2, 4.96),) if door else ((.16, 1.55), (1.55, 3.2), (3.2, 4.96))):
            for x0, x1 in (((a, (a + b) / 2), ((a + b) / 2, b)) if door else ((a, b),)): u = rng.random(2) * 2; M.add([(x0, y0, 28.30), (x1, y0, 28.30), (x1, y1, 28.30), (x0, y1, 28.30)], [[0, 1, 2, 3]], 'craze', uv=[[(x0 / 3 + u[0], y0 / 3), (x1 / 3 + u[0], y0 / 3), (x1 / 3 + u[0], y1 / 3), (x0 / 3 + u[0], y1 / 3)]], ao=1.)
        door or M.b2((a, 0, 28.28), (b, .16, 28.44), 'steel', '#6c7478', .01); door or M.b2((a, 1.52, 28.28), (b, 1.58, 28.36), 'steel', '#6c7478', .006); M.b2((a, 3.12 if not door else 3.2, 28.28), (b, 3.22 if not door else 3.32, 28.40), 'steel', '#6c7478', .008)
        if not door and rng.random() < .8: dec(M, ((a + b) / 2 + rng.normal(0, .3), rng.uniform(1.4, 3.6), 28.31), 1.5, 1.5, 'star' if rng.random() < .6 else 'starB', 's', rng.uniform(0, 3), .004)
    for x in xs: M.b2((x - .035, 0, 28.28), (x + .035, 4.98, 28.56), 'steel', '#7b8488', .01)
    for x, s in ((-5.2, 1), (-1.6, -1)):  # what is left of the doors: reveal, a bent leaf frame, teeth of glass
        M.b2((x - .06, 0, 27.70), (x + .06, 3.2, 28.32), 'steel', '#7b8488', .012); M.tube([(x + s * .06, .02, 27.95), (x + s * .10, 1.2, 28.05), (x + s * .20, 2.2, 28.0), (x + s * .14, 3.18, 28.0)], .028, 6, 'steel', '#8f989b')
        for i in range(7): y = .3 + i * .42 + rng.normal(0, .06); L = rng.uniform(.10, .30); M.add([(x + s * .07, y - .16, 28.0), (x + s * .07, y + .18, 28.0), (x + s * (.07 + L), y + rng.normal(0, .08), 28.0 + rng.normal(0, .02))], [[0, 1, 2], [2, 1, 0]], 'glass', ao=1., uv=lambda v, n: (0, 0))
    M.b2((-5.2, 3.14, 27.70), (-1.6, 3.2, 28.3), 'steel', '#7b8488', .008); [M.add([(x - .12, 3.14, 28), (x + .14, 3.14, 28), (x + rng.normal(0, .05), 3.14 - rng.uniform(.12, .42), 28)], [[0, 1, 2], [2, 1, 0]], 'glass', ao=1., uv=lambda v, n: (0, 0)) for x in np.arange(-5.0, -1.7, .27) if rng.random() < .75]
    M.b2((-5.2, 0, 27.7), (-1.6, .015, 28.3), 'steel', '#5c6468', 0); scr(M, (-3.4, 3.62, 28.42), 1.3, .33, 'exit', 's', d=.09); [M.cyl((-3.4 + s * .55, 3.8, 28.47), (-3.4 + s * .55, 4.98, 28.47), .008, 5, 'steel') for s in (-1, 1)]
    # ceiling: pale panels, timber fins over the desk, a ragged hole
    for i in range(18):
        for j in range(10):
            x0, z0 = -10.8 + i * 1.2, 28.3 + j * 1.25; cx, cz = x0 + .6, z0 + .625; d = np.hypot((cx - HX) / 1.15, cz - HZ)
            if d < HR + .75: continue
            if d < HR + 1.7 and rng.random() < .55: rng.random() < .5 and M.box((cx, H - .16, cz), (1.17, .02, 1.22), 'coat', '#cfd2ce', 0, rot=(rng.normal(0, .25), 0, rng.normal(0, .22))); continue
            M.b2((x0 + .006, H - .05, z0 + .006), (x0 + 1.194, H - .01, z0 + 1.244), 'coat', '#d4d7d3', .006)
    M.quad((-6, H - .004, 34.55), 9.6, 12.5, 'dark', [0, 0, 5, 6], (P2, 0, 0), tint='#1b1e20'); seg = 40
    [M.b2((x - .03, 4.62, 34.4), (x + .03, 4.95, 38.8), 'wood', '#a97c52', .004) for x in np.arange(-7.8, .3, .42)]
    a = np.arange(seg) * 2 * np.pi / seg; J = rng.normal(0, .06, (seg, 3)); r0 = [(hole(q)[0] + j[0], H - .05, hole(q)[1] + j[1]) for q, j in zip(a, J)]; r1 = [(hole(q, HR * 1.05)[0] + j[2], H + .32, hole(q, HR * 1.05)[1] + j[0]) for q, j in zip(a, J)]; r2 = [(hole(q, HR * 1.75)[0], H - .03, hole(q, HR * 1.75)[1]) for q in a]
    V = r0 + r1 + r2; F = [[i, seg + i, seg + (i + 1) % seg, (i + 1) % seg] for i in range(seg)]; M.add(V, F, 'concrete', '#b9b4a8', ang=30); M.add(V, [[i, (i + 1) % seg, 2 * seg + (i + 1) % seg, 2 * seg + i] for i in range(seg)], 'concrete', '#8f8a80', ang=30)
    for i in range(0, seg, 2 if not LO else 4): q = a[i]; x, z = hole(q, HR * 1.0); rebar(M, (x, H + rng.uniform(.05, .2), z), (-np.cos(q), rng.uniform(-1.6, -.1), -np.sin(q)), rng.uniform(.4, 1.2))
    # the floor above, seen through it: bare columns, a leaning desk, a broken window full of moon
    A.b2((HX - 5.5, H + .32, HZ - 5), (HX - 5.4, 9.2, HZ + 5), 'coat', '#b8bcba', 0); A.b2((HX + 5.4, H + .32, HZ - 5), (HX + 5.5, 9.2, HZ + 5), 'coat', '#b8bcba', 0); A.b2((HX - 5.5, H + .32, HZ + 4.9), (HX + 5.5, 9.2, HZ + 5), 'coat', '#a9aeac', 0); A.b2((HX - 5.5, 9.0, HZ - 5), (HX + 5.5, 9.3, HZ + 5), 'concrete', '#8f8a80', 0); A.quad((HX, 7.2, HZ - 4.95), 11, 4.0, 'sign', 'moon'); [A.b2((x - .05, 5.3, HZ - 4.94), (x + .05, 9.2, HZ - 4.8), 'dark', INK, 0) for x in np.linspace(HX - 5, HX + 5, 7)]; A.b2((HX - 5.5, 6.9, HZ - 4.94), (HX + 5.5, 7.0, HZ - 4.82), 'dark', INK, 0)
    A.quad((HX, H + .33, HZ), 11, 10, 'concrete', [0, 0, 4, 4], (-P2, 0, 0), tint='#8f8a80') if 0 else None; plate(A, (HX + 1.7, H + .7, HZ + 1.8), 2.6, 1.8, .2, (.4, .3, .35), bars=8); plate(A, (HX - 1.6, H + .62, HZ + 1.9), 1.9, 1.4, .18, (.5, -.4, -.3), bars=5)
    A.b2((HX - 2.2, 5.85, HZ - 2.6), (HX - .8, 5.9, HZ - 1.9), 'wood', '#b98a5c', .01); [A.b2((HX + x, 5.3, HZ - 2.5), (HX + x + .04, 5.86, HZ - 2.0), 'steel') for x in (-2.15, -.9)]
    A.tube([(HX - .6, 7.6, HZ + .4), (HX - .55, 6.4, HZ + .35), (HX - .7, 5.2, HZ + .5), (HX - .66, 4.3, HZ + .42)], .018, 6, 'dark', INK); A.tube([(HX + .9, 8.6, HZ - .7), (HX + 1.0, 6.2, HZ - .6), (HX + .8, 4.7, HZ - .75)], .014, 6, 'dark', INK)
    # the fallen tower: three floor plates on edge, crushed together, reaching up through the ceiling line
    b = [b for b in boxes('rubble', z=(33, 34))][0]; L = Mesh('l')
    for i, (z, th) in enumerate(((-.62, .30), (-.05, .34), (.58, .30))): plate(L, (rng.uniform(-.15, .15), 1.80 - i * .05, z), 8.3 - i * .25, 3.7 - i * .25 + .3 * (i == 1), th, (P2 * (1 if i < 2 else 1), 0, 0), ['#d8d4ca', '#7a8a86', '#d8d4ca'][i], ['stone', 'cloth', 'stone'][i], bars=22, jag=.35, n=9)
    for i in range(12): x = rng.uniform(-4, 4); chunk(L, (x, rng.uniform(.3, 3.0), rng.choice([-.33, .28])), (rng.uniform(.4, .9), rng.uniform(.3, .8), .34), '#a39e92')
    [L.b2((x - .09, .02, -.86 if x < 0 else .70), (x + .09, 3.5, -.70 if x < 0 else .86), 'coat', '#6a7074', .01) for x in (-3.2, 2.6)]; dec(L, (-1.2, 1.7, -.80), 2.4, 2.4, 'crackB', 'n', .5, .012); dec(L, (1.9, 1.9, -.80), 2.8, 2.8, 'crackA', 'n', 1.5, .012); dec(L, (.4, 1.7, .76), 2.6, 2.6, 'crackA', 's', .2, .012); dec(L, (-2.3, 1.2, .76), 2.2, 2.2, 'crackB', 's', 1.2, .012)
    for x in np.arange(-3.9, 4, .55 if not LO else 1.1): rebar(L, (x, 3.5, rng.uniform(-.5, .5)), (rng.normal(0, .4), 1, rng.normal(0, .5)), rng.uniform(.5, 1.3))
    for i in range(34 if not LO else 16): s = rng.uniform(.10, .34); e = rng.choice([-1, 1]); chunk(L, (rng.uniform(-4.3, 4.3), s * .3, e * (.92 + rng.uniform(-.05, .12))), (s * 1.4, s * .8, s), '#b9b4a8', n=9)
    chair_at = (-2.4, 2.2, .0); M.merge(L, (b['x'], 0, b['z']), b['yaw'])
    [M.strut(p, q_, .22, .30, 'coat', '#7a4a34', 0) for p, q_ in (((9.6, 3.2, 33.0), (7.6, 5.4, 35.6)), ((5.6, 3.3, 33.8), (5.2, 5.3, 35.2)))]
    for i, b in enumerate(boxes('rubble', z=(29, 32))): pile(M, b, 11 + i)
    # pillars: stone sleeves, a steel collar; the nearest to the break has lost half of its skin
    for i, b in enumerate(boxes('pillar', z=(28, 41))):
        x, z = b['x'], b['z']; hurt = x > 0 and z < 34; M.b2((x - .33, 0, z - .33), (x + .33, 5, z + .33), 'concrete', '#a39e92', .02)
        for k in range(4):
            y0, y1 = k * 1.25 + (.12 if k == 0 else .005), (k + 1) * 1.25 - .005
            for f in range(4):
                if hurt and (k, f) in ((1, 0), (2, 0), (2, 1), (1, 3)): continue
                c, s_ = [(0, 1), (1, 0), (0, -1), (-1, 0)][f]; M.b2((x + c * .33 - (.40 if s_ else 0), y0, z + s_ * .33 - (.40 if c else 0)), (x + c * .40 + (.40 if s_ else 0), y1, z + s_ * .40 + (.40 if c else 0)), 'stone', STN, .01)
        M.b2((x - .42, 0, z - .42), (x + .42, .12, z + .42), 'dark', INK, .01); hurt and [rebar(M, (x + dx, 2.2, z + .33), (rng.normal(0, .3), 1, .3), .9) for dx in (-.2, 0, .2)]
        dec(M, (x, 2.6, z + (.41 if z < 34 else -.41)), .8, 2.2, 'crackB', 's' if z < 34 else 'n', .1, .004)
    # reception desk 4.8 x 1.0 x 1.1: pale stone front to the street, timber top, one long light still on
    dx, dz = -3.4, 36.6; M.b2((dx - 2.4, .08, dz - .5), (dx + 2.4, 1.0, dz - .40), 'stone', STN, .015); M.b2((dx - 2.4, .08, dz - .4), (dx - 2.28, 1.0, dz + .5), 'stone', STN, .012); M.b2((dx + 2.28, .08, dz - .4), (dx + 2.4, 1.0, dz + .5), 'stone', STN, .012); M.b2((dx - 2.34, 0, dz - .44), (dx + 2.34, .09, dz + .46), 'dark', INK, 0); M.b2((dx - 2.42, .99, dz - .52), (dx + 2.42, 1.10, dz + .52), 'wood', '#b98a5c', .012)
    M.b2((dx - 2.28, .10, dz + .36), (dx - 1.1, .98, dz + .48), 'coat', '#c9cdca', .008); M.b2((dx + 1.1, .10, dz + .36), (dx + 2.28, .98, dz + .48), 'coat', '#c9cdca', .008); M.b2((dx - 1.1, .1, dz - .39), (dx + 1.1, .98, dz - .36), 'dark', '#22282b', 0); [M.b2((x - .56, .14 + i * .28, dz + .47), (x + .56, .40 + i * .28, dz + .50), 'coat', '#d8dbd8', .006) for x in (dx - 1.69, dx + 1.69) for i in range(3)]
    M.sw((dx, .945, dz - .515), (4.5, .022, .012), 'warm'); name(M, (dx, .56, dz - .50), .30, 'tower', 'n', off=.02); dec(M, (dx - 1.4, .5, dz - .51), .95, .95, 'crackA', 'n', .4, .012)
    # a clear, flat place for the carbine: x -4.1..-2.9, z 36.2..36.95 at y 1.10
    P('lobby', 'bag', -2.45, 0, 35.62, .5); P('lobby', 'phone', -2.35, 1.10, 36.4, 2.5); scr(M, (dx - 1.55, 1.40, dz + .05), .60, .36, 'pz', 's', d=.04); M.b2((dx - 1.6, 1.10, dz - .02), (dx - 1.5, 1.28, dz + .06), 'dark', INK, .004); M.box((dx - 1.5, 1.112, dz + .33), (.42, .022, .15), 'dark', '#2a2e31', .005, rot=(0, .15, 0)); M.lathe([(.05, 0), (.07, .10), (.075, .20), (.055, .22)], 14, 'gloss', '#3f7f88', (dx + 1.75, 1.10, dz - .15)); leafs(M, (dx + 1.75, 1.50, dz - .15), (.2, .18, .2), 9, (2,), .42, 2); dec(M, (dx + 1.1, 1.105, dz + .15), .55, .55, 'papers', 'u', .4); dec(M, (dx - .3, 1.103, dz + .2), 1.6, .8, 'dust', 'u', .3)
    P('lobby', 'chairfall', -4.6, 0, 38.0, 1.2); P('lobby', 'chair', -2.2, 0, 37.7, 2.6); P('lobby', 'potfall', -.2, 0, 35.5, 2.4); P('lobby', 'pot', -9.9, 0, 40.1, 0, 1.3, 1.3, 1.3); P('lobby', 'pot', -8.7, 0, 28.95, 2, 1.2, 1.2, 1.2); P('lobby', 'case', -6.4, 0, 33.2, .7); P('lobby', 'casefall', -5.9, 0, 30.4, 2.3); P('lobby', 'bin', -10.2, 0, 38.3); P('lobby', 'ext', 2.35, .3, 40.72, np.pi); P('lobby', 'cups', -1.2, 0, 39.2, .5); P('lobby', 'pram', -7.9, 0, 35.2, 2.0) if 0 else None
    # ring lamps over the desk: one hangs, one has come down at one side, half of it alight
    def ring(c, r, rot, lit): 
        n = 40; R = Rm(rot); c = np.array(c); a = np.linspace(0, 2 * np.pi, n + 1)
        for i in range(n): p, q_ = [c + R @ np.array([r * np.cos(t), 0, r * np.sin(t)]) for t in a[i:i + 2]]; M.strut(p, q_, .09, .06, 'coat', '#c4a26a', 0, caps=False); on = lit(i / n); d = R @ np.array([0, -.036, 0]); M.sw(tuple((p + q_) / 2 + d), (.05, .012, .05), 'warm') if 0 else (M.strut(p + d, q_ + d, .055, .012, 'lampwarm' if on else 'coat', '#ffffff', 0, caps=False))
        return [c + R @ np.array([r * np.cos(t), 0, r * np.sin(t)]) for t in (0, 2.09, 4.19)]
    for p in ring((-5.3, 3.75, 36.3), 1.0, (.0, 0, .04), lambda t: False): M.cyl(p, (p[0] * .8 - 5.3 * .2, 4.96, p[2] * .8 + 36.3 * .2), .006, 5, 'steel')
    k = ring((-2.4, 3.05, 35.9), 1.25, (.16, .4, -.42), lambda t: .08 < t < .62); [M.cyl(p, (p[0] * .8 - 2.4 * .2, 4.96, p[2] * .8 + 35.9 * .2), .006, 5, 'steel') for p in k[1:]]; M.tube([k[0], k[0] + (.05, .3, .1), k[0] + (.3, .1, .2)], .006, 4, 'dark', INK)
    # lamp bracket for the work light, wall to anchor
    M.strut((-7.6, 3.5, 40.75), (-7.6, 3.5, 39.7), .05, .05, 'steel', '#8a9296'); M.strut((-7.6, 2.9, 40.75), (-7.6, 3.5, 39.9), .03, .03, 'steel', '#8a9296')
    # floor: dust, papers, glass
    for x, z, s, c, r in [(3.4, 37.6, 4.6, 'dust', 0), (1.4, 33.6, 3.6, 'dust', 1), (8.6, 38.6, 4, 'dust', 2), (-3.4, 29.6, 3.4, 'shards', 0), (-6.6, 29.3, 2.6, 'shards', 1), (.6, 29.3, 2.4, 'shards', 2), (5.4, 29.2, 2.4, 'shards', .4), (6.4, 35.4, 3.4, 'gravel', 1), (2.0, 32.6, 3.0, 'gravel', 0), (-8.2, 31.8, 2.6, 'gravel', 2), (4.2, 32.2, 3.2, 'gravel', .5), (3.8, 36.4, 2.8, 'gravel', 2.2), (-.6, 37.4, 1.7, 'papers', .4), (-6.6, 37.0, 1.8, 'papers', 2), (-4.2, 33.9, 1.5, 'papers', 1), (-10.0, 35.2, 2.2, 'petals', 0), (-.1, 35.6, 1.4, 'petals', 1), (7.7, 40, 2, 'stain', 0), (-3.2, 31.6, 2.4, 'crackA', 0), (2.7, 38.4, 2.6, 'crackB', 1)]: dec(M, (x, .004 + .001 * (hash((x, z)) % 5), z), s, s, c, 'u', r)
    litter(M, -10, 10.4, 29, 40.4, 70, 5, free=((-3.4, 36.6, 2.6, .7),)); litter(M, 1.2, 6.4, 34.8, 39.4, 46, 6, (.04, .24)); litter(M, 7.5, 10.6, 34.8, 40.3, 30, 7, (.05, .3))
    occ = boxes('sofa', z=(28, 41)); bakez(M, occ, 18, 1.5); A.bake(10, 2, None); A.ao = {m: a * .8 for m, a in A.ao.items()}
    if 'lampwarm' in M.parts: r = K.ATLAS['signs']['c_warm']; u = np.array([[(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]] * 3); M.parts.setdefault('lamp', []).extend((p, n, u, c, k_, 1.) for p, n, _, c, k_, o in M.parts.pop('lampwarm')); M.ao.pop('lampwarm'); M.ao['lamp'] = np.ones((len(M.parts['lamp']), 3))
    return [M, A]
if __name__ == '__main__': P = Place(); S = build(P); out('lobby', S); places('lobby', P)
