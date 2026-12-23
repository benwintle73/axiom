# Self-driving cars, buses, a parcel truck and trams. Front looks to +z, wheels on y 0. Sizes are the boxes of layout.js. run: [LO=1] /opt/bl/v/bin/python tools/blender/city_vehicles.py
from city_lib import *
from scipy.interpolate import PchipInterpolator as PC
L = []; DK, TR = '#26282b', '#c9ccca'
def new(n): m = Mesh(n); L.append(m); return m
def r(a, b): return a + (b - a) * rng.random()
def loft(m, Z, sec, mat, ang=38, caps=True, tint='#ffffff', uv=1.6):  # half sections sec(z) -> [(x, y)] from sill to roof centre, mirrored. mat(i, j, zc, yc) -> material name, (name, tint) or None
    R = [np.array(sec(z), float) for z in Z]; n = len(R[0]); by = {}
    def put(q, key): by.setdefault(key, []).append(q)
    P = lambda i, j, s: (s * R[i][j][0], R[i][j][1], Z[i])
    for i in range(len(Z) - 1):
        for j in range(n - 1):
            zc = (Z[i] + Z[i + 1]) / 2; yc = (R[i][j][1] + R[i][j + 1][1] + R[i + 1][j][1] + R[i + 1][j + 1][1]) / 4; k = mat(i, j, zc, yc)
            if k is None: continue
            put([P(i, j, 1), P(i, j + 1, 1), P(i + 1, j + 1, 1), P(i + 1, j, 1)], k); put([P(i, j, -1), P(i + 1, j, -1), P(i + 1, j + 1, -1), P(i, j + 1, -1)], k)
    if caps:
        for i, d in ((0, -1), (len(Z) - 1, 1)):
            for j in range(n - 1):
                k = mat(-1 if d < 0 else -2, j, Z[i], (R[i][j][1] + R[i][j + 1][1]) / 2)
                if k is None: continue
                q = [P(i, j, -1), P(i, j, 1), P(i, j + 1, 1), P(i, j + 1, -1)]; put(q if d > 0 else q[::-1], k)
    for k, Q in by.items():  # weld, so normals run smooth over the whole panel
        name, t = k if isinstance(k, tuple) else (k, tint); V, F, ix = [], [], {}
        for q in Q:
            f = []
            for p in q:
                kk = tuple(np.round(p, 4)); f.append(ix.setdefault(kk, len(V))); len(V) < len(ix) and V.append(p)
            f = [v for a, v in enumerate(f) if v != f[a - 1]]; len(f) > 2 and F.append(f)
        if name == 'cglass':
            for f in F: x = [V[v] for v in f]; c = [(0, 0), (1, 0), (1, 1), (0, 1)]; m.add(x, [list(range(len(f)))], 'cglass', np.array([r(.2, 1.) ** 2, 1, 1]), uv=[c[:len(f)]], ao=1.)
        else: m.add(V, F, name, t, ang=ang)
def wheel(m, x, z, R=.33, w=.22, cover='#d6d8d6'):
    s = np.sign(x); a = [(R - .05, -w / 2), (R - .012, -w / 2 + .012), (R, -w / 4), (R, w / 4), (R - .012, w / 2 - .012), (R - .05, w / 2)]; rot = (0, 0, -s * np.pi / 2)
    m.lathe(a, 22, 'rubber', at=(x, R, z), rot=rot); m.lathe([(R * .80, w / 2 - .035), (R * .74, w / 2 + .004), (R * .3, w / 2 + .018), (.001, w / 2 + .02)], 20, 'metal', cover, (x, R, z), rot, capb=False)
    if not LO:
        for i in range(7): t = i * 2 * np.pi / 7; m.box((x + s * (w / 2 + .012), R + np.sin(t) * R * .52, z + np.cos(t) * R * .52), (.012, R * .30, .035), 'rubber', rot=(-t + np.pi / 2, 0, 0), b=0)
def strip(m, P, h, d, col, mat='lamp', base=True):  # light bar along a line
    for a, b in zip(P[:-1], P[1:]):
        a, b = np.array(a, float), np.array(b, float); q = np.arctan2(b[0] - a[0], b[2] - a[2]); m.sw((a + b) / 2, (d, h, np.linalg.norm(b - a) + .004), col, mat, (0, q, 0))
def arch(z, base, axles, R, cy): return max([base] + [cy + np.sqrt(max(0, R * R - (z - a) ** 2)) for a in axles if abs(z - a) < R])
# ---- cars, .95 x 2.25 x 1.35
def car(n, hz, hy, bz, by, wf=.78, wr=.83, roofw=.76, doors=(.66, -.42, -1.3), glassy=(1.42, -1.72), van=False):
    m = new(n); ax = (1.40, -1.40); H, B = PC(hz, hy), PC(bz, by); Rw = .335
    def wid(z): k = abs(z) / 2.25; e = 1 - (1 - (wf if z > 0 else wr)) * k ** 5; return .95 * e * (1 - max(0, (abs(z) - 1.98) / .27) ** 2.2 * .30)
    def sec(z):
        w, h, b = wid(z), float(H(z)), float(B(z)); s = arch(z, .20, ax, Rw + .055, Rw); b = max(b, s + .04); g = np.clip((h - b) / .32, 0, 1); rw = w * (roofw * g + .80 * (1 - g)); e = .02 * (s > .22)
        lo_ = [(w * .955 + e, s), (w * .99 + e, s + (b - s) * .28), (w, s + (b - s) * .62), (w * .985, b - .035), (w * .955, b)]
        up = [(w * .955 + (rw - w * .955) * .50 + .02 * g, b + (h - b) * .56), (rw + .02, h - .055 * g - .012), (rw * .90, h - .012), (rw * .5, h + .008), (0, h + .012)]; return lo_ + up
    Z = sorted(set(np.round(np.concatenate([np.linspace(-2.25, -1.98, 3 if LO else 5), np.linspace(1.98, 2.25, 3 if LO else 5), np.linspace(-1.9, 1.9, 9 if LO else 20)] + [a + (Rw + .055) * np.array([-1, -.8, 0, .8, 1] if LO else [-1.001, -1, -.93, -.75, -.45, 0, .45, .75, .93, 1, 1.001]) for a in ax] + ([] if LO else [[d - .009, d + .009] for d in doors])), 4)))
    gap = lambda i, z: i >= 0 and not LO and any(abs(z - d) < .008 for d in doors)
    def mat(i, j, z, y):
        if i < 0: return 'rubber' if j == 0 else 'paint'
        if gap(i, z) and j < 5: return 'rubber'
        if j == 0: return 'rubber' if abs(abs(z) - 1.4) > Rw + .05 else 'paint'
        if j == 4 and glassy[1] < z < glassy[0] and H(z) - B(z) > .06: return 'dglass'
        if j >= 5 and glassy[1] < z < glassy[0] and H(z) - B(z) > .06: return 'dglass' if (j == 5 and not (-.50 < z < -.36)) or z > (.55 if not van else .95) or z < -1.05 else 'paint'
        return 'paint'
    loft(m, Z, sec, mat)
    m.b2((-.74, .17, -2.12), (.74, .42, 2.12), 'rubber', b=.03)
    for a in ax: m.b2((-.80, .2, a - .42), (.80, .74, a + .42), 'rubber', b=0); [wheel(m, s * .82, a) for s in (-1, 1)]
    zf = lambda x, sg, y=.02: next((z for z in np.arange(2.25, 1.0, -.01) if wid(sg * z) >= abs(x)), 1.) * sg
    xs = np.linspace(-.80, .80, 5 if LO else 13); yb = float(B(2.1)) - .10; strip(m, [(x, yb, zf(x, 1) + .006) for x in xs], .035, .02, 'white'); yr = float(B(-2.1)) - .09; strip(m, [(x, yr, zf(x, -1) - .006) for x in xs], .05, .02, 'red'); [m.sw((s * .905, yb - .02, 1.86), (.03, .05, .12), 'amber', 'blink') for s in (-1, 1)]; [m.sw((s * .90, yr - .06, -1.93), (.03, .05, .12), 'amber', 'blink') for s in (-1, 1)]
    m.b2((-.5, .27, 2.14), (.5, .36, 2.235), 'rubber', b=.01); m.lathe([(.10, float(H(-.2))), (.115, float(H(-.2)) + .03), (.09, float(H(-.2)) + .075), (.001, float(H(-.2)) + .08)], 16, 'rubber', at=(0, -.005, -.2), capb=False); return m
car('car0', [-2.25, -2.05, -1.72, -1.2, -.4, .3, 1.0, 1.55, 2.0, 2.25], [.80, .93, 1.0, 1.20, 1.335, 1.33, 1.12, .87, .74, .60], [-2.25, -1.8, 0, 1.5, 2.25], [.78, .87, .83, .80, .58])
car('car1', [-2.25, -2.12, -1.9, -1.4, 0, .8, 1.5, 1.95, 2.25], [.86, 1.05, 1.2, 1.31, 1.34, 1.31, 1.10, .84, .64], [-2.25, -1.8, 0, 1.6, 2.25], [.84, .86, .82, .80, .60], .82, .88, .84, (.92, -.2, -1.2), (1.86, -2.06), True)
# ---- bus and tram share the body builder
def coach(n, hw, hl, H, axles, Rw, band, ends, dest, nose, seg=(), floor=.36, doors=(), lit=False):
    m = new(n)
    def w(z): t = max(0, (abs(z) - (hl - .75)) / .75); return hw * (1 - .22 * t ** 2.4)
    sl = lambda z, y: 0
    def sec(z):
        q = w(z); s = arch(z, .22, axles, Rw + .08, Rw) if axles else .12; return [(q * .97, s), (q, max(s, .5)), (q, 1.02), (q * .992, 1.10), (q * .985, H - .72), (q * .975, H - .62), (q * .92, H - .24), (q * .74, H - .07), (q * .3, H - .035), (0, H - .03)]
    posts = [z for z in np.arange(-hl + .95, hl - .9, 1.22)]; Z = [-hl, -hl + .06, -hl + .2, -hl + .42, -hl + .75] + [p + o for p in posts for o in ((-.05, .05) if not LO else (-.05, .05))] + [hl - .75, hl - .42, hl - .2, hl - .06, hl] + [a + (Rw + .08) * k for a in axles for k in ((-1, -.7, 0, .7, 1) if LO else (-1.001, -1, -.9, -.6, 0, .6, .9, 1, 1.001))] + [s + o for s in seg for o in (-.28, .28)]; Z = sorted(set(np.round(Z, 3)))
    ispost = lambda z: any(abs(z - p) < .049 for p in posts); isseg = lambda z: any(abs(z - s) < .27 for s in seg)
    def mat(i, j, z, y):
        if i >= 0 and isseg(z): return ('fabric', DK)
        if j == 0: return ('rubber', '#ffffff')
        if j == 1: return ('paint', band)
        if j == 2 or j == 4: return ('rubber', '#ffffff') if j == 4 else ('paint', '#ffffff')
        if j == 3: return ('rubber', '#ffffff') if i >= 0 and ispost(z) else 'cglass'
        return ('paint', '#ffffff')
    # windows are cut to whole panes between posts, so split only where the body needs it
    loft(m, Z, sec, mat, 40)
    for z in seg:
        for k in range(5): m.b2((-hw * .99, .3, z - .22 + k * .11 - .02), (hw * .99, H - .12, z - .22 + k * .11 + .02), 'fabric', DK, .02)
    m.b2((-hw * .93, floor - .16, -hl + .3), (hw * .93, floor, hl - .3), 'rubber', '#5a5d60', 0); m.b2((-hw * .9, H - .60, -hl + .5), (hw * .9, H - .54, hl - .5), 'paint', '#e8e6e0', 0)
    for s in (-1, 1): m.sw((s * hw * .52, H - .62, 0), (.09, .03, 2 * hl - 1.6), 'warm' if lit else 'dim'); m.cyl((s * hw * .40, H - .82, -hl + 1), (s * hw * .40, H - .82, hl - 1), .018, 6, 'chrome')
    for z in np.arange(-hl + 1.3, hl - 1.2, 1.05):  # seats and poles
        if isseg(z): continue
        for s in (-1, 1):
            if any(abs(z - d) < .8 for d in doors) and s > 0: s > 0 and m.cyl((s * hw * .62, floor, z), (s * hw * .62, H - .6, z), .018, 6, 'chrome'); continue
            m.box((s * hw * .66, floor + .44, z), (.78, .10, .46), 'fabric', '#5f8f86', .03); m.box((s * hw * .66, floor + .82, z - .22), (.78, .72, .09), 'fabric', '#5f8f86', .03, (-.12, 0, 0)); LO or m.b2((s * hw * .66 - .3, floor, z - .1), (s * hw * .66 + .3, floor + .40, z + .1), 'metal', '#808486', 0)
        m.cyl((hw * .22 * (1 if int(z * 3) % 2 else -1), floor, z + .3), (hw * .22 * (1 if int(z * 3) % 2 else -1), H - .6, z + .3), .017, 6, 'chrome')
    for d in doors:
        for o in (-.60, 0, .60): m.b2((hw * .985, .34, d + o - .03), (hw + .012, H - .66, d + o + .03), 'rubber', b=.004)
        m.sw((hw + .004, H - .68, d), (.02, .03, 1.1), 'green' if lit else 'dim')
    for a in axles: m.b2((-hw * .9, .25, a - Rw - .1), (hw * .9, 1.0, a + Rw + .1), 'rubber', b=0); [wheel(m, s * (hw - .16), a, Rw, .28) for s in (-1, 1)]
    for e in (1, -1) if ends == 2 else (1,):
        m.quad((0, H - .42, e * (hl - .02)), hw * 1.45, .24, 'sign', dest, (0, 0 if e > 0 else np.pi, 0), off=.045)
        xs = np.linspace(-hw * .74, hw * .74, 5 if LO else 9); f = lambda x: hl + .012 - .0 * abs(x); strip(m, [(x, .80, e * f(x)) for x in xs], .05, .02, 'white' if e > 0 else 'red'); m.b2((-hw * .7, .28, e * (hl - .05)), (hw * .7, .60, e * (hl + .015)), 'rubber', b=.03)
    if ends == 1: xs = np.linspace(-hw * .74, hw * .74, 5); strip(m, [(x, .80, -hl - .012) for x in xs], .06, .02, 'red'); m.quad((hw * .3, 2.0, -hl - .02), .8, .5, 'decal', 't_22', (0, np.pi, 0))
    for z in (-hl * .5, hl * .28): m.b2((-hw * .62, H - .06, z - 1.05), (hw * .62, H - .0, z + 1.05), 'paint', TR, .03); LO or [m.b2((-hw * .5, H - .01, z - .8 + k * .4), (hw * .5, H + .004, z - .74 + k * .4), 'rubber', b=0) for k in range(5)]
    return m
m = coach('bus', 1.3, 5.4, 3.1, (3.35, -3.1), .46, '#6fa89a', 1, 'l_bus', 0, doors=(1.6, -1.2)); [m.quad((s * 1.312, .74, -.4), 2.6, .42, 'decal', 't_city', (0, s * np.pi / 2, 0)) for s in (-1,)]
m = coach('tram', 1.35, 7.4, 3.2, (), .4, '#c8643c', 2, 'l_tram', 0, seg=(-2.45, 2.45), floor=.30, doors=(-4.9, 0, 4.9), lit=True)
for z in (-5.3, -.0, 5.3): m.b2((-1.1, .06, z - .9), (1.1, .5, z + .9), 'char', b=.03); [m.lathe([(.27, -.06), (.30, -.05), (.30, .05), (.27, .06)], 18, 'metal', '#8a8e90', (s * .74, .30, z + o), (0, 0, np.pi / 2)) for s in (-1, 1) for o in (-.55, .55)]
# ---- parcel truck, 1.3 x 3.8 x 3
m = new('truck'); m.b2((-1.28, .82, -3.76), (1.28, 2.98, 2.30), 'paint', '#ffffff', .07)
for s in (-1, 1): m.b2((s * 1.285 - .012, .9, -3.6), (s * 1.285 + .012, 1.02, 2.2), 'metal', DK, 0); m.quad((s * 1.300, 2.1, -.7), 4.2, .84, 'decal', 't_parcel', (0, s * np.pi / 2, 0)); [m.b2((s * 1.285 - .01, 1.05, z - .02), (s * 1.285 + .012, 2.9, z + .02), 'paint', '#d8d8d4', 0) for z in ((-3.2, 1.9) if LO else np.arange(-3.4, 2.3, .55))]
def tw(z): t = max(0, (z - 3.2) / .6); return 1.26 * (1 - .22 * t ** 2.2)
Zt = [2.28, 2.6, 2.9, 3.2, 3.4, 3.6, 3.72, 3.8]; TH = PC([2.28, 2.6, 3.2, 3.6, 3.8], [2.62, 2.50, 1.9, 1.35, 1.0]); m2 = lambda i, j, z, y: ('rubber', '#ffffff') if j == 0 else 'dglass' if (j > 2 and z < 3.62 and j < 5) else ('paint', '#6d8f98')
loft(m, Zt, lambda z: [(tw(z) * .96, .34), (tw(z), .62), (tw(z), .98), (tw(z) * .95, max(1.0, TH(z) - .12)), (tw(z) * .86, float(TH(z))), (0, float(TH(z)) + .03)], m2, 40); m.b2((-1.1, .42, -3.7), (1.1, .84, 3.3), 'rubber', b=.02); strip(m, [(x, .84, 3.81) for x in np.linspace(-.9, .9, 5)], .05, .02, 'white')
for z in (2.6, -1.9, -2.95): [wheel(m, s * 1.12, z, .44, .30, '#8d9294') for s in (-1, 1)]
m.b2((-1.1, .9, -3.80), (1.1, 1.9, -3.72), 'rubber', b=0)
for i in range(6 if LO else 9): y = 1.95 + i * .108 * (9 / (6 if LO else 9)); m.box((0, y, -3.775), (2.2, .10, .03), 'metal', '#a4a9a8', .008)
for i in range(7): s_ = r(.22, .5); m.box((r(-.8, .8), .92 + s_ / 2, r(-3.70, -3.5)), (s_, s_ * .8, .3), 'wood', '#e0b888', .01, (0, r(-.1, .1), 0))
strip(m, [(x, .70, -3.80) for x in (-1.1, -.6)], .10, .03, 'red'); strip(m, [(x, .70, -3.80) for x in (.6, 1.1)], .10, .03, 'red')
if __name__ == '__main__':
    for m in L: m.bake(30, 1.2, 0.)
    write_glb(f'{MODELS}/city_vehicles.glb.bin', L)
