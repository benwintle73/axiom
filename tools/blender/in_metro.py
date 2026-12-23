# Linden Square station, ticket hall: x -15..15, z -156..-186, 5 m high. run: /opt/bl/v/bin/python tools/blender/in_metro.py /tmp/layout.json ; LO=1 again for phones
from in_lib import *
H = 5.0; TL, WT = '#1d6f73', '#dfe6e4'
def wall(M, f, pl, a0, a1, gaps=()):  # teal glazed base, a white ribbed upper wall, a lit cove; s = direction into the room
    s = 1 if f in 'se' else -1; ax = f in 'sn'
    def B(a, b, y0, y1, d0, d1, mat, t, bv=.006): lo, hi = ((a, y0, pl + s * d0), (b, y1, pl + s * d1)) if ax else ((pl + s * d0, y0, a), (pl + s * d1, y1, b)); M.b2(np.minimum(lo, hi), np.maximum(lo, hi), mat, t, bv)
    segs, c = [], a0
    for g0, g1 in sorted(gaps): segs.append((c, g0)); c = g1
    segs.append((c, a1))
    for a, b in segs:
        B(a, b, .14, 1.38, 0, .05, 'tile', TL, 0); B(a, b, 0, .14, 0, .07, 'dark', INK); B(a, b, 1.36, 1.44, 0, .075, 'steel', '#b9c0c2'); B(a, b, 1.44, 4.98, 0, .02, 'coat', '#b9c2c0', 0)
        n = max(1, int((b - a) / (.30 if not LO else .6)))
        for i in range(n): x = a + (b - a) * (i + .5) / n; w = (b - a) / n * .36; B(x - w, x + w, 1.46, 4.3, .02, .055, 'coat', WT, .012 if not LO else 0)
        B(a, b, 4.3, 4.42, 0, .22, 'coat', WT, .01)
def build(P):
    M, D = Mesh('w_metro'), Mesh('w_boards'); q = np.random.default_rng(9)
    wall(M, 'e', -14.8, -185.8, -156.2); wall(M, 'w', 14.8, -185.8, -156.2, [(-170.7, -165.3)]); wall(M, 'n', -156.2, -14.8, 14.8, [(-11, -7), (-2, 2), (7, 11)]); wall(M, 's', -185.8, -14.8, 14.8, [(-11.2, -6.8), (-2, 2), (6.8, 11.2)])
    for z, f in ((-156.2, 'n'), (-185.8, 's')):  # the cab opening
        s = 1 if f == 's' else -1; e = z + s * .1; M.b2((-2, 3.0, min(z, e)), (2, 4.98, max(z, e)), 'stone', STN, .01); [M.b2((x - .12, 0, min(z, z + s * .14)), (x + .12, 3.06, max(z, z + s * .14)), 'steel', '#8a9296', .01) for x in (-2.02, 2.02)]; neon(M, (0, 3.75, e), .42, 'station' if f == 'n' else 'civic', f, '#b8dcd8')
    # line map, lit, the one thing that still works
    M.b2((14.76, .14, -170.7), (14.8, 4.98, -165.3), 'coat', '#26343a', 0); M.b2((14.62, .9, -170.75), (14.78, 1.06, -165.25), 'steel', '#8a9296', .01); M.b2((14.62, 2.92, -170.75), (14.78, 3.06, -165.25), 'steel', '#8a9296', .01); scr(M, (14.76, 1.99, -168), 5.0, 1.8, 'map', 'w', d=.10); neon(M, (14.74, 3.5, -168), .40, 'linden', 'w', '#b8dcd8'); dec(M, (14.62, 1.7, -169.7), .9, .9, 'star', 'w', .3, .012)
    # two ways down, both shuttered
    for x in (-9, 9):
        for s in (-1, 1): M.b2((x + s * 2.2 - .12, 0, -185.8), (x + s * 2.2 + .12, 3.1, -185.55), 'steel', '#8a9296', .012)
        M.b2((x - 2.32, 3.0, -185.8), (x + 2.32, 3.72, -185.5), 'coat', '#20343c', .015); M.quad((x, 3.36, -185.49), 3.7, .62, 'sign', 'plat'); n = 20 if not LO else 10; M.b2((x - 2.1, 0, -185.8), (x + 2.1, 3.0, -185.78), 'dark', '#0a0c0d', 0)
        for i in range(n): y = 3.0 - (i + .5) * 3.0 / n; bow = .10 * np.exp(-((y - 1.1) / .5) ** 2) if x > 0 else 0; (x < 0 and i > n * .82) or M.box((x, y, -185.70 + bow), (4.1, 3.0 / n * .92, .035), 'steel', '#7f898c', 0, rot=(.22, 0, 0))
        x < 0 and [M.b2((x - 2.05, .0, -185.74), (x + 2.05, .52, -185.72), 'dark', '#050607', 0), chunk(M, (x + .6, .2, -185.5), (.7, .4, .4))]; dec(M, (x, 1.7, -185.62), 1.5, .45, 'lock', 's', .04 * np.sign(x), .02); dec(M, (x, .02, -184.6), 3.6, .44, 'hazard', 'u')
    # adverts on both ends, exits north
    for x, c in ((-9, 'ad_sky'), (9, 'ad_tree')): M.b2((x - 2, .14, -156.24), (x + 2, 4.98, -156.2), 'coat', '#26343a', 0); [scr(M, (x + d, 2.3, -156.22), 1.45, 2.55, k, 'n', d=.10) for d, k in ((-.95, c), (.95, 'pzv'))]
    scr(M, (-4.6, 2.4, -185.72), 1.45, 2.55, 'pzv', 's', d=.1); scr(M, (13.1, 2.4, -185.72), 1.45, 2.55, 'ad_ax', 's', d=.1); scr(M, (-14.72, 2.3, -173.2), 3.3, 1.85, 'pz', 'e', d=.1); dec(M, (-14.6, 2.6, -172.4), 1.3, 1.3, 'starB', 'e', 1, .012); scr(M, (-14.72, 2.3, -160.6), 1.45, 2.55, 'ad_ax', 'e', d=.1)
    # service lift call panel, x 2.5 beside the lift
    M.b2((2.34, .95, -185.74), (2.86, 1.75, -185.62), 'steel', '#8f999c', .015); M.b2((2.40, 1.02, -185.63), (2.80, 1.68, -185.605), 'dark', '#15191b', .008); M.quad((2.6, 1.46, -185.60), .26, .26, 'sign', 'btn_up'); M.sw((2.6, 1.20, -185.60), (.20, .035, .012), 'amber'); M.tube([(2.6, 1.75, -185.68), (2.6, 3.0, -185.68), (2.1, 3.12, -185.68)], .018, 6, 'steel'); dec(M, (2.6, 1.95, -185.72), .84, .25, 'slift', 's', 0, .02)
    # coffered ceiling, four panels down
    M.b2((-14.8, 4.98, -185.8), (14.8, 5.0, -156.2), 'dark', '#20282b', 0); gx, gz = np.linspace(-14.8, 14.8, 12), np.linspace(-185.8, -156.2, 12); gone = {(3, 6), (4, 6), (7, 3), (8, 3), (8, 4), (2, 8)}
    for x in gx: M.b2((x - .07, 4.72, -185.8), (x + .07, 4.98, -156.2), 'coat', WT, .01)
    for z in gz: M.b2((-14.8, 4.74, z - .07), (14.8, 4.98, z + .07), 'coat', WT, .01)
    for i in range(11):
        for j in range(11):
            x0, x1, z0, z1 = gx[i] + .10, gx[i + 1] - .10, gz[j] + .10, gz[j + 1] - .10
            if (i, j) in gone: M.box(((x0 + x1) / 2, 4.55, (z0 + z1) / 2), (x1 - x0, .03, z1 - z0), 'coat', '#c9d2d0', 0, rot=(q.normal(0, .25), 0, q.uniform(.3, .6))); M.tube([(x0 + .4, 4.98, z0 + .5), (x0 + .5, 4.3, z0 + .6), (x0 + .7, 3.9 + q.random() * .3, z0 + .6)], .014, 5, 'dark', INK); continue
            M.b2((x0, 4.90, z0), (x1, 4.94, z1), 'coat', '#c9d2d0', .01); (i + j) % 4 == 0 and M.lathe([(.16, 0), (.20, .05)], 12, 'dark', '#0c0f10', ((x0 + x1) / 2, 4.86, (z0 + z1) / 2))
    # pillars: pale stone drum in a square sleeve, a steel foot, a ring of light, a number
    for i, b in enumerate(boxes('metroPillar', z=(-186, -156))):
        x, z, h = b['x'], b['z'], .55; M.b2((x - h, 0, z - h), (x + h, .30, z + h), 'steel', '#7f898c', .02); hurt = i in (2, 5)
        for k in range(3):
            y0, y1 = .30 + k * 1.42, .30 + (k + 1) * 1.42 - .012; M.b2((x - h + .012, y0, z - h + .012), (x + h - .012, y1, z + h - .012), 'stone', STN if (i + k) % 3 else '#c9c5bb', .06)
        M.b2((x - h + .06, 4.56, z - h + .06), (x + h - .06, 4.98, z + h - .06), 'coat', '#20343c', .02); on = i in (1, 4, 6)
        for f, (cx, cz, w, d) in enumerate(((0, h - .03, 1.0, .02), (0, -h + .03, 1.0, .02), (h - .03, 0, .02, 1.0), (-h + .03, 0, .02, 1.0))): M.sw((x + cx, 4.64, z + cz), (w * .94 if w == 1. else w, .035, d * .94 if d == 1. else d), 'cool' if on else 'black')
        [dec(M, (x + (h if f == 'e' else -h if f == 'w' else 0), 2.45, z + (h if f == 's' else -h if f == 'n' else 0)), .62, .62, 'n1' if x < 0 else 'n2', f, 0, .004) for f in 'sn']; hurt and [dec(M, (x, 1.6, z + s * h), 1.05, 2.1, 'crackB', f, .1, .006) for s, f in ((1, 's'), (-1, 'n'))]; dec(M, (x, .006, z), 2.4, 2.4, 'dust', 'u', i)
        if i % 3 == 1: M.b2((x - h - .0, 1.0, z - .38), (x - h + .03, 2.5, z + .38), 'dark', INK, 0); M.quad((x - h - .012, 1.75, z), .72, 1.28, 'sign', 'pzv', (0, -P2, 0))
    # gantry over the gates, three departure boards on each side
    for x in (-13.2, 13.2, -4.8, 4.8): M.cyl((x, 3.95, -168.6), (x, 4.98, -168.6), .05, 10, 'steel', '#8a9296')
    M.b2((-13.4, 3.86, -168.75), (13.4, 3.98, -168.45), 'coat', '#20343c', .02); M.b2((-13.4, 2.78, -168.72), (13.4, 2.86, -168.48), 'coat', '#20343c', .015)
    for x in (-8.4, 0, 8.4):
        M.b2((x - 1.75, 2.80, -168.76), (x + 1.75, 3.92, -168.44), 'dark', '#0d1012', .02); D.quad((x, 3.36, -168.43), 3.0, 1.02, 'board', K.ATLAS['signs']['dep']); D.quad((x, 3.36, -168.77), 3.0, 1.02, 'board', K.ATLAS['signs']['dep'], (0, np.pi, 0))
    for x in (-4.3, 4.3): M.b2((x - 1.4, 3.05, -168.70), (x + 1.4, 3.65, -168.50), 'coat', '#20343c', .02); M.quad((x, 3.35, -168.49), 2.5, .47, 'sign', 'sq'); M.quad((x, 3.35, -168.71), 2.5, .47, 'sign', 'exit', (0, np.pi, 0))
    # gates torn out of the middle row: only their feet are left, one lies flat
    for x in (-3.2, -1.6, 0, 1.6, 3.2): M.b2((x - .14, 0, -171.1), (x + .14, .025, -170.1), 'steel', '#5c6468', .006); [M.cyl((x + dx, .02, z), (x + dx, .10, z), .018, 6, 'steel', '#7a5a44') for dx in (-.08, .08) for z in (-170.9, -170.3)]
    P('metro', 'gatedown', 1.0, 0, -172.6, .5)
    for x, z, y in ((-13.9, -164.2, 0), ): pass
    # fallen beam out of the east coffers, short litter, luggage of people who left in a hurry
    for n, x, z, y in (('case', -2.2, -160.6, .6), ('casefall', -1.0, -165.6, 2.2), ('case', 5.6, -172.8, 1.9), ('casefall', 7.2, -181.6, .3), ('pram', -11.8, -182.2, 2.1), ('phone', 1.9, -166.2, 1.), ('cups', -5.4, -174.0, 0), ('bin', -4.5, -163, 0), ('bin', 4.5, -178.6, 0), ('ext', 14.72, -163.0, 0), ('chairfall', 11.0, -171.9, 2.), ('bag', -8.1, -165.2, 1.4), ('potfall', 12.6, -158.0, 1.0), ('pot', -13.8, -157.3, 0), ('pot', 13.9, -184.7, 2)): k = 1.3 if n == 'pot' else 1; P('metro', n, x, .3 if n == 'ext' else 0, z, y if n != 'ext' else -P2, k, k, k)
    for x, z, s, c, a in ((0, -159, 3.6, 'dust', 0), (-6, -160, 2.0, 'papers', 1), (3, -163.4, 1.7, 'papers', 2), (-3.6, -168.6, 1.6, 'papers', 0), (9.8, -166, 2.0, 'papers', .4), (-10, -178, 1.8, 'papers', 2.4), (0, -171, 3.2, 'gravel', 0), (3.6, -174, 2.8, 'crackA', 0), (-3.0, -176.4, 3.0, 'crackB', 1), (8, -160.8, 2.6, 'stain', 0), (-12.4, -170, 3.2, 'stain', 1), (12.4, -171.8, 2.6, 'shards', 0), (-12.4, -163.6, 2.6, 'shards', 1), (6.8, -178, 3.2, 'soot', 0), (-7, -182, 3, 'dust', 1), (6, -183, 3, 'dust', 2), (0, -182, 2.8, 'gravel', 1.2)): dec(M, (x, .005, z), s, s, c, 'u', a)
    [dec(M, (x, .006, -157.8 if 0 else z), 1.0, 2.0, 'arrow', 'u', 0, .006, '#8a8c84') for x, z in ((-8.4, -166.6), (8.4, -166.6))]
    for x in (-.55, .55):  # tactile guide strips to the lift: short tiles, so that light is worked out near where it falls
        for k in range(47 if not LO else 24): d = 28. / (47 if not LO else 24); z = -157.0 - (k + .5) * d; M.b2((x - .15, 0, z - d / 2 + .008), (x + .15, .006, z + d / 2 - .008), 'dark', '#a98a3c', 0)
    litter(M, -12, 12, -184, -158, 80, 4, (.02, .13)); litter(M, 3, 8, -178, -172, 26, 5, (.04, .24)); litter(M, -8, -3, -171, -167, 18, 6, (.04, .2), '#c9d2d0')
    occ = boxes('booth', 'gate', 'ticket', 'bench', z=(-186, -156)); bakez(M, occ, 14, 1.6); D.bake(1, .1, None); return [M, D]
if __name__ == '__main__': P = Place(); S = build(P); out('metro', S); places('metro', P)
