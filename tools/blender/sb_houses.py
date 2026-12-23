# The houses of Alder Reach. Closed ones look to +z and fill their collision box exactly; the three homes and the school front stand in world directions (north -z) around their own centre.
# run: [LO=1] /opt/bl/v/bin/python tools/blender/sb_houses.py
from sb_lib import *
L = []; TR = '#f0eee6'; PL = '#9a948a'; DARK = '#5c6468'
def new(n): m = M(n); L.append(m); return m
def corners(m, W, D, y0, y1, t=TR, sides='frbl', w=.11):
    for k in sides: o, u, w_ = WALLS(W, D)[k]; m.ob(o, u, 0, w, y0, y1, 0, .03, 'paint', t, skip='i'); m.ob(o, u, w_ - w, w_, y0, y1, 0, .03, 'paint', t, skip='i')
def plinth(m, W, D, h=.42, sides='frbl', cut={}):
    for k in sides: o, u, w = WALLS(W, D)[k]; m.face(o, u, w, h, 'stone', PL, cut.get(k, ())); m.ob(o, u, 0, w, h - .04, h + .03, 0, .04, 'paint', TR, skip='i') if k not in cut else 0
def pipe(m, x, z, y1, tint=TR, n=(0, 0)): m.cyl((x + n[0] * .05, .15, z + n[1] * .05), (x + n[0] * .05, y1, z + n[1] * .05), .035, 6, 'metal', tint)
def chimney(m, x, z, y0, y1, w=.7): m.b2((x - w / 2, y0, z - w / 2), (x + w / 2, y1, z + w / 2), 'stone', '#b49a88', .01); m.b2((x - w / 2 - .06, y1 - .02, z - w / 2 - .06), (x + w / 2 + .06, y1 + .1, z + w / 2 + .06), 'stone', PL, .01); [m.lathe([(.11, 0), (.09, .3), (.11, .34)], 8, 'stone', '#a86a4c', (x + e * .16, y1 + .1, z)) for e in (-1, 1)]
def gable(m, axis, W, D, y, rise, ov=.42, fr=.32, sol=0, tint='#ffffff', trim=TR, grid=(4, 2)):  # ridge along `axis`; eave overhang ov, gable overhang fr
    if axis == 'z': w, d = W / 2, D / 2 + fr; P = lambda a, h, b: (a, h, b)
    else: w, d = D / 2, W / 2 + fr; P = lambda a, h, b: (b, h, -a)
    k = rise / w; e = w + ov; ye = y - ov * k + .16; yr = y + rise + .16
    for s in (1, -1):
        q = (P(s * e, ye, s * d), P(s * e, ye, -s * d), P(0, yr, -s * d), P(0, yr, s * d)); m.slope(*q, tint=tint, trim=trim)
        if sol == s or sol == 2: m.solar(*q, *grid)
        LO or m.tube([P(s * (e + .03), ye - .05, -d), P(s * (e + .03), ye - .05, d)], .055, 6, 'metal', trim)
    m.tube([P(0, yr + .01, -d - .01), P(0, yr + .01, d + .01)], .09, 6, 'stone', '#6c6e70')
def rail(m, o, u, a0, a1, y, h=.86, tint=TR):  # porch railing flush with the wall plane
    m.ob(o, u, a0, a1, y + h - .05, y + h, -.09, -.01, 'paint', tint); m.ob(o, u, a0, a1, y + .08, y + .13, -.08, -.02, 'paint', tint); n = max(1, round((a1 - a0) / (.24 if LO else .125)))
    for i in range(1, n): x = a0 + (a1 - a0) * i / n; m.ob(o, u, x - .018, x + .018, y + .13, y + h - .05, -.068, -.032, 'paint', tint, skip='tb')
def post(m, o, u, a, y0, y1, w=.15, tint=TR): m.ob(o, u, a - w / 2, a + w / 2, y0, y1, -w, 0, 'paint', tint); LO or [m.ob(o, u, a - w / 2 - .025, a + w / 2 + .025, y, y + .07, -w - .025, .025, 'paint', tint) for y in (y0 + .02, y1 - .32, y1 - .09)]
def porch(m, W, D, x0, x1, dp, fl=.5, ce=2.9, gate=None, tint=TR, door=(.3, 1.25), rect='door1', dc='#ffffff', wall='#ffffff', wins=(), mat='board'):
    o, u, _ = WALLS(W, D)['f']; zi = D / 2 - dp; oi = (-W / 2, 0, zi); A0, A1 = x0 + W / 2, x1 + W / 2
    H = [(A0 + a, b, A0 + c, d) for a, b, c, d in wins]; m.face((-W / 2 + A0, 0, zi), u, A1 - A0, ce, mat, wall, [(a - A0, b, c - A0, d) for a, b, c, d in H] + [(door[0], fl, door[1], fl + 2.1)], fl)
    for a, b, c, d in H: m.window(oi, u, a, b, c, d)
    m.door(oi, u, A0 + door[0], A0 + door[1], fl + 2.1, rect, dc, b0=fl)
    m.b2((x0, fl - .06, zi), (x1, fl, D / 2 - .005), 'wood', '#cfc4b4', 0); m.b2((x0, ce, zi), (x1, ce + .02, D / 2), 'paint', '#cfe0e2', 0); m.ob(o, u, A0, A1, ce - .24, ce + .02, -.16, 0, 'paint', tint)
    g0, g1 = gate; n = max(2, round((A1 - A0) / .3))
    m.ob(o, u, A0, A1, fl - .16, fl - .06, -.05, 0, 'paint', tint)
    for i in range(n): a = A0 + (A1 - A0) * i / n; m.ob(o, u, a + .02, a + (A1 - A0) / n - .02, 0, fl - .16, -.04, -.01, 'paint', '#c9c6ba', skip='tb')
    P = [A0 + .075, A0 + g0, A0 + g1, A1 - .075]; [post(m, o, u, a, 0, ce - .2) for a in P]; rail(m, o, u, P[0], P[1], fl); rail(m, o, u, P[2], P[3], fl)
    rail(m, o, u, P[1], P[2], fl, .72, '#d8d2c0'); m.ob(o, u, P[1] + .07, P[2] - .07, .02, .30, .0, .04, 'wood', '#b9a88e')  # the gate, shut, and a flood board under it
    for side, xx in (('l', x0), ('r', x1)):  # open ends of a porch that runs to the corner
        if abs(abs(xx) - W / 2) < .01:
            so, su, sw = WALLS(W, D)[side]; a0, a1 = (sw - dp, sw) if side == 'l' else (0, dp); rail(m, so, su, a0, a1, fl); m.ob(so, su, a0, a1, ce - .24, ce + .02, -.16, 0, 'paint', tint); m.ob(so, su, a0, a1, 0, fl - .06, -.05, -.01, 'paint', '#c9c6ba')
        else: m.ob((xx, 0, D / 2 if side == 'l' else zi), (0, 0, -1 if side == 'l' else 1), 0, dp, fl, ce, -.02, 0, 'paint' if mat != 'board' else mat, wall)
def dormer(m, x, z, y, w=1.7, h=1.35, dep=2.4, col='#ffffff', roof='#ffffff'):
    o = (x - w / 2, y, z); u = (1, 0, 0); m.face(o, u, w, h, 'board', col, [(.3, .25, w - .3, h - .12)]); m.window(o, u, .3, .25, w - .3, h - .12); m.poly(o, u, [(0, h), (w, h), (w / 2, h + .62)], 'board', col)
    m.add([(x + w / 2, y, z), (x + w / 2, y, z - dep), (x + w / 2, y + h, z - dep), (x + w / 2, y + h, z)], [[0, 1, 2, 3]], 'board', col); m.add([(x - w / 2, y, z - dep), (x - w / 2, y, z), (x - w / 2, y + h, z), (x - w / 2, y + h, z - dep)], [[0, 1, 2, 3]], 'board', col); e = w / 2 + .22; r = .62 * e / (w / 2)
    m.slope((x + e, y + h - .1, z + .25), (x + e, y + h - .1, z - dep), (x, y + h - .1 + r, z - dep), (x, y + h - .1 + r, z + .25), tint=roof, th=.09); m.slope((x - e, y + h - .1, z - dep), (x - e, y + h - .1, z + .25), (x, y + h - .1 + r, z + .25), (x, y + h - .1 + r, z - dep), tint=roof, th=.09)
def side(m, W, D, k, y0, y1, wins, a0=0, a1=None, mat='board', col='#ffffff', **kw):
    o, u, w = WALLS(W, D)[k]; a1 = w if a1 is None else a1; O = V3(*o) + V3(*u) * a0; m.face(O, u, a1 - a0, y1, mat, col, [(q[0] - a0, q[1], q[2] - a0, q[3]) for q in wins], y0); [m.window(o, u, *q[:4], **{**kw, **(q[4] if len(q) > 4 else {})}) for q in wins]
def alarm(m, o, u, a, b): m.ob(o, u, a - .14, a + .14, b - .1, b + .1, 0, .05, 'paint', '#d8dadc', skip='i')
# ---- A: gable to the street, porch across the whole front
def A(name, sol):
    m = new(name); W, D, dp, H = 9, 11, 2.0, 5.3; plinth(m, W, D, .5, 'b'); [m.face(V3(*o) + V3(*u) * a, u, D - dp, .5, 'stone', PL) for (o, u, w), a in ((WALLS(W, D)['r'], dp), (WALLS(W, D)['l'], 0))]
    porch(m, W, D, -4.5, 4.5, dp, .5, 2.9, (5.5, 6.9), door=(5.7, 6.7), rect='door1', wins=[(.8, 1.15, 2.0, 2.55), (2.6, 1.15, 3.8, 2.55), (7.3, 1.35, 8.2, 2.55)])
    side(m, W, D, 'f', 2.92, H, [(1.3, 3.5, 2.5, 4.9), (3.9, 3.5, 5.1, 4.9), (6.5, 3.5, 7.7, 4.9)]); side(m, W, D, 'r', .5, 2.92, [(3.4, 1.1, 4.8, 2.4), (7.2, 1.3, 8.4, 2.4)], dp); side(m, W, D, 'r', 2.92, H, [(1.4, 3.6, 2.6, 4.8), (6.4, 3.6, 7.6, 4.8)])
    side(m, W, D, 'l', .5, 2.92, [(2.4, 1.1, 3.8, 2.4), (6.3, 1.1, 7.5, 2.4)], 0, D - dp); side(m, W, D, 'l', 2.92, H, [(2.6, 3.6, 3.8, 4.8), (7.8, 3.6, 9, 4.8)]); side(m, W, D, 'b', .5, H, [(1, 1.1, 2.6, 2.4), (6.6, 1.3, 7.6, 2.4), (1.4, 3.6, 2.6, 4.8), (6, 3.6, 7.2, 4.8)]); o, u, w = WALLS(W, D)['b']; m.door(o, u, 4.1, 5.1, 2.5, 'door0', '#8a9a9a', b0=.42)
    rise = 3.5
    for k in 'fb': o, u, w = WALLS(W, D)[k]; m.poly(o, u, [(0, H), (w, H), (w / 2, H + rise)], 'board', '#ffffff'); m.window(o, u, w / 2 - .45, H + .75, w / 2 + .45, H + 1.75); m.ob(o, u, 0, w, H - .09, H + .06, 0, .035, 'paint', TR, skip='i')
    corners(m, W, D, .5, H, sides='b'); [m.ob(o, u, a, a + .11, y0, y1, 0, .03, 'paint', TR, skip='i') for (o, u, w), a, y0, y1 in [(WALLS(W, D)['f'], 0, 2.9, H), (WALLS(W, D)['f'], 8.89, 2.9, H), (WALLS(W, D)['r'], 0, 2.9, H), (WALLS(W, D)['r'], 10.89, .5, H), (WALLS(W, D)['l'], 0, .5, H), (WALLS(W, D)['l'], 10.89, 2.9, H)]]
    gable(m, 'z', W, D, H, rise, sol=sol, grid=(5, 3)); chimney(m, -1.4 * sol, -2.2, 6.6, 9.3); pipe(m, 4.5, -5.3, 5.1, n=(1, 0)); pipe(m, -4.5, -5.3, 5.1, n=(-1, 0)); return m
# ---- B: ridge along the street, two dormers, half a porch and a bay window
def B(name, sol):
    m = new(name); W, D, dp, H = 9, 11, 1.7, 4.3; plinth(m, W, D, .5, 'rb'); o, u, w = WALLS(W, D)['f']; m.face((1.2, 0, D / 2), u, 3.3, .5, 'stone', PL); lo, lu, lw = WALLS(W, D)['l']; m.face(lo, lu, D - dp, .5, 'stone', PL)
    porch(m, W, D, -4.5, 1.2, dp, .5, 2.8, (3.6, 4.9), door=(3.8, 4.8), rect='door0', wins=[(.7, 1.1, 2.9, 2.45)])
    side(m, W, D, 'f', .5, 2.82, [(6.5, 1.0, 8.4, 2.4, dict(bars=(3, 1), cell=6))], 5.7); side(m, W, D, 'f', 2.82, H, []); side(m, W, D, 'l', .5, 2.82, [(3, 1.1, 4.4, 2.4), (6.8, 1.1, 8.2, 2.4)], 0, D - dp); side(m, W, D, 'l', 2.82, H, [])
    side(m, W, D, 'r', .5, H, [(1.4, 1.1, 2.8, 2.4), (5, 1.1, 6.2, 2.4), (8, 1.4, 8.9, 2.4)]); side(m, W, D, 'b', .5, H, [(.9, 1.0, 3.1, 2.5, dict(bars=(3, 1))), (6.4, 1.2, 7.8, 2.4)]); o, u, w = WALLS(W, D)['b']; m.door(o, u, 4.1, 5.2, 2.55, 'door1', '#9aa79c', b0=.42)
    rise = 3.7
    for k in 'rl': o, u, w = WALLS(W, D)[k]; m.poly(o, u, [(0, H), (w, H), (w / 2, H + rise)], 'board', '#ffffff'); m.window(o, u, w / 2 - 1.5, H + .5, w / 2 - .4, H + 1.7); m.window(o, u, w / 2 + .4, H + .5, w / 2 + 1.5, H + 1.7); m.ob(o, u, 0, w, H - .09, H + .06, 0, .035, 'paint', TR, skip='i')
    corners(m, W, D, .5, H, sides='rb'); m.ob(*WALLS(W, D)['f'][:2], 5.7, 5.82, .5, 2.82, 0, .03, 'paint', TR, skip='i'); m.ob(*WALLS(W, D)['f'][:2], 8.89, 9, .5, H, 0, .03, 'paint', TR, skip='i'); m.ob(*WALLS(W, D)['f'][:2], 0, .11, 2.8, H, 0, .03, 'paint', TR, skip='i')
    gable(m, 'x', W, D, H, rise, sol=-1 if sol else 0, grid=(5, 3), fr=.3); [dormer(m, x, D / 2 - 1.15, H + .75) for x in (-2.2, 2.2)]; chimney(m, 3.1, -1.2, 6.8, 9.2); pipe(m, 4.5, 5.3, 4.1, n=(1, 0)); return m
# ---- C: the new kind: render below, timber above, one roof slope full of solar
def C(name, sol):
    m = new(name); W, D, H0, H1 = 9, 11, 6.5, 5.3; Y = 3.0; WH = '#e6e2d8'; k = dict(trim='#4a5256', head=False); H = lambda z: H1 + (H0 - H1) * (z + D / 2) / D
    side(m, W, D, 'f', 0, Y, [(6.2, .55, 8.4, 2.5, dict(bars=(2, 1), cell=2))], 5.2, mat='stone', col=WH, **k); o, u, w = WALLS(W, D)['f']
    m.face(o, u, 3.2, Y, 'stone', WH, [(.35, .0, 3.0, 2.45)]); m.ob(o, u, .35, 3.0, 0, 2.45, -.06, -.05, 'paint', '#8a8e8c', skip='iltbr'); m.pic(o, u, 1.675, 1.23, 2.65, 2.44, 'garage', -.045, tint='#c4c8c4', ao=.85); [m.ob(o, u, *q, 0, .03, 'metal', '#4a5256', skip='i') for q in ((.27, .35, 0, 2.52), (3.0, 3.08, 0, 2.52), (.35, 3.0, 2.45, 2.52))]
    zi = D / 2 - 1.3; m.face((-1.3, 0, zi), u, 2.0, 2.75, 'wood', '#b9a182', [(.4, .3, 1.45, 2.45)], .0); m.door((-1.3, 0, zi), u, .4, 1.45, 2.45, 'door2', '#d8a850', '#4a5256', b0=.3); [m.add([(x, 0, z0), (x, 0, z1), (x, 2.75, z1), (x, 2.75, z0)], [[0, 1, 2, 3]], 'stone', WH) for x, z0, z1 in ((-1.3, D / 2, zi), (.7, zi, D / 2))]; m.b2((-1.3, 2.75, zi), (.7, 3.0, D / 2 - .004), 'stone', WH, 0); m.b2((-1.3, .0, zi), (.7, .3, D / 2 - .5), 'concrete', '#b8b4ac', 0)
    m.b2((-1.28, 0, D / 2 - .42), (.68, .82, D / 2 - .01), 'concrete', '#a8a49c', .02); [m.leaf((x, 1.02 + r_(-.05, .15), D / 2 - .21), (0, .8, .6), .55, 'green', roll=r_(-.5, .5), ao=.8) for x in np.linspace(-1.05, .45, 3 if LO else 7)]
    for q, ws in (('r', [(2, 1.0, 4.6, 2.2, dict(bars=(3, 1)))]), ('l', [(7, 1.0, 8.4, 2.2)]), ('b', [(5.4, .5, 8.3, 2.5, dict(bars=(3, 1), cell=0)), (1.2, 1.3, 2.4, 2.4)])): side(m, W, D, q, 0, Y, ws, mat='stone', col=WH, **k)
    o, u, w = WALLS(W, D)['f']; bx = 3.8; m.face((-W / 2 + bx, 0, D / 2), u, W - bx, H0, 'wood', '#a89478', [(1.0, 3.7, 4.2, 5.5)], Y); m.window((-W / 2 + bx, 0, D / 2), u, 1.0, 3.7, 4.2, 5.5, bars=(4, 1), **k)  # upper floor, balcony cut out at the left
    zb = D / 2 - 1.6; m.face((-W / 2, 0, zb), u, bx, H0 - .15, 'wood', '#a89478', [(.5, 3.12, 3.1, 5.4)], Y); m.window((-W / 2, 0, zb), u, .5, 3.12, 3.1, 5.4, bars=(3, 1), cell=0, sill=False, **k); m.add([(-W / 2 + bx, Y, zb), (-W / 2 + bx, Y, D / 2), (-W / 2 + bx, H0, D / 2), (-W / 2 + bx, H0, zb)][::-1], [[0, 1, 2, 3]], 'stone', WH); m.b2((-W / 2, Y - .12, zb), (-W / 2 + bx, Y, D / 2 - .003), 'concrete', '#b8b4ac', 0); m.ob(o, u, 0, bx, Y - .14, Y + .03, -.05, .03, 'metal', '#4a5256')
    for i in range(6 if LO else 14): a = .06 + (bx - .12) * i / (5 if LO else 13); m.ob(o, u, a - .012, a + .012, Y, Y + 1.0, -.05, -.02, 'metal', '#4a5256', skip='tb')
    m.ob(o, u, 0, bx, Y + 1.0, Y + 1.05, -.07, 0, 'wood', '#a89478'); so, su, sw = WALLS(W, D)['l']; m.ob(so, su, sw - 1.6, sw, Y + 1.0, Y + 1.05, -.07, 0, 'wood', '#a89478'); [m.ob(so, su, sw - 1.6 + a - .012, sw - 1.6 + a + .012, Y, Y + 1.0, -.05, -.02, 'metal', '#4a5256', skip='tb') for a in np.arange(.2, 1.5, .5 if LO else .26)]
    for q in 'rlb':
        o, u, w = WALLS(W, D)[q]; ws = dict(r=[(2.2, 3.8, 3.6, 5.1), (7.4, 3.8, 8.8, 4.8)], l=[(2, 3.8, 3.4, 4.9), (6, 3.8, 7.2, 5.0)], b=[(1.5, 3.8, 3.4, 4.9), (5.6, 3.8, 7.5, 4.9)])[q]; a1 = w - 1.6 if q == 'l' else w; m.face(o, u, a1, H1, 'wood', '#a89478', ws, Y); [m.window(o, u, *x, bars=(2, 1), **k) for x in ws]
        if q != 'b': z = lambda a: (D / 2 - a) if q == 'r' else (-D / 2 + a); a1 = w; m.poly(o, u, [(0, H1), (w, H1), (w, H(z(w))), (0, H(z(0)))][:4] if abs(H(z(0)) - H1) > .01 else [(0, H1), (w, H1), (w, H0)], 'wood', '#a89478') if q == 'r' else m.poly(o, u, [(0, H1), (w, H1), (w, H0)], 'wood', '#a89478')
        m.ob(o, u, 0, w, Y - .06, Y + .06, 0, .03, 'metal', '#4a5256', skip='i')
    x, z0, z1 = W / 2 + .35, D / 2 + .5, -D / 2 - .4; q = ((x, H(z1) + .1, z1), (-x, H(z1) + .1, z1), (-x, H(z0) + .1, z0), (x, H(z0) + .1, z0)); m.slope(*q, mat='metal', tint='#6c7478', th=.26, trim='#4a5256'); sol and m.solar(*q, 5, 4, .08, .92, .1, .9); pipe(m, 4.5, -5.35, 5.2, '#4a5256', (1, 0)); return m
# ---- W: eleven metres wide, a gable wing to the street and a garage
def Wd(name):
    m = new(name); W, D, H, dp = 11, 9, 4.9, 1.8; plinth(m, W, D, .5, 'rlb', {}); 
    porch(m, W, D, -5.0, 1.0, dp, .5, 2.8, (3.9, 5.2), door=(4.1, 5.1), rect='door1', wins=[(.7, 1.1, 2.9, 2.45)]); m.face((-5.5, 0, D / 2), (1, 0, 0), .5, 2.82, 'board', '#ffffff'); o, u, w = WALLS(W, D)['f']
    side(m, W, D, 'f', 0, 2.82, [(7.0, .0, 10.4, 2.4)], 6.5) if False else m.face((1.0, 0, D / 2), u, 4.5, 2.82, 'board', '#ffffff', [(.55, 0, 3.95, 2.4)]); m.pic(o, u, 6.5 + 2.25, 1.2, 3.4, 2.4, 'garage', -.05, tint='#cfd6d4', ao=.85); [m.ob(o, u, *q, -.05, .035, 'paint', TR, skip='i') for q in ((6.93, 7.05, 0, 2.52), (10.45, 10.57, 0, 2.52), (7.05, 10.45, 2.4, 2.52))]
    side(m, W, D, 'f', 2.82, H, [(1.4, 3.4, 2.6, 4.5), (4.0, 3.4, 5.2, 4.5), (7.2, 3.3, 8.4, 4.6), (9.0, 3.3, 10.2, 4.6)]); side(m, W, D, 'r', .5, H, [(2, 1.1, 3.4, 2.4), (5.8, 1.1, 7, 2.4), (3.6, 3.4, 5.2, 4.5)]); side(m, W, D, 'l', .5, H, [(2, 1.1, 3.4, 2.4), (5.4, 1.1, 6.6, 2.4), (3.6, 3.4, 5.2, 4.5)]); side(m, W, D, 'b', .5, H, [(1.2, 1, 3.4, 2.5, dict(bars=(3, 1), cell=0)), (7.6, 1.2, 9, 2.4), (2, 3.4, 3.4, 4.5), (7.6, 3.4, 9, 4.5)]); bo, bu, bw = WALLS(W, D)['b']; m.door(bo, bu, 5.0, 6.0, 2.5, 'door0', '#8a9a9a', b0=.42)
    for k in 'rl': o, u, w = WALLS(W, D)[k]; m.poly(o, u, [(0, H), (w, H), (w / 2, H + 3.1)], 'board', '#ffffff'); m.window(o, u, w / 2 - .45, H + .8, w / 2 + .45, H + 1.8); m.ob(o, u, 0, w, H - .09, H + .06, 0, .035, 'paint', TR, skip='i')
    o, u, w = WALLS(W, D)['f']; m.poly(o, u, [(6.5, H), (11, H), (8.75, H + 2.1)], 'board', '#ffffff'); m.window(o, u, 8.4, H + .4, 9.1, H + 1.2); m.ob(o, u, 6.5, 11, H - .09, H + .06, 0, .035, 'paint', TR, skip='i'); corners(m, W, D, .5, H)
    gable(m, 'x', W, D, H, 3.1, sol=-1, grid=(6, 2), fr=.3); xw, e, r = 3.25, 2.65, 2.1 * 2.65 / 2.25; ye = H - .4 * 2.1 / 2.25 + .17; za, zb = D / 2 + .34, 1.2
    m.slope((xw + e, ye, za), (xw + e, ye, zb), (xw, ye + r, zb - 1), (xw, ye + r, za)); m.slope((xw - e, ye, zb), (xw - e, ye, za), (xw, ye + r, za), (xw, ye + r, zb - 1)); chimney(m, -3, -1, 6.4, 8.9); return m
A('A1', 1); A('A2', -1); B('B1', 1); B('B2', 0); C('C1', 1); Wd('W1')
# ---- homes: outer skins of layout.homes, in world directions. holes: HOLES + door gaps, same numbers as inside/shell.js and layout.js
WIN = json.loads(__import__('subprocess').check_output(['node', '--input-type=module', '-e', "import('%s').then(m=>console.log(JSON.stringify(m.WINDOWS)))" % os.path.abspath(os.path.join(HERE, '../../src/level/suburb/inside/shell.js'))]))
def shell(m, cx, cz, hx, hz, home, doors, mat, col, trim, H=3.0, **kw):  # returns wall frames by compass side; along-coordinates grow with x or z on s and w, shrink on n and e
    W, D = 2 * hx + .24, 2 * hz + .24; F = WALLS(W, D); Fr = dict(s=F['f'], e=F['r'], n=F['b'], w=F['l']); al = dict(s=lambda v: v - cx + W / 2, n=lambda v: cx + W / 2 - v, w=lambda v: v - cz + D / 2, e=lambda v: cz + D / 2 - v); Q = {}
    for k, (o, u, w) in Fr.items():
        hs = [(*sorted((al[k](q['a']), al[k](q['b']))), q) for q in WIN[home] if q['side'] == k]; ds = [tuple(sorted((al[k](a), al[k](b)))) for a, b in doors.get(k, [])]; Q[k] = (o, u, w, al[k], hs, ds)
        m.face(o, u, w, H, mat, col, [(a, q['y0'], b, q['y1']) for a, b, q in hs] + [(a, 0, b, 2.3) for a, b in ds])
        for a, b, q in hs: m.window(o, u, a, q['y0'], b, q['y1'], trim, real=True, **kw)
        for a, b in ds:
            m.ob(o, u, a - .13, a, 0, 2.43, 0, .04, 'paint', trim, skip='i'); m.ob(o, u, b, b + .13, 0, 2.43, 0, .04, 'paint', trim, skip='i'); m.ob(o, u, a, b, 2.3, 2.43, 0, .04, 'paint', trim, skip='ilr'); C_ = lambda x, y, d: V3(*o) + V3(*u) * x + UP * y + np.cross(V3(*u), UP) * d
            for p, q in (((b, 0), (b, 2.3)), ((b, 2.3), (a, 2.3)), ((a, 2.3), (a, 0))): m.add([C_(*p, 0), C_(*q, 0), C_(*q, -.12), C_(*p, -.12)], [[0, 1, 2, 3]], 'paint', trim)
            m.ob(o, u, a, b, 0, .30, -.10, -.05, 'wood', '#c8b69a')  # the flood board that keeps the floor dry
    return Q, W, D
def upper(m, W, D, k, wins, y0, y1, mat, col, trim, **kw): o, u, w = dict(s=WALLS(W, D)['f'], e=WALLS(W, D)['r'], n=WALLS(W, D)['b'], w=WALLS(W, D)['l'])[k]; m.face(o, u, w, y1, mat, col, [q[:4] for q in wins], y0); [m.window(o, u, *q[:4], trim, **{**kw, **(q[4] if len(q) > 4 else {})}) for q in wins]; return o, u, w
LAMP = dict(lamp=1., cell=0, grime=.35)
# Teo and Lena Marrin: blue boards, white trim, roses round the door, a weather vane of welded spoons
m = new('marrin'); BL = '#6d9dbb'; Q, W, D = shell(m, -34, 24, 6, 5, 'marrin', dict(n=[(-35.2, -34)], s=[(-31, -29.8)]), 'board', BL, TR); H = 5.3
for k, (o, u, w, al, hs, ds) in Q.items():
    c = [(0, w)]; [m.ob(o, u, a, b, .0, .3, 0, .03, 'stone', PL, skip='i') for a, b in ([(0, ds[0][0] - .13), (ds[0][1] + .13, w)] if ds else [(0, w)])]; m.ob(o, u, 0, .12, .3, H, 0, .03, 'paint', TR, skip='i'); m.ob(o, u, w - .12, w, .3, H, 0, .03, 'paint', TR, skip='i'); m.ob(o, u, 0, w, 2.92, 3.08, 0, .035, 'paint', TR, skip='i')
upper(m, W, D, 'n', [(1.6, 3.6, 2.9, 4.9), (4.6, 3.6, 5.9, 4.9), (8.6, 3.55, 10.2, 4.95, LAMP)], 3, H, 'board', BL, TR); upper(m, W, D, 's', [(2, 3.6, 3.3, 4.9), (8.4, 3.6, 9.7, 4.9)], 3, H, 'board', BL, TR); upper(m, W, D, 'e', [(2.0, 3.6, 3.2, 4.9), (6.6, 3.6, 7.8, 4.9)], 3, H, 'board', BL, TR); upper(m, W, D, 'w', [(4, 3.6, 5.2, 4.9)], 3, H, 'board', BL, TR)
for k in 'ew': o, u, w = Q[k][:3]; m.poly(o, u, [(0, H), (w, H), (w / 2, H + 3.2)], 'board', BL); m.window(o, u, w / 2 - .5, H + .7, w / 2 + .5, H + 1.8, TR, **(LAMP if k == 'e' else {})); m.ob(o, u, 0, w, H - .09, H + .06, 0, .035, 'paint', TR, skip='i')
gable(m, 'x', W, D, H, 3.2, sol=1, grid=(6, 2), tint='#dfe4ea'); chimney(m, 3.4, .9, 7, 9.2); o, u, w, al, hs, ds = Q['n']; da = (ds[0][0] + ds[0][1]) / 2
m.b2((-da + W / 2 - 1.15, 2.62, -D / 2 - .85), (-da + W / 2 + 1.15, 2.72, -D / 2), 'paint', TR, .01); q = [(-da + W / 2 + 1.25, 2.72, -D / 2 - .95), (-da + W / 2 - 1.25, 2.72, -D / 2 - .95), (-da + W / 2 - 1.25, 3.15, -D / 2), (-da + W / 2 + 1.25, 3.15, -D / 2)]; m.slope(*q, th=.06)
[m.strut((-da + W / 2 + s * 1.05, 1.9, -D / 2 - .02), (-da + W / 2 + s * 1.05, 2.62, -D / 2 - .7), .07, .07, 'paint', TR) for s in (-1, 1)]
x0 = -da + W / 2
def roses(m, P, n, w=.5, spread=.16, nz=(0, .25, -1)):  # climbing roses along a path on a wall that faces nz
    P = np.array(P, float); L_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    for i in range(n // (2 if LO else 1)): t = rng.random() * L_[-1]; p = np.array([np.interp(t, L_, P[:, k]) for k in range(3)]) + rng.normal(0, spread, 3) * (1, 1, .3); f = V3(*nz) + rng.normal(0, .35, 3); m.leaf(p, f, w * r_(.7, 1.25) * (1.3 if LO else 1), rng.choice(['rose0', 'rose1', 'rose0', 'ivy']), ao=r_(.6, 1.))
z = -D / 2 - .10; roses(m, [(x0 + 1.0, .2, z), (x0 + .95, 1.4, z), (x0 + 1.0, 2.5, z), (x0 + .7, 2.9, z - .5), (x0, 3.2, z - .6), (x0 - .7, 2.9, z - .5), (x0 - 1.0, 2.5, z), (x0 - 1.05, 1.3, z), (x0 - 1.0, .2, z)], 120, .46, .13); roses(m, [(x0 - 1.0, 2.6, z), (x0 - 1.9, 3.1, z), (x0 - 3.2, 3.2, z), (x0 - 4.3, 3.5, z), (x0 - 4.9, 4.4, z)], 90, .5, .17); [m.tube([(x0 + s * 1.0, .05, z + .04), (x0 + s * .96, 1.2, z + .02), (x0 + s * 1.02, 2.4, z)], .025, 5, 'bark', '#8a7a6a') for s in (-1, 1)]
m.cyl((-3.6, 8.5, 0), (-3.6, 9.7, 0), .02, 5, 'metal', '#6a6e70'); m.strut((-4.1, 9.35, 0), (-3.1, 9.35, 0), .02, .02, 'metal', '#8a8e90'); m.add([(-4.15, 9.35, 0), (-3.75, 9.35, 0), (-3.6, 9.62, 0), (-3.95, 9.75, 0), (-4.3, 9.6, 0)], [[0, 1, 2, 3, 4], [4, 3, 2, 1, 0]], 'metal', '#b8a070')  # a fish
# Rana and Idris Haddad: warm render, green shutters, the glass garden room to the north, a kite on the roof
m = new('haddad'); CR, GR = '#ddd0b4', '#5d7f6c'; Q, W, D = shell(m, 34, 43, 6, 5, 'haddad', dict(n=[(36, 37.2)], w=[(43.2, 44.8)]), 'stone', CR, TR); H = 5.2
for k, (o, u, w, al, hs, ds) in Q.items():
    m.ob(o, u, 0, w, 2.92, 3.06, 0, .035, 'paint', TR, skip='i')
    for a, b, q in hs:
        for x in (a - .62, b + .12): m.ob(o, u, x, x + .5, q['y0'] - .02, q['y1'] + .08, 0, .035, 'paint', GR, skip='i'); LO or [m.ob(o, u, x + .05, x + .45, y, y + .05, .03, .045, 'paint', '#4d6c5b', skip='i') for y in np.arange(q['y0'] + .06, q['y1'], .12)]
upper(m, W, D, 'w', [(1.8, 3.6, 3.2, 4.8), (5.6, 3.55, 7.4, 4.9, LAMP)], 3, H, 'stone', CR, TR); upper(m, W, D, 'n', [(1.6, 3.6, 3, 4.8), (5.4, 3.6, 6.8, 4.8, LAMP), (9, 3.6, 10.4, 4.8)], 3, H, 'stone', CR, TR); upper(m, W, D, 's', [(2, 3.6, 3.4, 4.8), (8.4, 3.6, 9.8, 4.8)], 3, H, 'stone', CR, TR); upper(m, W, D, 'e', [(4, 3.6, 5.4, 4.8)], 3, H, 'stone', CR, TR)
hx, hz, ov, r = W / 2, D / 2, .5, 2.6; ye = H + .05; a, b = hx + ov, hz + ov; rg = a - b  # hipped roof
m.slope((-a, ye, b), (a, ye, b), (rg, ye + r, 0), (-rg, ye + r, 0), tint='#e8c4a8'); m.slope((a, ye, -b), (-a, ye, -b), (-rg, ye + r, 0), (rg, ye + r, 0), tint='#e8c4a8'); m.slope((a, ye, b), (a, ye, -b), (rg, ye + r, 0), (rg, ye + r, 0), tint='#e8c4a8'); m.slope((-a, ye, -b), (-a, ye, b), (-rg, ye + r, 0), (-rg, ye + r, 0), tint='#e8c4a8'); m.solar((-a, ye, b), (a, ye, b), (rg, ye + r, 0), (-rg, ye + r, 0), 5, 2, .3, .7, .15, .8)
# garden room: x 32.6..39.6, z 31.9..38 in world, local minus (34, 43). posts of the layout at (33.4, 35.6) and (38.8, 35.6). Everything a head can touch is above 2.1 m
WF = '#e9ece8'; X0, X1, Zf, Zw = -1.5, 5.7, -11.0, -D / 2; y0, y1 = 2.62, 3.75
for x, zz in ((-.6, -7.4), (4.8, -7.4)): m.b2((x - .12, 0, zz - .12), (x + .12, 2.6, zz + .12), 'metal', WF, .015); [m.strut((x, 2.0, zz), (x + s * .8, 2.62, zz), .05, .05, 'metal', WF) for s in (-1, 1)]; m.strut((x, 1.9, zz), (x, 2.55, zz - 1.0), .05, .05, 'metal', WF)
yz = lambda zz: y1 + (y0 - y1) * (zz - Zw) / (Zf - Zw)
for i in range(9): x = X0 + (X1 - X0) * i / 8; m.strut((x, yz(Zw), Zw), (x, yz(Zf), Zf), .045, .07, 'metal', WF)
for zz in (Zw - .03, -7.4, Zf): m.strut((X0, yz(zz) - .06, zz), (X1, yz(zz) - .06, zz), .07, .12, 'metal', WF)
LO or [m.strut((X0, yz(zz), zz), (X1, yz(zz), zz), .025, .03, 'metal', WF) for zz in (-6.2, -8.6, -9.8)]
for i in range(8):
    for j, (za, zb) in enumerate(((Zw, -6.2), (-6.2, -7.4), (-7.4, -8.6), (-8.6, -9.8), (-9.8, Zf))):
        if (i * 7 + j * 3) % 11 == 4: continue
        xa, xb = X0 + (X1 - X0) * i / 8, X0 + (X1 - X0) * (i + 1) / 8; m.add([(xb, yz(za) + .03, za), (xb, yz(zb) + .03, zb), (xa, yz(zb) + .03, zb), (xa, yz(za) + .03, za)], [[0, 1, 2, 3]], 'glass', '#ffffff', uv=[[(0, 0)] * 4], ao=1.)
for s, x in ((1, X1), (-1, X0)):  # glazed gables hang to 2.15 m, the panes below are long gone
    m.strut((x, 2.15, Zw), (x, 2.15, Zf), .05, .05, 'metal', WF); [m.strut((x, 2.15, zz), (x, yz(zz), zz), .035, .035, 'metal', WF) for zz in np.linspace(Zw, Zf, 6)]; q = [(x, 2.15, Zf), (x, 2.15, Zw), (x, y1, Zw), (x, y0, Zf)]; m.add(q[::s], [[0, 1, 2, 3]], 'glass', '#ffffff', uv=[[(0, 0)] * 4], ao=1.)
m.b2((2.05, 2.28, -7.62), (2.35, 2.62, -7.32), 'metal', '#3e4648', .02); m.warm((2.2, 2.36, -7.47), (.2, .16, .2)); m.cyl((2.2, 2.6, -7.47), (2.2, yz(-7.47), -7.47), .01, 4, 'metal', '#3e4648')  # the lamp in the garden room
for i in range(34 if LO else 80): x = r_(X0, X1); zz = rng.choice([Zf, -7.4, -9.2, Zw - .1]); m.leaf((x, yz(zz) - r_(.12, .42), zz + rng.normal(0, .08)), (rng.normal(0, .4), .5, -.6), r_(.16, .30), 'ivy', h=r_(.45, .95), roll=rng.normal(0, .2), face=(rng.normal(0, .6), .1, -1), ao=.8)
for x, zz in ((-.6, -7.4), (4.8, -7.4)): [m.leaf((x + rng.normal(0, .06), y, zz + rng.normal(0, .06)), (rng.normal(0, 1), .2, rng.normal(0, 1)), .3, 'ivy', ao=.7) for y in np.linspace(.4, 2.5, 5 if LO else 14)]
for x in ((1.2, 3.4) if LO else (.2, 1.2, 3.4, 4.2)): m.lathe([(.05, 0), (.15, .05), (.17, .2)], 8, 'rubber', '#a0785a', (x, 2.14, -9.4)); [m.tube([(x + .15 * np.cos(t), 2.33, -9.4 + .15 * np.sin(t)), (x, yz(-9.4), -9.4)], .004, 3, 'rubber') for t in (0, 2.1, 4.2)]; [m.leaf((x + rng.normal(0, .1), 2.42, -9.4 + rng.normal(0, .1)), (rng.normal(0, .5), .8, -.5), .42, 'green', ao=.9) for _ in range(3)]
m.add([(3.2, 7.35, .9), (3.75, 7.5, .5), (3.6, 7.9, .3), (3.0, 7.62, .7)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'fabric', '#c8503c'); m.tube([(3.2, 7.35, .9), (3.1, 6.9, 1.6), (3.35, 6.4, 2.5), (3.2, 5.7, 3.6), (3.4, 5.0, 5.8)], .012, 4, 'fabric', '#e8b850')
# Ilse Brandt: white and shut. Steel shutters over everything; upstairs one has jammed
m = new('brandt'); WH = '#eceae4'; ST = '#7c878e'; Q, W, D = shell(m, 34, -25, 6, 5, 'brandt', dict(s=[(33.2, 34.8)]), 'stone', WH, ST, head=False); H = 6.3; SH = dict(trim=ST, head=False, bars=(1, 1), sill=True)
def shutter(m, o, u, a0, b0, a1, b1, gap=0., lamp=0., d0=.03):  # rolled down to b0 + gap; the box above
    n = int((b1 - b0 - gap) / (.18 if LO else .09)); s = (b1 - b0 - gap) / n
    for i in range(n): m.ob(o, u, a0, a1, b0 + gap + i * s + .008, b0 + gap + (i + 1) * s, d0 - .02, d0, 'metal', '#a8b2b8', skip='ilr')
    m.ob(o, u, a0, a1, b0 + gap, b1, d0 - .03, d0 - .02, 'metal', '#5c6468', skip='ilr'); m.ob(o, u, a0 - .06, a0, b0, b1, d0 - .03, d0 + .02, 'metal', ST); m.ob(o, u, a1, a1 + .06, b0, b1, d0 - .03, d0 + .02, 'metal', ST); m.ob(o, u, a0 - .08, a1 + .08, b1 - .03, b1 + .17, -.02, .05, 'metal', ST)
    if lamp and not gap: m.ob(o, u, a0 + .02, a1 - .02, b0 + .002, b0 + .022, d0 - .02, d0 + .002, 'warm', (.55 * lamp,) * 3, uv=[[(0, 0)] * 4] * 6, ao=1.)
for k, (o, u, w, al, hs, ds) in Q.items(): [shutter(m, o, u, a, q['y0'], b, q['y1'], 0, 1 if q.get('lamp') else 0, .02) for a, b, q in hs]; m.ob(o, u, 0, w, 2.94, 3.04, 0, .03, 'metal', ST, skip='i')
for k, ws in dict(s=[(1.4, 3.7, 3.4, 5.3), (5.0, 3.7, 7.0, 5.3, 1), (8.6, 3.7, 10.6, 5.3)], w=[(2, 3.7, 3.8, 5.3, 1), (6.4, 3.7, 8.2, 5.3)], n=[(2, 3.7, 4, 5.3), (7, 3.7, 9, 5.3)], e=[(3, 3.7, 5, 5.3), (6.6, 3.7, 8, 5.3)]).items():
    o, u, w = upper(m, W, D, k, [(*q[:4], LAMP if len(q) > 4 else {}) for q in ws], 3, H, 'stone', WH, **SH); [shutter(m, o, u, *q[:4], gap=.78 if len(q) > 4 else 0, d0=.0) for q in ws]; m.ob(o, u, -.05, w + .05, H - .05, H + .22, -.3, .05, 'metal', ST)
m.face((-W / 2, H - .02, D / 2), (1, 0, 0), .01, .01, 'stone', WH); m.add([(-W / 2, H, D / 2), (W / 2, H, D / 2), (W / 2, H, -D / 2), (-W / 2, H, -D / 2)], [[0, 1, 2, 3]], 'concrete', '#8a8a86')
o, u, w, al, hs, ds = Q['s']; a, b = ds[0]; m.b2((-1.6, 2.62, D / 2), (1.6, 2.74, D / 2 + 1.0), 'stone', WH, .01); m.ob(o, u, b + .35, b + .60, 1.15, 1.55, 0, .04, 'metal', '#3c4448', skip='i'); m.ob(o, u, b + .40, b + .55, 1.40, 1.50, .035, .045, 'warm', (.9, .02, .0), uv=[[(0, 0)] * 4] * 6, ao=1.); m.pic(o, u, b + 1.2, 1.7, .22, .22, 'n5', .012)
m.tube([(-7.0, .12, 7.4), (-7.0, .06, 6.5), (-6.6, .06, 5.6), (-5.9, .1, D / 2 + .05), (-5.9, 2.9, D / 2 + .05)], .03, 5, 'rubber', '#8a8e90')  # the cable from the street cabinet
[m.ob(o, u, a_, a_ + .02, .05, 2.9, 0, .06, 'rubber', '#8a8e90', skip='i') for a_ in (.1,)]
m = new('brandtDoor'); m.b2((-.8, -1.15, -.03), (.8, 1.15, .03), 'metal', '#9aa4aa', .008); [m.b2((-.76, -1.1 + i * .185, .03), (.76, -.95 + i * .185, .042), 'metal', '#aeb8be', .006) for i in range(12)]; m.b2((-.8, -1.15, .03), (.8, -1.08, .055), 'rubber', b=0); m.quad((.0, .35, .05), .42, .59, 'card', 'notice')
# ---- school front. Origin (0, 0, -43.8), outer face of the front hall; looks to +z
m = new('school'); PA, CO = '#e9e5da', ['#e2b04a', '#cf6a4c', '#5f93a8', '#7fa56a', '#d98a9a']; o, u = (-14, 0, 0), (1, 0, 0); hs = [(q['a'] + 14, q['y0'], q['b'] + 14, q['y1']) for q in WIN['school']]; MT = '#5a6468'
m.face(o, u, 28, 3.6, 'stone', PA, hs + [(12, 0, 16, 2.8)]); [m.window(o, u, *q, MT, real=True, head=False) for q in hs]; m.ob(o, u, 11.86, 12, 0, 2.94, 0, .04, 'metal', MT, skip='i'); m.ob(o, u, 16, 16.14, 0, 2.94, 0, .04, 'metal', MT, skip='i'); m.ob(o, u, 12, 16, 2.8, 2.94, 0, .04, 'metal', MT, skip='ilr')
for p, q in (((16, 0), (16, 2.8)), ((16, 2.8), (12, 2.8)), ((12, 2.8), (12, 0))): m.add([(p[0] - 14, p[1], 0), (q[0] - 14, q[1], 0), (q[0] - 14, q[1], -.2), (p[0] - 14, p[1], -.2)], [[0, 1, 2, 3]], 'stone', PA)
up = [(1.2 + i * 3.28, 4.35, 3.6 + i * 3.28, 6.4) for i in range(8)]; m.face(o, u, 28, 7.4, 'stone', PA, up, 3.6); [m.window(o, u, *q, MT, bars=(3, 1), head=False, cell=[7, 3, 7, 4, 1, 7, 3, 7][i], grime=.6) for i, q in enumerate(up)]
for i in range(9): x = .62 + i * 3.28; [m.ob(o, u, x + d - .07, x + d + .07, 3.75, 6.95, 0, .22, 'paint', CO[(i * 2 + j) % 5]) for j, d in enumerate((-.24, .0, .24))]
m.b2((-14.05, 3.42, 0), (14.05, 3.62, .55), 'concrete', '#c8c4ba', .01); m.b2((-3.4, 3.1, 0), (3.4, 3.44, 2.4), 'concrete', '#d2cec4', .02); m.b2((-3.3, 3.05, .1), (3.3, 3.1, 2.3), 'paint', '#efe6d2', 0); m.b2((-14.2, 7.3, -1), (14.2, 7.62, .25), 'metal', MT, .01); m.warm((0, 3.03, 1.2), (.5, .05, .5), (.55, .55, .5)); m.pic((-14, 0, 2.4), u, 14, 3.27, 2.7, .30, 'school', .012); m.pic(o, u, 14, 4.0, .56, .56, 'clock', .02)
m.pic(o, u, 21.6, 3.95 - .0, 6.4, 1.75, 'banner', .30, ao=1.); [m.strut((a - 14, 4.8, .30), (a - 14, 5.2, .06), .012, .012, 'fabric', '#c8b890') for a in (18.5, 24.7)]
m.pic(o, u, 10.2, 1.75, 1.5, 1.07, 'missing', .02); m.pic(o, u, 17.2, 1.7, .5, .7, 'kid2', .012); m.pic(o, u, 17.7, 1.25, .36, .47, 'kid0', .012); m.pic(o, u, 16.75, 1.15, .36, .47, 'kid3', .012); m.pic(o, u, 11.3, .95, .42, .55, 'paper', .012); m.pic(o, u, 1.2, 2.1, 1.1, .3, 'still', .008, 'mark', '#4a6a84')
for s in (-1, 1):  # wings
    wo = (14 if s > 0 else -22.4, 0, -.2); w = 8.4; q = [(1.0, .9, 3.6, 2.9), (4.8, .9, 7.4, 2.9), (1.0, 4.4, 3.6, 6.4), (4.8, 4.4, 7.4, 6.4)]; m.face(wo, u, w, 7.4, 'board', '#c9d2c4' if s < 0 else '#d9cbb0', q); [m.window(wo, u, *e, MT, bars=(3, 1), head=False, cell=[5, 7, 3, 4][(i + (s > 0)) % 4], grime=.8) for i, e in enumerate(q)]; m.ob(wo, u, 0, w, 3.5, 3.66, 0, .04, 'metal', MT, skip='i'); m.b2((wo[0] - .1, 7.3, -1.2), (wo[0] + w + .1, 7.6, .1), 'metal', MT, .01); m.ob(wo, u, 0, w, 0, .5, 0, .03, 'stone', PL, skip='i'); m.pic(wo, u, 4.2, 6.9, 3, .7, 'runs', .012, 'mark')
    x = 22.4 * s; so, su = ((x, 0, -.2), (0, 0, -1)) if s > 0 else ((x, 0, -8), (0, 0, 1)); m.face(so, su, 7.8, 7.4, 'board', '#c9d2c4' if s < 0 else '#d9cbb0'); y = 7.4
for x in (-8.5, 6.5): m.solar((x + 5, 7.62, -1.4), (x, 7.62, -1.4), (x, 8.7, -3.2), (x + 5, 8.7, -3.2), 5, 1, 0, 1, 0, 1); [m.strut((x + a, 7.4, -3.2), (x + a, 8.7, -3.2), .05, .05, 'metal', MT) for a in (0, 5)]
m.cyl((-3.0, 7.5, -.6), (-3.0, 10.4, -.6), .04, 6, 'metal', '#c8ccc8'); m.add([(-2.96, 9.0, -.6), (-1.6, 8.75, -.5), (-1.5, 9.65, -.45), (-2.96, 9.95, -.6)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'fabric', '#e9e2cc')
if __name__ == '__main__': bake_write('sb_houses', L)
