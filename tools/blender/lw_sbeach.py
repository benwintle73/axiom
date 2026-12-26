# What lies on the shingle, and the black spur between the beach and the cove. Models lw_sbeach: west, east, spur, run (the water from the drain).
from lw_skit import *
r = np.random.default_rng(44); W, E = Mesh('west'), Mesh('east'); half = lambda x: W if x < 1 else E; G0 = lambda x, z: float(gy(x, z)); BX = LAY['boxes']; KD = lambda k: [b for b in BX if b['kind'] == k]
blk = [(b['x'], b['z'], max(b['hx'], b['hz'])) for b in BX if b['kind'] in ('wreck12', 'boulder', 'teeth', 'spur')]; free = lambda x, z, q=.3: all(math.hypot(x - a, z - b) > c + q for a, b, c in blk)
def hang(M, x, y, z, a, w, h, k=None):  # a bunch of weed on a face that looks to angle a
    cd_(M, (x, y - h / 2, z), w, k or f'hang{int(r.integers(3))}', (-.12, a, r.normal(0, .12)), h)
def flat(M, x, z, w, k, yaw, dz=.02, d=None):  # weed that lies on the ground and follows it
    rc = SC[k]; d = d or w * (rc[3] - rc[1]) / (rc[2] - rc[0]); nx, nz = (5, 3) if not LO else (2, 2); c, s = math.cos(yaw), math.sin(yaw); grid(M, [[(x + u * w * c + v * d * s, G0(x + u * w * c + v * d * s, z - u * w * s + v * d * c) + dz, z - u * w * s + v * d * c) for u in np.linspace(-.5, .5, nx)] for v in np.linspace(-.5, .5, nz)], 'scards', '#ffffff', (0, 1, 0), [[(rc[0] + (rc[2] - rc[0]) * u, rc[3] + (rc[1] - rc[3]) * v) for u in np.linspace(0, 1, nx)] for v in np.linspace(0, 1, nz)])
# ---- boulders, rounded by the sea, weed round their feet
for i, b in enumerate(KD('boulder')):
    M = half(b['x']); n0 = len(M.parts.get('rrock', [])); boulder(M, b['x'], b['y'], b['z'], b['hx'] * 1.03, b['hy'] + .02, b['hz'] * 1.03, b.get('yaw', 0), i + 90, 3 if not LO else 2)
    for a in np.arange(9 if not LO else 3) * (.698 if not LO else 2.1) + i: c, s = math.sin(a), math.cos(a); hang(M, b['x'] + c * b['hx'] * .97, G0(b['x'], b['z']) + r.uniform(.35, .75), b['z'] + s * b['hz'] * .97, a, r.uniform(.45, .8), r.uniform(.5, .85))
    for k in range(6 if not LO else 0): a = r.uniform(0, 6.28); q = max(b['hx'], b['hz']) + r.uniform(.05, .6); s = .07 + .22 * r.random() ** 2; x, z = b['x'] + q * math.sin(a), b['z'] + q * math.cos(a); lump(M, r, (x, G0(x, z) + s * .3, z), (s, s * .6, s * .8), 'rrock', ROK, 10, br=False)
# ---- boats that did not get off again. local: bow +x
def hullg(L_, B_, H_, ns, nt, sd, t0=0.): 
    S_ = np.linspace(-1, 1, ns); T_ = np.linspace(t0, 1, nt); f = lambda s: max(.03, (1 - abs(max(0, s)) ** 2.3) * (1 - .28 * max(0, -s) ** 2)); return [[(s * L_ / 2 + .25 * (1 - t) * max(0, s) ** 3, H_ * (1 - t) ** 1.0 + .16 * H_ * s * s * (1 - t), sd * B_ / 2 * f(s) * (1 - t ** 2.6) ** .6) for s in S_] for t in T_]
def wreck(M, b, i, kind):
    Q = Mesh('q'); q = np.random.default_rng(i + 7); L_, B_, H_ = 6.1, 2.35, 1.35; ns, nt = (25, 9) if not LO else (8, 4); steel = kind == 'steel'; m = 'srust' if steel else 'spaint'; col = {'steel': '#7a8a8c', 'wood': ('#6d8f86', '#a8b0aa', '#8a5a4a')[i % 3], 'burnt': '#1a1816'}[kind]; cx, cw = q.uniform(-.5, .5), q.uniform(.16, .30)
    for sd in (-1, 1):
        G = hullg(L_, B_, H_, ns, nt, sd); hole = lambda a, c: kind == 'burnt' and q.random() < .62 or not steel and sd > 0 and abs((a + .5) / (ns - 1) * 2 - 1 - cx) < cw * (1.25 - c / nt * .9) + q.normal(0, .03) or steel and sd > 0 and math.hypot(((a + .5) / (ns - 1) * 2 - 1 - cx) * 2.4, (c + .5) / (nt - 1) - .35) < .30
        for a in range(ns - 1):
            for c in range(nt - 1):
                if hole(a, c): continue
                for o in (1, -1): p = [[tuple(np.array(G[c + e][a + d]) - (0, 0, sd * (.0 if o > 0 else .035))) for d in (0, 1)] for e in (0, 1)]; grd(Q, p, m if o > 0 or steel else 'wood', (0, -.1, sd * o), col if o > 0 else '#6a5a46' if kind != 'burnt' else '#171412', lambda v: (v[0], v[1] * 1.3 + .2 * sd), 60)
        for s in np.linspace(-.82, .85, 11 if not LO else 4):  # ribs
            k = int((s + 1) / 2 * (ns - 1)); P = [np.array(G[c][k]) - (0, 0, sd * .06) for c in range(0, nt, 1 if not LO else 2)]; P = P[int(q.integers(0, 3)) if not steel and abs(s - cx) < cw * 1.6 else 0:]; [Q.strut(u, v, .06, .05, 'wood' if not steel else 'srust', '#4c4032' if kind == 'wood' else col if steel else '#15120f') for u, v in zip(P, P[1:])]
        if kind != 'burnt': P = [np.array(G[0][a]) for a in range(ns)]; [Q.strut(u, v, .08, .07, 'wood' if not steel else 'srust', '#7d6a50' if not steel else col) for a, (u, v) in enumerate(zip(P, P[1:])) if steel or sd < 0 or abs((a + .5) / (ns - 1) * 2 - 1 - cx) > cw]
    Q.strut((-L_ / 2, -.03, 0), (L_ / 2 - .1, -.03, 0), .10, .16, 'wood' if not steel else 'srust', '#3f352a' if not steel else col); Q.strut((L_ / 2 - .12, 0, 0), (L_ / 2 + .26, H_ * 1.2, 0), .10, .13, 'wood' if not steel else 'srust', '#4c4032' if not steel else col)
    if kind != 'burnt': grd(Q, [[(-L_ / 2 + .01, y, v * B_ * .33 * (y / H_) ** .5) for v in (-1, 0, 1)] for y in (.05, .6, H_ * 1.12)], m, (-1, 0, 0), col, lambda v: (v[2], v[1])); grd(Q, [[(-L_ / 2 + .05, y, v * B_ * .33 * (y / H_) ** .5) for v in (-1, 0, 1)] for y in (.05, .6, H_ * 1.12)], 'wood', (1, 0, 0), '#5a4c3a', lambda v: (v[2], v[1]))
    for s in (-.45, .1, .5): kind != 'burnt' and q.random() < .8 and Q.box((s * L_ / 2, H_ * .62, 0), (.26, .04, B_ * .80), 'wood', '#7d6a50', .006, (q.normal(0, .06), 0, q.normal(0, .08)))
    if steel: Q.b2((-2.0, .1, -.4), (-1.1, .85, .4), 'srust', '#5c625e', .03); Q.cyl((-1.5, .85, .1), (-1.5, 1.35, .15), .05, 10 if not LO else 5, 'steel', RST)
    roll = (.34, -.42, .30, .26, -.36, .40)[i]; g = G0(b['x'], b['z']); turn(M, Q, (b['x'], g - .16, b['z']), (roll * (1 if kind != 'burnt' else .3), b['yaw'], (-1) ** i * .05)); c, s = math.cos(b['yaw']), math.sin(b['yaw'])
    for k in range(16 if not LO else 2):  # boards round about
        u, v = q.uniform(-4, 4), q.choice([-1, 1]) * q.uniform(1.2, 2.6); x, z = b['x'] + u * c + v * s, b['z'] - u * s + v * c; l = q.uniform(.4, 2.0); yw = q.uniform(0, 3.14); a_ = np.array((x - l / 2 * math.cos(yw), 0, z + l / 2 * math.sin(yw))); b_ = np.array((x + l / 2 * math.cos(yw), 0, z - l / 2 * math.sin(yw))); a_[1], b_[1] = G0(a_[0], a_[2]) + .02, G0(b_[0], b_[2]) + q.uniform(.02, .12); M.strut(a_, b_, q.uniform(.08, .2), .022, 'wood' if not steel else 'srust', ('#5c5040', '#7a6c56', '#1c1916')[int(q.integers(3))] if not steel else col)
    for k in range(8 if not LO else 2): u, v = q.uniform(-2.6, 2.6), q.choice([-1, 1]); hang(M, b['x'] + u * c + v * s * 1.05, g + q.uniform(.4, .8), b['z'] - u * s + v * c * 1.05, b['yaw'] + (0 if v > 0 else math.pi), .5, .6)
for i, b in enumerate(KD('wreck12')): wreck(half(b['x']), b, i, ('wood', 'steel', 'wood', 'burnt', 'steel', 'wood')[i])
# ---- concrete teeth: cast points, their corners gone, each sunk its own way
for i, b in enumerate(KD('teeth')):
    M = half(b['x']); q = np.random.default_rng(i); Q = Mesh('q'); a, t, h = .78, .30, 1.38; V = [(sx * a, -.35, sz * a) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(sx * t, h * .62, sz * t) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(sx * t * .72, h * .74, sz * t * .72) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; V = np.array(V) + q.normal(0, .025, (12, 3)); V[8 + int(q.integers(4))] -= (.0, .16, 0)
    Q.add(V, [[k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k][::-1] for k in range(4)] + [[4 + k, 4 + (k + 1) % 4, 8 + (k + 1) % 4, 8 + k][::-1] for k in range(4)] + [[11, 10, 9, 8]], 'stone', '#b9bab6', ang=20); LO or Q.tube([(.12 * math.cos(u), h * .72 + .13 * math.sin(u), 0) for u in np.linspace(0, math.pi, 7)], .016, 6, 'steel', RST); turn(M, Q, (b['x'], G0(b['x'], b['z']), b['z']), (q.normal(0, .07), b['yaw'] + q.normal(0, .15), q.normal(0, .07)))
    for k in range(5 if not LO else 2): u = k * 1.57 + b['yaw'] + q.normal(0, .2); hang(M, b['x'] + .62 * math.sin(u), G0(b['x'], b['z']) + .45, b['z'] + .62 * math.cos(u), u, .6, .5)
# ---- the drain: an iron lip, a grating that was cut, what runs out of it
g = G0(0, 10.6); E.b2((-1.98, g - .12, 9.7), (1.98, g + .07, 11.2), 'srust', '#6a6f6c', .02 if not LO else 0); E.b2((-1.98, g + .0, 11.1), (1.98, g + .16, 11.24), 'srust', '#7d827e', .02 if not LO else 0)
for s in (-1, 1): E.b2((s * 1.95 - .09, g - .3, 9.95), (s * 1.95 + .09, g + 2.8, 10.42), 'srust', '#7d827e', .015 if not LO else 0)
E.b2((-2.06, 4.84, 9.95), (2.06, 5.04, 10.42), 'srust', '#7d827e', .015 if not LO else 0); Q = Mesh('q')
for i in range(8): Q.cyl((-1.7 + i * .243, .05, 0), (-1.7 + i * .243, 2.78 if i not in (3, 4) else (.7, 1.0)[i - 3], 0), .028, 8 if not LO else 4, 'srust', '#6a5a4e')
for y in (.4, 1.5, 2.5): Q.b2((-1.78, y, -.03), (.06, y + .06, .03), 'srust', '#6a5a4e', .005 if not LO else 0)
turn(E, Q, (-3.9, g + .05, 10.50), (-.10, -.12, 0)); R_ = Mesh('run'); z_ = np.linspace(10.8, 47, 40 if not LO else 13); mid = lambda z: .5 * math.sin(z * .23) + .9 * math.sin(z * .11 + 2) * float(sm(12, 30, z)); wd = lambda z: 1.35 - .55 * float(sm(11, 17, z)) + 1.1 * float(sm(30, 47, z)); grd(R_, [[(mid(z) + u * wd(z), G0(mid(z) + u * wd(z), z) + (.028 if z > 11.3 else .16), z) for u in np.linspace(-1, 1, 5 if not LO else 3)] for z in z_], 'swater', (0, 1, 0), '#ffffff', lambda p: (p[0] / 1.35 * .5 + .5, p[2]))
# ---- the cable box at the foot of the wall
b = KD('cable12')[0]; x, z = b['x'], b['z']; g = G0(x, z); M = W; M.b2((x - .82, g - .3, z - .42), (x + .82, g + .16, z + .5), 'stone', '#b9bab6', .03 if not LO else 0); M.b2((x - .69, g + .16, z - .34), (x + .69, g + 1.82, z + .34), 'srust', '#8f9a98', .025 if not LO else 0); M.b2((x - .76, g + 1.82, z - .38), (x + .76, g + 1.90, z + .44), 'srust', '#8f9a98', .02 if not LO else 0)
for s in (-1, 1): M.b2((x + (0 if s > 0 else -.64), g + .24, z + .335), (x + (.64 if s > 0 else 0) - .012, g + 1.75, z + .362), 'srust', '#a2aca9', .012 if not LO else 0); LO or [M.b2((x + s * .62 - .03, g + y, z + .36), (x + s * .62 + .03, g + y + .14, z + .385), 'steel', GAL, .006) for y in (.4, 1.4)]; LO or [M.b2((x + s * .32 - .2, g + 1.42 + k * .05, z + .358), (x + s * .32 + .2, g + 1.445 + k * .05, z + .375), 'coat', '#202426', 0) for k in range(5)]
M.b2((x - .035, g + .85, z + .36), (x + .035, g + 1.1, z + .41), 'steel', '#b9bebe', .01); p = LD['ca']['p']; M.b2((x - .22, p[1] - .05, 9.9), (x + .22, p[1] + .12, 11.0), 'coat', '#3b4346', .02 if not LO else 0); lampof(M, 'wall', lambda q: q.b2((x - .18, p[1] - .09, 10.35), (x + .18, p[1] - .04, 10.95), 'coat', '#ffffff', 0), '#ffb860')
for k in range(6 if not LO else 3): xx = x - .45 + .18 * k * (1 if not LO else 2); M.tube(fillet([np.array(v, float) for v in ((xx, g + 1.88, z - .1), (xx, g + 2.4, z - .16), (x - .3 + .12 * k, g + 3.0, 10.30), (x - .3 + .12 * k, 14, 10.42), (x - .3 + .12 * k, 39.9, 11.06))], .15, 3) if not LO else [(xx, g + 1.88, z), (x - .3 + .24 * k, 3.4, 10.3), (x - .3 + .24 * k, 39.9, 11.05)], .038 if not LO else .06, 6 if not LO else 3, 'coat', '#1c1f21')
for y in np.arange(4.5, 39, 3.2 if not LO else 99): yy = 10.30 + .95 * max(0, y - 3) / 37; M.b2((x - .42, y, yy - .25), (x + .48, y + .07, yy + .12), 'steel', GAL, 0)
for i, (x, y, z) in enumerate(LAY['SEARCH']):  # iron brackets under the three lights
    M = half(x); [M.strut((x + s * .5, 39.96, 9.2), (x + s * .5, 39.2, 11.9), .14, .18, 'steel', '#6f777b') for s in (-1, 1)]; M.b2((x - .8, 39.12, 10.7), (x + .8, 39.24, 12.0), 'steel', '#6f777b', 0); LO or [M.strut((x + s * .5, 37.2, 10.85), (x + s * .5, 39.1, 11.8), .10, .10, 'steel', '#6f777b') for s in (-1, 1)]
# ---- wrack: two lines of it, and what came with it
for y0, n, k0 in ((.10, 54, 0), (.92, 70, 1)):
    for i in range(n if not LO else n // 5):
        x = r.uniform(-60, 57); zz = np.linspace(20, 62, 85); h_ = gy(np.full(85, x), zz); j = int(np.argmin(np.abs(h_ - y0 - r.normal(0, .06)))); z = zz[j] + r.normal(0, .35)
        if free(x, z, -.6): flat(half(x), x, z, r.uniform(1.6, 3.2), f'weed{int(r.integers(4))}', r.normal(0, .25))
for i in range(26 if not LO else 4): x = r.uniform(68, 118); z = r.uniform(24, 33); flat(E, x, z, r.uniform(1.6, 3), f'weed{int(r.integers(4))}', r.normal(0, .4))
for i in range(560 if not LO else 40):  # stones: along the wall's foot, round what stands, in drifts
    if i % 3 == 0: x, z = r.uniform(-61, 58), 10.2 + abs(r.normal(0, 1.1))
    elif i % 3 == 1: a, b_, c = blk[int(r.integers(len(blk)))]; t = r.uniform(0, 6.28); x, z = a + (c + abs(r.normal(0, .8))) * math.cos(t), b_ + (c + abs(r.normal(0, .8))) * math.sin(t)
    else: x, z = r.uniform(-60, 122), r.uniform(11, 58)
    if abs(x) < 2.6 and z < 22 or x > 66 and abs(x - 84) < 7 or not free(x, z, -.4): continue
    s = (.05 + .22 * r.random() ** 3) * (2 if LO else 1); lump(half(x), r, (x, G0(x, z) + s * .25, z), (s, s * r.uniform(.5, .75), s * r.uniform(.7, 1.1)), 'rrock', ROK, 9 if not LO else 6, br=False)
for i in range(46 if not LO else 8):  # out of the boats: jackets, cans, oars, bundles, boxes
    x, z = r.uniform(-58, 57), r.uniform(16, 60); M = half(x); g = G0(x, z); yw = r.uniform(0, 6.28); k = i % 6
    if not free(x, z) or abs(x) < 2.5 and z < 24: continue
    if k == 0: Q = Mesh('q'); [Q.box((s * .15, .07, 0), (.24, .11, .46), 'cloth', '#b8542a', .04 if not LO else 0, (0, 0, s * .1), seg=2) for s in (-1, 1)]; LO or Q.tube([(-.2, .1, .1), (0, .14, .12), (.25, .1, .1), (.5, .02, .3)], .012, 5, 'coat', '#d8d5c8'); turn(M, Q, (x, g, z), (r.normal(0, .15), yw, r.normal(0, .15)))
    elif k == 1: Q = Mesh('q'); Q.b2((-.17, 0, -.08), (.17, .44, .08), 'coat', '#4c5a3c', .03 if not LO else 0); LO or [Q.b2((-.12, .44, z_ - .012), (.12, .475, z_ + .012), 'coat', '#4c5a3c', .006) for z_ in (-.04, .04)]; turn(M, Q, (x, g + .08, z), (P2 * (i % 4 > 1), yw, .1))
    elif k == 2: c, s = math.cos(yw), math.sin(yw); p, q_ = np.array((x - c, 0, z - s)), np.array((x + c, 0, z + s)); p[1], q_[1] = G0(p[0], p[2]) + .03, G0(q_[0], q_[2]) + .05; M.cyl(p, q_, .022, 8 if not LO else 4, 'wood', '#a08a66'); M.strut(q_, q_ + (q_ - p) * .28, .15, .02, 'wood', '#a08a66')
    elif k == 3: M.box((x, g + .13, z), (.62, .30, .42), 'cloth', ('#4a5662', '#6e5648', '#5a5c48')[i % 3], .11 if not LO else 0, (r.normal(0, .1), yw, r.normal(0, .1)), seg=2)
    elif k == 4: box_(M, x, g - .03, z, .7, .34, .48, yw, '#7d6c52', i, i % 4 > 1)
    else: coil(M, x, g, z, .3, 3, .02, i, '#8a7c5c')
# ---- the spur: one long back of black rock, broken along its beds, falling into the sea
Q = Mesh('spur'); SP = KD('spur'); zc = [9.0] + [b['z'] for b in SP] + [81.]; hx = [3.7] + [b['hx'] + .25 for b in SP] + [1.3]; hh = [14.6] + [b['y'] + b['hy'] + .35 for b in SP] + [.6]; xc = [60.] + [b['x'] for b in SP] + [61.9]
Z = np.linspace(8.6, 82, 74 if not LO else 17); K_ = 30 if not LO else 9; G = []
for z in Z:
    X, HX, HH = np.interp(z, zc, xc), np.interp(z, [9, 9, 34.5, 36, 54, 55.5, 68, 70, 78, 82], [3.9, 3.9, 3.9, 3.7, 3.6, 3.3, 3.2, 2.5, 2.3, .8]), np.interp(z, [9, 34, 36.5, 54, 56.5, 68, 70.5, 78, 82], [15.0, 14.6, 12.8, 12.4, 8.8, 8.3, 5.4, 4.8, -1.0]); row = []
    for k in range(K_ + 1):
        a = k / K_; t = a * 2 - 1; side_ = min(1, (1 - abs(t)) / .36) if abs(t) > 0 else 1; y = -3.6 + (HH + 3.6) * float(np.clip(side_, 0, 1)) ** .9; wv = (1.0 if abs(t) > .64 else abs(t) / .64); bed = y * 1.05 + z * .22; f = bed - math.floor(bed); out_ = .75 * float(h2(math.floor(bed), 2.)) * float(sm(0, .18, f) * sm(1, .8, f)) + 1.2 * (float(fb(z * .28, y * .35 + t, 4)) - .35) + 1.5 * (1 - (y + 3.6) / (HH + 3.6)); dy = 1.6 * (float(fb(z * .4 + 3, t * 3, 4)) - .3) * (abs(t) < .66); row.append((X + math.copysign(1, t) * wv * (HX + max(0, out_)), y + dy, z + .5 * (float(fb(y * .5, z * .4 + t * 3, 3)) - .5)))
    G.append(row)
grd(Q, G, 'rrock', lambda p: (p[0] - np.interp(p[2], zc, xc), 1.2 * max(0, p[1] - 4), 0), ang=30)
for i in range(60 if not LO else 9): s = r.choice([-1, 1]); z = r.uniform(12, 80); x = float(np.interp(z, zc, xc)) + s * (np.interp(z, zc, hx) + r.uniform(1.4, 3.4)); q = .25 + .75 * r.random() ** 2; lump(Q, r, (x, float(gy(x, z)) + q * .2, z), (q, q * .7, q * r.uniform(.6, 1.1)), 'rrock', ROK, 13 if not LO else 7, br=False)
for i in range(70 if not LO else 8): s = r.choice([-1, 1]); z = r.uniform(26, 79); x = float(np.interp(z, zc, xc)) + s * (np.interp(z, zc, hx) + 1.75); hang(Q, x, float(gy(x, z)) + r.uniform(.7, 1.3), z, s * P2, r.uniform(.7, 1.3), r.uniform(.8, 1.3))
nr = ground_tris(-62, 124, 8, 84, 3.)
for M in (W, E, Q): shade(M, nr, 14 if not LO else 7, 1.7, .32)
R_.ao = {m: np.ones((len(q), 3)) for m, q in R_.parts.items()}; out('sbeach', [W, E, Q, R_])
