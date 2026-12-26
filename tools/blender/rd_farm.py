# Farmhouse and barn, seen from the road at night: a two-storey frame house with a porch, a chimney and an old addition behind; a gambrel barn, a water tank, a dead truck of a fence. The house looks along +x (at the road when it stands on the left).
# The panes are left empty (dark glass a hand behind the frame): src/level/road/life.js puts the one lamp into WIN[0]. y 0 is the ground at the front; everything goes 4 m further down, for the slope.
# run: [LO=1] /opt/bl/v/bin/python tools/blender/rd_farm.py
from city_lib import *
sin, cos, pi = np.sin, np.cos, np.pi; L = []
def new(n): m = Mesh(n); L.append(m); return m
def r(a, b): return a + (b - a) * rng.random()
WALL, TRIM, ROOF, RUST, STONE = '#b9b5a6', '#d8d4c6', '#4a4a48', '#6d4a38', '#8b877c'
m = new('farm'); W, D, H, EV = 9.2, 7.4, 5.6, .5  # along z, along x, to the eaves
def siding(m, x0, z0, x1, z1, y0, y1, holes=(), tint=WALL, step=.145, gable=None):  # lap boards between two ground points; the outside is on the right hand going from 0 to 1
    a, b = np.array([x0, z0], float), np.array([x1, z1], float); l = np.linalg.norm(b - a); t = (b - a) / l; n = np.array([t[1], -t[0]]); st = step if not LO else .58; k = int(np.ceil((y1 - y0) / st))
    for i in range(k):
        ya, yb = y0 + i * st, min(y1, y0 + (i + 1) * st); s0, s1 = 0., l
        if gable: g = gable(ya); s0, s1 = l / 2 - g, l / 2 + g
        cut = sorted((h[0], h[1]) for h in holes if h[2] < yb - .01 and h[3] > ya + .01); spans = []; c = s0
        for h0, h1 in cut: spans.append((c, max(c, h0))); c = max(c, h1)
        spans.append((c, s1)); w = r(.90, 1.06)
        for u, v in spans:
            if v - u < .03: continue
            P = lambda s, o: a + t * s + n * o; col = '#%02x%02x%02x' % tuple(int(min(255, int(tint[j:j + 2], 16) * w)) for j in (1, 3, 5)); p0, p1, q0, q1 = P(u, .030), P(v, .030), P(u, .008), P(v, .008)
            m.add([(p0[0], ya, p0[1]), (p1[0], ya, p1[1]), (q1[0], yb, q1[1]), (q0[0], yb, q0[1]), (q0[0], ya, q0[1]), (q1[0], ya, q1[1])], [[0, 3, 2, 1], [0, 1, 5, 4]], 'wood', col, ang=20)
def window(m, axis, at, c, y, w, h, side):  # axis 'x': the wall stands at x = at; c along z. A frame, a sill, a cross, dark glass a hand further in
    P = (lambda o, u, v: (at + side * o, v, c + u)) if axis == 'x' else (lambda o, u, v: (c + u, v, at + side * o)); S = (lambda o, u, v: (o, v, u)) if axis == 'x' else (lambda o, u, v: (u, v, o))
    for u, v, a, b in ((0, y + h / 2 + .05, w + .24, .12), (0, y - h / 2 - .04, w + .30, .07), (-w / 2 - .05, y, .10, h), (w / 2 + .05, y, .10, h)): m.box(P(.045, u, v), S(.09, a, b), 'wood', TRIM, .006)
    m.box(P(-.02, 0, y), S(.045, w, .05), 'wood', TRIM, .004); m.box(P(-.035, 0, y + h / 4), S(.03, .03, h / 2), 'wood', TRIM, 0); m.box(P(-.10, 0, y), S(.015, w, h), 'dglass', '#1a2226', 0)
X = D / 2; fr = [(-2.9, 1.55, 1.05, 1.5), (2.9, 1.55, 1.05, 1.5), (-2.9, 4.3, .95, 1.35), (0, 4.3, .95, 1.35), (2.9, 4.3, .95, 1.35)]
hole = lambda l, L_, s=1: [(l / 2 + s * c - w / 2, l / 2 + s * c + w / 2, y - h / 2, y + h / 2) for c, y, w, h in L_]
rise = 3.1; gab = lambda y: max(0, X * (1 - (y - H) / rise))
siding(m, X, W / 2, X, -W / 2, .45, H, hole(W, fr, -1) + [(W / 2 - .5, W / 2 + .5, .45, 2.65)]); siding(m, -X, -W / 2, -X, W / 2, .45, H); sd = [(-1.4, 1.55, .95, 1.4), (1.5, 1.55, .95, 1.4), (-1.4, 4.3, .9, 1.3), (1.5, 4.3, .9, 1.3)]
siding(m, X, W / 2, X, W / 2 + .001, .45, .46) if False else None
for s in (1, -1):
    a, b = ((-X, s * W / 2), (X, s * W / 2)) if s > 0 else ((X, s * W / 2), (-X, s * W / 2)); siding(m, *a, *b, .45, H, hole(D, sd, 1 if s > 0 else -1)); siding(m, *a, *b, H, H + rise, [], gable=gab); [window(m, 'z', s * W / 2, *q, s) for q in sd]
    m.lathe([(0, 0), (.24, 0), (.24, .03), (0, .03)], 12, 'wood', TRIM, at=(0, H + 1.5, s * (W / 2 + .03)), rot=(s * pi / 2, 0, 0))
    for e in (1, -1): m.box((e * (X - .04), H / 2 + .2, s * (W / 2 - .04)), (.16, H - .4, .16), 'wood', TRIM, .008)
[window(m, 'x', X, *q, 1) for q in fr]; m.box((X - .06, 1.52, 0), (.06, 2.1, .94), 'wood', '#4c3a30', .01); [m.box((X + .04, 1.55, s * .56), (.1, 2.2, .12), 'wood', TRIM, .006) for s in (1, -1)]; m.box((X + .04, 2.68, 0), (.12, .14, 1.3), 'wood', TRIM, .006); m.lathe([(0, 0), (.03, .01), (.03, .04), (0, .05)], 8, 'chrome', at=(X - .02, 1.45, .36), rot=(0, 0, -pi / 2))
m.box((0, -1.8, 0), (D - .1, 4.5, W - .1), 'concrete', STONE, .02)
for e in (1, -1):  # roof, with courses, tipped a little: it has been standing a while
    n = 15 if not LO else 4; l = np.hypot(X + EV, rise * (X + EV) / X); ax, ay = (X + EV), H + rise - rise * (X + EV) / X
    for i in range(n): u, v = i / n, (i + 1) / n; m.add([(e * ax * (1 - u), ay + (H + rise - ay) * u + .05 + .02, z) for z in (-W / 2 - .4, W / 2 + .4)] + [(e * ax * (1 - v), ay + (H + rise - ay) * v + .05, z) for z in (W / 2 + .4, -W / 2 - .4)], [[0, 1, 2, 3] if e > 0 else [3, 2, 1, 0]], 'fabric', '#%02x%02x%02x' % ((int(r(64, 82)),) * 3), ang=5)
    m.add([(0, H + rise, -W / 2 - .4), (e * ax, ay, -W / 2 - .4), (e * ax, ay, W / 2 + .4), (0, H + rise, W / 2 + .4)], [[0, 1, 2, 3] if e > 0 else [3, 2, 1, 0]], 'wood', '#6b675c', ang=5); m.box((e * ax, ay - .02, 0), (.05, .20, W + .8), 'wood', TRIM, .004); m.cyl((e * (ax + .07), ay + .02, -W / 2 - .4), (e * (ax + .07), ay - .03, W / 2 + .4), .06, 8, 'metal', '#8f9492')
    for s in (1, -1): m.strut((0, H + rise - .02, s * (W / 2 + .4)), (e * ax, ay - .02, s * (W / 2 + .4)), .05, .22, 'wood', TRIM)
    m.cyl((e * (ax + .05), ay, W / 2 + .1), (e * (X + .08), .2, W / 2 + .06), .045, 8, 'metal', '#8f9492')
m.box((-.9, H + rise + .2, 1.9), (.62, 2.6, .82), 'concrete', '#7a5a4c', .02); m.box((-.9, H + rise + 1.52, 1.9), (.76, .12, .96), 'concrete', '#6a5046', .02); m.lathe([(.13, 0), (.12, .3), (.10, .3)], 10, 'concrete', '#8a5a44', at=(-.9, H + rise + 1.55, 1.9))
PX = X + 2.1  # porch
m.box((X + 1.05, .36, 0), (2.1, .10, W - .6), 'wood', '#6f675a', .008); m.box((PX - .06, -.6, 0), (.10, 1.9, W - .7), 'wood', '#77705f', .004); m.add([(X, 3.45, -W / 2 + .1), (PX + .3, 2.92, -W / 2 + .1), (PX + .3, 2.92, W / 2 - .1), (X, 3.45, W / 2 - .1)], [[0, 3, 2, 1], [0, 1, 2, 3]], 'fabric', '#4a4a48', ang=5); m.box((PX, 2.78, 0), (.14, .24, W - .4), 'wood', TRIM, .008)
for z in (-W / 2 + .5, -1.35, 1.35, W / 2 - .5): m.box((PX - .02, 1.55, z), (.13, 2.3, .13), 'wood', TRIM, .012)
for a, b in ((-W / 2 + .5, -1.35), (1.35, W / 2 - .5)):
    m.box((PX - .02, 1.26, (a + b) / 2), (.07, .06, b - a), 'wood', TRIM, .006); m.box((PX - .02, .56, (a + b) / 2), (.05, .06, b - a), 'wood', TRIM, .006); [m.box((PX - .02, .91, z), (.035, .66, .035), 'wood', TRIM, 0) for z in np.arange(a + .14, b - .1, .14 if not LO else .5)]
for i in range(4): m.box((PX + .16 + i * .28, .24 - i * .18, 0), (.30, .05, 1.5), 'wood', '#6f675a', .006); m.box((PX + .16 + i * .28, .10 - i * .18, 0), (.03, .24, 1.45), 'wood', '#6a6254', 0)
m.box((X + .6, .72, -2.6), (.55, .05, 1.5), 'wood', '#5f584c', .01); [m.box((X + .6 + e * .2, .56, -2.6 + s * .6), (.05, .32, .05), 'wood', '#5f584c', 0) for e in (1, -1) for s in (1, -1)]  # a bench
m.box((-X - 1.6, 1.4, -1.2), (3.2, 2.9, 4.6), 'wood', '#a19c8c', .01); m.box((-X - 1.6, -1.4, -1.2), (3.1, 3.2, 4.5), 'concrete', STONE, .01); m.add([(-X, 3.9, -3.7), (-X - 3.5, 2.75, -3.7), (-X - 3.5, 2.75, 1.3), (-X, 3.9, 1.3)], [[0, 1, 2, 3], [0, 3, 2, 1]], 'metal', RUST, ang=5)
b = new('barn'); BW, BD = 12.5, 9.; prof = [(-BD / 2, 0), (BD / 2, 0), (BD / 2, 4.1), (BD / 2 - 1.7, 7.0), (0, 8.5), (-BD / 2 + 1.7, 7.0), (-BD / 2, 4.1)]; b.extrude(prof, BW, 'wood', '#6e4438'); b.box((0, -2, 0), (BD - .1, 4, BW - .1), 'concrete', STONE, .01)
for s in (1, -1):
    for i in range(int(BD / (.30 if not LO else 1.2))): x = -BD / 2 + .15 + i * (.30 if not LO else 1.2); top = np.interp(x, [-BD / 2, -BD / 2 + 1.7, 0, BD / 2 - 1.7, BD / 2], [4.1, 7, 8.5, 7, 4.1]); b.box((x, top / 2, s * (BW / 2 + .02)), (.05, top - .1, .03), 'wood', '#5c382e', 0)
    for i in range(int(BW / (.30 if not LO else 1.2))): b.box((s * (BD / 2 + .02), 2.05, -BW / 2 + .15 + i * (.30 if not LO else 1.2)), (.03, 4.0, .05), 'wood', '#5c382e', 0)
    for (x0, y0), (x1, y1) in (((BD / 2 + .35, 3.6), (BD / 2 - 1.7, 7.1)), ((BD / 2 - 1.7, 7.1), (0, 8.62))):
        V = [(s * x0, y0, -BW / 2 - .4), (s * x0, y0, BW / 2 + .4), (s * x1, y1, BW / 2 + .4), (s * x1, y1, -BW / 2 - .4)]; b.add(V, [[0, 1, 2, 3] if s > 0 else [3, 2, 1, 0], [3, 2, 1, 0] if s > 0 else [0, 1, 2, 3]], 'metal', '#7d6a5e', ang=5); [b.strut((s * x0, y0 + .03, z), (s * x1, y1 + .03, z), .03, .03, 'metal', '#75645a') for z in np.arange(-BW / 2 - .3, BW / 2 + .4, .75 if not LO else 3)]
b.box((BD / 2 + .06, 1.75, 0), (.07, 3.4, 3.6), 'wood', '#5a362c', .01); [b.strut((BD / 2 + .12, .15, s * 1.75), (BD / 2 + .12, 3.35, s * .05), .04, .16, 'wood', '#b5ae9c') for s in (1, -1)]; [b.box((BD / 2 + .12, y, 0), (.04, .16, 3.6), 'wood', '#b5ae9c', .004) for y in (.12, 3.38)]; b.box((BD / 2 + .05, 5.0 - .3, 0), (.05, .9, 1.1), 'wood', '#3a2620', .01)
t = new('watertank'); [t.strut((s * 1.3, -3, e * 1.3), (s * .85, 7.2, e * .85), .14, .14, 'wood', '#6a5f50') for s in (1, -1) for e in (1, -1)]
for y0, y1 in ((.4, 3.4), (3.4, 6.6)):
    f = lambda y: 1.3 - .45 * (y + 3) / 10.2
    for s in (1, -1): t.strut((s * f(y0), y0, -f(y0)), (s * f(y1), y1, f(y1)), .03, .10, 'wood', '#6a5f50'); t.strut((-f(y0), y0, s * f(y0)), (f(y1), y1, s * f(y1)), .03, .10, 'wood', '#6a5f50'); t.box((s * f(y1), y1, 0), (.10, .14, 2 * f(y1)), 'wood', '#6a5f50', 0); t.box((0, y1, s * f(y1)), (2 * f(y1), .14, .10), 'wood', '#6a5f50', 0)
t.box((0, 7.25, 0), (2.9, .10, 2.9), 'wood', '#6a5f50', .01); t.lathe([(1.28, 7.3), (1.34, 8.2), (1.28, 9.7)], 24, 'wood', '#7a6c58'); t.lathe([(1.5, 9.7), (0, 10.7)], 24, 'metal', '#6d5a4e'); [t.lathe([(1.33, y), (1.36, y + .03), (1.33, y + .06)], 24, 'metal', '#4b4744', capb=False, capt=False) for y in (7.6, 8.2, 8.8, 9.4)]
for q in L: q.bake(rays=40 if not LO else 20, dist=1.6, ground=0.)
write_glb(os.path.join(MODELS, 'rd_farm.glb.bin'), L)
