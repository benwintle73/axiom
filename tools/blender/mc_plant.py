# The plant room under the hospital: brick arches, two boilers, and a generator that nobody ever connected to anything.
from mc_lib import *
from mc_kit import cab, sack
from mc_corr import bucket
S, B = Mesh('plant'), Mesh('plantx'); H = 4.; X = 8.85; Z0, Z1 = -103.85, -80.15; r = np.random.default_rng(9); GR, PIPE = '#ffffff', '#cfcabb'
def shell():
    M = S; D = [(-.85, .85, 0, 2.4)]
    for s, p, a, b, ho in (('s', Z1, -X, X, D), ('n', Z0, -X, X, []), ('w', -X, Z0, Z1, []), ('e', X, Z0, Z1, [])): wall(M, s, p, a, b, H, ho, 'brick', '#ffffff', 0, .15, .8, reveal=False); [rev(M, s, p, q, .15) for q in ho]
    sheet(M, (-X, 0, Z1), (2 * X, 0, 0), (0, 0, Z0 - Z1), 'pfloor', '#ffffff', 1.3, at=(-X, -Z1)); M.b2((-9, H + .06, -104), (9, H + .3, -80), 'brick', '#ffffff', 0); sheet(M, (-.85, .001, -79.98), (1.7, 0, 0), (0, 0, -.32), 'steel', STEEL, 1)
    zs = np.linspace(Z0, Z1, 10)  # jack arches: brick between iron beams
    for a, b in zip(zs[:-1], zs[1:]): n = 8 if not LO else 5; grid(M, [[(x, 3.62 + .36 * math.sin(math.pi * k / n) ** .8, a + (b - a) * k / n) for x in np.linspace(-X, X, 16)] for k in range(n + 1)], 'brick', '#ffffff', (0, -1, 0), ang=70)
    for z in zs[1:-1]: M.b2((-X, 3.52, z - .09), (X, 3.55, z + .09), 'coat', '#3a4a44', .004); M.b2((-X, 3.55, z - .012), (X, 3.72, z + .012), 'coat', '#3a4a44', 0)
    for x in (-5.4, 5.4): M.b2((x - .11, 3.30, Z0), (x + .11, 3.33, Z1), 'coat', '#3a4a44', .004); M.b2((x - .11, 3.49, Z0), (x + .11, 3.52, Z1), 'coat', '#3a4a44', .004); M.b2((x - .014, 3.33, Z0), (x + .014, 3.49, Z1), 'coat', '#3a4a44', 0)
    for b in bxs('column'):  # cast iron, on a stone, with a flared head
        x, z = b['x'], b['z']; M.b2((x - .3, 0, z - .3), (x + .3, .32, z + .3), 'pfloor', '#ffffff', .03); M.lathe([(.24, .32), (.25, .36), (.19, .42), (.17, .50), (.155, 1.5), (.15, 2.7), (.17, 2.86), (.20, 2.9), (.17, 2.94), (.20, 3.1), (.30, 3.24), (.30, 3.30)], 22, 'coat', '#46584e', (x, 0, z), ang=45); [M.b2((x - .305, y, z - .305), (x + .305, y + .05, z + .305), 'coat', '#c9a23c' if k % 2 else BLK, 0) for k, y in enumerate((.05, .11, .17, .23))] if 0 else None
    for i, (x, z) in enumerate([(sx * 4.4, z) for z in (-84, -92, -100) for sx in (-1, 1)]): opal(M, x, 3.0, z, 3.56, .15, .1 + .13 * i)
    exitbox(M, 0, 2.72, Z1 - .08, 0, H, True); [M.lathe([(.09, 0), (.095, .02), (.08, .05), (.075, .13), (.05, .17), (.01, .18)], 16, 'lume', '#000000', (0, 0, 0))] if 0 else None
    for p, side in (((0, 3.1, Z0 + .02), 'n'), ((-8.83, 2.9, -84), 'w')):  # bulkhead lamps on the battery
        n = np.array(AX[side][1], float); q = np.array(p, float); M.cyl(q, q + n * .05, .12, 18, 'dark', '#2a2c2c', .008); V = Mesh('v'); loft(V, [((0, y, 0), a, a) for y, a in ((0, .085), (.05, .083), (.08, .06), (.10, .01))], 'lume', '#ffffff', 16, 80, False)
        R = Rm((P2, 0, 0)) if side == 'n' else Rm((0, 0, -P2)); u0, v0, u1, v1 = CARD['c_r']
        for m, t in V.parts.items(): M.parts.setdefault(m, []).extend((p_ @ R.T + q + n * .05, nn @ R.T, [[((u0 + u1) / 2, (v0 + v1) / 2) for _ in f] for f in u_] if isinstance(u_, list) else np.full_like(u_, 1) * np.array([(u0 + u1) / 2, (v0 + v1) / 2]), c, R @ k + q, a) for p_, nn, u_, c, k, a in t)
        [M.tube([tuple(q + n * .05 + R @ np.array([.10 * math.cos(g), 0, .10 * math.sin(g)])), tuple(q + n * .17 + R @ np.array([.05 * math.cos(g), 0, .05 * math.sin(g)])), tuple(q + n * .17 - R @ np.array([.05 * math.cos(g), 0, .05 * math.sin(g)])), tuple(q + n * .05 - R @ np.array([.10 * math.cos(g), 0, .10 * math.sin(g)]))], .005, 5, 'steel', STEEL) for g in (0, 1.05, 2.1)]
    plate_(M, 's', Z1, 1.45, 1.55, .10, 'b_plant'); plate_(M, 's', Z1, -1.5, 1.5, .5, 'post2', .002); framed(M, 'w', -X, -83, 1.5, .5, 'fire', RED); [onwall(M, 's', Z1, u, u + .12, 0, 2.5, 0, .04, 'coat', '#3a4a44', .008) for u in (-.99, .87)]; onwall(M, 's', Z1, -1.0, 1.0, 2.4, 2.52, 0, .04, 'coat', '#3a4a44', .008)
    # pipes round the walls, wheels in red, a gutter with an iron grate
    for x, y, rr, t in ((-8.62, 2.95, .11, PIPE), (-8.64, 2.62, .08, PIPE), (8.62, 2.95, .11, PIPE), (8.66, 2.60, .06, '#8a3a30'), (8.66, 2.44, .045, '#4d7a5a')): lagged(M, [(x, y, Z1), (x, y, Z0)], rr, t) if t == PIPE else M.tube([(x, y, Z1), (x, y, Z0)], rr, 10, 'coat', t, caps=False)
    for sx, z in ((-1, -86.0), (-1, -98.6), (1, -84.5), (1, -88.4), (1, -101)): lagged(M, [(sx * 8.62, 2.95, z), (sx * 8.62, .0, z)], .07, PIPE, False); wheel_(M, (sx * 8.46, 1.25, z), .13, -sx)
    for sx in (-1, 1): M.b2((sx * 8.1 - .12, -.01, Z0 + .1), (sx * 8.1 + .12, .008, Z1 - .1), 'steel', '#5d666a', .003); [M.b2((sx * 8.1 - .10, .008, z), (sx * 8.1 + .10, .0095, z + .05), 'dark', BLK, 0) for z in np.arange(Z0 + .2, Z1 - .2, .12 if not LO else .4)]
def wheel_(M, c, R, sx): W = Mesh('w'); W.tube([(0, R * math.sin(a), R * math.cos(a)) for a in np.linspace(0, 6.2832, 19)], .014, 7, 'coat', RED, caps=False); [W.strut((0, 0, 0), (0, R * math.sin(a), R * math.cos(a)), .014, .02, 'coat', RED) for a in np.arange(5) * 1.2566]; W.cyl((-.10 * sx, 0, 0), (.02 * sx, 0, 0), .02, 10, 'brass', BRASS); M.merge(W, c); 
def gauge(M, c, R, n, card=True):  # n: outward direction
    n = np.array(n, float); c = np.array(c, float); M.cyl(c, c + n * .05, R, 22, 'brass', BRASS, .006); f = (0, math.atan2(n[0], n[2]), 0); M.quad(c + n * .0515, R * 1.7, R * 1.7, 'print', CARD['dial'], f)
def boilers():
    M = B
    for b in bxs('boiler'):
        x, z = b['x'], b['z']; s = 1 if x < 0 else -1; Q = Mesh('q')  # local, fire door to +x
        Q.lathe([(1.12, 0), (1.14, .08), (1.14, .26), (1.06, .30), (1.06, 2.42), (1.02, 2.62), (.86, 2.82), (.55, 2.95), (.30, 3.0)], 40, 'green', GR, ang=35); [Q.lathe([(1.062, y - .05), (1.085, y - .04), (1.085, y + .04), (1.062, y + .05)], 40, 'steel', '#6d767a', capb=False, capt=False) for y in (.52, 1.30, 2.08)]
        [Q.lathe([(.024, 0), (.022, .014), (.012, .022), (.002, .024)], 7, 'steel', '#7d868a', (1.085 * math.cos(a), y, 1.085 * math.sin(a)), (0, -a, -P2)) for y in (.52, 1.30, 2.08) for a in np.arange(30 if not LO else 12) * 6.2832 / (30 if not LO else 12)]
        Q.b2((.95, .42, -.42), (1.20, 1.14, .42), 'dark', '#1d1f20', .03); Q.b2((1.19, .50, -.34), (1.25, 1.06, .34), 'dark', '#2a2c2d', .02); [Q.b2((1.19, y, .30), (1.28, y + .06, .40), 'steel', STEEL, .008) for y in (.58, .92)]; Q.tube([(1.25, .70, -.22), (1.32, .70, -.24), (1.32, .92, -.24), (1.25, .92, -.22)], .014, 8, 'steel', STEEL); [Q.b2((1.247, .60 + k * .07, -.14), (1.256, .63 + k * .07, .14), 'dark', '#0c0c0c', 0) for k in range(5)]
        if x > 0: [Q.quad((1.258, .615 + k * .07, 0), .27, .022, 'lume', CARD['c_r'], (0, P2, 0), '#ff8a30', 0, 1.) for k in range(5)]
        for y, zz, R in ((1.62, .22, .13), (1.62, -.16, .10), (1.92, .02, .09)): gauge(Q, (1.05, y, zz), R, (1, 0, 0)); 
        Q.tube([(1.06, 1.28, .62), (1.14, 1.30, .62), (1.14, 1.9, .62), (1.06, 1.92, .62)], .012, 8, 'brass', BRASS); Q.cyl((1.14, 1.36, .62), (1.14, 1.84, .62), .02, 10, 'gloss', '#9ab8b0'); lagged(Q, [(0, 3.0, 0), (0, 3.36, 0), (-1.2, 3.36, 0), (-3.4, 3.36, 0)], .24, PIPE); M.merge(Q, (x, 0, z), 0 if s > 0 else np.pi); dec(M, (x, .005, z), 3.2, 3.2, 'shade', 'u'); r_ = CARD['hot']; M.quad((x + s * 1.09, 2.27, z), .28, .105, 'print', r_, (0, s * P2, 0))
        M.tube([(x + s * .3, 2.95, z + .5), (x + s * .3, 3.42, z + .5), (x + s * .3, 3.42, z + 8), (x + s * .3, 3.42, z + 14)], .045, 9, 'coat', '#8a3a30', caps=False)
    heap = [(x, z) for x, z in ((-7.6, -101.6),)]
    for x, z in heap: grid(M, [[(x + a * 1.05, max(0, .62 * (1 - (a * a + b * b)) + .07 * math.sin(a * 17 + b * 9) * math.sin(b * 21)), z + b * 1.4) for a in np.linspace(-1, 1, 16)] for b in np.linspace(-1, 1, 18)], 'dark', '#131416', (0, 1, 0), ang=20); M.strut((x + .9, .25, z - .4), (x + 1.25, 1.35, z - 1.2), .03, .03, 'wood', OAK); M.box((x + .82, .14, z - .24), (.24, .30, .02), 'steel', STEEL, .004, (.5, .8, 0))
def generator():
    M = Mesh('g'); T = '#ffffff'  # local, handle end to +z
    for x in (-.62, .62): M.b2((x - .1, .06, -2.15), (x + .1, .30, 2.15), 'coat', '#2c3a34', .01)
    [M.b2((-.62, .08, z - .08), (.62, .28, z + .08), 'coat', '#2c3a34', .008) for z in (-1.9, -.6, .7, 1.95)]; [M.b2((x - .16, 0, z - .16), (x + .16, .06, z + .16), 'dark', BLK, .01) for x in (-.62, .62) for z in (-1.9, 0, 1.9)]
    # four-cylinder block with heads, ribs and doors
    M.b2((-.46, .30, -.55), (.46, .78, 1.45), 'green', T, .04); M.b2((-.36, .78, -.45), (.36, 1.22, 1.36), 'green', T, .03)
    for i in range(4):
        z = -.22 + i * .44; M.b2((-.27, 1.22, z - .19), (.27, 1.40, z + .19), 'green', T, .035); M.lathe([(.13, 0), (.13, .06), (.10, .09), (.03, .10)], 14, 'steel', '#8d9597', (0, 1.40, z)); M.lathe([(.022, 0), (.022, .07), (.012, .08)], 8, 'brass', BRASS, (.17, 1.40, z)); [M.lathe([(.018, 0), (.016, .02), (.002, .024)], 6, 'steel', STEEL, (a, 1.40, z + b)) for a in (-.22, .22) for b in (-.14, .14)]
        M.b2((.36, .86, z - .17), (.385, 1.14, z + .17), 'green', T, .008); [M.lathe([(.016, 0), (.014, .016), (.002, .02)], 6, 'steel', STEEL, (.385, y, z + b), (0, 0, -P2)) for y in (.89, 1.11) for b in (-.14, .14)]; M.b2((-.49, .38, z - .16), (-.46, .70, z + .16), 'green', T, .008); M.b2((.46, .38, z - .16), (.49, .70, z + .16), 'green', T, .008)
        M.tube([(-.27, 1.31, z), (-.42, 1.31, z), (-.50, 1.36, z), (-.50, 1.44, z)], .05, 9, 'dark', '#3a2a22'); M.tube([(.20, 1.46, z), (.36, 1.42, z), (.42, 1.2, z), (.42, .98, z)], .008, 6, 'brass', BRASS)
    M.tube([(-.50, 1.46, 1.2), (-.50, 1.46, -.35), (-.50, 1.55, -.55), (-.50, 1.9, -.62), (-.50, 3.55, -.62)], .075, 12, 'dark', '#4a342a'); [M.lathe([(.12, 0), (.12, .03)], 14, 'dark', '#3a2a22', (-.50, y, -.62)) for y in (1.96, 2.9)]; M.b2((.38, .74, -.3), (.52, .98, 1.1), 'coat', '#7a2a24', .02); M.tube([(.45, .98, .9), (.45, 1.12, .9), (.45, 1.12, 1.3), (.3, 1.12, 1.45)], .014, 7, 'brass', BRASS)
    # flywheel in its guard at the handle end, and the dog that the handle fits
    M.lathe([(.10, -.06), (.52, -.07), (.60, -.09), (.62, 0), (.60, .09), (.52, .07), (.12, .06)], 40, 'steel', '#7d868a', (0, .74, 1.68), (P2, 0, 0), ang=35); [M.lathe([(.07, 0), (.07, .005)], 14, 'dark', BLK, (.33 * math.cos(a), .74 + .33 * math.sin(a), 1.755), (P2, 0, 0)) for a in np.arange(6) * 1.0472]
    M.tube([(.66 * math.cos(a), .74 + .66 * math.sin(a), 1.68) for a in np.linspace(-.35, 3.49, 20)], .02, 8, 'coat', '#c9a23c', caps=False); [M.tube([(s * .62, .97 if 0 else .52, 1.68), (s * .62, .30, 1.68)], .02, 8, 'coat', '#c9a23c') for s in (-1, 1)]; M.lathe([(.075, 0), (.08, .05), (.05, .07), (.045, .20)], 16, 'steel', STEEL, (0, .74, 1.76), (P2, 0, 0)); [M.b2((-.012 + a, .74 + b - .02, 1.94), (.012 + a, .74 + b + .02, 1.965), 'steel', STEEL, .003) for a, b in ((.045, 0), (-.045, 0))]
    # the electric half: a drum with vents, a slip ring cover, a black box and the panel with writing on it
    M.lathe([(.10, -1.62), (.46, -1.60), (.56, -1.50), (.58, -1.40), (.58, -.72), (.54, -.62), (.30, -.56)], 34, 'green', T, (0, .82, 0), (P2, 0, 0), ang=35); [M.strut((.585 * math.cos(a), .82 + .585 * math.sin(a), -1.36), (.585 * math.cos(a), .82 + .585 * math.sin(a), -.76), .02, .03, 'green', T) for a in np.arange(20) * .31416]; M.b2((-.4, .30, -1.45), (.4, .42, -.68), 'green', T, .01)
    M.lathe([(.10, 0), (.24, .02), (.26, .10), (.26, .22), (.12, .30), (.05, .31)], 20, 'dark', '#22262a', (0, .82, -1.60), (-P2, 0, 0)); M.b2((-.22, 1.38, -1.30), (.22, 1.66, -.86), 'dark', '#22262a', .02); M.tube([(.22, 1.5, -1.1), (.5, 1.5, -1.1), (.72, 1.2, -1.2), (.72, .1, -1.4), (.9, .03, -1.8), (1.4, .03, -2.6)], .03, 8, 'dark', BLK)
    M.b2((.70, .30, .72), (.74, 1.70, .76), 'coat', '#2c3a34', .004); M.b2((.70, .30, 1.56), (.74, 1.70, 1.60), 'coat', '#2c3a34', .004); M.b2((.74, .92, .68), (.78, 1.70, 1.64), 'green', T, .01); w = asp('howto', .76); M.quad((.782, 1.31, 1.16), w, .76, 'print', CARD['howto'], (0, P2, 0)); W2 = Mesh('p'); W2.b2((-.42, .98, -.02), (.42, 1.66, .02), 'green', T, .008); W2.quad((0, 1.32, .0215), asp('howto', .64), .64, 'print', CARD['howto']); W2.b2((-.03, .2, -.02), (.03, 1.0, .02), 'coat', '#2c3a34', .004); M.merge(W2, (-.98, 0, 1.92), .22)
    # radiator behind the wheel, fuel line, oil can
    M.tube([(.45, .8, -.3), (.62, .6, -.5), (.9, .10, -.6), (1.2, .03, -.6)], .016, 7, 'brass', '#a87a4a'); loft(M, [((.30, .30 + y, 1.98), a, a) for y, a in ((0, .06), (.10, .065), (.14, .03), (.16, .012))], 'steel', '#8d9597', 14) if 0 else None; M.lathe([(.07, 0), (.075, .01), (.075, .12), (.03, .19), (.012, .21), (.006, .34)], 14, 'brass', BRASS, (.38, .30, 1.9), ang=50); B.merge(M, (0, 0, -92)); dec(B, (0, .005, -92), 3.6, 5.4, 'shade', 'u'); [dec(B, (x, .006, z), a, a * .75, 'puddle', 'u', roll=x) for x, z, a in ((.9, -90.6, 1.1), (-.8, -92.6, 1.4), (1.3, -93.8, .9))]
def rest():
    M = B; t = bxs('tank')[0]; x, z = t['x'], t['z']  # the fuel tank on its cradle, a brass tap on the end that looks into the room
    M.lathe([(.1, -1.52), (.55, -1.48), (.74, -1.36), (.78, -1.2), (.78, 1.2), (.74, 1.36), (.55, 1.48), (.1, 1.52)], 36, 'coat', '#7a3a2c', (x, 1.02, z), (P2, 0, 0), ang=35); [M.b2((x - .7, 0, z + q - .1), (x + .7, .62, z + q + .1), 'brick', '#ffffff', .01) for q in (-.9, .9)]; [M.lathe([(.785, -.03), (.79, .03)], 36, 'steel', '#6d767a', (x, 1.02, z + q), (P2, 0, 0), capb=False, capt=False) for q in (-.9, 0, .9)]
    M.tube([(x + .72, .74, z), (x + .92, .74, z), (x + .96, .70, z), (x + .96, .06, z), (x + 1.2, .035, z - .3), (-1.3, .035, -92.6)], .024, 9, 'brass', '#a87a4a'); M.lathe([(.045, 0), (.05, .02), (.05, .06), (.03, .08), (.02, .12)], 12, 'brass', BRASS, (x + .86, .72, z)); gauge(M, (x + .775, 1.25, z + .5), .09, (1, 0, 0)); M.lathe([(.10, 0), (.10, .08), (.12, .09), (.12, .12)], 14, 'steel', STEEL, (x, 1.79, z - .6)); dec(M, (x, .005, z), 2.4, 3.8, 'shade', 'u')
    # hand pump on a post by the right-hand boiler: ten strokes
    px, pz = 6.55, -99.75; M.b2((px - .22, 0, pz - .22), (px + .22, .12, pz + .22), 'pfloor', '#ffffff', .01); M.lathe([(.12, .12), (.12, .15), (.05, .17), (.05, .72), (.09, .74), (.10, .76), (.10, 1.06), (.08, 1.10), (.03, 1.12), (.02, 1.2)], 18, 'coat', '#7a2a24', (px, 0, pz), ang=40); M.tube([(px, .9, pz + .09), (px, .9, pz + .2), (px, .82, pz + .24)], .028, 9, 'brass', BRASS); M.tube([(px, .3, pz - .05), (px + .1, .05, pz - .1), (px, .035, pz + .3), (1.3, .035, -92.8)], .018, 7, 'brass', '#a87a4a')
    # switchboard on the end wall: slate, copper knives, dead dials
    onwall(M, 'n', Z0, -2.6, 2.6, .55, 2.45, .20, .26, 'dark', '#23282c', .01); [onwall(M, 'n', Z0, q - .03, q + .03, 0, 2.5, .10, .20, 'coat', '#3a4a44', .005) for q in (-2.5, 0, 2.5)]; onwall(M, 'n', Z0, -2.66, 2.66, 2.45, 2.55, .16, .30, 'wood', WOOD, .01)
    for q in np.linspace(-2.2, 2.2, 8):
        gauge(M, wp('n', Z0, q, 2.16, .26), .14, (0, 0, 1)); [onwall(M, 'n', Z0, q + e - .018, q + e + .018, y, y + .07, .26, .31, 'brass', '#c07a4a', .003) for e in (-.07, .07) for y in (1.36, 1.72)]; [M.strut(wp('n', Z0, q + e, 1.38, .31), wp('n', Z0, q + e, 1.40 + .0, .31 + .36) if q < 1.5 else wp('n', Z0, q + e, 1.76, .31), .016, .03, 'brass', '#c07a4a') for e in (-.07, .07)]; onwall(M, 'n', Z0, q - .09, q + .09, 1.0, 1.10, .26, .264, 'enamel', '#e8e4d8', 0); M.lathe([(.02, 0), (.022, .014), (.006, .024)], 10, 'gloss', ('#a8322a', '#3a7a4a')[int(q > 0)], wp('n', Z0, q, .86, .26), (P2, 0, 0))
    [M.tube([wp('n', Z0, q, 2.5, .12), wp('n', Z0, q, 3.5, .12)], .03, 8, 'steel', '#7d868a') for q in (-1.9, -1.75, -1.6, 1.6, 1.8)]; plate_(M, 'n', Z0, 3.4, 1.5, .6, 'post3', .002)
    # crates, sacks, a bench with tools, a mattress of old lino, brooms
    for b in bxs('crates'):
        n = 0
        for q in ((-.5, .5) if b['hz'] > .6 else (0,)):
            for y in range(2 if q < .4 else 1): crate(M, b['x'] + r.uniform(-.05, .05), y * .56, b['z'] + q * b['hz'] * .98, b['hx'] * 1.7 / 2, .54, (b['hz'] * .92 if len((-.5, .5)) and b['hz'] > .6 else b['hz'] * 1.8) / 2, r.uniform(-.05, .05))
        dec(M, (b['x'], .005, b['z']), b['hx'] * 2 + .7, b['hz'] * 2 + .7, 'shade', 'u')
    x = 8.35; M.b2((x - .4, .84, -96.4), (x + .4, .90, -93.8) if 0 else (x + .4, .90, -98.2), 'wood', WOOD, .01) if 0 else None
    onwall(M, 'e', X, -87.6, -85.4, .82, .90, 0, .62, 'wood', WOOD, .01); [onwall(M, 'e', X, q - .04, q + .04, 0, .82, e, e + .08, 'wood', WOOD, .005) for q in (-87.45, -85.55) for e in (.05, .5)]; onwall(M, 'e', X, -87.4, -85.6, 1.15, 2.0, 0, .02, 'wood', OAK, .004)
    for k, q in enumerate(np.linspace(-87.2, -85.8, 9)): h = .18 + .16 * ((k * 5) % 4) / 3; M.strut(wp('e', X, q, 1.9, .035), wp('e', X, q, 1.9 - h, .035), .024, .012, 'steel', STEEL, .003); M.lathe([(.022, 0), (.032, .02), (.03, .04), (.014, .05)], 8, 'steel', STEEL, wp('e', X, q, 1.88 - h, .035)) if k % 2 else M.strut(wp('e', X, q, 1.9 - h, .035), wp('e', X, q, 1.78 - h, .035), .035, .02, 'wood', OAK, .006)
    M.lathe([(.10, 0), (.10, .16), (.03, .22), (.03, .27)], 16, 'coat', '#4d7a5a', (8.5, .90, -87.2)); M.b2((8.35, .90, -86.6), (8.7, 1.10, -86.05), 'coat', '#7a2a24', .012); M.tube([(8.52, 1.10, -86.5), (8.52, 1.18, -86.45), (8.52, 1.18, -86.2), (8.52, 1.10, -86.15)], .01, 7, 'steel', STEEL); bucket(M, 7.9, -83.2); bucket(M, 6.9, -100.9)
    for i in range(3): M.strut((-8.3 + .1 * i, 0, -81.0 - .35 * i), (-8.72, 1.5 + .1 * i, -81.1 - .35 * i), .026, .026, 'wood', OAK); M.box((-8.28 + .1 * i, .07, -81.0 - .35 * i), (.06, .14, .28), 'cloth', '#8a7a58', .02)
    lagged(M, [(8.62, .32, -80.4), (8.62, .32, -84.2)], .16, '#7a6a4a', False); lagged(M, [(8.3, .17, -80.4), (8.3, .17, -84.0)], .16, '#5a6a5a', False)
    for x, z, s in ((-2.6, -83.6, 1.8), (3.6, -97.6, 1.7), (-3.4, -99.6, 1.9), (6.6, -86.4, 1.5), (1.8, -102.0, 1.4)): dec(M, (x, .004, z), s, s * .7, 'puddle', 'u', roll=x)
def crate(M, x, y, z, hx, h, hz, yaw):
    C = Mesh('c'); C.b2((-hx + .02, .02, -hz + .02), (hx - .02, h - .01, hz - .02), 'wood', '#6a5236', 0)
    for e in (-1, 1):
        for k in range(4): y0 = .01 + k * (h - .02) / 4; C.b2((-hx, y0, e * hz - .012), (hx, y0 + (h - .02) / 4 - .012, e * hz + .012), 'wood', OAK, .004); C.b2((e * hx - .012, y0, -hz), (e * hx + .012, y0 + (h - .02) / 4 - .012, hz), 'wood', OAK, .004)
        [C.b2((q * (hx - .05) - .04, 0, e * (hz + .012) - .012), (q * (hx - .05) + .04, h, e * (hz + .012) + .012), 'wood', '#94703e', .004) for q in (-1, 1)]
    [C.b2((-hx, h - .015, -hz + k * hz / 2), (hx, h + .008, -hz + k * hz / 2 + hz / 2 - .012), 'wood', OAK, .004) for k in range(4)]; M.merge(C, (x, y, z), yaw)
shell(); boilers(); generator(); rest(); cab(B, -78, -1); [m.bake(22 if not LO else 10, 1.2, 0., .30) for m in (S, B)]; out('plant', [S, B])
