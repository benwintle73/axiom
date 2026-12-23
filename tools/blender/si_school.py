# School hall with cots, the lift that is the way to the roof (one model for both ends of the ride), and the road tunnel with a camp at its dry end. World coordinates; the lift is centred on 0.
from si_lib import *
S = []
# ================================================================ hall
M = Mesh('school'); H = 3.6; X0, X1, Z0, Z1 = -13.8, 13.8, -59.8, -44.2; W = [(w['a'], w['b'], w['y0'], w['y1']) for w in WIN['school']]
room(M, X0, X1, Z0, Z1, H, dict(s=W + [(-2, 2, 0, 2.8)], n=[(-1.9, 1.9, 0, 3.)]), tint='#dcd6c2', floor=None, ceil='#d6d4ca', skirt='#5a4a3a', half={s: .2 for s in 'nswe'}, dado=(1.25, '#6f9486'))
gfloor(M, X0 - .2, X1 + .2, Z0 - .4, Z1 + .2, .01, 'floor', '#ffffff', 'x', .9)
for a, b, c, d in W: window(M, 's', Z1, a, b, c, d, .2, 3)
casing(M, 's', Z1, -2, 2, 0, 2.8, .1, .02, '#4d6e62', half=.2); casing(M, 'n', Z0, -1.9, 1.9, 0, 3., .1, .02, '#4d6e62', half=.2)
# game court under the camp: worn lines
def line(x0, z0, x1, z1, c, w=.05): dx, dz = x1 - x0, z1 - z0; L_l = np.hypot(dx, dz); dec(M, ((x0 + x1) / 2, .010, (z0 + z1) / 2), L_l, w, c, 'u', -np.arctan2(dz, dx), .004, '#cfcabc')
def ring(x, z, r, a0, a1, c, n=22): 
    n = n if not LO else 12; A = np.linspace(a0, a1, n + 1); [line(x + r * np.cos(p), z + r * np.sin(p), x + r * np.cos(q), z + r * np.sin(q), c) for p, q in zip(A[:-1], A[1:])]
for z in (-58.9, -45.1): line(-12.6, z, 12.6, z, 'c_w')
for x in (-12.6, 0, 12.6): line(x, -58.9, x, -45.1, 'c_w')
ring(0, -52, 1.8, 0, 6.2832, 'c_w'); [ring(s * 12.6, -52, 5.2, P2 if s > 0 else -P2, P2 * (3 if s > 0 else 1), 'c_y') for s in (-1, 1)]; [line(s * 6.4, -58.9, s * 6.4, -45.1, 'c_r', .04) for s in (-1, 1)]
for x, z, w, d, k, r in ((0, -46, 3.4, 3., 'damp', 0), (-1, -48.6, 2.6, 3., 'damp', 1.2), (3, -51, 2.4, 2.4, 'damp', 2.), (-7, -46, 2.2, 1.8, 'damp', .4), (9.4, -50, 2, 2.2, 'damp', 3)): dec(M, (x, .012, z), w, d, k, 'u', r)
# ceiling: beams, acoustic boards, dead tubes
for z in (-47., -50., -53., -56., -58.6): M.b2((X0, H - .34, z - .11), (X1, H, z + .11), 'coat', '#c2bfb2', .01); 
for x in (-9.2, -3.2, 3.2, 9.2):
    for z in (-48.5, -51.5, -54.5): M.b2((x - .9, H - .09, z - .1), (x + .9, H - .02, z + .1), 'coat', '#e6e6e0', .01); M.b2((x - .85, H - .105, z - .05), (x + .85, H - .085, z + .05), 'gloss', '#b8bdb8', .005)
M.tube([(-13.5, 3.2, -44.5), (-13.5, 3.2, -59.5)], .06, 8, 'coat', '#b0a99a'); [M.box((-13.6, 3.2, z), (.2, .03, .04), 'steel', '#8d9496', 0) for z in np.arange(-59, -44, 2.4)]
for b in [b for b in LAY['boxes'] if b['kind'] == 'schoolPillar']:
    x, z, h = b['x'], b['z'], .3; [M.b2((x - h, y0, z - h), (x + h, y1, z + h), 'wall', c, .02) for y0, y1, c in ((0, 1.25, '#6f9486'), (1.25, H, '#dcd6c2'))]; M.b2((x - h - .012, 0, z - h - .012), (x + h + .012, .11, z + h + .012), 'coat', '#5a4a3a', .004); sh(M, x, z, 1.4, 1.4); s = 1 if x < 0 else -1
    M.tube([(x + s * h, 2.12, z), (x + s * (h + .16), 2.18, z), (x + s * (h + .2), 2.12, z)], .008, 5, 'steel', '#8d9496'); lantern(M, x + s * (h + .19), 1.76, z, '#a33a2a' if z > -53 else '#3f6f86')
P_(M, (-5, 1.62, -49.69), .30 * 1.37, .30, 'kid5', 's'); P_(M, (5, 1.62, -49.69), .30 * 1.37, .30, 'kid1', 's'); P_(M, (4.69, 1.6, -56), .32 * 1.37, .32, 'kid4', 'w'); P_(M, (-4.69, 1.6, -56), .32 * 1.37, .32, 'kid3', 'e'); P_(M, (-4.69, 1.7, -50), .2, 1.25, 'height', 'e')
# back wall: who is here, what the plan is, and the way up
pic(M, 'n', Z0, 3.3, 2.18, 1.7, 'names'); pic(M, 'n', Z0, -4.0, 1.98, 1.2, 'board', '#7a5236'); M.b2((-5.2, 1.32, Z0), (-2.8, 1.34, Z0 + .07), 'wood', '#7a5236', .004); [M.cyl((-3.4 + i * .12, 1.35, Z0 + .04), (-3.33 + i * .12, 1.35, Z0 + .045), .006, 5, 'cloth', c) for i, c in enumerate(('#f2f0e6', '#e8c860', '#f2f0e6'))]; name(M, (0, 3.24, Z0 + .008), .24, 'roofs') if 0 else P_(M, (0, 3.3, Z0 + .03), .30 * 2.92, .30, 'roofs', 's'); M.b2((-.47, 3.13, Z0), (.47, 3.47, Z0 + .026), 'coat', '#e4e6e3', .004)
r = np.random.default_rng(4)
def gallery(side, plane, a0, a1, y, n, first=0):  # children's paintings pegged to a string
    s = 1 if side in 'ns' else 1; pt = lambda t: a0 + (a1 - a0) * t; dip = lambda t: y - .14 * 4 * t * (1 - t); M.tube([wp(side, plane, pt(t), dip(t), .03) for t in np.linspace(0, 1, 9)], .003, 3, 'cloth', '#e8e2d0')
    for i in range(n): t = (i + .5) / n; h = .30 + .05 * r.random(); a = pt(t); P_(M, wp(side, plane, a, dip(t) - h / 2 - .01, .022 + .006 * (i % 2)), h * 1.37, h, f'kid{(first + i * 3) % 8}', FC[side], r.normal(0, .035)); [M.box(wp(side, plane, a + e * h * .5, dip(t) - .012, .034), (.012, .05, .012), 'wood', '#d9b27c', 0) for e in (-1, 1)]
gallery('n', Z0, 5.2, 13.2, 2.35, 13); gallery('n', Z0, -13.2, -5.6, 2.3, 12, 2); gallery('e', X1, -58.8, -53.4, 1.95, 8, 5); gallery('n', Z0, 6.2, 12.4, 1.78, 9, 3)
for a, b, s in (((-13.7, 3.2, -59.2), (-5, 3.3, -56), .45), ((-5, 3.3, -56), (5, 3.3, -56), .55), ((5, 3.3, -56), (13.7, 3.2, -59.2), .45), ((-5, 3.3, -50), (5, 3.3, -50), .5), ((-13.7, 3.2, -47), (-5, 3.3, -50), .42), ((5, 3.3, -50), (13.7, 3.2, -47), .42), ((-5, 3.3, -56), (-5, 3.3, -50), .35), ((5, 3.3, -56), (5, 3.3, -50), .35)): chain(M, a, b, s, p=.155 if not LO else .22, r=.085 if not LO else .115)
# cots with real bedding
def cot(b, card, head, c2, seed, sleeping=True):  # canvas camp bed; head = -1 west, 1 east
    x, z = b['x'], b['z']; [M.b2((x - 1, .30, z + s * .43 - .018), (x + 1, .345, z + s * .43 + .018), 'wood', '#b98a5c', .006) for s in (-1, 1)]; [M.strut((x + a, 0, z - s * .40), (x + a, .32, z + s * .40), .034, .034, 'wood', '#b98a5c') for a in (-.78, .0, .78) for s in (-1, 1)]; M.b2((x - .98, .335, z - .425), (x + .98, .40, z + .425), 'cloth', '#7f8463', .03); drapebox(M, x - head * .22, z, .76, .43, .40, card, .16, .06, seed, sides='ns', rot=1, amp=.022); pillow(M, (x + head * .74, .45, z + .02), .34, .56, .13, c2, (0, .08, 0)); sh(M, x, z, 2.8, 1.7)
C = [b for b in LAY['boxes'] if b['kind'] == 'cot']; [cot(b, k, h, c, i + 1) for i, (b, k, h, c) in enumerate(zip(C, ('quilt', 'tartan', 'stripe', 'floral', 'tartan'), (-1, -1, -1, 1, 1), ('#e8e2d2', '#c9d2c8', '#e8e2d2', '#d8c2b0', '#e8e2d2')))]
for x, z, t in ((-8.15, -47.6, '#a33a2a'), (8.1, -51.6, '#d8a52a'), (-8.2, -56.3, '#3f6f86'), (8.0, -56.5, '#a33a2a')): M.b2((x - .19, .01, z - .15), (x + .19, .33, z + .15), 'wood', '#9b7448', .008); lantern(M, x, .33, z, t); cups(M, x + .1, .33, z - .08, 1); sh(M, x, z, .75, .65)
# along the walls: everything that is left of thirty households
def pack(x, z, yaw, c, s=1.): M.box((x, .27 * s, z), (.36 * s, .52 * s, .24 * s), 'cloth', c, .08 * s, rot=(0, yaw, 0), seg=2 if not LO else 1); o = Rm((0, yaw, 0)) @ np.array([0, 0, .15 * s]); M.box((x + o[0], .20 * s, z + o[2]), (.27 * s, .24 * s, .10 * s), 'cloth', c, .035 * s, rot=(0, yaw, 0)); M.box((x, .52 * s, z), (.37 * s, .09 * s, .26 * s), 'cloth', '#3a3f3c', .035, rot=(.06, yaw, 0)); sh(M, x, z, .8 * s, .7 * s)
[pack(x, z, y, c, s) for x, z, y, c, s in ((-13.45, -49.9, P2, '#3f5a44', 1), (-13.4, -50.4, P2 + .3, '#8c4632', .9), (-13.45, -54.1, P2, '#2f5a6a', 1), (13.42, -54.0, -P2, '#b98a3c', .9), (13.4, -49.6, -P2 - .2, '#5a4a66', 1), (13.45, -57.9, -P2, '#3f5a44', .8), (-6.2, -59.45, 0, '#b0563c', .8), (-6.7, -59.5, .2, '#4a6a7c', .9), (6.4, -59.5, 0, '#6b7a4a', .85))]
[boots(M, -13.45, z, P2 + r.normal(0, .15), s, c, h=h) for z, s, c, h in ((-46.0, 1, '#d8a52a', .3), (-46.32, .7, '#c23a2c', .3), (-46.6, .62, '#3f7f9a', .3), (-46.95, 1., '#5a4330', .24), (-47.3, .95, '#3d5a48', .3))]
[coat(M, 'w', X0, z, 1.62, c, l) for z, c, l in ((-46.1, '#c9a23a', .95), (-46.5, '#56605a', 1.), (-46.9, '#b0563c', .7), (-47.35, '#3d5a68', .95))]; onwall(M, 'w', X0, -47.7, -45.8, 1.62, 1.70, 0, .025, 'wood', '#9b7448', .004)
[fold(M, -13.45, .012, z, .44, .5, n, ('#8c4632', '#cfc6b4', '#56705e', '#3d5a68', '#b98a3c')) for z, n in ((-52.6, 9), (-53.2, 6))]; [M.lathe([(.14, .01), (.145, .32), (.06, .40), (.05, .44)], 14, 'gloss', '#8fb4c0', (6.9 + i * .34, 0, -44.42)) for i in range(5)] if 0 else [M.lathe([(.14, .01), (.145, .32), (.06, .40), (.05, .44)], 14, 'gloss', '#8fb4c0', (13.5, 0, -45.0 - i * .33)) for i in range(5)]; pic(M, 'e', X1, -45.7, 1.5, .36, 'water', '#e4e6e3')
# wall bars and hoop: it is still a gym
for z0 in (-52.9, -51.9): 
    [M.b2((13.66, .02, z - .025), (13.8, 2.6, z + .025), 'wood', '#c49a62', .006) for z in (z0 - .5, z0 + .5)]; [M.cyl((13.70, y, z0 - .5), (13.70, y, z0 + .5), .018, 8, 'wood', '#dcb47a') for y in np.arange(.3, 2.6, .19 if not LO else .28)]
M.b2((-13.72, 2.45, -52.9), (-13.68, 3.45, -51.1), 'gloss', '#e8e8e2', .01); [M.b2((-13.678, a, b), (-13.674, c, d), 'gloss', '#c23a2c', 0) for a, b, c, d in ((2.5, -52.3, 2.54, -51.7), (2.9, -52.3, 2.94, -51.7), (2.5, -52.32, 2.94, -52.28), (2.5, -51.72, 2.94, -51.68))]; M.tube([(-13.44 + .23 * np.cos(a), 2.52, -52 + .23 * np.sin(a)) for a in np.linspace(0, 6.2832, 19)], .010, 6, 'coat', '#d8562a', caps=False)
[M.tube([(-13.44 + .23 * np.cos(a), 2.51, -52 + .23 * np.sin(a)), (-13.44 + .15 * np.cos(a + .3), 2.28, -52 + .15 * np.sin(a + .3)), (-13.44 + .13 * np.cos(a), 2.1, -52 + .13 * np.sin(a))], .004, 3, 'cloth', '#e8e8e2') for a in np.arange(10) * .6283]
# the desk by the door: food by ration, a sewing tin, the radio that only plays the sea
b = bx('desk'); x0, x1, z0, z1 = b['x'] - 1.6, b['x'] + 1.6, b['z'] - .5, b['z'] + .5; M.b2((x0, 1.0, z0), (x1, 1.05, z1), 'wood', '#c49a62', .008); M.b2((x0 + .03, .06, z1 - .06), (x1 - .03, 1.0, z1 - .03), 'coat', '#4d6e62', .004); [M.b2((x - .02, 0, z0 + .03), (x + .02, 1.0, z1 - .03), 'coat', '#4d6e62', .004) for x in (x0 + .04, b['x'], x1 - .04)]; M.b2((x0 + .06, .5, z0 + .04), (x1 - .06, .53, z1 - .06), 'wood', '#b98a5c', .004); M.b2((x0 + .04, .06, z0 + .03), (x1 - .04, 1.0, z0 + .06), 'coat', '#4d6e62', .004); P_(M, (8.4, .56, z0 + .022), .42 * 1.37, .42, 'kid2', 'n'); P_(M, (7.6, .52, z0 + .022), .36 * 1.37, .36, 'kid0', 'n'); P_(M, (9.2, .55, z0 + .022), .38 * 1.37, .38, 'kid7', 'n'); sh(M, 8.4, -47, 4.2, 1.9)
for i in range(16 if not LO else 9): x, z = 9.05 + (i % 6) * .115, -47.2 + (i // 6) * .13; M.cyl((x, 1.05, z), (x, 1.17, z), .048, 12, 'steel', ['#a33a2a', '#d8b464', '#4d7a58', '#c9cdca'][i % 4])
P_(M, (9.33, 1.13, -47.33), .80, .135, 'tins', 'n') if 0 else None; pot(M, 8.3, 1.05, -46.95, .19, .22, '#b9c0c2'); cups(M, 7.72, 1.05, -47.05, 5); kettle(M, 8.72, 1.05, -46.8, '#c0493a', .4); lantern(M, 7.1, 1.05, -46.85, '#d8a52a'); flat(M, 7.42, 1.056, -47.22, .30, .22, 'note', np.pi + .1); [M.box((9.6 + i * .02, 1.09 + i * .07, -46.75), (.4, .07, .26), 'cloth', c, .025, rot=(0, .1 * i, 0)) for i, c in enumerate(('#b7a983', '#a89c7c'))]
# mats rolled up, a stack of chairs, a football
[M.cyl((x, .16 + y, -59.62 + .02), (x + .95, .16 + y, -59.62 + .02), .155, 12, 'cloth', c) for x, y, c in ((8.2, 0, '#2f5a80'), (9.3, 0, '#2f5a80'), (8.7, .29, '#8c4632'))]; M.lathe([(.11 * np.cos(a), .12 + .11 * np.sin(a)) for a in np.linspace(-1.5, 1.5, 8)], 12, 'gloss', '#e6dccb', (3.0, 0, -58.6)); sh(M, 3.0, -58.6, .4, .4, 'blob')
for i in range(5): x, z = 11.6, -59.42; M.box((x, .46 + i * .07, z), (.42, .025, .40), 'gloss', '#c9682e', .01); M.box((x, .74 + i * .07, z - .19), (.42, .24, .022), 'gloss', '#c9682e', .01, rot=(-.12, 0, 0))
[M.cyl((11.6 + s * .19, 0, -59.42 + q * .16), (11.6 + s * .19, .75, -59.42 + q * .16), .012, 6, 'steel', '#a9b0b2') for s in (-1, 1) for q in (-1, 1)]
# the lift front behind the gap
for lo, hi in (((-1.92, 0, -60.24), (-.93, 3.05, -60.2)), ((.93, 0, -60.24), (1.92, 3.05, -60.2)), ((-.93, 2.48, -60.24), (.93, 3.05, -60.2))): M.b2(lo, hi, 'coat', '#8fa39c', .006)
[M.b2(a, b_, 'steel', '#c3c9c8', .006) for a, b_ in (((-.95, 0, -60.24), (-.86, 2.48, -60.17)), ((.86, 0, -60.24), (.95, 2.48, -60.17)), ((-.95, 2.4, -60.24), (.95, 2.5, -60.17)))]; M.b2((1.24, 1.1, -60.2), (1.38, 1.36, -60.17), 'steel', '#c3c9c8', .006); M.sw((1.31, 1.27, -60.166), (.04, .04, .008), 'green', 'sign'); M.sw((1.31, 1.18, -60.166), (.04, .04, .008), 'amber', 'sign')
dec(M, (-1.42, 1.5, -60.196), .86, .52, 'hands', 's'); reveals(M, 'n', Z0 + .0, (-1.9, 1.9, 0, 3.), .44); [(M.cyl((s * 2.35, 2.36, Z0), (s * 2.35, 2.38, Z0 + .45), .012, 6, 'steel', '#8d9496'), lantern(M, s * 2.35, 1.95, Z0 + .44, '#d8a52a', 1.1)) for s in (-1, 1)]; M.b2((-.86, .008, -60.42), (.86, .016, -60.1), 'steel', '#8d9496', .002)
M.bake(20, 1.5, None, .28); S.append(M)
# ================================================================ lift: both ends of the ride use this very model. Door at +z and at -z look the same; one of them never opens
M = Mesh('cab'); W, D, H = 1.6, 1.8, 3.
for s in 'we': 
    x = -W if s == 'w' else W; wall(M, s, x, -D, D, H, (), 'wall', '#c4d0c8', step=.5); [onwall(M, s, x, -D + .06 + i * 1.18, -D + 1.18 + i * 1.18, .16, .98, 0, .022, 'coat', '#7fa093', .008) for i in range(3)]; onwall(M, s, x, -D, D, 0, .14, 0, .03, 'steel', '#8d9496', .004); M.cyl(wp(s, x, -D + .15, 1.04, .075), wp(s, x, D - .15, 1.04, .075), .02, 10, 'steel', '#c9cfce'); [M.cyl(wp(s, x, a, 1.04, 0), wp(s, x, a, 1.04, .075), .012, 6, 'steel', '#c9cfce') for a in (-D + .25, 0, D - .25)]
for s, z in (('n', -D), ('s', D)):
    wall(M, s, z, -W, W, H, [(-.85, .85, 0, 2.4)], 'wall', '#c4d0c8', step=.5, reveal=False); [onwall(M, s, z, a, b, 0, 2.46, -.02, .03, 'steel', '#c3c9c8', .006) for a, b in ((-.94, -.85), (.85, .94))]; onwall(M, s, z, -.94, .94, 2.4, 2.5, -.02, .03, 'steel', '#c3c9c8', .006); [onwall(M, s, z, a, b, 0, .14, 0, .02, 'steel', '#8d9496', .004) for a, b in ((-W, -.94), (.94, W))]
    P_(M, wp(s, z, 0, 2.74, .012), .72, .72 / 2.92, 'roofs', FC[s])
    f = 1 if s == 'n' else -1; onwall(M, s, z, f * 1.27 - .11, f * 1.27 + .11, 1.12, 1.62, 0, .025, 'steel', '#b9c0be', .008); [M.sw(wp(s, z, f * 1.27, y, .028), (.05, .05, .012), c, 'sign') for y, c in ((1.50, 'amber'), (1.36, 'cool'), (1.24, 'red'))]
sheet(M, (-W, H, -D), (2 * W, 0, 0), (0, 0, 2 * D), 'wall', '#d8dcd6', .6); [M.b2((x - .02, H - .05, -D), (x + .02, H, D), 'steel', '#a9b0ae', .004) for x in (-.8, .8)]; M.b2((-.12, H - .055, -.66), (.12, H - .01, .66), 'coat', '#e8ebe8', .008)
M.b2((-W, -.02, -D - .1), (W, .012, D + .1), 'dark', '#3c4442', 0); [M.b2((x - .012, .011, -D + .06), (x + .012, .016, D - .06), 'dark', '#4d5653', 0) for x in np.arange(-1.45, 1.5, .145 if not LO else .29)]
for s, x, y, w, roll in (('w', -W, 1.62, 1.9, 0), ('e', W, 1.62, 1.9, 0), ('e', W, 2.25, 1.3, .1)): P_(M, wp(s, x, 0 if y < 2 else .5, y, .004), w, w / 1.64, 'hands', FC[s], roll) if 0 else dec(M, wp(s, x, 0 if y < 2 else .5, y), w, w / 1.64, 'hands', FC[s], roll, .004)
P_(M, wp('w', -W, 1.35, 1.72, .005), .24, 1.5, 'height', 'e'); pic(M, 'e', W, -1.3, 1.62, .33, 'kid5'); pic(M, 'e', W, 1.32, 1.55, .33, 'kid1', roll=.05); pic(M, 'w', -W, -1.3, 1.66, .33, 'kid6', roll=-.04); [dec(M, (x, .014, z), 1.1, 1.3, 'damp', 'u', a) for x, z, a in ((-.4, .9, 0), (.5, -.8, 1.4))]
M.bake(28, 1.2, None, .35); S.append(M)
M = Mesh('cableaf')  # centred like the collision box, .85 x 1.2 x .08
M.b2((-.86, -1.2, -.05), (.86, 1.21, .05), 'coat', '#9fb0a8', .006); [M.b2((-.74, y0, s * .05 - .008), (.74, y1, s * .05 + .008), 'coat', '#8aa096', .008) for s in (-1, 1) for y0, y1 in ((-1.05, -.35), (-.25, .35))]; [M.b2((-.74, .47, s * .05 - .006), (.74, 1.06, s * .05 + .006), 'coat', '#8aa096', .008) for s in (-1, 1)]; [M.b2((-.86, -1.2, s * .055 - .004), (.86, -1.08, s * .055 + .004), 'steel', '#8d9496', .002) for s in (-1, 1)]; [M.b2((-.3, -.02 - .32, s * .075 - .01), (.3, .02 - .32, s * .075 + .01), 'steel', '#c9cfce', .006) for s in (-1, 1)]; [P_(M, (-.02, .76, s * .0595), .72, .44, 'hands', 's' if s > 0 else 'n') for s in (-1, 1)] if 0 else [dec(M, (0, .76, s * .056), .8, .49, 'hands', 's' if s > 0 else 'n', 0, .004) for s in (-1, 1)]
M.bake(16, .5, None, .6); S.append(M); out('school', S)
