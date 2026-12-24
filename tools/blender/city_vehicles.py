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
# The same two cars for the desktop: panels with real shut lines, a cabin you can look into, glass that breaks, lamps with lenses, wheels with spokes and brakes. Paint is 'cpaint' (clear coat).
def rim(m, x, z, R=.335, w=.215):
    s = np.sign(x); rot = (0, 0, -s * np.pi / 2); at = (x, R, z); h = w / 2
    m.lathe([(R * .70, -h), (R - .03, -h), (R - .010, -h + .014), (R, -h + .035), (R, h - .035), (R - .010, h - .014), (R - .028, h), (R - .040, h + .004), (R - .052, h - .002), (R - .066, h + .002), (R * .725, h - .006)], 40, 'rubber', at=at, rot=rot, ang=30, capt=False)
    for y in (-.05, 0, .05): m.lathe([(R + .0004, y - .004), (R + .0012, y), (R + .0004, y + .004)], 40, 'rubber', '#555555', at, rot, capb=False, capt=False)
    m.lathe([(R * .735, h - .002), (R * .745, h + .004), (R * .715, h + .003), (R * .69, h - .016), (R * .67, -h * .4)], 40, 'paint', '#d0d4d6', at, rot, capb=False, capt=False)
    m.lathe([(R * .70, -h * .55), (.001, -h * .5)], 24, 'rubber', '#444444', at, rot, capb=False); m.lathe([(R * .56, h * .12), (R * .56, h * .22), (R * .20, h * .24)], 32, 'metal', '#8f9294', at, rot, capb=False, capt=False)
    m.box((x + s * h * .2, R + R * .02, z - R * .46), (.07, R * .52, R * .20), 'paint', '#a83a22', .015)
    for i in range(5):
        for o in (-.13, .13):
            t = i * 2 * np.pi / 5 + .3; a, b = np.array([0, np.sin(t + o * .5), np.cos(t + o * .5)]) * R * .13, np.array([0, np.sin(t + o * 1.35), np.cos(t + o * 1.35)]) * R * .705
            m.strut(np.array([x + s * (h + .004), R, z]) + a, np.array([x + s * (h - .012), R, z]) + b, .026, .030, 'paint', '#dfe2e4', .005, (1, 0, 0), False)
    m.lathe([(R * .21, h - .03), (R * .20, h + .012), (R * .10, h + .020), (.001, h + .021)], 24, 'paint', '#b9bdc0', at, rot, capb=False)
    for i in range(5): t = i * 2 * np.pi / 5; m.cyl((x + s * (h + .008), R + np.sin(t) * R * .145, z + np.cos(t) * R * .145), (x + s * (h + .022), R + np.sin(t) * R * .145, z + np.cos(t) * R * .145), .008, 6, 'chrome')
def car_hi(n, hz, hy, bz, by, wf=.78, wr=.83, roofw=.76, doors=(.66, -.42, -1.3), glassy=(1.42, -1.72), van=False):
    m = new(n); ax = (1.40, -1.40); H, B = PC(hz, hy), PC(bz, by); Rw = .335; Ra = Rw + .055; g0, g1 = glassy; fs, rs = (.95 if van else .55), -1.05
    def wid(z): k = abs(z) / 2.25; e = 1 - (1 - (wf if z > 0 else wr)) * k ** 5; return .95 * e * (1 - max(0, (abs(z) - 1.98) / .27) ** 2.2 * .30)
    def sec(z):  # 0..8 side, 8..12 greenhouse side, 12..16 roof
        w, h, b = wid(z), float(H(z)), float(B(z)); s = arch(z, .20, ax, Ra, Rw); b = max(b, s + .04); g = np.clip((h - b) / .32, 0, 1); rw = w * (roofw * g + .80 * (1 - g)); d = b - s; k = np.clip(d / .5, 0, 1); e = .018 * sum(max(0, 1 - abs(abs(z - a) - 0) / (Ra + .10)) ** .7 for a in ax if abs(z - a) < Ra + .10)
        sd = [(w * (1 - .080 * k) + e, s), (w * (1 - .050 * k) + e, s + d * .07), (w * (1 - .046 * k) + e, s + d * .19), (w * (1 - .030 * k) + e, s + d * .24), (w * .990 + e * .9, s + d * .52), (w * 1.002 + e * .6, s + d * .715), (w * .984 + e * .3, s + d * .775), (w * .974, b - .03), (w * .955, b)]
        E, M_, R_ = np.array([w * .955, b]), np.array([w * .955 + (rw - w * .955) * .44 + .045 * g, b + (h - b) * .60]), np.array([rw + .02, h - .055 * g - .012]); q = lambda t: tuple(E * (1 - t) ** 2 + 2 * M_ * t * (1 - t) + R_ * t * t)
        return sd + [q(.3), q(.6), q(.86), tuple(R_), (rw * .93, h - .012 - .010 * g), (rw * .72, h + .001), (rw * .38, h + .009), (0, h + .012)]
    arcs = [a + Ra * k for a in ax for k in (-1.28, -1.12, -1.001, -1, -.97, -.90, -.78, -.6, -.4, -.2, 0, .2, .4, .6, .78, .90, .97, 1, 1.001, 1.12, 1.28)]
    lines = [d + o for d in doors for o in (-.0045, .0045)] + [g0, g1, fs, rs, -.36, -.50]
    Z = sorted(set(np.round(np.concatenate([np.linspace(-2.25, -1.98, 7), np.linspace(1.98, 2.25, 7), np.linspace(-1.95, 1.95, 34), arcs, lines]), 4))); Z = [z for i, z in enumerate(Z) if i == 0 or z - Z[i - 1] > .0015 or z in lines]
    S = np.array([sec(z) for z in Z]); ns = S.shape[1]; cab = lambda z: g1 < z < g0
    def kind(i, j):
        z = (Z[i] + Z[i + 1]) / 2; tall = float(H(z) - B(z)) > .05
        if j < 8:
            if any(abs(z - d) < .0045 for d in doors) and j > 1: return 'rubber'
            return 'rubber' if j < 2 and all(abs(z - a) > Ra for a in ax) else 'cpaint'
        if not (cab(z) and tall): return 'cpaint'
        if z > fs: return ('rubber' if j == 11 or z > g0 - .03 else ('pane', 'fr') if j > 11 else ('pane', 's0'))
        if z < rs: return ('rubber' if j == 11 or z < g1 + .03 else ('pane', 'rr') if j > 11 else ('pane', 's2') if z < rs - .06 else 'rubber')
        if j < 11: return 'rubber' if -.50 < z < -.36 else ('pane', 's0' if z > -.4 else 's1')
        return 'rubber' if j == 11 else ('dglass' if j > 12 and van else 'cpaint')
    by, panes, inner = {}, {}, []
    P = lambda i, j, s: (s * S[i, j, 0], S[i, j, 1], Z[i])
    for i in range(len(Z) - 1):
        zc = (Z[i] + Z[i + 1]) / 2
        for j in range(ns - 1):
            k = kind(i, j); qs = [P(i, j, 1), P(i, j + 1, 1), P(i + 1, j + 1, 1), P(i + 1, j, 1)], [P(i, j, -1), P(i + 1, j, -1), P(i + 1, j + 1, -1), P(i, j + 1, -1)]
            for s, q in zip((1, -1), qs):
                if isinstance(k, tuple): panes.setdefault((k[1], s if k[1][0] == 's' else 0), []).append(q)
                else:
                    by.setdefault(k, []).append(q)
                    if cab(zc) and j > 1: inner.append([(x * .965, y - .02 * (j > 11), z) for x, y, z in q[::-1]])
    for e, i, d in ((-1, 0, -1), (1, len(Z) - 1, 1)):
        for j in range(ns - 1): q = [P(i, j, -1), P(i, j, 1), P(i, j + 1, 1), P(i, j + 1, -1)]; by.setdefault('rubber' if j < 3 else 'cpaint', []).append(q if d > 0 else q[::-1])
    def weld(Q):
        V, F, ix = [], [], {}
        for q in Q:
            f = []
            for p in q:
                kk = tuple(np.round(p, 4)); n0 = len(V); f.append(ix.setdefault(kk, n0)); f[-1] == n0 and V.append(p)
            f = [v for a, v in enumerate(f) if v != f[a - 1]]; len(f) > 2 and F.append(f)
        return V, F
    for k, Q in by.items(): V, F = weld(Q); m.add(V, F, k, '#ffffff' if k != 'rubber' else '#8a8a8a', ang=26 if k == 'cpaint' else 40)
    V, F = weld(inner); m.add(V, F, 'rubber', '#77756f', ang=40)
    for (k, s), Q in panes.items():  # one sheet of glass, one picture of cracks
        V, F = weld(Q); A = np.array(V); lo, hi = A.min(0), A.max(0); a = 2 if s else 0; b = 1; f_ = r(0, 1) < .5; U = [[((A[v][a] - lo[a]) / (hi[a] - lo[a]) if f_ else (hi[a] - A[v][a]) / (hi[a] - lo[a]), (A[v][b] - lo[b]) / (hi[b] - lo[b])) for v in f] for f in F]; m.add(V, F, 'cglass', np.array([(.35 if k in ('fr', 'rr') else r(.4, 1.)) ** 2, 1, 1]), ang=80, uv=U, ao=1.)
    top = lambda x, z: float(np.interp(abs(x), [p[0] for p in sec(z)[::-1][:9]], [p[1] for p in sec(z)[::-1][:9]])); side = lambda y, z: float(np.interp(y, [p[1] for p in sec(z)[:9]], [p[0] for p in sec(z)[:9]])); zf = lambda x, sg: next((z for z in np.arange(2.25, 1.0, -.004) if wid(sg * z) * .98 >= abs(x)), 1.) * sg
    m.b2((-.74, .17, -2.10), (.74, .30, 2.10), 'rubber', b=.03)
    for a in ax:
        m.b2((-.70, .2, a - .42), (.70, .74, a + .42), 'rubber', b=0); [rim(m, s * .835, a) for s in (-1, 1)]
        for s in (-1, 1):  # wheel house and lip
            t = np.linspace(-.10, np.pi + .10, 20); L_ = [(s * (sec(a + Ra * np.cos(q))[0][0] + .004), Rw + Ra * np.sin(q), a + Ra * np.cos(q)) for q in t]; m.tube(L_, .009, 6, 'rubber', '#777777')
            V = [(s * x, Rw + (Ra - .002) * np.sin(q), a + (Ra - .002) * np.cos(q)) for q in t for x in (.60, .925)]; F = [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] if s < 0 else [2 * i + 2, 2 * i + 3, 2 * i + 1, 2 * i] for i in range(len(t) - 1)]; m.add(V, F, 'rubber', '#555555')
    # cabin: floor, dash with its long screen, four seats, door cards by the inner skin
    m.b2((-.78, .28, g1 + .25), (.78, .34, 1.0), 'fabric', '#2c2c2e', 0); m.b2((-.76, .30, .98), (.76, float(B(1.0)) - .02, 1.04), 'rubber', b=0); m.b2((-.74, .62, .72), (.74, float(B(.9)) + .015, 1.02), 'rubber', '#9a958c', .05); m.b2((-.62, float(B(.9)) - .02, .70), (.62, float(B(.9)) + .06, .715), 'dglass', b=.01); m.b2((-.76, .30, g1 + .10), (.76, float(B(g1)) - .02, g1 + .28), 'rubber', '#77756f', .02)
    st = ['#8d8478', '#5d6468'][van]
    for z0 in (.10, -.92):
        for x in (-.37, .37):
            m.box((x, .50, z0), (.50, .15, .52), 'fabric', st, .05, seg=2); m.box((x, .80, z0 - .29), (.48, .62, .13), 'fabric', st, .05, (-.20, 0, 0), seg=2); m.box((x, 1.13, z0 - .37), (.25, .15, .09), 'fabric', st, .035, (-.2, 0, 0), seg=2)
            for o in (-.20, .20): m.box((x + o, .82, z0 - .245), (.07, .54, .09), 'fabric', st, .03, (-.20, 0, 0), seg=2)
    m.b2((-.10, .34, -.55), (.10, .60, .62), 'rubber', '#9a958c', .03)
    # shut lines of the bonnet and the tail, on the skin
    ln = lambda Q: m.tube([(x, top(x, z) + .0005, z) for x, z in Q], .0045, 5, 'rubber', '#333333')
    zb = min(g0 + .05, 1.5) if not van else 1.90; ze = 2.12
    for s in (-1, 1): ln([(s * wid(z) * .775, z) for z in np.linspace(zb, ze, 9)])
    ln([(x, ze) for x in np.linspace(-wid(ze) * .775, wid(ze) * .775, 9)])
    zt = g1 - .05; zq = -2.16
    for s in (-1, 1): ln([(s * wid(z) * .775, z) for z in np.linspace(zt, zq, 7)])
    # belt trim, handles, side cameras, wipers
    for s in (-1, 1):
        zz = [z for z in np.linspace(g1 + .02, g0 - .02, 26) if H(z) - B(z) > .05]; m.tube([(s * (sec(z)[8][0] + .003), sec(z)[8][1] + .002, z) for z in zz], .009, 6, 'chrome', '#8a8e90')
        for d0, d1 in zip(doors[:-1], doors[1:]):
            z = d1 + .16; y = float(B(z)) - .115; x = side(y, z); m.box((s * (x + .001), y, z), (.012, .036, .19), 'rubber', '#444444', .005); m.box((s * (x + .008), y + .002, z), (.012, .022, .17), 'cpaint', b=.005)
        z = doors[0] + .10; y = float(B(z)); x = sec(z)[8][0]; m.strut((s * (x - .01), y + .03, z), (s * (x + .10), y + .055, z - .02), .035, .02, 'rubber', bev=.004); m.box((s * (x + .135), y + .065, z - .03), (.10, .055, .15), 'cpaint', b=.022, seg=2); m.box((s * (x + .135), y + .065, z - .103), (.075, .038, .012), 'dglass', b=.004)
        z0 = g0 - .06; m.tube([(s * .08 + q * .52 * (1 if s > 0 else .92), top(s * .08 + q * .52, z0 - .02 - q * .05) + .014, z0 - .02 - q * .05) for q in np.linspace(0, 1, 7)] if s > 0 else [(-.62 + q * .52, top(-.62 + q * .52, z0 - .02 - q * .05) + .014, z0 - .02 - q * .05) for q in np.linspace(0, 1, 7)], .007, 5, 'rubber', '#444444')
    # front: thin running light, lens clusters under it, intake with slats, plate, sensor
    yb = float(B(2.1)) - .085; yr = float(B(-2.1)) - .08; xs = np.linspace(-.72, .72, 25); strip(m, [(x, yb, zf(x, 1) + .003) for x in xs], .014, .014, 'white')
    for s in (-1, 1):
        xx = np.linspace(.40, .74, 7); pts = [(s * x, yb - .055, zf(x, 1) + .001) for x in xx]
        for a, b in zip(pts[:-1], pts[1:]): m.strut(a, b, .012, .075, 'dglass')
        for x in (.46, .555, .65): z = zf(x, 1); q = np.arctan2((zf(x + .03, 1) - zf(x - .03, 1)), .06); m.box((s * x, yb - .055, z + .008), (.060, .036, .008), 'chrome', '#d0d4d6', .004, (0, -s * q, 0)); m.sw((s * x, yb - .055, z + .012), (.042, .016, .008), 'white', rot=(0, -s * q, 0))
        m.sw((s * .775, yb - .055, zf(.775, 1) + .001), (.03, .05, .02), 'amber', 'blink'); xx = np.linspace(.36, .76, 7); pts = [(s * x, yr - .035, zf(x, -1) - .002) for x in xx]
        for a, b in zip(pts[:-1], pts[1:]): m.strut(a, b, .014, .085, 'dglass')
        for x in (.44, .52, .60, .68): m.sw((s * x, yr - .055, zf(x, -1) - .010), (.055, .018, .008), 'red')
        m.sw((s * .775, yr - .035, zf(.775, -1) - .001), (.03, .06, .02), 'amber', 'blink')
        m.b2((s * .62 - .09, .235, 2.0), (s * .62 + .09, .33, zf(.60, 1) + .004), 'rubber', '#555555', .02); m.b2((s * .60 - .07, .235, -2.02), (s * .60 + .07, .262, zf(.60, -1) - .006), 'sign' if 0 else 'metal', '#6b6e70', .008)
    strip(m, [(x, yr, zf(x, -1) - .003) for x in xs], .020, .014, 'red'); zn, zr = zf(0, 1), zf(0, -1)
    m.b2((-.46, .225, zn - .10), (.46, .385, zn + .006), 'rubber', '#444444', .02); [m.b2((-.44, y - .005, zn), (.44, y + .005, zn + .014), 'metal', '#5c6063', .002) for y in (.262, .300, .338)]
    m.b2((-.52, .185, zn - .16), (.52, .212, zn + .035), 'rubber', '#777777', .01); m.b2((-.48, .205, zr - .02), (.48, .315, zr + .10), 'rubber', '#444444', .02); [m.b2((x - .008, .20, zr - .035), (x + .008, .30, zr + .02), 'rubber', '#777777', .003) for x in (-.32, -.16, 0, .16, .32)]
    for z, e, y in ((zn, 1, .455), (zr, -1, .50)): m.b2((-.20, y - .062, z - .004), (.20, y + .062, z + e * .010), 'rubber', '#666666', .004); m.quad((0, y, z + e * .0125), .372, .098, 'cpaint', (0, 0, 1, 1), (0, 0 if e > 0 else np.pi, 0), '#e9e6da', ao=.95); m.quad((0, y, z + e * .015), .33, .08, 'decal', 't_auto', (0, 0 if e > 0 else np.pi, 0))
    y = float(H(-.2)); m.lathe([(.155, y - .01), (.16, y + .012), (.125, y + .02), (.12, y + .025), (.12, y + .062), (.112, y + .072), (.001, y + .078)], 32, 'rubber', '#777777', at=(0, .006, -.2), capb=False); m.lathe([(.121, y + .03), (.121, y + .058)], 32, 'dglass', at=(0, .006, -.2), capb=False, capt=False)
    return m
if not LO: car = car_hi
car('car0', [-2.25, -2.05, -1.72, -1.2, -.4, .3, 1.0, 1.55, 2.0, 2.25], [.80, .93, 1.0, 1.20, 1.335, 1.33, 1.12, .87, .74, .60], [-2.25, -1.8, 0, 1.5, 2.25], [.78, .87, .83, .80, .58])
car('car1', [-2.25, -2.12, -1.9, -1.4, 0, .8, 1.5, 1.95, 2.25], [.86, 1.05, 1.2, 1.31, 1.34, 1.31, 1.10, .84, .64], [-2.25, -1.8, 0, 1.6, 2.25], [.84, .86, .82, .80, .60], .82, .88, .84, (.92, -.2, -1.2), (1.86, -2.06), True)
def heavy(m, x, z, R=.46, w=.28):  # bus and lorry wheel: tall tyre, dished steel disc with hand holes, nuts, hub
    s = np.sign(x); rot = (0, 0, -s * np.pi / 2); at = (x, R, z); h = w / 2; y0 = lambda q: (x + s * q)
    m.lathe([(R * .60, -h), (R - .03, -h), (R - .008, -h + .02), (R, -h + .05), (R, h - .05), (R - .008, h - .02), (R - .035, h), (R - .06, h + .006), (R - .085, h - .002), (R - .11, h + .004), (R * .66, h - .01)], 44, 'rubber', at=at, rot=rot, ang=30, capt=False)
    for y in (-.075, -.025, .025, .075): m.lathe([(R + .0004, y - .006), (R + .0014, y), (R + .0004, y + .006)], 44, 'rubber', '#555555', at, rot, capb=False, capt=False)
    m.lathe([(R * .665, h - .012), (R * .675, h + .004), (R * .645, h + .004), (R * .625, h - .02), (R * .60, h - .06), (R * .50, h - .085), (R * .40, h - .085), (R * .345, h - .045), (R * .24, h - .035)], 44, 'paint', '#c3c7c8', at, rot, capb=False, capt=False, ang=35)
    m.lathe([(R * .245, h - .036), (R * .235, h + .004), (R * .17, h + .012), (R * .165, h + .030), (R * .12, h + .038), (.001, h + .038)], 28, 'metal', '#8b9092', at, rot, capb=False)
    for i in range(10):
        t = i * np.pi / 5; c, q = np.cos(t), np.sin(t); m.lathe([(.001, 0), (.030, 0)], 12, 'rubber', '#222222', (y0(h - .078), R + q * R * .50, z + c * R * .50), rot, capb=False, capt=False); m.lathe([(.030, -.004), (.034, .004), (.038, -.004)], 12, 'paint', '#a9adae', (y0(h - .080), R + q * R * .50, z + c * R * .50), rot, capb=False, capt=False)
        t += np.pi / 10; m.cyl((y0(h - .04), R + np.sin(t) * R * .292, z + np.cos(t) * R * .292), (y0(h - .012), R + np.sin(t) * R * .292, z + np.cos(t) * R * .292), .013, 6, 'chrome')
def lamps(m, x, y, z, e, w=.36, h=.17, cols=('white', 'white', 'amber')):  # lamp cluster on a flat end
    m.box((x, y, z + e * .004), (w, h, .02), 'dglass', b=.008); m.box((x, y, z - e * .002), (w + .03, h + .03, .02), 'rubber', '#666666', .01)
    for i, c in enumerate(cols):
        p = (x + np.sign(x) * (-.115 + i * .115), y, z + e * .012); m.lathe([(.046, 0), (.050, .006), (.044, .006), (.030, .001), (.001, .001)], 20, 'chrome', '#c8cccd', p, (np.pi / 2 * e, 0, 0), capb=False); m.sw((p[0], y, p[2] + e * .004), (.034, .034, .008), c, 'blink' if c == 'amber' else 'lamp', b=.003)
# ---- bus and tram share the body builder
CP = 'paint' if LO else 'cpaint'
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
        if j == 1: return (CP, band)
        if j == 2 or j == 4: return ('rubber', '#ffffff') if j == 4 else (CP, '#ffffff')
        if j == 3: return ('rubber', '#ffffff') if i >= 0 and ispost(z) else 'cglass'
        return (CP, '#ffffff')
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
    for a in axles: m.b2((-hw * .9, .25, a - Rw - .1), (hw * .9, 1.0, a + Rw + .1), 'rubber', b=0); [(wheel if LO else heavy)(m, s * (hw - .16), a, Rw, .28) for s in (-1, 1)]
    for e in (1, -1) if ends == 2 else (1,):
        m.quad((0, H - .42, e * (hl - .02)), hw * 1.45, .24, 'sign', dest, (0, 0 if e > 0 else np.pi, 0), off=.045)
        xs = np.linspace(-hw * .74, hw * .74, 5 if LO else 9); f = lambda x: hl + .012 - .0 * abs(x); strip(m, [(x, .80, e * f(x)) for x in xs], .05, .02, 'white' if e > 0 else 'red'); m.b2((-hw * .7, .28, e * (hl - .05)), (hw * .7, .60, e * (hl + .015)), 'rubber', b=.03)
    if ends == 1: xs = np.linspace(-hw * .74, hw * .74, 5); strip(m, [(x, .80, -hl - .012) for x in xs], .06, .02, 'red'); m.quad((hw * .3, 2.0, -hl - .02), .8, .5, 'decal', 't_22', (0, np.pi, 0))
    for z in (-hl * .5, hl * .28): m.b2((-hw * .62, H - .06, z - 1.05), (hw * .62, H - .0, z + 1.05), 'paint', TR, .03); LO or [m.b2((-hw * .5, H - .01, z - .8 + k * .4), (hw * .5, H + .004, z - .74 + k * .4), 'rubber', b=0) for k in range(5)]
    return m
m = coach('bus', 1.3, 5.4, 3.1, (3.35, -3.1), .46, '#6fa89a', 1, 'l_bus', 0, doors=(1.6, -1.2)); [m.quad((s * 1.312, .74, -.4), 2.6, .42, 'decal', 't_city', (0, s * np.pi / 2, 0)) for s in (-1,)]
if not LO:  # what makes it a bus and not a box: seams, hatches, arch lips, lamps, mirrors, wipers, bumpers, door gear
    hw, hl, H, Rw = 1.3, 5.4, 3.1, .46; w = lambda z: hw * (1 - .22 * max(0, (abs(z) - (hl - .75)) / .75) ** 2.4); ax = (3.35, -3.1); inarch = lambda z: any(abs(z - a) < Rw + .10 for a in ax); SM = '#3a3a3a'
    for s in (-1, 1):
        for a in ax: t = np.linspace(-.05, np.pi + .05, 24); m.tube([(s * (w(a + (Rw + .08) * np.cos(q)) + .004), Rw + (Rw + .08) * np.sin(q), a + (Rw + .08) * np.cos(q)) for q in t], .016, 6, 'rubber', '#888888')
        zz = np.linspace(-hl + .1, hl - .1, 40); m.tube([(s * (w(z) + .006), 1.035, z) for z in zz], .016, 6, 'rubber', '#888888'); m.tube([(s * (w(z) + .004), 1.115, z) for z in zz], .007, 5, 'chrome', '#8a8e90')
        for z in np.arange(-4.7, 4.8, .94):
            if not inarch(z): m.strut((s * (w(z) + .001), .27, z), (s * (w(z) + .001), 1.02, z), .006, .006, 'rubber', SM)
        for z in (-4.25, -1.9, .35) if s < 0 else (-4.25, -2.2, 2.65):  # hatches with a lock
            for y in (.47, .88): m.strut((s * (w(z) + .002), y, z - .30), (s * (w(z) + .002), y, z + .30), .006, .006, 'rubber', SM)
            for o in (-.30, .30): m.strut((s * (w(z) + .002), .47, z + o), (s * (w(z) + .002), .88, z + o), .006, .006, 'rubber', SM)
            m.cyl((s * w(z), .80, z + .22), (s * (w(z) + .010), .80, z + .22), .016, 10, 'chrome')
        for z in np.arange(-4.4, 4.5, 1.22): m.strut((s * (hw * .986 + .004), 2.02, z - .48), (s * (hw * .986 + .004), 2.02, z + .48), .02, .012, 'rubber', '#777777')
        for z in (-4.9, -2.4, 0., 2.2, 4.6): m.sw((s * (w(z) + .010), .97, z), (.012, .03, .075), 'amber', 'lamp')
        m.tube([(s * .95, 2.72, hl - .12), (s * 1.12, 2.70, hl + .10), (s * 1.24, 2.52, hl + .16), (s * 1.25, 2.36, hl + .16)], .020, 8, 'rubber', '#777777'); m.box((s * 1.25, 2.12, hl + .16), (.21, .46, .12), 'rubber', '#777777', .035, seg=2); m.box((s * 1.25, 2.13, hl + .098), (.17, .38, .008), 'chrome', '#c8ccd0', .002)
        lamps(m, s * .76, .92 - .12, hl + .012, 1); lamps(m, s * .80, .98, -hl - .012, -1, .30, .15, ('red', 'red', 'amber')); m.strut((s * .10 - .02, 1.16, hl + .028), (s * .62 - .02, 1.94 if s > 0 else 1.80, hl + .024), .016, .012, 'rubber', '#666666'); m.strut((s * .34, 1.30, hl + .030), (s * .86, 2.05, hl + .026), .010, .03, 'rubber', '#444444')
        for y in (1.0, 1.9): m.box((s * .55, y - .62 + .02, hl + .02), (.12, .02, .03), 'rubber', '#555555', .004)
    m.box((0, .42, hl + .035), (1.98, .30, .10), 'rubber', '#9a9a96', .04, seg=2); [m.b2((-.55, y, hl + .083), (.55, y + .016, hl + .092), 'metal', '#5c6063', .002) for y in (.34, .39, .44, .49)]; m.box((0, .40, -hl - .035), (1.98, .26, .10), 'rubber', '#9a9a96', .04, seg=2)
    m.strut((-1.0, 1.095, hl + .012), (1.0, 1.095, hl + .012), .02, .014, 'rubber', '#777777'); m.b2((-.26, .62, hl + .010), (.26, .75, hl + .022), 'rubber', '#666666', .004); m.quad((0, .685, hl + .024), .33, .08, 'decal', 't_auto')
    for i in range(9): m.box((0, 1.20 + i * .055, -hl - .012), (1.5, .034, .02), 'rubber', '#777777', .003, (.5, 0, 0))
    for x in (-.80, .80): m.strut((x, 1.15, -hl - .006), (x, 1.72, -hl - .006), .008, .008, 'rubber', SM)
    for d in (1.6, -1.2):  # doors: four leaves, rubber lips, rails, step edge
        for o in (-.30, .30):
            m.tube([(hw + .012, 1.0, d + o + .16 * np.sign(o)), (hw + .045, 1.04, d + o + .16 * np.sign(o)), (hw + .045, 1.72, d + o + .16 * np.sign(o)), (hw + .012, 1.76, d + o + .16 * np.sign(o))], .012, 6, 'chrome'); m.b2((hw + .002, .36, d + o - .26), (hw + .012, .40, d + o + .26), 'rubber', '#777777', 0)
        m.b2((hw - .30, .31, d - .60), (hw + .015, .35, d + .60), 'metal', '#8a8e88', .004); m.b2((hw + .001, .31, d - .60), (hw + .018, .35, d + .60), CP, '#e2b04a', .002)
m = coach('tram', 1.35, 7.4, 3.2, (), .4, '#c8643c', 2, 'l_tram', 0, seg=(-2.45, 2.45), floor=.30, doors=(-4.9, 0, 4.9), lit=True)
for z in (-5.3, -.0, 5.3): m.b2((-1.1, .06, z - .9), (1.1, .5, z + .9), 'char', b=.03); [m.lathe([(.27, -.06), (.30, -.05), (.30, .05), (.27, .06)], 18, 'metal', '#8a8e90', (s * .74, .30, z + o), (0, 0, np.pi / 2)) for s in (-1, 1) for o in (-.55, .55)]
# ---- parcel truck, 1.3 x 3.8 x 3
m = new('truck'); m.b2((-1.28, .82, -3.76), (1.28, 2.98, 2.30), 'paint', '#ffffff', .07)
for s in (-1, 1): m.b2((s * 1.285 - .012, .9, -3.6), (s * 1.285 + .012, 1.02, 2.2), 'metal', DK, 0); m.quad((s * 1.300, 2.1, -.7), 4.2, .84, 'decal', 't_parcel', (0, s * np.pi / 2, 0)); [m.b2((s * 1.285 - .01, 1.05, z - .02), (s * 1.285 + .012, 2.9, z + .02), 'paint', '#d8d8d4', 0) for z in ((-3.2, 1.9) if LO else np.arange(-3.4, 2.3, .55))]
def tw(z): t = max(0, (z - 3.2) / .6); return 1.26 * (1 - .22 * t ** 2.2)
Zt = [2.28, 2.6, 2.9, 3.2, 3.4, 3.6, 3.72, 3.8]; TH = PC([2.28, 2.6, 3.2, 3.6, 3.8], [2.62, 2.50, 1.9, 1.35, 1.0]); m2 = lambda i, j, z, y: ('rubber', '#ffffff') if j == 0 else 'dglass' if (j > 2 and z < 3.62 and j < 5) else (CP, '#6d8f98')
loft(m, Zt, lambda z: [(tw(z) * .96, .34), (tw(z), .62), (tw(z), .98), (tw(z) * .95, max(1.0, TH(z) - .12)), (tw(z) * .86, float(TH(z))), (0, float(TH(z)) + .03)], m2, 40); m.b2((-1.1, .42, -3.7), (1.1, .84, 3.3), 'rubber', b=.02); strip(m, [(x, .84, 3.81) for x in np.linspace(-.9, .9, 5)], .05, .02, 'white')
for z in (2.6, -1.9, -2.95): [wheel(m, s * 1.12, z, .44, .30, '#8d9294') if LO else heavy(m, s * 1.12, z, .44, .30) for s in (-1, 1)]
m.b2((-1.1, .9, -3.80), (1.1, 1.9, -3.72), 'rubber', b=0)
for i in range(6 if LO else 9): y = 1.95 + i * .108 * (9 / (6 if LO else 9)); m.box((0, y, -3.775), (2.2, .10, .03), 'metal', '#a4a9a8', .008)
for i in range(7): s_ = r(.22, .5); m.box((r(-.8, .8), .92 + s_ / 2, r(-3.70, -3.5)), (s_, s_ * .8, .3), 'wood', '#e0b888', .01, (0, r(-.1, .1), 0))
if not LO:
    for s in (-1, 1):
        lamps(m, s * .74, .66, 3.80, 1, .34, .15); m.tube([(s * 1.20, 2.15, 3.0), (s * 1.42, 2.13, 3.16), (s * 1.45, 1.95, 3.18)], .020, 8, 'rubber', '#777777'); m.box((s * 1.45, 1.70, 3.18), (.20, .44, .12), 'rubber', '#777777', .035, seg=2); m.box((s * 1.45, 1.71, 3.118), (.16, .36, .008), 'chrome', '#c8ccd0', .002)
        for z in (2.44, 3.12): m.strut((s * (tw(z) + .002), .50, z), (s * (tw(z) * .975 + .002), 1.40, z), .007, .007, 'rubber', '#3a3a3a')
        Q = [(2.46, 1.42), (3.34, 1.42), (3.10, 1.72), (2.86, 2.02), (2.62, 2.20), (2.46, 2.24)]; sx = lambda z, y, o: s * (tw(z) * (1 - .05 * np.clip((y - .98) / (float(TH(z)) - 1.10), 0, 1)) + o); f = list(range(6)); f = f[::-1] if s > 0 else f
        m.add([(sx(z, y, .004), y, z) for z, y in Q], [f], 'dglass'); m.tube([(sx(z, y, .004), y, z) for z, y in Q + Q[:1]], .012, 6, 'rubber', '#777777')
        m.box((s * (tw(3.0) + .008), 1.02, 2.62), (.02, .035, .17), 'rubber', '#555555', .006); m.b2((s * 1.10 - .14, .30, 2.42 + .62), (s * 1.10 + .14, .36, 2.42 + .95), 'metal', '#777b7c', .01)
        m.b2((s * 1.20 - .02, .48, -1.35), (s * 1.20 + .02, .78, 1.75), 'metal', '#8a8e90', .01); [m.strut((s * 1.22, y, -1.35), (s * 1.22, y, 1.75), .012, .03, 'metal', '#9a9ea0') for y in (.54, .72)]
        for z in (-3.5, -.4, 2.1): m.sw((s * 1.298, .86, z), (.012, .03, .075), 'amber', 'lamp')
    m.box((0, .44, 3.82), (2.0, .24, .10), 'rubber', '#9a9a96', .035, seg=2); m.b2((-.26, .56, 3.862), (.26, .68, 3.872), 'rubber', '#666666', .004); m.quad((0, .62, 3.876), .33, .08, 'decal', 't_auto'); m.box((0, .56, -3.84), (2.3, .12, .09), 'metal', '#a8482e', .015)
strip(m, [(x, .70, -3.80) for x in (-1.1, -.6)], .10, .03, 'red'); strip(m, [(x, .70, -3.80) for x in (.6, 1.1)], .10, .03, 'red')
if __name__ == '__main__':
    for m in L: m.bake(30, 1.2, 0.)
    write_glb(f'{MODELS}/city_vehicles.glb.bin', L)
