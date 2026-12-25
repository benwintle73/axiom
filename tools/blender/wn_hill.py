# Carrow Hill: garden walls with railings, wooden houses nobody comes home to, bare trees, benches, posts, a track that sleds have worn. Run as said in wn_okit.py
from wn_okit import *
SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'wn_street.py')).read(); SRC = SRC[SRC.index('import types'):SRC.index('# ================ streetcar')]; exec(SRC)  # car, van, bench, post, scanp as in the street
HA, HB, HC, HD = [Mesh(f'l_{k}') for k in 'abcd']; r = np.random.default_rng(31); part = lambda z: HA if z > -228 else HB if z > -263 else HC if z > -297 else HD
for i, (x, z) in enumerate(LAY['POSTS2']): post(part(z), x, z, i + 6, 5.6, (i + 6) % 3 == 1)
kc = 0
for b in boxes('car10'):
    if b['z'] < -190: car(part(b['z']), b, ('#8a8574', '#34485a')[kc % 2], ('car0', 'car1')[kc % 2], 20 + kc); kc += 1
for i, b in enumerate(b for b in boxes('van10') if -329 < b['z'] < -190): snowed(part(b['z']), van(('#7a7f7c', '#6a3a2c', '#46564a')[i], ('s_laun', 'parcel', 's_flor')[i], i), (b['x'], b['z']), b['yaw'], 1.0, 2.6, .30, 30 + i, .10, .6, .2, .8, .6)
for i, b in enumerate(b for b in boxes('bench10') if b['z'] < -190): bench(part(b['z']), b['x'], b['z'], b['yaw'] + (np.pi if b['x'] > hillx(b['z']) else 0), 40 + i)
for b in boxes('hwall'):  # low walls round what was planted: brick, a stone lid, snow
    if b['z'] < -329: continue
    Q = Mesh('w'); M = part(b['z']); h, w, t = b['hy'] * 2 - .34, b['hx'], b['hz']; Q.b2((-w, -.7, -t + .05), (w, h - .1, t - .05), 'brick', '#dcc6bc', .02); Q.b2((-w - .04, h - .1, -t - .02), (w + .04, h + .04, t + .02), 'stone', '#ddd5c6', .03); cap(Q, -w - .04, w + .04, -t - .02, t + .02, lambda x, z: np.zeros_like(x) + h + .03, .30, step=.24, seed=int(b['x'])); y = float(gy(b['x'], b['z'])); M.merge(Q, (b['x'], y, b['z']), b['yaw']); skirt(M, rect(b['x'], b['z'], w, t, b['yaw']), .7, .40, int(b['x']))
# garden walls: rubble with a coping, iron on it, piers where one length meets the next, a gate at every house
GW = [b for b in boxes('gardenWall')]; IR = '#26292a'
def gwall(M, b, seed, gate):
    Q = Mesh('g'); L_, t = b['hz'], .30; s = 1 if b['x'] < hillx(b['z']) else -1; cy, sy = math.cos(b['yaw']), math.sin(b['yaw']); wpt = lambda u, v: (b['x'] + u * cy + v * sy, b['z'] - u * sy + v * cy); g = lambda v: float(road(0) * 0 + np.interp(v, [-L_, L_], [EZ(wpt(0, -L_)[1]), EZ(wpt(0, L_)[1])])); m = 6 if not LO else 2; V = np.linspace(-L_, L_, m + 1); h = 1.05
    for a, c in zip(V[:-1], V[1:]):
        for sd in (1, -1): x = sd * t * .82; o = [(x, g(a) - 1.4, a), (x, g(c) - 1.4, c), (x, g(c) + h, c), (x, g(a) + h, a)]; o = o[::-1] if sd > 0 else o; UV = [(p[2] / 2.4, p[1] / 2.4) for p in o]; Q.add(o, [[0, 1, 2, 3]], 'stone', '#b9b0a2', uv=[UV])
        P = [(sx * (t + .04), g(z) + h + e, z) for z in (a, c) for e in (0, .12) for sx in (-1, 1)]; Q.add(P, [[0, 2, 3, 1], [5, 7, 6, 4], [2, 6, 7, 3], [0, 4, 6, 2], [1, 3, 7, 5]], 'stone', '#cfc7b8', ang=20)
    n = 12 if not LO else 4; Z = np.linspace(-L_, L_, n + 1); prof = [(-t - .06, .0), (-t - .02, .16), (-.10, .27), (.12, .24), (t + .03, .11), (t + .07, -.02)] if not LO else [(-t - .05, 0), (0, .26), (t + .06, 0)]; grid(Q, [[(x, g(z) + h + .115 + k * (.7 + .6 * float(fb(z + seed * 5.1, x * 2))), z) for z in Z] for x, k in prof], 'snow', SNW, (0, 1, 0), ang=80)
    for z in (-L_ + .02, L_ - .02):  # half piers; two walls make one
        y = g(z); Q.b2((-.36, y - 1.4, z - .30), (.36, y + 1.52, z + .30), 'stone', '#c9c0b0', .03); Q.b2((-.44, y + 1.52, z - .38), (.44, y + 1.68, z + .38), 'stone', '#d6cebf', .03); z < 0 and flatcap(Q, -.44, .44, z - .38, z + .38, y + 1.67, .22, step=.22, seed=seed)
    H2 = .62; [Q.strut((0, g(-L_) + h + .1 + e, -L_), (0, g(L_) + h + .1 + e, L_), .025, .012, 'paint', IR) for e in (.10, H2)]; nb = int(2 * L_ / (.17 if not LO else .9))
    for z in np.linspace(-L_ + .4, L_ - .4, nb): (LO or r.random() > .05) and Q.strut((0, g(z) + h + .08, z), (0, g(z) + h + H2 + .24, z), .016 if not LO else .03, .016 if not LO else .03, 'paint', IR)
    grid(Q, [[(x, g(z) + h + .1 + H2 + e, z) for z in np.linspace(-L_, L_, 9 if not LO else 2)] for x, e in ((-.022, .0), (0, .04), (.022, .0))], 'snow', SNW, (0, 1, 0), ang=80) if not LO else None
    if gate:  # iron gate in the wall, its steps inside, the drift across it that nobody has cleared
        x = s * (t + .02); y = g(0); Q.b2((-t - .07, y - .6, -.72), (t + .07, y + h + .5, .72), 'paint', '#1a1c1d', 0) if 0 else None
    k = 9 if not LO else 4
    for sd, w, hh in ((s, 1.5, .85), (-s, 1.1, .6)):  # drifts, higher where the wind drops them
        G = []
        for q, u in ((.0, 1.), (.22, .84), (.52, .42), (1., .02)): G.append([(lambda px, pz, f: (px, float(gy(px, pz)) + hh * u * f - (.05 if q == 1. else 0), pz))(*wpt(sd * (t * .8 + q * w * (.7 + .6 * float(fb(z * .4 + seed, sd)))), z), .35 + 1.0 * float(fb(z * .33 + b['z'], sd * 3.))) for z in np.linspace(-L_, L_, k)])
        grid(M, G, 'osnow', SNW, (0, 1, 0), ang=80)
    M.merge(Q, (b['x'], 0, b['z']), b['yaw'])
EZ_ = {}
def EZ(z): return float(np.mean([gy(hillx(z) + s * 13.4, z) for s in (-1, 1)])) * 0 + slope_(z)
def slope_(z): return float(np.interp(-z, ZS, YS))
ZS = -np.array([b['z'] for b in GW[::2]]); YS = np.array([b['y'] - b['hy'] if 'hy' in b else b['y'] - .9 for b in GW[::2]]) + .3
for i, b in enumerate(GW): b['z'] > -329.9 and gwall(part(b['z']), b, i, i % 4 == 1)
# wooden houses behind the walls: up a few steps, snow on every ledge, their windows black
HOUSE = {}
def home(k):
    if k in HOUSE: return HOUSE[k]
    R = glb('sb_houses', k); Q = Mesh(k)
    for m, (P, N, U, C) in R.items():
        if m in ('card', 'leafs'): continue
        if m == 'win': a = NPANE['frost1']; lo, hi = P.reshape(-1, 3).min(0), P.reshape(-1, 3).max(0); [Q.parts.setdefault('pane', []).append((P[i], N[i], np.array([[a[0] + .02 + .1 * ((v[0] + v[2]) % 1), a[1] + (a[3] - a[1]) * (v[1] / 1.5 % 1)] for v in P[i]]), np.ones(3) * .62, P[i].mean(0), 1.)) for i in range(len(P))]; continue
        lay_(Q, {m: (P, N, U, C)}, (0, 0, 0), to=dict(bark='wood', board='oclap', shingle='paint', concrete='stone'), tint=dict(bark=.6, board=.9, shingle=.6))
    if 'board' in R:  # black inside, and a footing that goes down into the hill
        V = R['board'][0].reshape(-1, 3); lo, hi = V.min(0), V.max(0); A = tri_(Q).reshape(-1, 3); a, b = A.min(0), A.max(0); Q.b2((lo[0] + .3, .1, lo[2] + .3), (hi[0] - .3, lo[1] + (hi[1] - lo[1]) * .62, hi[2] - .3), 'paint', '#0b0d0f', 0); Q.b2((lo[0] - .02, -4., lo[2] - .02), (hi[0] + .02, .25, hi[2] + .02), 'stone', '#a39a8a', 0); Q.b2((a[0] + .35, -4., a[2] + .35), (b[0] - .35, .02, b[2] - .35), 'stone', '#8d8578', 0)
    if LO: n0 = sum(map(len, Q.parts.values())); [Q.parts.__setitem__(m, [t for t in Q.parts[m] if np.linalg.norm(t[0] - t[0][[1, 2, 0]], axis=1).max() > 1.1]) for m in ('paint', 'metal') if m in Q.parts]; print('house', k, n0, sum(map(len, Q.parts.values())))
    HOUSE[k] = Q; return Q
KS = ['A1', 'W1', 'B1', 'marrin', 'A2', 'B2']; TINT = ('#c9cdc6', '#b9a892', '#8f9ea6', '#d6ceb8', '#a4ada0', '#b8958a'); i = 0; HX = []
for s in (-1, 1):
    z = -211 if s < 0 else -214
    while z > -322:
        k = KS[(i * 5 + (s > 0) * 2) % 6]; Q = Mesh('h'); Q.merge(home(k)); 
        if 'oclap' in Q.parts: c = np.sqrt(srgb(TINT[i % 6])); Q.parts['oclap'] = [(a[0], a[1], a[2], np.array(a[3]) * c, a[4], a[5]) for a in Q.parts['oclap']]
        xx = hillx(z) + s * (24.5 + 2 * float(fb(i, 2.))); y = float(np.mean([gy(xx + a * 4, z + c_ * 5) for a in (-1, 1) for c_ in (-1, 1)])) - .25 + (.5); yaw = -s * P2 + math.atan((hillx(z - 5) - hillx(z + 5)) / -10) * 0; yaw = P2 if s < 0 else -P2; yaw += .06 * math.sin(i * 2.1); M = part(z); M.merge(Q, (xx, y, z), yaw)
        blanket(M, Q, .34, .42 if not LO else .55, 2.0, .15, seed=i, at=(xx, y, z), yaw=yaw, brk=.9); V = tri_(Q).reshape(-1, 3); lo, hi = V.min(0), V.max(0); C_ = [(xx + a * math.cos(yaw) + c_ * math.sin(yaw), z - a * math.sin(yaw) + c_ * math.cos(yaw)) for a, c_ in ((lo[0], lo[2]), (hi[0], lo[2]), (hi[0], hi[2]), (lo[0], hi[2]))]; skirt(M, C_, 1.8, .9, i, 1.2); HX.append((xx, z)); i += 1; z -= 18.5 + 2.5 * float(fb(i * 1.7, 5.))
print('houses', len(HX))
# steps from gate to porch: a line of posts and rail that stand out of the snow
for j, (x, z) in enumerate(HX):
    M = part(z); s = 1 if x < hillx(z) else -1; xa, xb = hillx(z) - s * 14.6, x + s * 6.4
    for e in (-.8, .8):
        P = [(a, float(gy(a, z + e)) + .62, z + e) for a in np.linspace(xa, xb, 4)]; M.tube(P, .022, 5, 'paint', IR); M.tube([(p[0], p[1] + .03, p[2]) for p in P], .024, 4, 'snow', SNW); [M.cyl((p[0], p[1] - .9, p[2]), p, .018, 5, 'paint', IR) for p in P]
# trees along both pavements' walls and in the gardens
n = 0
for z in np.arange(-206, -326, -11.4):
    for s in (-1, 1):
        zz = z + (4 if s > 0 else 0) + 2 * float(fb(z, s)); x = hillx(zz) + s * (15.6 + 1.6 * float(fb(z * .7, s * 2.))); tree(part(zz), (x, float(gy(x, zz)) - .3, zz), 7.5 + 3.5 * float(fb(z * 1.3, s * 5.)), 100 + n); n += 1
for x, z in ((26, -196), (64, -197), (20, -233), (65, -243), (15, -262), (66, -272), (17, -292), (71, -300)): tree(part(z), (x, float(gy(x, z)) - .3, z), 10.5, 300 + int(x))
# wire along the west posts; a kite in it
W_ = [(x - .42, float(gy(x, z)) + 4.6, z) for x, z in LAY['POSTS2'] if x < hillx(z)]
for a, b in zip(W_[:-1], W_[1:]): M = part((a[2] + b[2]) / 2); M.hang(a, b, .7, .010 if not LO else .014, 9 if not LO else 4, mat='paint', tint='#1b1d1f', seg=4); M.hang(np.array(a) + (0, .013, 0), np.array(b) + (0, .013, 0), .7, .013, 9 if not LO else 4, mat='snow', tint=SNW, seg=4)
for x, z, a in ((38.2, -262.5, .3), (51.6, -208.6, 3.), (45.6, -299.8, 2.8)): scanp(part(z), 'fire_hydrant', x, z, a, 1200, only='fire_hydrant_aged|cap_01_aged|cap_02_aged|cap_03_aged', sink=.05, snow=.08) if 0 else None
# the sled track: two grooves with thrown edges, wandering down the middle; a second one beside it here and there
def track(off, z0, z1, seed):
    Z = np.arange(z0, z1, -.7 if not LO else -2.2); cx = lambda z: hillx(z) + off + .55 * math.sin(z * .09 + seed) + .25 * math.sin(z * .23)
    for s in (-1, 1):
        for a in range(0, len(Z) - 1, 24 if not LO else 8):
            zz = Z[a:a + (25 if not LO else 9)]; 
            if len(zz) < 2: continue
            f = lambda q, h: [(cx(z) + s * .32 + q, float(gy(cx(z) + s * .32 + q, z)) + h * (.6 + .8 * float(fb(z * 1.1, q * 9 + s + seed))) - .05 * float(SM(.50, .62, fb(z * .16 + seed * 2, 6.6))), z) for z in zz]
            M = part(float(zz.mean())); grid(M, [f(-.17, -.02), f(-.09, .030), f(-.035, .004)], 'osnow', SNW, (0, 1, 0), ang=60); grid(M, [f(-.035, .004), f(.035, .004)], 'osnow', '#c6ced8', (0, 1, 0), ang=60); grid(M, [f(.035, .004), f(.09, .030), f(.17, -.02)], 'osnow', SNW, (0, 1, 0), ang=60)
track(0, -108, -329, 1.); track(1.5, -205, -286, 4.)
S = [HA, HB, HC, HD]
for M in S: M.bake(12 if not LO else 6, 1.6, None, .34)
out('hill', S, cell=.11)
