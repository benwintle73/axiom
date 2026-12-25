"""One person, dressed twice: a young woman in a big cable-knit jersey, jeans and gray socks, and the same in a duffle coat.  python folk10_cast.py juno [clay]   -> FOLK_WORK/juno.blend
Parts named c_* are the coat, cr_* its toggles done up right, co_* the same one hole out; folk10_bake.py makes three people of them
Then  python folk10_bake.py out juno ; python folk10_bake.py ship out ; node folk10_pack.mjs out folk10"""
import sys; from folk8_cast import *
WL = (.270, .080, .050); WL2 = (.235, .068, .043)
def locks(P, L, off=(.012, .018, .012), n=13, nu=9, seed=5):
    """hair cut with kitchen scissors: every lock starts on the scalp, lies on whatever is under it and ends blunt. A lock is an open strip, bowed like a tile; the light one takes every fourth of its rows and columns. L: rows (angle round the head, 0 = front; height it starts at, 0 brow .. 1 crown; height it ends at, metres; width; drift; lift)"""
    j = P.j; e = (j['eyeL'] + j['eyeR']) / 2; h = j['head']; top = j['crown'][2]; c = np.array([0, h[1] + .002, e[2] + .035]); o = []; lo = []; rng = np.random.default_rng(seed)
    def sdf(p): return P.q(p).head
    def out(p, d):
        for _ in range(4):
            k = sdf(p); g = np.stack([(sdf(p + np.eye(3)[i] * .003) - k) / .003 for i in range(3)], 1); g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), .3); p = p + g * np.clip(d - k, 0, .03)[:, None]
        return p, g
    for an, z0, z1, w, dr, lf in L:
        a = math.radians(an); s = np.linspace(0, 1, n); z = e[2] + .02 + z0 * (top - e[2] - .016); zz = z + (z1 - z) * s; ring = np.sqrt(np.clip(1 - ((zz - c[2]) / (top - c[2] + .004)) ** 2, .02, 1)); ring = np.maximum.accumulate(ring); aa = a + dr * s ** 1.4; p = np.stack([c[0] + np.sin(aa) * ring * .072, c[1] + np.cos(aa) * ring * .094, zz], 1)
        d = np.interp(s, [0, .5, 1], off) + lf * s ** 2; p, g = out(p, d)
        for _ in range(5): p[1:-1] = p[1:-1] * .5 + (p[:-2] + p[2:]) * .25
        t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); r = p - c; r[:, 2] *= .25; r -= t * (r * t).sum(1, keepdims=True); r /= np.linalg.norm(r, axis=1, keepdims=True); x = np.cross(r, t); ww = w * np.interp(s, [0, .3, .7, 1], [.55, 1, .95, .55]); th = np.interp(s, [0, .25, .8, 1], [.002, .0062, .0054, .0020]); k = np.linspace(-1, 1, nu); rd = rng.uniform(-1, 1, nu) * .0011; rd[[0, -1]] = 0; cut = rng.uniform(-.006, .006); v = np.stack([p + x * (q * ww)[:, None] + r * ((1 - q * q * 1.35) * th + rd[i] * np.minimum(1, s * 6))[:, None] + t * (s ** 8 * cut * q)[:, None] for i, q in enumerate(k)], 1).reshape(-1, 3)
        f = [(i * nu + k_, (i + 1) * nu + k_, (i + 1) * nu + k_ + 1, i * nu + k_ + 1) for i in range(n - 1) for k_ in range(nu - 1)]; o.append((v, f)); ri = range(0, n, 4); ci = range(0, nu, 4); lo.append((v[[i * nu + c_ for i in ri for c_ in ci]], [(i * 3 + c_, i * 3 + c_ + 3, i * 3 + c_ + 4, i * 3 + c_ + 1) for i in range(len(ri) - 1) for c_ in range(2)]))
    return join(*o), join(*lo)

def juno():
    P, j, Z, nk, y0, e, el, hd = base('juno', age=.425, gender=0, weight=.27, muscle=.32, height=.50, race=dict(caucasian=.5, asian=.5), fingers=([24, 24, 30, 34, 38], [22, 22, 28, 34, 38]), tall=1.045, face={'head/head-oval': .30, 'head/head-invertedtriangular': .40, 'head/head-fat-decr': .40, 'head/head-scale-horiz-decr': .22, **lr('cheek/%s-cheek-volume-decr', .15), **lr('cheek/%s-cheek-bones-incr', .40), 'chin/chin-width-decr': .55, 'chin/chin-height-decr': .30, 'chin/chin-bones-decr': .35, 'nose/nose-width2-decr': .35, 'nose/nose-scale-vert-decr': .25, 'nose/nose-volume-decr': .25, 'mouth/mouth-lowerlip-volume-incr': .45, 'mouth/mouth-upperlip-volume-incr': .40, **lr('eyes/%s-eye-bag-incr', .12), **LR('eyebrows-%s-down', .12), **lr('eyes/%s-eye-scale-incr', .45), **lr('eyes/%s-eye-height2-incr', .08)})
    SK = (.68, .455, .345); HC = (.017, .0145, .0155)
    q = P.v[:13380]; q = q[(np.abs(q[:, 0]) < .002) & (q[:, 1] > j['eyeR'][1] + .005)]; zs = np.arange(j['jaw'][2] + .010, j['eyeR'][2] - .035, .001); pr = np.array([q[np.abs(q[:, 2] - z) < .0022][:, 1].max() if (np.abs(q[:, 2] - z) < .0022).any() else np.nan for z in zs]); lo = [i for i in range(2, len(zs) - 2) if pr[i] == np.nanmin(pr[i - 2:i + 3]) and pr[i] < max(pr[i - 2], pr[i + 2]) - .0002]; j['mouth'] = np.array([0, np.nanmax(pr[:len(zs) // 2]) - .022, zs[lo[0]] + .0013])  # where the lips meet
    rng = np.random.default_rng(11); m = j['mouth']; an = j['footR']; kn = j['shinR']
    DN = ('denim', (.085, .125, .195), dict(worn=[[abs(float(kn[0])), float(kn[1]) + .05, float(kn[2]) + .02, .07]])); 
    t = P.garment('trousers', lambda q: smin(smin(q.legs - .008, q.torso - .009, k=.03), seg(Q0(q), kn, an + [0, -.005, .02], .058, .055), k=.03), lambda q: np.minimum(q.z - .070, Z + .10 - q.z), DN, 800, dict(grow=.05, bend=.6, stiff=17, frames=26, pin=lambda q: sm(q.z, Z + .05, Z + .09)), bones=['hips', 'spine', 'thighL', 'thighR', 'shinL', 'shinR'], tex=1.05)
    tv, tf = t['v'], t['f']; lo_ = lambda x, z: tv[(tv[:, 0] > 0) & (np.abs(tv[:, 2] - z) < .012)]; rg = []  # the leg turned up once, by hand
    for z, o in ((.070, .0015), (.072, .0085), (.088, .0105), (.106, .0095), (.111, .0060), (.108, .0005)):
        q = lo_(0, max(z, .088)); cc = (q[:, :2].min(0) + q[:, :2].max(0)) / 2; aa = np.arctan2(q[:, 0] - cc[0], q[:, 1] - cc[1]); rr = np.hypot(q[:, 0] - cc[0], q[:, 1] - cc[1]); R0 = []
        for A in np.linspace(0, 2 * math.pi, 26, endpoint=False): w = np.exp(-(((aa - A + math.pi) % (2 * math.pi) - math.pi) / .22) ** 2); R0.append((w * rr).sum() / w.sum() + o + .0012 * math.sin(A * 3 + z * 90))
        rg += [[cc[0] + math.sin(A) * R1, cc[1] + math.cos(A) * R1, z + .004 * math.sin(A * 2 + 1)] for A, R1 in zip(np.linspace(0, 2 * math.pi, 26, endpoint=False), R0)]
    f = [(i * 26 + k, i * 26 + (k + 1) % 26, (i + 1) * 26 + (k + 1) % 26, (i + 1) * 26 + k) for i in range(5) for k in range(26)]; v, f = join((np.array(rg), f), mirror((np.array(rg), f))); P.hard('turnups', v, f, side(P, 'shin'), ('denim', (.27, .33, .39)), 190, sub=1, sharp=80, tex=1.)
    # socks: one skin round all five toes, short of the top of a jeans leg; the right one has let a toe out
    tp = np.array(j['toeR'], float); bt = P.v[:13380][(P.W[:13380, I['footR']] > .6) & (P.v[:13380, 0] < tp[0] + .0)]; toe = bt[bt[:, 1].argmax()] + [.002, -.010, 0]
    def sk(q): return smin(q.feet - .0055, np.maximum(q.legs - .0065, q.z - .26), k=.02) - .0016 * np.sin(q.z * 330 + q.x * 60) * sm(q.z, .045, .075)
    v, f = P.shell(sk, lambda q: np.minimum(.21 - q.z, np.sqrt((q.x - toe[0]) ** 2 + (q.y - toe[1] - .012) ** 2 + ((q.z - toe[2] - .003) * 1.1) ** 2) - .0155), relax=5); v[:, 2] = np.maximum(v[:, 2], .0015); P.part('socks', v, f, P.wt(v, ['shinL', 'shinR', 'footL', 'footR'], smooth=4, f=f), ('knit', (.265, .27, .28), dict(rib=1, n=40, h=.0050, leg=[[*map(float, an)], [*map(float, kn)]])), 560, thick=.003, tex=1.1)
    w_ = P.W[:13380, I['footR']]; vv, ff, W, u = cut_body(P, lambda q: np.where(w_ > .5, .030 - np.sqrt((q.x - toe[0]) ** 2 + (q.y - toe[1]) ** 2 + (q.z - toe[2]) ** 2), -1)); P.part('toe', vv, ff, W, ('hand', SK, dict(tips=[list(map(float, toe + [0, .01, 0]))], tip=None, glove=False, kind='skin')), 90, sub=1, tex=1.4)
    # the jersey: two sizes too big, held in by its own rib
    ax = dict(n=112, na=36, h=.0088, arms=[[*map(float, j['uarmR'])], [*map(float, el)], [*map(float, hd)]], cy=float(y0)); K = ('knit', WL, dict(cable=1, **ax)); RB = ('knit', WL2, dict(rib=1, n=112, na=36, h=.0085, arms=ax['arms'], cy=ax['cy'])); H = -.115
    c = coat(P, 'jersey', K, 2000, off=.025, arm=.021, sleeve=(.055, .041), wrist=.88, hem=Z + H, flare=((H - .01, .160, .130), (-.05, .188, .157), (.05, .185, .154), (.17, .170, .146)), grow=.06, bend=1.7, stiff=19, frames=40, neck=nk + .022, collar=.058, cinch=H + .022, tex=1.3, extra=lambda q, r: r + np.where(np.abs(q.x) < .235, .017 * (1 - sm(q.z, Z + H + .055, Z + H + .105)), 0))
    band(P, c, Z + H + .034, .036, 'hem', RB, 260, off=.003, thick=.006); cuffs(P, c, .70, .88, el, hd, RB, tris=300)
    ny = j['neck'][1]  # the roll: a tube of rib turned down over itself, following the neck
    def roll(q):
        t = np.arctan2(q.x, q.y - ny); z = q.z - nk - .010 + (q.y - ny) * .42 + .005 * np.sin(t * 2 + .6) + .003 * np.sin(t * 5 + 1); low = np.maximum(0, .012 - z); d = q.head - .021 - low * (.42 + .30 * np.cos(t)) - .0028 * np.sin(t * 7 + z * 60) * sm(low, 0, .04) - .0016 * np.sin(t * 11 - z * 90)
        a, b = np.abs(d) - .0055, np.abs(z + .006) - .036; r = np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - .0065; return r
    v, f = P.shell(roll, None, 5); W = np.zeros((len(v), NB)); k = sm(v[:, 2], nk - .03, nk + .06); W[:, I['neck']] = .35 + .35 * k; W[:, I['head']] = .22 * k; W[:, I['chest']] = 1 - W.sum(1); P.part('roll', v, f, W, ('knit', WL2, dict(rib=1, n=52, h=.0085, cy=float(ny))), 420, tex=1.2)
    # a handset with a broken face, on a string
    p, n, w = near(c, .012, nk - .245); n = n / np.linalg.norm(n); up = np.array([.10, 0, 1.]); up = up - n * (up @ n); up /= np.linalg.norm(up); xx = np.cross(n, up); R_ = np.stack([xx, n, up], 1); o = p + n * .013; tr = lambda q: np.asarray(q, float) @ R_.T + o
    P.hard('phone', tr(box((0, 0, 0), (.0355, .0045, .0740))[0]), box((0, 0, 0), (1, 1, 1))[1], 'chest', ('plastic', (.050, .052, .058)), 110, bevel=.0036, tex=1.3); g = [(-.032, .0049, -.069), (.032, .0049, -.069), (.032, .0049, .069), (-.032, .0049, .069)]; P.hard('screen', tr(g + [(a, .0040, b) for a, _, b in g]), [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], 'chest', ('cracked', (.012, .015, .020), dict(at=[*map(float, tr((.012, .005, .034)))], x=[*map(float, xx)], up=[*map(float, up)])), 12, tex=1.6)
    q0 = tr((0, .002, .082)); path = lambda s, xs: [near(c, s * x, z)[0] + near(c, s * x, z)[1] * d for x, z, d in zip(xs, np.linspace(nk - .150, nk - .030, 7), (.004, .004, .004, .004, .003, -.004, -.014))]
    P.hard('string', *join(tube([q0, *path(1, (.020, .032, .043, .052, .060, .066, .070))], .0019, 4, 13), tube([q0, *path(-1, (.012, .026, .038, .049, .058, .065, .070))], .0019, 4, 13), tube([tr((-.006, .0, .071)), q0, tr((.006, .0, .071))], .0019, 4, 3)), 'chest', ('cloth', (.60, .55, .42)), 190, tex=.8)
    face(P, 2800, SK, old=.04, brow=(.020, .016, .016), lips=(.47, .215, .19), flush=.85, iris=(.050, .028, .017), hair=HC, tex=3.6)
    # a cap for cover, then the locks
    h = j['head']; hairdo(P, HC, off=.0125, extra=lambda q, d: d, keep=lambda q: np.where(q.y > e[1] - .062, q.z - e[2] - .066 + np.abs(q.x) * .30, np.minimum(q.z - m[2] - .034 + np.maximum(0, e[1] - .10 - q.y) * .1, .1)), tris=300, wave=.0012)
    L = []
    for i in range(13): a = -56 + 112 * i / 12; L.append((a + rng.uniform(-3, 3), .86, e[2] + (.026, .034, .021, .038, .029, .018, .035, .024, .040, .026, .030, .018, .012)[i] - .012 * (abs(a) / 56) ** 2, .0105 + rng.uniform(0, .004), .10 + rng.uniform(-.10, .10), .003 + rng.uniform(0, .004)))
    for r_, (z0, w0, k) in enumerate(((.95, .0135, 30), (.70, .0125, 30), (.42, .012, 26))):
        for i in range(k):
            a = 50 + 260 * i / (k - 1) + rng.uniform(-3, 3); b = abs((a + 180) % 360 - 180); fr = 1 - min(1, max(0, (b - 50) / 40)); L.append((a, z0 - .1 * rng.random(), m[2] + (.034, .010, -.008)[r_] + .006 * sm(b, 110, 180) + rng.uniform(-.018, .018) + fr * .010, w0 + rng.uniform(-.002, .004), rng.uniform(-.16, .16), .004 * r_ + rng.uniform(0, .010)))
    for i in range(9): L.append((i * 40 + rng.uniform(-12, 12), 1.0, e[2] + rng.uniform(.028, .055), .013, rng.uniform(-.5, .5), .004 + rng.uniform(0, .004)))
    (v, f), (lv, lf) = locks(P, L); one = lambda v: (lambda W: W)(np.eye(NB)[np.full(len(v), I['head'])]); P.part('locks', v, f, one(v), ('hair', HC, dict(strip=[13, 9])), 10 ** 6, sub=0, tex=1.25); q = P.parts[-1]; o = obj(lv, lf, 'locks_lo'); P.setw(o, one(lv)); apply(o, 'TRIANGULATE'); o.data.shade_smooth(); o.hide_render = True; D.objects.remove(q['lo']); o.name = 'locks_lo'; q['lo'] = o; log('locks', len(o.data.polygons))
    hands(P, 900, skin=SK, tex=1.7, up=-.45); duffle(P, c); return P
def duffle(P, jersey):
    """navy wool, a size too large: hood down, four toggles, two pockets"""
    j = P.j; Z, nk, y0, ny = j['hips'][2], j['neck'][2], j['hips'][1], j['neck'][1]; el, hd = j['farmR'], j['knkR']; N = ('wool', (.026, .036, .072), dict(duffle=1)); H = -.235; WD = ('wood', (.33, .185, .085)); CD = ('cloth', (.42, .33, .20)); LE = ('leather', (.115, .060, .032))
    for o in [o for o in P.col if o.name.startswith('jersey')]: P.col.remove(o); D.objects.remove(o)
    def lap(p, W, top, full, fr):  # the thigh takes the cloth lower down than the hip does, and least of all in the middle
        W = W.copy(); up = fr * sm(p[:, 2], Z - .13, Z + .02)[:, None] * .85
        for b in ('thighL', 'thighR'): W[:, 0] += (W[:, ALL.index(b)] * up[:, 0]); W[:, ALL.index(b)] *= 1 - up[:, 0]
        return Person.skirt(P, p, W, top - .06 * fr[:, 0], full - .02 * fr[:, 0], leg=fr * (.45 + .55 * sm(np.abs(p[:, 0]), .008, .055))[:, None])
    front_ = lambda p: (1 - sm(np.abs(np.degrees(np.arctan2(p[:, 0], p[:, 1] - y0))), 78, 122))[:, None]; P.skirt = lambda p, W, top, full: lap(p, W, top, full, front_(p))  # in front the wool lies on her thighs when she sits
    c = coat(P, 'c_coat', N, 1950, off=.037, arm=.031, sleeve=(.060, .052), wrist=.86, hem=Z + H, flare=((H - .02, .222, .188), (-.10, .212, .178), (.05, .202, .170), (.17, .192, .162)), grow=.035, bend=3.2, stiff=26, frames=40, neck=nk + .012, collar=.072, thick=.009, tex=.72)
    P.patch(c, 'c_edge', lambda q: np.where(q.y > y0, np.minimum(np.minimum(q.x + .016, .052 - q.x), np.minimum(q.z - Z - H - .004, nk - .010 - q.z)), -.05), N, 130, off=.0045, thick=.005, tex=.72)
    P.patch(c, 'c_yoke', lambda q: np.minimum(q.z - nk + .105 + .018 * np.abs(np.sin(q.x * 9)) - .02 * (q.y < ny), np.where(np.abs(q.x) < .175, .05, -.05)) * np.where(np.abs(q.x) < .105, np.where(q.z > nk - .012, -1, 1), 1), N, 260, off=.0045, thick=.004, tex=.72)
    for s in (-1, 1):
        a, b = sorted((s * .070, s * .180)); P.patch(c, f'c_pk{s}', lambda q, a=a, b=b: np.where(q.y > y0 - .03, np.minimum(np.minimum(q.x - a, b - q.x), np.minimum(q.z - Z + .185, Z - .035 - q.z)), -.05), N, 90, off=.006, thick=.005, tex=.72); P.patch(c, f'c_fl{s}', lambda q, a=a, b=b: np.where(q.y > y0 - .03, np.minimum(np.minimum(q.x - a + .005, b + .005 - q.x), np.minimum(q.z - Z + .075, Z - .025 - q.z)), -.05), N, 70, off=.013, thick=.007, tex=.72)
    cuffs(P, c, .76, .81, el, hd, N, tris=110); P.parts[-1]['name'] = 'c_tab'
    # the hood lying on her back: up from the neck seam, over, and down
    nt, ns = 44, 15; T = np.linspace(-math.pi * .93, math.pi * .93, nt); v = []
    for t in T:
        bk = sm(math.cos(t) * .5 + .5, .15, .95); a = t + math.pi; L = .030 + .150 * bk ** 1.3; up = .030 + .010 * bk; wd = .034 + .016 * bk; rr = 1 / math.sqrt((math.sin(a) / .098) ** 2 + (math.cos(a) / .090) ** 2); z0 = nk - .028 + .030 * bk - .022 * (1 - bk); pr = cat([(0, 0), (.004, up * .7), (.016, up), (wd * .62, up * .80), (wd, .2 * up - .008), (wd * 1.10, -L * .5), (wd * .92, -L), (wd * .50, -L * .94), (.010, -L * .55)], ns)
        for i, (d, z) in enumerate(pr): w = i / (ns - 1); d = d + .006 * math.sin(t * 4 + w * 5) * w + .0045 * math.sin(t * 9 - w * 9) * w + .006 * bk * math.sin(w * 15 + 2 * math.cos(t * 2)) * w - .010 * math.exp(-(t / .09) ** 2) * sm(w, .15, .5); v.append((math.sin(a) * (rr + d), ny - .004 + math.cos(a) * (rr + d) - .012 * bk * w, z0 + z - .010 * bk * w + .004 * math.sin(t * 5 + 1) * w))
    v = np.array(v); f = [(i * ns + k, (i + 1) * ns + k, (i + 1) * ns + k + 1, i * ns + k + 1) for i in range(nt - 1) for k in range(ns - 1)]; W = np.zeros((len(v), NB)); k = sm(v[:, 2], nk - .05, nk + .05) * .30; W[:, I['neck']] = k; W[:, I['chest']] = 1 - k; o = P.part('c_hood', v, f, W, N, 520, tex=.72)
    # toggles: wood on the right front, loops on the left. rows counted from the top
    rows = np.linspace(nk - .095, Z - .055, 4); lp = lambda x, z, d=0: (lambda q: q[0] + q[1] * (.011 + d))(near(c, x, z)); ct = cKDTree(c['v']); wl = lambda q: c['W'][ct.query(q, k=6)[1]].mean(1)
    def tog(at, axis): x, y, d = frame(axis, (0, 1, 0)); v, f = lathe([(.0022, -.026), (.0050, -.022), (.0072, -.010), (.0074, 0), (.0072, .010), (.0050, .022), (.0022, .026)], at, axis, 9); return v, f
    def pad(x, z): p, n, _ = near(c, x, z); u = np.array([0, 0, 1.]); u = u - n * (u @ n); u /= np.linalg.norm(u); r_ = np.stack([np.cross(n, u), n, u], 1); b = box((0, 0, 0), (.0125, .0022, .0165)); return b[0] @ r_.T + p + n * .010, b[1]
    P.hard('c_pads', *join(*[pad(x, z) for z in rows for x in (-.082, .098)]), wl, LE, 190, bevel=.002, tex=.9)
    def cords(kind, link):  # link: which row of toggles each loop (from the top) has caught, None = nothing
        co, wo = [], []
        for i, z in enumerate(rows):
            dz = -.040 if kind == 'co' else 0; Lz = z; k = link[i]
            if k is not None:
                m_ = lp(.030, rows[k], .012); co += [tube([lp(-.080, Lz + s * .006, .003), lp(-.030, Lz + (rows[k] - dz - Lz) * .5 + s * .009, .010), lp(.018, rows[k] + s * .010, .010), lp(.034, rows[k] + s * .002, .016)], .0024, 4, 6) for s in (-1, 1)]
            else: co += [tube([lp(-.080, Lz + s * .006, .003), lp(-.062, Lz - .024 + s * .008, .007), lp(-.058, Lz - .050 + s * .007, .006), lp(-.060, Lz - .062, .005)], .0024, 4, 6) for s in (-1, 1)]
            if i in link: co += [tube([lp(.096, z + s * .006, .003), lp(.062, z + s * .005, .009), lp(.034, z + s * .001, .013)], .0024, 4, 4) for s in (-1, 1)]; wo.append(tog(lp(.031, z, .012), lp(.056, z, .012) - lp(.006, z, .012) + np.array([0, 0, .007 * (-1) ** i])))
            else: co += [tube([lp(.096, z + s * .006, .003), lp(.088, z - .030 + s * .003, .008), lp(.086, z - .052, .009)], .0024, 4, 6) for s in (-1, 1)]; wo.append(tog(lp(.086, z - .054, .010), lp(.096, z - .050) - lp(.076, z - .058)))
        P.hard(kind + '_cord', *join(*co), wl, CD, 300, sharp=80, tex=.8); P.hard(kind + '_wood', *join(*wo), wl, WD, 230, sharp=70, tex=1.1)
    cords('cr', [0, 1, 2, 3]); cords('co', [1, 2, 3, None])
def P_last(P, name): o = [p for p in P.parts if p['name'] == name][0]; v, f = mesh_of(o['hi']); f = np.array([q for q in f if len(q) == 4]); return dict(v=v, f=f, W=P.wt(v, ['thighL', 'thighR', 'shinL', 'shinR', 'hips', 'spine']))
WEAR = dict(juno=lambda n: n[:2] not in ('c_', 'cr', 'co'), juno_coat=lambda n: n[:2] in ('c_', 'cr'), juno_open=lambda n: n[:2] in ('c_', 'co'))
if __name__ == '__main__':
    P = juno(); P.save(f'{WORK}/juno')
    if 'clay' in sys.argv:
        U = 'hi' if 'HI' in os.environ else 'lo'; al_ = P.parts
        for n in [a for a in sys.argv if a in WEAR] or ['juno']:
            P.parts = [p for p in al_ if WEAR[n](p['name']) or (n != 'juno' and WEAR['juno'](p['name']) and p['name'] not in ('jersey', 'hem', 'cuffs', 'phone', 'screen', 'string'))]; [setattr(q, 'hide_render', True) for p in al_ for q in (p['hi'], p['lo'])]
            clayview(P, f'{WORK}/{n}_clay.png', samples=8, res=(420, 860), use=U); clayview(P, f'{WORK}/{n}_head.png', views=(0, 35, 90, 180), samples=12, res=(520, 620), h=.62, z=P.j['crown'][2] - .26, use=U)
