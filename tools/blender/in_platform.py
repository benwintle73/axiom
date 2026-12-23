# Platform 2, far below: x -8..15, z -196..-222, 4.5 m high; the train stands at x 4.9..7.9 and hides what is east of it. run: /opt/bl/v/bin/python tools/blender/in_platform.py /tmp/layout.json ; LO=1 again for phones
from in_lib import *
H = 4.5; CR, OX, TL = '#d9d3c0', '#7c2d25', '#1d5a5e'
def build(P):
    M, T = Mesh('w_platform'), Mesh('w_train'); q = np.random.default_rng(12); Z0, Z1 = -221.8, -196.2
    def tiled(f, pl, a0, a1, gaps=()):
        s = 1 if f in 'se' else -1; ax = f in 'sn'
        def B(a, b, y0, y1, d, mat, t, bv=0): lo, hi = ((a, y0, pl), (b, y1, pl + s * d)) if ax else ((pl, y0, a), (pl + s * d, y1, b)); M.b2(np.minimum(lo, hi), np.maximum(lo, hi), mat, t, bv)
        c = a0
        for g0, g1 in list(gaps) + [(a1, a1)]:
            a, b = c, g0; c = g1
            if b - a < .05: continue
            B(a, b, 0, .20, .06, 'stone', '#8f9290', .01); B(a, b, .20, 3.55, .03, 'tile', CR); B(a, b, .92, 1.02, .045, 'tile', OX, .004); B(a, b, 2.62, 2.70, .045, 'tile', TL, .004); B(a, b, 3.30, 3.38, .045, 'tile', TL, .004); B(a, b, 3.52, 3.62, .07, 'stone', STN, .01); B(a, b, 3.6, 4.48, .015, 'concrete', '#c9c4b8')
    tiled('e', -7.8, Z0, Z1); tiled('n', Z1, -7.8, 4.86, [(-2, 2)]); tiled('s', Z0, -7.8, 4.86)
    M.b2((-2, 3.0, Z1 - .06), (2, 4.48, Z1), 'concrete', '#c9c4b8', .008); [M.b2((x - .1, 0, Z1 - .12), (x + .1, 3.04, Z1), 'steel', '#8a9296', .01) for x in (-2, 2)]; M.quad((0, 3.4, Z1 - .075), 2.0, .38, 'sign', 'exit', (0, np.pi, 0))
    # name of the station: enamel plates, and a mosaic linden branch between them
    for z in (-200.2, -218.2 + 6.4 * 0 + 2.2): M.b2((-7.77, 1.72, z - 1.7), (-7.72, 2.34, z + 1.7), 'gloss', '#143f52', .015); name(M, (-7.72, 2.03, z), .42, 'linden', 'e', off=.006)
    M.b2((-7.77, 1.45, -210 - 2.05), (-7.73, 2.40, -210 + 2.05), 'stone', STN, .01); M.quad((-7.725, 1.92, -210), 3.95, .79, 'decal', 'mosaic', (0, P2, 0)); neon(M, (1.0, 2.05, Z0 + .04), .40, 'linden', 's', '#8fb8b0', off=.02); scr(M, (-3.2, 2.3, Z0 + .03), 1.35, 2.4, 'pzv', 's', d=.08); scr(M, (3.3, 2.3, Z1 - .03), 1.35, 2.4, 'ad_sky', 'n', d=.08)
    for z, c in ((-205.0, 'ad_tree'), (-215.0 + 0, 'pz')): scr(M, (-7.76, 2.05 if c == 'pz' else 2.05, z + (1.6 if c == 'pz' else .9)), *((1.1, .62) if c == 'pz' else (.62, 1.1)), c, 'e', d=.05)
    # vaulted concrete ceiling with ribs, services, tiles fallen away
    n = 13
    for i in range(n): z = Z0 + (Z1 - Z0) * (i + .5) / n; M.b2((-7.8, 4.14, z - .11), (4.9, 4.46, z + .11), 'concrete', '#b9b4a8', .02)
    M.b2((-7.8, 4.44, Z0), (8, 4.5, Z1), 'concrete', '#9c978c', 0); [M.cyl((x, 4.02, Z0), (x, 4.02, Z1), r, 10, 'steel', t) for x, r, t in ((-7.35, .09, '#8a4a3a'), (-7.1, .05, '#8a9296'), (3.7, .10, '#8a9296'))]; M.b2((2.8, 3.98, Z0), (3.2, 4.06, Z1), 'steel', '#6a7276', .006)
    [M.tube([(3, 4.02, z), (3.05, 3.4, z + .1), (3.2, 2.7 + q.random() * .4, z + .15), (3.12, 2.5 + q.random() * .3, z + .3)], .016, 5, 'dark', INK) for z in (-203.4, -212.8, -219)]
    M.b2((4.78, 3.72, Z0), (4.90, 4.46, Z1), 'coat', '#20343c', .01); M.quad((4.772, 4.05, -209.5), 3.2, .60, 'sign', 'plat', (0, -P2, 0)); M.quad((4.772, 4.05, -201), 3.2, .60, 'sign', 'nis', (0, -P2, 0)); M.quad((4.772, 4.05, -217.5), 3.2, .60, 'sign', 'nis', (0, -P2, 0))
    # tile-clad pillars with oxblood bands and enamel numbers
    for b in boxes('metroPillar', z=(-222, -196)):
        x, z, h = b['x'], b['z'], .4; M.b2((x - h, 0, z - h), (x + h, .22, z + h), 'stone', '#8f9290', .015); M.b2((x - h + .01, .22, z - h + .01), (x + h - .01, 3.9, z + h - .01), 'tile', CR, 0); [M.b2((x - h, y, z - h), (x + h, y + .09, z + h), 'tile', OX if y < 2 else TL, .004) for y in (.92, 2.62)]; M.b2((x - h - .06 if 0 else x - h, 3.86, z - h), (x + h, 4.02, z + h), 'stone', STN, .01); M.b2((x - .5, 4.02, z - .5), (x + .5, 4.46, z + .5), 'concrete', '#b9b4a8', .03)
        [dec(M, (x + s * h, 2.02, z), .46, .46, 'n2', f, 0, .006) for s, f in ((1, 'e'), (-1, 'w'))]; dec(M, (x + h, 1.4, z), .78, 1.7, 'crackB', 'e', .1, .008) if z == -210 else None; M.quad((x, 1.75, z + h + .012), .52, .93, 'sign', 'pzv') if z != -202.6 else None
    # edge: tactile strip, yellow line, a black slot down to the rails
    [M.b2((4.05, 0, Z0 + i * (Z1 - Z0) / 32), (4.42, .008, Z0 + (i + 1) * (Z1 - Z0) / 32 - .006), 'coat', '#d2a736', 0) for i in range(32)]; [M.lathe([(.022, 0), (.014, .008)], 6, 'coat', '#d2a736', (x, .008, z)) for x in (4.12, 4.24, 4.36) for z in np.arange(Z0 + .1, Z1, .24)] if not LO else None; M.b2((4.50, 0, Z0), (4.80, .012, Z1), 'stone', STN, .004); M.b2((4.80, .001, Z0), (4.93, .006, Z1), 'dark', '#030404', 0); [dec(M, (4.25, .010, z), 1.6, .30, 'warn' if 0 else 'hazard', 'u', P2) for z in (-203, -211.5, -218)]
    # the train: hollow, x 4.9..7.9, doors half open at three places, red strips still glowing on battery
    X, XE = 4.92, 7.9; dz = [-201.2, -206.4, -211.6, -216.8]; zt, zb = -196.45, -221.55; op = [.34, .22, .48, .0]
    T.b2((X, .06, zb), (XE, .16, zt), 'dark', '#1c2022', 0); T.b2((X + .02, .0, zb), (XE, .08, zt), 'dark', '#050606', 0)
    cuts = [zb] + [c for d in sorted(dz) for c in (d - .72, d + .72)] + [zt]
    for a, b in zip(cuts[::2], cuts[1::2]):
        T.b2((X, .10, a), (X + .07, 1.12, b), 'coat', '#c9d0cf', .012); T.b2((X - .004, .62, a), (X + .06, .84, b), 'coat', TL, .004); T.b2((X, 2.32, a), (X + .07, 2.86, b), 'coat', '#c9d0cf', .012); w = b - a
        if w > .8: m = 2 if w > 2.4 else 1; ps = np.linspace(a, b, m + 1); [T.b2((X, 1.12, p - .11), (X + .07, 2.32, p + .11), 'coat', '#c9d0cf', .01) for p in ps]; [T.quad((X + .03, 1.72, (u + v) / 2), v - u - .22, 1.2, 'glass', [0, 0, 1, 1], (0, -P2, 0)) for u, v in zip(ps[:-1], ps[1:])]; [T.b2((X - .008, 1.10, p + .10), (X + .05, 1.14, q_ - .10), 'dark', INK, 0) for p, q_ in zip(ps[:-1], ps[1:])]
        else: T.b2((X, 1.12, a), (X + .07, 2.32, b), 'coat', '#c9d0cf', .01)
    for d, o in zip(dz, op):  # a pair of leaves each, slid apart by o
        T.b2((X, 2.24, d - .74), (X + .08, 2.40, d + .74), 'steel', '#8a9296', .008); T.sw((X - .006, 2.46, d), (.012, .05, .30), 'amber'); [T.b2((X - .0, .14, d + s * .72 - .03), (X + .09, 2.3, d + s * .72 + .03), 'dark', INK, .004) for s in (-1, 1)]
        for s in (-1, 1):
            a, b = sorted((d + s * o, d + s * (o + .71))); c = (a + b) / 2; T.b2((X + .015, .14, a), (X + .055, 1.05, b), 'coat', '#c4742c', .008); T.b2((X + .015, 2.02, a), (X + .055, 2.26, b), 'coat', '#c4742c', .008); [T.b2((X + .015, 1.05, z - .06), (X + .055, 2.02, z + .06), 'coat', '#c4742c', .004) for z in (a + .06, b - .06)]; T.quad((X + .035, 1.53, c), .48, .98, 'glass', [0, 0, 1, 1], (0, -P2, 0))
        T.b2((X - .03, .10, d - .70), (X + .1, .15, d + .70), 'coat', YEL, .004)
    # shell: roof curve, far wall with black tunnel windows, ends, floor, seats, poles
    T.add([(X, 2.84, zb), (X, 2.84, zt), (X + .10, 3.18, zt), (X + .10, 3.18, zb), (X + .5, 3.46, zt), (X + .5, 3.46, zb), (X + 1.5, 3.58, zt), (X + 1.5, 3.58, zb), (XE, 3.58, zt), (XE, 3.58, zb)], [[1, 0, 3, 2], [2, 3, 5, 4], [4, 5, 7, 6], [6, 7, 9, 8]], 'coat', '#aab2b2', ang=60); T.b2((X + .10, 2.60, zb), (XE, 2.66, zt), 'coat', '#c9cdc9', 0); T.b2((X + .07, 2.3, zb), (X + .12, 2.62, zt), 'coat', '#b9c0bd', 0)
    T.b2((XE - .08, .1, zb), (XE - .02, 2.62, zt), 'coat', '#b4bcb8', 0); [T.b2((XE - .10, 1.15, z - .85), (XE - .07, 2.15, z + .85), 'dark', '#040506', .01) for z in np.arange(zb + 1.6, zt - .6, 2.6)]; [T.b2((X, .1, z), (XE, 3.5, z + .06), 'coat', '#b4bcb8', 0) for z in (zb, zt - .06)]
    T.b2((X + .07, .15, zb), (XE - .06, .17, zt), 'cloth', '#4a5254', 0)
    for i, z in enumerate(np.arange(zb + 1.0, zt - .6, 2.6)): T.b2((XE - .62, .40, z - .95), (XE - .10, .52, z + .95), 'cloth', '#2f6f78' if i % 3 else '#a8552f', .03); T.b2((XE - .20, .52, z - .95), (XE - .10, 1.08, z + .95), 'cloth', '#2f6f78' if i % 3 else '#a8552f', .03); T.b2((XE - .55, .17, z - .85), (XE - .2, .40, z + .85), 'dark', INK, 0); T.cyl((X + 1.35, .17, z + 1.3), (X + 1.35, 2.6, z + 1.3), .02, 7, 'steel', '#d0a848')
    T.cyl((X + 1.9, 2.18, zb), (X + 1.9, 2.18, zt), .018, 6, 'steel', '#d0a848'); [T.hang((X + 1.9, 2.18, z), (X + 1.9, 2.17, z + .10), .16, .008) for z in np.arange(zb + .8, zt - .8, .9 if not LO else 2.7)]
    for i, z in enumerate(np.arange(zb + 1.6, zt - 1, 2.6)): on = i in (1, 3, 4, 5, 7, 8); T.sw((X + 1.5, 2.592, z), (.12, .012, 1.5), 'red' if on else 'black')
    [T.quad((XE - .105, 2.38, z), 1.9, .30, 'sign', 'pzs', (0, -P2, 0)) for z in (-204, -214.2)]; [dec(T, (X + .0, 1.75, z), .9, .9, 'star', 'w', z, .008) for z in (-203.7, -214.4)]; dec(T, (X, 1.0, -199), 2.0, 1.4, 'soot', 'w', 0, .012); dec(T, (X, .73, -209.0), .5, .5, 'n2', 'w', 0, .012)
    P('platform', 'casefall', 4.95, .13, -211.6, 0.1, 1.1, 1.1, 1.1); P('platform', 'bag', 6.4, .17, -206.2, .5); P('platform', 'case', 6.2, .17, -201.6, 1)
    # east of the train nothing can be seen: one black wall
    T.b2((8.0, 0, -222), (8.06, 4.5, -196), 'dark', '#040506', 0)
    # supervisor's corner: desk 2.0 x 1.0 x 1.1, radio, lamp on its bracket, keys, a mug gone cold
    b = boxes('radio')[0]; x, z = b['x'], b['z']; M.b2((x - 1, 1.02, z - .5), (x + 1, 1.10, z + .5), 'wood', '#9a6b42', .012); [M.b2((x + s * .97 - .03, 0, z - .47), (x + s * .97 + .03, 1.02, z + .47), 'wood', '#7c5333', .008) for s in (-1, 1)]; M.b2((x - .95, .1, z - .46), (x + .95, 1.02, z - .42), 'wood', '#7c5333', 0); M.b2((x + .3, .06, z - .4), (x + .92, 1.0, z + .46), 'wood', '#8b5f3a', .008); [M.b2((x + .34, .1 + i * .3, z + .455), (x + .88, .37 + i * .3, z + .48), 'wood', '#9a6b42', .006) for i in range(3)]; [M.b2((x + .54, .22 + i * .3, z + .48), (x + .68, .245 + i * .3, z + .50), 'steel', BRASS, .003) for i in range(3)]
    M.box((x - .1, 1.265, z - .10), (.62, .33, .26), 'wood', '#7c4a2a', .03, rot=(0, .12, 0)); R = Rm((0, .12, 0)); c = np.array((x - .1, 1.265, z - .10)); o = lambda v: tuple(c + R @ np.array(v)); M.quad(o((.10, .05, .134)), .34, .127, 'sign', 'dial', (0, .12, 0)); M.box(o((-.19, 0, .132)), (.18, .26, .012), 'cloth', '#b59a6a', .004, rot=(0, .12, 0)); [M.cyl(o((dx, -.09, .13)), o((dx, -.09, .165)), .028, 12, 'steel', BRASS, .004) for dx in (-.02, .10, .22)]; M.cyl(o((.27, .16, -.1)), o((.42, .82, -.16)), .004, 5, 'steel', '#d0d4d4'); M.tube([o((-.2, .165, 0)), o((-.2, .22, 0)), o((.2, .22, 0)), o((.2, .165, 0))], .012, 6, 'steel', BRASS)
    M.lathe([(.036, 0), (.040, .09)], 12, 'gloss', '#d8d4ca', (x + .45, 1.10, z + .1), capt=False); M.box((x + .72, 1.12, z - .15), (.26, .04, .34), 'coat', '#7c2d25', .006, rot=(0, .3, 0)); dec(M, (x - .55, 1.104, z + .22), .36, .48, 'paper', 'u', .3); dec(M, (x + .2, 1.104, z + .28), .5, .5, 'papers', 'u', 1.1); M.box((x + .1, 1.108, z + .33), (.13, .012, .01), 'coat', YEL, 0, rot=(0, .7, 0))
    scr(M, (x + .2, 2.2, Z0 + .03), 1.3, .87, 'cctv', 's', d=.05); M.b2((x - .95, 1.75, Z0 + .03), (x - .55, 2.35, Z0 + .10), 'coat', '#8a9296', .01); [M.b2((x - .90 + i * .11, 1.95 - j * .13, Z0 + .10), (x - .88 + i * .11, 2.02 - j * .13, Z0 + .13), 'steel', BRASS, 0) for i in range(4) for j in range(2)]; P('platform', 'chair', -5.8, 0, -219.6, .4); P('platform', 'walllamp', -7.77, 2.4, -219, P2) if 0 else None
    # lost things
    for n, x_, z_, y in (('case', -1.2, -203.6, .5), ('casefall', 2.6, -207.6, 1.), ('pram', 2.9, -215.8, 2.2), ('phone', .8, -211.4, 1), ('cups', -6.2, -204.4, 0), ('bin', -7.2, -208.4, P2), ('bin', -7.2, -211.6, P2), ('case', -4.9, -213.1, 2.), ('bag', .6, -200.0, 1.5), ('ext', -7.72, -217.2, P2)): P('platform', n, x_, .3 if n == 'ext' else 0, z_, y)
    for x_, z_, s, c, a in ((0, -199, 3, 'dust', 0), (-5, -203, 2.4, 'stain', 1), (1.6, -205, 1.6, 'papers', 0), (-.6, -212, 1.8, 'papers', 1), (2.4, -219, 2.8, 'stain', 2), (-4.2, -209, 3, 'dust', 1), (3, -211.4, 2.2, 'shards', 0), (3.4, -203.6, 2, 'shards', 1), (-2.6, -213.6, 2.8, 'crackA', 0), (.6, -207.4, 2.6, 'gravel', 1), (-6.4, -200.4, 2.2, 'gravel', 2), (1.4, -216, 1.6, 'confetti' if 0 else 'papers', 2.6)): dec(M, (x_, .005, z_), s, s, c, 'u', a)
    [dec(M, (-7.76, y, z), s, s * 1.3, 'stain', 'e', a, .012) for y, z, s, a in ((2.6, -203.4, 1.8, 0), (2.2, -213.6, 2.2, 1), (3, -218, 1.6, 2))]; litter(M, -7.2, 3.8, -221, -197, 60, 7, (.02, .12)); litter(M, -7.4, -4, -202.5, -198, 20, 8, (.04, .2), CR)
    occ = boxes('bench', z=(-222, -196)); bakez(M, occ, 16, 1.5); T.bake(14, 1.4, None); return [M, T]
if __name__ == '__main__': P = Place(); S = build(P); out('platform', S); places('platform', P)
