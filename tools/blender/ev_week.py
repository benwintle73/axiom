# Landing, stair and the first hall: benches, racks, trays, gantry, light ceiling. The arms themselves are in ev_parts.
from ev_nkit import *
S = []; r = lines_(54)
def begin(n): M = Mesh(n); S.append(M); return M
X0, X1, Z0, Z1, H = 102.3, 137.7, 92.3, 135.7, 7.; CON, STL = '#dfe2e2', '#8d9297'
# ================================================================ landing and stair
M = begin('stair'); wl = lambda sd, pl, a, b, h, holes=(), y0=0., t=CON, mat='hwall', st=1.1: wall(M, sd, pl, a, b, h, holes, mat, t, y0, .1, st, reveal=False)
wl('w', 118.5, 135.7, 149.6, 7.35); wl('e', 121.5, 135.7, 149.6, 7.35); wl('s', 149.6, 118.5, 121.5, 7.35, y0=3.9)
fl(M, 118.5, 121.5, 144, 149.6, 4, 'fland', '#c9cccd', .8); steps(M, 118.5, 121.5, 136, 144, 20, 0, 4, 'fland', '#c4c7c8', 'steel', '#8b9094'); ceil(M, 118.5, 121.5, 143.2, 149.6, 7, 'hwall', CON); sheet(M, (118.5, 3.4, 135.7), (3, 0, 0), (0, 3.6, 7.5), 'hwall', CON, 1.2); fl(M, 118.4, 121.6, 135.68, 136, 0, 'fland', '#c4c7c8')
for x, s in ((118.5, 1), (121.5, -1)):
    p = [(x + s * .075, 5.0, 149.3), (x + s * .075, 5.0, 144.0), (x + s * .075, 1.02, 136.05)]; M.tube(fillet(p, .25, 6), .021, 12, 'steel', '#c2c6c9')
    for z, y in [(z, 4) for z in (148.6, 146.6, 144.6)] + [(z, (z - 136) / 2) for z in (142.4, 140.4, 138.4, 136.6)]: M.tube([(x + s * .075, y + .985, z), (x + s * .045, y + .93, z), (x, y + .93, z)], .008, 6, 'steel', '#c2c6c9'); M.cyl((x, y + .93, z), (x + s * .008, y + .93, z), .032, 12, 'steel', '#aeb3b6')
    M.b2((min(x, x + s * .012), 4.0, 144.0), (max(x, x + s * .012), 4.12, 149.6), 'plate', STL, .003); M.b2((min(x, x + s * .10), 6.62, 144.9), (max(x, x + s * .10), 6.70, 149.5), 'steel', '#a4a9ac', .004)
    tray(M, (x + s * .16, 6.78, 149.4), (x + s * .16, 6.78, 145.2), .20, 5, None, seed=int(x))
frame4(M, 118.5, 121.5, 4, 6.9, 144.8, .02, .13, 'steel', '#7f858a', .004); M.b2((118.5, 6.88, 144.62), (121.5, 7.0, 144.98), 'plate', STL, .006); [M.b2((x, 4, 144.64), (x + .035, 6.9, 144.96), 'steel', '#868c90', .004) for x in (118.5, 121.465)]; M.b2((118.52, 4.0, 144.74), (121.48, 4.012, 144.86), 'steel', '#6d7276', .002)
lightp(M, (120, 6.98, 147.2), .62, 3.2, 'lampE'); lightp(M, (120, 5.12, 139.4), .16, 5.4, 'lampE') if 0 else None; pr(M, (121.480, 5.62, 146.2), .82, 'req', (0, -P2, 0)); M.b2((121.485, 5.30, 145.72), (121.5, 5.94, 146.68), 'steel', '#c8ccce', .003); dec(M, (119.95, 4.0, 146.4), 2.4, 3.0, 'damp', 'u', .3, .006, '#8a8c8a')
sheet(M, (118.4, 0, 136.3), (0, 0, -.6), (0, 3, 0), 'plate', STL, 1); sheet(M, (121.6, 0, 135.7), (0, 0, .6), (0, 3, 0), 'plate', STL, 1); sheet(M, (118.4, 3, 135.7), (3.2, 0, 0), (0, 0, .7), 'plate', STL, 1)
M.bake(20 if not LO else 10, 1.6, None, .30)
# ================================================================ the hall's shell
M = begin('hall'); hs = dict(n=[], s=[(118.4, 121.6, 0, 3.)], w=[], e=[(112.9, 115.1, 0, 2.)])
for sd, pl, a, b in (('n', Z0, X0, X1), ('s', Z1, X0, X1), ('w', X0, Z0, Z1), ('e', X1, Z0, Z1)):
    wl(sd, pl, a, b, H, hs[sd], 0, '#d6dadb', 'hwall', 1.4 if not LO else 3)
    gap = [q for q in hs[sd]]; c = a
    for p, q in [(g[0], g[1]) for g in gap] + [(b, b)]:
        n = max(1, round((p - c) / 1.8)); w = (p - c) / n
        for i in range(n):
            u0, u1 = c + w * i + .006, c + w * (i + 1) - .006
            if sd == 'w' and u0 < 118.4 and u1 > 117.6: pass
            onwall(M, sd, pl, u0, u1, .22, 2.36, 0, .035, 'lacq', ('#d9dddd', '#d3d7d8', '#dfe2e2')[int(r.integers(3))], .008); LO or [M.cyl(wp(sd, pl, u, y, .034), wp(sd, pl, u, y, .040), .011, 6, 'steel', '#9da2a5') for u in (u0 + .08, u1 - .08) for y in (.32, 2.26)]
        onwall(M, sd, pl, c, p, 0, .20, 0, .055, 'plate', '#6d7276', .008); onwall(M, sd, pl, c, p, 2.37, 2.45, 0, .06, 'steel', '#8f959a', .006); c = q
frame4(M, 118.4, 121.6, 0, 3, 135.66, .12, .06, 'plate', '#7b8186', .01); [M.b2((137.60, 0, z), (137.72, 2.14, z + .14), 'plate', '#7b8186', .01) for z in (112.76, 115.10)]; M.b2((137.60, 2.0, 112.76), (137.72, 2.16, 115.24), 'plate', '#7b8186', .01); M.b2((137.62, 2.16, 112.9), (137.70, 2.52, 115.1), 'lacq', '#d3d7d8', .01)
for z0, z1 in ((112.78, 112.9), (115.1, 115.22)): [M.box((137.594, .10 + i * .20, (z0 + z1) / 2), (.006, .11, .10), 'coat', ('#e8b21c', '#1a1b1c')[i % 2], 0) for i in range(10)]
fl(M, X0, X1, Z0, Z1, 0, 'fweek', '#a3a8ab', 1.1); fl(M, X1, 141, 112.7, 115.3, 0, 'fweek', '#a9adaf', .6)
TOP = Mesh('c_top'); FLOORM = M; M = TOP; ceil(M, X0, X1, Z0, Z1, H, 'ceil', '#eef0f0', 2.4)
# the light ceiling: plates hung a hand below it, between beams
for z in np.linspace(Z0 + 3.62, Z1 - 3.62, 6): ibeam(M, (X0, 6.80, z), (X1, 6.80, z), .36, .20, 'coat', '#c9cdd0')
zs = np.linspace(Z0, Z1, 13)
for i, x in enumerate((105.3, 111.2, 117.1, 122.9, 128.8, 134.7)):
    for j in range(7): z = Z0 + 7.23 * j + (.05 if j == 0 else -.05 if j == 6 else 0); z = min(max(z, Z0 + 1.35), Z1 - 1.35); lightp(M, (x, 6.70, z), 4.6, 2.2 if 0 < j < 6 else 1.9, 'lamp_week', baff=3); LO or [M.cyl((x + a, 6.70, z + b), (x + a, H, z + b), .008, 6, 'steel', '#b8bcbf') for a in (-2.2, 2.2) for b in (-.9, .9)]
M = FLOORM
# columns, dressed: a steel sleeve, a cable way, a light band, a number
for z in (104, 124):
    x = 120; M.b2((x - .32, 0, z - .32), (x + .32, H, z + .32), 'hwall', '#cfd3d4', .03); M.b2((x - .36, 0, z - .36), (x + .36, 1.35, z + .36), 'plate', '#90969a', .02); M.b2((x - .38, 1.30, z - .38), (x + .38, 1.36, z + .38), 'steel', '#b4b9bc', .006); bolts(M, [(x + a, .62 + b, z - .362) for a in (-.28, .28) for b in (-.5, .5)], (0, 0, -1), .018, .012); bolts(M, [(x + a, .62 + b, z + .362) for a in (-.28, .28) for b in (-.5, .5)], (0, 0, 1), .018, .012)
    M.b2((x + .32, 1.4, z - .12), (x + .42, 6.0, z + .12), 'steel', '#9aa0a4', .008); M.b2((x - .52, 1.75, z - .22), (x - .32, 2.65, z + .22), 'lacq', '#d9dddd', .02); M.b2((x - .53, 1.85, z - .16), (x - .515, 2.2, z + .16), 'ink', '#0b0c0e', .003); [M.sw((x - .527, 2.42, z - .12 + i * .06), (.01, .02, .02), 'green' if i < 3 else 'amber', 'lampE') for i in range(5)]; bundle(M, [(x - .42, 2.65, z), (x - .42, 3.6, z + .02), (x - .40, 5.2, z)], 5, .014, .05, int(z))
    pr(M, (x, 2.2, z + .3215), .30, 'tag%d' % (z % 7), (0, 0, 0))
M = TOP
# cable ways under the ceiling and down to every bench and arm
B2, AR = LAY['BENCH2'], LAY['ARMS']
for x in (103.0, 114.9, 125.1, 137.0): tray(M, (x, 5.75, Z0 + .3), (x, 5.75, Z1 - .3), .44, 11, 6.62, 2.9, int(x))
for z in (98.9, 109.6, 120.4, 131.0): tray(M, (X0 + .3, 5.98, z), (X1 - .3, 5.98, z), .34, 8, 6.62, 2.9, int(z) + 9)
for x, z in ((102.36, 98.9), (102.36, 120.4), (137.64, 109.6), (137.64, 131.0)): s = 1 if x < 120 else -1; [M.tube(fillet([(x + s * (.05 + .03 * (i % 2)), 2.42, z - .15 + .06 * i), (x + s * (.05 + .03 * (i % 2)), 5.6, z - .15 + .06 * i), (x + s * .5, 5.85, z - .10 + .04 * i)], .2, 5), .015, 6, 'dark', (BLK, '#33363a', '#7a2f20')[i % 3]) for i in range(6)]
# gantry: two runways on brackets, one bridge with its trolley
for x, s in ((103.9, 1), (136.1, -1)):
    ibeam(M, (x, 5.18, Z0 + .1), (x, 5.18, Z1 - .1), .42, .20, 'lacq', '#e0a21a'); M.b2((x - .03, 5.39, Z0 + .1), (x + .03, 5.44, Z1 - .1), 'steel', '#aab0b3', .004)
    for z in np.arange(Z0 + 2.2, Z1, 5.4): w = X0 if s > 0 else X1; M.b2((min(w, x), 4.80, z - .07), (max(w, x), 4.97, z + .07), 'plate', '#7f858a', .008); M.strut((w, 4.15, z), (x - s * .1, 4.82, z), .10, .10, 'plate', '#7f858a', .006); M.b2((min(w, w + s * .03), 3.98, z - .16), (max(w, w + s * .03), 5.02, z + .16), 'plate', '#7f858a', .004); bolts(M, [(w + s * .03, y, z + q) for y in (4.06, 4.94) for q in (-.12, .12)], (s, 0, 0))
zb = 131.9
for q in (-.55, .55): M.b2((103.6, 5.44, zb + q - .16), (136.4, 5.98, zb + q + .16), 'lacq', '#e2a41c', .015)
for x in (103.9, 136.1): M.b2((x - .26, 5.40, zb - 1.05), (x + .26, 5.72, zb + 1.05), 'lacq', '#d2961a', .02); [M.cyl((x - .08, 5.46, zb + q), (x + .08, 5.46, zb + q), .11, 18, 'steel', '#8d9296') for q in (-.8, .8)]; M.cyl((x + .3, 5.6, zb + .8), (x + .62, 5.6, zb + .8), .12, 18, 'steel', '#5c6267', .01)
tx = 126.4; M.b2((tx - .7, 5.98, zb - .75), (tx + .7, 6.10, zb + .75), 'plate', '#6e7479', .01); M.cyl((tx - .45, 6.32, zb), (tx + .45, 6.32, zb), .20, 24, 'steel', '#7b8186', .01); M.b2((tx + .5, 6.1, zb - .22), (tx + .95, 6.52, zb + .22), 'steel', '#5c6267', .02); [M.cyl((tx + a, 6.2, zb + b), (tx + a * .7, 3.62, zb + b * .7), .007, 6, 'steel', '#8d9296') for a in (-.14, .14) for b in (-.07, .07)]
M.b2((tx - .16, 3.30, zb - .11), (tx + .16, 3.66, zb + .11), 'lacq', '#e2a41c', .03); [M.cyl((tx + a, 3.5, zb - .115), (tx + a, 3.5, zb + .115), .10, 18, 'steel', '#7b8186', .006) for a in (-.0,)]; M.cyl((tx, 3.30, zb), (tx, 3.14, zb), .03, 10, 'steel', '#aab0b3'); M.tube([(tx, 3.14, zb), (tx + .09, 3.03, zb), (tx + .07, 2.91, zb), (tx - .03, 2.88, zb), (tx - .09, 2.96, zb)], .022, 9, 'steel', '#aab0b3')
M = FLOORM
# the breaker, out of anyone's reach, and all that goes into it
scan(M, 'power_box_01', (102.385, 3.70, 118), (0, P2, 0), (1.50, 1.36, 1.5), 9000, 'box'); scan(M, 'power_box_01', (102.385, 3.70, 118), (0, P2, 0), (1.50, 1.36, .55), 1400, 'door'); M.b2((102.3, 3.28, 117.56), (102.33, 4.14, 118.44), 'plate', '#5f656a', .006)
[pipe(M, [(102.37, 4.03, 117.74 + i * .13), (102.37, 4.9, 117.74 + i * .13), (102.37, 5.62, 117.5 + i * .2), (102.75, 5.80, 117.5 + i * .2)], .032, '#8d9296', flange=9) for i in range(5)]; [pipe(M, [(102.36, 3.36, 117.82 + i * .18), (102.36, 2.55, 117.82 + i * .18)], .026, '#8d9296', flange=9) for i in range(3)]; M.lathe([(.05, 0), (.055, .02), (.045, .07), (.02, .10), (.001, .105)], 18, 'coat', '#c93020', (102.32, 4.4, 118), (0, 0, -P2)); M.sw((102.40, 4.4, 118), (.06, .055, .055), 'red', 'lampE', b=.02); M.b2((102.3, 4.32, 117.9), (102.33, 4.48, 118.1), 'dark', BLK, .005)
pr(M, (102.345, 3.12, 118), .42, 'tag2', (0, P2, 0)); dec(M, (102.34, 3.0, 118.0), 1.0, 1.3, 'streak', 'e', 0, .004, '#6a5a4a')
# the slot: a way for parts, with a hoist
wall(M, 'n', 112.85, X1, 141, 2.2, [], 'plate', '#6f757a', 0, .1, .8, reveal=False); wall(M, 's', 115.15, X1, 141, 2.2, [], 'plate', '#6f757a', 0, .1, .8, reveal=False); wall(M, 'e', 140.85, 112.7, 115.3, 2.2, [], 'plate', '#5c6267', 0, .1, .8, reveal=False); ceil(M, X1, 141, 112.7, 115.3, 2.2, 'plate', '#5c6267', .8)
for z in (113.15, 114.85): M.b2((140.62, 0, z - .05), (140.80, 2.2, z + .05), 'steel', '#8d9296', .006); M.b2((137.9, .0, z - .03), (140.8, .035, z + .03), 'steel', '#9aa0a4', .004)
M.b2((138.5, .22, 113.0), (140.5, .30, 115.0), 'plate', '#8d9296', .01); [M.b2((138.6 + i * .19, .30, 113.06), (138.66 + i * .19, .325, 114.94), 'steel', '#b4b9bc', .003) for i in range(10)]; [M.cyl((139.5 + a, .28, 114 + b), (139.5 + a, 2.2, 114 + b), .010, 6, 'steel', '#8d9296') for a in (-.9, .9) for b in (-.9, .9)]; lightp(M, (139.4, 2.17, 114), 1.6, .18, 'lamp_week'); crate(M, 139.3, .33, 113.75, .9, .36, .6, .1, '#8a9095')
for i in range(3): part(M, (139.0 + i * .28, .62, 113.62 + .06 * i), (P2, 0, .2), ['head'], 1, s=1.0)
M.b2((137.55, 2.7, 113.3), (137.7, 3.1, 114.7), 'lacq', '#d9dddd', .015); pr(M, (137.545, 2.9, 114), 1.0, 'wk', (0, -P2, 0))
for x in np.arange(X0 + 5.9, X1, 5.9): M.b2((x - .010, -.02, Z0 + .1), (x + .010, .0025, Z1 - .1), 'steel', '#6f757a', 0)
for z in np.arange(Z0 + 7.23, Z1, 7.23): M.b2((X0 + .1, -.02, z - .010), (X1 - .1, .0025, z + .010), 'steel', '#6f757a', 0)
for x in (107.9, 132.1):  # drains with bars, the length of the hall
    M.b2((x - .16, -.02, Z0 + .4), (x + .16, .002, Z1 - .4), 'dark', '#070809', 0); [M.b2((x - .15, 0, z), (x + .15, .006, z + .022), 'steel', '#868c91', 0) for z in np.arange(Z0 + .45, Z1 - .5, .075 if not LO else .4)]; [M.b2((x + q * .165 - .014, 0, Z0 + .4), (x + q * .165 + .014, .008, Z1 - .4), 'steel', '#868c91', 0) for q in (-1, 1)]
# marks and wear on the floor: paint round the arms, tracks of whatever carries things
for x, z in [(a[0], a[1]) for a in AR]: n = 40; [M.add(np.array([(x + q * np.cos(a), .004, z + q * np.sin(a)) for a, q in ((t, 1.55), (t, 1.45), (t + .10, 1.45), (t + .10, 1.55))]), [[0, 1, 2, 3][::-1]], 'coat', '#c98a18' if 1 else 0) for t in np.arange(n) * 6.28319 / n if r.random() > .12]; dec(M, (x, .0, z), 4.6, 4.6, 'blob', 'u', r.uniform(0, 6), .006, '#4a4c4e')
for x, z, w, d in ((120, 114, 3.6, 40), (110, 120, 14, 3.4), (130, 108, 14, 3.4), (120, 132.4, 10, 5)): dec(M, (x, 0, z), w, d, 'damp', 'u', 0, .005, '#6a6c6c')
[dec(M, (r.uniform(104, 136), 0, r.uniform(94, 134)), q, q * r.uniform(.6, 1.2), k, 'u', r.uniform(0, 6), .0055, '#55585a') for k in ('blob', 'damp', 'crack') for q in r.uniform(.8, 2.6, 6)]
for x in (111.6, 128.4): M.b2((x - .012, 0, Z0 + .2), (x + .012, .003, Z1 - .2), 'dark', '#4a4d50', 0)
S.append(TOP); TOP.bake(10 if not LO else 6, 1.6, None, .45); M.bake(16 if not LO else 8, 2.2, None, .34)
# ================================================================ benches and what lies on them
M = begin('benches'); full = [b for b in BODY]
SETS_ = [dict(b=[b for b in full if b not in ('head', 'plate', 'eyeL', 'neck')], p={'uarmL': (.1, 0, -.35), 'uarmR': (.1, 0, .35), 'thighL': (.12, 0, -.05)}), dict(b=['chest', 'spine', 'hips', 'neck', 'head', 'plate', 'eyeL', 'clavL', 'clavR', 'uarmL', 'farmL', 'handL', 'thighL', 'cuisL', 'shinL', 'footL'], p={'uarmL': (0, 0, -.5), 'farmL': (-.6, 0, 0)}), dict(b=['chest', 'spine', 'hips', 'clavL', 'clavR', 'uarmR', 'thighR', 'thighL', 'shinL', 'shinR', 'footR'], p={'uarmR': (0, 0, .7)}),
         dict(b=['chest', 'spine', 'hips', 'neck', 'head', 'eyeL', 'thighL', 'thighR', 'cuisR', 'shinR', 'footR', 'clavL'], p={'head': (0, .5, 0)}), dict(b=['hips', 'thighL', 'thighR', 'shinL', 'shinR', 'footL', 'footR', 'cuisL', 'spine'], p={'thighL': (.1, 0, -.1)}), dict(b=full, p={'uarmL': (.0, 0, -.25), 'uarmR': (.0, 0, .3), 'head': (0, -.35, 0)})]
def lie(x, z, yaw, k, lod, back=True):
    Q = Mesh('q'); robot(Q, mat4_((0, 0, 0), (P2 if back else -P2, yaw, 0), 1.), SETS_[k]['b'], SETS_[k]['p'], lod); V = np.concatenate([t[0] for q in Q.parts.values() for t in q]); c = (V.min(0) + V.max(0)) / 2
    for m, q in Q.parts.items(): M.parts.setdefault(m, []).extend((P + (x - c[0], 1.075 - V[:, 1].min(), z - c[2]), N, U, C, cc + (x - c[0], 1.075 - V[:, 1].min(), z - c[2]), a) for P, N, U, C, cc, a in q)
for n, (bx_, bz, *_) in enumerate(B2):
    h = 1.02; x0, x1, z0, z1 = bx_ - 3.1, bx_ + 3.1, bz - .8, bz + .8; M.b2((x0, h - .07, z0), (x1, h, z1), 'steel', '#a7adb1', .010)
    for q in np.linspace(z0 + .16, z1 - .16, 5): M.b2((x0 + .01, h - .003, q - .012), (x1 - .01, h + .0015, q + .012), 'dark', '#0e0f10', 0)
    M.b2((x0 + .03, h - .20, z0 + .03), (x1 - .03, h - .07, z1 - .03), 'plate', '#7b8186', .01); [M.b2((x - .07, 0, q - .07), (x + .07, h - .2, q + .07), 'plate', '#7b8186', .012) for x in (x0 + .16, bx_, x1 - .16) for q in (z0 + .14, z1 - .14)]; [M.b2((x - .12, 0, q - .12), (x + .12, .018, q + .12), 'steel', '#8d9296', .003) for x in (x0 + .16, bx_, x1 - .16) for q in (z0 + .14, z1 - .14)]
    M.b2((x0 + .08, .26, z0 + .08), (x1 - .08, .29, z1 - .08), 'steel', '#8d9296', .005)
    for i, x in enumerate(np.linspace(x0 + .55, x1 - .55, 6)):
        if r.random() < .82:
            crate(M, x, .29, bz + (.32 if i % 2 else -.30), .78, .30, .62, 0, ('#a9afb3', '#8f959a', '#c4c8ca', '#c07a26')[int(r.integers(4))], 'lacq'); LO or [part(M, (x + r.uniform(-.2, .2), .40 + .06 * j, bz + (.32 if i % 2 else -.30) + r.uniform(-.12, .12)), (r.uniform(-.3, .3) + P2, r.uniform(0, 6), 0), [('handL',), ('footR',), ('farmL',), ('padL',)][int(r.integers(4))], 1) for j in range(3)]
    for s in (-1, 1):  # drives, handles, a plate with its number
        z = z1 if s > 0 else z0; M.b2((bx_ - 1.1, h - .185, min(z, z + s * .02) - 0), (bx_ + 1.1, h - .085, max(z, z + s * .02)), 'lacq', '#d3d7d8', .004); pr(M, (bx_ - .8, h - .135, z + s * .0215), .34, 'tag%d' % n, (0, 0 if s > 0 else np.pi, 0)); [M.sw((bx_ + .4 + i * .1, h - .135, z + s * .021), (.035, .035, .006), ('green', 'green', 'amber', 'white')[i], 'lamp_week') for i in range(4)]; M.b2((bx_ + .85, h - .165, min(z, z + s * .05)), (bx_ + 1.02, h - .105, max(z, z + s * .05)), 'evn_red', '#ffffff', .006)
    lie(bx_ - 1.45, bz + .02, (P2, -P2)[n % 2], n, 0); lie(bx_ + 1.40, bz - .03, (P2, -P2)[(n // 2) % 2], (n + 3) % 6, 0, n % 3 != 1)
    for x in (bx_ - 2.1, bx_ - .9, bx_ + .85, bx_ + 2.0): M.b2((x - .05, h, bz - .52), (x + .05, h + .055, bz + .52), 'rub', '#1a1b1d', .008); [(M.b2((x - .04, h, bz + s * .50 - .05), (x + .04, h + .15, bz + s * .50 + .05), 'steel', '#8d9296', .006), M.cyl((x, h + .11, bz + s * .54), (x, h + .11, bz + s * .30), .012, 8, 'steel', '#c8ccd0'), M.cyl((x, h + .11, bz + s * .30), (x, h + .11, bz + s * .285), .024, 10, 'rub', BLK)) for s in (-1, 1)]
    [part(M, (bx_ + r.uniform(-.35, .35), h + .07, bz + s * r.uniform(.35, .62)), (0, r.uniform(0, 6), P2 * .96), k, 1) for s, k in ((1, ['handR']), (-1, ['farmR']), (1, ['padR']))]
    scara(M, (bx_ + .02, h, bz + .64), 2.6, (.35, 1.35, .7), 1.25, tool=n % 3); scara(M, (bx_ + 2.92, h, bz - .60), -1.2, (.2, 1.5, .5), 1.25, tool=(n + 1) % 3); LO or scara(M, (bx_ - 2.95, h, bz + .60), 1.6, (.5, 1.2, .6), 1.25, tool=(n + 2) % 3)
    M.b2((bx_ - .16, h, bz - .74), (bx_ + .16, h + .20, bz - .56), 'lacq', '#d9dddd', .02); M.b2((bx_ - .12, h + .06, bz - .557), (bx_ + .12, h + .17, bz - .553), 'ink', '#0c0e10', .001); [M.sw((bx_ - .10 + i * .035, h + .035, bz - .552), (.012, .012, .006), ('green', 'amber', 'white', 'cool', 'green', 'red', 'white')[i], 'lamp_week') for i in range(7)]
    bundle(M, [(bx_ + .3, .95, bz - .70), (bx_ + .5, .35, bz - .74), (bx_ + .9, .03, bz - .95), (bx_ + 2.2, .02, bz - 1.05), (bx_ + 3.4, .02, bz - .9)], 5, .012, .05, n); [M.cyl((x, 5.98, bz + .4), (x, 3.2, bz + .4), .010, 6, 'dark', BLK) for x in (bx_ - .9, bx_ + 1.0)]; [(M.b2((x - .07, 3.0, bz + .33), (x + .07, 3.22, bz + .47), 'lacq', '#e2a41c', .02), M.tube(fillet([(x, 3.0, bz + .4), (x + .02, 2.7, bz + .4), (x - .03, 2.45, bz + .42)], .1, 4), .009, 6, 'dark', BLK), M.cyl((x - .03, 2.45, bz + .42), (x - .03, 2.22, bz + .42), .022, 12, 'steel', '#aab0b3')) for x in (bx_ - .9, bx_ + 1.0)]
M.bake(12 if not LO else 8, 1.0, 0, .30)
# ================================================================ bases of the arms, racks with sorted limbs
M = begin('racks')
for x, z, *_ in AR:
    M.b2((x - .75, 0, z - .75), (x + .75, .10, z + .75), 'steel', '#767c80', .012); M.b2((x - .66, .10, z - .66), (x + .66, 1.22, z + .66), 'lacq', '#d9dcdc', .05); M.b2((x - .73, 1.20, z - .73), (x + .73, 1.30, z + .73), 'plate', '#81878b', .015); bolts(M, [(x + a, .10, z + b) for a in (-.70, 0, .70) for b in (-.70, .70)] + [(x + a, .10, z) for a in (-.70, .70)], (0, 1, 0), .022, .02)
    for i, (ax, s) in enumerate(((0, 1), (0, -1), (2, 1), (2, -1))):
        c = np.array([x, .66, z]); c[ax] += s * .668; R_ = (0, (P2 * s if ax == 0 else (0 if s > 0 else np.pi)), 0); Q = Mesh('p'); Q.b2((-.52, -.42, -.01), (.52, .42, .012), 'lacq', '#cfd3d4', .01); [Q.b2((-.40, -.30 + j * .055, .010), (.40, -.28 + j * .055, .018), 'dark', BLK, 0) for j in range(6 if not LO else 2)]; bolts(Q, [(a, b, .012) for a in (-.47, .47) for b in (-.37, .37)], (0, 0, 1), .014, .008)
        for j in range(5): Q.box((-.5 + j * .22, .33, .013), (.12, .05, .004), 'coat', ('#e8b21c', '#1a1b1c')[j % 2], 0)
        turn(M, Q, c, R_)
    bundle(M, [(x + .60, .25, z - .30), (x + .95, .06, z - .45), (x + 1.6, .03, z - .9), (x + 2.2, .03, z - 1.6)], 6, .016, .06, int(x))
T54 = [b for b in LAY['boxes'] if b['kind'] == 'tray54']
kinds = [ARM('L'), ['head', 'plate', 'eyeL'], ARM('R'), ['handL'], ['handR'], ['thighL', 'shinL', 'footL'], ['farmL', 'handL'], ['footR'], ['shinR', 'footR']]
def rack(b, k0):
    Q = Mesh('r'); long = max(b['hx'], b['hz']); d = min(b['hx'], b['hz']); yaw = 0 if b['hx'] > b['hz'] else P2; h = 1.15; ys = (.16, .52, .86)
    for a in (-long + .03, 0, long - .03): [Q.b2((a - .025, 0, s * (d - .03) - .025), (a + .025, h, s * (d - .03) + .025), 'plate', '#6e7479', .004) for s in (-1, 1)]
    for li, y in enumerate(ys):
        Q.b2((-long, y - .025, -d), (long, y, d), 'steel', '#9aa0a4', .004); [Q.b2((-long, y, s * d - .012 * (s > 0)), (long, y + .055, s * d + .012 * (s < 0)), 'steel', '#8d9296', .002) for s in (-1, 1)]
        kd = kinds[(k0 + li * 2) % len(kinds)]; big = len(kd) > 2 or kd[0] in ('farmL', 'shinR'); step = (.24 if big else .27) * (1 if not LO else 2.6); m = int((2 * long - .3) / step)
        for i in range(m):
            if r.random() < .07: continue
            x = -long + .2 + i * step + r.normal(0, .008)
            if kd[0] == 'head': [part(Q, (x, y + .12, s * d * .48), (0, r.normal(0, .06) + (0 if s < 0 else np.pi), 0), kd, 1) for s in ((-1, 1) if d > .45 and not LO else (1,))]
            elif big: part(Q, (x, y + .10, -d * .86), (-P2, r.normal(0, .03) + np.pi, 0), kd, 1, s=.98 if len(kd) > 2 else 1)
            else: [part(Q, (x, y + .10, s * d * .52 - .06), (-P2, r.normal(0, .1), 0), kd, 1) for s in ((-1, 1) if not LO else (1,))]
        [pr(Q, (-long + .4 + j * long * .8, y - .012 + .035, d + .0125), .17, 'tag%d' % ((li * 3 + j) % 12)) for j in range(3)]
    M.merge(Q, (b['x'], 0, b['z']), yaw)
for i, b in enumerate(T54): rack(b, i)
M.bake(12 if not LO else 8, .8, 0, .28)
out('week', S)
