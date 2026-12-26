# Six squares before the tower with their walls, lamps, planters, benches, ticket machines, pillars and fountain; the pump room of the aquarium and the motor room of the planetarium; the hall at the foot of the tower. Run as said in tk_kit.py
from tk_kit import *
r = np.random.default_rng(12); C, F = Mesh('q_things'), Mesh('q_floor'); W_ = Mesh('q_walls'); GR, GD, ST = '#c9c6bf', '#7c7c7a', '#9aa0a0'
# paving: six fields, pale and dark in turn, with dark bands and steel strips between
ZZ = [-226, -201, -176, -151]
for i in range(3):
    for j, (a, b) in enumerate(((-32, -.8), (.8, 32))): fl(F, a, b, ZZ[i] + (.5 if i else 0), ZZ[i + 1] - (.5 if i < 2 else 0), 0, 'fplaza', '#d6d3cc' if (i + j) % 2 else '#8a8a88', 3.)
for a, b, c, d in ((-34, -32, -226, -150), (32, 34, -226, -150), (-32, 32, -151, -150)): fl(F, a, b, c, d, 0, 'fplaza', '#5c5c5c', 3.)
fl(F, -.8, .8, -226, -151, 0, 'fplaza', '#4c4d4f', 3.); [fl(F, a, b, z - .5, z + .5, 0, 'fplaza', '#4c4d4f', 3.) for z in (-201, -176) for a, b in ((-32, -.8), (.8, 32))]
[C.b2((x - .02, -.01, -226), (x + .02, .004, -151), 'metal', '#9aa0a0', 0) for x in (-.82, .82)]
def tact(x0, x1, z0, z1): C.b2((x0, 0, z0), (x1, .006, z1), 'coat', '#c2a02e', 0); not LO and [C.b2((x0 + .03 + q, .006, z), (x0 + .065 + q, .011, min(z1, z + .27)), 'coat', '#d0ae38', 0) for q in (0, .07, .14, .21) for z in np.arange(z0 + .015, z1 - .1, .3)] if z1 - z0 > .5 else None
tact(-6.15, -5.85, -184, -150.1); C.b2((-6.15, 0, -184.3), (-3.7, .006, -184), 'coat', '#c2a02e', 0); tact(-4., -3.7, -225.6, -184)
# walls: precast panels between ribs, dark plinth, slats over them, coping; runs of rain
def run_(side, pl, a0, a1, holes=()):
    out_ = {'n': 's', 's': 'n', 'w': 'e', 'e': 'w'}; n = AX[side][1]; s = n[0] + n[2]; f = pl + s * .3; wall(W_, side, f, a0, a1, 7.6, [h for h in holes], 'wall', '#b4b0a6', 0, .3, 3.2)
    for a, b in ((a0, a1),):
        k = max(1, round((b - a) / 3.4)); e = np.linspace(a, b, k + 1)
        for c, d in zip(e[:-1], e[1:]):
            m = (c + d) / 2
            if any(p < m < q and w > 6 for p, q, _, w in holes): continue
            onwall(W_, side, f, c + .10, d - .10, 7.75, 11.7, -.28, -.22, 'coat', '#23272a', 0)
            for y in (np.arange(7.9, 11.65, .30) if not LO else np.arange(7.95, 11.6, .9)): W_.box(wp(side, f, m, y, -.06), (d - c - .2, .03, .22) if side in 'ns' else (.22, .03, d - c - .2), 'metal', '#7f8688', 0, (.5 * s if side in 'ns' else 0, 0, -.5 * s if side in 'ew' else 0))
        for c in e:
            if any(p - .3 < c < q + .3 for p, q, _, w in holes if w > 3): continue
            onwall(W_, side, f, c - .11, c + .11, 0, 11.9, -.02, .14, 'metal', '#83898a', .015)
        lo_ = [(p, q) for p, q, u, _ in sorted(holes) if u < .1]; c = a
        for p, q in lo_ + [(b, b)]: p > c and (onwall(W_, side, f, c, p, 0, .45, 0, .06, 'plaza', '#4e4f50', .01), onwall(W_, side, f, c, p, 7.6, 7.75, -.3, .10, 'metal', '#8c9293', .01), onwall(W_, side, f, c, p, 11.7, 12, -.6, .16, 'wall', '#8f8c84', .02), drips(W_, side, f, c, p, 7.55, 3.2, int((p - c) / 5), int(abs(pl) + c + 500), w=1.8)); c = q
run_('s', -150, -34, -10.4); run_('s', -150, -1.6, 34); run_('w', -34, -226, -150, [(-166, -162, 0, 3.6 if 0 else 3.2)]); run_('e', 34, -226, -150, [(-214, -210, 0, 3.2)]); run_('n', -226, -34, 34, [(-4, 4, 0, 4)])
for x in (-10.4, -1.6): W_.b2((x - .02, 0, -150.3), (x + .02, 12, -149.7), 'wall', '#b4b0a6', 0); W_.b2((x - .15, 0, -150.36), (x + .15, 12.02, -150.28), 'metal', '#83898a', .01)
# doorways to the motor rooms and into the tower
for sd, x, z, k in (('w', -34, -164, 'suizo'), ('e', 34, -212, 'plane')):
    s = 1 if sd == 'w' else -1; f = x + s * .3
    for a in (-2.12, 2.0): onwall(C, sd, f, z + a, z + a + .12, 0, 3.32, -.6, .08, 'metal', ST, .01)
    onwall(C, sd, f, z - 2.12, z + 2.12, 3.2, 3.34, -.6, .08, 'metal', ST, .01); boxsign(C, (f + s * .12, 4.05, z), 4.2, .98, .2, k, 'oshi', P2 * s, 1); [(boxsign(C, (f + s * .10, 1.75, z + q), 1.1, 1.56, .12, 'fishp' if sd == 'w' else 'starp', 'oshi', P2 * s, 1)) for q in (-3.4, 3.4)]; onwall(C, sd, f, z - 2., z + 2., 3.36, 3.48, 0, 1.5, 'metal', '#8c9293', .02)
boxsign(C, (0, 6.1, -225.58), 7.6, 1.3, .24, 'tenbo', 'oshi', 0, 1); C.b2((-5.2, 4.25, -225.72), (5.2, 4.42, -223.2), 'metal', '#a2a8a8', .03); [C.b2((x - .05, 4.18, -225.7), (x + .05, 4.26, -223.3), 'metal', '#7c8283', .01) for x in np.linspace(-5, 5, 7)]; [C.cyl((x, 4.4, -223.4), (x, 6.9, -225.65), .02, 6, 'metal', '#c4c8c8') for x in (-4.6, 4.6)]; [lit(C, 'oshi', lambda q: q.lathe([(.01, -.02), (.10, .0)], 12, 'coat', '#ffffff', (x, 4.23, -224.4), capt=False), '#fff2dc') for x in (-3.4, -1.1, 1.1, 3.4)]
for x in (-4.15, 4.0): C.b2((x, 0, -226.4), (x + .15, 4, -225.6), 'metal', ST, .012)
card(W_, 's', -150.3, 6.5, 2.9, 1.1, 'oshi', d=.02); card(W_, 's', -150.3, 14, 2., 3.2, 'closed', d=.02); card(W_, 'n', -225.7, 9, 2., 3.0, 'closed', d=.02)
[boxsign(C, (x, 2., -225.56), 1.2, 1.7, .14, k, 'oshi', 0, 1) for x, k in ((-13.6, 'fishp'), (-17, 'starp'), (17, 'fishp'), (20.4, 'starp'))]
# great lamps on arms from the walls
for l in [l for l in LAY['lights'] if l['id'].startswith('sq')]:
    x, y, z = l['p']; s = np.sign(x); disclamp(C, (x, y, z), 1.15, 'oshi', .6); lit(C, 'oshi', lambda q: q.lathe([(1.151, -.0), (1.151, .03)], 32, 'coat', '#ffffff', (x, y, z), capb=False, capt=False), '#eef3ff', .3); C.cyl((x, y + .5, z), (x, y + 1.3, z), .09, 10, 'metal', ST); C.truss((x - s * .6, y + 1.5, z), (s * 33.75, y + 1.5, z), .5, .55, 9 if not LO else 4, 'metal', ST, .07, .035); C.cyl((x, y + 1.3, z), (s * 33.7, y - 2.0, z), .035, 6, 'metal', ST); C.b2((min(s * 33.6, s * 33.9), y - 2.4, z - .5), (max(s * 33.6, s * 33.9), y + 2., z + .5), 'metal', '#7c8283', .03)
# what stands on the squares
for b in boxes('planter'):
    (x0, y0, z0), (x1, y1, z1) = lo_hi(b); t = .10; h = .52; [C.b2(p, q, 'plaza', '#8d8b86', .02) for p, q in (((x0, 0, z0), (x1, h, z0 + t)), ((x0, 0, z1 - t), (x1, h, z1)), ((x0, 0, z0 + t), (x0 + t, h, z1 - t)), ((x1 - t, 0, z0 + t), (x1, h, z1 - t)))]; C.b2((x0 + .05, h - .06, z0 + .05), (x1 - .05, h - .05, z1 - .05), 'ball', '#4a3d30', 0); n = max(1, int(max(x1 - x0, z1 - z0) / 1.25)); along = x1 - x0 > z1 - z0
    for i in range(n): u = (i + .5) / n; X, Z = (x0 + (x1 - x0) * u, b['z']) if along else (b['x'], z0 + (z1 - z0) * u); bush(C, X, Z, h - .12, .62 if along else .60, .60, .60 if along else .62, int(abs(X * 7 + Z)), 200)
for b in boxes('bench11'):
    (x0, y0, z0), (x1, y1, z1) = lo_hi(b); al = x1 - x0 > z1 - z0; L_ = max(x1 - x0, z1 - z0); Q = Mesh('q'); [Q.b2((-L_ / 2, .40, -.44 + k * .125), (L_ / 2, .45, -.44 + k * .125 + .10), 'wood', '#7a6248', .012) for k in range(7)]; [Q.b2((-L_ / 2, .55 + k * .13, .40), (L_ / 2, .65 + k * .13, .45), 'wood', '#7a6248', .012) for k in range(3)]
    for x in (-L_ / 2 + .3, 0, L_ / 2 - .3): Q.b2((x - .05, 0, -.42), (x + .05, .40, .42), 'metal', '#6a7072', .015); Q.b2((x - .03, .4, .43), (x + .03, .95, .49), 'metal', '#6a7072', .01)
    for x in (-L_ / 4, L_ / 4): Q.tube([(x, .45, -.40), (x, .63, -.36), (x, .63, .30), (x, .56, .42)], .016, 7, 'metal', '#9aa0a0')
    C.merge(Q, (b['x'], 0, b['z']), 0 if al else P2)
for i, b in enumerate(boxes('pillar11')):
    x, z = b['x'], b['z']; C.b2((x - .7, 0, z - .7), (x + .7, .35, z + .7), 'plaza', '#4e4f50', .02); C.b2((x - .64, .35, z - .64), (x + .64, 5., z + .64), 'metal', '#8c9293', .03); [boxsign(C, (x + a * .60, 1.75, z + c * .60), 1.0, 1.42, .10, ('fishp', 'starp')[(i + (a != 0)) % 2], 'oshi', y, 1) for a, c, y in ((0, 1, 0), (1, 0, P2), (0, -1, np.pi), (-1, 0, -P2))]; [lit(C, 'oshi', lambda q: q.b2((x - .645, y, z - .645), (x + .645, y + .10, z + .645), 'coat', '#ffffff', 0), '#dfe9ff', .5) for y in (3.2, 4.6)]
    [card(C, s, pl, a, 3.9, .9, 'oshi', d=.006) for s, pl, a in (('n', z + .64, x), ('s', z - .64, x))]
for b in boxes('ticket'):
    (x0, y0, z0), (x1, y1, z1) = lo_hi(b); C.b2((x0, 0, z0), (x1, .12, z1), 'plaza', '#4e4f50', .01); C.b2((x0 + .06, .12, z0 + .06), (x1 - .06, 2.28, z1 - .06), 'metal', '#b9bdbc', .03); C.b2((x0, 2.28, z0), (x1, 2.4, z1), 'metal', '#5c6264', .02); al = x1 - x0 > z1 - z0
    for s in (-1, 1):
        for k in (-1, 0, 1):
            u = k * 1.02
            if al: cd(C, (b['x'] + u, 1.22, b['z'] + s * (b['hz'] - .055)), .92, 'ticket', (0, 0 if s > 0 else np.pi, 0), 1.29, reg='oshi'); C.b2((b['x'] + u - .47, .56, b['z'] + s * (b['hz'] - .06)), (b['x'] + u + .47, .58, b['z'] + s * b['hz']), 'metal', '#6a7072', .004)
            else: cd(C, (b['x'] + s * (b['hx'] - .055), 1.22, b['z'] + u), .92, 'ticket', (0, s * P2, 0), 1.29, reg='oshi')
        
b = boxes('fountain11')[0]; X, Z = b['x'], b['z']; Hw = 3.
[C.b2((X + a - (Hw if c else .25), 0, Z + d - (.25 if c else Hw - .5)), (X + a + (Hw if c else .25), .55, Z + d + (.25 if c else Hw - .5)), 'plaza', '#6c6b68', .03) for a, d, c in ((0, -2.75, 1), (0, 2.75, 1), (-2.75, 0, 0), (2.75, 0, 0))]; fl(F, X - 2.5, X + 2.5, Z - 2.5, Z + 2.5, .40, 'fasph', '#3a3e42', 3.)
C.lathe([(1.0, .3), (1.05, .5), (.75, .60), (.5, .62), (.42, .9), (.30, .95)], 28, 'plaza', '#8d8b86', (X, 0, Z)); [C.cyl((X + 1.9 * math.cos(a), .4, Z + 1.9 * math.sin(a)), (X + 1.88 * math.cos(a), .52, Z + 1.88 * math.sin(a)), .022, 8, 'metal', '#b9bdbc') for a in np.arange(12) * np.pi / 6]; [lit(C, 'oshi', lambda q: q.lathe([(.07, 0), (.06, .02)], 10, 'coat', '#ffffff', (X + 2.2 * math.cos(a), .41, Z + 2.2 * math.sin(a))), '#7fd0ff') for a in np.arange(8) * np.pi / 4 + .2]
[C.b2((x - .5, .0, z - .015), (x + .5, .02, z + .015), 'metal', '#5c6264', 0) for x in (-28, 28) for z in np.arange(-220, -155, .09 if not LO else 9) if (z + 220) % 25 < 1.]  # drains
# beam lamp, high on the tower
lit(C, 'beam', lambda q: q.lathe([(.01, -.1), (1.1, .1)], 24, 'coat', '#ffffff', (0, 60, -237.2 + 1.9), (-.7, 0, 0), capt=False), '#dfe9ff'); C.lathe([(1.15, .08), (1.2, .2), (.8, 1.2), (.4, 1.4)], 20, 'metal', '#5c6264', (0, 60, -235.3), (-.7, 0, 0))
# ---- the two motor rooms
def room(x, z, fish):
    s = -1 if x < 0 else 1; a0, a1 = z - 3.7, z + 3.7; far = x + s * 3.4 - s * .3; nr = s * 34.3; T_ = '#9fb3b8' if fish else '#a9a4bc'; q = lambda u, v: (min(u, v), max(u, v)); X0, X1 = q(nr, far)
    wall(W_, 'e' if s > 0 else 'w', far, a0, a1, 3.6, [], 'plas', T_, 0, .3, 1.6); [wall(W_, sd, pl, X0, X1, 3.6, [], 'plas', T_, 0, .3, 1.6) for sd, pl in (('n', a0), ('s', a1))]; wall(W_, 'w' if s > 0 else 'e', nr, a0, a1, 3.6, [(z - 2, z + 2, 0, 3.2)], 'plas', T_, 0, .3, 1.6); ceil(W_, X0, X1, a0, a1, 3.6, 'plas', '#8a8c8a', 1.6); fl(F, X0 - .5, X1 + .5, a0, a1, 0.002, 'flino', '#6d7274', 1.2)
    [onwall(W_, sd, pl, u, v, 0, 1.15, 0, .008, 'coat', '#35575e' if fish else '#443f66', 0) for sd, pl, u, v in (('n', a0, X0, X1), ('s', a1, X0, X1), ('e' if s > 0 else 'w', far, a0, a1))]
    b = [b for b in boxes('motor11') if (b['x'] < 0) == fish][0]; (x0, _, z0), (x1, y1, z1) = lo_hi(b); xc = b['x']; C.b2((x0, 0, z0), (x1, .22, z1), 'plas', '#8f8b80', .02); hub = x + s * .35; Q = C; PNT = '#2f6f86' if fish else '#57507e'; D_ = lambda k: x + s * k
    Q.b2((min(D_(.5), D_(.7)), .22, z - .4), (max(D_(.5), D_(.7)), 1.1, z + .4), 'iron', PNT, .03); Q.cyl((hub, 1.1, z), (D_(1.0), 1.1, z), .06, 12, 'metal', '#c4c8c8')
    if fish:
        Q.lathe([(.30, 0), (.62, .06), (.70, .18), (.70, .46), (.62, .58), (.30, .62)], 36, 'iron', PNT, (D_(.72), 1.1, z), (0, 0, -s * P2)); Q.cyl((D_(1.02), 1.1, z + .45), (D_(1.02), 1.1 + .5, z + 1.45), .19, 18, 'iron', PNT); Q.tube(fillet([(D_(1.02), 1.5, z + 1.35), (D_(1.02), 2.9, z + 1.5), (D_(3.0), 2.9, z + 1.5)], .3, 7), .17, 16, 'iron', PNT); Q.tube(fillet([(D_(1.3), 1.1, z), (D_(1.75), 1.1, z), (D_(1.75), .4, z - .9), (D_(1.75), .4, z - 3.6)], .3, 7), .15, 14, 'iron', PNT)
        Q.cyl((D_(1.35), .75, z + .3), (D_(2.35), .75, z + .3), .34, 24, 'iron', '#6c7a50'); [Q.box((D_(1.4 + .09 * k), .75, z + .3), (.02, .74, .74), 'iron', '#6c7a50', .0, (k * 0., 0, 0)) for k in range(10)]
        for c in (-2.7, 2.6):  # tanks and filters
            Q.lathe([(.55, .0), (.55, .12), (.62, .3), (.62, 1.9), (.45, 2.2), (.16, 2.32), (.16, 2.5)], 26, 'iron', '#a8b0ac', (D_(2.35), 0, z + c)); Q.lathe([(.655, 0), (.655, .06)], 26, 'metal', '#8a9092', (D_(2.35), 1.0, z + c)); Q.lathe([(.09, 0), (.09, .03), (.075, .035)], 16, 'metal', '#c9a050', (D_(1.72), 1.5, z + c), (0, 0, s * P2))
        boxsign(C, (D_(2.94), 2.55, z), .01, .01, .01, 'white', 'oshi') if 0 else None
    else:
        Q.lathe([(.55, 0), (.62, .05), (.62, .9), (.55, .95)], 32, 'iron', PNT, (D_(.75), 1.0, z), (0, 0, -s * P2)); [Q.lathe([(.645, 0), (.645, .03)], 32, 'metal', '#8a9092', (D_(.85 + .16 * k), 1.0, z), (0, 0, -s * P2)) for k in range(5)]; Q.b2((min(D_(1.75), D_(2.3)), .22, z - .7), (max(D_(1.75), D_(2.3)), 1.4, z + .7), 'iron', '#4b4e55', .04)
        G = 14; Q.lathe([(1.0, 0), (1.0, .16)], 40, 'iron', '#6f6a58', (D_(2.42), 1.6, z + 1.6), (0, 0, -s * P2)) if 0 else None
        for c in (-2.9, 2.75): Q.b2((min(D_(2.0), D_(3.0)), 0, z + c - .7), (max(D_(2.0), D_(3.0)), 2.3, z + c + .7), 'iron', '#7d7f86', .02); [Q.b2((D_(2.0) - .012, 1.1 + .22 * (k // 4), z + c - .5 + .26 * (k % 4)), (D_(2.0) + .012, 1.2 + .22 * (k // 4), z + c - .36 + .26 * (k % 4)), 'coat', ('#c23a2c', '#d8d4c4', '#3a7a4a')[k % 3], .003) for k in range(12)]; card(C, 'e' if s > 0 else 'w', D_(2.0), z + c, 2.05, .6, 'volt', d=.012)
    for k, t in enumerate(('#6d7376', '#8a5a3a', '#6d7376')): Q.tube(fillet([(nr + s * .3, 3.35 - .0 * k, a0 + .2 + .16 * k), (far - s * .1, 3.35, a0 + .2 + .16 * k), (far - s * .1, .3, a0 + .2 + .16 * k)], .12, 4), .045, 9, 'iron', t)
    l = [l for l in LAY['lights'] if l['id'] == ('fishL' if fish else 'starL')][0]['p']; Q.b2((l[0] - .7, 3.42, l[2] - .10), (l[0] + .7, 3.55, l[2] + .10), 'coat', '#c9ccca', .01); lit(C, 'oshi', lambda q: q.b2((l[0] - .66, 3.38, l[2] - .06), (l[0] + .66, 3.42, l[2] + .06), 'coat', '#ffffff', .01), '#4fd8ff' if fish else '#9a8cff')
    card(C, 'n', a0, D_(1.4), 1.9, .9, 'tachi'); card(C, 's', a1, D_(1.0), 1.9, .5, 'tenken'); lit(C, 'oshi', lambda q: q.lathe([(.03, 0), (.02, .02)], 10, 'coat', '#ffffff', (nr + s * .02, 1.35, z + 2.35), (0, 0, -s * P2)), '#ff8a3a'); Q.b2((min(nr, nr + s * .06), 1.2, z + 2.2), (max(nr, nr + s * .06), 1.7, z + 2.5), 'coat', '#b0b4ae', .01)
    # outside of the hut, over the plaza wall nobody sees it; from the mast one does
    W_.b2((min(s * 34.3, far + s * .6), 3.6, z - 4.3), (max(s * 34.3, far + s * .6), 4.0, z + 4.3), 'wall', '#77756e', 0)
room(*LAY['FISH'], True); room(*LAY['STARS'], False)
W_.bake(12 if not LO else 7, 1.6, 0, .35); C.bake(18 if not LO else 7, 1.3, 0, .30); aofloor(F, [C, W_], 16 if not LO else 8, 1.6, .30); out('square', [C, W_, F])
# ---- the hall at the foot of the tower
B, G = Mesh('l_hall'), Mesh('l_floor'); H = 6.
fl(G, -11.7, 11.7, -240.7, -226.3, 0, 'fplaza', '#b8b6b0', 1.4); fl(G, -4, 4, -226.3, -225.7, 0, 'fplaza', '#5c5c5c', 1.); fl(G, -11.7, 11.7, -249.7, -241.3, 0, 'fplaza', '#5c5c5c', 3.)
wall(B, 'w', -11.7, -240.7, -226.3, H, [], 'plaza', '#4c5054', 0, .3, 1.6); wall(B, 'e', 11.7, -240.7, -226.3, H, [], 'plaza', '#4c5054', 0, .3, 1.6); wall(B, 'n', -240.7, -11.7, 11.7, H, [(-1.1, 1.1, 0, 2.3)], 'plaza', '#5a5d60', 0, .3, 1.6); wall(B, 's', -226.3, -11.7, 11.7, H, [(-4, 4, 0, 4)], 'wall', '#b4b0a6', 0, .3, 1.6); ceil(B, -11.7, 11.7, -240.7, -226.3, H, 'coat', '#3a3e42', 2.)
for sd, pl, a0, a1 in (('w', -11.7, -240.7, -226.3), ('e', 11.7, -240.7, -226.3)):  # timber fins on the long walls
    [onwall(B, sd, pl, z, z + .06, .5, 5.4, 0, .16, 'wood', '#8a6a48', .006) for z in np.arange(a0 + .4, a1 - .2, .36 if not LO else 1.08)]; onwall(B, sd, pl, a0, a1, .38, .5, 0, .2, 'metal', '#7f8688', .008); onwall(B, sd, pl, a0, a1, 5.4, 5.5, 0, .2, 'metal', '#7f8688', .008); lit(B, 'oshi', lambda q: onwall(q, sd, pl, a0 + .1, a1 - .1, 5.52, 5.56, .04, .16, 'coat', '#ffffff', 0), '#ffe0b8', .35)
[B.b2((x - .04, H - .24, -240.6), (x + .04, H - .04, -226.4), 'coat', '#4c5154', 0) for x in np.arange(-11.4, 11.6, .8 if not LO else 2.4)]
for x in (-6, 6): disclamp(B, (x, 5.72, -233), 1.0, 'oshi', .22)
for x in (-7, 7):  # the legs come down through the hall
    z = -232.6; B.lathe([(1.08, 0), (1.08, .10), (1.0, .16), (.98, 5.9), (1.0, 6)], 36 if not LO else 12, 'iron', '#d5dadc', (x, 0, z), ang=30); [B.lathe([(1.0, 0), (1.03, .02), (1.03, .08), (1.0, .10)], 36 if not LO else 12, 'iron', '#c2c8ca', (x, y, z), capb=False, capt=False) for y in (1.9, 3.9)]; not LO and [B.cyl((x + 1.02 * math.cos(a), .16, z + 1.02 * math.sin(a)), (x + 1.02 * math.cos(a), .24, z + 1.02 * math.sin(a)), .035, 6, 'metal', '#8a9092') for a in np.arange(20) * np.pi / 10]
    [B.b2((x + a - (.05 if a else 1.1), 0, z + b - (.05 if b else 1.1)), (x + a + (.05 if a else 1.1), .12, z + b + (.05 if b else 1.1)), 'metal', '#7f8688', .01) for a, b in ((-1.05, 0), (1.05, 0), (0, -1.05), (0, 1.05))]
for b in boxes('gates11'):  # five narrow cabinets each, flaps shut between them
    (x0, _, z0), (x1, y1, z1) = lo_hi(b); n = 5
    for k in range(n): x = x0 + .13 + k * (x1 - x0 - .26) / (n - 1); B.b2((x - .12, .04, z0), (x + .12, .93, z1), 'metal', '#a9aeae', .03); B.b2((x - .13, .93, z0), (x + .13, 1.0, z1), 'coat', '#25292c', .02); lit(B, 'oshi', lambda q: q.b2((x - .06, 1.0, z1 - .20), (x + .06, 1.006, z1 - .08), 'coat', '#ffffff', 0), '#6fd0ff', .5); lit(B, 'oshi', lambda q: q.b2((x - .05, .62, z1), (x + .05, .68, z1 + .004), 'coat', '#ffffff', 0), '#ff5a3a', .6)
    for k in range(n - 1): a = x0 + .27 + k * (x1 - x0 - .26) / (n - 1); c = a + (x1 - x0 - .26) / (n - 1) - .28; m = (a + c) / 2; [B.b2((u, .28, b['z'] - .012), (v, .88, b['z'] + .012), 'tk_glass', '#ffffff', 0) for u, v in ((a, m - .01), (m + .01, c))]; [B.b2((u, .28, b['z'] - .016), (v, .31, b['z'] + .016), 'coat', '#c23a2c', 0) for u, v in ((a, m - .01), (m + .01, c))]
b = boxes('desk11')[0]; (x0, _, z0), (x1, y1, z1) = lo_hi(b); B.b2((x0 + .04, .08, z0 + .04), (x1 - .04, 1.04, z1 - .04), 'wood', '#6e5238', .01); B.b2((x0, 1.04, z0), (x1, 1.1, z1), 'plaza', '#d8d5cc', .012); B.b2((x0 + .08, 0, z0 + .08), (x1 - .08, .08, z1 - .08), 'coat', '#1c1e20', 0); card(B, 'w', x1 - .04, b['z'], .62, 1.7, 'closed'); B.b2((x0 + .25, 1.1, z0 + .5), (x0 + .32, 1.45, z0 + 1.0), 'coat', '#1c1e20', .01); B.lathe([(.06, 0), (.075, .02), (.05, .05), (.02, .06), (.012, .08)], 16, 'metal', '#c9a050', (b['x'] + .1, 1.1, b['z'] + .6))
liftfront(B, 0, -240.7, 0, H, 0, 'oshi'); [boxsign(B, (x, 1.9, -240.62), 1.2, 1.7, .12, k, 'oshi', 0, 1) for x, k in ((-4.6, 'fishp'), (4.6, 'starp'))]; boxsign(B, (0, 4.55, -226.42), .9, .27, .12, 'hijo', 'one', np.pi, 1); card(B, 'n', -240.7, 8.2, 2.2, 2.4, 'closed', d=.012); card(B, 'w', -11.5, -229, 1.7, .5, 'tachi', d=.01)
cabin(B, G, 0, -244.95, -241.34, 0, 2.8); [B.b2((x - .18, 0, -241.4), (x + .18, 2.8, -241.1), 'metal', '#aeb2b1', 0) for x in (-1.45, 1.45)]; B.b2((-1.6, 2.3, -241.4), (1.6, 2.8, -241.1), 'metal', '#aeb2b1', 0); B.b2((-1.1, -.01, -241.3), (1.1, .004, -240.7), 'metal', '#8a9092', 0)
# benches along the hall, a stand with folded maps
for z in (-229.5, -231.2): B.b2((9.9, .38, z - .65), (10.4, .44, z + .65), 'wood', '#8a6a48', .012); [B.b2((9.95, 0, z + q - .03), (10.35, .38, z + q + .03), 'metal', '#6a7072', .01) for q in (-.5, .5)]
B.bake(20 if not LO else 8, 1.5, 0, .30); aofloor(G, [B], 20 if not LO else 8, 1.5, .30); out('lobby', [B, G])
