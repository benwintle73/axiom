# The shaft: four decks round a hole that goes on down, walls full of racks and light, rails for the benches (ev_parts), lines that carry parts overhead. Models named own_* are moved by art_new.js.
from ev_nkit import *
S = []; r = lines_(9)
def begin(n): M = Mesh(n); S.append(M); return M
D1_, D2_, D3_, RL = '#494f56', '#616971', '#33373d', '#c8d2d9'
A, B, C, D = (100, 120, 60, 80, 9), (120, 140, 60, 80, 6), (120, 140, 40, 60, 3), (100, 120, 40, 60, 0)
hunter = lambda M, at, rot, bones, lod=1, s=1.16: part(M, at, rot, bones, lod, 'hunter', s)
def body(M, at, rot, bones, pose={}, lod=1, s=1.16): c = rig('hunter')[2]['body']; T = np.eye(4); T[:3, 3] = -c; robot(M, mat4_(at, rot, s) @ T, bones, pose, lod, kind='hunter')
FULL = ['body', 'back', 'scapL', 'scapR', 'rump', 'head', 'aFL', 'bFL', 'cFL', 'aFR', 'bFR', 'cFR', 'aBL', 'bBL', 'cBL', 'aBR', 'bBR', 'cBR', 'tail']; HANG = {'aFL': (.5, 0, 0), 'aFR': (.4, 0, 0), 'aBL': (.3, 0, 0), 'aBR': (.45, 0, 0), 'head': (.5, 0, 0)}
# ================================================================ decks
M = begin('decks')
def deck(x0, x1, z0, z1, y, seed):
    fl(M, x0, x1, z0, z1, y, 'fshaft', ('#b4bcc3', '#c3ccd3', '#a6aeb5', '#bcc5cc')[seed], 1.0)
for i, (x0, x1, z0, z1, y) in enumerate((A, B, C, D)):
    sx, sz = 1 if x0 < 110 else -1, 1 if z0 < 50 else -1; hx = (115, 120) if x0 < 110 else (120, 125); hz = (60, 65) if z0 > 50 else (55, 60)  # an L: the square less its corner at the hole
    deck(x0, x1, *( (65, 80) if z0 > 50 else (40, 55)), y, i); deck(*((100, 115) if x0 < 110 else (125, 140)), *hz, y, i)
# edges: a rolled steel lip, a line of light under it, and the bulkhead that carries the deck above
def edge(a, b, y, n):  # along the brink a->b (xz), n: outward
    a, b, n = np.array([a[0], y, a[1]], float), np.array([b[0], y, b[1]], float), np.array([n[0], 0, n[1]], float); M.strut(a - (0, .16, 0) + n * -.02, b - (0, .16, 0) + n * -.02, .10, .32, 'plate', '#97a0a7', .01); M.strut(a + n * -.07 + (0, .012, 0), b + n * -.07 + (0, .012, 0), .24, .018, 'steel', '#e6eff7', .004); LO or bolts(M, [a + (b - a) * t + n * -.12 + (0, .02, 0) for t in np.arange(.03, 1, .06)], (0, 1, 0), .014, .008)
    q = K.ATLAS['signs']['c_cool']; m = [(q[0] + q[2]) / 2, (q[1] + q[3]) / 2]; L_ = np.linalg.norm(b - a); M.quad((a + b) / 2 + n * .012 + (0, -.38, 0), L_ - .1, .035, 'lampE', [m[0], m[1], m[0], m[1]], (0, np.arctan2(n[0], n[2]), 0))
for a, b, y, n in (((115, 60), (115, 65), 9, (1, 0)), ((115, 65), (120, 65), 9, (0, -1)), ((120, 65), (120, 80), 9, (1, 0)), ((100, 60), (115, 60), 9, (0, -1)), ((120, 65), (125, 65), 6, (0, -1)), ((125, 60), (125, 65), 6, (-1, 0)), ((125, 60), (140, 60), 6, (0, -1)), ((125, 55), (125, 60), 3, (-1, 0)), ((120, 55), (125, 55), 3, (0, 1)), ((120, 40), (120, 55), 3, (-1, 0)), ((115, 55), (120, 55), 0, (0, 1)), ((115, 55), (115, 60), 0, (1, 0))): edge(a, b, y, n)
def bulk(sd, pl, a0, a1, y0, y1):  # face below a deck, looking the way of wall side sd
    wall(M, sd, pl, a0, a1, y1, [], 'louvre', D1_, y0, .1, 1.2, reveal=False); n = max(1, round((a1 - a0) / 2.5)); w = (a1 - a0) / n
    for i in range(n + 1): u = a0 + w * i; onwall(M, sd, pl, max(a0, u - .11), min(a1, u + .11), y0, y1, 0, .16, 'plate', '#7a8289', .012)
    onwall(M, sd, pl, a0, a1, y0, y0 + .22, 0, .20, 'plate', '#6d757c', .012); onwall(M, sd, pl, a0, a1, y1 - .55, y1 - .32, 0, .12, 'steel', '#b1bbc2', .01)
    for i in range(n):
        u = a0 + w * (i + .5); k = r.random(); yy = y0 + .4; hh = min(y1 - .75, yy + 1.9)
        if k < .5: onwall(M, sd, pl, u - w * .38, u + w * .38, yy, hh, 0, .09, 'lacq', ('#525961', '#717a82')[int(k * 9) % 2], .015); [onwall(M, sd, pl, u - w * .30, u + w * .30, yy + .25 + j * .075, yy + .28 + j * .075, .088, .097, 'dark', '#0c0d0f', 0) for j in range(9 if not LO else 0)]; [M.sw(wp(sd, pl, u + w * .30 - j * .07, hh - .10, .09), (.03, .03, .03), ('cool', 'cool', 'amber', 'white')[j], 'lampE') for j in range(4)]
        elif k < .75: [M.tube(fillet([wp(sd, pl, u + q, y0 + .1, .10), wp(sd, pl, u + q, y1 - 1.0, .10), wp(sd, pl, u + q + .35, y1 - .7, .10), wp(sd, pl, a1 - .1, y1 - .7, .10)], .15, 5), .035, 10, 'steel', RL) for q in (-.5, -.38, -.26)]
        for q in (.0,): LO or onwall(M, sd, pl, u - .9, u - .86, y0 + .3, y1 - .4, 0, .05, 'dark', BLK, 0)
bulk('w', 120, 65, 80, 6, 9); bulk('s', 60, 125, 140, 3, 6); bulk('e', 120, 40, 55, 0, 3); bulk('s', 60, 100, 115, 0, 9)
# rails let into the decks
for s in LAY['SLIDERS']:
    s = s if isinstance(s, dict) else dict(zip(('x', 'z', 'hx', 'hz', 'ax', 'd'), s)); y = {(0, 1): 9, (1, 1): 6, (1, 0): 3, (0, 0): 0}[(int(s['x'] > 120), int(s['z'] > 60))]; ax = s['ax'] == 'x'; L_ = (s['hx'] if ax else s['hz']) + s['d'] / 2 + .25; p = lambda u, v: (s['x'] + u, s['z'] + v) if ax else (s['x'] + v, s['z'] + u)
    for v in (-.62, .62):
        def bar(u0, u1, v0, v1, y0, y1, mat, t, b=0): a, c = p(u0, v0), p(u1, v1); M.b2((min(a[0], c[0]), y0, min(a[1], c[1])), (max(a[0], c[0]), y1, max(a[1], c[1])), mat, t, b)
        bar(-L_, L_, v - .10, v + .10, y - .02, y + .004, 'dark', '#08090a'); bar(-L_, L_, v - .022, v + .022, y, y + .016, 'steel', '#ffffff', .003); [bar(-L_, L_, v + q - .012, v + q + .012, y, y + .010, 'steel', '#d3dde4', .002) for q in (-.11, .11)]; [bar(e * L_ - .05, e * L_ + .05, v - .13, v + .13, y, y + .13, 'coat', '#c98f1a', .01) for e in (-1, 1)]
    bar(-L_, L_, -.045, .045, y - .01, y + .006, 'dark', '#0d0e10'); bar(-L_, L_, -.008, .008, y, y + .010, 'steel', '#b98a5a')
for i, (x0, x1, z0, z1, y) in enumerate((A, B, C, D)): [dec(M, (r.uniform(x0 + 2, x1 - 2), y, r.uniform(z0 + 6, z1 - 1) if z0 > 50 else r.uniform(z0 + 1, z1 - 6)), q, q * r.uniform(.6, 1.2), k, 'u', r.uniform(0, 6), .006, '#35383d') for k in ('blob', 'damp', 'streak') for q in r.uniform(1.2, 3.6, 4)]
# low machine blocks half way down the drops
for x, z, y, hx, hz in ((121.6, 77, 6, .95, 1.4), (138, 58.6, 3, 1.4, .95), (118.4, 42.6, 0, .95, 1.4)):
    M.b2((x - hx, y, z - hz), (x + hx, y + .14, z + hz), 'dark', BLK, .01); M.b2((x - hx + .03, y + .14, z - hz + .03), (x + hx - .03, y + 1.38, z + hz - .03), 'lacq', '#6b747c', .04); M.b2((x - hx, y + 1.38, z - hz), (x + hx, y + 1.5, z + hz), 'steel', '#dae4eb', .015); [M.b2((x - hx + .1 + i * (2 * hx - .2) / 9, y + 1.498, z - hz + .1), (x - hx + .13 + i * (2 * hx - .2) / 9, y + 1.506, z + hz - .1), 'steel', '#868f96', .002) for i in range(10)]
    for q in (-1, 1):
        [M.b2((x + q * (hx - .03) - .006, y + .35 + i * .07, z - hz + .25), (x + q * (hx - .03) + .006, y + .38 + i * .07, z + hz * .2), 'dark', BLK, 0) for i in range(11 if not LO else 4)]; [M.b2((x - hx + .25, y + .35 + i * .07, z + q * (hz - .03) - .006), (x + hx * .3, y + .38 + i * .07, z + q * (hz - .03) + .006), 'dark', BLK, 0) for i in range(11 if not LO else 4)]; [M.sw((x + q * (hx - .025), y + 1.22, z + hz * .5 + i * .06), (.012, .025, .025), ('cool', 'amber', 'cool')[i], 'lampE') for i in range(3)]
M.bake(16 if not LO else 8, 2.6, None, .26)
# ================================================================ walls
M = begin('walls'); H = 24
def bay_wall(sd, pl, a0, a1, y0, gap=None):
    n = round((a1 - a0) / 5); w = (a1 - a0) / n; holes = [(gap[0], gap[1], 0, 3.2)] if gap else []
    wall(M, sd, pl, a0, a1, H, holes, 'plate', D3_, y0, .1, 2.5, reveal=False)
    for i in range(n + 1):
        u = a0 + w * i; u = min(max(u, a0 + .2), a1 - .2); yb = 3.3 if gap and gap[0] - .3 < u < gap[1] + .3 else y0; onwall(M, sd, pl, u - .20, u + .20, yb, H, 0, .10, 'plate', '#717a82', .012); onwall(M, sd, pl, u - .05, u + .05, yb, H, .10, .42, 'plate', '#616a71', .006); onwall(M, sd, pl, u - .20, u + .20, yb, H, .42, .47, 'plate', '#818992', .008)
    for i in range(n):
        u0, u1 = a0 + w * i + .26, a0 + w * (i + 1) - .26; y = y0 + .15; k0 = int(r.integers(4))
        while y < H - 1.2:
            h = min((2.6, 3.4, 1.9, 2.9)[int(r.integers(4))], H - .4 - y); k = r.random(); m = (u0 + u1) / 2
            if gap and u0 < gap[1] and u1 > gap[0] and y < 3.3: y = 3.45; continue
            q0, q1 = u0, u1
            if k < .34: onwall(M, sd, pl, q0, q1, y, y + h - .1, 0, .12, 'louvre', ('#69717a', '#525960')[int(k * 50) % 2], .02); onwall(M, sd, pl, q0, q1, y + h - .16, y + h - .06, 0, .2, 'steel', '#b1bbc2', .008)
            elif k < .62:  # a rack: things waiting, lit from the back of their cell
                onwall(M, sd, pl, q0, q1, y, y + .10, 0, .62, 'steel', '#9da7ae', .008); onwall(M, sd, pl, q0, q0 + .08, y, y + h - .1, 0, .60, 'plate', '#717a82', .008); onwall(M, sd, pl, q1 - .08, q1, y, y + h - .1, 0, .60, 'plate', '#717a82', .008); onwall(M, sd, pl, q0, q1, y + h - .18, y + h - .08, 0, .62, 'steel', '#9da7ae', .008); onwall(M, sd, pl, q0 + .1, q1 - .1, y + h - .20, y + h - .185, .30, .42, 'lampE', '#ffffff', 0) if 0 else None
                P_ = wp(sd, pl, m, y + h - .19, .36); d = (w - .8, .012, .05) if sd in 'ns' else (.05, .012, w - .8); M.sw(P_, d, 'cool', 'lampE'); nn = int((q1 - q0 - .5) / (.46 if not LO else 1.2)); yaw = dict(n=0, s=np.pi, w=P2, e=-P2)[sd]
                for j in range(nn): u = q0 + .4 + j * (q1 - q0 - .8) / max(1, nn - 1); b = (['aFL', 'bFL', 'cFL'], ['aBR', 'bBR', 'cBR'], ['head'], ['tail'])[(k0 + int(y)) % 4]; r.random() < .1 or hunter(M, wp(sd, pl, u, y + (h - .35 if len(b) == 3 else .35), .34), (P2 * .92 if len(b) == 3 and 0 else 0, yaw + r.normal(0, .06), 0), b, 1, 1.0)
            elif k < .80:  # cabinets with small lights
                onwall(M, sd, pl, q0, q1, y, y + h - .1, 0, .34, 'lacq', ('#565f67', '#3e444b')[int(k * 90) % 2], .02); c = 4
                for j in range(c): a, b = q0 + (q1 - q0) * j / c + .04, q0 + (q1 - q0) * (j + 1) / c - .04; onwall(M, sd, pl, a, b, y + .08, y + h - .2, .335, .36, 'plate', '#69717a', .008); [M.sw(wp(sd, pl, a + .12 + .08 * e, y + h - .42 - .1 * f, .365), (.03, .03, .03), ('cool', 'cool', 'white', 'amber', 'cool')[int(r.integers(5))], 'lampE') for e in range(4) for f in range(3) if r.random() < .5]
            elif k < .90:  # upright light
                onwall(M, sd, pl, m - .55, m + .55, y, y + h - .1, 0, .16, 'plate', '#818992', .015); q = K.ATLAS['signs']['c_white']; mm = [(q[0] + q[2]) / 2, (q[1] + q[3]) / 2]; M.quad(wp(sd, pl, m, y + h / 2 - .05, .163), .55, h - .5, 'lampE', [mm[0], mm[1], mm[0], mm[1]], (0, dict(n=0, s=np.pi, w=P2, e=-P2)[sd], 0)); [pipe(M, [wp(sd, pl, m + e, y, .2), wp(sd, pl, m + e, y + h, .2)], .06, '#9da7ae', flange=1.4) for e in (-1.3, 1.3)]
            else: [pipe(M, [wp(sd, pl, q0 + .3 + e * .42, y, .22), wp(sd, pl, q0 + .3 + e * .42, y + h, .22)], (.13, .07, .10)[e % 3], ('#9da7ae', '#c8d2d9', '#818992')[e % 3], flange=2.6, seg=12) for e in range(9)]
            onwall(M, sd, pl, a0 + w * i, a0 + w * (i + 1), y + h - .06, y + h + .03, 0, .10, 'plate', '#616a71', .008); y += h
for sd, pl, a0, a1, y0, g in (('w', 100, 60, 80, 9, None), ('w', 100, 40, 60, 0, None), ('e', 140, 60, 80, 6, None), ('e', 140, 40, 60, 3, None), ('s', 80, 100, 120, 9, None), ('s', 80, 120, 140, 6, None), ('n', 40, 100, 120, 0, (107, 113)), ('n', 40, 120, 140, 3, None)): bay_wall(sd, pl, a0, a1, y0, g)
frame4(M, 107, 113, 0, 3.2, 40.0, .30, .14, 'plate', '#97a0a7', .02); [sheet(M, (107 if s > 0 else 113, 0, 40.0 if s > 0 else 39.4), (0, 0, -.6 * s), (0, 3.2, 0), 'plate', '#717a82', 1) for s in (1, -1)]; sheet(M, (107, 3.2, 39.4), (6, 0, 0), (0, 0, .62), 'plate', '#717a82', 1); fl(M, 107, 113, 39.4, 40, 0, 'fshaft', '#a6aeb5', 1)
# the way parts come in at the top: a hatch on the west wall
M.b2((100, 9, 68.5), (100.5, 11.2, 71.5), 'plate', '#97a0a7', .03); M.b2((100.44, 9.25, 68.8), (100.52, 11.0, 71.2), 'steel', '#c8d2d9', .01); [M.b2((100.51, 9.32 + i * .21, 68.9), (100.535, 9.50 + i * .21, 71.1), 'plate', '#b1bbc2', .01) for i in range(8)]; [M.b2((100.1, 11.2, z - .08), (100.42, 14.5, z + .08), 'steel', RL, .01) for z in (69, 71)]; [M.sw((100.53, 11.08, 69.6 + i * .2), (.02, .05, .12), 'cool', 'lampE') for i in range(5)]
# ceiling
ceil(M, 100, 140, 40, 80, H, 'louvre', '#3b3f45', 4)
for z in np.arange(42.5, 80, 5): ibeam(M, (100, H - .45, z), (140, H - .45, z), .8, .36, 'plate', '#616a71')
for x in (107, 113, 127, 133): pipe(M, [(x, H - 1.05, 40.2), (x, H - 1.05, 79.8)], .18, '#818992', flange=5, seg=16); tray(M, (x + .8, H - 1.0, 40.3), (x + .8, H - 1.0, 79.7), .5, 9, H, 5, int(x))
for (x, z, y) in ((110, 70, 17.4), (130, 70, 14.4), (130, 50, 11.4), (110, 50, 8.4)):  # hung lights: a frame of four trays round a lamp
    y += .16; [M.cyl((x + a, y, z + b), (x + a, H - .8, z + b), .012, 6, 'steel', RL) for a in (-1.35, 1.35) for b in (-1.35, 1.35)]; [M.b2(lo, hi, 'plate', '#818992', .015) for lo, hi in (((x - 1.5, y - .02, z - 1.5), (x + 1.5, y + .14, z - 1.32)), ((x - 1.5, y - .02, z + 1.32), (x + 1.5, y + .14, z + 1.5)), ((x - 1.5, y - .02, z - 1.32), (x - 1.32, y + .14, z + 1.32)), ((x + 1.32, y - .02, z - 1.32), (x + 1.5, y + .14, z + 1.32)), ((x - 1.32, y, z - .09), (x + 1.32, y + .10, z + .09)))]
    for b in (-.7, .7): lightp(M, (x, y, z + b), 2.5, .95, 'lampE', 'c_white', '#97a0a7', .12, baff=5)
    M.tube(fillet([(x, y + .1, z), (x, y + 2, z + .1), (x + .2, H - .8, z)], .5, 5), .02, 6, 'dark', BLK)
# lines overhead: rails for what is carried
for (a, b) in (((100, 13.4, 52), (140, 13.4, 52)), ((127.5, 17.2, 40), (127.5, 17.2, 80)), ((100, 19.6, 66), (140, 19.6, 66))):
    a, b = np.array(a, float), np.array(b, float); ibeam(M, a, b, .30, .16, 'steel', '#dae4eb'); d = (b - a) / 40; s = np.cross(d, (0, 1, 0))
    for t in np.arange(2.5, 40, 5): p = a + d * t; [M.cyl(p + s * q * .5 + (0, .15, 0), (p[0] + s[0] * q * .5, H - .5, p[2] + s[2] * q * .5), .014, 6, 'steel', RL) for q in (-1, 1)]; M.strut(p - s * .55 + (0, .18, 0), p + s * .55 + (0, .18, 0), .08, .06, 'steel', RL)
    for e, p in ((1, a), (-1, b)): q = p + d * e * .10; M.box(q + (0, -.7, 0), (2.4, 2.5, .22) if abs(d[2]) > .5 else (.22, 2.5, 2.4), 'plate', '#818992', .03); M.box(p + d * e * .215 + (0, -.75, 0), (1.9, 2.0, .03) if abs(d[2]) > .5 else (.03, 2.0, 1.9), 'dark', '#050506', 0)
M.bake(10 if not LO else 6, 2.2, None, .22)
# ================================================================ racks on the decks
M = begin('stacks')
for n, (x, z, y) in enumerate(((102.4, 78, 9), (138, 78.4, 6), (138, 42, 3), (101.8, 42.2, 0))):
    [M.b2((x + a - .04, y, z + b - .04), (x + a + .04, y + 1.9, z + b + .04), 'plate', '#97a0a7', .008) for a in (-.76, .76) for b in (-.76, .76)]
    for j, h in enumerate((.12, .72, 1.32, 1.86)): M.b2((x - .8, y + h - .04, z - .8), (x + .8, y + h, z + .8), 'steel', '#c8d2d9', .006); j < 3 and [M.b2((x - .8, y + h, z + q * .78 - .01), (x + .8, y + h + .06, z + q * .78 + .01), 'steel', '#b1bbc2', .002) for q in (-1, 1)]
    for j, h in enumerate((.12, .72, 1.32)):
        b = ((['aFL', 'bFL'], ['cBR'], ['head']), (['aBR', 'bBR'], ['cFL'], ['tail']), (['cFL'], ['cFR'], ['bFL']), (['cFL'], ['tail'], ['cBR']))[n][j]
        for i in range(6 if not LO else 3): hunter(M, (x - .60 + i * .24, y + h + .14, z - .45 + .06 * (i % 2)), (-P2 if len(b) == 2 or b[0][0] in 'bc' else 0, np.pi, 0), b, 1, 1.0)
M.bake(10, .9, None, .26)
# ================================================================ the well
M = begin('well'); BOT = -30
top = {('w', 115): [(55, 60, 0), (60, 65, 9)], ('e', 125): [(55, 60, 3), (60, 65, 6)], ('n', 55): [(115, 120, 0), (120, 125, 3)], ('s', 65): [(115, 120, 9), (120, 125, 6)]}
for (sd, pl), Q in top.items():
    for a0, a1, y1 in Q:
        wall(M, sd, pl, a0, a1, y1, [], 'plate', '#3b4148', BOT, .1, 2.6, reveal=False)
        for u in (a0 + .15 if a0 in (55, 115) else a0 + .0001 + .12, a1 - .12): onwall(M, sd, pl, u - .11, u + .11, BOT, y1 - .5, 0, .28, 'plate', '#616a71', .01)
        y = BOT + 1
        while y < y1 - 2.4:
            onwall(M, sd, pl, a0, a1, y, y + .24, 0, .34, 'plate', '#717a82', .012); k = r.random(); m = (a0 + a1) / 2
            q = K.ATLAS['signs']['c_cool']; mm = [(q[0] + q[2]) / 2, (q[1] + q[3]) / 2]; M.quad(wp(sd, pl, m, y - .04, .345), 4.2, .05, 'lampE', [mm[0], mm[1], mm[0], mm[1]], (0, dict(n=0, s=np.pi, w=P2, e=-P2)[sd], 0))
            if k < .4: [onwall(M, sd, pl, a0 + .5 + j * 1.05, a0 + 1.4 + j * 1.05, y + .4, y + 2.5, 0, .22, 'lacq', '#525961', .015) for j in range(4)]; [M.sw(wp(sd, pl, a0 + .7 + j * 1.05 + e * .1, y + 2.2, .225), (.035, .035, .035), ('cool', 'amber', 'cool')[e], 'lampE') for j in range(4) for e in range(3) if r.random() < .6]
            elif k < .7: [pipe(M, [wp(sd, pl, a0 + .6 + e * .45, y + .2, .2), wp(sd, pl, a0 + .6 + e * .45, y + 3.0, .2)], (.12, .08)[e % 2], '#97a0a7', flange=9, seg=8) for e in range(9)]
            else: onwall(M, sd, pl, a0 + .5, a1 - .5, y + .4, y + 2.6, 0, .10, 'louvre', '#525961', .015)
            y += 3.0
for y in (-6.5, -14.5, -22.5):  # what crosses it, further and further down
    for i, (a, b) in enumerate((((115, 57), (125, 57)), ((115, 63.2), (125, 63.2)), ((117.2, 55), (117.2, 65)), ((123, 55), (123, 65)))): yy = y - i * 1.1; ibeam(M, (a[0], yy, a[1]), (b[0], yy, b[1]), .5, .24, 'plate', '#7a828b'); LO or pipe(M, [(a[0], yy + .45, a[1]), (b[0], yy + .45, b[1])], .09, '#b1bbc2', flange=2)
sheet(M, (115, BOT, 65), (10, 0, 0), (0, 0, -10), 'plate', '#24272c', 2.5)
for i in range(9): x = 115.6 + i * 1.1; q = K.ATLAS['signs']['c_cool']; mm = [(q[0] + q[2]) / 2, (q[1] + q[3]) / 2]; M.quad((x, BOT + .05, 60), .16, 9.2, 'lampE', [mm[0], mm[1], mm[0], mm[1]], (-P2, 0, 0))
for a in ((115.35, 55.35), (124.65, 64.65)): [M.cyl((a[0] + q * .12, BOT, a[1]), (a[0] + q * .12, -1, a[1]), .05, 10, 'steel', RL) for q in (0, 1, 2)]
M.bake(8 if not LO else 5, 2.4, None, .22)
# ================================================================ what moves: one step of the line is 4 m and the line repeats
def carrier(M, x, k):
    M.b2((x - .22, -.36, -.13), (x + .22, -.16, .13), 'lacq', '#7a828b', .02); [M.cyl((x + q * .14, -.06, -.10), (x + q * .14, -.06, .10), .07, 14, 'steel', '#ffffff', .006) for q in (-1, 1)]; [M.cyl((x + q * .15, -.34, 0), (x + q * .32, -.78, 0), .012, 6, 'steel', RL) for q in (-1, 1)]; M.strut((x - .42, -.80, 0), (x + .42, -.80, 0), .05, .05, 'steel', RL, .006); M.sw((x + .12, -.26, .132), (.05, .025, .006), 'cool', 'lampE')
    if k == 0: body(M, (x, -1.22, 0), (0, P2, 0), FULL, HANG, 1)
    elif k == 1: body(M, (x, -1.22, 0), (0, P2, 0), ['body', 'scapL', 'scapR', 'rump', 'aFL', 'aFR', 'aBL', 'aBR'], HANG, 1)
    elif k == 2: [hunter(M, (x - .36 + i * .24, -.86, 0), (0, P2, 0), (['aFL', 'bFL', 'cFL'], ['aBR', 'bBR', 'cBR'])[i % 2], 1) for i in range(4)]
    else: [hunter(M, (x - .3 + i * .3, -1.0, 0), (0, P2, 0), ['head'], 1) for i in range(3)]
for n, k in (('own_line0', 1), ('own_line1', 2), ('own_line2', 0)):
    M = begin(n); [carrier(M, x, k) for x in np.arange(-4, 40.1, 4)]; M.bake(6, .8, None, .4)
M = begin('own_lift')  # runs up and down the well on its north and south walls; middle of its floor at 0
M.b2((-1.6, -.10, -.8), (1.6, 0, .8), 'plate', '#97a0a7', .012); [M.b2((s * 1.55 - .05, 0, -.75), (s * 1.55 + .05, 1.5, .75), 'plate', '#7a828b', .01) for s in (-1, 1)]; [M.b2((-1.6, 1.42, s * .74 - .04), (1.6, 1.5, s * .74 + .04), 'steel', RL, .006) for s in (-1, 1)]; [M.sw((-1.2 + i * .6, -.12, 0), (.42, .02, .9), 'white', 'lampE') for i in range(5)]; [hunter(M, (-1.1 + i * .55, .5, 0), (0, 0, 0), ['head'], 1) for i in range(5)]; M.bake(8, .8, None, .4)
M = begin('own_bars'); [M.sw((x, y, 0), (.05, 1.5, .05), 'cool', 'lampE') for y in np.arange(-30, 6.1, 6) for x in (-4.86, 4.86)]; M.bake(4, .3, None, .9)
out('shaft', S)
