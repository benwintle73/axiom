# Gardens and street furniture of Alder Reach. Every model that has a box in the layout fills it. run: [LO=1] /opt/bl/v/bin/python tools/blender/sb_props.py
from sb_lib import *
L = []; TR = '#f0eee6'; MT = '#5a6468'
def new(n): m = M(n); L.append(m); return m
S = lambda w, d: WALLS(w, d)
# ---- fences: 2 m, posts at the ends, along x
for n in range(3):
    m = new(f'fence{n}'); k = 9 if LO else 15; w = 2.0 / k
    for i in range(k):
        x = -1 + w * (i + .5); h = 1.66 + r_(-.02, .02); t = 0
        if n == 1 and i in (4, 5): t = [.10, .0][i == 5]; h -= .5 * (i == 5)
        if n == 2 and i == 9 % k: continue
        c = srgb('#b8b0a0') * r_(.75, 1.15); m.box((x, .06 + h / 2, .035 + r_(-.004, .004)), (w - .012, h, .02), 'wood', c, 0, (0, 0, t))
    for y in (.38, 1.42): m.b2((-1, y - .04, -.03), (1, y + .04, .02), 'wood', '#8d8578', 0)
    m.b2((-1.05, 0, -.07), (-.95, 1.78, .06), 'wood', '#a39a8a', 0); m.b2((-1, 1.72, -.05), (1, 1.765, .07), 'wood', '#a9a090', 0)
m = new('fpost'); m.b2((-.05, 0, -.07), (.05, 1.8, .06), 'wood', '#a39a8a', 0)
# ---- shed 3 x 2.4 x 2.3, door to +z
m = new('shed'); W, D, H = 3, 2.4, 2.0
for k, (o, u, w) in S(W, D).items(): m.face(o, u, w, H, 'wood', '#9aa79c', [(1.0, 0, 1.95, 1.9)] if k == 'f' else [], ); m.ob(o, u, 0, .09, 0, H, 0, .025, 'paint', TR, skip='i'); m.ob(o, u, w - .09, w, 0, H, 0, .025, 'paint', TR, skip='i')
o, u, w = S(W, D)['f']; m.ob(o, u, 1.0, 1.95, .05, 1.9, -.04, .0, 'wood', '#6d8f8a', skip='i'); m.ob(o, u, 1.05, 1.9, .95, 1.03, 0, .02, 'metal', MT, skip='i'); m.window(o, u, 2.15, 1.0, 2.75, 1.6, cell=3); m.window(*S(W, D)['l'][:2], .8, 1.0, 1.6, 1.6, cell=3)
for k in 'rl': o, u, w = S(W, D)[k]; m.poly(o, u, [(0, H), (w, H), (w / 2, H + .6)], 'wood', '#9aa79c')
for s in (1, -1): m.slope((-s * 1.65, H - .05, s * 1.4), (s * 1.65, H - .05, s * 1.4), (s * 1.65, H + .72, 0), (-s * 1.65, H + .72, 0), th=.05)
# ---- rowboat 1.6 x 4 x 1, bow to +z, afloat: keel at .06
m = new('rowboat'); Z = np.linspace(-1.98, 1.98, 7 if LO else 11); w = lambda z: .78 * (1 - max(0, (z - .1) / 1.9) ** 2.3) * (1 - .22 * max(0, -z / 2) ** 2) + .015; g = lambda z: .60 + .24 * max(0, z / 2) ** 2 + .06 * max(0, -z / 2) ** 2
def hull(ins, mat, tint, flip):
    V, F = [], []; sec = lambda z: [(-w(z) + ins, g(z)), (-w(z) * .9 + ins, .34), (-w(z) * .45, .10 + ins), (0, .06 + ins * 1.4), (w(z) * .45, .10 + ins), (w(z) * .9 - ins, .34), (w(z) - ins, g(z))]
    for z in Z: V += [(x, y, z) for x, y in sec(z)]
    for i in range(len(Z) - 1):
        for j in range(6): f = [i * 7 + j, (i + 1) * 7 + j, (i + 1) * 7 + j + 1, i * 7 + j + 1]; F.append(f[::-1] if flip else f)
    F.append(list(range(7)) if not flip else list(range(7))[::-1]); m.add(V, F, mat, tint, ang=60)
hull(0, 'paint', '#7fa3a0', True); hull(.035, 'wood', '#c8b496', False); [m.tube([(s * (w(z) - .015), g(z) + .01, z) for z in Z], .028, 5, 'wood', '#b89a70') for s in (-1, 1)]
for z in (-1.35, -.2, .85): m.b2((-w(z) + .05, .40, z - .14), (w(z) - .05, .435, z + .14), 'wood', '#cdb898', 0)
for s in (-1, 1): m.cyl((s * .22, .47, -1.5), (s * .30, .50, 1.0), .022, 5, 'wood', '#d8c4a0'); m.box((s * .31, .50, 1.25), (.13, .02, .5), 'wood', '#d8c4a0', .005)
m.add([(s * (w(z) * .86 - .03), .315, z) for z in Z for s in (-1, 1)], [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(len(Z) - 1)], 'wood', '#a08c70'); m.box((.1, .53, -.25), (.42, .16, .30), 'fabric', '#c8503c', .05); m.lathe([(.13, 0), (.13, .22), (.10, .24)], 9, 'metal', '#9aa4a8', (-.25, .10, -.75))
# ---- trampoline 3.4 x 3.4 x .95
m = new('trampoline'); m.b2((-1.45, .85, -1.45), (1.45, .87, 1.45), 'fabric', '#16181a', 0)
for s in (-1, 1): m.b2((s * 1.70, .84, -1.7), (s * 1.42, .93, 1.7), 'fabric', '#4f86a8', .03); m.b2((-1.42, .84, s * 1.70), (1.42, .93, s * 1.42), 'fabric', '#4f86a8', .03); [m.tube([(s * 1.6, .85, e * 1.2), (s * 1.6, .05, e * 1.2), (s * 1.6, .05, e * .5), (s * 1.6, .85, e * .5)], .03, 6, 'metal', '#b8c0c4') for e in (-1, 1)]
[m.leaf((r_(-1.1, 1.1), .885 + i * .002, r_(-1.1, 1.1)), (0, 1, 0), r_(.6, 1.2), 'raft1', face=(0, 1, 0)) for i in range(4)]
# ---- swing frame 3 x .6 x 2.2 and its seat (origin at the bar)
m = new('swing')
for x in (-1.44, 1.44): [m.cyl((x, 0, s * .27), (x, 2.12, s * .06), .035, 7, 'metal', '#c86a48') for s in (-1, 1)]; m.cyl((x, .7, -.21), (x, .7, .21), .025, 6, 'metal', '#c86a48')
m.cyl((-1.5, 2.14, 0), (1.5, 2.14, 0), .042, 8, 'metal', '#c86a48')
m = new('seat'); [m.cyl((s * .22, 0, 0), (s * .22, -1.55, 0), .008, 4, 'metal', '#8a9296') for s in (-1, 1)]; m.box((0, -1.57, 0), (.50, .035, .18), 'wood', '#c8a878', .01)
# ---- slide 1 x 3.8 x 1.9: ladder at -z, chute to +z
m = new('slide'); RD = '#d8a23c'; [m.strut((s * .40, 0, -1.86), (s * .40, 1.9, -1.5), .05, .05, 'metal', '#7f98a4') for s in (-1, 1)]; [m.cyl((-.4, y, -1.86 + y * .19), (.4, y, -1.86 + y * .19), .02, 6, 'metal', '#b8c0c4') for y in np.arange(.28, 1.4, .26)]
m.b2((-.42, 1.32, -1.58), (.42, 1.37, -.95), 'metal', RD, 0); [m.tube([(s * .42, 1.37, -1.5), (s * .42, 1.88, -1.45), (s * .42, 1.88, -1.05), (s * .42, 1.5, -.8)], .02, 6, 'metal', '#7f98a4') for s in (-1, 1)]; [m.strut((s * .38, 0, -1.0), (s * .38, 1.34, -1.0), .05, .05, 'metal', '#7f98a4') for s in (-1, 1)]
Pz = [(-.95, 1.36), (-.6, 1.24), (.6, .58), (1.3, .30), (1.86, .27)]
for (za, ya), (zb, yb) in zip(Pz[:-1], Pz[1:]): m.add([(-.36, ya, za), (-.36, yb, zb), (.36, yb, zb), (.36, ya, za)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'metal', '#c8ced0'); [m.add([(s * .37, ya - .03, za), (s * .37, yb - .03, zb), (s * .37, yb + .15, zb), (s * .37, ya + .15, za)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'paint', RD) for s in (-1, 1)]
# ---- climbing frame 2.8 x 2.8 x 2.2
m = new('climb'); G_ = (-1.35, -.45, .45, 1.35); Y = (.72, 1.44, 2.14); c = ['#c86a48', '#4f86a8', '#d8a23c']
for i, a in enumerate(G_):
    for j, b in enumerate(G_):
        if i in (0, 3) or j in (0, 3) or not LO: m.cyl((a, 0, b), (a, Y[2] if (i in (1, 2) or j in (1, 2)) else Y[1], b), .024, 5, 'metal', c[0])
    for y in Y: q = 1.35 if y < 2 or i in (1, 2) else .45; m.cyl((a, y, -q), (a, y, q), .021, 5, 'metal', c[1]); m.cyl((-q, y, a), (q, y, a), .021, 5, 'metal', c[2])
m.quad((.2, 1.1, 1.38), .4, .43, 'card', 'tiny')
# ---- bus shelter 3.2 x 1.4 x 2.5, open side to -z, glazed: nobody waits here now
m = new('shelter'); m.b2((-1.62, 2.38, -.72), (1.62, 2.5, .72), 'metal', '#6d8f8a', .01); m.b2((-1.55, 2.34, -.66), (1.55, 2.38, .66), 'paint', TR, 0)
for x in (-1.56, 0, 1.56): [m.b2((x - .035, 0, z - .035), (x + .035, 2.36, z + .035), 'metal', MT, 0) for z in (-.66, .66)]
for z in (-.66, .66): m.b2((-1.55, .28, z - .02), (1.55, .34, z + .02), 'metal', MT, 0); [m.add([(x - .72, .34, z), (x + .72, .34, z), (x + .72, 2.3, z), (x - .72, 2.3, z)], [[0, 1, 2, 3]], 'glass', '#ffffff', uv=[[(0, 0)] * 4], ao=1.) for x in (-.78, .78)]
for x in (-1.56, 1.56): m.add([(x, .34, -.62), (x, .34, .62), (x, 2.3, .62), (x, 2.3, -.62)], [[0, 1, 2, 3]], 'glass', '#ffffff', uv=[[(0, 0)] * 4], ao=1.)
m.b2((-1.3, .46, .1), (.5, .52, .5), 'wood', '#b89a70', .01); [m.b2((x - .03, 0, .25), (x + .03, .46, .35), 'metal', MT, 0) for x in (-1.0, .2)]; m.quad((.8, 1.45, .60), .9, 1.26, 'card', 'notice', (0, np.pi, 0)); m.quad((-.8, 1.5, -.685), .5, .65, 'card', 'kid1', (0, np.pi, 0)); m.box((-.9, .68, .3), (.34, .32, .16), 'fabric', '#c8503c', .05); m.box((-.35, .54, .3), (.22, .03, .3), 'card', '#ffffff', 0) if False else None
# ---- benches, tables, bins
m = new('bench'); [m.b2((-1, .44, -.28 + i * .13), (1, .475, -.17 + i * .13), 'wood', '#a99478', .006) for i in range(4)]; [m.b2((-1, .56 + i * .14, .27), (1, .67 + i * .14, .30), 'wood', '#a99478', .006) for i in range(3)]; [m.b2((x - .03, 0, z - .03), (x + .03, h, z + .03), 'metal', MT, 0) for x in (-.8, .8) for z, h in ((-.25, .44), (.31, .88))]; [m.b2((x - .025, .40, -.3), (x + .025, .44, .33), 'metal', MT, 0) for x in (-.8, .8)]
m = new('table'); [m.b2((-.9, .76, -.5 + i * .168), (.9, .80, -.345 + i * .168), 'wood', '#b8a488', .006) for i in range(6)]; [m.strut((x, 0, s * .44), (x, .76, -s * .30), .06, .05, 'wood', '#a08c70') for x in (-.7, .7) for s in (-1, 1)]; m.lathe([(.07, 0), (.09, .02), (.10, .10), (.07, .15), (.03, .17)], 9, 'metal', '#b85a44', (.2, .80, .1)); [m.lathe([(.03, 0), (.04, .08)], 7, 'stone', '#dfe6e6', (x, .80, z), capt=False) for x, z in ((-.2, -.2), (-.05, .2), (.5, -.1), (-.6, .1))]; m.lathe([(.14, 0), (.16, .015)], 10, 'stone', '#e8e4d8', (-.4, .80, 0)); m.quad((.62, .806, .22), .20, .26, 'card', 'paper', (-np.pi / 2, .4, 0))
m = new('bins')
for i, c in ((-1, '#4d6c5b'), (1, '#44525c')): x = i * .4; m.add([(x + a * .33, 0.06, b * .33) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(x + a * .385, 1.02, b * .385) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [[3, 2, 6, 7], [2, 1, 5, 6], [1, 0, 4, 5], [0, 3, 7, 4]], 'paint', c); m.box((x, 1.07, 0), (.79, .07, .80), 'paint', c, .02, (.05 * (i > 0), 0, 0)); m.cyl((x - .3, 1.05, .39), (x + .3, 1.05, .39), .018, 5, 'rubber'); [m.cyl((x + s * .34, .10, .30), (x + s * .37, .10, .30), .10, 9, 'rubber') for s in (-1, 1)]
# ---- street cabinet .9 x .6 x 1.5, face to +z
m = new('cabinet'); m.b2((-.45, 0, -.3), (.45, .10, .3), 'concrete', '#a8a49c', .01); m.b2((-.44, .10, -.29), (.44, 1.44, .28), 'paint', '#8fa09a', .012); m.b2((-.46, 1.44, -.31), (.46, 1.5, .31), 'metal', MT, .012); m.b2((-.41, .14, .275), (-.005, 1.40, .292), 'paint', '#a3b4ae', .006); m.b2((.005, .14, .275), (.41, 1.40, .292), 'paint', '#a3b4ae', .006); [m.b2((x - .15, .22 + i * .045, .29), (x + .15, .24 + i * .045, .298), 'rubber', b=0) for x in (-.21, .21) for i in range(3 if LO else 6)]
m.b2((.05, 1.0, .29), (.36, 1.26, .305), 'rubber', '#5a6468', .004); m.b2((.08, 1.03, .303), (.33, 1.23, .308), 'warm', (.55, .05, .01), 0, uv=lambda v, n: (0, 0), ao=1.); m.b2((-.10, .72, .29), (-.05, .90, .31), 'chrome', b=.004); m.quad((-.21, 1.13, .300), .24, .34, 'card', 'notice'); m.warm((.30, 1.47, .30), (.06, .03, .03), (1, .06, .01)); m.tube([(.45, .3, -.1), (.6, .15, -.1), (.8, .05, -.05), (1.4, .03, .1)], .028, 5, 'rubber', '#8a8e90')
# ---- skip 2.2 x 4 x 1.4 full of a house
m = new('skip'); c = '#c8a040'; q = lambda y, e: [(-1.05, y, -e), (1.05, y, -e), (1.05, y, e), (-1.05, y, e)]; V = q(.06, 1.35) + q(1.15, 1.98); m.add(V, [[3, 2, 6, 7], [2, 1, 5, 6], [1, 0, 4, 5], [0, 3, 7, 4]], 'paint', c); m.add([(x * .96, y, z * .97) for x, y, z in V], [[7, 6, 2, 3], [6, 5, 1, 2], [5, 4, 0, 1], [4, 7, 3, 0]], 'metal', '#7a5a3c')
for s in (-1, 1): m.b2((s * 1.10, 1.09, -2.0), (s * 1.0, 1.19, 2.0), 'paint', c, .01); m.b2((-1.05, 1.09, s * 2.0), (1.05, 1.19, s * 1.9), 'paint', c, .01); [m.strut((s * 1.07, .1, z), (s * 1.07, 1.1, z * 1.3), .06, .05, 'paint', c) for z in (-1.0, 0, 1.0)]
m.b2((-1, .3, -1.6), (1, .72, 1.6), 'fabric', '#5a5248', 0); m.box((.2, 1.0, -.7), (1.5, .5, .8), 'fabric', '#8a5f52', .08, (.2, .3, .1)); m.box((-.4, 1.05, .8), (.9, .06, 1.3), 'wood', '#b08a60', .01, (.5, .2, .1)); m.box((.5, .95, .9), (.5, .7, .5), 'wood', '#c8b496', .01, (.1, .5, .3)); [m.strut((r_(-.8, .8), .7, r_(-1.4, 1.4)), (r_(-.9, .9), 1.36, r_(-1.6, 1.6)), .05, .03, 'wood', '#b8a488') for _ in range(4 if LO else 10)]; m.box((-.5, 1.0, -.2), (.6, .5, .06), 'paint', '#e2d8c4', 0, (.9, .4, 0))
# ---- street things without a box: they stand inside hedges and fences
m = new('lamp'); m.cyl((0, 0, 0), (0, 5.0, 0), .055, 8, 'metal', '#4d5a5e', r2=.04); m.lathe([(.11, 0), (.11, .5), (.06, .62)], 8, 'metal', '#4d5a5e'); m.tube([(0, 4.9, 0), (0, 5.25, .1), (0, 5.42, .5), (0, 5.44, 1.0)], .03, 6, 'metal', '#4d5a5e'); m.box((0, 5.43, 1.25), (.24, .07, .6), 'metal', '#4d5a5e', .02); m.box((0, 5.392, 1.25), (.18, .01, .5), 'paint', '#d8dcd8', 0); m.box((0, 5.62, .1), (.5, .02, .34), 'metal', '#1c2636', 0, (-.4, 0, 0))
m = new('pole'); m.cyl((0, 0, 0), (0, 7.6, 0), .115, 8, 'wood', '#7a6e60', r2=.085); m.b2((-.95, 6.95, -.05), (.95, 7.07, .05), 'wood', '#7a6e60', 0); [m.lathe([(.03, 0), (.045, .04), (.03, .08), (.045, .12), (.01, .15)], 6, 'stone', '#8fa8a0', (x, 7.07, 0)) for x in (-.85, -.4, .4, .85)]; m.cyl((.26, 5.6, 0), (.26, 6.3, 0), .17, 9, 'metal', '#8a9290'); m.strut((-.5, 7.0, 0), (0, 6.4, 0), .04, .04, 'metal', MT)
m = new('letterbox'); m.b2((-.045, 0, -.045), (.045, 1.05, .045), 'wood', '#e0dccf', 0); m.b2((-.11, 1.05, -.2), (.11, 1.22, .2), 'paint', '#ffffff', .01); m.cyl((0, 1.22, -.2), (0, 1.22, .2), .11, 9, 'paint', '#ffffff'); m.b2((.115, 1.18, -.05), (.125, 1.38, -.02), 'paint', '#c8503c', 0); m.b2((.115, 1.31, -.05), (.125, 1.38, .08), 'paint', '#c8503c', 0)
m = new('kennel'); [m.face(o, u, w, .62, 'wood', '#a8705c', [(.22, .06, .58, .5)] if k == 'f' else []) for k, (o, u, w) in S(.8, .95).items()]; m.b2((-.36, .02, -.44), (.36, .06, .44), 'wood', '#5a4438', 0); [m.poly(*S(.8, .95)[k][:2], [(0, .62), (.8, .62), (.4, .92)], 'wood', '#a8705c') for k in 'fb']; [m.slope((s * .5, .56, s * .58), (s * .5, .56, -s * .58), (0, .98, -s * .58), (0, .98, s * .58), th=.03) for s in (-1, 1)]; m.pic(*S(.8, .95)['f'][:2], .4, .70, .34, .17, 'b_dog', .012); m.lathe([(.12, .0), (.10, .07)], 9, 'metal', '#b8c0c4', (.6, .30, .5)); m.b2((.42, .24, .32), (.78, .30, .68), 'wood', '#b8a488', 0)
m = new('kettle'); m.lathe([(.10, 0), (.12, .03), (.115, .12), (.07, .17), (.02, .19)], 10, 'metal', '#4f8f9a', (0, 0, 0)); m.tube([(.10, .10, 0), (.17, .14, 0), (.19, .17, 0)], .014, 5, 'metal', '#4f8f9a'); m.tube([(-.08, .16, 0), (-.05, .26, 0), (.05, .26, 0), (.08, .16, 0)], .008, 4, 'rubber'); [m.lathe([(.032, 0), (.04, .085)], 8, 'stone', c, (x, 0, z), capt=False) for x, z, c in ((.30, .05, '#e6e0d0'), (.40, -.08, '#d8a23c'))]
m = new('chair'); m.b2((-.23, .42, -.22), (.23, .455, .22), 'wood', '#c8b496', .008); [m.b2((x - .02, 0, z - .02), (x + .02, h, z + .02), 'wood', '#c8b496', 0) for x in (-.2, .2) for z, h in ((.19, .42), (-.2, .92))]; [m.b2((-.2, .58 + i * .13, -.215), (.2, .65 + i * .13, -.19), 'wood', '#c8b496', 0) for i in range(3)]
m = new('boots'); [m.merge((lambda b: (b.lathe([(.055, .02), (.05, .15), (.055, .30)], 8, 'paint', c, capt=False), b.box((0, .035, .06), (.10, .07, .22), 'paint', c, .025), b)[2])(M('b')), (x, 0, z), y) for x, z, y, c in ((-.12, 0, .1, '#5d7f6c'), (.02, .03, -.05, '#5d7f6c'), (.24, 0, .2, '#d8a23c'), (.34, .02, .1, '#d8a23c'))]
def bike(m, s, c):  # child's bicycle, upright, along x
    w = .26 * s; P = lambda x, y, z=0: (x * s, y * s, z * s); [m.tube([(x * s + w * np.cos(t), w + w * np.sin(t), 0) for t in np.linspace(0, 6.283, 9 if LO else 17)], .018 * s, 5, 'rubber', caps=False) for x in (-.46, .46)]; [m.cyl((x * s, w, -.02), (x * s, w, .02), .03, 6, 'chrome') for x in (-.46, .46)]
    if not LO: [m.strut((x * s, w, 0), (x * s + w * np.cos(t), w + w * np.sin(t), 0), .004, .004, 'chrome', caps=False) for x in (-.46, .46) for t in np.arange(0, 6.2, .9)]
    [m.cyl(P(*a), P(*b), .017 * s, 6, 'paint', c) for a, b in (((-.46, .26), (-.16, .62)), ((-.46, .26), (-.06, .26)), ((-.06, .26), (-.18, .68)), ((-.06, .26), (.32, .60)), ((-.16, .60), (.32, .66)), ((.46, .26), (.30, .74)))]; m.box(P(-.19, .71), (.22 * s, .05 * s, .12 * s), 'rubber', b=.015); m.tube([P(.30, .76, -.24), P(.32, .80, -.12), P(.32, .80, .12), P(.30, .76, .24)], .013 * s, 5, 'chrome'); [m.cyl(P(.27, .755, e * .25), P(.33, .765, e * .16), .02 * s, 5, 'paint', '#f2f0ea') for e in (-1, 1)]; m.cyl(P(-.06, .26, -.05), P(-.06, .26, .05), .07 * s, 8, 'chrome')
m = new('bike'); bike(m, 1.0, '#d84c3c'); 
for i in range(4 if LO else 9): t = i * 2.4; m.box((.31, .84, 0), (.02, .20, .07), 'fabric', '#f2c84c', 0, (t, t * .5, .8))  # a bow on the handlebar
m.tube([(-.12, .5, .05), (.1, .62, .06), (.31, .84, 0)], .012, 4, 'fabric', '#f2c84c')
m = new('bikebig'); bike(m, 1.35, '#6f9a8c')
m = new('gift'); m.box((0, .11, 0), (.34, .22, .26), 'paint', '#e8dfc8', 0); [m.quad((0, .11, .131), .34, .22, 'card', 'wrap'), m.quad((0, .221, 0), .34, .26, 'card', 'wrap', (-np.pi / 2, 0, 0)), m.quad((.171, .11, 0), .26, .22, 'card', 'wrap', (0, np.pi / 2, 0)), m.quad((-.171, .11, 0), .26, .22, 'card', 'wrap', (0, -np.pi / 2, 0)), m.quad((0, .11, -.131), .34, .22, 'card', 'wrap', (0, np.pi, 0))]; m.b2((-.02, 0, -.135), (.02, .226, .135), 'fabric', '#d84c3c', 0)
m = new('case'); m.box((0, .26, 0), (.68, .46, .22), 'paint', '#ffffff', .03); [m.b2((x - .02, .02, -.115), (x + .02, .50, .115), 'fabric', '#6a4c38', 0) for x in (-.2, .2)]; m.tube([(-.09, .49, 0), (-.07, .54, 0), (.07, .54, 0), (.09, .49, 0)], .013, 5, 'rubber')
m = new('crate'); m.box((0, .16, 0), (.48, .32, .34), 'paint', '#ffffff', .01); m.b2((-.22, .3, -.15), (.22, .325, .15), 'rubber', b=0); [m.lathe([(.035, 0), (.035, .16), (.015, .2), (.015, .24)], 7, 'paint', c, (x, .24, z)) for x, z, c in ((-.12, .05, '#5d7f6c'), (0, -.04, '#c8a040'), (.13, .04, '#e6e0d0'))]
m = new('gnome'); m.lathe([(.11, 0), (.12, .1), (.08, .22), (.07, .25)], 9, 'paint', '#4f86a8'); m.lathe([(.06, .24), (.075, .30), (.05, .36)], 8, 'paint', '#e0b090'); m.lathe([(.085, .33), (.04, .47), (.001, .56)], 8, 'paint', '#c8503c'); m.lathe([(.001, .16), (.05, .22), (.06, .28)], 7, 'paint', '#efece2', (0, 0, .045))
m = new('ball'); m.lathe([(.15 * np.sin(t) + .0001, .15 - .15 * np.cos(t)) for t in np.linspace(0, np.pi, 6 if LO else 9)], 12, 'paint', '#d8a23c', capb=False, capt=False)
m = new('duck'); m.lathe([(.05, 0), (.10, .03), (.09, .09), (.03, .11)], 9, 'paint', '#f0c030'); m.lathe([(.001, 0), (.045, .03), (.045, .07), (.001, .1)], 8, 'paint', '#f0c030', (0, .10, .05)); m.box((0, .15, .11), (.04, .015, .05), 'paint', '#d86a2c', 0)
m = new('ring'); m.tube([(.30 * np.cos(t), .05, .30 * np.sin(t)) for t in np.linspace(0, 6.283, 9 if LO else 17)], .075, 7, 'paint', '#efece2', caps=False); [m.tube([(.30 * np.cos(t + a), .05, .30 * np.sin(t + a)) for t in (-.18, 0, .18)], .08, 7, 'paint', '#c8503c', caps=False) for a in (0, 1.57, 3.14, 4.71)]
m = new('plank'); m.box((0, .03, 0), (1.7, .05, .22), 'wood', '#b8a488', .006); m = new('barrelf'); m.cyl((-.4, .16, 0), (.4, .16, 0), .28, 11, 'paint', '#4f86a8')
m = new('bottle'); m.cyl((-.10, .03, 0), (.08, .03, 0), .035, 7, 'dglass', '#6f9a7c'); m.cyl((.08, .03, 0), (.16, .03, 0), .013, 5, 'dglass', '#6f9a7c'); m = new('book'); m.box((0, .02, 0), (.24, .035, .17), 'paint', '#8a3c48', .004); m.box((0, .02, .004), (.23, .025, .17), 'paint', '#efe9d8', 0)
m = new('toyboat'); m.extrude([(-.05, 0), (.05, 0), (.08, .08), (-.08, .08)], .34, 'wood', '#c8503c', rot=(0, 0, 0)); m.cyl((0, .08, 0), (0, .40, 0), .008, 4, 'wood', '#e0d8c4'); m.add([(0, .12, -.02), (0, .12, -.16), (0, .38, -.02)], [[0, 1, 2], [2, 1, 0]], 'fabric', '#e8a83c'); m.add([(0, .12, .02), (0, .34, .02), (0, .12, .13)], [[0, 1, 2], [2, 1, 0]], 'fabric', '#e8a83c')
# ---- sandbags 3 x .9 x 1.1, and one low row across the school door (4 x .3)
def bag(m, x, y, z, yaw, l=.58, h=.20, d=.34):
    sq = lambda q: (x + (q[0] * np.cos(yaw) + q[2] * np.sin(yaw)), y + q[1], z + (q[2] * np.cos(yaw) - q[0] * np.sin(yaw))); a = [-1, -.72, 0, .72, 1]; k = [.45, .9, 1, .9, .45]; n = 5 if LO else 7; V = []; F = []
    for u, s in zip(a, k): V += [sq((u * l / 2, h / 2 + np.sin(t) * h / 2 * s * (.9 + .1 * r_(0, 1)), np.cos(t) * d / 2 * s)) for t in np.arange(n) * 6.283 / n]
    for i in range(4):
        for j in range(n): q = (j + 1) % n; F.append([i * n + j, i * n + q, (i + 1) * n + q, (i + 1) * n + j])
    F += [list(range(n))[::-1], list(range(4 * n, 5 * n))]; F = [f[::-1] for f in F]; m.add(V, F, 'fabric', srgb('#b8a880') * r_(.75, 1.1), ang=70)
m = new('sandbags')
for j, (nx, nz) in enumerate(((5, 2), (5, 2), (5, 2), (4, 2), (4, 1), (3, 1))): [bag(m, (i - (nx - 1) / 2) * .585 + r_(-.02, .02), j * .183, (k - (nz - 1) / 2) * (.46 - .02 * j), r_(-.08, .08), .62, .205, .42) for i in range(nx) for k in range(nz)]
m = new('bagrow'); [bag(m, -1.72 + i * .57, 0, r_(-.02, .02), r_(-.1, .1), .62, .17, .34) for i in range(7)]; [bag(m, -1.44 + i * .57, .14, r_(-.02, .02), r_(-.1, .1), .62, .16, .30) for i in range(6)]
# ---- where Mill Road leaves: the perimeter, 9 m wide, 5 m high, faces +z
m = new('perimeter')
for x in (-4.4, -1.5, 1.5, 4.4): m.b2((x - .09, 0, -.3), (x + .09, 5.0, -.12), 'metal', '#7c878e', .01); m.b2((x - .3, 0, -.5), (x + .3, .5, -.02), 'concrete', '#b8b4ac', .02)
for x in (-2.95, 0, 2.95):
    m.b2((x - 1.37, .15, -.2), (x + 1.37, 2.1, -.13), 'metal', '#98a4aa', .01); [m.b2((x - 1.37, .4 + i * .45, -.13), (x + 1.37, .46 + i * .45, -.10), 'metal', '#7c878e', 0) for i in range(4)]
    for i in range(6 if LO else 15): a = x - 1.37 + 2.74 * i / (5 if LO else 14); m.b2((a - .008, 2.1, -.2), (a + .008, 4.9, -.18), 'metal', '#8a9296', 0)
    [m.b2((x - 1.37, y - .012, -.21), (x + 1.37, y + .012, -.17), 'metal', '#8a9296', 0) for y in np.linspace(2.4, 4.9, 4 if LO else 7)]
m.quad((-2.95, 1.35, -.09), .8, 1.12, 'card', 'notice'); m.quad((2.95, 1.35, -.09), .8, 1.12, 'card', 'notice'); m.pic((-1.37, 0, -.1), (1, 0, 0), 1.4, 1.2, 1.9, .5, 'still', .012, 'mark')
# ---- the bank at z 59.8 and the tunnel's portal. World coordinates minus z 59.8; faces -z
m = new('bank'); CC = '#c2bdb2'
for s in (-1, 1): o, u = ((44.4, 0, 0), (-1, 0, 0)) if s > 0 else ((-4.5, 0, 0), (-1, 0, 0)); m.face(o, u, 39.9, 7.0, 'concrete', CC); [m.ob(o, u, a - .16, a + .16, 0, 6.9, 0, .045, 'concrete', '#aaa59a', skip='i') for a in np.arange(3.2, 39, 4.4)]
m.face((4.5, 0, 0), (-1, 0, 0), 9, 7.0, 'concrete', CC, b0=5.0); m.b2((-44.4, 6.95, -.25), (44.4, 7.2, .7), 'concrete', '#b0aba0', .02); [m.b2((s * 4.5, 0, -.045), (s * 5.05, 5.5, 0), 'stone', '#d8d2c4', 0) for s in (-1, 1)]; m.b2((-5.05, 5.0, -.045), (5.05, 5.5, 0), 'stone', '#d8d2c4', 0)
for P in (((4.5, 0), (4.5, 5)), ((4.5, 5), (-4.5, 5)), ((-4.5, 5), (-4.5, 0))): (a, b), (c, d) = P; m.add([(a, b, 0), (c, d, 0), (c, d, .22), (a, b, .22)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'concrete', '#a8a398')
[m.leaf((x, 7.3 + r_(-.1, .5), .2 + r_(0, .8)), (0, .7, -.7), 1.0, 'reed0' if i % 3 else 'green', h=1.0, face=(0, .1, -1), roll=r_(-.1, .1)) for i, x in enumerate(np.linspace(-43, 43, 34 if LO else 90))]
for cx, ln in ((-5.9, 3.6), (-7.2, 2.4), (6.4, 4.4), (8.2, 2.2), (-14, 3), (13, 4.6), (22, 3.5), (-24, 5), (31, 4), (-36, 3.4), (2.6, 1.3), (-2.0, 1.0)):
    for i in range(int(ln * (4 if LO else 11))): t = r_(0, 1); m.leaf((cx + rng.normal(0, .55) * (1 - .6 * t), 7.1 - ln * t, -.06), (rng.normal(0, .2), .25, -1), r_(.35, .65), 'ivy', face=(rng.normal(0, .25), .1, -1), ao=.6 + .4 * r_(0, 1))
[m.pic((44.4, 0, 0), (-1, 0, 0), a, 6.1, 5, 1.7, 'runs', .012, 'mark') for a in (8, 17, 26, 34, 44, 54, 63, 74, 82)]
m = new('welcome'); m.b2((-.95, 0, -.06), (-.85, 2.0, .06), 'wood', '#a99478', .01); m.b2((.85, 0, -.06), (.95, 2.0, .06), 'wood', '#a99478', .01); m.b2((-1.15, .75, -.02), (1.15, 1.83, .05), 'wood', '#4d6c5b', .01); m.quad((0, 1.29, .056), 2.2, 1.03, 'card', 'welcome')
m = new('board'); m.box((0, .2, 0), (.03, .5, .03), 'wood', '#8d8578', 0); m.quad((0, .52, .02), .84, .30, 'card', 'b_school')
# ---- what stands beyond the edges: shapes for the fog
for n, (W, D, H, r) in enumerate(((11, 9, 5, 3.2), (9, 11, 5.4, 3.6), (14, 10, 6.4, 0))):
    m = new(f'far{n}'); w4 = S(W, D); hs = [(1.4, 3.4, 2.7, 4.7), (W - 2.7, 3.4, W - 1.4, 4.7)]
    for k, (o, u, w) in w4.items(): m.face(o, u, w, H, 'board', '#ffffff'); [m.add([V3(*o) + V3(*u) * a + UP * b + np.cross(V3(*u), UP) * .01 for a, b in ((q[0], q[1]), (q[2], q[1]), (q[2], q[3]), (q[0], q[3]))], [[0, 1, 2, 3]], 'win', V3(1, 0, .8), uv=[[(0, 0), (1, 0), (1, 1), (0, 1)]], ao=rng.integers(1, 255) / 255) for q in hs]
    if r: [m.poly(*w4[k][:2], [(0, H), (D if n == 0 else W, H), ((D if n == 0 else W) / 2, H + r)], 'board', '#ffffff') for k in ('rl' if n == 0 else 'fb')]; [(m.slope((-s * (W / 2 + .3), H - .2, s * (D / 2 + .4)), (s * (W / 2 + .3), H - .2, s * (D / 2 + .4)), (s * (W / 2 + .3), H + r + .1, 0), (-s * (W / 2 + .3), H + r + .1, 0), under=False) if n == 0 else m.slope((s * (W / 2 + .4), H - .2, s * (D / 2 + .3)), (s * (W / 2 + .4), H - .2, -s * (D / 2 + .3)), (0, H + r + .1, -s * (D / 2 + .3)), (0, H + r + .1, s * (D / 2 + .3)), under=False)) for s in (1, -1)]; m.b2((2, H + r * .5, -.4), (2.7, H + r + 1, .3), 'stone', '#b49a88', 0)
    else: m.b2((-W / 2 - .2, H - .1, -D / 2 - .2), (W / 2 + .2, H + .2, D / 2 + .2), 'concrete', '#a8a49c', 0)
# ---- things that are heard: a wind chime (origin at its hook), its bracket, a garden gate (origin at the hinge, along +x), the house's voice (origin at the centre, faces +z)
m = new('chime'); BR = '#d8bc84'; m.lathe([(.085, -.13), (.09, -.12), (.085, -.11)], 10, 'paint', '#b08a60')
for i in range(5): a = i * 1.2566; x, z = .062 * np.cos(a), .062 * np.sin(a); m.cyl((x, -.13, z), (x, -.17, z), .003, 3, 'paint', '#e8e0d0'); m.cyl((x, -.17, z), (x, -.40 - .045 * i, z), .011, 5 if LO else 7, 'paint', BR)
m.cyl((0, 0, 0), (0, -.56, 0), .003, 3, 'paint', '#e8e0d0'); m.lathe([(.03, -.33), (.034, -.32), (.03, -.31)], 7, 'paint', '#b08a60'); m.box((0, -.60, 0), (.07, .10, .008), 'paint', '#7fa3a0', 0)
m = new('chimearm'); m.b2((-.02, -.16, -.31), (.02, .10, -.29), 'paint', '#4d5a5e', 0); m.strut((0, .03, -.3), (0, .03, .03), .018, .018, 'paint', '#4d5a5e'); m.strut((0, -.14, -.3), (0, .02, -.08), .014, .014, 'paint', '#4d5a5e'); m.cyl((0, .03, 0), (0, 0, 0), .006, 4, 'paint', '#4d5a5e')
m = new('gate'); [m.b2((x, .10, -.03), (x + .07, 1.12, .03), 'wood', '#e8e2d4', 0) for x in (.02, 1.11)]; [m.b2((.02, y, -.022), (1.18, y + .08, .022), 'wood', '#e8e2d4', 0) for y in (.26, .86)]; [m.b2((x - .035, .14, .022), (x + .035, 1.06 + .10 * np.sin((x - .1) / 1.0 * np.pi), .040), 'wood', '#f2ede0', 0) for x in np.linspace(.17, 1.03, 7)]; m.strut((.09, .32, -.03), (1.11, .88, -.03), .05, .02, 'wood', '#dcd4c4'); [m.b2((-.05, y, -.012), (.16, y + .035, .045), 'wood', '#5a5248', 0) for y in (.28, .88)]
m = new('voice'); m.b2((-.19, -.075, -.04), (.19, .075, .03), 'paint', '#d8dcd8', .012); m.b2((-.16, -.05, .028), (.09, .05, .034), 'rubber', '#5a6468', 0); [m.b2((-.15, y - .004, .034), (.08, y + .004, .038), 'paint', '#aeb6b4', 0) for y in ((0,) if LO else (-.033, -.011, .011, .033))]; [m.b2((x - .012, .07, -.012), (x + .012, .10, .012), 'paint', '#7c878e', 0) for x in (-.12, .12)]
if __name__ == '__main__': bake_write('sb_props', L, 22, 1.2)
