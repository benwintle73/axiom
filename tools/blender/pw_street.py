# Chapter 14: what stands on the avenue. Meshes: fix_n fix_s (posts, benches, planters, stop, car, tables, strings of bulbs), green_n green_s (limes, beds, flowers, fallen leaves). n = north of the side street.
from pw_kit import *
B_ = [b for b in LAY['boxes']]; bxk = lambda k: [b for b in B_ if b['kind'] == k]
CR = -14.
F = {k: Mesh('fix_' + k) for k in 'ns'}; G_ = {k: Mesh('green_' + k) for k in 'ns'}; half = lambda z: 'n' if z < CR else 's'
FL_ = ('fl_dahlia', 'fl_susan', 'fl_aster', 'fl_cosmos', 'fl_salvia')
# ================ limes
def card(M, p, n, s, k, roll, tint, ao, nrm):  # one spray of leaves: flat, but lit as part of the crown
    n = n / np.linalg.norm(n); u = np.cross((0, 1, 0), n); u = u / (np.linalg.norm(u) + 1e-6) if np.linalg.norm(u) > .05 else np.array([1., 0, 0]); v = np.cross(n, u); c, q = math.cos(roll), math.sin(roll); a, b = u * c + v * q, -u * q + v * c; r = PL[k]; o = s / 2
    P = [p - a * o - b * o, p + a * o - b * o, p + a * o + b * o, p - a * o + b * o]; U = [(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])]; N = [nrm + .35 * (x - p) / o for x in P]; N = [x / np.linalg.norm(x) for x in N]; C = np.sqrt(srgb(tint)); I = ((0, 1, 2), (0, 2, 3))
    M.parts.setdefault('leaf', []).extend((np.array([P[i] for i in t]), np.array([N[i] for i in t]), np.array([U[i] for i in t], float), C, p, ao) for t in I)
def lime(at, seed, H=8.8, R=2.75):
    r = rr(seed); M = G_[half(at[1])]; W = F[half(at[1])]; o = np.array([at[0], 0, at[1]]); yaw = r.uniform(0, 6.28); L0 = 2.55
    def limb(p, d, L_, rad, lev, n=4):
        P = [p]; d = np.array(d, float)
        for i in range(n): d = d + r.normal(0, .10, 3) + np.array([0, .06, 0]); d /= np.linalg.norm(d); P.append(P[-1] + d * L_ / n)
        seg = (10, 7, 5, 4)[lev] if not LO else (6, 4, 3, 3)[lev]; pp = np.array(P); T = 'wood'
        rs = np.linspace(rad, rad * (.45 if lev else .62), n + 1); [W.cyl(pp[i], pp[i + 1], rs[i], seg, 'bark', '#6d6152' if lev < 2 else '#74664f', r2=rs[i + 1]) for i in range(n)]
        return P, d
    trunk = [(.26, 0), (.205, .10), (.17, .35), (.155, 1.2), (.145, 2.0), (.15, L0)]; W.lathe(trunk, 14 if not LO else 8, 'bark', '#6d6152', o, capb=False, capt=False); ends = []
    n1 = 6; tops = []
    for i in range(n1): a = yaw + i * 6.283 / n1 + r.uniform(-.2, .2); up = r.uniform(.9, 1.5) if i else 3.; P, d = limb(o + (0, L0 - .12 - .06 * (i % 3), 0), (math.cos(a), up, math.sin(a)), r.uniform(1.9, 2.5), .075, 1, 4 if not LO else 2); tops.append((P, d))
    P, d = limb(o + (0, L0 - .1, 0), (0, 1, 0), 3.6, .12, 1, 4 if not LO else 2); tops.append((P, d))
    if not LO:
        for P, d in tops:
            for q in (2, 3, 4): e = r.normal(0, .8, 3) + d; limb(P[q], (e[0], abs(e[1]) * .7 + .2, e[2]), r.uniform(.7, 1.2), .03, 2, 2)
    c = o + (0, 5.75, 0); K = 26 if not LO else 13; puffs = []
    for i in range(K): y = 1 - 2 * (i + .5) / K; a = i * 2.39996 + yaw; q = math.sqrt(1 - y * y); w = 1. - .22 * max(0, y); puffs.append(c + np.array([math.cos(a) * q * R * .70 * w, y * 2.35, math.sin(a) * q * R * .70 * w]) * r.uniform(.86, 1.08))
    for i, p in enumerate(puffs):
        n = (30 if not LO else 9); base = (p - c) / np.linalg.norm(p - c); rad = r.uniform(.72, .98)
        for j in range(n):
            y = 1 - 2 * (j + .5) / n; a = j * 2.39996 + i; q = math.sqrt(1 - y * y); d = np.array([math.cos(a) * q, y, math.sin(a) * q]); d = d + base * .55; d /= np.linalg.norm(d); x = p + d * rad * r.uniform(.75, 1.05); out_ = (x - c) / np.array([R, 3.1, R]); dep = min(1., np.linalg.norm(out_)); ao = float(np.clip(.30 + .75 * dep ** 2 * (.75 + .25 * (x[1] - 2.8) / 6), .25, 1)); nn = d + r.normal(0, .45, 3); s = r.uniform(.62, .86) * (1 if not LO else 1.62); t = r.random(); tint = '#ffffff' if t < .62 else '#fff0b4' if t < .86 else '#e6ffd0' if t < .96 else '#ffd070'; nr = out_ / (np.linalg.norm(out_) + 1e-6) * .7 + d * .5 + np.array([0, .25, 0]); card(M, x, nn, s, f'lime{int(r.integers(4))}', r.uniform(-.7, .7), tint, ao, nr / np.linalg.norm(nr))
    # its bed: iron grid's rim, ferns, salvias
    x, z = at; m = 9 if not LO else 5
    for i in range(m): a = i * 6.283 / m + yaw; q = r.uniform(.55, 1.05); clump(M, (x + q * math.cos(a), 0, z + q * math.sin(a)), r.uniform(.42, .62), ('fern', 'fern2', 'fl_salvia', 'fern', 'fl_aster')[i % 5], 3, i, .05, .5)
for i, (x, z) in enumerate([(b['x'], b['z']) for b in bxk('lime14')]): lime((x, z), 40 + i, 8.8, 2.75)
# grass blades along both kerbs of the middle strip and in patches; a granite kerb round it
for z0, z1 in ((-46., CR - 5.6), (CR + 5.6, 26.)):
    k = half((z0 + z1) / 2); M, W = G_[k], F[k]; r = rr(int(z0 + 99)); n = int((z1 - z0) * (11 if not LO else 2.4))
    for i in range(n): s = r.choice([-1, 1]); x = s * (r.uniform(1.7, 2.38) if r.random() < .75 else r.uniform(.2, 1.7)); lf(M, (x, -.01, r.uniform(z0 + .3, z1 - .3)), r.uniform(.30, .50), f'grass{i % 2}', r.uniform(0, 3.14), r.uniform(-.25, .25), 1., ('#ffffff', '#e9ffb8', '#ffeeb0')[i % 3])
    for s in (-1, 1): W.b2((s * 2.5 - .08, -.05, z0), (s * 2.5 + .08, .055, z1), 'stone', '#a9a296', .015)
    for z in (z0, z1): W.b2((-2.58, -.05, z - .08), (2.58, .055, z + .08), 'stone', '#a9a296', .015)
    nl = int((z1 - z0) * (7 if not LO else 1.6))  # leaves that have come down already, most of them under the trees and along the kerb
    for i in range(nl): u = r.random(); x = r.normal(0, 2.6) if u < .6 else r.choice([-1, 1]) * (2.75 + abs(r.normal(0, .3))) if u < .8 else r.uniform(-17.6, 17.6); lz = r.uniform(z0, z1); s = r.uniform(.10, .17) if not LO else r.uniform(.16, .24); M.quad((x, .012 + .004 * (i % 5) + (.05 if abs(x) < 2.4 else 0), lz), s, s, 'leaf', PL[f'fall{i % 2}'], (-P2 + r.normal(0, .12), r.uniform(0, 6.28), 0), ('#ffffff', '#ffe08a', '#f0b060')[i % 3], 0, 1.)
# ================ street lamps: fluted iron, a glass lantern with four panes, two baskets of flowers
def lamp(b):
    x, z = b['x'], b['z']; k = half(z); M = F[k]; I = '#26352f'; o = (x, 0, z); sg_ = 14 if not LO else 7
    M.lathe([(.17, 0), (.17, .08), (.13, .12), (.125, .42), (.145, .46), (.145, .50), (.10, .56), (.070, .66), (.062, 1.1), (.075, 1.13), (.075, 1.17), (.055, 1.2), (.045, 3.9), (.062, 3.93), (.062, 3.99), (.040, 4.05), (.034, 4.55), (.06, 4.60), (.10, 4.70), (.11, 4.72)], sg_, 'gloss', I, o)
    LO or [M.strut((x + .122 * math.cos(a), .14, z + .122 * math.sin(a)), (x + .120 * math.cos(a), .42, z + .120 * math.sin(a)), .022, .012, 'gloss', I) for a in np.arange(8) * .7854]
    for q in range(4): a = q * P2 + .785; c, s = math.cos(a), math.sin(a); M.strut((x + .10 * c, 4.72, z + .10 * s), (x + .20 * c, 5.18, z + .20 * s), .016, .016, 'gloss', I); LO or M.strut((x + .20 * c, 5.18, z + .20 * s), (x + .05 * c, 5.34, z + .05 * s), .014, .014, 'gloss', I)
    q = Mesh('t'); q.lathe([(.29, 0), (.275, .03), (.16, .13), (.09, .17), (.05, .20), (.05, .25), (.02, .28), (.012, .36), (.001, .37)], 4 if LO else 16, 'gloss', I, (x, 5.18, z)); M.merge(q)
    M.lathe([(.115, 4.73), (.205, 5.17)], 4, 'glass', '#f4ead2', o, capb=False, capt=False, ang=10); glow(M, 'street', lambda q: q.lathe([(.03, 4.78), (.075, 4.86), (.095, 4.96), (.075, 5.06), (.03, 5.12)], 10 if not LO else 6, 'coat', '#ffffff', o), '#ffd596')
    for s in (-1, 1):  # baskets
        M.tube([(x, 3.62, z), (x + s * .18, 3.72, z), (x + s * .42, 3.70, z), (x + s * .50, 3.60, z)], .012, 6 if not LO else 4, 'gloss', I); LO or [M.tube([(x + s * .50, 3.6, z), (x + s * .50 + .17 * math.cos(a), 3.16, z + .17 * math.sin(a))], .004, 3, 'metal', '#8a8f8c') for a in (0, 2.1, 4.2)]
        M.lathe([(.02, 2.92), (.12, 2.96), (.18, 3.06), (.20, 3.17), (.185, 3.17), (.02, 3.12)], 12 if not LO else 7, 'fabric', '#5c4a34', (x + s * .50, 0, z)); C = (x + s * .50, 3.10, z); clump(G_[k], C, .46, FL_[(int(abs(z)) + s) % 5], 4, 3, .08, .45); clump(G_[k], C, .46, 'fl_salvia' if s > 0 else 'fl_cosmos', 3, 5, .11, .75)
        for a in np.arange(5 if not LO else 3) * 1.257: lf(G_[k], (C[0] + .16 * math.cos(a), 3.12, C[2] + .16 * math.sin(a)), .46, 'ivy', P2 - a, math.pi * .93, .8)
LM = [(b['x'], b['z']) for b in bxk('lamp14')]; [lamp(b) for b in bxk('lamp14')]
# strings of bulbs from every lamp to the front across its path, and along to the next
def festoon(a, b, sag, n):
    k = half((a[2] + b[2]) / 2); M = F[k]; a, b = np.array(a, float), np.array(b, float); t = np.linspace(0, 1, n + 1); P = a + (b - a) * t[:, None]; P[:, 1] -= 4 * sag * t * (1 - t); M.tube([tuple(p) for p in (P if not LO else P[::3])], .007, 4 if not LO else 3, 'rubber', '#1b1d1e')
    for p in P[1:-1]: LO or M.cyl(p - (0, .055, 0), p, .012, 6, 'rubber', '#1b1d1e'); glow(M, 'shop', lambda q: q.lathe([(.008, -.055), (.024, -.080), (.030, -.105), (.018, -.135), (.001, -.143)] if not LO else [(.006, -.055), (.032, -.105), (.001, -.143)], 7 if not LO else 4, 'coat', '#ffffff', tuple(p)), '#ffcf8a')
for x, z in LM: s = 1 if x > 0 else -1; e = 15.3 if -40 < z < -20 or 9 < z < 20 else 18.05; [festoon((x + s * .06, 4.6, z), (s * e, 5.0, z + d), .55, 16) for d in (-2.6, 2.6)]
# ================ benches: slats on cast ends
def bench(b):
    M = Mesh('b'); L = 1.0
    for s in (-1, 0, 1): x = s * .82; M.tube([(x, .0, .24), (x, .12, .20), (x, .30, .19), (x, .41, .21), (x, .41, -.10), (x, .60, -.19), (x, .84, -.26)], .020, 6 if not LO else 4, 'gloss', '#26352f'); M.tube([(x, 0, -.28), (x, .14, -.20), (x, .40, -.12)], .020, 6 if not LO else 4, 'gloss', '#26352f'); s and M.tube([(x, .41, .21), (x, .56, .23), (x, .62, .17), (x, .62, -.17)], .016, 6 if not LO else 4, 'gloss', '#26352f')
    for i in range(5 if not LO else 3): z = .20 - i * (.30 / (4 if not LO else 2)); w = .031 if not LO else .062; M.b2((-L, .425, z - w), (L, .455, z + w), 'wood', '#a5713f', .006)
    for i in range(4 if not LO else 2): t = i / (3 if not LO else 1); y, z = .56 + .24 * t, -.155 - .085 * t; M.box((0, y, z), (2 * L, .055 if not LO else .13, .024), 'wood', '#a5713f', .006 if not LO else 0, (-.33, 0, 0))
    F[half(b['z'])].merge(M, (b['x'], 0, b['z']), P2 if b['x'] < 0 else -P2)
[bench(b) for b in bxk('bench14')]
# ================ planters: terracotta-coloured steel, late-summer flowers spilling over
for j, b in enumerate(bxk('planter14')):
    x, z = b['x'], b['z']; k = half(z); M = F[k]; r = rr(j + 9); M.b2((x - .70, .06, z - 1.6), (x + .70, .62, z + 1.6), 'paint', '#7c4a32', .012); M.b2((x - .66, 0, z - 1.56), (x + .66, .07, z + 1.56), 'dark', '#26221f', 0); rectf2 = [((x - .74, .58, z - 1.64), (x - .60, .70, z + 1.64)), ((x + .60, .58, z - 1.64), (x + .74, .70, z + 1.64)), ((x - .60, .58, z - 1.64), (x + .60, .70, z - 1.50)), ((x - .60, .58, z + 1.50), (x + .60, .70, z + 1.64))]; [M.b2(p, q, 'wood', '#a5713f', .008) for p, q in rectf2]; LO or [M.b2((x + s * .70 - .012, .10, z + q - .02), (x + s * .70 + .012, .58, z + q + .02), 'paint', '#6c3f2a', 0) for s in (-1, 1) for q in (-1.07, -.53, 0, .53, 1.07)]; M.b2((x - .62, .60, z - 1.52), (x + .62, .63, z + 1.52), 'fabric', '#2e2219', 0)
    n = 34 if not LO else 13
    for i in range(n): px, pz = x + r.uniform(-.52, .52), z + r.uniform(-1.42, 1.42); e = max(abs(px - x) / .52, abs(pz - z) / 1.42); f = FL_[(i // 3 + j) % 5]; clump(G_[k], (px, .60, pz), r.uniform(.5, .66) + .30 * (1 - e), f if i % 6 else 'fern', 3, i, .05, .28 + .3 * e)
    for i in range(14 if not LO else 6): s = 1 if i % 2 else -1; lf(G_[k], (x + s * .72, .70, z - 1.4 + 2.8 * i / 14), .42, 'ivy', s * P2, math.pi * .97, .9)
    if j < 2: lime_ = None
# ================ the streetcar stop: a timber roof on four slim posts, glass behind the seat, the line's sign
for b in bxk('stop14'):
    M = F[half(b['z'])]; x, z = b['x'], b['z']; I = '#2f5a48'
    for q in (-1.45, 1.45): M.tube([(x + q, 0, z - .42), (x + q, 2.18, z - .42), (x + q, 2.34, z - .36), (x + q, 2.42, z + .5)], .035, 8 if not LO else 5, 'gloss', I); M.lathe([(.08, 0), (.08, .02), (.04, .05)], 12, 'gloss', I, (x + q, 0, z - .42))
    M.b2((x - 1.72, 2.42, z - .60), (x + 1.72, 2.50, z + .72), 'metal', '#b9a27c', .02); n = 9 if not LO else 4; [M.b2((x - 1.68 + 3.36 * i / n + .006, 2.385, z - .56), (x - 1.68 + 3.36 * (i + 1) / n - .006, 2.42, z + .68), 'wood', ('#b98a58', '#ab7c4c', '#c49562')[i % 3], 0) for i in range(n)]; M.b2((x - 1.72, 2.34, z + .69), (x + 1.72, 2.52, z + .73), 'gloss', I, .006)
    for q in (-.72, .72): M.b2((x + q - .69, .28, z - .435), (x + q + .69, 2.10, z - .425), 'glass', '#ffffff', 0); rectf_ = [M.b2((x + q - .70, y, z - .445), (x + q + .70, y + .03, z - .415), 'gloss', I, 0) for y in (.25, 2.10)]
    M.b2((x - 1.2, .42, z - .36), (x + .5, .46, z + .02), 'wood', '#a5713f', .008); [M.b2((x + q - .02, 0, z - .30), (x + q + .02, .42, z - .04), 'gloss', I, 0) for q in (-1.05, .35)]
    glow(M, 'street', lambda q: q.b2((x - 1.2, 2.366, z - .06), (x + 1.2, 2.384, z + .0), 'coat', '#ffffff', 0), '#ffe2b4'); pc(M, (x + .95, 1.36, z - .40), .52, 'stop'); pc(M, (x - .95, 1.42, z - .40), .50, 'post1')
    M.cyl((x + 1.95, 0, z + .30), (x + 1.95, 2.95, z + .30), .028, 8, 'gloss', I); M.cyl((x + 1.95, 2.72, z + .30), (x + 1.95, 2.72, z + .36), .235, 26 if not LO else 14, 'gloss', I); pc(M, (x + 1.95, 2.72, z + .37), .44, 'nine'); pc(M, (x + 1.95, 2.72, z + .29), .44, 'nine', (0, math.pi, 0))
# ================ the car, built with its nose to -z
b = bxk('car14')[0]; M = F[half(b['z'])]; R_ = glb('city_vehicles', 'car0'); OR = np.array(srgb('#d9641c'))
def bodyt(k, t=1.):  # the maker's paint is divided out
    m = np.median((R_[k][3][:, 0, :3]) ** 2, 0); return OR / np.maximum(m, .02) * t
Q = Mesh('car'); lay_(Q, {m: v for m, v in R_.items() if m not in ('decal', 'blink', 'lamp')}, (0, 0, 0), 0., (.92, .96, .98), dict(cpaint='gloss', cglass='glass', dglass='gloss', chrome='metal', rubber='rubber', paint='paint' if not LO else 'gloss'), {'cpaint' if not LO else 'paint': bodyt('cpaint' if not LO else 'paint')})
lay_(Q, {m: v for m, v in R_.items() if m in ('blink', 'lamp')}, (0, 0, 0), 0., (.92, .96, .98), dict(lamp='gloss', blink='gloss')); pc(Q, (0, .52, 2.262), .36, 'plate0'); pc(Q, (0, .44, -2.262), .36, 'plate0', (0, math.pi, 0)); M.merge(Q, (b['x'], 0, b['z']), b['yaw'])
# ================ café tables, stools of the bakery, boards, bicycles, buckets
def table(x, z, yaw=0, n=2, cloth=None, seed=0):
    M = F[half(z)]; Q = Mesh('t'); I = '#2b3032'; Q.lathe([(.20, 0), (.20, .012), (.03, .035), (.022, .06), (.022, .70), (.06, .715)], 16 if not LO else 8, 'gloss', I); Q.lathe([(.33, .715), (.34, .72), (.34, .74), (.33, .745)], 24 if not LO else 12, 'stone' if not cloth else 'fabric', cloth or '#e9e3d6')
    for i in range(n):
        a = i * 6.283 / n + .3; c = Mesh('c'); sc = ('#2f5a48', '#8e3a2c', '#c49a4a')[(seed + i) % 3]; [c.tube([(p * .17, .45, q * .16), (p * .21, 0, q * .21)], .010, 6 if not LO else 3, 'gloss', sc) for p in (-1, 1) for q in (-1, 1)]; c.lathe([(.18, .44), (.19, .45), (.185, .462)], 16 if not LO else 8, 'wood', '#b98a58'); c.tube([(-.17, .45, -.15), (-.18, .72, -.20), (-.10, .84, -.23), (.10, .84, -.23), (.18, .72, -.20), (.17, .45, -.15)], .011, 6 if not LO else 3, 'gloss', sc); LO or c.tube([(-.09, .46, -.17), (-.07, .70, -.22), (.07, .70, -.22), (.09, .46, -.17)], .008, 5, 'gloss', sc); Q.merge(c, (.56 * math.sin(a), 0, .56 * math.cos(a)), a + math.pi + .15 * ((seed * 7 + i) % 3 - 1))
        cx, cz = .19 * math.sin(a), .19 * math.cos(a); Q.lathe([(.06, .748), (.066, .753), (.036, .757), (.034, .762), (.040, .80), (.042, .815), (.037, .815), (.034, .78)], 14 if not LO else 7, 'gloss', WHI, (cx, 0, cz)); LO or Q.cyl((cx, .803, cz), (cx, .805, cz), .036, 12, 'gloss', '#4a2c18')
    Q.lathe([(.028, .745), (.036, .78), (.028, .84), (.022, .86), (.026, .87)], 12 if not LO else 6, 'gloss', '#7fa39a'); M.merge(Q, (x, 0, z), yaw); clump(G_[half(z)], (x, .84, z), .26, FL_[seed % 5], 3, seed, .01, .2)
for i, (x, z) in enumerate(((-14.2, -33.4), (-14.3, -29.0), (-14.1, -26.6), (-16.7, -7.2), (-16.6, -4.6), (-16.8, -2.2))): table(x, z, i * .7, 2 + i % 2, ('#efe6d2' if i > 2 else None), i)
def board(x, z, yaw, card, tint='#3a2a1e'):
    Q = Mesh('a')
    for s in (-1, 1): t = -s * .16; q = Mesh('l'); q.b2((-.31, 0, -.012), (.31, 1.02, .012), 'wood', tint, .006); q.b2((-.27, .16, .010), (.27, .98, .015), 'paint', '#1d2422', 0); pc(q, (0, .57, .018), .50, card, h=.76); turn(Q, q, (0, 0, s * .17), (t, 0 if s > 0 else math.pi, 0)) if False else turn(Q, q, (0, 0, s * .19), (-.17, 0 if s > 0 else math.pi, 0))
    F[half(z)].merge(Q, (x, 0, z), yaw)
board(14.5, -33.7, -P2 - .3, 'bakes'); board(-14.4, -31.2, P2 + .25, 'menu'); board(-17.2, -.6, P2, 'menu'); board(17.3, 9.7, -P2 + .2, 'post2'); board(-17.2, 27.2, P2 - .2, 'post3')
r = rr(5)  # mira flowers puts half the shop on the pavement
for i in range(13 if not LO else 7):
    z = 10.8 + i * (7.4 / (12 if not LO else 6)); x = 17.62 - .26 * (i % 2); z += r.uniform(-.1, .1)
    if 14.0 < z < 15.6: continue
    M = F['s']; h = (.0, .30)[(i + 1) % 2]; h and M.b2((x - .19, 0, z - .22), (x + .19, h, z + .22), 'wood', ('#a8734a', '#8a6a4a')[i % 2], .008); M.lathe([(.11, h), (.15, h + .30), (.158, h + .31), (.145, h + .30)], 14 if not LO else 7, 'metal', ('#c9cdc8', '#a9a48e')[i % 2], (x, 0, z)); clump(G_['s'], (x, h + .16, z), r.uniform(.60, .78), FL_[i % 5], 5, i, .07, .25)
def bike(x, z, yaw, tint):
    Q = Mesh('k'); w = .34; g = lambda p: (p[0], p[1], 0)
    for c in (-.52, .52): Q.tube([(c + w * math.cos(a), w + w * math.sin(a), 0) for a in np.linspace(0, 6.283, 25 if not LO else 11)], .014, 6 if not LO else 3, 'rubber', '#1c1d1e'); LO or [Q.cyl((c, w, 0), (c + (w - .01) * math.cos(a), w + (w - .01) * math.sin(a), 0), .0018, 3, 'metal', '#c9cdce') for a in np.arange(14) * .4488]; Q.cyl((c, w, -.03), (c, w, .03), .02, 8, 'metal', '#c9cdce'); LO or Q.tube([(c + (w + .03) * math.cos(a), w + (w + .03) * math.sin(a), 0) for a in np.linspace(.3, 3.0, 12)], .018, 5, 'gloss', tint)
    J = dict(bb=(-.08, .30), seat=(-.20, .80), head=(.36, .84), rear=(-.52, .34), fork=(.40, .70), front=(.52, .34)); [Q.cyl(g(J[a]), g(J[b_]), .016, 8 if not LO else 4, 'gloss', tint) for a, b_ in (('bb', 'seat'), ('bb', 'fork'), ('seat', 'head'), ('rear', 'bb'), ('rear', 'seat'), ('head', 'fork'), ('fork', 'front'))]
    Q.cyl(g(J['seat']), (-.23, .93, 0), .012, 6, 'metal', '#c9cdce'); Q.box((-.24, .95, 0), (.25, .05, .15), 'wood', '#6a4024', .02); Q.cyl(g(J['head']), (.34, 1.0, 0), .012, 6, 'metal', '#c9cdce'); Q.tube([(.20, 1.0, -.27), (.32, 1.03, -.20), (.36, 1.02, 0), (.32, 1.03, .20), (.20, 1.0, .27)], .011, 6 if not LO else 4, 'metal', '#c9cdce'); Q.lathe([(.10, .74), (.14, .92), (.146, .92), (.13, .90)], 10, 'fabric', '#a8844e', (.56, 0, 0)); Q.lathe([(.05, 0), (.09, .004), (.09, .01), (.05, .012)], 12, 'metal', '#8a8f90', (-.08, .30, .05), (P2, 0, 0)); F[half(z)].merge(Q, (x, 0, z), yaw); clump(G_[half(z)], (x + .56 * math.cos(yaw), .84, z - .56 * math.sin(yaw)), .30, 'fl_cosmos', 3, 2, .03, .2)
bike(-17.55, 12.2, P2 + .06, '#3f7a86'); bike(-14.75, -20.3, P2, '#b8402e'); bike(17.5, -8.0, P2 - .05, '#d9a94a')
for x, z in ((-17.55, 12.2),): F['s'].tube([(x + .2, 0, z - .4), (x + .2, .75, z - .4), (x + .2, .75, z + .4), (x + .2, 0, z + .4)], .025, 8 if not LO else 4, 'metal', '#aeb3b4')
# a letter box and two litter bins, because it is a street
for x, z, t in ((-10.2, -20.4, '#27405a'), (17.3, -26.2, '#27405a')): M = F[half(z)]; M.b2((x - .24, .12, z - .24), (x + .24, 1.02, z + .24), 'gloss', t, .03); q = Mesh('q'); q.extrude([(-.24, 0), (.24, 0)] + [(.24 * math.cos(a), .24 * math.sin(a)) for a in np.linspace(0, math.pi, 12)][1:-1], .48, 'gloss', t); M.merge(q, (x, 1.02, z), 0); [M.b2((x + a - .03, 0, z + c - .03), (x + a + .03, .12, z + c + .03), 'gloss', t, 0) for a in (-.18, .18) for c in (-.18, .18)]; M.b2((x - .16, 1.0, z + .235), (x + .16, 1.03, z + .25), 'metal', '#c9cdce', 0)
for k in 'ns':
    fixw(F[k]); shade(F[k], ground=0.)
    q = F[k].parts.pop('bark', None)
    if q is not None: F[k].parts['wood_'] = q; F[k].ao['wood_'] = F[k].ao.pop('bark')
TO['wood_'] = 'bark'; NAMES.add('bark'); lvs = {}
# the crowns: their triangles must not be turned round, both sides are drawn
out('street', [F['n'], F['s'], G_['n'], G_['s']])
