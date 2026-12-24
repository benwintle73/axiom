# Everything made by hands or machines in the open country. Origin: middle of the foot, y 0; sizes are the boxes of src/level/country/layout.js.
# run: [LO=1] /opt/bl/v/bin/python tools/blender/co_props.py
from city_lib import *
L = []; W, G1, G2, DK, OR, RU, CO = '#e4e2da', '#b9bab4', '#8d9190', '#2b2e30', '#d9622a', '#7a4327', '#b8b2a4'
def new(n): m = Mesh(n); L.append(m); return m
def r(a, b): return a + (b - a) * rng.random()
sin, cos, pi = np.sin, np.cos, np.pi
def layers(m, hx, hz, y0, y1, f=lambda t: 1., tint=W, st=.075, mat='paint', at=(0, 0, 0), g=.007, rc=.22, yaw=0):  # printed wall: a rounded section laid down in beads. f(t) scales it with height
    n = max(2, round((y1 - y0) / (st if not LO else .3))); q = 3 if LO else 5; a = [(sx, sz, k) for sx, sz, k in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3))]; V, F, U = [], [], []; pr = []
    for i in range(n): t0, t1 = i / n, (i + 1) / n; pr += [(t0 + .001, -g), ((t0 + t1) / 2, 0), (t1 - .001, -g)] if not LO else [(t0, 0)]
    if LO: pr.append((1, 0))
    for t, d in pr:
        s = f(t); X, Z = hx * s + d, hz * s + d; c = min(rc, X * .9, Z * .9)
        for sx, sz, k in a:
            for j in range(q): h = k * pi / 2 + j / (q - 1) * pi / 2; V.append((sx * (X - c) + c * cos(h), y0 + (y1 - y0) * t, sz * (Z - c) + c * sin(h)))
    N = 4 * q
    for i in range(len(pr) - 1):
        for j in range(N): k = (j + 1) % N; F.append([i * N + j, (i + 1) * N + j, (i + 1) * N + k, i * N + k])
    F += [[(len(pr) - 1) * N + j for j in range(N)][::-1], [j for j in range(N)]]; m.add(V, F, mat, tint, at, (0, yaw, 0), ang=35); return m
def arch(R, y, n=12): return [(R * cos(t), y + R * sin(t)) for t in np.linspace(0, pi, n)]

# ---- the light fence
m = new('post'); layers(m, .22, .22, 0, .5, lambda t: 1 - .15 * t, G1); layers(m, .15, .17, .5, 2.62, lambda t: 1 - .22 * t); m.box((0, 2.7, 0), (.30, .16, .34), 'paint', DK, .03)
for s in (1, -1):
    for y in (.75, 1.3, 1.85, 2.4): m.box((s * .15, y, 0), (.05, .16, .14), 'metal', '#777b7c', .01); m.sw((s * .178, y, 0), (.012, .10, .08), 'amber')
m.cyl((0, 2.7, 0), (0, 3.05, 0), .02, 6, 'metal'); m.sw((0, 3.06, 0), (.05, .06, .05), 'red')
m = new('pylon'); layers(m, .55, .55, 0, .42, lambda t: 1 - .10 * t, G1, rc=.16); m.lathe([(.36, .42), (.40, .55), (.30, .75), (.22, 1.05), (.20, 2.2), (.27, 2.55), (.30, 2.7)], 20, 'paint', W)
for y in np.arange(.95, 2.35, .17): m.lathe([(.27, y), (.31, y + .02), (.31, y + .07), (.27, y + .09)], 20, 'metal', '#c07a45', capb=False, capt=False); m.sw((0, y + .125, 0), (.44, .02, .44), 'fire', rot=(0, y * 2, 0))
for k in range(4):
    a = k * pi / 2 + pi / 4; c, s = cos(a), sin(a); m.extrude([(.30, .4), (.50, .42), (.46, 1.0), (.40, 2.4), (.52, 3.1), (.42, 3.5), (.30, 3.2), (.28, 2.4), (.34, 1.0)], .10, 'paint', W, rot=(0, -a, 0), b=.015); m.box((.44 * c, .62, .44 * s), (.16, .12, .16), 'metal', '#6d7173', .02, rot=(0, -a, 0))
m.lathe([(.0, 2.72), (.20, 2.74), (.24, 2.95), (.16, 3.16), (0, 3.2)], 18, 'paint', DK); m.sw((0, 3.02, 0), (.40, .06, .40), 'fire', rot=(0, .78, 0)); m.sw((0, 2.9, 0), (.42, .03, .42), 'fire'); [m.tube([(.3 * cos(a), .5, .3 * sin(a)), (.62 * cos(a), .3, .62 * sin(a)), (.8 * cos(a + .3), .03, .8 * sin(a + .3))], .035, 6, 'rubber') for a in (.2, 2.3, 4.1)]
# ---- plates to stand behind
for n, h in (('panel0', 1.2), ('panel1', 1.9)):
    m = new(n); layers(m, 1.5, .11, 0, h, lambda t: 1, W, rc=.08)
    for x in (-1.3, -.45, .45, 1.3): m.extrude([(-.22, 0), (.22, 0), (.17, .10), (.13, h * .75), (.0, h - .05), (-.13, h * .75), (-.17, .10)], .12, 'paint', G1, at=(x, 0, 0), rot=(0, pi / 2, 0), b=.015)
    layers(m, 1.5, .16, 0, .14, tint=G2, rc=.1); m.box((0, h - .02, 0), (2.9, .06, .24), 'paint', G2, .02); [m.box((x, h * .5, s * .118), (.5, .05, .02), 'paint', OR, .004) for x in (-.88, .88) for s in (1, -1)]
# ---- the bridge they print: from the south bank (z +3.6) to the north one
m = new('bridge'); N = 24 if not LO else 10
for i in range(N):
    z = 3.6 - 7.2 * (i + .5) / N; d = 7.2 / N; t = abs(i + .5 - N / 2) / (N / 2); m.box((0, -.09, z), (6.1, .18, d - .012), 'paint', W if i % 2 else G1, .012)
    if i % 2 == 0:
        dep = .25 + .75 * t * t
        for x in (-2.4, -.8, .8, 2.4): m.box((x, -.18 - dep / 2, z), (.18, dep, d * 1.9), 'paint', G2, .02)
        m.box((0, -.26, z), (5.6, .10, .10), 'metal', '#7c8082')
for s in (1, -1):
    m.box((s * 3.0, .10, 0), (.12, .22, 7.16), 'paint', G1, .02); m.sw((s * 2.93, .12, 0), (.012, .03, 7.0), 'amber')
for z in (3.45, -3.45): m.box((0, .012, z), (5.8, .02, .16), 'paint', OR, 0)
# ---- what is left of the road bridge: two girders, broken ends
m = new('oldbridge')
for s in (1, -1):
    x = s * 3.3; m.box((x, .52, 0), (.26, 1.04, 12.8), 'concrete', CO, .03); m.box((x, 1.07, 0), (.38, .10, 12.8), 'concrete', '#c9c3b4', .02); m.box((x, -.35, 0), (.42, .74, 12.6), 'concrete', '#a59f90', .04)
    for z in np.arange(-5.6, 5.7, 1.4): m.box((x - s * .14, .5, z), (.05, .7, .9), 'concrete', '#a29c8d', .015)
    for i in range(7 if not LO else 2): z = r(-6, 6); m.box((x + r(-.03, .03), r(.1, 1), z), (.32, r(.05, .16), r(.1, .5)), 'char', '#6f665a', .02)
for e in (1, -1):  # the ends of the deck, torn, with the steel hanging out
    for i in range(9): x = -3 + i * .75; l = r(.2, 1.5); z0 = e * 6.4; z1 = e * (5.1 - l * .55); m.b2((x - .375, -.36, min(z0, z1)), (x + .375, -.005, max(z0, z1)), 'asphalt' if 0 else 'concrete', '#8f8b82', .04)
    if not LO:
        for i in range(26): x = r(-3, 3); y = r(-.3, -.08); z = e * r(4.4, 4.9); m.tube([(x, y, z + e * .3), (x + r(-.1, .1), y - r(0, .1), z - e * r(.2, .5)), (x + r(-.3, .3), y - r(.2, .8), z - e * r(.5, .9))], .010, 4, 'metal', RU)
    m.b2((-4.4, -3.2, e * 4.7 if e < 0 else 4.7), (4.4, -.34, e * 6.4), 'concrete', '#a8a294', .06)
for i in range(16 if not LO else 5): m.box((r(-2.8, 2.8), r(-2.8, -2.1), r(-3.4, 3.4)), (r(.4, 1.6), r(.25, .6), r(.4, 1.4)), 'concrete', '#928d82', .05, rot=(r(-.6, .6), r(0, 3), r(-.5, .5)))
# ---- the yard
def stack(n, hx, hz, h):
    m = new(n); ny = round((h - .14) / .29); bh = (h - .14) / ny; [m.box((x, .06, 0), (.12, .12, hz * 1.9), 'wood', '#8b7453', .01) for x in np.linspace(-hx * .8, hx * .8, 4)]
    nx, nz = max(1, round(hx * 2 / .62)), max(1, round(hz * 2 / .62)); a, b = hx * 2 / nx, hz * 2 / nz
    for j in range(ny):
        for i in range(nx):
            for k in range(nz):
                if j == ny - 1 and rng.random() < .22: continue
                m.box((-hx + a * (i + .5) + r(-.012, .012), .13 + bh * (j + .5), -hz + b * (k + .5) + r(-.012, .012)), (a - .02, bh - .012, b - .02), 'concrete', [W, '#d3cfc3', '#c6c2b7'][rng.integers(3)], .025, rot=(0, r(-.02, .02), 0))
    for x in np.linspace(-hx * .6, hx * .6, 2): m.box((x, h * .5, 0), (.05, h * .94, hz * 2 + .025), 'metal', OR, 0)
stack('stack0', 2.2, .9, 1.3); stack('stack1', .9, 2., 1.3); stack('stack2', 1.8, .7, 1.2)
m = new('silo')
for k in range(4): a = k * pi / 2 + pi / 4; m.strut((1.45 * cos(a), 0, 1.45 * sin(a)), (1.35 * cos(a), 1.7, 1.35 * sin(a)), .16, .16, 'paint', G2, .02); m.box((1.45 * cos(a), .05, 1.45 * sin(a)), (.42, .1, .42), 'concrete', CO, .02); b = a + pi / 2; m.strut((1.45 * cos(a), .3, 1.45 * sin(a)), (1.38 * cos(b), 1.45, 1.38 * sin(b)), .05, .05, 'metal')
pr = [(.18, .55), (.24, .7), (1.45, 1.75)]; y = 1.75
while y < 4.55: pr += [(1.47, y + .02), (1.50, y + .07), (1.47, y + .12)] if not LO else [(1.48, y + .06)]; y += .14 if not LO else .7
m.lathe(pr + [(1.45, 4.62), (.95, 4.9), (.35, 5.0), (.3, 5.12), (0, 5.14)], 32, 'paint', W); m.ladder(0, 1.56, .2, 4.7, 0, OR, True); m.tube([(.0, .6, 0), (.0, .35, .3), (.3, .3, 1.2), (.7, .12, 2.1)], .11, 10, 'rubber'); m.sw((0, 3.2, -1.51), (.5, .08, .03), 'amber'); m.box((0, 3.4, 1.49), (.9, .5, .03), 'paint', OR, .01)
m = new('mixer'); m.box((0, .30, 0), (1.7, .22, 2.6), 'paint', DK, .04); [m.cyl((x, .30, z), (x + (.16 if x > 0 else -.16), .30, z), .29, 18, 'rubber', bev=.04) for x in (-.8, .8) for z in (-.9, .9)]; m.lathe([(.35, -.85), (.72, -.55), (.80, 0), (.70, .55), (.42, .95), (.40, 1.02)], 24, 'paint', W, capt=False, at=(0, 1.10, -.1), rot=(1.15, 0, 0)); m.lathe([(0, .1), (.60, .3), (.66, .55), (.39, .95), (.40, 1.02)][::-1], 24, 'concrete', '#6e675c', capb=False, at=(0, 1.10, -.1), rot=(1.15, 0, 0))
for t in (-.3, .15, .5): m.lathe([(.80, t), (.84, t + .03), (.80, t + .07)], 24, 'metal', '#74787a', capb=False, capt=False, at=(0, 1.10, -.1), rot=(1.15, 0, 0))
m.box((0, .75, -1.05), (1.1, .7, .6), 'paint', OR, .05); m.sw((0, .95, -1.36), (.5, .05, .02), 'amber'); m.tube([(.4, .7, .9), (.7, .5, 1.3), (.9, .1, 1.5), (1.4, .06, 1.2)], .06, 8, 'rubber'); [m.strut((s * .62, .4, .1), (s * .86, 1.2, -.1), .08, .14, 'paint', G2, .01) for s in (1, -1)]
# ---- a sun collector: seven petals on a stalk that follow the light
m = new('solar'); layers(m, 1.7, .30, 0, .22, lambda t: 1 - .2 * t, G1, rc=.2)
for x in (-1.15, 0, 1.15):
    m.lathe([(.16, .2), (.10, .4), (.08, .85), (.12, .95)], 14, 'paint', W, at=(x, 0, 0)); m.lathe([(.0, -.05), (.14, 0), (.14, .06), (0, .1)], 14, 'metal', at=(x, 1.0, 0))
    for i in range(2):
        for j in range(2): R = Rm((-.75, 0, 0)); c = np.array([x, 1.04, 0]) + R @ np.array([(i - .5) * .56, .05, (j - .5) * .58]); m.box(c, (.54, .035, .56), 'dglass', '#5b7fae', .012, rot=(-.75, 0, 0)); m.box(c - R @ np.array([0, .035, 0]), (.50, .03, .52), 'metal', '#8a8d8f', .008, rot=(-.75, 0, 0))
m.tube([(-1.15, .5, .05), (-.6, .28, .12), (0, .5, .05), (.6, .28, .12), (1.15, .5, .05)], .025, 6, 'rubber'); m.sw((0, .32, .31), (.3, .03, .02), 'green')
# ---- rail wagon, left in the grass, and a hand trolley
m = new('wagon'); [m.box((x, .95, 0), (.12, .26, 9.0), 'metal', RU, .02) for x in (-.95, .95)]; m.box((0, 1.1, 0), (2.6, .10, 9.1), 'wood', '#6d5c47', .01)
for z in np.arange(-4.4, 4.5, .8 if not LO else 2.2): m.box((0, .97, z), (2.5, .14, .10), 'metal', RU, .01)
for s in (1, -1):
    for i in range(6):
        if (s, i) in ((1, 2), (-1, 5)): continue
        z = -3.78 + i * 1.51; [m.box((s * 1.29, y, z), (.05, .24, 1.46), 'wood', ['#8a5038', '#7c4632', '#93603f'][rng.integers(3)], .008, rot=(0, 0, r(-.02, .02))) for y in (1.30, 1.56, 1.82, 2.07)]; [m.box((s * 1.33, 1.65, z + d), (.05, 1.1, .08), 'metal', RU, .01) for d in (-.55, .55)]
for e in (1, -1):
    m.box((0, 1.6, e * 4.55), (2.6, .95, .07), 'metal', '#80492c', .01); [m.box((x, 1.6, e * 4.61), (.09, 1.0, .07), 'metal', RU, .01) for x in (-1.1, -.4, .4, 1.1)]; [m.lathe([(.05, 0), (.05, .25), (.21, .26), (.21, .30), (0, .32)], 16, 'metal', RU, at=(x, 1.0, e * 4.5), rot=(e * pi / 2, 0, 0)) for x in (-.88, .88)]
    for z in (e * 3.35, e * 2.0):
        m.cyl((-1.0, .46, z), (1.0, .46, z), .07, 10, 'metal', RU)
        for s in (1, -1): m.lathe([(.10, -.07), (.12, -.02), (.40, -.02), (.46, -.045), (.50, -.05), (.50, -.02), (.46, .0), (.46, .07), (.40, .07), (.38, .03), (.12, .03), (.10, .08)], 30, 'metal', '#8a5a3c', at=(s * .75, .47, z), rot=(0, 0, -s * pi / 2))
    [m.box((s * .98, .55, e * 2.67), (.10, .32, 1.9), 'metal', RU, .03) for s in (1, -1)]
m = new('trolley'); m.box((0, .36, 0), (1.3, .08, 2.1), 'wood', '#8b7453', .01); [m.box((s * .55, .29, 0), (.08, .12, 2.1), 'metal', OR, .01) for s in (1, -1)]; [m.lathe([(.05, -.03), (.17, -.03), (.20, -.04), (.20, -.02), (.17, .03), (.05, .03)], 18, 'metal', '#77706a', at=(s * .58, .2, z), rot=(0, 0, pi / 2)) for s in (1, -1) for z in (-.7, .7)]; m.box((-.25, .58, -.4), (.6, .36, .8), 'paint', '#4f5b43', .02); m.box((.3, .52, .45), (.5, .24, .6), 'wood', '#a2875c', .01); m.tube([(-.5, .4, 1.0), (-.5, .88, 1.05), (.5, .88, 1.05), (.5, .4, 1.0)], .022, 8, 'metal', OR)
# ---- the survey mast: four raked legs, a lattice, dishes, a crown of feelers
m = new('mast')
for sx in (1, -1):
    for sz in (1, -1):
        a, b = np.array([sx * 3.4, .1, sz * 3.4]), np.array([sx * .75, 9.2, sz * .75]); m.strut(a, b, .26, .26, 'paint', W, .03); m.box((sx * 3.4, .16, sz * 3.4), (1.1, .32, 1.1), 'concrete', CO, .05); m.strut(a + (b - a) * .02, a + (b - a) * .22, .36, .36, 'paint', G2, .03)
for t in (.22, .48, .74):
    h = .1 + 9.1 * t; w = 3.4 + (.75 - 3.4) * t; P = [(w, h, w), (-w, h, w), (-w, h, -w), (w, h, -w)]; [m.strut(P[i], P[(i + 1) % 4], .10, .10, 'paint', G1) for i in range(4)]; t2 = min(1, t + .26); h2 = .1 + 9.1 * t2; w2 = 3.4 + (.75 - 3.4) * t2; Q = [(w2, h2, w2), (-w2, h2, w2), (-w2, h2, -w2), (w2, h2, -w2)]; [(m.strut(P[i], Q[(i + 1) % 4], .05, .05, 'metal'), m.strut(P[(i + 1) % 4], Q[i], .05, .05, 'metal')) for i in range(4)]
layers(m, .72, .72, 0, 1.6, lambda t: 1 - .2 * t, G1); m.lathe([(.42, 1.6), (.34, 2.2), (.30, 8.8), (.40, 9.2)], 20, 'paint', W); m.truss((0, 9.2, 0), (0, 21, 0), 1.2, 1.2, 12, 'paint', W, .11, .05); m.box((0, 9.25, 0), (2.0, .16, 2.0), 'paint', G2, .03); m.rail([(1, 9.3, 1), (-1, 9.3, 1), (-1, 9.3, -1), (1, 9.3, -1), (1, 9.3, 1)], .95, tint=OR); m.ladder(.0, .66, 9.3, 20.5, 0, OR, True)
for y, a, R in ((12.5, .4, .85), (14.6, 2.5, .7), (16.4, 4.4, .95), (18.4, 1.2, .55), (19.4, 3.5, .6)): m.lathe([(.08, -.35), (.10, -.1), (R * .5, .02), (R * .85, .16), (R, .32), (R * .96, .33), (R * .8, .20), (R * .4, .07), (0, .03)], 28, 'paint', W, at=(1.0 * cos(a), y, 1.0 * sin(a)), rot=(pi / 2, pi / 2 - a, 0)); m.cyl((1.0 * cos(a), y, 1.0 * sin(a)), (1.75 * cos(a), y, 1.75 * sin(a)), .03, 6, 'metal')
m.lathe([(.7, 21), (.85, 21.3), (.6, 21.8), (.25, 22.2), (.12, 24)], 20, 'paint', W)
for k in range(9): a = k * 2 * pi / 9; m.tube([(.5 * cos(a), 21.6, .5 * sin(a)), (1.5 * cos(a), 22.2, 1.5 * sin(a)), (2.0 * cos(a), 23.4, 2.0 * sin(a))], .03, 6, 'metal'); m.sw((2.0 * cos(a), 23.45, 2.0 * sin(a)), (.07, .1, .07), 'red')
for y in (21.15, 8.9, 1.72): m.sw((0, y, 0), (1.05 if y > 20 else .66, .06, 1.05 if y > 20 else .66), 'amber', rot=(0, .78, 0))
[m.tube([(.35 * cos(a), 1.6, .35 * sin(a)), (.62 * cos(a), .9, .62 * sin(a) + .1), (.8 * cos(a), .08, 1.2 + .4 * sin(a)), (.6 * cos(a), .06, 3.2)], .045, 7, 'rubber') for a in (.5, 1.2, 1.9, 2.6)]
m = new('desk'); layers(m, 1.1, .36, 0, .82, lambda t: 1 - .1 * t, G1); m.box((0, .92, 0), (2.6, .14, 1.0), 'paint', W, .04); m.box((0, 1.0, .03), (1.9, .02, .6), 'dglass', '#ffffff', .005)
for x in (-.62, 0, .62): m.sw((x, 1.015, .05), (.52, .008, .42), 'cyan')
[m.box((x, 1.03, -.36), (.5, .16, .10), 'paint', DK, .03) for x in (-.8, .8)]; m.sw((0, .55, .37), (1.4, .03, .02), 'amber')
# ---- the road and what drives on it
m = new('guard')
sec = [(.0, -.16), (.05, -.13), (.05, -.07), (0, -.035), (0, .035), (.05, .07), (.05, .13), (.0, .16)]; V = [(x, .60 + y, z + d * 0) for x in (-2., 2.) for z, y in sec for d in (0,)]; n = len(sec); m.add(V + [(x, y, z - .012) for x, y, z in V], [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)] + [[2 * n + i, 3 * n + i, 3 * n + i + 1, 2 * n + i + 1] for i in range(n - 1)], 'paint', '#c3c3bd', at=(0, 0, .04)); m.box((0, .38, -.03), (.10, .78, .12), 'paint', '#8c7a68', .01); m.box((0, .6, 0), (.12, .2, .07), 'paint', '#8c8a84', .01)
def hauler(n, cage):
    m = new(n)  # drives towards -x. ten metres, no cab, no driver
    m.extrude([(-5.0, .75), (-4.9, .48), (4.9, .48), (5.0, .7), (5.0, 1.02), (-5.0, 1.02)], 2.36, 'paint', DK, b=.03)
    for x in (-3.9, -2.75, 2.2, 3.35):
        for s in (1, -1): m.lathe([(.20, -.17), (.47, -.17), (.53, -.12), (.53, .12), (.47, .17), (.30, .17), (.28, .06), (.10, .08), (0, .09)], 28, 'rubber', '#ffffff', at=(x, .53, s * 1.10), rot=(s * pi / 2, 0, 0)); m.lathe([(.315, .13), (.30, .165), (.285, .165), (.27, .07), (.27, .07), (.13, .045), (.13, .045), (.125, .10), (.11, .115), (0, .115)], 28, 'metal', '#8d9092', at=(x, .53, s * 1.10), rot=(s * pi / 2, 0, 0)); [m.cyl((x + .19 * np.cos(a), .53 + .19 * np.sin(a), s * 1.155), (x + .19 * np.cos(a), .53 + .19 * np.sin(a), s * 1.195), .022, 6, 'metal', '#5f6264') for a in np.arange(8) * pi / 4 if not LO]; m.box((x, 1.10, s * 1.14), (1.18, .06, .30), 'paint', DK, .02)
    # nose
    m.extrude([(-5.0, .8), (-3.7, .8), (-3.7, 2.95), (-4.3, 2.9), (-4.85, 2.2), (-5.05, 1.3)], 2.44, 'paint', W, b=.07); m.box((-4.99, 1.62, 0), (.10, .10, 2.1), 'paint', DK, .02, rot=(0, 0, -.12)); m.sw((-5.045, 1.62, 0), (.02, .05, 1.9), 'white', rot=(0, 0, -.12)); [m.sw((-5.06, .98, s * .92), (.03, .10, .34), 'white') for s in (1, -1)]; m.lathe([(.0, 0), (.24, .0), (.22, .12), (.1, .18), (0, .19)], 18, 'paint', DK, at=(-4.0, 2.93, 0))
    for s in (1, -1): m.box((-4.25, 1.9, s * 1.225), (.7, .9, .02), 'paint', G1, .008); m.box((-4.25, 1.05, s * 1.23), (.9, .22, .02), 'paint', OR, .006)
    if not cage:
        m.box((.72, 2.0, 0), (8.5, 1.96, 2.5), 'paint', W, .06)
        for x in np.arange(-3.1, 4.8, .52 if not LO else 1.6): [m.box((x, 2.0, s * 1.262), (.10, 1.8, .035), 'paint', G1, .01) for s in (1, -1)]
        [m.box((.72, y, s * 1.27), (8.4, .07, .03), 'paint', OR, .005) for s in (1, -1) for y in (1.14,)]; m.box((4.98, 2.0, 0), (.04, 1.7, 2.2), 'paint', G2, .01); [m.sw((5.01, 1.2, s * 1.0), (.02, .10, .3), 'red') for s in (1, -1)]
    else:  # the one with a window
        m.box((.72, 1.22, 0), (8.5, .40, 2.5), 'paint', W, .05); m.box((.72, 2.86, 0), (8.5, .22, 2.5), 'paint', W, .05); [m.box((x, 2.1, 0), (.22, 1.5, 2.5), 'paint', W, .04) for x in (-3.42, 4.86)]
        for s in (1, -1):
            for x in (-1.6, .7, 3.0): m.box((x, 2.1, s * 1.17), (.14, 1.5, .10), 'paint', G1, .02)
            for a, b in ((-3.3, -1.68), (-1.52, .62), (.78, 2.92), (3.08, 4.74)): V = [(a, 1.42, s * 1.19), (b, 1.42, s * 1.19), (b, 2.76, s * 1.19), (a, 2.76, s * 1.19)]; m.add(V, [[0, 1, 2, 3] if s > 0 else [3, 2, 1, 0]], 'cglass', np.array([0, 1, 1]), uv=[[(0, 0), (1, 0), (1, 1), (0, 1)]], ao=1.); [m.cyl((x, 1.42, s * 1.12), (x, 2.76, s * 1.12), .016, 6, 'metal') for x in np.arange(a + .27, b - .1, .27)]
        m.box((.72, 1.44, 0), (8.3, .04, 2.2), 'paint', '#55595b', 0); m.sw((.72, 2.745, 1.02), (7.4, .012, .07), 'white'); m.sw((.72, 2.745, -1.02), (7.4, .012, .07), 'white'); [m.box((.72, 1.72, s * .92), (7.8, .06, .40), 'paint', G2, .02) for s in (1, -1)]
hauler('truck', False); hauler('cage', True)
# ---- old power line over the hills
m = new('tower'); m.truss((0, 0, 0), (0, 17, 0), 4.6, 4.6, 5, 'metal', '#8b9092', .16, .08) if 0 else None
H = [(0, 3.1), (5, 2.35), (10, 1.65), (15, 1.05), (19, .75), (24, .6)]
for (y0, a), (y1, b) in zip(H[:-1], H[1:]):
    P = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
    for i in range(4): p, q = P[i], P[(i + 1) % 4]; m.strut((p[0] * a, y0, p[1] * a), (p[0] * b, y1, p[1] * b), .16, .16, 'paint', '#8f928f'); m.strut((p[0] * a, y0, p[1] * a), (q[0] * b, y1, q[1] * b), .07, .07, 'paint', '#8f928f', caps=False); m.strut((q[0] * a, y0, q[1] * a), (p[0] * b, y1, p[1] * b), .07, .07, 'paint', '#8f928f', caps=False); m.strut((p[0] * b, y1, p[1] * b), (q[0] * b, y1, q[1] * b), .08, .08, 'paint', '#8f928f', caps=False)
for y, w in ((16, 5.2), (19.5, 4.2), (23, 3.2)):
    for s in (1, -1): [m.strut((s * .7, y + d, e * .7), (s * w, y + .35, 0), .10, .10, 'paint', '#8f928f') for e in (1, -1) for d in (0, 1.1)]; m.lathe([(.05, -1.3), (.14, -1.2), (.05, -1.1), (.14, -.95), (.05, -.85), (.14, -.7), (.05, -.6), (.14, -.45), (.04, -.3), (.03, .35)], 8, 'paint', '#6d4a3a', at=(s * w, y, 0))
# ---- the tunnel: brick vault, rails, the fall that closed it, the stone front
m = new('tunnel'); Rr = 3.3; ys = 1.75; prof = [(Rr, 0)] + arch(Rr, ys, 9 if LO else 21) + [(-Rr, 0)]; nz = 4 if LO else 15; z0, z1 = 33.55, 48.2; V, F, U = [], [], []; acc = np.concatenate([[0], np.cumsum([np.hypot(*(np.array(prof[i + 1]) - prof[i])) for i in range(len(prof) - 1)])])
for j in range(nz + 1): V += [(x, y, z0 + (z1 - z0) * j / nz) for x, y in prof]
n = len(prof)
for j in range(nz):
    for i in range(n - 1): a = j * n + i; F.append([a, a + 1, a + n + 1, a + n][::-1]); z = lambda k: (z0 + (z1 - z0) * k / nz) / 1.2; U.append([(z(j), acc[i] / 1.2), (z(j), acc[i + 1] / 1.2), (z(j + 1), acc[i + 1] / 1.2), (z(j + 1), acc[i] / 1.2)][::-1])
m.add(V, F, 'stone', '#9a8674', ang=70, uv=U)
m.b2((-4.5, -.4, 32.9), (4.5, -.012, 50.2), 'concrete', '#75695a', 0); m.b2((-3.3, 0, 48.2), (3.3, 5.2, 48.6), 'stone', '#5d5348', 0)
for z in np.arange(35.2, 48, 3.2): m.tube([(x * .985, y * .99, z) for x, y in prof], .11, 6, 'stone', '#7d7468')
for x in (-.75, .75):
    m.strut((x, .17, 8.), (x, .17, 47), .07, .05, 'metal', '#8d6a50'); m.strut((x, .11, 8.), (x, .11, 47), .025, .10, 'metal', '#7d5238'); m.strut((x, .055, 8.), (x, .055, 47), .13, .02, 'metal', '#7d5238')
for z in np.arange(8.3, 46.6, .72 if not LO else 1.44): m.box((r(-.04, .04), .03, z), (2.35, .12, .24), 'wood', '#6e6252', .015, rot=(0, r(-.03, .03), r(-.01, .01)))
for i in range(70 if not LO else 18): t = rng.random() ** .6; z = 48.4 - 2.9 * t; m.box((r(-3, 3), max(.1, (1 - t) * 3.9 * r(.5, 1.05)), z), (r(.3, 1.3), r(.25, .9), r(.3, 1.1)), 'stone' if i % 3 else 'concrete', ['#8f8475', '#7d7266', '#a39a8b'][i % 3], .05, rot=(r(-1, 1), r(0, 3), r(-1, 1)))
m.tube([(-3.1, 2.6, 34), (-3.15, 2.45, 37), (-3.1, 2.62, 40), (-3.15, 2.4, 43), (-3.0, 2.5, 46)], .035, 6, 'rubber'); m.box((2.9, .55, 44.4), (.4, 1.1, .4), 'paint', OR, .03); m.cyl((2.9, 1.1, 44.4), (2.9, 1.8, 44.4), .03, 8, 'metal'); m.box((2.9, 2.0, 44.4), (.42, .34, .24), 'paint', DK, .03, rot=(.2, 2.3, 0)); m.sw((2.82, 1.98, 44.31), (.32, .24, .05), 'warm', rot=(.2, 2.3, 0))
m = new('portal'); zf = 33.75; ho = [(Rr + .02, -.3)] + arch(Rr + .02, ys, 11 if LO else 25) + [(-Rr - .02, -.3)]  # a stone wall with an arch in it: strips between the arch and the top
top = 8.4; [m.b2((s * 3.32 if s > 0 else -8.6, -.3, zf), (8.6 if s > 0 else -3.32, top, zf + 1.4), 'stone', '#a39a8a', .02) for s in (1, -1)]; A = arch(Rr + .02, ys, 11 if LO else 25)
for (xa, ya), (xb, yb) in zip(A[:-1], A[1:]): m.add([(xb, yb, zf), (xa, ya, zf), (xa, top, zf), (xb, top, zf)], [[3, 2, 1, 0]], 'stone', '#a39a8a')
B = [(Rr + .02, .0)] + A + [(-Rr - .02, 0)]
for i in range(27 if not LO else 13): t = (i + .5) / (27 if not LO else 13) * pi; c, s = cos(t), sin(t); m.box(((Rr + .36) * c, ys + (Rr + .36) * s, zf - .02), (.72 if i != 13 else .95, .39 if not LO else .82, .34), 'stone', ['#b9ae9b', '#aea38f', '#c2b8a6'][rng.integers(3)], .03, rot=(0, 0, t))
[m.box((s * (Rr + .36), .28 + k * .58, zf - .02), (.72, .55, .34), 'stone', ['#b9ae9b', '#aea38f'][k % 2], .03) for s in (1, -1) for k in range(3)]; m.box((0, 6.9, zf - .1), (17.4, .32, .42), 'stone', '#b5aa97', .04); m.box((0, top + .12, zf + .55), (17.7, .34, 2.0), 'stone', '#b5aa97', .05); [m.box((s * 7.4, 3.3, zf - .18), (1.5, 7.2, .5), 'stone', '#aba08e', .04) for s in (1, -1)]
for s in (1, -1):  # wing walls stepping down into the bank
    for k in range(6): m.b2((min(s * (8.6 + k * 1.5), s * (10.1 + k * 1.5)), -.3, zf + .15 + k * .12), (max(s * (8.6 + k * 1.5), s * (10.1 + k * 1.5)), 7.2 - k * 1.05, zf + 1.5 + k * .12), 'stone', '#988e7e', .03); m.box((s * (9.35 + k * 1.5), 7.3 - k * 1.05, zf + .8 + k * .12), (1.6, .22, 1.7), 'stone', '#b0a592', .03)
m.box((0, 6.2, zf - .06), (2.4, .62, .12), 'stone', '#c7bdab', .02)
for q in L:
    if hasattr(q, 'ao'): continue
    big = q.name in ('tunnel', 'portal', 'mast', 'tower'); q.bake(rays=20 if big or LO else 32, dist=2.4 if big else 1.2, ground=None if q.name in ('tunnel', 'bridge', 'oldbridge') else 0)
write_glb(os.path.join(MODELS, 'co_props.glb.bin'), L)
