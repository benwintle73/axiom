# Far things: burning towers, the raised road, an aircraft. Seen from 40 m and more, only from the street side (+z and the two flanks). run: [LO=1] /opt/bl/v/bin/python tools/blender/city_back.py
from city_lib import *
L = []; HP = np.pi / 2; ST, ST2, BR, DK = '#f4f0e6', '#dcd6ca', '#6b5238', '#2b2d30'; FH = 3.6
def new(n): m = Mesh(n); L.append(m); return m
def r(a, b): return a + (b - a) * rng.random()
def slab(m, c, w, h, t, rot, mat='concrete', tint='#d8d2c8'): n = 6; P = [(-w / 2, -h / 2), (w / 2, -h / 2)] + [(w / 2 - w * i / n, h / 2 * r(.3, 1)) for i in range(n + 1)]; m.extrude(P, t, mat, tint, c, rot)
def face(m, x, z, yaw, w, y0, floors, heat, band=5, fin=6., torn=()):  # one wall, bands of windows between stone
    c, s = np.cos(yaw), np.sin(yaw); P = lambda lx, y, lz=0: (x + lx * c + lz * s, y, z - lx * s + lz * c)
    for k in range(0, floors, band):
        n = min(band, floors - k); y = y0 + (k + n / 2) * FH; parts = 1 if w < 14 else 2
        for i in range(parts): ww = w / parts; f = heat(k + n / 2, (i + .5) / parts); m.win(P(-w / 2 + ww * (i + .5), y), ww, n * FH, (max(1, round(ww / 4.4)), n), (0, yaw, 0), fire=min(1, f), lit=1, broken=.4 + f * .6)
        m.box(P(0, y0 + k * FH, .1), (w + .4, .9, .7), 'stone', ST, 0, (0, yaw, 0)); 
        if not LO: [m.box(P(0, y0 + (k + j) * FH, .06), (w, .35, .3), 'stone', ST2, 0, (0, yaw, 0)) for j in range(1, n)]
    nf = max(1, int(w / fin)); [m.box(P(-w / 2 + w * i / nf, y0 + floors * FH / 2, .2), (.8, floors * FH, .9), 'stone', ST, 0, (0, yaw, 0)) for i in range(nf + 1)]
def tower(n, w, d, floors, heat, crown='flat', band=5, fin=6.):
    m = new(n); H = floors * FH; face(m, 0, d / 2, 0, w, 0, floors, heat, band, fin); face(m, w / 2, 0, HP, d, 0, floors, heat, band, fin); face(m, -w / 2, 0, -HP, d, 0, floors, heat, band, fin)
    m.box((0, H + .5, 0), (w + 1, 1.6, d + 1), 'stone', ST, 0)
    if crown == 'step': m.box((0, H + 5, 0), (w * .6, 8, d * .6), 'stone', ST2, 0); m.cyl((0, H + 9, 0), (0, H + 26, 0), .35, 6, 'metal', DK); m.sw((0, H + 26, 0), (.9, .9, .9), 'red', 'blink')
    if crown == 'torn':
        for i in range(9 if not LO else 5): slab(m, (r(-.45, .45) * w, H + r(0, 3), d / 2 * r(.2, .95)), r(3, 7), r(5, 12), .6, (r(-.3, .3), r(-.8, .8), r(-.5, .5)))
        for i in range(8 if not LO else 4): x = r(-.45, .45) * w; m.strut((x, H, d * .3), (x + r(-2, 2), H + r(4, 11), d * .3 + r(-2, 2)), .3, .3, 'char')
    if crown == 'fins': [m.box((-w / 2 + w * i / 6, H + 6, d / 2 - .3), (.7, 12, 2.6), 'stone', ST, 0) for i in range(7)]; m.box((0, H + 4, 0), (w * .8, 7, d * .7), 'dglass', '#ffffff', 0)
    return m
tower('tw_a', 22, 16, 30, lambda f, u: 1. if 14 < f < 24 and u > .4 else .5 if f > 20 else .05, 'torn')
tower('tw_b', 18, 18, 40, lambda f, u: .9 if 24 < f < 31 else .04, 'step', 5, 4.5)
tower('tw_c', 28, 14, 22, lambda f, u: .8 if f > 14 else .12, 'fins', 5, 7.)
tower('tw_d', 26, 14, 9, lambda f, u: .35, 'flat', 3, 6.5)  # the ordinary house of a side street
# round tower, broken off half way: the piece in the avenue came from here
m = new('tw_stump'); N = 12 if not LO else 8; R = 9.; FL = 20
for i in range(N):
    a = i * 2 * np.pi / N; w = 2 * R * np.tan(np.pi / N); top = FL - int(r(0, 5)); x, z = R * np.sin(a), R * np.cos(a)
    if z < -5: continue
    for k in range(0, top, 5): n = min(5, top - k); f = 1. if k >= 10 else .25; m.win((x, (k + n / 2) * FH, z), w, n * FH, (1, n), (0, a, 0), fire=f, broken=.5 + f / 2)
    for k in range(0, top + 1, 1 if not LO else 5): m.box((x * 1.01, k * FH, z * 1.01), (w * 1.03, .95, .5), 'stone', ST, 0, (0, a, 0))
    slab(m, (x * .95, top * FH + 1.6, z * .95), w, 5, .5, (r(-.25, .1), a, r(-.2, .2)), 'stone', ST)
for i in range(10 if not LO else 5): a = r(-1.3, 1.3); m.strut((R * .7 * np.sin(a), FL * FH - 14, R * .7 * np.cos(a)), (R * .8 * np.sin(a) + r(-3, 3), FL * FH + r(-3, 6), R * .8 * np.cos(a)), .35, .35, 'char')
m.cyl((0, 0, 0), (0, FL * FH + 4, 0), 3, 8, 'concrete', '#b4aea4')
# raised road, 30 m long along x, deck top at y 0
m = new('via'); m.b2((-15, -1.8, -4.6), (15, 0, 4.6), 'concrete', '#d8d2c8', 0); m.b2((-15, -.9, 4.4), (15, .75, 4.9), 'stone', ST, 0); m.b2((-15, -.9, -4.9), (15, .75, -4.4), 'stone', ST, 0); m.b2((-15, -1.95, 4.35), (15, -1.8, 4.5), 'metal', DK, 0)
m.extrude([(-1.2, -34), (1.2, -34), (1.5, -6), (4.4, -1.8), (-4.4, -1.8), (-1.5, -6)], 2.2, 'concrete', '#c4beb4', (0, 0, 0), (0, HP, 0)); [m.sw((x, .95, 4.6), (.25, .35, .25), 'red') for x in (-12, -4, 4, 12)]
# aircraft: a wide carrier with four lift rings, nose to +z, 14 m
m = new('flyer'); m.loft([((0, 0, -6.5), .6, .5, .2), ((0, .1, -4), 2.6, 1.6, .5), ((0, .2, 0), 3.6, 2.2, .7), ((0, 0, 4), 2.8, 1.6, .5), ((0, -.3, 6.6), 1., .5, .2)], 'metal', '#5a5e62') if hasattr(m, 'loft') else m.b2((-1.7, -1, -6), (1.7, 1.1, 6), 'metal', '#5a5e62', .6)
for sx in (-1, 1):
    for z in (-3.8, 3.4): m.lathe([(1.5, -.4), (2.1, -.5), (2.2, .1), (2.0, .5), (1.6, .35), (1.5, -.4)], 14 if not LO else 8, 'metal', '#6a6e72', (sx * 4.2, .4, z)); m.lathe([(1.5, .0), (.01, .02)], 10, 'char', '#ffffff', (sx * 4.2, .3, z), capb=False); m.strut((sx * 1.2, .3, z), (sx * 2.6, .4, z), 1.2, .4, 'metal', DK); m.sw((sx * 6.35, .4, z), (.18, .18, .5), 'red', 'blink')
m.b2((-.9, -1.7, -2.6), (.9, -.8, 2.6), 'char', '#ffffff', .1); m.sw((0, -.35, 6.5), (1.4, .14, .3), 'red'); m.sw((0, -1.0, 5.2), (.7, .3, .7), 'white')
if __name__ == '__main__':
    for m in L: m.bake(16, 6., 0. if m.name.startswith('tw') else None)
    write_glb(f'{MODELS}/city_back.glb.bin', L)
