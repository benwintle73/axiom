# Up the wooden stair: a passage, a room somebody lives in, a kitchen for three. Built on a floor at 0 and lifted by 4 at the end.
from ev_nkit import *
S = []; r = lines_(72)
def begin(n): M = Mesh(n); S.append(M); return M
OAK, WHP, DW, CREAM, GRN, SKT = '#b98a58', '#e4e0d2', '#6a4a30', '#e2d8bc', '#a9b8a0', '#dcd6c4'; T = 2.7
def skirt(M, sd, pl, a, b, gaps=(), h=.13, t=SKT):
    c = a
    for p, q in sorted(gaps) + [(b, b)]: p > c + .02 and (onwall(M, sd, pl, c, p, 0, h, 0, .018, 'wood', t, .004), onwall(M, sd, pl, c, p, 0, .02, .018, .032, 'wood', t, .004)); c = q
def reveal(M, x0, x1, h, z0, z1, t): sheet(M, (x0, 0, z1), (0, 0, z0 - z1), (0, h, 0), 'wood', t, .5); sheet(M, (x1, 0, z0), (0, 0, z1 - z0), (0, h, 0), 'wood', t, .5); sheet(M, (x0, h, z0), (x1 - x0, 0, 0), (0, 0, z1 - z0), 'wood', t, .5)
# ================================================================ stair, white boards, for one person. Its heights: floor of the hall is -4
M = begin('stair'); steps(M, 118.8, 121.2, -60., -68., 20, -4, 0, 'wood', '#e0dccf'); fl(M, 118.8, 121.2, -60., -59.7, -4, 'froom', '#d8d2c2', .5)
for i in range(20): z, y = -60 - .4 * i, -4 + .2 * (i + 1); M.b2((118.8, y - .035, z - .02), (121.2, y + .002, z + .028), 'wood', '#cfc8b6', .008); dec(M, (120 + r.normal(0, .06), y, z - .18), .62, .30, 'damp', 'u', r.uniform(-.2, .2), .004, '#8a7a5e')
for x, s, sd in ((118.8, 1, 'w'), (121.2, -1, 'e')):
    a, b = -68.0, -59.7; wall(M, sd, x, a, b, 2.8, [], 'boards', '#e6e2d6', -4, .1, 1.0, reveal=False); M.strut((x + s * .012, -3.72, -60.0), (x + s * .012, .28, -68.0), .024, .24, 'wood', '#dcd7c9', .004)
    M.strut((x + s * .07, -3.10, -60.1), (x + s * .07, .85, -68.0), .045, .055, 'wood', '#a9835a', .018); [M.tube([(x + s * .07, -3.12 - (z + 60.1) * .5, z), (x + s * .05, -3.19 - (z + 60.1) * .5, z), (x, -3.19 - (z + 60.1) * .5, z)], .008, 6, 'steel', '#a89468') for z in (-60.8, -62.8, -64.8, -66.8)]
sheet(M, (118.8, -1.5 + .1, -59.7), (2.4, 0, 0), (0, 4.15, -8.3), 'boards', '#e2ded1', 1.0); q_ = M.parts['boards']; q_[:] = [(t[0][::-1], -t[1][::-1], t[2][::-1], *t[3:]) if abs(t[1][0][1]) > .4 and t[1][0][1] > 0 else t for t in q_]
frame4(M, 118.8, 121.2, -4, -1.5, -59.72, .10, .025, 'wood', '#e6e2d6', .006); M.lathe([(.05, 0), (.10, .03), (.085, .10), (.03, .12)], 18, 'steel', '#c0a868', (120, 1.60, -64.5), (0, 0, 0)); M.sw((120, 1.585, -64.5), (.12, .02, .12), 'warm', 'lampE', b=.006); M.bake(16 if not LO else 8, 1.3, None, .32)
# ================================================================ passage
M = begin('passage'); xa, xb, za, zb = 105.1, 126.9, -70.9, -68.12; HD, KD, UPD = (108.4, 109.4), (118.4, 119.4), (118.8, 121.2)
wall(M, 'n', za, xa, xb, T, [(*HD, 0, 2.05), (*KD, 0, 2.05)], 'boards', '#d9cfbf', 0, .1, 1.1, reveal=False); wall(M, 's', zb, xa, xb, T, [(*UPD, 0, 2.5)], 'boards', '#d9cfbf', 0, .1, 1.1, reveal=False); wall(M, 'w', xa, za, zb, T, [], 'boards', '#d9cfbf', 0, .1, 1.1, reveal=False); wall(M, 'e', xb, za, zb, T, [], 'boards', '#d9cfbf', 0, .1, 1.1, reveal=False)
fl(M, xa, xb, za, zb, 0, 'froom', '#a8835c', 1.); fl(M, 118.8, 121.2, zb, -68.0, 0, 'froom', '#a8835c', .5); ceil(M, xa, xb, za, zb, T, 'plaster', '#d9cfb8', 1.2)
for sd, pl, a, b, g in (('n', za, xa, xb, [HD, KD]), ('s', zb, xa, xb, [UPD]), ('w', xa, za, zb, []), ('e', xb, za, zb, [])): skirt(M, sd, pl, a, b, g, .14, '#8a6242'); onwall(M, sd, pl, a, b, T - .07, T, 0, .05, 'wood', '#8a6242', .01)
for x in np.arange(107, 126, 3.2): M.b2((x - .06, T - .12, za), (x + .06, T, zb), 'wood', '#8a6242', .012)
for g in (HD, KD): casing(M, 'n', za, *g, 0, 2.05, .085, .024, '#7a5638', sill=False); reveal(M, *g, 2.05, -71.1, za, '#7a5638')
casing(M, 's', zb, *UPD, 0, 2.5, .10, .024, '#7a5638', sill=False)
rug = lambda M, x, z, w, d, card, yaw=0: (M.box((x, .008, z), (w, .012, d), 'cloth', '#6a3a30', .004, rot=(0, yaw, 0)), pr(M, (x, .0165, z), w * .985, card, (-P2, yaw, 0), d * .985))
for x0 in (106.4, 110.0, 113.6): rug(M, x0 + 1.7, -69.55, 3.3, .95, 'rug')
for x in (109, 119, 125): M.lathe([(.05, 0), (.05, .012), (.012, .03), (.010, .10)][::-1] and [(.001, .10), (.045, .10), (.05, .085), (.02, .07), (.02, .0)][::-1], 16, 'steel', '#a89468', (x, T - .10, -69.5)); M.lathe([(.05, .0), (.11, .035), (.125, .09), (.10, .14), (.04, .165)], 22, 'lamp_home', '#ffffff', (x, T - .26, -69.5), uv=None) if 0 else M.sw((x, T - .185, -69.5), (.15, .15, .15), 'warm', 'lamp_home', b=.06)
onwall(M, 's', zb, 114.4, 117.2, 1.62, 1.72, 0, .022, 'wood', '#7a5638', .006); [M.tube([wp('s', zb, x, 1.67, .02), wp('s', zb, x, 1.64, .07), wp('s', zb, x, 1.70, .085)], .007, 6, 'steel', '#a89468') for x in np.arange(114.6, 117.2, .4)]; SL.coat(M, 115.0, 1.64, zb - .10, '#5a4a3a', 2) if 0 else None
def garment(M, x, z, y, w, h, t, yaw=0, sd=1):  # cloth on a hook: gathered at the top, heavy folds below
    n, m = (22, 14) if not LO else (10, 6); V = []; k = r.uniform(0, 6)
    for j in range(m + 1):
        v = j / m; ww = w * (.16 + .84 * min(1, v * 2.4) ** .6)
        for i in range(n + 1): u = i / n * 2 - 1; fold = np.sin(u * 9 + k) * .022 * (.3 + v) + np.sin(u * 17 + k * 2 + v * 2) * .009 * v; V.append((u * ww / 2, -h * v + .03 * (1 - abs(u)) * (v < .1), .04 + .085 * np.sqrt(max(0, 1 - u * u)) * min(1, .35 + v) + fold))
    k_ = n + 1; Q = Mesh('g'); Q.add(np.array(V), [[j * k_ + i, (j + 1) * k_ + i, (j + 1) * k_ + i + 1, j * k_ + i + 1] for j in range(m) for i in range(n)], 'cloth', t, ang=80); turn(M, Q, (x, y, z), (0, yaw, 0))
garment(M, 115.0, zb, 1.66, .56, 1.08, '#5f4a38', np.pi); garment(M, 115.8, zb, 1.66, .50, .92, '#6d7a5c', np.pi); garment(M, 116.6, zb, 1.66, .42, .62, '#9a4a3a', np.pi)
scan(M, 'rubber_boots', (116.05, .0, -68.42), (0, np.pi + .1, 0), 1., 3600, 'boots_l|boots_r'); scan(M, 'vintage_suitcase', (125.9, 0, -68.55), (0, -1.2, 0), 1., 2600, '_02_'); scan(M, 'wooden_bookshelf_worn', (112.6, 0, zb - .30), (0, np.pi, 0), (1., .95, 1.), 5000)
for i in range(3): [scan(M, 'book_encyclopedia_set_01', (112.0 + .40 * j, .47 + .47 * i, zb - .28), (0, np.pi, 0), .88, 900) for j in range(1 + (i % 2)) if r.random() < .9]
[pr(M, (x, y, za + .008), w, c, (0, 0, a)) for x, y, w, c, a in ((111.4, 1.55, .34, 'post0', .02), (113.2, 1.62, .30, 'post1', -.03), (121.6, 1.55, .26, 'storks', .02), (115.6, 1.5, .24, 'rep1', .015), (107.0, 1.5, .22, 'menu1', -.02))]
M.bake(16 if not LO else 8, 1.4, None, .32)
# ================================================================ her room
M = begin('her'); xa, xb, za, zb = 105.1, 111.9, -77.9, -71.1; PL = '#cfd8c6'
wall(M, 'n', za, xa, xb, T, [], 'plaster', PL, 0, .1, .9, reveal=False); wall(M, 's', zb, xa, xb, T, [(*HD, 0, 2.05)], 'plaster', PL, 0, .1, .9, reveal=False); wall(M, 'w', xa, za, zb, T, [], 'plaster', PL, 0, .1, .9, reveal=False); wall(M, 'e', xb, za, zb, T, [], 'plaster', PL, 0, .1, .9, reveal=False)
fl(M, xa, xb, za, zb, 0, 'froom', '#a07850', .8); ceil(M, xa, xb, za, zb, T, 'plaster', '#d8d2c0', 1.1)
for sd, pl, a, b, g in (('n', za, xa, xb, []), ('s', zb, xa, xb, [HD]), ('w', xa, za, zb, []), ('e', xb, za, zb, [])): skirt(M, sd, pl, a, b, g, .13, '#c9c4b2'); onwall(M, sd, pl, a, b, T - .06, T, 0, .045, 'wood', '#c9c4b2', .012)
casing(M, 's', zb, *HD, 0, 2.05, .085, .024, '#c9c4b2', sill=False); rug(M, 108.7, -74.6, 2.5, 1.7, 'rug', .06)
# bed: iron frame, a mattress that gives in the middle, a blanket thrown back, two pillows
bx0, bx1, bz0, bz1 = 105.18, 106.98, -77.68, -75.52; IR = '#3c4442'
for z, h in ((bz0 + .02, 1.12), (bz1 - .02, .74)):
    M.tube(fillet([(bx0 + .03, 0, z), (bx0 + .03, h, z), (bx1 - .03, h, z), (bx1 - .03, 0, z)], .16, 6), .018, 10, 'dark', IR); M.cyl((bx0 + .03, h * .52, z), (bx1 - .03, h * .52, z), .011, 8, 'dark', IR); [M.cyl((x, h * .52, z), (x, h, z), .007, 7, 'dark', IR) for x in np.linspace(bx0 + .25, bx1 - .25, 7)]; [M.lathe([(.001, 0), (.024, .012), (.028, .03), (.018, .052), (.001, .058)], 14, 'steel', '#b89a58', (x, h * .52 - .03, z)) for x in ()]
[M.b2((x - .02, .24, bz0), (x + .02, .30, bz1), 'dark', IR, .004) for x in (bx0 + .05, bx1 - .05)]
def soft(M, x0, x1, z0, z1, ytop, thick, mat, tint, f, card=None, nx=26, nz=32):  # rounded slab with its own surface
    if LO: nx, nz = nx // 3, nz // 3
    V = []; 
    for j in range(nz + 1):
        for i in range(nx + 1): u, v = i / nx * 2 - 1, j / nz * 2 - 1; e = max(0, 1 - max(abs(u), abs(v)) ** 9) ** .45; V.append((x0 + (x1 - x0) * i / nx, ytop - thick * (1 - e) + f(u, v), z0 + (z1 - z0) * j / nz))
    k = nx + 1; F = [[j * k + i, (j + 1) * k + i, (j + 1) * k + i + 1, j * k + i + 1] for j in range(nz) for i in range(nx)]; R_ = PR[card] if card else None; uv = [[(R_[0] + (R_[2] - R_[0]) * (v % k) / nx, R_[1] + (R_[3] - R_[1]) * (v // k) / nz) for v in f_] for f_ in F] if card else None; M.add(np.array(V), F, mat, tint, uv=uv, ang=80)
soft(M, bx0 + .04, bx1 - .04, bz0 + .05, bz1 - .05, .52, .22, 'cloth', '#d9d2c0', lambda u, v: -.02 * (1 - u * u) + .006 * np.sin(u * 7 + v * 5)); soft(M, bx0 - .01, bx1 + .05, bz0 + .78, bz1 - .03, .585, .30, 'evprint', '#ffffff', lambda u, v: .022 * np.sin(u * 5 + v * 3.2) + .014 * np.sin(v * 11 - u * 4) + .010 * np.sin(u * 13 + v * 2) + .05 * np.exp(-((v + .96) / .10) ** 2), 'blanket', 34, 40)
for x, a in ((105.66, .10), (106.44, -.16)): Q = Mesh('p'); soft(Q, -.34, .34, -.21, .21, .16, .12, 'cloth', ('#e6e0d0', '#d8c4b4')[x > 106], lambda u, v: -.035 * np.exp(-(u * u + v * v) * 3) + .008 * np.sin(u * 9 + v * 6), None, 20, 14); soft(Q, -.34, .34, -.21, .21, -.02, -.07, 'cloth', '#d9d2c0', lambda u, v: 0, None, 12, 8); turn(M, Q, (x, .53, bz0 + .36), (.22, a, 0))
# reports, laid like bricks in five years: only what can be seen
rx0, rx1, rz0, rz1 = 110.97, 111.85, -77.58, -73.22; y = 0.; cs = 0
def ream(M, x, y, z, w, h, d, yaw, top): Q = Mesh('b'); R_ = PR['edge']; s0 = r.uniform(0, .5); s1 = s0 + min(.5, h * 2.2); q = lambda: [R_[0], R_[1] + (R_[3] - R_[1]) * s0, R_[2], R_[1] + (R_[3] - R_[1]) * s1]; t = ('#ffffff', '#f4ecd8', '#ece2c8', '#fbf6ea')[int(r.integers(4))]; [Q.quad(c, a, h, 'evprint', q(), ro, t, 0, -1) for c, a, ro in (((-d / 2, h / 2, 0), w, (0, -P2, 0)), ((0, h / 2, w / 2), d, (0, 0, 0)), ((0, h / 2, -w / 2), d, (0, np.pi, 0)), ((d / 2, h / 2, 0), w, (0, P2, 0)))]; Q.quad((0, h, 0), w, d, 'evprint', list(PR[top]), (-P2, 0, 0) if 0 else (-P2, -P2, 0), t, 0, -1); turn(M, Q, (x, y, z), (0, yaw, 0))
def slabs(M, x, y, z, h, yaw, top, turned=False):  # a pile of reports: a few uneven blocks of paper, some sheets that never went in straight
    Q = Mesh('b'); n = int(np.clip(round(h / .032) + 2, 2, 9)) if not LO else 2; n = max(n, 5) if h > .09 and not LO else n; e = r.uniform(.5, 1.6, n); e = e / e.sum() * h; yy = 0.; w, d = (.212, .297) if turned else (.297, .212); T_ = ('#efe8d6', '#e4d9bf', '#f3efe4', '#d9ccb0', '#e9e2d2')
    for i, t in enumerate(e):
        a, c, s = r.normal(0, .035), r.normal(0, .006, 2), (d + r.normal(0, .003), w + r.normal(0, .003)); P_ = Mesh('q'); P_.b2((-s[0] / 2, .0008, -s[1] / 2), (s[0] / 2, t - .0008, s[1] / 2), 'cloth', T_[int(r.integers(5))], 0); turn(Q, P_, (c[0], yy, c[1]), (0, a, 0)); yy += t
        if not LO and r.random() < .38: k = r.uniform(.018, .05); f = r.uniform(-.05, .05); P_ = Mesh('q'); P_.b2((-d / 2 - k, 0, -w * .42 + f), (0, .0014, w * .42 + f), 'cloth', '#f6f2e8', 0); turn(Q, P_, (0, yy, 0), (0, r.normal(0, .07), r.uniform(0, .05)))
    Q.quad((0, h + .0012, 0), .297 if not turned else .21, .21 if not turned else .297, 'evprint', list(PR[top]), (-P2, -P2, 0) if not turned else (-P2, 0, 0), '#ffffff', 0, -1); turn(M, Q, (x, y, z), (0, yaw, 0))
SH = [.10, .50, .90, 1.28, 1.74]; WD, WE = '#a98f6c', '#dcc8a4'  # board tops. The third and the fourth carry low piles, so that what is written on top can be read
for si, y in enumerate(SH):
    th = .032 + .004 * (si % 3); M.b2((rx0 + .012, y - th, rz0), (rx1, y, rz1), 'boards', WD, .003); z = rz0
    while z < rz1 - .01: q = min(rz1, z + r.uniform(.12, .5)); g = r.uniform(0, .005); M.b2((rx0 + g, y - th + .001, z), (rx0 + .016, y + .0006, q), 'boards', WE if r.random() < .7 else '#c6b08a', .004); z = q  # front edge, rubbed light by sleeves
    lim = (.28, .28, .11, .10, .26)[si]; z = rz0 + .10 + r.uniform(0, .05)
    while z < rz1 - .16:
        t = bool(r.random() < .3); w = .212 if t else .297; a = np.radians(r.uniform(2, 8)) * r.choice((-1, 1)); h = r.uniform(.04, lim); h = min(h, .28)
        for dx in ((.165, .47) if lim < .15 or si == 4 else (.165,)): slabs(M, rx0 + dx + r.uniform(-.02, .02), y, z + w / 2, h if dx < .3 else r.uniform(.04, lim), a if dx < .3 else -a, 'rep%d' % r.integers(4), t)
        z += w + r.uniform(.035, .09) + (.12 if r.random() < .12 else 0)
for z in (rz0 + .018, (rz0 + rz1) / 2, rz1 - .018): M.b2((rx0 + .03, 0, z - .018), (rx1, 1.74, z + .018), 'boards', WD, .003)
M.b2((rx0 + .05, 0, rz0), (rx0 + .07, .066, rz1), 'boards', '#7d6a50', 0); M.b2((rx1 - .012, .02, rz0), (rx1, 1.74, rz1), 'boards', '#8a7658', 0)
for i in range(6): slabs(M, rx0 - .30 + r.normal(0, .06), 0, -73.0 - i * .40 + r.normal(0, .03), r.uniform(.03, .22), r.normal(0, .3), 'rep%d' % r.integers(4))
pr(M, (rx0 - .004, 1.60, -75.1), .21, 'repX', (0, -P2, .03)); M.cyl((rx0 - .010, 1.725, -75.1), (rx0 + .002, 1.725, -75.1), .006, 8, 'evn_red', '#ffffff')
# menus over the bed
for i in range(17):
    k = i % 3; a, b = divmod(i, 6); x, yy = 105.38 + b * .27 + (.13 if a % 2 else 0) + r.normal(0, .012), 1.36 + a * .37 + r.normal(0, .014); x < 107.2 and (pr(M, (x, yy, za + .006 + .002 * (i % 3)), .235, 'menu%d' % k, (r.uniform(-.02, .03), 0, r.normal(0, .035))), M.cyl((x, yy + .15, za), (x, yy + .15, za + .016), .005, 8, 'evn_red' if i % 2 else 'steel', '#ffffff'))
for i in range(5): pr(M, (xa + .007, 1.30 + .34 * (i % 2) + r.normal(0, .02), -77.2 + i * .34), .22, ('menu0', 'rep2', 'menu2', 'storks', 'menu1')[i], (0, P2, r.normal(0, .04)))
# desk with a washing place let into its right end
dx0, dx1, dz0, dz1 = 108.2, 110.2, -77.9, -77.1; M.b2((dx0, .725, dz0), (109.12, .76, dz1), 'wood', '#9a6c42', .006); M.b2((109.68, .725, dz0), (dx1, .76, dz1), 'wood', '#9a6c42', .006); M.b2((109.12, .725, dz0), (109.68, .76, -77.80), 'wood', '#9a6c42', 0); M.b2((109.12, .725, -77.28), (109.68, .76, dz1), 'wood', '#9a6c42', 0); [M.b2((x - .03, 0, z - .03), (x + .03, .725, z + .03), 'wood', '#8a5e38', .006) for x in (dx0 + .05, 109.0, dx1 - .05) for z in (dz0 + .05, dz1 - .05)]; M.b2((dx0 + .05, .60, dz1 - .055), (109.0, .725, dz1 - .03), 'wood', '#8a5e38', .004); [M.lathe([(.010, 0), (.010, .015), (.018, .025), (.001, .032)], 12, 'steel', '#c0a868', (x, .665, dz1 - .03), (P2, 0, 0)) for x in (108.42, 108.8)]
bs = [(.20, -.13), (.235, -.12), (.255, -.015), (.268, .004), (.272, .012), (.262, .014), (.250, -.006), (.228, -.105), (.03, -.118), (.001, -.118)]; n = 32 if not LO else 14; V = [(109.4 + q * 1.02 * np.sign(np.cos(a)) * abs(np.cos(a)) ** .7, .76 + yy, -77.54 + q * .95 * np.sign(np.sin(a)) * abs(np.sin(a)) ** .7) for q, yy in bs for a in np.arange(n) * 6.28319 / n]; M.add(np.array(V), [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(len(bs) - 1) for j in range(n)], 'steel', '#d3d8da', ang=60); q_ = M.parts['steel']
for i, t in enumerate(q_):  # the bowl is seen from above
    if abs(t[4][0] - 109.4) < .29 and abs(t[4][2] + 77.54) < .27 and t[4][1] < .775 and t[4][1] > .6 and np.cross(t[0][1] - t[0][0], t[0][2] - t[0][0]) @ (np.array([109.4, 1.4, -77.54]) - t[4]) < 0: q_[i] = (t[0][::-1], -t[1][::-1], t[2][::-1], *t[3:])
M.cyl((109.4, .643, -77.54), (109.4, .648, -77.54), .024, 16, 'dark', '#101112'); M.cyl((109.4, .10, -77.6), (109.4, .63, -77.56), .022, 12, 'steel', '#a4a9ac')
def tap(M, x, y, z, zw, h=.36):  # out of the wall ledge, a swan's neck, two cross heads. The mouth is at (x, y, z)
    M.cyl((x, y - h, zw), (x, y - h + .05, zw), .030, 18, 'steel', '#c9cdd0', .004); P_ = fillet([(x, y - h + .04, zw), (x, y + .07, zw), (x, y + .10, (zw + z) / 2), (x, y + .07, z - .004), (x, y + .012, z)], .05, 6); M.tube(P_, .0105, 12, 'steel', '#dfe3e5'); M.cyl((x, y, z), (x, y + .022, z), .0135, 14, 'steel', '#c9cdd0', .002)
    for s, c in ((-1, 'evn_red'), (1, 'coat')): M.tube(fillet([(x, y - h + .035, zw), (x + s * .085, y - h + .035, zw), (x + s * .085, y - h + .075, zw)], .03, 4), .010, 10, 'steel', '#c9cdd0'); [M.tube([(x + s * .085 - .032 * np.cos(a), y - h + .085, zw - .032 * np.sin(a)), (x + s * .085 + .032 * np.cos(a), y - h + .085, zw + .032 * np.sin(a))], .006, 8, 'steel', '#dfe3e5') for a in (.3, 1.87)]; M.cyl((x + s * .085, y - h + .09, zw), (x + s * .085, y - h + .096, zw), .011, 12, c, '#ffffff' if s < 0 else '#3a5f9a')
tap(M, 109.4, 1.12, -77.42, -77.845)
scan(M, 'desk_lamp_arm_01', (108.40, .85, -77.62), (0, .9, 0), .62, 3800); [scan(M, 'stationery_supplies', (108.66, .76 + .07 * .9, -77.62), (0, .3, 0), .9, 700, 'cup'), scan(M, 'stationery_supplies', (108.86, .735, -77.34), (0, .5, 0), 1., 700, 'pen_red|pencil_used')]; pr(M, (108.68, .763, -77.34), .20, 'rep3', (-P2, .12, 0)); pr(M, (108.74, .7645, -77.36), .20, 'repX', (-P2, -.25, 0)); ream(M, 109.0, .76, -77.70, .25, .05, .19, .1, 'rep0'); scan(M, 'alarm_clock_01', (109.02, .81, -77.72), (0, .3, 0), .95, 1800); scan(M, 'tea_set_01', (109.94, .76, -77.36), (0, .4, 0), 1, 700, 'cup_small_01', mid=True); M.b2((109.80, .76, -77.70), (109.92, .795, -77.62), 'gloss', '#d8c8a8', .012); scan(M, 'wooden_stool_01', (109.2, 0, -76.6), (0, .4, 0), 1.02, 3200)
scan(M, 'boombox', (110.0, .76, -77.72), (0, -.35, 0), .55, 2400)
# a line of washing: socks, all of them odd
A_, B_ = np.array([105.1, 2.06, -73.0]), np.array([108.1, 2.10, -71.1]); M.hang(A_, B_, .13, .003, 12, mat='cloth', tint='#d8d0bc')
def sock(M, p, yaw, t, t2): Q = Mesh('s'); P_ = [(0, 0, 0, .040), (0, -.09, 0, .041), (0, -.19, .003, .038), (0, -.245, .022, .043), (0, -.275, .075, .037), (0, -.283, .135, .031), (0, -.281, .165, .012)]; [loft(Q, [((a[0], a[1], a[2]), a[3] * .30 + .004, a[3], 2.4) for a in P_[i:j]], 'cloth', c, 12 if not LO else 6) for i, j, c in ((0, 2, t2), (1, 5, t), (4, 7, t2))]; Q.b2((-.006, -.012, -.010), (.006, .040, .010), 'wood', '#c9a878', .002); turn(M, Q, p, (0, yaw, 0))
for i, (a, b) in enumerate((('#c25a3a', '#e8dcc0'), ('#3a5f7a', '#c9b48e'), ('#d8a83a', '#7a4a30'), ('#6d8a5c', '#e0d8c4'), ('#e2dccb', '#a94a3a'), ('#5a4a6a', '#c9a0a0'), ('#8a8478', '#3a3a3a'))): t = .14 + i * .118; p = A_ + (B_ - A_) * t - (0, .13 * 4 * t * (1 - t), 0); sock(M, p, .57 + r.normal(0, .15), a, b)
scan(M, 'painted_wooden_nightstand', (107.35, 0, -77.60), (0, 0, 0), (.95, .92, .95), None); scan(M, 'jug_01', (107.30, .57, -77.66), (0, .5, 0), .8, 1500); scan(M, 'painted_wooden_shelves', (105.13, 0, -72.2), (0, P2, 0), (1.3, 1.15, .8), None); [scan(M, 'book_encyclopedia_set_01', (105.30, y, -72.25), (0, P2, 0), .72, 1300, n) for y, n in ((.10, 'book01|book02|book03|book04|book05|book06|book07|book08'), (.52, 'book09|book10|book11|book12'))]; scan(M, 'throw_pillows_01', (110.3, 0, -72.2), (0, -.8, 0), .9, 2000, 'pillow01'); scan(M, 'wicker_basket_01', (107.7, 0, -71.5), (0, .3, 0), 1.25, 3600); garment(M, 110.4, zb, 1.72, .46, .74, '#b06a4a', np.pi); M.tube([(110.4, 1.74, zb), (110.4, 1.70, zb - .06), (110.4, 1.75, zb - .075)], .007, 6, 'steel', '#a89468')
pr(M, (107.4, 1.60, za + .006), .30, 'storks', (0, 0, -.03)); pr(M, (108.7, 1.52, za + .006), .36, 'post0', (0, 0, .03)); pr(M, (109.95, 1.62, za + .006), .30, 'post1', (0, 0, -.05)); M.b2((109.12, 1.40, za), (109.68, 1.95, za + .012), 'wood', '#9a6c42', .004); M.b2((109.16, 1.44, za + .012), (109.64, 1.91, za + .014), 'chrome', '#c9d0d2', 0)
lx, lz = 108.6, -74.6; M.cyl((lx, 2.42, lz), (lx, T, lz), .0045, 6, 'dark', '#3a2a20'); n = 40 if not LO else 16; V = [(lx + (q + .006 * np.cos(a * n / 2)) * np.cos(a), yy, lz + (q + .006 * np.cos(a * n / 2)) * np.sin(a)) for q, yy in ((.215, 2.18), (.125, 2.42)) for a in np.arange(n) * 6.28319 / n]; F = [[j, n + j, n + (j + 1) % n, (j + 1) % n] for j in range(n)]; M.add(np.array(V), F, 'shade', '#e6b878', ang=20, ao=1.); M.add(np.array(V), [f[::-1] for f in F], 'shade', '#ffd9a0', ang=20, ao=1.); M.sw((lx, 2.26, lz), (.06, .08, .06), 'warm', 'lamp_home', b=.02)
M.bake(16 if not LO else 8, 1.3, None, .30)
# ================================================================ the kitchen
M = begin('kitchen'); xa, xb, za, zb = 115.1, 122.9, -77.9, -71.1; PK = '#e4d6ae'
for sd, pl, a, b, g in (('n', za, xa, xb, []), ('s', zb, xa, xb, [(*KD, 0, 2.05)]), ('w', xa, za, zb, []), ('e', xb, za, zb, [])):
    wall(M, sd, pl, a, b, 1.15, [(p, q, y0, min(1.15, y1)) for p, q, y0, y1 in g], 'boards', '#a9b89a', 0, .1, .9, reveal=False); wall(M, sd, pl, a, b, T, [(p, q, 1.15, y1) for p, q, y0, y1 in g], 'plaster', PK, 1.15, .1, .9, reveal=False); skirt(M, sd, pl, a, b, [q[:2] for q in g], .12, '#8f9d80'); c = a
    for p, q in [q[:2] for q in g] + [(b, b)]: p > c + .02 and onwall(M, sd, pl, c, p, 1.12, 1.18, 0, .024, 'wood', '#8f9d80', .006); c = q
    onwall(M, sd, pl, a, b, T - .06, T, 0, .045, 'wood', '#d8cfae', .012)
fl(M, xa, xb, za, zb, 0, 'fkit', '#d8d0bc', .8); ceil(M, xa, xb, za, zb, T, 'plaster', '#d8ccaa', 1.0); casing(M, 's', zb, *KD, 0, 2.05, .085, .024, '#8f9d80', sill=False); dec(M, (119.6, T, -74), 1.8, 1.8, 'damp', 'd', .3, .004, '#8a6f45')
cx0, cx1, cz0, cz1 = 115.6, 122.4, -77.9, -77.25; SK = (116.55, 117.45); ST_ = (120.35, 120.95)
for a, b in ((cx0, SK[0]), (SK[1], ST_[0]), (ST_[1], cx1)): M.b2((a, .88, cz0), (b, .92, cz1 - .0), 'wood', '#a87c4c', .006)
M.b2((SK[0], .88, cz0), (SK[1], .92, -77.78), 'wood', '#a87c4c', 0); M.b2((SK[0], .88, -77.36), (SK[1], .92, cz1), 'wood', '#a87c4c', 0); M.b2((cx0 + .03, .0, cz0), (ST_[0], .10, cz1 - .07), 'wood', '#4a4a3c', 0); M.b2((cx0, .10, cz0), (ST_[0], .88, cz1 - .035), 'wood', '#bcc7ae', .004); M.b2((ST_[1], .10, cz0), (cx1, .88, cz1 - .035), 'wood', '#bcc7ae', .004)
x = cx0 + .03
while x < cx1 - .3:
    w = .575
    if x + w > ST_[0] and x < ST_[1]: x = ST_[1] + .02; continue
    x1 = min(x + w, cx1 - .02); dr = .70 if int(x * 3) % 2 else .86; [M.b2((x + .008, y0, cz1 - .038), (x1 - .008, y1, cz1 - .014), 'wood', '#c4ceb6', .006) for y0, y1 in ((.13, dr), (dr + .015, .865)) if y1 - y0 > .05]; M.b2((x + .07, .19, cz1 - .016), (x1 - .07, dr - .06, cz1 - .010), 'wood', '#b4c0a4', .004); [M.lathe([(.008, 0), (.008, .012), (.016, .022), (.001, .03)], 12, 'steel', '#c0a868', (q, y, cz1 - .014), (P2, 0, 0)) for q, y in ((x1 - .06, dr - .12), ((x + x1) / 2, .80)) if y < dr or dr < .8]; x = x1 + .012
for i in range(4): M.b2((117.6 + .0, .0, 0), (117.6, .0, 0), 'wood') if 0 else None
sx = (SK[0] + SK[1]) / 2; bs = [(.40, .012), (.405, .016), (.385, .016), (.365, -.01), (.34, -.16), (.03, -.175), (.001, -.175)]; n = 36 if not LO else 16; V = [(sx + q * 1.08 * np.sign(np.cos(a)) * abs(np.cos(a)) ** .38, .92 + yy, -77.57 + q * .52 * np.sign(np.sin(a)) * abs(np.sin(a)) ** .38) for q, yy in bs for a in np.arange(n) * 6.28319 / n]; F = [[i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n][::-1] for i in range(len(bs) - 1) for j in range(n)]; P0 = np.array(V)[F[4 * n]]; M.add(np.array(V), F if np.cross(P0[1] - P0[0], P0[2] - P0[0])[1] > 0 or 1 else F, 'gloss', '#e6e6dc', ang=50); q_ = M.parts['gloss']
for i, t in enumerate(q_):
    if abs(t[4][0] - sx) < .46 and np.cross(t[0][1] - t[0][0], t[0][2] - t[0][0]) @ (np.array([sx, 1.5, -77.57]) - t[4]) < 0: q_[i] = (t[0][::-1], -t[1][::-1], t[2][::-1], *t[3:])
M.cyl((sx, .746, -77.57), (sx, .752, -77.57), .028, 16, 'steel', '#a4a9ac'); tap(M, sx, 1.24, -77.52, -77.845, .32)
M.b2((cx0, .92, za), (cx1, 1.42, za + .012), 'tile', '#e2e0cc', .002) if 0 else sheet(M, (xa + .4, .92, za + .010), (7.0, 0, 0), (0, .55, 0), 'tile', '#e4dfc6', .7); M.b2((xa + .4, 1.465, za), (xa + 7.4, 1.485, za + .018), 'wood', '#8f9d80', .003)
scan(M, 'electric_stove', (120.65, 0, -77.56), (0, 0, 0), (1.08, 1.13, 1.0), 6000); scan(M, 'pot_enamel_01', (120.52, .93, -77.62), (0, .5, 0), 1.0, 2200); scan(M, 'vintage_electric_kettle', (119.55, .92, -77.58), (0, -.7, 0), .85, 3000); scan(M, 'wooden_cutting_board', (118.95, .92, -77.55), (0, .15, 0), .95, 700); scan(M, 'croissant', (118.92, .957, -77.56), (0, .9, 0), .9, 700) if 0 else None; M.b2((118.80, .955, -77.62), (119.02, 1.055, -77.50), 'cloth', '#b07a44', .03)
scan(M, 'wooden_bowl_01', (122.0, .92, -77.58), (0, 0, 0), .95, 2000); [scan(M, 'food_apple_01', (122.0 + a, .975, -77.58 + b), (.3 * a, a * 40, .2), .85, 500) for a, b in ((-.05, -.03), (.05, .0), (-.005, .055))]; scan(M, 'tea_set_01', (115.95, .92, -77.55), (0, .4, 0), 1., 2600, 'teapot', mid=True); [scan(M, 'tea_set_01', (x, .765 if t else .92, z), (0, x, 0), 1., 700, 'cup_small_01', mid=True) for x, z, t in ((119.98, -73.76, 1), (119.22, -74.22, 1), (116.25, -77.5, 0))]
for y in (1.72, 2.08):  # two shelves, what stands on them
    M.b2((115.7, y - .025, za), (118.7, y, za + .22), 'wood', '#a87c4c', .004); [M.strut((x, y - .14, za + .012), (x, y - .025, za + .18), .018, .018, 'steel', '#8a7a54', .003) for x in (116.0, 118.4)]
for i, x in enumerate(np.arange(115.85, 118.65, .205)):
    k = i % 7; y = 1.72; z = za + .11
    if k in (0, 3): M.lathe([(.042, 0), (.046, .006), (.046, .115), (.036, .13), (.038, .15), (.036, .153)], 18, 'gloss', ('#d8cfae', '#b4673a', '#8fa08a', '#c9a04a')[i % 4], (x, y, z))
    elif k in (1, 5): M.lathe([(.024, 0), (.038, .02), (.044, .075), (.040, .078), (.034, .024), (.001, .012)], 18, 'gloss', ('#e6e0d0', '#5f7f8a', '#b4553a')[i % 3], (x, y, z)); M.tube([(x + .040, y + .062, z), (x + .066, y + .055, z), (x + .064, y + .03, z), (x + .037, y + .022, z)], .0048, 7, 'gloss', ('#e6e0d0', '#5f7f8a', '#b4553a')[i % 3])
    elif k == 2: scan(M, 'cleaner_tin_01', (x, y, z), (0, .3, 0), 1.05, 700)
    else: scan(M, 'can_rusted', (x, y, z), (0, i, 0), .85, 500)
[scan(M, 'tea_set_01', (116.05 + .30 * i, 2.08, za + .11), (0, i, 0), .95, 700, 'plate_large_circular_03', mid=True) for i in range(3)]; scan(M, 'brass_pot_01', (117.35, 2.08, za + .13), (0, 0, 0), .72, 1500); scan(M, 'wine_bottles_01', (117.9, 2.08, za + .11), (0, 0, 0), .9, 1200, 'alsace', mid=True); [scan(M, 'wooden_spoon', (118.95 + .10 * i, 1.70, za + .02), (P2 * 0, 0, np.pi * (i % 2) * 0), .9, 700) for i in range(2)]
garment(M, 120.15, za, 1.42, .30, .42, '#c9b48e'); pr(M, (119.55, 1.80, za + .006), .24, 'menu2', (0, 0, .03)); pr(M, (119.95, 1.86, za + .006), .22, 'storks', (0, 0, -.05)); pr(M, (xa + .006, 1.62, -73.6), .40, 'post1', (0, P2, .02)); pr(M, (xb - .006, 1.60, -74.6), .24, 'menu0', (0, -P2, .03)); pr(M, (xb - .006, 1.66, -75.0), .24, 'menu1', (0, -P2, -.04))
# table: planks gone smooth, one knot, legs that have been painted twice
tx0, tx1, tz0, tz1, th = 118.88, 120.32, -74.5, -73.5, .76
for i in range(7): z = tz0 + i / 7; M.b2((tx0, th - .032, z + .0012), (tx1, th - r.uniform(0, .0008), z + 1 / 7 - .0012), 'wood', ('#8f6238', '#9a6a3e', '#875b34')[i % 3], .003)
M.b2((tx0 + .09, th - .12, tz0 + .08), (tx1 - .09, th - .032, tz1 - .08), 'wood', '#a9b89a', .004); [M.lathe([(.020, 0), (.028, .05), (.024, .10), (.034, .40), (.036, .60), (.030, .62), (.036, .64), (.036, th - .032)], 14, 'wood', '#a9b89a', (x, 0, z)) for x in (tx0 + .11, tx1 - .11) for z in (tz0 + .10, tz1 - .10)]
for x, z, a, k in ((120.8, -74, -P2 + .08, 1), (118.4, -74, P2 - .06, 1), (116.0, -76, 1.0, 1)): scan(M, 'painted_wooden_chair_01', (x, 0, z), (0, a, 0), 1.0, None)
rug(M, 119.6, -74.0, 2.7, 1.9, 'rug', P2 * 0)
M.lathe([(.012, 0), (.045, .02), (.048, .035)], 20, 'gloss', '#e2dccb', (119.6, T - .035, -74)); M.cyl((119.6, 2.125, -74), (119.6, T, -74), .0040, 7, 'dark', '#3a2a20'); M.lathe([(.017, 0), (.021, .010), (.021, .055), (.013, .080), (.006, .095)], 18, 'steel', '#a8925c', (119.6, 2.075, -74)); M.lathe([(.001, 1.983), (.017, 1.988), (.026, 2.0), (.028, 2.02), (.024, 2.04), (.013, 2.07)], 18, 'evn_glassj', '#ffffff', (119.6, 0, -74), capb=False, capt=False)
scan(M, 'power_box_01', (xb - .055, 1.60, -72), (0, -P2, 0), 1.05, 6000); pipe(M, [(xb - .03, 1.86, -72.06), (xb - .03, T, -72.06)], .016, '#a89c80', flange=9); pipe(M, [(xb - .03, 1.86, -71.94), (xb - .03, T - .1, -71.94), (xb - .03, T - .1, -76.6)], .013, '#a89c80', flange=9)
M.b2((117.62, 1.06, za), (117.70, 1.18, za + .018), 'gloss', '#e2dccb', .006); M.b2((117.60, 1.10, za), (117.675, 1.22, za + .016), 'gloss', '#e2dccb', .006) if 0 else None; scan(M, 'painted_wooden_cabinet', (xa + .30, 0, -73.0), (0, P2, 0), (1., 1., 1.), None); scan(M, 'wicker_basket_01', (xa + .32, 1.18, -73.3), (0, 1.2, 0), 1., 2600); scan(M, 'jug_01', (xa + .30, 1.18, -72.7), (0, 1., 0), .95, 1800); dec(M, (116.4, 0, -76.6), 1.6, 1.2, 'damp', 'u', .4, .006, '#5a4a30')
M.bake(16 if not LO else 8, 1.2, None, .30)
for M in S:
    for m, q in M.parts.items(): q[:] = [(P + np.array([0, 4., 0]), N, U, C, c, a) for P, N, U, C, c, a in q]
out('rooms', S)
