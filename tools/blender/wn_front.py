# The hospital from outside: a brick face with twenty-four windows on the fourth floor, porch, steps, and the yard before it. Run as said in wn_nkit.py
from wn_nkit import *
Z, ZG, X0, X1 = -361.4, -361.58, 20., 76.; XI = [24 + i * 2.05 for i in range(24)]; OPEN = (1, 4, 6, 9, 12, 15, 18, 21); FL_, PP = LAY['FLUE'], LAY['PIPE']; rn = np.random.default_rng(7)
B, C, Y, W = Mesh('c_brick'), Mesh('c_trim'), Mesh('c_yard'), Mesh('c_far'); holes = []; H_ = Mesh('w_porch'); NAR = (26.05, 28.1)
def gap(i, f): return f == 0 and (i in (1, 2, 4, 5) or 43.9 < XI[i] < 54.1) or f == 1 and i in (1, 2) or f == 2 and i in (1, 2)
FLOORS = [(34.2, 1.24, 1.9), (38.5, 1.24, 2.1), (42.1, 1.24, 2.0), (45.9, 1.30, 2.0), (50.25, 1.05, 1.25)]
def win(x, yc, w, h, f, i):
    y0, y1, a, b = yc - h / 2, yc + h / 2, x - w / 2, x + w / 2; holes.append((a - X0, b - X0, y0 - 31, y1 - 31)); top = f == 3; r = np.random.default_rng(i * 7 + f * 131); d = Z - ZG; dead = top and i in OPEN; ply = not top and r.random() < (.16 if f else .45)
    for o, u, v in (((a, y0, Z), (0, 0, -d), (0, h, 0)), ((b, y0, ZG), (0, 0, d), (0, h, 0)), ((a, y1, ZG), (w, 0, 0), (0, 0, d))): sheet(B, o, u, v, 'stone' if top else 'brick', STN if top else BRK, 9, at=(o[0], o[1]))
    C.b2((a - .11, y0 - .13, ZG), (b + .11, y0, Z + .11), 'stone', STN, .02); ledge(C, (a - .08, y0 - .004, ZG + .02), (b + .08, y0 - .004, ZG + .02), (0, 0, 1), 0, d + .07, .11 + .05 * r.random(), i + f * 9)
    if top:  # pale stone all round: these are the ones that count
        for s in (a - .15, b): C.b2((s, y0, Z - .01), (s + .15, y1, Z + .05), 'stone', STN, .012)
        C.b2((a - .15, y1, Z - .01), (b + .15, y1 + .24, Z + .06), 'stone', STN, .012); C.b2((a - .20, y1 + .24, Z - .01), (b + .20, y1 + .32, Z + .14), 'stone', STN, .02); C.b2((x - .11, y1 - .02, Z), (x + .11, y1 + .24, Z + .10), 'stone', STN, .015); ledge(C, (a - .19, y1 + .318, Z), (b + .19, y1 + .318, Z), (0, 0, 1), 0, .14, .07, i + 50)
    else: C.b2((a - .16, y1, Z - .01), (b + .16, y1 + .22, Z + .03), 'stone', STN, .012); C.b2((x - .10, y1 - .015, Z), (x + .10, y1 + .25, Z + .065), 'stone', STN, .012)
    if not LO and i % 3 == 0: icicles(C, (a, y0 - .12, Z + .10), (b, y0 - .12, Z + .10), 5, .30, i + f * 30)
    t = PNT if r.random() < .7 else '#a9a698'; fr = lambda p, q, c, e, z0=ZG - .01, z1=ZG + .055: C.b2((p, c, z0), (q, e, z1), 'coat', t, 0)
    if ply:
        for k in range(3): u = y0 + h * k / 3; C.b2((a + .01, u + .006, ZG - .02), (b - .01, u + h / 3 - .006, ZG + .035 + .01 * r.random()), 'wood', ('#8a7a62', '#9a8a70', '#7d705c')[int(r.integers(3))], .004)
        return
    P = CD['frost%d' % (i % 2)]; m = [.5, .012, .5, .012]; C.quad((x, yc, ZG), w, h, 'pane', m if dead else [P[2], P[1], P[0], P[3]] if (i + f) % 3 == 0 else list(P), ao=1.)
    fr(a, a + .05, y0, y1); fr(b - .05, b, y0, y1); fr(a, b, y0, y0 + .06); fr(a, b, y1 - .06, y1); my = yc + .05; fr(a, b, my - .035, my + .035, ZG, ZG + .075)
    if not dead: fr(x - .014, x + .014, y0, y1, ZG, ZG + .035); (fr(a, b, (y0 + my) / 2 - .012, (y0 + my) / 2 + .012, ZG, ZG + .035), fr(a, b, (y1 + my) / 2 - .012, (y1 + my) / 2 + .012, ZG, ZG + .035)) if top and not LO else None
    else:  # broken: teeth of glass in the frame
        for k in range(5 if not LO else 0): q = a + .06 + (w - .12) * r.random(); u = r.choice([y0 + .06, my + .035]); s = r.uniform(.08, .26); C.add([(q - .07, u, ZG + .01), (q + .08, u, ZG + .01), (q + r.uniform(-.05, .05), u + s, ZG + .01)], [[0, 1, 2]], 'coat', '#7d929c', uv=[[(0, 0), (1, 0), (.5, 1)]])
for f, (yc, w, h) in enumerate(FLOORS):
    for i, x in enumerate(XI): gap(i, f) or win(x, yc, w, h, f, i)
# brick, with a niche for the filler pipe and the open porch
nx0, nx1, ny0, ny1 = 32.62, 33.78, 31.52, 32.44; P0, P1 = 44.15, 53.85
plane(B, (X0, 31, Z), (X1 - X0, 0, 0), (0, 22.4, 0), 'brick', BRK, 1.5, holes + [(P0 - X0, P1 - X0, -1, 5.6), (nx0 - X0, nx1 - X0, ny0 - 31, ny1 - 31)], at=(X0, 31))
for s, x in ((1, X0), (-1, X1)):  # the ends of the building, and its roof line
    plane(W, (x, 31, -391) if s > 0 else (x, 31, Z), (0, 0, 29.6 * s), (0, 22.4, 0), 'brick', BRK, 2.8, at=(3, 31))
    for yc, w, h in FLOORS:
        for k in range(6): z = -365 - k * 4.1; W.b2((x - s * .02 - .05, yc - h / 2 - .1, z - w / 2 - .1), (x - s * .02 + .05, yc + h / 2 + .2, z + w / 2 + .1), 'stone', STN, 0); W.quad((x - s * .08, yc, z), w, h, 'pane', list(CD['frost%d' % (k % 2)]), (0, -P2 * s, 0), ao=1.)
# stone: plinth, courses, quoins, cornice
def course(y0, y1, d, a=X0, b=X1, bev=.02, snow=.12, seed=1, step=1.9):
    for p, q in ((a, b),): n = max(1, int((q - p) / step)) if not LO else 1; [C.b2((p + (q - p) * k / n + .002, y0, Z - .02), (p + (q - p) * (k + 1) / n - .002, y1, Z + d), 'stone', STN, bev) for k in range(n)]
    snow and ledge(C, (a, y1 - .003, Z), (b, y1 - .003, Z), (0, 0, 1), 0, d, snow, seed, .5)
for a, b in ((X0 - .06, 26.3), (28.1, nx0 - .14), (nx1 + .14, P0 - .35), (P1 + .35, X1 + .06)):
    plane(C, (a, 30.6, Z + .10), (b - a, 0, 0), (0, 1.55, 0), 'stone', '#d2ccc0', 1.2, at=(a, 30.6)); C.b2((a, 32.15, Z - .02), (b, 32.30, Z + .13), 'stone', STN, .03); ledge(C, (a, 32.297, Z), (b, 32.297, Z), (0, 0, 1), 0, .12, .10, 3, .5)
    for e, s in ((a, 1), (b, -1)): plane(C, (e, 30.6, Z) if s < 0 else (e, 30.6, Z + .1), (0, 0, .1 * -s * -1 if s < 0 else -.1), (0, 1.55, 0), 'stone', '#d2ccc0', 9)
course(36.55, 36.95, .09, X0 - .05, 43.8, seed=11); course(36.55, 36.95, .09, 54.2, X1 + .05, seed=12); course(44.42, 44.66, .13, X0 - .05, 26.6, seed=13); course(44.42, 44.66, .13, 27.55, X1 + .05, seed=14); course(48.05, 48.35, .10, X0 - .05, 26.6, seed=15); course(48.05, 48.35, .10, 27.55, X1 + .05, seed=16)
course(52.1, 52.4, .16, X0 - .1, 26.6, snow=0); course(52.1, 52.4, .16, 27.55, X1 + .1, snow=0); course(52.66, 52.86, .50, X0 - .4, 26.6, seed=17, snow=.26, bev=.05); course(52.66, 52.86, .50, 27.55, X1 + .4, seed=18, snow=.26, bev=.05)
for x in np.arange(X0 + .1, X1, .52 if not LO else 1.04): 26.4 < x < 27.7 or C.b2((x, 52.4, Z), (x + .24, 52.66, Z + .34), 'stone', STN, .012)
for x in (X0 + .02, X1 - .02):
    for k in range(28 if not LO else 14): d = .78 / (1 if not LO else .5); y = 32.35 + k * d; w = .62 if k % 2 else .42; y + d < 52.1 and C.b2((x - .06 if x < 30 else x - w, y, Z - .1), (x + w if x < 30 else x + .06, y + d - .02, Z + .045), 'stone', STN, .015)
for x in (43.86, 54.14):
    for k in range(20 if not LO else 10): d = .78 / (1 if not LO else .5); y = 36.98 + k * d; w = .32 if k % 2 else .24; y + d < 52.1 and not 44.3 < y + d / 2 < 44.75 and C.b2((x - w * .8, y, Z - .1), (x + w * .8, y + d - .02, Z + .05), 'stone', STN, .015)
plane(C, (X0, 52.86, Z), (X1 - X0, 0, 0), (0, 1.2, 0), 'brick', BRK, 2.4, at=(0, 52.86)); C.b2((X0 - .08, 54.02, Z - .42), (X1 + .08, 54.22, Z + .10), 'stone', STN, .03); ledge(C, (X0 - .08, 54.217, Z - .42), (X1 + .08, 54.217, Z - .42), (0, 0, 1), 0, .52, .34, 21, .6)
# the middle: a stone tablet over the cornice
for y0, y1, h, d in ((52.86, 54.2, 4.6, .14), (54.2, 54.42, 4.8, .26), (54.42, 55.5, 3.2, .12), (55.5, 55.72, 3.5, .26)): C.b2((49 - h, y0, Z - .45), (49 + h, y1, Z + d), 'stone', STN, .03)
ledge(C, (45.7, 55.717, Z - .45), (52.3, 55.717, Z - .45), (0, 0, 1), 0, .68, .30, 5, .4); [ledge(C, (a, 54.417, Z - .4), (b, 54.417, Z - .4), (0, 0, 1), 0, .62, .24, 6, .4) for a, b in ((44.3, 45.7), (52.3, 53.7))]; cd(C, (49, 54.96, Z + .124), 3.2, 't_year')
if not LO: [icicles(C, (a, 52.67, Z + .47), (b, 52.67, Z + .47), int((b - a) * 2.6), .75, int(a)) for a, b in ((20, 26.5), (28, 38), (38, 48), (48, 58), (58, 68), (68, 76))]
else: icicles(C, (28, 52.67, Z + .47), (76, 52.67, Z + .47), 60, .8, 3)
# porch: entablature with the name, two half columns, stone cheeks, back wall, five steps
C.b2((43.75, 35.55, Z - .02), (54.25, 35.80, Z + .20), 'stone', STN, .025); C.b2((43.8, 35.80, Z - .02), (54.2, 36.62, Z + .12), 'stone', STN, .01); C.b2((43.55, 36.62, Z - .02), (54.45, 36.95, Z + .42), 'stone', STN, .05); ledge(C, (43.55, 36.947, Z), (54.45, 36.947, Z), (0, 0, 1), 0, .42, .30, 8, .35); cd(C, (49, 36.21, Z + .125), 8.0, 't_name')
icicles(C, (43.7, 36.63, Z + .38), (54.3, 36.63, Z + .38), 34, .55, 9)
for x in (43.98, 54.02): C.lathe([(.36, 30.7), (.36, 31.25), (.31, 31.32), (.33, 31.42), (.27, 31.5), (.265, 33.), (.235, 35.05), (.27, 35.10), (.25, 35.2), (.33, 35.38), (.36, 35.42), (.36, 35.56)], 26, 'stone', STN, (x, 0, Z + .05)); skirt(C, rect(x, Z + .1, .3, .3), .45, .30, int(x))
for s, x in ((1, P0 + .30), (-1, P1 - .30)): plane(H_, (x, 31, Z) if s > 0 else (x, 31, -363.4), (0, 0, -2.0 * s), (0, 4.6, 0), 'stone', STN, .8, at=(x, 31)); H_.b2((x - .36 * (s > 0), 31, Z - .3), (x + .36 * (s < 0), 35.6, Z + .02), 'stone', STN, .02)
plane(H_, (P0, 32, -363.4), (P1 - P0, 0, 0), (0, 3.6, 0), 'stone', STN, .8, [(47.8 - P0, 50.2 - P0, -.1, 2.4)], at=(P0, 32)); plane(H_, (P0, 35.6, -363.4), (P1 - P0, 0, 0), (0, 0, 2.0), 'plaster', '#b9b4a8', 1.)
for a, b, y0, y1 in ((47.62, 47.80, 32, 34.4), (50.2, 50.38, 32, 34.4), (47.55, 50.45, 34.4, 34.62), (47.5, 50.5, 35.28, 35.42)): H_.b2((a, y0, -363.45), (b, y1, -363.28), 'stone', '#dcd6ca', .02)
H_.quad((49, 34.95, -363.385), 2.6, .62, 'pane', list(CD['frost0']), ao=.8); [H_.b2((x - .02, 34.62, -363.4), (x + .02, 35.28, -363.34), 'coat', IRN, 0) for x in (47.72, 48.36, 49, 49.64, 50.28)]
for s, z0, z1 in ((1, -363.45, -363.82), (-1, -363.82, -363.45)): x = 47.8 if s > 0 else 50.2; plane(H_, (x, 32, z0), (0, 0, z1 - z0), (0, 2.4, 0), 'stone', STN, .6)
plane(H_, (47.8, 34.4, -363.45), (2.4, 0, 0), (0, 0, -.37), 'stone', STN, .6) if 0 else H_.b2((47.8, 34.4, -363.8), (50.2, 34.5, -363.42), 'stone', STN, 0)
S_ = Mesh('g_steps'); x0, x1 = 44.45, 53.55
for k in range(5): z = Z - .4 * k; y = 31 + .2 * k; n = 5 if not LO else 1; [S_.b2((x0 + (x1 - x0) * j / n + .003, y - .3, z - .46), (x0 + (x1 - x0) * (j + 1) / n - .003, y + .2, z + .03), 'fstone', ('#cfc9bc', '#c4beb2', '#d6d0c4')[(j + k) % 3], .018) for j in range(n)]
plane(S_, (x0, 32.0, -363.4), (x1 - x0, 0, 0), (0, 0, -.45), 'fstone', '#c9c3b6', .7)
for a, b, sd in ((44.5, 46.2, 1), (51.9, 53.5, 2)):  # what the wind left on the steps, except where feet go
    for k in range(5): z = Z - .4 * k; w = (b - a) * (1 - .10 * k); p, q = (a, a + w) if sd == 1 else (b - w, b); ledge(H_, (p, 31.198 + .2 * k, z - .40), (q, 31.198 + .2 * k, z - .40), (0, 0, 1), 0, .38, .13 - .012 * k, k * 3 + sd, .25)
cd(H_, (47.2, 32.006, -363.0), 1.3, 'snowp', (-P2, 0, 0)); cd(H_, (51.2, 32.006, -363.15), 1.5, 'snowp', (-P2, 0, 2.)); [cd(H_, (48.4 + k * .5, 31.205 + .2 * k, Z - .4 * k - .16), .9, 'snowp', (-P2, 0, k * 1.7), .36) for k in range(5)]
for x in (44.85, 53.15):  # hand rails with hoar on them
    P = [(x, 32.0, Z + .35), (x, 33.02, -363.15), (x, 33.02, -363.35)]; H_.tube(P, .024, 8, 'coat', IRN); H_.tube([np.array(p) + (0, .022, 0) for p in P], .017, 6, 'snow', SNW); [H_.cyl((x, 30.9 + max(0, -(z - Z)) * .5 + .2, z), (x, 32.0 + (Z + .35 - z) * (1.02 / 2.1), z), .018, 7, 'coat', IRN) for z in (Z + .3, Z - .8, Z - 1.75)]
l = light('doorL')['p']  # lantern in the porch
H_.cyl((l[0], l[1] + .30, l[2]), (l[0], 35.6, l[2]), .012, 6, 'coat', IRN); H_.lathe([(.02, .34), (.09, .30), (.19, .17), (.20, .15)][::-1], 6, 'coat', IRN, l); H_.lathe([(.05, -.24), (.13, -.20), (.13, -.18)], 6, 'coat', IRN, l); lampof(H_, 'w0', lambda q: q.lathe([(.12, -.18), (.175, .14)], 6, 'coat', '#ffffff', l), '#ffe2b8'); [H_.strut((l[0] + .125 * np.cos(a), l[1] - .19, l[2] + .125 * np.sin(a)), (l[0] + .185 * np.cos(a), l[1] + .16, l[2] + .185 * np.sin(a)), .014, .014, 'coat', IRN) for a in np.arange(6) * np.pi / 3]
r_ = CD['brass']; H_.b2((46.15, 33.0, -363.41), (47.25, 33.57, -363.37), 'steel', '#8f6d34', .006); cd(H_, (46.7, 33.285, -363.367), 1.08, 'brass')
# chimney: a warm wide foot with an iron lid on its shoulder, a stack that goes up between two windows
fx = FL_['x']; F0, F1 = fx - .9, fx + .9
Y.b2((F0, 30.6, Z - .05), (F1, 32.72, -359.8), 'brick', '#c9b6ae', .02); Y.b2((F0 - .06, 32.72, Z - .05), (F1 + .06, 32.88, -359.74), 'stone', STN, .025)
def stack(a, b, y0, y1, d, mat='brick', t='#c9b6ae', bev=.01): Y.b2((a, y0, Z - .05), (b, y1, Z + d), mat, t, bev)
stack(fx - .72, fx - .42, 32.88, 33.8, .44); stack(fx + .42, fx + .72, 32.88, 33.8, .44); stack(fx - .42, fx + .42, 32.88, 33.8, .06, 'coat', '#0c0b0a'); stack(fx - .72, fx + .72, 33.8, 39.6, .44); Y.b2((fx - .5, 33.72, Z), (fx + .5, 33.88, Z + .47), 'stone', STN, .015); cx = 27.075
for k in range(6): stack(cx - .37 - (.35 - .06 * k) * .8, cx + .37 + (.45 - .075 * k), 39.6 + k * .16, 39.76 + k * .16, .44)
stack(cx - .37, cx + .37, 40.5, 56.4, .44); [Y.b2((cx - .37 - d, y, Z - .1 - d), (cx + .37 + d, y + .14, Z + .44 + d), m, STN if m == 'stone' else '#c9b6ae', .01) for y, d, m in ((44.4, .04, 'stone'), (55.5, .05, 'brick'), (55.64, .10, 'brick'), (55.78, .16, 'stone'))]; Y.lathe([(.20, 56.4), (.22, 56.6), (.19, 57.2), (.23, 57.25), (.23, 57.35), (.18, 57.35)], 14, 'coat', '#8a5a44', (cx, 0, Z + .15)); ledge(Y, (cx - .37, 56.4, Z), (cx + .37, 56.4, Z), (0, 0, 1), 0, .42, .16, 2)
for y in (35.4, 37.6): Y.b2((fx - .74, y, Z + .3), (fx + .74, y + .05, Z + .455), 'steel', '#5a4a40', .004)
[cd(Y, (fx + s * .2, 33.45 + k, Z + .443), 1.2, 'soot', (0, 0, k)) for k, s in ((1.0, 1),)]
b_ = [(fx - .42, 32.895, -360.98), (fx + .42, 32.895, -360.98)]; Y.b2((fx - .44, 32.86, -361.0), (fx + .44, 32.905, -360.20), 'steel', '#4a4642', .008); [Y.cyl((fx + s * .28 - .07, 32.93, -360.95), (fx + s * .28 + .07, 32.93, -360.95), .022, 9, 'steel', '#4a4642') for s in (-1, 1)]
[ledge(Y, (a, 32.877, z0), (b, 32.877, z0), (0, 0, 1), 0, d, .09, 4) for a, b, z0, d in ((F0, fx - .5, -361.0, 1.2), (fx + .5, F1, -361.0, 1.2))]; skirt(Y, [(F0, Z), (F0, -359.8), (F1, -359.8), (F1, Z)], .3, .10, 5)
Y.lathe([(.30, 0), (.34, .02), (.34, .05), (.30, .07)], 18, 'steel', '#4a4642', (fx, 31.9, -359.79), (P2, 0, 0)); Y.strut((fx - .2, 31.9, -359.74), (fx + .2, 31.9, -359.74), .05, .03, 'steel', '#5a5650')
# filler pipe in its niche
p, q, c, d = nx0, nx1, ny0, ny1; zb = -362.02
for o, u, v in (((p, c, Z), (0, 0, zb - Z), (0, d - c, 0)), ((q, c, zb), (0, 0, Z - zb), (0, d - c, 0)), ((p, d, zb), (q - p, 0, 0), (0, 0, Z - zb)), ((p, c, Z), (q - p, 0, 0), (0, 0, zb - Z)), ((p, c, zb), (q - p, 0, 0), (0, d - c, 0))): plane(Y, o, u, v, 'stone', '#b8b0a4', .25)
for a, b, e, g in ((p - .10, p, c - .10, d + .10), (q, q + .10, c - .10, d + .10), (p, q, d, d + .10), (p, q, c - .10, c)): Y.b2((a, e, Z - .02), (b, g, Z + .13), 'steel', '#4d4a44', .01)
y_, z_ = PP['y'], PP['z']; Y.cyl((p, y_, z_), (q, y_, z_), .046, 14, 'steel', '#7a5a42'); [Y.cyl((x, y_, z_), (x + .05, y_, z_), .078, 14, 'steel', '#6a5040', .005) for x in (p + .09, q - .15)]; [Y.cyl((x + .028, y_ + .062 * np.cos(a), z_ + .062 * np.sin(a)), (x + .062, y_ + .062 * np.cos(a), z_ + .062 * np.sin(a)), .008, 6, 'steel', '#8c7a68') for x in (p + .09, q - .15) for a in np.arange(6) * 1.047]
Y.tube([(p + .22, y_, z_), (p + .22, y_ + .20, z_ + .02), (p + .22, y_ + .24, z_ + .18)], .04, 10, 'steel', '#7a5a42'); Y.lathe([(.055, 0), (.06, .02), (.06, .05), (.03, .06)], 12, 'steel', '#b08a4a', (p + .22, y_ + .24, z_ + .18), (P2, 0, 0)); [Y.tube([(33.05 + k * .10, y_ - .05, z_ + .01), (33.04 + k * .10, y_ - .14 - .05 * (k % 2), z_ + .02), (33.05 + k * .10, y_ - .26 - .06 * (k % 3), z_ + .02)], .014 + .006 * (k % 2), 6, 'ice', '#dcebf2') for k in range(5)]
Q = Mesh('d'); Q.b2((0, 0, -.012), (1.16, .92, .012), 'steel', '#5b5a50', .006); Q.b2((.05, .05, .010), (1.11, .87, .020), 'coat', '#5d6a5c', .006); cd(Q, (.58, .60, .024), .62, 'fill'); cd(Q, (.6, .3, .023), .3, 'rust', (0, 0, 0)); Q.strut((1.02, .38, .03), (1.02, .54, .03), .03, .03, 'steel', '#8c8a80'); [Q.cyl((0, y, 0), (0, y + .12, 0), .02, 8, 'steel', '#4d4a44') for y in (.1, .7)]; Y.merge(Q, (q + .06, c, Z + .15), -.42); ledge(Y, (p - .1, d + .097, Z), (q + .1, d + .097, Z), (0, 0, 1), 0, .13, .08, 3)
cd(Y, ((p + q) / 2, 31.36, Z + .108), 1.0, 'rust', (0, 0, 0), .6)
# grating with round glass, warm from below: the snow keeps off it
gx, gz = LAY['GRID']['x'], LAY['GRID']['z'] + .72; gt = 31.09; Y.b2((gx - .92, 30.7, gz - .62), (gx + .92, gt, gz + .62), 'steel', '#4a4742', .02); Y.b2((gx - 1.06, 30.7, gz - .76), (gx + 1.06, gt - .035, gz + .76), 'stone', '#8f887c', .025)
for i in range(9):
    for j in range(6):
        x, z = gx - .80 + i * .2, gz - .5 + j * .2; Y.lathe([(.088, .0), (.088, .010), (.074, .010)], 12 if not LO else 6, 'steel', '#5a5750', (x, gt - .002, z), capb=False, capt=False); lampof(Y, 'plant', lambda q: q.lathe([(.074, .002), (.05, .012), (.001, .016)], 12 if not LO else 6, 'coat', '#ffffff', (x, gt - .002, z), capb=False), ('#ffcf96', '#ffc07c', '#e8a868', '#ffd6a4')[int(rn.integers(4))])
cd(Y, (gx, gt - .030, gz), 2.7, 'damp', (-P2, 0, 0), 2.2) if 'damp' in CD else None; skirt(Y, rect(gx, gz, 1.18, .88), .42, .12, 9)
# yard walls, gate posts and gates
def ywall(x0, x1, z0, z1):
    al = x1 - x0 > z1 - z0; y0 = 30.4; L_ = (x1 - x0) if al else (z1 - z0); n = max(1, round(L_ / 3.8)); T = 33.62
    for s in (1, -1):
        if al: plane(Y, (x0, y0, z1) if s > 0 else (x1, y0, z0), (s * L_, 0, 0), (0, T - y0, 0), 'brick', '#c4b2aa', 2., at=(x0, y0))
        else: plane(Y, (x1, y0, z1) if s > 0 else (x0, y0, z0), (0, 0, -s * L_), (0, T - y0, 0), 'brick', '#c4b2aa', 2., at=(z0, y0))
    for k in range(n): a, b = k / n * L_, (k + 1) / n * L_; Y.b2((x0 + a + .004, T, z0 - .06) if al else (x0 - .06, T, z0 + a + .004), (x0 + b - .004, T + .17, z1 + .06) if al else (x1 + .06, T + .17, z0 + b - .004), 'stone', '#cbc4b6', .025)
    A, B_, N_ = ((x0, T + .167, z0 - .06), (x1, T + .167, z0 - .06), (0, 0, 1)) if al else ((x0 - .06, T + .167, z0), (x0 - .06, T + .167, z1), (1, 0, 0)); ledge(Y, A, B_, N_, 0, .82, .34, x0 + z0, .45)
    for s in (1, -1):  # drifts against both sides; the wind comes from the north-west
        a, b = ((x0, z1) if s > 0 else (x0, z0), (x1, z1) if s > 0 else (x1, z0)) if al else ((x1, z0) if s > 0 else (x0, z0), (x1, z1) if s > 0 else (x0, z1)); n_ = (0, s) if al else (s, 0); k = max(3, int(L_ / 1.1 / (2 if LO else 1))); G = []
        for r, u in ((0, 1.), (.22, .80), (.5, .34), (.8, .08), (1.15, -.55)): row = []; G.append(row); [row.append((lambda px, pz, v: (px, float(gy(px, pz)) + (.42 if s > 0 else .8) * u * v, pz))(a[0] + (b[0] - a[0]) * i / k + n_[0] * r * (1.0 + .7 * float(fb(i * .5, x0 * .3 + s))), a[1] + (b[1] - a[1]) * i / k + n_[1] * r * (1.0 + .7 * float(fb(i * .5, x0 * .3 + s))), .4 + .9 * float(fb(i * .45 + z0, x0 + s * 3.))) ) for i in range(k + 1)]
        (z0 < -331.5 and al and s < 0) or grid(Y, G, 'snow', SNW, (0, 1, 0), ang=80)
for a in ((21.6, 45, -331.35, -330.65), (51, 74.4, -331.35, -330.65), (21.25, 21.95, -361.3, -331.35), (74.05, 74.75, -361.3, -331.35)): ywall(*a)
for i, (gx_, gz_) in enumerate(((44.6, -331), (51.4, -331))):
    Y.b2((gx_ - .45, 30.4, gz_ - .45), (gx_ + .45, 34.3, gz_ + .45), 'brick', '#c9b6ae', .015); [Y.b2((gx_ - w, y, gz_ - w), (gx_ + w, y + h, gz_ + w), 'stone', STN, .03) for w, y, h in ((.52, 30.5, .95), (.50, 33.2, .14), (.54, 34.3, .12), (.62, 34.42, .16), (.40, 34.58, .10))]
    flatcap(Y, gx_ - .60, gx_ + .60, gz_ - .60, gz_ + .60, 34.57, .16, step=.2, seed=i); skirt(Y, rect(gx_, gz_, .5, .5), .5, .36, i)
    Y.lathe([(.12, 0), (.09, .04), (.035, .08), (.03, .20), (.10, .24), (.13, .27)], 12, 'coat', IRN, (gx_, 34.68, gz_)); g = (gx_, 35.2, gz_); Y.lathe([(.235, .19), (.21, .23), (.10, .34), (.03, .38), (.02, .44)], 8, 'coat', IRN, g); [Y.strut((gx_ + .135 * np.cos(a), 34.95, gz_ + .135 * np.sin(a)), (gx_ + .215 * np.cos(a), 35.40, gz_ + .215 * np.sin(a)), .018, .018, 'coat', IRN) for a in np.arange(8) * np.pi / 4]
    glass = lambda q: q.lathe([(.125, -.25), (.205, .19)], 8, 'coat', '#ffffff', g); lampof(Y, 'w1', glass, '#ffe0b4') if i == 0 else glass(type('q', (), {'lathe': lambda s, *a, **k: Y.lathe(a[0], a[1], 'ice', '#c8d6dc', *a[4:], **k)})()); Y.lathe([(.23, .20), (.19, .30), (.09, .40), (.02, .43)], 10, 'snow', SNW, g)
for s, x, yaw in ((1, 45.02, 1.80), (-1, 50.98, -1.80)): scan(Y, 'large_iron_gate', (x + s * 1.475 * np.cos(yaw), 31.02, -331 - 1.475 * np.sin(abs(yaw)) * 1.), (0, yaw, 0), 1., 5200, tint='#8d9092', mid=True, gain=.8)
# low walls that are benches in summer, under snow
for b in boxes('hwall', 31.4)[:]:
    if b['z'] > -335: continue
    Q = Mesh('w'); h, w, t = .62, b['hx'], b['hz']; Q.b2((-w, -.5, -t + .05), (w, h - .1, t - .05), 'brick', '#c4b2aa', .02); Q.b2((-w - .04, h - .1, -t - .02), (w + .04, h + .04, t + .02), 'stone', STN, .035); cap(Q, -w - .04, w + .04, -t - .02, t + .02, lambda x, z: np.zeros_like(x) + h + .03, .30, step=.22, seed=int(b['x'])); Y.merge(Q, (b['x'], 31.0, b['z']), b['yaw']); skirt(Y, rect(b['x'], b['z'], w, t, b['yaw']), .7, .42, int(b['x']))
# fountain, stopped in the middle of something: a bowl on a foot, ice over both rims
x, z = 48., -345.; n = 40 if not LO else 18
Y.lathe([(1.72, -.5), (1.72, .08), (1.80, .12), (1.80, .20), (1.70, .28), (1.68, .62), (1.80, .72), (1.80, .84), (1.72, .90), (1.52, .90), (1.48, .84), (1.46, .50)], n, 'stone', STN, (x, 31, z), capt=False, capb=False); Y.lathe([(1.5, .66), (1.1, .76), (.7, .82), (.4, .95), (.2, 1.1)], n, 'snow', SNW, (x, 31, z), capb=False, capt=False)
Y.lathe([(.42, .5), (.40, .85), (.28, .95), (.20, 1.15), (.17, 1.45), (.24, 1.60), (.36, 1.66), (.80, 1.84), (.98, 1.98), (1.0, 2.06), (.92, 2.08), (.7, 2.0)], n - 10, 'stone', STN, (x, 31, z), capb=False); Y.lathe([(.95, 2.05), (.90, 2.20), (.66, 2.34), (.3, 2.42), (.16, 2.45)], n - 10, 'snow', SNW, (x, 31, z), capb=False, capt=False); Y.lathe([(.14, 2.3), (.11, 2.6), (.16, 2.72), (.22, 2.78), (.10, 2.86), (.05, 3.0), (.09, 3.06), (.02, 3.14)], 14, 'stone', STN, (x, 31, z)); Y.lathe([(.21, 2.79), (.15, 2.90), (.05, 2.93)], 12, 'snow', SNW, (x, 31, z), capb=False)
Y.lathe([(1.80, .84), (1.84, .92), (1.72, 1.02), (1.55, .98), (1.46, .86)], n, 'snow', SNW, (x, 31, z), capb=False, capt=False)
for k, a in enumerate(np.arange(22 if not LO else 9) * 6.2832 / (22 if not LO else 9) + .1): q = .45 + .55 * float(h2(k * 1.3, 2.)); r = .97; Y.lathe([(.004, -q), (.03, -q * .6), (.05, -.05), (.06, .03)], 6, 'ice', '#dcebf2', (x + r * np.cos(a), 33.0, z + r * np.sin(a)), capt=False)
skirt(Y, [(x + 1.76 * np.cos(a), z + 1.76 * np.sin(a)) for a in np.arange(16) * .3927][::-1], .8, .34, 3)
# ambulance that ran out of road eleven years ago
V = Mesh('v'); T_, RD_ = '#c9ccc8', '#a63a2c'
V.extrude([(-2.62, .42), (2.55, .42), (2.62, .62), (2.60, 1.02), (2.36, 1.14), (1.66, 1.26), (1.02, 1.98), (.86, 2.04), (.80, 2.36), (-2.55, 2.36), (-2.64, 2.28)], 1.92, 'coat', T_, (0, 0, 0), (0, P2, 0), b=.045)
for s in (-1, 1):
    V.b2((s * .962 - .004, .95, -.7), (s * .962 + .004, 1.12, 2.6), 'coat', RD_, 0); V.extrude([(1.44, 1.26), (.98, 1.84), (.40, 1.84), (.40, 1.26)], .008, 'coat', '#0f1417', (s * .965, 0, 0), (0, P2, 0)); V.b2((s * .965 - .005, 1.40, .55), (s * .965 + .005, 1.95, 1.5), 'coat', '#10161a', 0)
    for z in (-1.62, 1.62): V.cyl((s * .97 - .02 * s, .36, z), (s * .72, .36, z), .40, 20, 'coat', '#0a0b0c'); V.cyl((s * .99, .33, z), (s * .74, .33, z), .33, 20, 'coat', '#17181a', .03); V.cyl((s * 1.0, .33, z), (s * .9, .33, z), .19, 16, 'steel', '#8c9296', .01)
    V.b2((s * .80 - .14, .74, -2.645), (s * .80 + .14, .90, -2.60), 'coat', '#c8ccc4', .01); V.b2((s * .90 - .05, 1.15, 2.63), (s * .90 + .05, 1.7, 2.66), 'coat', '#6a1a14', .01); V.strut((s * .97, 1.32, -1.35), (s * 1.12, 1.42, -1.30), .03, .03, 'coat', '#17181a'); V.box((s * 1.13, 1.45, -1.30), (.05, .26, .16), 'coat', '#17181a', .02)
V.add([(-.86, 1.27, -1.665), (.86, 1.27, -1.665), (.80, 1.96, -1.035), (-.80, 1.96, -1.035)][::-1], [[0, 1, 2, 3]], 'coat', '#0e1316', at=(0, .004, -.012), uv=[[(0, 0), (1, 0), (1, 1), (0, 1)]]); V.b2((-.9, .40, -2.70), (.9, .62, -2.58), 'steel', '#5a5e60', .02); V.b2((-.62, .70, -2.64), (.62, .92, -2.60), 'coat', '#1b1d1f', .01); V.b2((-.95, .38, 2.55), (.95, .56, 2.72), 'steel', '#5a5e60', .02); V.b2((-.012, .62, 2.62), (.012, 2.3, 2.64), 'coat', '#17181a', 0); V.b2((-.72, 2.36, -.72), (.72, 2.52, -.44), 'coat', '#8a2a20', .04)
for k, (z, y, s) in enumerate(((-2.2, .8, .7), (1.7, .9, .9), (.2, .7, .8))): [cd(V, (e * .968, y, z), s, 'rust', (0, e * P2, 0), .7) for e in (-1, 1)]
[cd(V, (e * .969, 1.55, 2.02), .62, 'blob', (0, e * P2, 0)) for e in ()]; [V.b2((e * .966 - .004, y - .045, 2.05 - w), (e * .966 + .004, y + .045, 2.05 + w), 'coat', '#2f5f8c', 0) for e in (-1, 1) for y, w in ((1.66, .24),)]; [V.b2((e * .966 - .004, 1.42, 2.005), (e * .966 + .004, 1.90, 2.095), 'coat', '#2f5f8c', 0) for e in (-1, 1)]; cap(V, -.98, .98, -.95, 2.66, lambda x, z: np.zeros_like(x) + 2.35, .30, step=.24, seed=3); cap(V, -.95, .95, -2.62, -1.62, lambda x, z: 1.06 + (z + 2.62) * .20, .26, step=.2, seed=4); cap(V, -.86, .86, -1.72, -1.0, lambda x, z: 1.25 + np.clip(z + 1.68, 0, 1) * 1.12, .12, step=.2, seed=5)
vb = next(b for b in boxes('van10') if b['z'] < -330); Y.merge(V, (vb['x'], 30.88, vb['z']), vb['yaw']); skirt(Y, rect(vb['x'], vb['z'], .95, 2.62, vb['yaw']), .75, .62, 6)
# down pipes, frozen where they burst; a sign; a dead shrub or two by the wall
for x in (22.9, 37.35 - .02, 60.0, 74.2):
    if abs(x - 37.33) < .1: x = 35.27
    Y.b2((x - .16, 51.7, Z), (x + .16, 52.08, Z + .26), 'steel', '#5c6460', .02); Y.cyl((x, 31.5, Z + .12), (x, 51.7, Z + .12), .055, 9, 'coat', '#5c6460'); [Y.b2((x - .09, y, Z), (x + .09, y + .05, Z + .18), 'coat', '#4a504c', 0) for y in np.arange(33, 51, 3.0)]; Y.tube([(x, 31.55, Z + .12), (x, 31.42, Z + .14), (x, 31.34, Z + .3)], .055, 9, 'coat', '#5c6460'); Y.lathe([(.26, -.1), (.20, .08), (.11, .24), (.07, .34)], 9, 'ice', '#dcebf2', (x, 31.0, Z + .30), capt=False)
if not LO: [scan(Y, 'metal_trash_can', (x, 30.98, z), (0, a, 0), 1., 1400, mid=True) for x, z, a in ((39.8, -360.7, .4), (40.5, -360.55, 2.))]; [Y.lathe([(.27, 0), (.24, .10), (.12, .17), (.02, .19)], 14, 'snow', SNW, (x, 31.64, z)) for x, z in ((39.8, -360.7), (40.5, -360.55))]
for a, b in ((20, F0), (F1, 32.4), (38.2, 43.6), (54.6, 76)): bank(Y, (a, 0, Z + .1), (b, 0, Z + .1), (0, 0, 1), 1.0, .42, seed=int(a)) if 0 else skirt(Y, [(a, Z + .02), (a, Z + .12), (b, Z + .12), (b, Z + .02)], .7, .5, int(a))
for M in (B, C, Y, W, S_, H_): M.bake(rays=22 if not LO else 14, dist=1.5, ground=None, floor=.25)
out('front', [B, C, S_, H_, Y, W], cell=dict(c_yard=.03, c_trim=0, g_steps=0))
