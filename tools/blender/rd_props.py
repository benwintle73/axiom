# The road train and what stands beside its road. Everything that travels is measured from the deck: y 0 is the load floor, the road is y -1.35. Front is -z, x is the right-hand side seen from behind.
# run: [LO=1] /opt/bl/v/bin/python tools/blender/rd_props.py
from city_lib import *
L = []; RD = json.load(open(os.path.join(TEX, 'rd_atlas.json'))); sin, cos, pi = np.sin, np.cos, np.pi; Y0 = -1.35
W, G1, G2, DK, OR, RU, CO = '#e4e2da', '#b9bab4', '#8d9190', '#2b2e30', '#d9622a', '#7a4327', '#b8b2a4'
RED, BLUE, OLIVE, TAN, STEEL, YEL = '#8e2a22', '#2f4a5e', '#4c5238', '#9a8a68', '#82878a', '#d8900f'
def new(n): m = Mesh(n); L.append(m); return m
def r(a, b): return a + (b - a) * rng.random()
def arch(R, y, n=12): return [(R * cos(t), y + R * sin(t)) for t in np.linspace(0, pi, n)]
def sign(m, c, w, h, n, rot=(0, 0, 0)): m.quad(c, w, h, 'rsign', tuple(RD[n]), rot)  # a plate or stencil from rd_atlas
def loft(m, S, mat, caps=(1, 1), ang=38, flip=False):  # S: [(z, [(x, y) from the sill up to the middle of the roof])]. mat(i, j) -> (material, tint) or None for a hole; j counts the bands of the half profile, i the stretch along z
    n = len(S[0][1]); Vs, zs = [], [s[0] for s in S]
    for z, p in S: Vs += [(x, y, z) for x, y in p] + [(-x, y, z) for x, y in p[-2::-1]]
    k = 2 * n - 1; out = {}
    for i in range(len(S) - 1):
        for j in range(k - 1):
            q = mat(i, j if j < n - 1 else k - 2 - j, 1 if j < n - 1 else -1)
            if q: out.setdefault(q, []).append([i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j][::-1 if flip else 1])
    V = np.array(Vs, float)
    for (mt, ti), F in out.items(): m.add(V, F, mt, ti, ang=ang) if mt != 'cglass' else [m.add(V, [f], 'cglass', np.array([.0, 1, 1]), uv=[[(0, 0), (0, 1), (1, 1), (1, 0)]], ao=1.) for f in F]
    for e, on in enumerate(caps):
        if on: b = 0 if e == 0 else (len(S) - 1) * k; f = list(range(b, b + k)); m.add(V, [f[::-1] if e == 0 else f], *(on if isinstance(on, tuple) else mat(0 if e == 0 else len(S) - 2, 0, 1)), ang=20)
def wheel(m, x, z, y=Y0, R=.50, w=.30, dual=False, rim='#a7abac'):
    s = np.sign(x); rot = (0, 0, -s * pi / 2); c = y + R; h = w / 2
    for d in ((0, -s * (w + .05)) if dual else (0,)):
        at = (x + d, c, z); m.lathe([(R * .60, -h), (R - .03, -h), (R, -h + .04), (R, h - .04), (R - .03, h), (R - .06, h + .005), (R * .66, h - .01)], 32, 'rubber', at=at, rot=rot, ang=30, capt=False)
        if not LO and d == 0: [m.lathe([(R + .0008, q - .008), (R + .0008, q + .008)], 32, 'rubber', '#333333', at, rot, capb=False, capt=False) for q in (-.08, 0, .08)]
    dish = .10 if not dual else .13; m.lathe([(R * .665, h - .012), (R * .675, h + .004), (R * .645, h + .004), (R * .62, h - .03), (R * .58, h - dish), (R * .36, h - dish), (R * .33, h - .05), (R * .22, h - .03), (R * .20, h + .02), (R * .13, h + .035), (0, h + .035)], 32, 'metal', rim, (x, c, z), rot, capb=False, ang=35)
    if not LO:
        for i in range(10): t = i * pi / 5; q = (x + s * (h - dish + .012), c + sin(t) * R * .43, z + cos(t) * R * .43); m.cyl(q, (q[0] + s * .03, q[1], q[2]), .016, 6, 'chrome')
def fender(m, s, x0, x1, P, mat, tint):  # P: (z, y) along the wheel
    V, F = [], []
    for z, y in P: V += [(s * x0, y, z), (s * (x1 - .06), y, z), (s * x1, y - .04, z), (s * (x1 + .01), y - .13, z)]
    for i in range(len(P) - 1):
        for j in range(3): q = [i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4]; F.append(q[::-1] if s > 0 else q)
    m.add(V, F, mat, tint, ang=60); m.add(np.array(V) - (0, .012, 0), [f[::-1] for f in F], 'rubber', '#555555', ang=60)
def axle(m, z, x=1.33, dual=True): m.cyl((-x + .2, Y0 + .5, z), (x - .2, Y0 + .5, z), .065, 10, 'metal', '#55585a'); [wheel(m, s * x, z, dual=dual) for s in (1, -1)]; [m.box((s * .82, Y0 + .60, z), (.09, .10, 1.0), 'metal', '#4a4d4f', .02) for s in (1, -1)]
def lamp(m, p, col, sx=.05, sy=.05, sz=.12, ax='x'):
    s = np.sign(p[0]) if ax == 'x' else (1 if p[2] > 0 else -1); m.box(p, (sx + .02, sy + .04, sz + .05), 'rubber', '#777777', .012); o = np.array(p, float); o[0 if ax == 'x' else 2] += s * (sx if ax == 'x' else sz) * .5 + s * (.012 if ax == 'x' else .03); m.sw(o, (.014, sy, sz) if ax == 'x' else (sx, sy, .014), col)

# ================================================================ the tractor: an old long-nose, plated by hand. z 0 is where the cab sits; nose -4.2, frame runs back under the first deck
m = new('tractor'); PC = 'cpaint' if not LO else 'paint'; h = Y0
[m.box((s * .43, h + .98, .55), (.09, .27, 9.0), 'metal', '#3c3f41', .01) for s in (1, -1)]; [m.box((0, h + .98, z), (.82, .18, .10), 'metal', '#3c3f41', .01) for z in (-3.6, -1.2, 1.6, 2.6, 3.9, 4.95)]
for z in (2.75, 4.1): axle(m, z)
m.cyl((-1.0, h + .5, -3.0), (1.0, h + .5, -3.0), .07, 10, 'metal', '#55585a'); [wheel(m, s * 1.08, -3.0, w=.30) for s in (1, -1)]; m.box((0, h + 1.17, 3.5), (.95, .08, 1.3), 'metal', '#2f3133', .03); m.lathe([(0, 0), (.44, 0), (.46, .03), (.44, .06), (0, .06)], 24, 'metal', '#3a3c3e', at=(0, h + 1.2, 3.4))
hood = [(-4.02, .58, 1.86, .86), (-3.7, .62, 1.94, .86), (-3.0, .68, 2.0, .9), (-2.2, .76, 2.06, .96), (-1.72, .82, 2.1, 1.0)]  # half width, top, sill
loft(m, [(z, [(w, h + b), (w, h + t - .22), (w - .05, h + t - .09), (w - .18, h + t - .02), (w * .4, h + t), (0, h + t + .015)]) for z, w, t, b in hood], lambda i, j, s: (PC, RED), caps=(('metal', '#2c2e30'), 0))
cab = lambda w, y, top: [(w, h + .80), (w + .02, h + 1.25), (w + .02, h + 2.0), (w - .03, h + 2.18), (w - .13, h + top - .16), (w - .24, h + top - .03), (w * .5, h + top), (0, h + top + .02)]
loft(m, [(-1.72, cab(1.02, 0, 2.18)), (-1.70, cab(1.10, 0, 2.2)), (-1.36, cab(1.12, 0, 2.93)), (-1.2, cab(1.13, 0, 3.0)), (-.48, cab(1.13, 0, 3.03)), (-.30, cab(1.13, 0, 3.02))], lambda i, j, s: (('dglass', '#ffffff') if (j == 3 and i == 3) else (PC, RED)), caps=(0, 0))
m.add([(-.92, h + 2.2, -1.725), (.92, h + 2.2, -1.725), (.86, h + 2.84, -1.42), (-.86, h + 2.84, -1.42)], [[1, 0, 3, 2]], 'dglass'); [m.strut((s * .96, h + 2.17, -1.74), (s * .89, h + 2.88, -1.41), .07, .05, PC, RED) for s in (1, -1)]; m.strut((0, h + 2.18, -1.745), (0, h + 2.86, -1.43), .05, .04, PC, RED)
slp = lambda w, t: [(w, h + .92), (w, h + 1.3), (w, h + 2.3), (w, h + t - .42), (w - .07, h + t - .16), (w - .24, h + t - .03), (w * .5, h + t), (0, h + t + .02)]
loft(m, [(-.30, slp(1.12, 3.0)), (-.24, slp(1.17, 3.1)), (.05, slp(1.18, 3.42)), (1.55, slp(1.18, 3.48)), (1.62, slp(1.12, 3.42))], lambda i, j, s: (PC, RED if j != 1 else '#d8cfb8'), caps=(('paint', RED), ('paint', RED)))
[(m.box((s * 1.185, h + 2.72, 1.05), (.03, .34, .56), 'dglass', b=.01), m.box((s * 1.18, h + 2.72, 1.05), (.03, .40, .62), 'rubber', '#555555', .012)) for s in (1, -1)]; [m.b2((s * 1.17, h + 1.30, -.2), (s * 1.195, h + 1.33, 1.5), 'chrome') for s in (1, -1)]; sign(m, (1.186, h + 1.96, .66), 1.5, .44, 'okoro', (0, pi / 2, 0)); sign(m, (-1.186, h + 1.96, .66), 1.5, .44, 'okoro', (0, -pi / 2, 0))
for s in (1, -1):  # doors, wings, steps, tanks, stacks, mirrors, horns, welded plates
    for z in (-1.32, -.40): m.strut((s * 1.155, h + .95, z), (s * 1.155, h + 2.1, z), .008, .014, 'rubber', '#444444')
    m.strut((s * 1.155, h + .95, -1.32), (s * 1.155, h + .95, -.40), .014, .008, 'rubber', '#444444'); m.box((s * 1.17, h + 1.72, -.55), (.03, .04, .20), 'chrome', b=.012); m.box((s * 1.10, h + 2.42, -.86), (.04, .56, .74), 'metal', '#6d6257', .006, rot=(0, 0, s * .16)); m.box((s * 1.13, h + 2.44, -.86), (.05, .07, .52), 'rubber', '#222222', 0, rot=(0, 0, s * .16)); [m.cyl((s * 1.12, h + 2.42 + a * .22, -.86 + b * .31), (s * 1.155, h + 2.42 + a * .22, -.86 + b * .31), .018, 6, 'chrome') for a in (1, -1) for b in (1, -1)]
    fender(m, s, .60, 1.28, [(-3.0 + .66 * cos(t) * 1.0, h + .56 + .84 * sin(t) ** .8) for t in np.linspace(pi - .35, .30, 14 if not LO else 7)] + [(-2.05, h + .70), (-1.62, h + .64), (-1.10, h + .62)], PC, RED)
    m.lathe([(0, 0), (.24, 0), (.33, .03), (.35, .08), (.35, 1.42), (.33, 1.47), (.24, 1.5), (0, 1.5)], 28, 'chrome', '#cfd3d5', at=(s * .92, h + .72, -.92 + .05), rot=(pi / 2, 0, 0)); [m.lathe([(.352, 0), (.360, .01), (.360, .06), (.352, .07)], 28, 'metal', '#77797a', at=(s * .92, h + .72, z), rot=(pi / 2, 0, 0), capb=False, capt=False) for z in (-.55, .25)]
    for y, z in ((.62, -1.32), (.98, -1.18)): m.box((s * 1.14, h + y, z), (.26, .035, .42), 'metal', '#a0a4a5', .008)
    m.lathe([(.075, 0), (.075, .5), (.10, .52), (.10, 1.7), (.075, 1.72), (.075, 2.35)], 18, 'chrome', at=(s * 1.28, h + 1.15, -.14), capt=False); m.tube([(s * 1.28, h + 3.48, -.14), (s * 1.28, h + 3.62, -.12), (s * 1.30, h + 3.76, .02)], .076, 14, 'chrome'); [m.box((s * 1.28, h + y, -.14), (.24, .04, .05), 'metal', '#77797a', .008) for y in (1.72, 2.8)]
    m.tube([(s * 1.16, h + 2.62, -1.2), (s * 1.50, h + 2.60, -1.30), (s * 1.50, h + 1.92, -1.30), (s * 1.16, h + 1.92, -1.2)], .016, 6, 'chrome'); m.box((s * 1.50, h + 2.26, -1.31), (.20, .52, .07), 'chrome', b=.03); m.box((s * 1.50, h + 2.26, -1.272), (.16, .46, .008), 'dglass', b=0)
    m.box((s * .80, h + 1.42, -4.02), (.40, .26, .16), 'metal', '#8d9091', .04); m.sw((s * .80, h + 1.42, -4.108), (.30, .16, .02), 'white'); m.box((s * .80, h + 1.42, -4.13), (.36, .015, .02), 'metal', '#333333', 0); m.box((s * .80, h + 1.42, -4.13), (.015, .22, .02), 'metal', '#333333', 0); m.sw((s * 1.13, h + 1.32, -3.98), (.10, .07, .04), 'amber')
    m.lathe([(.03, 0), (.03, .30), (.05, .36), (.085, .42)], 14, 'chrome', at=(s * .30, h + 3.08, -.55), rot=(-pi / 2, 0, 0)); m.cyl((s * 1.02, h + 2.96, .1), (s * 1.12, h + 5.3, .25), .009, 5, 'rubber')
    [lamp(m, (s * 1.2, h + 1.12, z), 'amber') for z in (.1, 1.3)]
for x in np.linspace(-.62, .62, 5): m.lathe([(.055, 0), (.05, .05), (0, .07)], 12, 'chrome', '#777777', at=(x, h + 3.0, -1.12)); m.sw((x, h + 3.045, -1.165), (.07, .045, .03), 'amber')
[m.box((x, h + 1.44, -4.05), (.022, .86, .05), 'chrome', b=.004) for x in np.linspace(-.46, .46, 12 if not LO else 6)]; [m.box((0, h + y, -4.055), (1.06, .05, .08), 'chrome', b=.02) for y in (1.0, 1.89)]; [m.box((s * .53, h + 1.44, -4.055), (.05, .92, .08), 'chrome', b=.02) for s in (1, -1)]
m.extrude([(-1.2, 0), (1.2, 0), (1.26, .12), (1.26, .36), (-1.26, .36), (-1.26, .12)], .10, 'chrome', at=(0, h + .42, -4.22), b=.02); m.extrude([(-1.32, -.30), (1.32, -.30), (1.18, .34), (.55, .46), (-.55, .46), (-1.18, .34)], .05, 'metal', '#5d5348', at=(0, h + .86, -4.42), rot=(-.16, 0, 0), b=.01)  # a plough
[m.strut((x, h + .62, -4.47), (x, h + 1.22, -4.37), .10, .05, 'metal', '#463d34') for x in (-1.0, -.35, .35, 1.0)]; [m.tube([(x, h + .8, -4.28), (x, h + 1.55, -4.30), (x * .92, h + 1.98, -4.18)], .035, 8, 'metal', '#3b3d3e') for x in (-.6, .6)]; [m.cyl((-.62, h + y, -4.29), (.62, h + y, -4.29), .028, 8, 'metal', '#3b3d3e') for y in (1.25, 1.6)]
m.box((0, h + 2.94, -1.62), (1.96, .05, .36), PC, RED, .015, rot=(.18, 0, 0)); m.box((0, h + 2.66, -1.56), (1.86, .20, .03), 'metal', '#6d6257', .005, rot=(-.44, 0, 0)); m.box((0, h + 3.62, -.02), (1.9, .09, .11), 'metal', '#35383a', .02)
for x in np.linspace(-.8, .8, 6): m.lathe([(.03, 0), (.095, .03), (.105, .10), (.10, .115)], 16, 'metal', '#44474a', at=(x, h + 3.74, .02), rot=(-pi / 2, 0, 0)); m.sw((x, h + 3.74, -.095), (.125, .125, .012), 'white')
[m.strut((s * .85, h + 3.35, .02), (s * .85, h + 3.62, .0), .04, .04, 'metal', '#35383a') for s in (1, -1)]; sign(m, (0, h + .63, -4.285), .36, .18, 'plate', (0, pi, 0)); m.box((0, h + 1.9, 1.70), (1.5, 1.2, .16), 'metal', STEEL, .02); [m.tube([(x, h + 1.5, 1.72), (x * 1.1, h + .95, 2.1), (x, h + 1.25, 2.62)], .02, 6, 'rubber', c) for x, c in ((-.2, '#c23a2c'), (0, '#3a62b0'), (.2, '#cccccc'))]

# ================================================================ a deck: 14 m, 3.4 wide. origin at its middle. dolly: the wheels in front that a trailer behind another trailer needs
def deck(n, dolly=True, tail=False, tint='#7d6a52', side=BLUE):
    m = new(n); nb = 12; w = 3.24 / nb; bar = (3, 8)
    for i in range(nb):
        x = -1.62 + w * (i + .5)
        for k in range(4 if not LO else 1): l = 14 / (4 if not LO else 1); z = -7 + l * (k + .5); m.box((x, -.035 if i not in bar else -.031, z), (w - .010, .07, l - (.012 if k % 2 == i % 2 else .004)), *(('wood', ['#8b7a62', '#77664f', '#97866c', '#6b5c49'][rng.integers(4)]) if i not in bar else ('metal', '#6f7375')), .006)
    for s in (1, -1):
        m.box((s * 1.66, -.13, 0), (.08, .26, 14.0), 'paint', side, .012); m.box((s * 1.70, -.05, 0), (.03, .05, 13.96), 'metal', '#74787a', .008); m.box((s * 1.71, -.20, 0), (.022, .05, 13.96), 'metal', '#74787a', .006)
        for z in np.arange(-6.6, 6.7, .6 if not LO else 2.4): m.box((s * 1.70, -.125, z), (.05, .11, .10), 'metal', '#3c3f41', .008)
        for z in (-5.6, -2.8, 0, 2.8, 5.6): lamp(m, (s * 1.715, -.265, z), 'amber' if z < 5 else 'red', .03, .04, .11)
        m.box((s * .52, -.46, 0), (.14, .05, 13.2), 'metal', '#43474a', .008); m.box((s * .52, -.27, 0), (.03, .36, 13.2), 'metal', '#43474a', 0); m.box((s * .52, -.11, 0), (.16, .04, 13.2), 'metal', '#43474a', 0)
        z0 = 4.6; m.box((s * 1.46, Y0 + .62, 1.0), (.05, .42, 2.6), 'metal', '#565b5e', .02) if not LO else None; m.strut((s * 1.46, -.22, .0), (s * 1.46, Y0 + .8, .0), .05, .05, 'metal', '#565b5e'); m.strut((s * 1.46, -.22, 2.0), (s * 1.46, Y0 + .8, 2.0), .05, .05, 'metal', '#565b5e')
        m.box((s * 1.28, Y0 + .48, 6.62), (.62, .62, .015), 'rubber', '#555555', 0); sign(m, (s * 1.28, Y0 + .30, 6.632), .56, .09, 'tape'); m.box((s * 1.30, -.42, 6.9), (.5, .16, .06), 'metal', '#3c3f41', .01); [m.sw((s * x, -.42, 6.94), (.11, .10, .02), 'red' if x > 1.2 else 'amber') for x in (1.12, 1.28, 1.44)]
    for z in np.arange(-6.8, 6.9, .55 if not LO else 2.7): m.box((0, -.13, z), (3.2, .11, .07), 'metal', '#3f4346', 0)
    for e in (1, -1): m.box((0, -.13, e * 6.97), (3.36, .27, .08), 'paint', side, .012)
    for z in (3.1, 4.4, 5.7): axle(m, z)
    m.box((0, -.60, 4.4), (.9, .12, 3.4), 'metal', '#43474a', .02); [m.lathe([(0, 0), (.14, 0), (.16, .03), (.16, .5), (.14, .53), (0, .53)], 16, 'paint', '#3f4a3c', at=(x, -.66, 1.9), rot=(pi / 2, 0, 0)) for x in (-.24, .24)]
    if dolly: axle(m, -5.35); axle(m, -4.05); m.box((0, -.62, -4.7), (1.2, .14, 2.6), 'metal', '#43474a', .02); m.lathe([(0, 0), (.5, 0), (.5, .07), (0, .07)], 24, 'metal', '#35383a', at=(0, -.55, -4.7))
    else: m.box((0, -.50, -5.2), (1.0, .06, 1.6), 'metal', '#35383a', .01)
    sign(m, (0, -.42, 6.99), .34, .17, 'plate'); return m
deck('deck0', False, side='#ffffff'); deck('deck1', side='#ffffff')  # side rails are painted by whoever puts them down
# what couples two of them: from the tail of one (z -.75) to the nose of the next (z +.75). Air lines, a chain, a pin with a red flag
m = new('hitch'); m.strut((-.42, -.60, .95), (0, -.62, -.42), .11, .14, 'metal', '#4d5254'); m.strut((.42, -.60, .95), (0, -.62, -.42), .11, .14, 'metal', '#4d5254'); m.lathe([(.055, -.05), (.12, -.05), (.12, .05), (.055, .05)], 20, 'metal', '#6d7173', at=(0, -.62, -.50), ang=50); m.box((0, -.62, -.72), (.42, .40, .22), 'metal', '#3c3f41', .03); m.box((0, -.52, -.50), (.20, .05, .32), 'metal', '#3c3f41', .015); m.box((0, -.72, -.50), (.20, .05, .32), 'metal', '#3c3f41', .015)
for x, c in ((-.5, '#c23a2c'), (-.36, '#3a62b0'), (.38, '#222222')): m.tube([(x, -.28, -.72), (x, -.42, -.45), (x * 1.05, -.66, 0), (x, -.44, .45), (x, -.28, .72)], .018, 6, 'rubber', c)
for s in (1, -1):
    P = np.array([(s * .30, -.55, -.7), (s * .34, -.80, -.2), (s * .36, -.82, .25), (s * .40, -.60, .8)]); N = 16 if not LO else 5
    for i in range(N): t = (i + .5) / N * 3; k = min(2, int(t)); q = P[k] + (P[k + 1] - P[k]) * (t - k); m.lathe([(.028, -.007), (.042, -.007), (.042, .007), (.028, .007)], 8, 'metal', '#77706a', at=q, rot=(pi / 2 if i % 2 else 0, 0, pi / 2 if i % 2 else 0))
m = new('pin'); m.lathe([(.0, -.34), (.040, -.32), (.045, .10), (.075, .11), (.075, .15), (.02, .16), (0, .16)], 14, 'chrome', '#b0a090'); m.tube([(.06, .16, 0), (.07, .28, 0), (0, .34, 0), (-.07, .28, 0), (-.06, .16, 0)], .014, 8, 'metal', '#c0392b')
m = new('brake'); m.lathe([(.03, -.12), (.03, .03), (.05, .035), (.05, .055), (0, .06)], 12, 'metal', '#8a8d8f', rot=(0, 0, 0)); m.tube([(.24 * cos(a), .0, .24 * sin(a)) for a in np.linspace(0, 2 * pi, 25 if not LO else 13)], .019, 8, 'paint', '#c0301e'); [m.strut((0, .0, 0), (.24 * cos(a), .0, .24 * sin(a)), .03, .014, 'paint', '#c0301e') for a in np.arange(5) * 2 * pi / 5]; m.cyl((.24, 0, 0), (.24, .11, 0), .016, 8, 'wood', '#b08d5c')
m = new('brakepost'); m.box((0, .45, 0), (.12, .90, .12), 'metal', '#50555a', .015); m.box((0, .02, 0), (.32, .04, .32), 'metal', '#50555a', .008); m.box((0, .88, .02), (.20, .16, .20), 'metal', '#3d4144', .03); sign(m, (0, .56, .063), .42 * .9, .13 * .9, 'brake'); m.cyl((.05, .0, -.03), (.05, -.6, -.03), .014, 6, 'metal')
# ---- steel to walk on across a gap: raised tread, chains at the sides
m = new('gang'); m.box((0, -.005, 0), (1.3, .03, 2.0), 'metal', '#8a8d8c', .006); [m.box((s * .63, .03, 0), (.05, .08, 2.0), 'metal', '#c08a1a', .008) for s in (1, -1)]
if not LO:
    for i in range(6):
        for j in range(17): m.box((-.5 + i * .2 + (.05 if j % 2 else -.05), .012, -.92 + j * .115), (.075, .008, .016), 'metal', '#a5a8a7', 0, rot=(0, .78 if (i + j) % 2 else -.78, 0))
for s in (1, -1):
    for z in (-.86, .86): m.cyl((s * .70, 0, z), (s * .70, .98, z), .022, 8, 'metal', '#c08a1a'); m.lathe([(0, 0), (.035, .02), (0, .05)], 8, 'metal', '#c08a1a', at=(s * .70, .97, z))
    m.hang((s * .70, .94, -.86), (s * .70, .94, .86), .16, .012, 14, mat='metal', tint='#8b8f90'); m.hang((s * .70, .52, -.86), (s * .70, .52, .86), .10, .010, 12, mat='metal', tint='#8b8f90')

# ================================================================ B: a stock trailer with a roof. Slats you can see through, benches, blankets, lanterns. Open at both ends, a rail beside the opening
m = new('stock'); H = 2.62
for s in (1, -1):
    for z in np.linspace(-6.9, 6.9, 11): m.box((s * 1.64, H / 2, z), (.07, H, .09), 'metal', '#5f6a55', .012)
    for k, y in enumerate((.18, .45, .72, .99, 1.42, 1.80, 2.18, 2.45)):
        for a in range(10):
            z = -6.21 + a * 1.38
            if rng.random() < .05: continue
            m.box((s * 1.665, y, z), (.032, .20 if y < 1.1 else .15, 1.33), 'metal' if k % 3 else 'wood', ['#8e9488', '#7d8478', '#9aa093'][rng.integers(3)] if k % 3 else ['#7a6248', '#8a7054', '#6b5742'][rng.integers(3)], .006, rot=(0, 0, r(-.02, .02)))
    m.box((s * 1.64, H, 0), (.10, .10, 13.9), 'metal', '#5f6a55', .012); m.box((s * 1.30, .42, 0), (.46, .05, 12.2), 'wood', '#84694b', .01); [m.box((s * 1.30, .21, z), (.40, .38, .05), 'wood', '#6b543c', .008) for z in np.arange(-5.8, 5.9, 1.45)]
    m.sw((s * 1.70, 2.56, 6.8), (.02, .05, .16), 'red'); m.sw((s * 1.70, 2.56, -6.8), (.02, .05, .16), 'amber')
for z in np.linspace(-6.9, 6.9, 11): m.tube([(-1.62, H, z), (-1.1, H + .17, z), (0, H + .25, z), (1.1, H + .17, z), (1.62, H, z)], .025, 6, 'metal', '#5f6a55')
n = 57 if not LO else 13; zz = np.linspace(-7, 7, n); xs = np.linspace(-1.74, 1.74, 9); Vv = [(x, H + .27 - .25 * (x / 1.64) ** 2 + (.014 if (i % 2) else -.014) * (not LO), z) for i, z in enumerate(zz) for x in xs]; Ff = [[i * 9 + j, (i + 1) * 9 + j, (i + 1) * 9 + j + 1, i * 9 + j + 1] for i in range(n - 1) for j in range(8)]; m.add(Vv, Ff, 'metal', '#8f9694', ang=70); m.add(np.array(Vv) - (0, .012, 0), [f[::-1] for f in Ff], 'metal', '#6c706c', ang=70)
for e in (1, -1):
    for s in (1, -1): m.box((s * 1.19, H / 2, e * 6.93), (.94, H, .04), 'metal', '#77806f', .008); m.box((s * .74, H / 2, e * 6.93), (.07, H, .09), 'metal', '#5f6a55', .012); [m.box((s * 1.19, y, e * 6.965), (.92, .05, .03), 'metal', '#5f6a55', .006) for y in (.5, 1.2, 1.9)]
    m.box((0, H - .18, e * 6.93), (1.5, .36, .05), 'metal', '#77806f', .008)
sign(m, (1.19, 1.62, 6.99), .80, .27, 'forty'); sign(m, (-1.19, 1.62, -6.955), .80, .27, 'forty', (0, pi, 0))
for i, (s, z) in enumerate([(s, z) for s in (1, -1) for z in np.arange(-5.6, 5.8, 1.25)]):  # blankets, bags, what they carried
    if rng.random() < .6: m.box((s * 1.30, .47, z + r(-.2, .2)), (.44, .06, r(.5, .9)), 'fabric', ['#7d4b3a', '#4a5b6b', '#6b6a48', '#8a7a62', '#59465e'][i % 5], .025)
    if rng.random() < .5: m.box((s * 1.34, .13, z + .5), (.32, .26, r(.3, .5)), 'fabric', ['#39434a', '#5a4b38', '#43523f'][i % 3], .06, rot=(0, r(-.3, .3), 0))
for z in (-4.6, 0, 4.6): m.cyl((0, H + .22, z), (0, H - .12, z), .008, 5, 'rubber'); m.lathe([(.07, 0), (.075, .02), (.06, .03), (.055, .15), (.07, .16), (.05, .20), (0, .22)], 12, 'metal', '#5a5046', at=(0, H - .34, z)); m.sw((0, H - .25, z), (.075, .11, .075), 'warm')
m.box((1.62, 1.82, 1.4), (.03, 1.3, 3.9), 'fabric', '#5c6648', .01) if not LO else None; [m.tube([(-1.60, 2.4, z), (-1.60, 1.9, z + .02)], .01, 5, 'rubber', '#b8a888') for z in (-3, -1.7, 2.2)]

# ================================================================ D: a tanker. Walk past it on either side, or over the top
m = new('tank'); R_, cy = .86, 1.08; ends = [(0, -6.55), (.34, -6.52), (.62, -6.42), (.80, -6.26), (R_, -6.0)]; pr = ends + [(R_, z) for z in (-3, 0, 3)] + [(a, -b) for a, b in ends[::-1]]
m.lathe([(a, b) for a, b in pr], 48, 'metal', '#c3c6c3', at=(0, cy, 0), rot=(pi / 2, 0, 0), ang=30)
for z in (-6.0, -3.6, -1.2, 1.2, 3.6, 6.0): m.lathe([(R_, -.045), (R_ + .025, -.04), (R_ + .025, .04), (R_, .045)], 48, 'chrome', '#aeb2b2', at=(0, cy, z), rot=(pi / 2, 0, 0), capb=False, capt=False)
for z in (-4.9, -1.7, 1.7, 4.9): m.extrude([(-.78, 0), (.78, 0), (.74, .62), (.5, .38), (0, .24), (-.5, .38), (-.74, .62)], .12, 'metal', '#55606a', at=(0, 0, z), b=.01)
m.box((0, 2.0, 0), (.92, .05, 11.6), 'metal', '#8a8f90', .008); [m.box((s * .45, 2.05, 0), (.03, .09, 11.6), 'metal', '#c9a227', .006) for s in (1, -1)]
if not LO: [m.box((0, 2.032, z), (.80, .012, .03), 'metal', '#a9adad', 0) for z in np.arange(-5.7, 5.75, .19)]
for z in (-4.2, 0, 4.2): m.lathe([(.27, 0), (.27, .07), (.31, .08), (.31, .12), (.24, .15), (0, .17)], 24, 'metal', '#9fa3a3', at=(0, 2.02, z)); m.strut((-.3, 2.15, z), (.3, 2.15, z), .05, .04, 'metal', '#6a6e70')
for s in (1, -1):
    m.cyl((s * .91, 1.45, -5.6), (s * .91, 1.45, 5.6), .02, 8, 'chrome'); [m.cyl((s * .84, 1.45, z), (s * .91, 1.45, z), .014, 6, 'chrome') for z in np.arange(-5.6, 5.7, 1.4)]; sign(m, (s * (R_ + .012), cy, 2.4), 2.3, .36, 'water', (0, s * pi / 2, 0)); m.box((s * .87, cy, 0), (.012, .10, 11.8), 'paint', '#2f5f86', .002)
for e in (1, -1): m.ladder(0, e * 6.66, .1, 2.1, 0 if e > 0 else pi, '#c9a227'); [m.tube([(s * .24, 2.05, e * 6.6), (s * .24, 2.75, e * 6.45), (s * .24, 2.75, e * 5.9), (s * .24, 2.05, e * 5.75)], .02, 8, 'metal', '#c9a227') for s in (1, -1)]
m.lathe([(.09, 0), (.09, .1), (.12, .1), (.12, .14), (0, .15)], 16, 'chrome', at=(-.5, .5, 6.4), rot=(pi / 2, 0, 0)); m.tube([(-.5, .5, 6.5), (-.62, .3, 6.72), (-1.1, .12, 6.6), (-1.3, .06, 5.8), (-1.32, .06, 4.4)], .045, 8, 'rubber', '#5a2f28')

# ================================================================ E: a school bus lashed down on timbers. floor y .55. Its nose looks forward, origin at the middle of the deck
m = new('school'); HW, FL = 1.14, .56; TOP = 2.62; WB, WT = 1.42, 2.02; wz = [-2.35 + i * .72 for i in range(10)]; Z = [-3.0, -2.45] + sum([[z, z + .62] for z in wz], []) + [4.28 + .36, 4.72]
prof = lambda k: [(HW * k, .34), (HW * k, .95), (HW * k, WB), (HW * k * .985, WT), (HW * k * .95, 2.28), (HW * k * .78, 2.49), (HW * k * .42, 2.60), (0, TOP)]; isw = lambda i: 2 <= i < 2 + 2 * len(wz) and i % 2 == 0
hole = {(1, 6), (-1, 10), (-1, 14)}; loft(m, [(z, prof(.97 if a in (0, len(Z) - 1) else 1)) for a, z in enumerate(Z)], lambda i, j, s: (None if (i < 1 and j < 3 and s > 0) else (None if (s, i) in hole else 'cglass', '#ffffff')[0] and ('cglass', '#ffffff') if j == 2 and isw(i) else (PC, YEL)), caps=(0, (PC, YEL)))
inner = [(z, [(x * .975, y * 1. - (.02 if y > 2.1 else 0)) for x, y in prof(1)]) for z in (-2.5, .5, Z[-1] - .03)]; loft(m, inner, lambda i, j, s: None if j in (2,) else ('paint', '#b9bdb0'), caps=(0, 0), flip=True)
for s in (1, -1):
    [m.box((s * (HW + .012), y, .85), (.03, .055, 7.5), 'rubber', '#666666', .012) for y in ((.62, .98, 1.32) if s < 0 else (.62, .98, 1.32))]; sign(m, (s * (HW + .010), 2.17, .9), 2.5, .24, 'district', (0, s * pi / 2, 0)); sign(m, (s * (HW + .030), 1.15, 3.6), .42, .25, 'n31', (0, s * pi / 2, 0))
    m.b2((s * .25, FL, -2.2), (s * 1.10, FL + .02, 4.6), 'rubber', '#5a5d60', 0)
    for z in np.arange(-1.55, 4.3, .92):
        if s > 0 and z < -1.2: continue
        m.box((s * .72, FL + .43, z), (.74, .12, .40), 'fabric', '#3f5a4c', .04); m.box((s * .72, FL + .80, z + .20), (.74, .66, .09), 'fabric', '#3f5a4c', .04, (.10, 0, 0)); [m.b2((s * .72 + q - .015, FL, z - .1), (s * .72 + q + .015, FL + .38, z - .07), 'metal', '#77797a', 0) for q in (-.3, .3)]
    [m.box((s * (HW + .03), 1.72, z), (.03, .74, .66), 'wood', '#a08c68', .006, rot=(r(-.03, .03), 0, 0)) for z in ((wz[3] + .31,) if s > 0 else (wz[4] + .31, wz[6] + .31))]  # boards over the broken ones
    for z in (-.7, 1.6, 3.8): m.strut((s * 1.55 + (.45 if s > 0 else -.0) * .3, .02, z), (s * (HW + .012), .92, z), .07, .008, 'fabric', '#d0901c'); LO or [m.strut((s * x0, y0, z), (s * x1, y1, z), .07, .008, 'fabric', '#d0901c', up=(s, .4, 0)) for (x0, y0), (x1, y1) in zip([(HW + .03, .92), (HW + .03, 1.40), (HW + .012, 2.03), (HW * .96, 2.30), (HW * .79, 2.51), (HW * .43, 2.62)], [(HW + .03, 1.40), (HW + .012, 2.03), (HW * .96, 2.30), (HW * .79, 2.51), (HW * .43, 2.62), (0, 2.64)])]
m.box((0, FL - .02, .9), (2.2, .05, 7.3), 'metal', '#4a4d4f', 0); [m.box((0, y, z), (2.5, .22, .26), 'wood', '#6f5a40', .02) for z in (-2.0, .4, 2.9, 4.3) for y in (.11, .33)]
hd = [(-4.18, .60, 1.22, .42), (-4.0, .68, 1.32, .40), (-3.4, .78, 1.40, .40), (-3.02, .88, 1.46, .40)]; loft(m, [(z, [(w, b), (w, t - .2), (w - .06, t - .07), (w - .2, t - .01), (w * .4, t + .01), (0, t + .02)]) for z, w, t, b in hd], lambda i, j, s: (PC, YEL), caps=(('metal', '#222426'), 0))
[m.box((x, .84, -4.20), (.024, .52, .03), 'rubber', '#444444', 0) for x in np.linspace(-.44, .44, 9)]; m.box((0, .88, -3.03), (2.26, 1.08, .05), PC, YEL, .02); [m.box((s * .95, 1.42, -3.0), (.16, .30, .10), PC, YEL, .02) for s in (1, -1)]; [m.strut((s * 1.05, 1.40, -3.02), (s * 1.02, 2.20, -3.0), .09, .07, PC, YEL) for s in (1, -1)]
[fender(m, s, .66, 1.16, [(-3.55 + .62 * cos(t), .22 + .74 * sin(t) ** .8) for t in np.linspace(pi - .2, .2, 13 if not LO else 7)], PC, YEL) for s in (1, -1)]; [m.box((0, y, -3.6), (1.9, .20, .28), 'wood', '#6f5a40', .02) for y in (.10, .31)]
m.box((0, .42, -4.25), (2.1, .20, .10), 'rubber', '#777777', .03); [m.sw((s * .56, .86, -4.21), (.18, .16, .02), 'dim') for s in (1, -1)]
m.box((0, 2.30, -3.03), (1.98, .30, .10), PC, YEL, .03); sign(m, (0, 2.31, -3.085), 1.7, .26, 'school', (0, pi, 0)); [m.lathe([(0, 0), (.09, 0), (.10, .03), (0, .05)], 14, 'dglass', '#6a2018' if q < .8 else '#7a5010', at=(s * q, 2.47, -3.06), rot=(-pi / 2, 0, 0)) for s in (1, -1) for q in (.70, .92)]
m.add([(-1.02, 1.42, -3.01), (1.02, 1.42, -3.01), (1.0, 2.14, -2.99), (-1.0, 2.14, -2.99)], [[1, 0, 3, 2]], 'cglass', np.array([.0, 1, 1]), uv=[[(0, 0), (1, 0), (1, 1), (0, 1)]], ao=1.); m.box((0, 1.78, -3.02), (.05, .74, .05), 'rubber', '#555555', 0); m.box((0, 1.38, -3.0), (2.2, .10, .08), PC, YEL, .01); m.box((-.45, 1.25, -2.70), (.40, .04, .04), 'rubber'); m.tube([(-.55 + .2 * cos(a), 1.32 + .19 * sin(a) * .5, -2.5 + .19 * sin(a) * .8) for a in np.linspace(0, 2 * pi, 17)], .014, 6, 'rubber')
m.b2((-.7, 2.63, -.4), (.7, 2.70, .9), PC, '#e8e4d4', .02); m.quad((0, 1.05, 4.752), .1, .1, 'rubber', (0, 0, 1, 1)); [m.sw((s * .92, 1.25, 4.735), (.13, .13, .02), 'red') for s in (1, -1)]; m.box((0, 1.4, 4.735), (.80, 1.5, .03), PC, YEL, .02); m.box((0, 1.75, 4.755), (.6, .42, .012), 'dglass', b=0); sign(m, (0, 2.33, 4.745), 1.7, .26, 'school')
for z in (-1.6, 1.0, 3.2): m.sw((0, 2.50, z), (.16, .03, .30), 'warm')

# ================================================================ C: two pickups under straps, and the thing in the clamp
def pickup(n, col, load):
    m = new(n); b = lambda w, t, s0=.42: [(w - .04, s0), (w, .60), (w, t - .22), (w - .03, t - .06), (w - .12, t), (w * .4, t + .015), (0, t + .02)]; ax = (-1.62, 1.66); Rw = .40
    def sill(z):
        for a in ax:
            d = abs(z - a)
            if d < .50: return .42 + (.52 ** 2 - d ** 2) ** .5 * .92
        return .42
    Zs = sorted(set([-2.62, -2.55, -2.3, -1.12, -1.10, -.7, -.5] + [a + d for a in ax for d in ((-.505, -.5, -.42, -.25, 0, .25, .42, .5, .505) if not LO else (-.505, -.5, 0, .5, .505))] + [.62, .66, 2.5, 2.58])); tp = lambda z: 1.05 if z < -2.6 else 1.12 if z < -2.5 else 1.16 if z < -1.0 else 1.19
    def sec(z): s0 = sill(z); w = .97 - (.05 if z < -2.6 else .02 if z < -2.5 else 0); q = b(w, tp(z)); q[0] = (w - .04 if s0 < .5 else w, s0); q[1] = (w, max(.60, s0 + .01)); q[2] = (q[2][0], max(q[2][1], s0 + .02)); return z, q
    loft(m, [sec(z) for z in Zs], lambda i, j, s: None if j >= 4 and Zs[i] >= .66 else (PC, col), caps=(('rubber', '#555555'), (PC, col)))
    m.b2((-.80, .72, .70), (.80, .76, 2.54), 'metal', '#3d4042', 0); [m.b2((s * .80, .74, .70), (s * .845, 1.17, 2.54), PC, col, 0) for s in (1, -1)]; m.b2((-.82, .74, .64), (.82, 1.18, .70), PC, col, 0); m.b2((-.80, .74, 2.50), (.80, 1.14, 2.55), PC, col, .01)
    gl = lambda w, y, k=0: [(w, 1.16), (w - .02, 1.22), (w - .13, 1.62), (w - .20, 1.70), (w * .5, 1.74), (0, 1.75)]; loft(m, [(-1.02, [(.86, 1.16), (.85, 1.17), (.82, 1.175), (.8, 1.18), (.4, 1.18), (0, 1.18)]), (-.42, gl(.90, 0)), (-.30, gl(.91, 0)), (.42, gl(.91, 0)), (.60, [(.90, 1.16), (.88, 1.2), (.80, 1.50), (.7, 1.62), (.4, 1.66), (0, 1.67)]), (.64, [(.89, 1.16), (.87, 1.18), (.8, 1.2), (.7, 1.21), (.4, 1.21), (0, 1.21)])], lambda i, j, s: ('dglass', '#ffffff') if (j == 1 and i in (1, 2)) or (i in (0,) and j >= 2) or (i == 4 and j >= 2) else (PC, col), caps=(0, 0), ang=30)
    for s in (1, -1):
        for a in ax: wheel(m, s * .83, a, 0, Rw, .25, rim='#8c9092'); LO or m.tube([(s * .975, .40 + .50 * sin(t) * .95, a + .51 * cos(t)) for t in np.linspace(.02, pi - .02, 18)], .018, 6, 'rubber', '#666666')
        for z in (-.98, .56): m.strut((s * .972, .5, z), (s * .972, 1.13, z), .006, .012, 'rubber', '#444444')
        m.box((s * .985, .98, .36), (.02, .03, .16), 'chrome', b=.006); m.box((s * 1.03, 1.26, -.62), (.16, .15, .08), 'rubber', '#666666', .03); m.sw((s * .72, .90, -2.63), (.34, .15, .02), 'dim'); m.sw((s * .90, .92, 2.585), (.09, .26, .015), 'red' if False else 'dim'); m.box((s * .985, .66, 0), (.02, .05, 4.4), 'rubber', '#555555', .006)
        for z in (-1.95, 1.95): m.strut((s * .95, .62, z), (s * 1.32, .0, z + (.35 if z > 0 else -.35)), .05, .006, 'fabric', '#d0901c')
    m.box((0, .52, -2.66), (1.86, .18, .12), 'chrome', b=.03); m.box((0, .92, -2.625), (1.02, .24, .03), 'rubber', '#555555', .01); [m.box((0, y, -2.645), (1.0, .018, .012), 'chrome', b=0) for y in (.86, .92, .98)]; m.box((0, .52, 2.62), (1.86, .16, .10), 'chrome', b=.03); sign(m, (0, .92, 2.59), .30, .15, 'plate')
    if load == 0: [m.box((x, .93, z), (.18, .36, .34), 'paint', c, .03) for x, z, c in ((-.55, 1.0, '#5a2f22'), (-.30, 1.0, '#4c5238'), (-.05, 1.02, '#4c5238'), (.55, 1.1, '#5a2f22'))]; m.box((.1, .90, 1.95), (1.2, .30, .6), 'wood', '#8b7453', .01); m.box((-.2, 1.12, 1.95), (.6, .14, .5), 'fabric', '#6b6a48', .04)
    else: [m.lathe([(.27, 0), (.28, .02), (.28, .28), (.29, .30), (.28, .32), (.28, .60), (.27, .62), (0, .62)], 18, 'paint', c, at=(x, .76, z)) for x, z, c in ((-.42, 1.1, '#38505e'), (.2, 1.2, '#7a3a24'), (-.2, 1.85, '#38505e'))]
    return m
pickup('pick0', '#6f8f8a', 0); pickup('pick1', '#c9b48c', 1)
m = new('clamp'); m.box((0, .06, 0), (1.5, .12, 1.3), 'metal', '#4b4f52', .015)
for s in (1, -1): m.box((s * .62, 1.05, .34), (.12, 2.0, .14), 'metal', '#5b5f62', .012); m.strut((s * .62, .1, -.5), (s * .62, 1.7, .30), .08, .08, 'metal', '#5b5f62'); m.box((s * .50, 1.42, .16), (.20, .16, .30), 'metal', '#8a4a2a', .02); m.lathe([(.075, -.07), (.10, -.07), (.10, .07), (.075, .07)], 14, 'metal', '#8f9396', at=(s * .36, 1.42, .02), rot=(pi / 2, 0, 0)); m.box((s * .30, .20, .0), (.16, .16, .34), 'metal', '#8a4a2a', .02); [m.hang((s * .60, y, .30), (s * .16, y - .12, -.14), .06, .016, 8, mat='metal', tint='#77706a') for y in (1.0, .7)]
m.box((0, 1.98, .34), (1.36, .12, .14), 'metal', '#5b5f62', .012); m.box((0, 1.1, .42), (1.1, 1.4, .03), 'metal', '#6b6257', .006); sign(m, (0, 2.22, .36), .92, .42, 'hot'); sign(m, (0, 2.22, .355), .92, .42, 'hot', (0, pi, 0)); m.box((0, 2.22, .357), (1.0, .46, .004), 'wood', '#5b4a38', 0); m.box((.95, .5, .2), (.36, .55, .5), 'paint', '#3f4a3c', .03); m.sw((.95, .70, -.055), (.10, .05, .012), 'green'); m.tube([(.95, .5, .2), (.6, .2, .1), (.2, .3, .1), (.05, .9, .22)], .02, 6, 'rubber')

# ================================================================ loads
m = new('crate0'); [m.box((x, .06, 0), (.10, .12, 1.2), 'wood', '#6b543c', .008) for x in (-.5, 0, .5)]; m.box((0, .66, 0), (1.16, 1.06, 1.16), 'wood', '#a2875c', .01)
for s in (1, -1): [m.box(((s * .595) if a else q, .66, q if a else s * .595), (.03, 1.10, .11) if a else (.11, 1.10, .03), 'wood', '#8b7453', .006) for a in (0, 1) for q in (-.52, .52)]; [m.box((s * .60, y, 0), (.02, .11, .95), 'wood', '#8b7453', .005) for y in (.20, 1.13)]; [m.box((0, y, s * .60), (.95, .11, .02), 'wood', '#8b7453', .005) for y in (.20, 1.13)]
m = new('crate1'); m.box((0, .52, 0), (2.0, .92, 1.1), 'paint', OLIVE, .03); [m.box((x, .52, 0), (.09, .98, 1.16), 'metal', '#3f4433', .012) for x in (-.8, 0, .8)]; [m.box((x, .03, 0), (.14, .08, 1.1), 'wood', '#6b543c', .006) for x in (-.7, .7)]; [m.tube([(s * 1.0, .70, -.14), (s * 1.06, .66, -.12), (s * 1.06, .66, .12), (s * 1.0, .70, .14)], .014, 6, 'metal') for s in (1, -1)]; m.box((0, 1.0, 0), (1.96, .06, 1.08), 'paint', '#565c42', .02); [m.box((x, .92, .56), (.10, .14, .03), 'metal', '#8b8f90', .008) for x in (-.55, .55)]
def tarp(n, w, h_, d, tint, seed):  # a sheet over a square load: sags between the ropes, bunches at the corners
    m = new(n); rg = np.random.default_rng(seed); nx, nz = (34, 40) if not LO else (10, 12); V, F = [], []; ph = rg.random(8) * 6
    for i in range(nx + 1):
        for j in range(nz + 1):
            a, b = i / nx * 2 - 1, j / nz * 2 - 1; k = 1 + h_ / (w / 2); kk = 1 + h_ / (d / 2); u, v = a * k, b * kk; ox, oz = max(0, abs(u) - 1), max(0, abs(v) - 1); y = h_ - ox * w / 2 - oz * d / 2; X = np.clip(u, -1, 1) * w / 2; Zz = np.clip(v, -1, 1) * d / 2; f = min(1, (ox * w + oz * d) / h_)
            fold = .045 * f * (sin(v * 9 + ph[0]) * (ox > 0) + sin(u * 10 + ph[1]) * (oz > 0)) + (.10 * f if ox > 0 and oz > 0 else 0); X += np.sign(u) * (ox > 0) * (.03 + fold); Zz += np.sign(v) * (oz > 0) * (.03 + fold); y += (.030 * sin(u * 4 + ph[2]) * sin(v * 5 + ph[3]) - .03 * (abs(sin(v * 3.1)) > .97)) * (1 - f); V.append((X, max(.05, y), Zz))
    for i in range(nx):
        for j in range(nz): q = i * (nz + 1) + j; F.append([q, q + 1, q + nz + 2, q + nz + 1])
    m.add(V, F, 'fabric', tint, ang=80)
    for z in np.linspace(-d * .36, d * .36, 4): m.tube([(-w / 2 - .16, .02, z), (-w / 2 - .06, h_ * .6, z), (-w / 2 + .03, h_ + .03, z), (0, h_ + .035, z), (w / 2 - .03, h_ + .03, z), (w / 2 + .06, h_ * .6, z), (w / 2 + .16, .02, z)], .013, 5, 'rubber', '#c8b68c')
    return m
tarp('tarp0', 2.1, 1.25, 3.0, '#5b6350', 3); tarp('tarp1', 1.5, 1.05, 2.2, '#44586a', 8)
m = new('sacks')
for y in range(4):
    for i in range(5 - (y % 2)): m.box((-.98 + (i + .5 * (y % 2)) * .49 + r(-.02, .02), .11 + y * .20, r(-.03, .03)), (.50, .22, .34), 'fabric', ['#8e8160', '#9a8c6a', '#80745a'][rng.integers(3)], .09, rot=(0, r(-.08, .08), r(-.03, .03)), seg=2 if not LO else 1)
m = new('spare'); [m.lathe([(.26, -.13), (.47, -.13), (.50, -.10), (.50, .10), (.47, .13), (.26, .13)], 30, 'rubber', at=(0, .14 + k * .27, 0)) for k in range(3)]
m = new('winch'); m.box((0, .10, 0), (1.3, .20, .8), 'metal', '#4b4f52', .015); m.lathe([(.30, -.40), (.30, -.36), (.16, -.35), (.16, .35), (.30, .36), (.30, .40)], 24, 'metal', '#7a6a4a', at=(0, .42, 0), rot=(0, 0, pi / 2)); m.lathe([(.17, -.34), (.23, -.32), (.23, .32), (.17, .34)], 24, 'metal', '#5f6163', at=(0, .42, 0), rot=(0, 0, pi / 2), capb=False, capt=False); m.box((.52, .42, 0), (.22, .52, .6), 'paint', YEL, .03); [m.box((s * .43, .3, 0), (.05, .4, .6), 'metal', '#4b4f52', .01) for s in (1, -1)]

# ================================================================ the other side's lorry: low, white, nothing in it but the load. Drives -z. y 0 is its own deck, the road is y -1.35
m = new('carrier'); m.extrude([(-1.16, -.62), (1.16, -.62), (1.24, -.44), (1.24, -.08), (1.16, 0), (-1.16, 0), (-1.24, -.08), (-1.24, -.44)], 8.6, 'paint', DK, b=.03)
for z in (-3.1, -1.9, 2.0, 3.2): [wheel(m, s * 1.10, z, R=.50, w=.34, rim='#8d9092') for s in (1, -1)]
Q = dict(rot=(0, -pi / 2, 0)); pc = [(-4.95, -.52), (-4.72, -.72), (-2.72, -.72), (-2.55, -.5), (-2.55, .62), (-2.86, 1.02), (-3.55, 1.10), (-4.25, .72), (-4.88, .10), (-5.02, -.22)]; m.extrude(pc, 2.40, 'paint', W, b=.07, **Q)
for s in (1, -1):  # flank: a recessed panel, a wheel arch, a stripe, a vent
    m.box((s * 1.205, .30, -3.42), (.02, .72, 1.05), 'paint', G1, .008); m.box((s * 1.212, -.30, -3.6), (.02, .10, 2.0), 'paint', OR, .004); [m.box((s * 1.218, .16 + k * .10, -3.42), (.02, .035, .80), 'paint', DK, .006, rot=(0, 0, s * .5)) for k in range(4 if not LO else 2)]; m.tube([(s * 1.21, -.85 + .58 * sin(t), -3.1 + .60 * cos(t)) for t in np.linspace(.25, pi - .25, 12)], .035, 6, 'rubber', '#777777')
    m.box((s * .80, .94, -3.05), (.36, .20, .60), 'paint', G1, .04); m.sw((s * .80, -.30, -5.015), (.42, .085, .03), 'white', rot=(.10, 0, 0)); m.box((s * .80, -.30, -4.99), (.50, .14, .05), 'paint', DK, .02, rot=(.10, 0, 0))
m.box((0, .33, -4.655), (2.10, .30, .06), 'dglass', '#444444', .02, rot=(-.80, 0, 0)); m.sw((0, .345, -4.70), (1.7, .03, .02), 'red', rot=(-.80, 0, 0)); m.box((0, -.60, -4.90), (2.2, .16, .14), 'paint', DK, .03); m.lathe([(0, 0), (.20, 0), (.19, .10), (.10, .17), (0, .18)], 20, 'paint', DK, at=(0, 1.08, -3.2)); m.sw((0, 1.20, -3.36), (.16, .03, .06), 'red')
[m.box((x, .22 + .0, -2.50), (.05, 1.3, .06), 'paint', G2, .01) for x in (-.9, 0, .9)]; m.box((0, .02, 1.0), (2.36, .05, 6.7), 'paint', '#55595b', .01)
for s in (1, -1):  # what they hold on to
    [m.box((s * 1.14, .62, z), (.10, 1.24, .10), 'paint', W, .02) for z in (-1.9, 0.1, 2.1, 4.1)]; m.box((s * 1.14, 1.24, 1.1), (.12, .09, 6.2), 'paint', G1, .02); m.box((s * 1.19, .30, 1.1), (.05, .52, 6.0), 'paint', W, .015); [m.box((s * 1.22, .30, z), (.02, .40, .05), 'paint', OR, .004) for z in np.arange(-1.4, 4, .9)]; m.sw((s * 1.21, -.22, 4.25), (.05, .10, .06), 'red'); m.sw((s * 1.255, -.26, .4), (.012, .035, 5.6), 'red')
m.box((0, -.30, 4.32), (2.3, .40, .05), 'paint', G2, .01); [m.sw((s * .9, -.28, 4.36), (.34, .08, .02), 'red') for s in (1, -1)]
m = new('cell'); m.lathe([(.0, -.62), (.24, -.60), (.30, -.52), (.30, -.42), (.25, -.40)], 24, 'metal', '#c07a45', rot=(pi / 2, 0, 0)); m.lathe([(.25, .40), (.30, .42), (.30, .52), (.24, .60), (0, .62)], 24, 'metal', '#c07a45', rot=(pi / 2, 0, 0)); [m.lathe([(.25, z), (.285, z + .015), (.285, z + .055), (.25, z + .07)], 24, 'metal', '#6d7173', rot=(pi / 2, 0, 0), capb=False, capt=False) for z in (-.22, -.02, .18)]; [m.cyl((.27 * cos(a), .27 * sin(a), -.45), (.27 * cos(a), .27 * sin(a), .45), .022, 6, 'metal', '#8d9092') for a in np.arange(4) * pi / 2 + .5]
m = new('cellglow'); m.lathe([(.235, -.42), (.235, .42)], 20, 'lamp', rot=(pi / 2, 0, 0), capb=False, capt=False, uv=None) if False else [m.sw((0, 0, 0), (.44, .44, .84), 'fire', rot=(0, 0, a)) for a in (0, pi / 4)]

# ================================================================ beside the road. y 0 is the road
def ibeam(m, x, z, y0, y1, w=.15, d=.22, t='#7f8583'): y = (y0 + y1) / 2; H_ = y1 - y0; [m.box((x, y, z + s * d / 2), (w, H_, .014), 'metal', t, 0) for s in (1, -1)]; m.box((x, y, z), (.012, H_, d), 'metal', t, 0)
m = new('wrail')  # guard rail, one length of 4 m along z, face towards -x
pr = [(-.04, .52), (.03, .55), (.045, .59), (-.035, .64), (-.035, .69), (.045, .735), (.03, .78), (-.04, .81)]; V = [(-x if False else x, y, z) for z in (-2.02, 0, 2.02) for x, y in pr]; F = [[i * 8 + j, i * 8 + j + 1, i * 8 + j + 9, i * 8 + j + 8] for i in range(2) for j in range(7)]; m.add(V, F, 'metal', '#a3a8a6', ang=50); m.add(np.array(V) + (.006, 0, 0), [f[::-1] for f in F], 'metal', '#8f9492', ang=50)
for z in (-1, 1): m.box((.22, .38, z), (.15, .92, .15), 'wood', '#6d6455', .01); m.box((.11, .66, z), (.13, .34, .13), 'wood', '#6d6455', .01); LO or m.lathe([(.022, 0), (.018, .012), (0, .016)], 8, 'chrome', at=(-.036, .665, z), rot=(0, 0, pi / 2))
m = new('pole'); m.lathe([(.17, -.3), (.165, 0), (.12, 9.4), (.10, 9.45), (0, 9.5)], 14, 'wood', '#5f5343')
for y, w in ((9.0, 2.5), (8.1, 2.1)):
    m.box((0, y, -.15), (w, .12, .10), 'wood', '#6a5d4b', .01); [m.strut((s * .6, y - .02, -.17), (0, y - .62, -.13), .04, .012, 'metal') for s in (1, -1)]
    for x in np.linspace(-w / 2 + .12, w / 2 - .12, 4): m.lathe([(.02, 0), (.02, .05), (.05, .06), (.035, .09), (.055, .10), (.03, .14), (0, .16)], 10, 'dglass', '#8ab0a0', at=(x, y + .05, -.15))
m.lathe([(0, 0), (.24, 0), (.26, .03), (.26, .72), (.24, .76), (0, .80)], 20, 'metal', '#8f9593', at=(.42, 6.7, 0)); m.box((.2, 7.1, 0), (.3, .08, .12), 'metal', '#777777', .01); [m.tube([(.42 + d, 7.5, 0), (.42 + d, 7.8, -.05), (d * 4, 8.1, -.15)], .012, 5, 'rubber') for d in (-.1, .1)]
def board(n, f, w, h_, y0, x0=0, posts=(-.32, .32), back='#8f9492', tab=None):
    m = new(n); sign(m, (x0, y0 + h_ / 2, .0), w, h_, f); m.box((x0, y0 + h_ / 2, -.02), (w * .985, h_ * .97, .03), 'metal', back, .004)
    for p in posts: ibeam(m, x0 + p * w, -.16, -.3, y0 + h_ * .96, *((.15, .22) if w > 2 else (.06, .08)))
    [m.box((x0, y0 + h_ * q, -.045), (w * .96, .07, .03), 'metal', '#777c7a', .004) for q in (.2, .5, .8)] if w > 2 else None
    if tab: tw = h_ * .29 * 2.7; sign(m, (x0 + w / 2 - tw / 2 - .05, y0 + h_ + .29 * h_ / 2, 0), tw, .29 * h_, tab); m.box((x0 + w / 2 - tw / 2 - .05, y0 + h_ + .29 * h_ / 2, -.02), (tw * .98, .27 * h_, .03), 'metal', back, .004)
    return m
board('sDist', 'dist', 5.6, 2.43, 2.3); board('sExit', 'exit', 4.8, 2.48, 2.4, tab='tab'); board('sChains', 'chains', 1.45, 1.80, 1.9, posts=(0,)); board('sSpeed', 'speed', .92, 1.17, 1.9, posts=(0,)); board('sCurve', 'curve', 1.25, 1.25, 1.8, posts=(0,)); [board(f'mile{i}', f'm{i}', .32, .88, 1.0, posts=(0,)) for i in (1, 2, 3)]
m = board('sDiner', 'diner', 7.6, 3.55, 4.2, posts=(-.34, 0, .34)); [m.cyl((x, -.3, -.3), (x, 7.6, -.3), .11, 12, 'wood', '#5f5343') for x in (-2.6, 0, 2.6)]; m.box((0, 4.08, .32), (7.4, .05, .55), 'wood', '#6a5d4b', .006)
# ---- a bridge over the road: 13 m along z, underside 5.45. Bank seats left and right, a pier on the far side
m = new('over'); SP = 26
for z in (-4.6, -1.55, 1.55, 4.6):
    m.box((0, 6.08, z), (2 * SP, 1.0, .38), 'concrete', CO, .02); m.box((0, 5.60, z), (2 * SP, .20, .66), 'concrete', CO, .02)
m.box((0, 6.72, 0), (2 * SP, .26, 12.2), 'concrete', CO, .02)
for e in (1, -1):
    m.box((0, 7.30, e * 5.95), (2 * SP, .92, .24), 'concrete', '#aaa598', .03); m.box((0, 6.56, e * 6.08), (2 * SP, .10, .10), 'concrete', '#8f8a7e', .01)
    for x in np.arange(-SP + 1, SP, 2.6 if not LO else 8): m.cyl((x, 7.7, e * 5.95), (x, 9.6, e * 5.95 + (-e) * 0), .03, 6, 'metal', '#8b908e'); 
    [m.cyl((-SP, y, e * 5.95), (SP, y, e * 5.95), .022, 5, 'metal', '#8b908e') for y in (8.3, 8.9, 9.55)]
    m.box((e * (SP - 4), 5.2, 0), (4, .7, 12), 'concrete', CO, .03); q = [(9.8, -.4), (SP + 6, -.4), (SP + 6, 6.5), (SP - 1.8, 6.5), (SP - 1.8, 4.9), (SP - 3.4, 4.9)]; m.extrude([(e * x, y) for x, y in (q if e > 0 else q[::-1])], 14.5, 'concrete', '#a09b8e')
m.box((-9.6, 5.05, 0), (1.2, .9, 11), 'concrete', CO, .04); [m.lathe([(.55, -.3), (.55, 4.7)], 24, 'concrete', CO, at=(-9.6, 0, z), capb=False, capt=False) for z in (-3.8, 0, 3.8)]
sign(m, (3.0, 6.55, 6.20), 4.6, 2.0, 'dist'); m.box((3.0, 6.55, 6.17), (4.55, 1.95, .04), 'metal', '#8f9492', .004)
# ---- the yard you leave by
def container(n, col, col2):
    m = new(n); c = 12.2; [m.box((s * 1.2, y, 0), (.14, .16, c), 'metal', col2, .012) for s in (1, -1) for y in (.08, 2.5)]; [m.box((s * 1.18, 1.3, e * (c / 2 - .07)), (.16, 2.6, .16), 'metal', col2, .012) for s in (1, -1) for e in (1, -1)]; m.box((0, 2.52, 0), (2.36, .06, c - .1), 'metal', col, 0)
    n_ = 44 if not LO else 0; zz = np.linspace(-c / 2 + .14, c / 2 - .14, 4 * n_ + 1) if n_ else np.array([-c / 2 + .1, c / 2 - .1])
    for s in (1, -1): V = [(s * (1.215 - (.036 if (i % 4) in (2, 3) else 0)), y, z) for i, z in enumerate(zz) for y in (.14, 2.44)]; F = [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(len(zz) - 1)]; m.add(V, F if s > 0 else [f[::-1] for f in F], 'metal', col, ang=25)
    m.box((0, 1.3, -c / 2 + .06), (2.2, 2.3, .05), 'metal', col, 0)
    for s in (1, -1): m.box((s * .56, 1.3, c / 2 - .06), (1.08, 2.32, .06), 'metal', col, .01); [m.cyl((s * x, .12, c / 2 + .01), (s * x, 2.48, c / 2 + .01), .02, 8, 'metal', '#9a9d9c') for x in (.28, .82)]; [m.box((s * .55, y, c / 2 - .02), (1.0, .10, .02), 'metal', col, .004) for y in (.7, 1.3, 1.9)]
container('box0', '#7b3b2c', '#6a3226'); container('box1', '#3f5f70', '#36525f'); container('box2', '#a08a4a', '#8a7740')
m = new('tower'); m.truss((0, 0, 0), (0, 13, 0), .8, .8, 9, 'metal', '#8b9092', .06, .035); m.box((0, 13.1, 0), (3.0, .12, .5), 'metal', '#6d7173', .01); [(m.box((x, 13.4, -.22), (.52, .42, .22), 'metal', '#4b4f52', .03), m.sw((x, 13.38, -.34), (.44, .34, .02), 'white', rot=(.35, 0, 0))) for x in (-1.2, -.4, .4, 1.2)]
m = new('gate'); [(m.box((s * 6.2, 3.3, 0), (.5, 6.6, .5), 'metal', '#5b6264', .02), m.box((s * 6.2, .4, 0), (1.0, .8, 1.0), 'concrete', CO, .04)) for s in (1, -1)]; m.truss((-6.2, 6.8, 0), (6.2, 6.8, 0), .9, .8, 9, 'metal', '#5b6264', .09, .05); [m.sw((x, 6.32, -.3), (.7, .05, .12), 'warm') for x in (-3.5, 0, 3.5)]; sign(m, (0, 7.75, .1), 4.6, 1.33, 'okoro'); m.box((0, 7.75, .07), (5.0, 1.5, .05), 'metal', '#28323a', .006)
m = new('jersey'); m.extrude([(-.30, 0), (.30, 0), (.30, .08), (.12, .33), (.08, .82), (-.08, .82), (-.12, .33), (-.30, .08)], 3.9, 'concrete', CO, b=.02)

ONLY = os.environ.get('ONLY'); L = [q for q in L if not ONLY or q.name in ONLY.split(',')]
ON = {'tractor', 'hitch', 'carrier'}  # measured from the deck, but stand on the road
for q in L: q.bake(rays=40 if not LO else 24, dist=1.6, ground=Y0 if q.name in ON or q.name.startswith('deck') else None if q.name in ('pin', 'brake', 'cell', 'cellglow') else 0.)
write_glb(os.path.join(MODELS, 'rd_props.glb.bin' if not ONLY else 'rd_try.glb.bin'), L)
