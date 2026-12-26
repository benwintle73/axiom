# The city seen from Regent Street and from Carrow Hill, both ways, with nothing burning in it. Walls carry their size in metres in their uv: the windows are drawn by the material (wn_ofar). Run as said in wn_okit.py
from wn_okit import *
N, r = Mesh('f_city'), np.random.default_rng(2067); SN = '#d5dfec'; WL = ('#6e645c', '#7c5f52', '#5c646a', '#857a6c', '#664e46', '#70787c', '#8c8474'); DWN = (30., 150.)
def q4(P, t, uv): N.add([tuple(p) for p in P], [[0, 1, 2], [0, 2, 3]], 'ofar', t, uv=[[uv[0], uv[1], uv[2]], [uv[0], uv[2], uv[3]]], ao=1.)
Z4 = [(0, 0)] * 4
def block(x0, x1, z0, z1, y, h, t, top=True, win=True):
    o = r.integers(0, 60) * 2.3; f = 1 if win else 0
    for a, b, c, d in ((x0, z1, x1, z1), (x1, z0, x0, z0), (x1, z1, x1, z0), (x0, z0, x0, z1)):
        if (c - a) == 0 and ((a > 45 and a == x1 and a > 120) or (a < 45 and a == x0 and a < -30)): continue
        L_ = abs(c - a) + abs(d - b); q4([(a, y, b), (c, y, d), (c, h, d), (a, h, b)], t, [(o * f, 0), ((o + L_) * f, 0), ((o + L_) * f, (h - y) * f), (o * f, (h - y) * f)])
    top and q4([(x0 - .3, h + .35, z1 + .3), (x1 + .3, h + .35, z1 + .3), (x1 + .3, h + .35, z0 - .3), (x0 - .3, h + .35, z0 - .3)], SN, Z4)
    if top and not LO: [q4([(a, h - .4, b), (c, h - .4, d), (c, h + .35, d), (a, h + .35, b)], '#b9b2a6' if (x0 + z0) % 2 < 1 else SN, Z4) for a, b, c, d in ((x0 - .3, z1 + .3, x1 + .3, z1 + .3), (x1 + .3, z0 - .3, x0 - .3, z0 - .3), (x1 + .3, z1 + .3, x1 + .3, z0 - .3), (x0 - .3, z0 - .3, x0 - .3, z1 + .3))]
def base(x, z): k = float(SM(190, 330, -z)); return 12 + 20 * k * math.exp(-((x - 45) / 120) ** 2) - 5 * float(SM(40, 160, abs(x - 45)))
def roof(x0, x1, z0, z1, h):  # what stands on it
    c, d = x0 + (x1 - x0) * r.uniform(.25, .75), z0 + (z1 - z0) * r.uniform(.25, .75); k = r.random()
    if k < .28 and not LO: [N.b2((c + a * 1.1 - .12, h, d + b * 1.1 - .12), (c + a * 1.1 + .12, h + 2.6, d + b * 1.1 + .12), 'ofar', '#33302e', 0) for a in (-1, 1) for b in (-1, 1)]; N.lathe([(1.5, 0), (1.55, 2.6), (1.7, 2.62)], 9, 'ofar', '#54443a', (c, h + 2.6, d), ao=1., capb=False); N.lathe([(1.75, 2.62), (.15, 3.7)], 9, 'ofar', SN, (c, h + 2.6, d), ao=1., capb=False)
    elif k < .75: block(c - 1.8, c + 1.8, d - 1.5, d + 1.5, h, h + 2.4, '#6e645c', win=False)
    elif not LO: N.b2((c - .12, h, d - .12), (c + .12, h + 7, d + .12), 'ofar', '#33302e', 0)
X_ = [b for b in LAY['boxes'] if 0]
def free(x0, x1, z0, z1):  # not where the player's own street, houses, yard, hospital stand
    for a, b, c, d in ((-2, 90, -192, -72), (4, 86, -345, -185), (0, 100, -470, -335)):
        if x0 < b and x1 > a and z0 < d and z1 > c: return False
    return True
ST = 30.; n = 0
for j in range(-15, 9):
    for i in range(-9, 13):
        xc, zc = 45 + (i - 1.5) * ST, 20 + j * ST; dist = min(math.hypot(xc - 45, zc + 150), math.hypot(xc - 45, zc + 300), math.hypot(xc - 45, zc + 230))
        if dist > 215: continue
        t = math.hypot(xc - DWN[0], zc - DWN[1]); m = 2 if r.random() < .6 and not LO else 1
        for q in range(m):
            for e in range(m if dist < 130 and not LO else 1):
                me = m if dist < 130 and not LO else 1; w, d = (ST - 8) / m, (ST - 8) / me; x0, z0 = xc - (ST - 8) / 2 + q * w, zc - (ST - 8) / 2 + e * d; x1, z1 = x0 + w - r.uniform(0, .5), z0 + d - r.uniform(0, 1.)
                if not free(x0 - 1, x1 + 1, z0 - 1, z1 + 1) or r.random() < .06: continue
                hill_ = zc < -200; y = base((x0 + x1) / 2, (z0 + z1) / 2) - 1.5; h = r.uniform(6, 11) if hill_ else r.uniform(11, 24) + 46 * math.exp(-(t / 110) ** 2) * (r.random() < .7) * r.uniform(.4, 1.) + (22 * (r.random() < .14) if zc < -20 else 0); tt = WL[int(r.integers(7))]; n += 1
                if hill_ and h < 9.5:
                    a = r.uniform(1.5, 4); X0_, X1_, k = x0 + a, x1 - a, r.uniform(2.2, 3.8); block(X0_, X1_, z0, z1, y, y + h, tt, False); c = (X0_ + X1_) / 2
                    for s in (1, -1): P = [(c, y + h + k, z1 + .4), (c + s * ((X1_ - X0_) / 2 + .5), y + h - .2, z1 + .4), (c + s * ((X1_ - X0_) / 2 + .5), y + h - .2, z0 - .4), (c, y + h + k, z0 - .4)]; q4(P if s < 0 else P[::-1], SN, Z4) if 0 else (q4(P[::-1], SN, Z4) if s < 0 else q4(P, SN, Z4))
                    for zz, s in ((z1, 1), (z0, -1)): T_ = [(X0_, y + h, zz), (X1_, y + h, zz), (c, y + h + k, zz)]; N.add(T_, [[0, 1, 2][::s]], 'ofar', tt, uv=[[(0, 0)] * 3], ao=1.)
                    LO or block(c + 1, c + 1.9, (z0 + z1) / 2, (z0 + z1) / 2 + .9, y + h, y + h + k + 1.2, '#6a4a40', win=False)
                else:
                    block(x0, x1, z0, z1, y, y + h, tt); (not LO or h > 30) and roof(x0, x1, z0, z1, y + h)
                    if h > 34: a = (x1 - x0) * .18; block(x0 + a, x1 - a, z0 + a, z1 - a, y + h, y + h * 1.22, tt); roof(x0 + a, x1 - a, z0 + a, z1 - a, y + h * 1.22)
print('blocks', n)
g = 40 if not LO else 16  # snow under it all, open where the real ground lies
def cell(x0, x1, z0, z1, nx, nz): grid(N, [[(x, base(x, z) - 1.2 + .6 * float(fb(x * .05, z * .05)), z) for x in np.linspace(x0, x1, nx)] for z in np.linspace(z0, z1, nz)], 'ofar', SN, (0, 1, 0), UV=[[(0, 0)] * nx] * nz, ao=1.)
cell(-190, 14.5, -470, 230, g // 3, g); cell(85.5, 280, -470, 230, g // 3, g); cell(14.5, 85.5, -80, 230, 4, g // 2)
N.ao = {m: np.ones((len(q), 3)) for m, q in N.parts.items()}; out('far', [N], cell=0)
