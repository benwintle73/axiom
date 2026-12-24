# The Titan, in rigid parts: body, thigh, shin, foot, and the eye that changes. Metres. src/level/country/titan_art.js puts them on the skeleton of src/enemies/titan.js.
# body: origin at the middle, looks to -z, hips at (+-4.6, 0, +-5.4). thigh and shin: joint at 0, next joint at +y; +z is the outside of the bend. foot: sole on y 0, ankle at y 1.5
# run: [LO=1] /opt/bl/v/bin/python tools/blender/co_titan.py
from city_lib import *
L = []; W, G1, G2, DK, OR, ST = '#e6e4dc', '#bfc0ba', '#83888a', '#26292b', '#d2602a', '#9a9da0'; sin, cos, pi = np.sin, np.cos, np.pi; q = 1 if not LO else .45
def new(n): m = Mesh(n); L.append(m); return m
def skin(m, pts, sx, sy, secs, a0=0, a1=360, th=.12, mat='paint', tint=W, nu=28, nv=14, open_=True):  # a curved plate round a line. secs: (half width, half height, squareness) at each point; angles from sx towards sy
    P, C = np.array(pts, float), np.array(secs, float); t = np.linspace(0, len(P) - 1, max(3, int(nv * q) + 1)); sx, sy = np.array(sx, float), np.array(sy, float); nu = max(6, int(nu * q)); full = a1 - a0 >= 360
    def cr(A, x):
        i = np.clip(np.floor(x).astype(int), 0, len(A) - 2); f = (x - i)[:, None]; g = lambda k: A[np.clip(k, 0, len(A) - 1)]; p0, p1, p2, p3 = g(i - 1), g(i), g(i + 1), g(i + 2); return .5 * ((2 * p1) + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f ** 2 + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3)
    PP, CC = cr(P, t), cr(C, t); an = np.radians(np.linspace(a0, a1, nu + 1)); V, F = [], []; n = nu + 1; m1 = len(t)
    for off in (0, th):
        for i in range(m1):
            w, h, e = CC[i]; w, h = max(w - off, .02), max(h - off, .02); c, s = np.cos(an), np.sin(an); X = np.sign(c) * np.abs(c) ** (2 / e) * w; Y = np.sign(s) * np.abs(s) ** (2 / e) * h; V += [PP[i] + sx * x + sy * y for x, y in zip(X, Y)]
    def quad(a, b, c, d, out): 
        f = [a, b, c, d]; p = np.array([V[k] for k in f]); nn = np.cross(p[2] - p[0], p[3] - p[1]); F.append(f if nn @ out > 0 else f[::-1])
    N = m1 * n
    for i in range(m1 - 1):
        for j in range(nu): a = i * n + j; mid = (np.array(V[a]) + V[a + n + 1]) / 2 - (PP[i] + PP[i + 1]) / 2; quad(a, a + 1, a + n + 1, a + n, mid); th and open_ and quad(N + a, N + a + 1, N + a + n + 1, N + a + n, -mid)
    if th:
        for i, s_ in ((0, -1), (m1 - 1, 1)):
            for j in range(nu): a = i * n + j; quad(a, a + 1, N + a + 1, N + a, (PP[-1] - PP[0]) * s_)
        if not full:
            for j, k in ((0, 1), (nu, nu - 1)):
                for i in range(m1 - 1): a = i * n + j; quad(a, a + n, N + a + n, N + a, np.array(V[a]) - V[i * n + k])
    return m.add(V, F, mat, tint, ang=42)
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
def drum(m, c, axis, r, w, tint=G2):  # a joint as big as a car
    a = np.array(axis, float); c = np.array(c, float); rot = (0, 0, -pi / 2) if axis == X else (pi / 2, 0, 0) if axis == Z else (0, 0, 0)
    m.lathe([(r * .55, -w), (r * .92, -w), (r, -w * .86), (r, -w * .3), (r * .93, -w * .24), (r * .93, w * .24), (r, w * .3), (r, w * .86), (r * .92, w), (r * .55, w)], 36, 'metal', tint, at=c, rot=rot); m.lathe([(0, -w * 1.08), (r * .5, -w * 1.08), (r * .58, -w * .98), (r * .58, w * .98), (r * .5, w * 1.08), (0, w * 1.08)], 28, 'paint', OR, at=c, rot=rot)
    if not LO:
        for s in (1, -1):
            for k in range(12): t = k * pi / 6; u = np.array([0, cos(t), sin(t)]) if axis == X else np.array([cos(t), sin(t), 0]); p = c + u * r * .76 + a * s * w; m.cyl(p, p + a * s * .06, .055, 6, 'metal', ST)
def ram(m, a, b, r): a, b = np.array(a, float), np.array(b, float); c = a + (b - a) * .56; m.cyl(a, c, r, 14, 'paint', G1); m.cyl(c, b, r * .55, 12, 'chrome'); [m.lathe([(0, -r * 1.2), (r * 1.1, -r * .9), (r * 1.1, r * .9), (0, r * 1.2)], 12, 'metal', G2, at=p, rot=(0, 0, pi / 2)) for p in (a, b)]
# ---------------- body
m = new('body')
skin(m, [(0, -.1, -6.2), (0, -.1, -5.2), (0, -.15, 0), (0, -.1, 5.2), (0, -.1, 6.2)], X, Y, [(1.6, .7, 3), (2.7, 1.15, 4), (3.1, 1.35, 4), (2.7, 1.2, 4), (1.6, .8, 3)], th=0, mat='metal', tint='#5d6163', nu=32, nv=12)
for z0, z1, w0, w1, h0, h1 in ((-7.2, -4.45, 2.5, 3.9, 1.15, 1.75), (-4.3, -1.5, 3.95, 4.35, 1.78, 2.05), (-1.35, 1.6, 4.36, 4.32, 2.06, 2.05), (1.75, 4.5, 4.30, 3.7, 2.04, 1.75), (4.65, 6.9, 3.6, 2.2, 1.7, 1.05)):  # five great plates over the back, like the segments of a woodlouse
    zs = np.linspace(z0, z1, 4); skin(m, [(0, -.12, z) for z in zs], X, Y, [(w0 + (w1 - w0) * t + .10 * sin(pi * t), h0 + (h1 - h0) * t + .08 * sin(pi * t), 2.7) for t in (0, .33, .67, 1)], 8, 172, .16, nu=34, nv=8)
    for s in (1, -1): zs2 = np.linspace(z0 + .12, z1 - .12, 3); skin(m, [(0, -.22, z) for z in zs2], X, Y, [((w0 + (w1 - w0) * t) - .05, .95, 3) for t in (0, .5, 1)], *((-52, 2) if s > 0 else (178, 232)), .10, tint=G1, nu=8, nv=4)
for z in (-4.38, -1.42, 1.68, 4.58): m.tube([(4.05 * cos(t) * (.97 if abs(z) < 3 else .90), -.12 + 1.72 * max(sin(t), 0) ** .8, z) for t in np.linspace(.06, pi - .06, 24)], .09, 8, 'rubber')
m.box((0, 1.98, .1), (.7, .16, 2.5), 'paint', OR, .04); [m.box((s * 1.6, 1.94, z), (.8, .14, 1.1), 'paint', G2, .04) for s in (1, -1) for z in (-2.9, 3.0)]
for s in (1, -1):  # what a person could hold on to, so that the size shows
    m.rail([(s * 1.35, 1.98, -1.1), (s * 1.35, 1.98, 1.3)], 1.0, 1.2, OR); m.rail([(s * .95, 1.86, -4.1), (s * .95, 1.95, -1.7)], 1.0, 1.2, OR)
    for k in range(9): y = 1.25 - k * .28; m.box((s * (4.30 + .03 * (k < 3) - .02 * k), y - .35, .1), (.10, .05, .52), 'metal', OR, .01)
    for z in (-5.4, 5.4):  # shoulders
        m.box((s * 3.4, -.05, z), (2.2, 1.7, 1.9), 'metal', '#6c7072', .16); skin(m, [(s * 2.5, .05, z), (s * 3.5, .10, z), (s * 4.5, .12, z), (s * 5.3, .05, z)], Z, Y, [(1.1, 1.05, 3), (1.5, 1.5, 3), (1.6, 1.62, 2.6), (1.25, 1.25, 2.4)], 12, 168, .14, nu=22, nv=8); drum(m, (s * 4.6, 0, z), Z, 1.05, .95)
        ram(m, (s * 2.4, -1.0, z * .70), (s * 4.2, -.75, z * .93), .18)
    m.sw((s * 4.36, .05, -2.9), (.05, .10, 1.6), 'amber'); m.sw((s * 4.36, .05, 3.0), (.05, .10, 1.6), 'amber'); m.box((s * 4.38, .42, .1), (.05, .5, 1.6), 'paint', DK, .02)
# head end: a shallow beak of plates, lamps, a mast of feelers
skin(m, [(0, -.25, -6.2), (0, -.35, -7.3), (0, -.60, -8.3), (0, -.85, -8.9)], X, Y, [(2.1, 1.0, 3), (1.9, .85, 3), (1.25, .55, 3), (.5, .22, 2.6)], 6, 174, .12, nu=26, nv=8); skin(m, [(0, -.45, -6.2), (0, -.6, -7.2), (0, -.8, -8.4)], X, Y, [(1.9, .7, 3), (1.6, .55, 3), (.8, .25, 3)], 186, 354, .10, tint=DK, nu=20, nv=6)
for s in (1, -1): m.sw((s * .95, -.62, -7.95), (.55, .09, .3), 'white', rot=(0, s * .55, 0)); m.sw((s * 1.35, -.55, -7.3), (.5, .06, .3), 'red', rot=(0, s * .95, 0)); m.tube([(s * .5, .5, -6.9), (s * .9, 1.6, -7.4), (s * 1.2, 3.0, -8.4), (s * 1.3, 4.1, -9.8)], .045, 7, 'metal', ST); m.sw((s * 1.3, 4.12, -9.85), (.12, .12, .16), 'red')
for x, z, h in ((0, 5.6, 3.2), (.7, 4.9, 2.2), (-.8, 5.2, 2.6)): m.cyl((x, 1.2, z), (x, 1.5 + h, z + .2), .05, 7, 'metal', ST, r2=.02); m.sw((x, 1.5 + h, z + .2), (.12, .14, .12), 'red')
m.lathe([(.5, 1.45), (.75, 1.5), (.8, 1.75), (.55, 2.1), (.25, 2.25), (0, 2.28)], 24, 'paint', G1, at=(0, 0, 5.3)); [m.lathe([(.28, 0), (.42, .05), (.42, .35), (.30, .55), (.18, .56), (.17, .2), (0, .2)], 18, 'metal', '#6c7072', at=(s * 1.6, .95, 5.9), rot=(.9, 0, 0)) for s in (1, -1)]
# belly: pipes, a keel, and the ears
for s in (1, -1):
    for k in range(3): x = s * (1.55 + k * .42); m.tube([(x, -1.15, -4.6), (x * .9, -1.45, -2.9), (x * .95, -1.42, 0), (x * .9, -1.45, 2.9), (x, -1.1, 4.6)], .10 + .04 * (k == 1), 9, ['rubber', 'metal', 'rubber'][k], ST)
    for z in (-3.6, -2.2, 2.2, 3.6): m.box((s * 1.9, -1.38, z), (1.5, .18, .2), 'metal', G2, .03)
m.lathe([(2.05, -1.2), (2.15, -1.4), (2.1, -1.75), (1.85, -1.95), (1.7, -1.9), (1.62, -1.4)], 48, 'paint', W, capb=False, capt=False); m.lathe([(1.62, -1.5), (1.35, -2.25), (1.2, -2.3), (1.15, -1.5)], 44, 'metal', '#5d6163', capb=False, capt=False)
for k in range(8):  # ear trumpets round the eye
    a = k * pi / 4 + pi / 8; c, s = cos(a), sin(a); R = 2.75; o = np.array([R * c, -1.35, R * s]); m.lathe([(.12, .3), (.13, 0), (.17, -.35), (.30, -.75), (.55, -1.10), (.60, -1.13), (.56, -1.07), (.29, -.68), (.13, -.35), (.09, 0)], 26, 'paint', W if k % 2 else G1, capb=False, capt=False, at=o, rot=(s * -.42, 0, c * .42)); m.tube([(R * c, -1.1, R * s), (2.2 * c, -.95, 2.2 * s), (1.6 * c, -1.0, 1.6 * s)], .10, 8, 'rubber')
for i in range(9 if not LO else 3): a = i * 2.4; r = 1.4 + .25 * (i % 3); z = 3.6 + (i % 2) * .8 if i % 3 else -3.9; m.tube([(r * cos(a), -1.2, z), (r * cos(a) * 1.05, -1.9 - .3 * (i % 3), z + .15), (r * cos(a) * .95, -2.5 - .5 * (i % 4), z + .05)], .035, 5, 'rubber')
m = new('eye'); m.lathe([(0, -2.05), (.55, -2.12), (.95, -1.98), (1.12, -1.6)][::-1], 40, 'eye', '#ffffff', capb=False, capt=False); [m.lathe([(r, -2.2 + .02 * i), (r + .06, -2.24 + .02 * i), (r + .06, -2.1), (r, -2.1)], 40, 'metal', DK, capb=False, capt=False) for i, r in enumerate((.42, .74))]; [m.box((.8 * cos(a), -2.13, .8 * sin(a)), (.75, .05, .05), 'metal', DK, .01, rot=(0, -a, 0)) for a in np.arange(6) * pi / 3]
# ---------------- thigh 11.2 long, bent outwards at +z
m = new('thigh'); H = 11.2; skin(m, [(0, .3, 0), (0, 3, 0), (0, 8, 0), (0, H - .3, 0)], X, Z, [(.42, .55, 3), (.50, .62, 3), (.42, .50, 3), (.34, .40, 3)], th=0, mat='metal', tint='#6a6e70', nu=18, nv=8); drum(m, (0, 0, 0), X, .92, 1.05)
skin(m, [(0, .9, .12), (0, 2.8, .22), (0, 5.6, .18), (0, 7.6, .08)], X, Z, [(.88, .85, 2.8), (1.08, 1.15, 2.8), (.92, .98, 2.8), (.62, .62, 2.8)], -38, 218, .11, nu=30, nv=14); skin(m, [(0, 7.75, .08), (0, 9.0, .05), (0, 10.3, .0)], X, Z, [(.62, .64, 2.8), (.66, .70, 2.8), (.60, .62, 2.8)], -30, 210, .09, tint=G1, nu=24, nv=7)
for s in (1, -1): ram(m, (s * .42, 1.1, -.72), (s * .36, 8.6, -.46), .19); m.tube([(s * .75, .8, -.4), (s * .62, 3.5, -.72), (s * .5, 7, -.55), (s * .52, 10.4, -.35)], .075, 8, 'rubber'); m.sw((s * 1.06, 3.2, .3), (.04, 1.5, .07), 'amber'); m.box((s * .97, 5.4, .25), (.05, .8, .5), 'paint', OR, .02)
for y in (2.0, 4.2, 6.4): m.box((0, y, -.52), (.95, .22, .35), 'metal', G2, .05)
# ---------------- shin 12.6 long
m = new('shin'); H = 12.6; skin(m, [(0, .2, 0), (0, 4, 0), (0, 9, 0), (0, H, 0)], X, Z, [(.40, .46, 3), (.44, .52, 3), (.34, .38, 3), (.30, .30, 3)], th=0, mat='metal', tint='#6a6e70', nu=18, nv=8); drum(m, (0, 0, 0), X, .82, .92)
skin(m, [(0, -.75, .62), (0, .5, .42), (0, 3.2, .26), (0, 6.6, .12), (0, 8.8, .04)], X, Z, [(.42, .32, 2.6), (.88, .72, 2.8), (.96, .90, 2.8), (.70, .70, 2.8), (.48, .48, 2.8)], -30, 210, .11, nu=30, nv=16); skin(m, [(0, 8.95, .04), (0, 10.2, .02), (0, 11.5, 0)], X, Z, [(.50, .50, 2.8), (.54, .54, 2.8), (.47, .47, 2.8)], -170, 170, .08, tint=G1, nu=26, nv=6)
for s in (1, -1): ram(m, (s * .34, 1.0, -.62), (s * .24, 9.6, -.38), .15); m.tube([(s * .55, .5, -.45), (s * .5, 4, -.62), (s * .4, 9, -.42), (s * .36, 12.2, -.15)], .06, 7, 'rubber'); m.sw((s * .93, 2.9, .32), (.04, 1.9, .06), 'amber')
for y in (2.4, 5.0, 7.6): m.box((0, y, -.44), (.78, .2, .3), 'metal', G2, .05)
for k in range(5): m.box((0, 9.25 + k * .42, .52), (.62, .05, .06), 'paint', OR, .01)
# ---------------- foot: three toes round a pad, a spike behind
m = new('foot'); m.lathe([(0, .02), (1.35, .02), (1.62, .10), (1.66, .28), (1.45, .52), (.85, .82), (.6, 1.0), (0, 1.02)], 40, 'paint', G2); m.lathe([(1.67, .12), (1.74, .16), (1.74, .28), (1.67, .32)], 40, 'rubber', capb=False, capt=False); drum(m, (0, 1.5, 0), X, .56, .66); skin(m, [(0, .8, 0), (0, 1.3, 0), (0, 2.0, 0)], X, Z, [(.75, .75, 2.6), (.72, .70, 2.6), (.55, .55, 2.6)], 20, 160, .08, nu=14, nv=5)
for k in range(4):
    a = k * pi / 2 + pi / 4; d = np.array([cos(a), 0, sin(a)]); u = np.array([-sin(a), 0, cos(a)]); skin(m, [d * .7 + (0, .75, 0), d * 1.3 + (0, .72, 0), d * 1.95 + (0, .48, 0), d * 2.5 + (0, .16, 0)], u, Y, [(.36, .28, 3), (.48, .36, 3), (.42, .30, 3), (.20, .14, 3)], 0, 180, .07, nu=16, nv=8); m.box(d * 1.75 + (0, .24, 0), (.62, .40, .62), 'metal', '#5d6163', .06, rot=(0, -a, 0)); ram(m, d * .55 + (0, 1.35, 0), d * 1.5 + (0, .78, 0), .10); m.box(d * 2.35 + (0, .07, 0), (.5, .14, .42), 'rubber', '#ffffff', .03, rot=(0, -a, 0))
for w in L: w.bake(rays=22 if not LO else 14, dist=2.2, ground=None, floor=.3)
write_glb(os.path.join(MODELS, 'co_titan.glb.bin'), L)
