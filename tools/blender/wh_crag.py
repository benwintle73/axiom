# A rock in the sea at night: basalt that cracked into six-sided columns as it cooled, steps of it going down into the swell, a rail gone to rust. Run as said in wh_kit.py
from wh_kit import *
from sg_lib import fb
M, C, FO_ = Mesh('crag'), Mesh('crag_iron'), Mesh('crag_foam'); SEA = -6.5; q = rg(3); RR = .40 if hi else .62; sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
NB = lambda x, z: float(fb(x, 0., z)) if 0 else float(sum(np.sin(x * f + p) * np.cos(z * f * .9 + p * 1.7) * a for f, p, a in ((.7, 1.1, .5), (1.6, 2.3, .3), (3.1, .4, .2))))
def top(x, z):
    X, n = x + 200, NB(x, z); ax = abs(X)
    if ax < 6.05 and -4.05 < z < 4.1: return -.004 - .02 * abs(n)
    e = max(ax - 6.05, 0); s = max(z - 4.1, 0); f = max(-4.05 - z, 0); side = .75 * sm(0, 1.3, e) * (1 + .9 * n) - 8.4 * sm(1.6, 7.5, e) ** 1.2; back = 2.9 * sm(0, 4.2, s) * (1 + .35 * n) - 11.5 * sm(5.5, 14, s); front = -.35 * sm(0, .3, f) - 8.4 * sm(.5, 6.5, f) ** .85 * (1 + .18 * n); return side + back + front + .22 * n * min(1, (e + s + f))
def stack(cx, cz, R_, H, seed):  # a skerry by itself
    q = rg(seed); a, b, c = q.uniform(.7, 1.3), q.uniform(0, 3), q.uniform(.5, 1.); return lambda x, z: SEA + H * (1 - (np.hypot((x - cx) * a, (z - cz) / a) / R_) ** 1.7) * (1 + .35 * NB(x + b, z)) - .5
def field(M, h, x0, x1, z0, z1, R_, lo_=SEA - 1.2, seed=0):
    q = rg(seed); dx, dz = R_ * np.sqrt(3), R_ * 1.5; nx, nz = int((x1 - x0) / dx), int((z1 - z0) / dz); H = {}; 
    for j in range(nz):
        for i in range(nx): x, z = x0 + (i + .5 * (j % 2)) * dx, z0 + j * dz; H[i, j] = (x, z, h(x, z))
    A = [np.pi / 6 + k * np.pi / 3 for k in range(6)]; nb = lambda i, j: [(i + (j % 2), j + 1), (i - 1 + (j % 2), j + 1), (i - 1, j), (i - 1 + (j % 2), j - 1), (i + (j % 2), j - 1), (i + 1, j)]; cnt = 0; J = {}
    for (i, j), (x, z, y) in H.items():
        if y < lo_: continue
        flat_ = y > -.1 and abs(x + 200) < 6.05 and abs(z) < 4.1; tx, tz = (q.normal(0, .05, 2) if not flat_ else q.normal(0, .004, 2)); w = R_ * .985; c1 = []; g = q.uniform(.72, 1.15); lich = q.random() < .16 * sm(-2.5, .4, y); t = np.array([.115, .118, .122]) * g if not lich else np.array([.20, .20, .15]) * g; t = t * (.62 + .38 * sm(SEA + .4, SEA + 3, y)); tint = '#%02x%02x%02x' % tuple(int(255 * min(1, (v * 4.4) ** (1 / 2.2))) for v in t)
        pt = lambda a, r_, dy: (x + r_ * np.cos(a), y + dy + tx * r_ * np.cos(a) + tz * r_ * np.sin(a), z + r_ * np.sin(a)); b_ = .035 if hi else .0; V = [pt(a, w - b_ * 1.3, 0) for a in A] + ([pt(a, w, -b_) for a in A] if hi else []); F = [[5, 4, 3, 2, 1, 0]]; F += [[k, (k + 1) % 6, 6 + (k + 1) % 6, 6 + k] for k in range(6)] if hi else []; base = 6 if hi else 0; low = len(V); N_ = nb(i, j); V += [(x + w * np.cos(a), 0, z + w * np.sin(a)) for a in A]; mn = 9
        for k in range(6):
            y2 = H.get(N_[k], (0, 0, -99))[2]; y2 = max(y2, lo_ - .4) - .25
            if y2 < y: mn = min(mn, y2)
        for v in range(6): V[low + v] = (V[low + v][0], min(mn, y - .1), V[low + v][2])
        for k in range(6):
            y2 = H.get(N_[k], (0, 0, -99))[2]
            if y2 > y + .12: continue
            F.append([base + k, base + (k + 1) % 6, low + (k + 1) % 6, low + k])
        M.add(np.array(V), F, 'rock', tint, uv=lambda v, n: np.array([v[0], -v[2]] if abs(n[1]) > .6 else [v[2] if abs(n[0]) > abs(n[2]) else v[0], v[1]]) / 3., ang=24, ao=None); cnt += 1
    return cnt
print('columns', field(M, top, -216, -184, -13.5, 18, RR))
for i, (x, z, r_, h) in enumerate(((-214, -24, 5, 2.6), (-181, -31, 7, 4.4), (-196, -46, 4, 1.6), (-229, -8, 5, 3.4), (-172, 3, 6, 2.6))): field(M, stack(x, z, r_, h, i), x - r_ * 1.4, x + r_ * 1.4, z - r_ * 1.4, z + r_ * 1.4, .62 if hi else 1.1, SEA - .9, i + 5)
# foam where the rock goes under
def ring(h, cx, cz, r0, w, n):
    P = []
    for a in np.arange(n) * 2 * np.pi / n:
        r_ = r0
        while r_ > .5 and h(cx + r_ * np.cos(a), cz + r_ * np.sin(a)) < SEA: r_ -= .15
        P.append(r_)
    P = np.array(P); P = (np.roll(P, 1) + P * 2 + np.roll(P, -1)) / 4; V, U = [], []; s = np.concatenate([[0], np.cumsum(P * 2 * np.pi / n)])
    for i in range(n + 1): a = i * 2 * np.pi / n; V += [(cx + (P[i % n] + d) * np.cos(a), SEA + .04 + .10 * (k == 0), cz + (P[i % n] + d) * np.sin(a)) for k, d in enumerate((-.7, 0., w * .4, w))]; U += [(s[i], k) for k in (0., .22, .55, 1.)]
    F = [[i * 4 + k, i * 4 + k + 1, i * 4 + k + 5, i * 4 + k + 4][::-1] for i in range(n) for k in range(3)]; FO_.add(np.array(V), F, 'foam', '#ffffff', uv=[[U[v] for v in f] for f in F], ao=1.)
ring(top, -200, 1, 19, 4.4, 96 if hi else 40); [ring(stack(x, z, r_, h, i), x, z, r_ * 1.4, 2.6, 40 if hi else 18) for i, (x, z, r_, h) in enumerate(((-214, -24, 5, 2.6), (-181, -31, 7, 4.4), (-196, -46, 4, 1.6), (-229, -8, 5, 3.4), (-172, 3, 6, 2.6)))]
# the rail: pipe and stanchions, one gone, one leaning; a ring in the rock, a length of chain
T = ('#7a4428', '#6a3a22', '#8a5230'); X = [-205.9, -203.9, -201.9, -199.9, -197.9, -195.9, -194.1]
for i, x in enumerate(X):
    ln = (0, 0, 0, .02, 0, .16, 0)[i]; C.lathe([(.07, -.03), (.07, .012), (.034, .02)], 12, 'metal', T[i % 3], (x, 0, -4.02)); C.cyl((x, 0, -4.02), (x + ln, 1.02, -4.02 - ln), .026, 9, 'metal', T[(i + 1) % 3]); C.lathe([(.001, -.04), (.04, 0), (.001, .04)], 10, 'metal', T[2], (x + ln, 1.04, -4.02 - ln)); C.lathe([(.001, -.034), (.034, 0), (.001, .034)], 9, 'metal', T[2], (x + ln * .55, .56, -4.02 - ln * .55)); hi and C.quad((x, .012, -4.0), .5, .6, 'cards', CD['stain1'], (-P2, i, 0), '#b86a38')
C.tube([(-206.2, 1.04, -4.02), (-203.9, 1.04, -4.02), (-201.9, 1.04, -4.02), (-199.9, 1.04, -4.04), (-197.9, 1.03, -4.03), (-195.8, .98, -4.18)], .019, 8, 'metal', T[0]); C.tube([(-206.2, .56, -4.02), (-201.9, .56, -4.02), (-199.8, .56, -4.04), (-199.2, .52, -4.07)], .015, 8, 'metal', T[1]); C.tube([(-197.95, .55, -4.02), (-196.8, .40, -4.10), (-195.85, .53, -4.12)], .015, 8, 'metal', T[1]); C.tube([(-195.8, .98, -4.18), (-195.1, .60, -4.22), (-194.6, .10, -4.1)], .019, 8, 'metal', T[0])
C.lathe([(.09, 0), (.09, .02), (.03, .05), (.03, .09)], 12, 'metal', T[1], (-203.0, 0, 2.9)); C.tube([(-203.0 + .10 * np.cos(a), .10 + .10 * np.sin(a) * .3 + .03, 2.9 + .10 * np.sin(a)) for a in np.linspace(0, 6.283, 15)], .014, 7, 'metal', T[2])
for i in range(34 if hi else 0): a = i * .33; C.tube([(-202.8 + i * .047 + .022 * np.cos(b) * (1 if i % 2 else .5), .022 + (.012 * np.sin(b)), 2.7 - .35 * np.sin(i * .22) + .016 * np.sin(b)) for b in np.linspace(0, 6.283, 7)], .0065, 4, 'metal', T[i % 3])
out13('crag', [M, C, FO_], bake=['crag'], rays=16, dist=1.1, ground=None, floor=.25)
