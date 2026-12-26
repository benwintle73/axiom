"""The big pieces every realistic house of the suburb is put together from: gable walls, porch, roof slopes with their edges, ridge caps, gutters, dormers.
A house module (ue_home_a.py, ue_home_b.py ...) gives the measures of the old model and its own style; all lengths in metres, frames as in ue_home_kit.py."""
import sys; from ue_home_parts import *
KB = dict(bev=.004, step=.3, wob=.002); T = .0195  # belts and corner boards: 2 cm in front of the wall plane at most
wide = lambda q, m=.055: (q[0] - m, q[1] - .02, q[2] + m, q[3] + m)
def frames(W, D, DP): return dict(f=Frame((-W / 2, 0, D / 2), (1, 0, 0), name='f'), r=Frame((W / 2, 0, D / 2), (0, 0, -1), name='r'), b=Frame((W / 2, 0, -D / 2), (-1, 0, 0), name='b'), l=Frame((-W / 2, 0, -D / 2), (0, 0, 1), name='l'), p=Frame((-W / 2, 0, D / 2 - DP), (1, 0, 0), name='p'))
def gab(w, H, rise): return lambda b: (max(0., (b - H) / rise * w / 2), min(w, w - (b - H) / rise * w / 2)) if b > H else (0., w)
def gable_skin(s, f, w, H, rise, wins):  # sheathing of a gable, cut round windows that stand side by side at one height
    g = gab(w, H, rise); y0, y1 = (wins[0][1], wins[0][3]) if wins else (H, H); q = [(H, y0), (y1, H + rise)] if wins else [(H, H + rise)]; k = lambda a, b: s.solid('sheath', f(a, b, [-.0125] * len(a)), [tuple(range(len(a)))])
    for p, r in q: k([g(p)[0], g(p)[1], g(r)[1], g(r)[0]], [p, p, r, r]) if g(r)[1] - g(r)[0] > .01 else k([g(p)[0], g(p)[1], w / 2], [p, p, r])
    if wins: e = sorted(wins); k([g(y0)[0], e[0][0], e[0][0], g(y1)[0]], [y0, y0, y1, y1]); k([e[-1][2], g(y0)[1], g(y1)[1], e[-1][2]], [y0, y0, y1, y1]); [k([a[2], b[0], b[0], a[2]], [y0, y0, y1, y1]) for a, b in zip(e[:-1], e[1:])]
def shakes(s, F, b0, b1, a0, a1, holes=(), ends=None, e=.145, mat='shake', gone=.004, wall=None, scallop=False):  # split cedar shingles on a wall, each its own width, some slipped or lost
    rng = s.rng; wall = wall or F.name; n = int(np.ceil((b1 - b0) / e)); lim = ends or (lambda b: (a0, a1))
    for c in range(n):
        y0 = b0 + c * e; y1 = min(y0 + e, b1); l0, l1 = lim(y0); x = l0 - s.r(0, .1)
        while x < l1 - .01:
            w = rng.uniform(.075, .20); p, q = max(x, l0) + .0015, min(x + w, l1) - .0015; x += w; m = (p + q) / 2
            if q - p < .02 or rng.random() < gone: continue
            cov = [(h[0], h[1], h[2], h[3]) for h in holes if h[0] < q and h[2] > p and h[1] < y1 and h[3] > y0]; lo, hi = y0 + rng.normal(0, .0022), y1 + .012; skip = False
            for h in cov:
                if h[0] <= m <= h[2]:
                    if h[1] <= y0 + .01 and h[3] >= y1 - .01: skip = True
                    elif h[1] <= y0 + .01: lo = max(lo, h[3])
                    else: hi = min(hi, h[1])
                elif m < h[0]: q = min(q, h[0])
                else: p = max(p, h[2])
            if skip or hi - lo < .01 or q - p < .015: continue
            slip = -rng.uniform(.01, .05) if rng.random() < .006 else 0; tilt = rng.normal(0, .003); th = .0088 + rng.normal(0, .0012); cu = rng.normal(0, .0011); X = np.array([p, m, q]); R = [(lo, -.004, 0), (lo, th - .002, 0), (lo + .004, th, 0), (lo + (hi - lo) * .5, th * .62, .5), (hi, -.001, 1.)]; V = []; U = []; hh = []; uo = (s.r(0, 9), s.r(0, 9))
            for y, d, h_ in R:
                for i, xx in enumerate(X): V.append((xx, y + slip + tilt * (i - 1) * (h_ < .4), d + cu * (1 if i == 1 else -.5) * (h_ < .4) * (d > 0))); U.append((xx + uo[0], y + uo[1])); hh.append(h_)
            V = np.array(V); T_ = [t for r in range(4) for i in range(2) for t in ([r * 3 + i, r * 3 + i + 1, r * 3 + i + 4], [r * 3 + i, r * 3 + i + 4, r * 3 + i + 3])]; T_ += [[0, 3, 6], [0, 6, 9], [0, 9, 12], [2, 8, 5], [2, 11, 8], [2, 14, 11]]
            s.add(mat, F(V[:, 0], V[:, 1], V[:, 2]), T_, U, h=hh, dmg=max(0, rng.normal(.0, .1)) + (.4 if slip else 0), wall=wall)
def battens(s, F, b0, b1, a0, a1, holes=(), top=None, w=.30, mat='siding', gone=()):  # upright boards with a batten over every joint. top(a): where a gable cuts them off
    rng = s.rng; top = top or (lambda a: b1); n = max(1, int(round((a1 - a0) / w))); J = np.linspace(a0, a1, n + 1); up = lambda a: min(b1, top(a))
    def pieces(p, q):  # what of the strip p..q the windows leave
        e = sorted({p, q} | {float(np.clip(h[i], p, q)) for h in holes for i in (0, 2)})
        for x0, x1 in zip(e[:-1], e[1:]):
            if x1 - x0 < .004: continue
            m = (x0 + x1) / 2; y = b0
            for h in sorted((h for h in holes if h[0] < m < h[2]), key=lambda h: h[1]):
                if h[1] - y > .01: yield x0, x1, y, h[1]
                y = max(y, h[3])
            if up(m) - y > .02: yield x0, x1, y, None
    for i in range(n):
        d = .0038 + rng.normal(0, .0008); v = s.r(); uo = (s.r(0, 9), s.r(0, 9)); cup = rng.normal(.0008, .0008); i in gone or [None for x0, x1, y0, y1 in pieces(J[i] + .002, J[i + 1] - .002) for a in [np.linspace(x0, x1, 4)] for t in [np.array([up(q) if y1 is None else y1 for q in a])] for m in [max(2, int((t.max() - y0) / .22) + 1)] for f in [np.linspace(0, 1, m)] if s.grid(mat, F(np.repeat(a, m), (y0 + (t[:, None] - y0) * f[None]).ravel(), np.repeat(d + cup * np.array([0, 1, 1, 0]), m) + (rng.normal(0, .0002, 4 * m))).reshape(4, m, 3), np.c_[(y0 + (t[:, None] - y0) * f[None]).ravel() + uo[0], np.repeat(a, m) + uo[1]], flip=True, var=v, h=np.tile(f, 4), dmg=np.tile(np.exp(-f * (t.max() - y0) / .10) * .25, 4), wall=F.name) is None]
        if i: [s.box(F.at(J[i], y0).turn(rng.normal(0, .12), 'n'), -.022, .022, 0, (min(up(J[i] - .022), up(J[i] + .022)) if y1 is None else y1) - y0, .002, .0185 + rng.normal(0, .0006), mat, axis='b', bev=.0025, step=.5, wob=.0015, dmg=.08, wall=F.name) for x0, x1, y0, y1 in pieces(J[i] - .022, J[i] + .022) if x1 - x0 > .03 and (y1 or up(J[i])) - y0 > .06 and rng.random() > .03]
def world(w, q, W, D): a, c = [(-W / 2 + v if w in 'fp' else W / 2 - v if w == 'b' else D / 2 - v if w == 'r' else -D / 2 + v) for v in (q[0], q[2])]; return a, q[1], c, q[3]  # an opening of a wall in the house's own x or z, for room()
def doorway(s, x0, x1, za, zb, y0, h):  # between a front room (behind za) and a back room (before zb), so that light comes through from the back
    y1 = y0 + h; [s.sheet(Frame((x, 0, za if g > 0 else zb), (0, 0, -g)), 0, za - zb, y0, y1, 0, 'trim', zone='in') for x, g in ((x0, 1), (x1, -1))]; [s.box(Frame((0, 0, z), (1, 0, 0)), *b, -.007, .007, 'trim', zone='in', bev=.003) for z in (za + .002, zb - .002) for b in ((x0 - .07, x0, y0, y1), (x1, x1 + .07, y0, y1), (x0 - .07, x1 + .07, y1, y1 + .07))]; s.sheet(Frame((x0, y0, za), (1, 0, 0), (0, 0, -1)), 0, x1 - x0, 0, za - zb, 0, 'floor', zone='in'); return (x0, 0, x1, y1)
def corner(s, F, w, a0, a1, y0, y1, l=0., r=0., mat='trim'): s.box(F[w], a0 - l, a1 + r, y0, y1, -.012, T, mat, axis='b', wall=w, dmg=.06, **KB)
def plate(s, F, w, a0, a1, y=.435, mat='trim'): s.box(F[w], a0, a1, y, y + .09, -.012, .0185, mat, wall=w, dmg=.2, **KB); s.solid('flash', F[w]([a0, a1, a1, a0], [y + .092] * 4, [.0195, .0195, -.01, -.01]), [(0, 1, 2, 3)])  # water table over the foundation, with its zinc
def belt(s, F, w, a0, a1, H, mat='trim'): s.box(F[w], a0, a1, H - .09, H + .06, -.012, .027, mat, wall=w, **KB); s.box(F[w], a0, a1, H + .06, H + .078, -.012, .042, mat, wall=w, **KB)
def foundation(s, F, w, a0, a1, vents, broken=None): conc(s, F[w], a0, a1, -.25, .44, -.2, -.004, step=.22, wob=.004); [crawlvent(s, F[w], c, .20, broken=c == broken) for c in vents]
# ---- porch. st: style of rails ('bars', 'cross', 'boards'), posts ('box', 'round', 'stout'), skirt ('slats', 'lattice', 'boards'), gate ('picket', 'boards')
def porch(s, F, W, D, DP, A0, A1, g0, g1, FL, CE, doorx, open_=(True, True), st=None, miss=((), ()), end_wall=None):
    st = {**dict(rail='bars', post='box', skirt='slats', gate='picket', dirt=1.), **(st or {})}; rng = s.rng; w = A1 - A0; zi = D / 2 - DP; k = KB; f = F['f'].at(A0, 0, 0); sx0, sx1 = g0 + .115, g1 - .115; dk = Frame((-W / 2 + A0, FL, D / 2), (1, 0, 0), (0, 0, -1)); n = int(round(w / .1)); bw = w / n; stair = .60
    for i in range(n):
        a = i * bw; m = a + bw / 2; q = rng.normal(0, .0012); y0 = stair if sx0 < m < sx1 else -.012; cup = rng.normal(0, .001); s.box(dk, a + .0018, a + bw - .0018, y0, DP - .003, -.028, -.002 + q, 'deck', axis='b', bev=.003, step=.22, wob=.0016, dmg=.18 + .25 * ss(1.4, .1, abs(m - doorx)) + rng.normal(0, .08) + (.3 if y0 > 0 else 0), dirt=.1, zone='out'); [s.lathe('nail', [(.0042, 0), (.0035, .0008), (0, .001)], dk(m + e, y, -.0026 + q), dk.n, 6, dmg=.6) for y in (.06, .7, 1.3, DP - .08) for e in (-.028, .028) if y > y0]
    for y in (.1, .7, 1.3, DP - .1): s.box(dk, .04, w - .04, y - .02, y + .02, -.18, -.029, 'wood', step=.8) if y > stair else [s.box(dk, *q, y - .02, y + .02, -.18, -.029, 'wood', step=.8) for q in ((.04, sx0), (sx1, w - .04))]
    for a0, a1 in ((0, sx0), (sx1, w)): s.box(f, a0, a1, FL - .19, FL - .032, -.055, -.022, 'trim', wall='f', dmg=.15, **k)
    for a0, a1 in ((.03, sx0 - .04), (sx1 + .04, w - .03)):  # the skirt under the floor
        if a1 - a0 < .15: continue
        if st['skirt'] == 'slats':
            for x in np.arange(a0, a1 - .08, .11):
                r = rng.random()
                if r > .045: G = f.at(x + .044, FL - .19, -.045).turn(rng.normal(0, .5) if r > .10 else rng.uniform(-9, 9), 'n'); s.box(G, -.044, .044, -FL + .20 + rng.uniform(0, .03), 0, -.018, 0, 'trim', axis='b', bev=.002, dmg=.3, dirt=.25)
        elif st['skirt'] == 'lattice':
            for sg in (1, -1):
                for x in np.arange(a0 - .32, a1 + .32, .105):
                    y0, y1 = .035, FL - .19; p0, p1 = (x, x + (y1 - y0)) if sg > 0 else (x + (y1 - y0), x); c0, c1 = np.clip([p0, p1], a0, a1)
                    if abs(c1 - c0) < .03 or rng.random() < .05: continue
                    fy = lambda c: y0 + (y1 - y0) * (c - p0) / (p1 - p0); P0, P1 = f(c0, fy(c0), 0), f(c1, fy(c1), 0); L = np.linalg.norm(P1 - P0); G = Frame(P0 + f.n * (-.045 - .009 * (sg > 0)), P1 - P0, np.cross(f.n, unit(P1 - P0))); s.box(G, 0, L, -.017, .017, -.008, 0, 'trim', bev=.0015, dmg=.35, dirt=.25)
            s.box(f, a0, a1, .012, .05, -.066, -.04, 'trim', dmg=.4)
        else: [s.box(f, a0 - .01, a1 + .01, y, y + .098, -.060, -.045 + .002 * (j % 2), 'trim', dmg=.25, dirt=.2, **{**k, 'wob': .004}) for j, y in enumerate(np.arange(.02 + rng.uniform(0, .02), FL - .27, .105))]
    s.box(f, 0, sx0, .015, .06, -.080, -.066, 'wood'); s.box(f, sx1, w, .015, .06, -.080, -.066, 'wood'); s.sheet(f, 0, w, -.2, FL - .03, -.62, 'dark')
    ends = [(c, *q) for c, on, q in (('l', open_[0], (D - DP, D)), ('r', open_[1], (0, DP))) if on]
    for c, a0, a1 in ends: G = F[c]; s.box(G, a0, a1, FL - .19, FL - .032, -.03, -.004, 'trim', wall=c, dmg=.15, **k); [s.box(G, x, x + .088, .02 + rng.uniform(0, .03), FL - .19, -.030, -.012, 'trim', axis='b', bev=.002, dmg=.3, dirt=.25) for x in np.arange(a0 + .02, a1 - .08, .11)]
    for a in (sx0 - .035, sx1): s.box(f, a, a + .035, -.05, FL - .032, -stair - .02, -.012, 'trim', axis='b', dmg=.3)
    for i in range(2):  # two steps let into the floor
        y = FL / 3 * (i + 1); d1 = -.012 - i * .28; s.box(f, sx0, sx1, y - FL / 3 - (.05 if i == 0 else 0), y - .036, d1 - .055, d1 - .035, 'trim', dmg=.4, dirt=.2); [s.box(f, sx0 + .001, sx1 - .001, y - .036, y - rng.uniform(0, .002), d1 - .143 * (j + 1) + .003, d1 - .143 * j, 'deck', step=.2, wob=.002, bev=.006, dmg=.5, dirt=.2) for j in range(2)]
    s.box(f, sx0, sx1, FL / 3 * 2 - .01, FL - .030, -stair - .02, -stair - .002, 'trim', dmg=.4, dirt=.2); P = [.075, g0, g1, w - .075]
    def post(a, y0, y1, w=.15):
        h = w / 2; sl = [(y0, y0 + .135, .016, .3), (y0 + .135, y0 + .155, .008, .3), (y1 - .30, y1 - .28, .010, 0), (y1 - .08, y1 - .035, .012, 0), (y1 - .035, y1, .022, 0)]
        if st['post'] == 'round':  # turned: square foot and head, a swelling shaft with rings between
            s.box(f, a - h, a + h, y0, y0 + .98, -w, 0, 'trim', axis='b', step=.25, bev=.007, wall='f', dmg=.08); s.box(f, a - h, a + h, y1 - .34, y1, -w, 0, 'trim', axis='b', bev=.007, wall='f'); L = y1 - .34 - y0 - .98; pr = np.array([(h * .98, 0), (h * .98, .02), (h * .62, .05), (h * .60, .07), (h * .84, .10), (h * .90, .17), (h * .74, .30), (h * .60, .60), (h * .54, .84), (h * .56, .88), (h * .80, .90), (h * .80, .925), (h * .56, .945), (h * .62, .965), (h * .98, .985), (h * .98, 1.)]) * (1, L); s.lathe('trim', pr, f(a, y0 + .98, -h), k=22, dmg=.12); sl = sl[:1] + sl[3:]
        elif st['post'] == 'stout':  # a boarded pier up to the rail, a slimmer post above
            s.box(f, a - h, a + h, y0, y0 + 1.0, -w, 0, 'trim', axis='b', step=.25, bev=.004, wall='f', dmg=.12); s.box(f, a - h + .022, a + h - .022, y0 + 1.0, y1, -w + .022, -.022, 'trim', axis='b', step=.25, bev=.012, wall='f', dmg=.06); sl = [(y0, y0 + .12, .012, .3), (y0 + .97, y0 + 1.0, .012, .25), (y1 - .06, y1, .006, 0)]
        else: s.box(f, a - h, a + h, y0, y1, -w, 0, 'trim', axis='b', step=.25, bev=.005, wall='f', dmg=.05)
        [s.box(f, a - h - e, a + h + e, p, q, -w - e, e, 'trim', bev=.004, dmg=dm) for p, q, e, dm in sl]
    [post(a, FL, CE - .24) for a in P]; [s.box(f, a - .07, a + .07, -.1, FL - .03, -.145, -.012, 'concrete', axis='b') for a in P]
    s.box(f, 0, w, CE - .24, CE - .04, -.16, -.004, 'trim', step=.3, bev=.006, bend=(-.010, 0), wall='f', dmg=.04); s.box(f, -T if open_[0] else 0, w + (T if open_[1] else 0), CE - .05, CE + .055, -.02, .0175, 'trim', wall='f', **k)
    for c, a0, a1 in ends: s.box(F[c], a0, a1, CE - .24, CE - .04, -.16, -.004, 'trim', step=.3, bev=.006, wall=c); s.box(F[c], a0, a1, CE - .05, CE + .055, -.02, .0175, 'trim', wall=c, **k)
    cl = Frame((-W / 2 + A0, CE + .008, zi), (1, 0, 0), (0, 0, 1)); m = int((DP - .12) / .085); [s.box(cl, .14 if open_[0] else .0, w - (.14 if open_[1] else .0), i * .085 + .0012, (i + 1) * .085 - .0012, 0 + rng.normal(0, .0006), .014, 'ceilpaint', bev=.003, step=.35, dmg=.04 + .5 * max(0, noise([[i * .3, 1, 2]], 1, 5)[0] - .6), zone='out') for i in range(m)]; s.box(cl, .14, w - .14, 0, .03, -.03, 0, 'trim')
    def rail(G, a0, a1, y, h=.86, d=-.075, gone=()):
        s.box(G, a0, a1, y + h - .042, y + h, d - .047, d + .047, 'trim', bev=.009, bend=(-.004, 0), step=.2, dmg=.22); s.box(G, a0, a1, y + h - .082, y + h - .042, d - .019, d + .019, 'trim', step=.3); s.box(G, a0, a1, y + .085, y + .125, d - .022, d + .022, 'trim', step=.3, dmg=.15)
        if st['rail'] == 'boards':  # shut with upright boards, close together
            n = max(1, round((a1 - a0) / .105)); [s.box(G.at(a0 + (a1 - a0) * (i + .5) / n, y + .055, d + .022).turn(rng.normal(0, .3), 'n'), -.047, .047, 0, h - .145, 0, .018, 'trim', axis='b', bev=.003, step=.3, dmg=.15) for i in range(n) if i not in gone]; return
        if st['rail'] == 'cross':  # panels of crossed laths between stiles
            n = max(1, round((a1 - a0) / 1.0)); lw = (a1 - a0) / n; hh = h - .207
            for i in range(n):
                x = a0 + i * lw; s.box(G, x + lw - .02, x + lw + .02, y + .125, y + h - .082, d - .02, d + .02, 'trim', axis='b', bev=.003) if i < n - 1 else 0; L = np.hypot(lw - .03, hh); t = np.degrees(np.arctan2(hh, lw - .03))
                for g in (1, -1): (i, g) in gone or s.box(G.at(x + lw / 2, y + .125 + hh / 2, d + .008 * g).turn(g * t, 'n'), -L / 2, L / 2, -.016, .016, -.008, .008, 'trim', bev=.003, dmg=.15)
                s.box(G, x + .02, x + lw - .02, y + .125 + hh * .5 - .014, y + .125 + hh * .5 + .014, d - .004, d + .004, 'trim', bev=.002, dmg=.1) if 0 else 0
            return
        n = max(1, round((a1 - a0) / .118)); [s.box(G.at(a0 + (a1 - a0) * i / n, y + .125, d).turn(rng.normal(0, .35), 'n'), -.0165, .0165, 0, h - .207, -.0165, .0165, 'trim', axis='b', bev=.003, step=.3, dmg=.08) for i in range(1, n) if i not in gone]
    P[1] - P[0] > .4 and rail(f, P[0] + .075, P[1] - .075, FL, gone=miss[0]); P[3] - P[2] > .3 and rail(f, P[2] + .075, P[3] - .075, FL)
    open_[1] and rail(F['r'], .15, DP - .01, FL); open_[0] and rail(F['l'], D - DP + .01, D - .15, FL, gone=miss[1])
    # the gate: on two rails with a brace, hinges and a latch; it has dropped a little on the latch side
    G = f.at(P[1] + .080, 0, -.012).turn(-.7, 'n'); gw = P[2] - P[1] - .165; [s.box(G, .01, gw, y - .035, y + .035, -.050, -.026, 'trim', dmg=.25) for y in (.36, 1.02)]; L = np.hypot(gw, .62); B = G.at(.02, .37, -.052).turn(np.degrees(np.arctan2(.62, gw - .04)), 'n'); s.box(B, 0, L - .08, -.03, .03, -.020, 0, 'trim', dmg=.25); nn, gp = (12, .024) if st['gate'] == 'picket' else (9, .004)
    for i in range(nn): x = .012 + i * (gw - .012) / nn; q = (gw - .012) / nn - gp; y1 = 1.19 + (rng.normal(0, .004) if st['gate'] == 'picket' else 0); s.box(G, x, x + q, .20, y1, -.026, -.007, 'trim', axis='b', bev=.004, dmg=.3 + rng.normal(0, .08))
    for y in (.36, 1.02): s.box(G, -.03, .20, y - .016, y + .016, -.007, -.004, 'iron', bev=.001, dmg=.6); s.lathe('iron', [(.008, -.022), (.008, .022)], G(-.008, y, .001), G.v, 8, dmg=.6)
    s.box(G, gw - .10, gw + .05, 1.005, 1.03, -.006, .004, 'iron', bev=.002, dmg=.5); s.tube('iron', G([gw - .06, gw - .06, gw - .02, gw - .02], [1.0, .95, .95, 1.0], [0, .02, .02, 0]), .0035, 6, dmg=.5); s.box(f, g0 + .085, g1 - .085, .02, .195, -.03, -.005, 'wood', dmg=.3)  # and the flood board
    return dk
def doormat(s, x, z, FL, yaw=4): s.box(Frame((x, FL, z), (1, 0, 0), (0, 0, -1)).turn(yaw, 'n'), -.38, .38, -.23, .23, .0, .013, 'coir', bev=.004, step=.08, wob=.004, dirt=.5)
def bell(s, F, a, b): s.box(F, a, a + .025, b, b + .065, .022, .032, 'plastic', bev=.003); s.lathe('brass', [(.007, 0), (.007, .003), (.004, .005), (.0, .005)], F(a + .0125, b + .032, .032), F.n, 12)
# ---- roofs
def sagging(LR, SL, seed=31, k=1.): return lambda a, b: -.016 * k * np.sin(np.pi * np.clip(b / SL, 0, 1)) * (.35 + .65 * np.sin(np.pi * np.clip(a / LR, 0, 1))) + (noise(np.c_[np.ravel(a) * 1.64, np.ravel(b) * .45, np.zeros(np.size(a)) + 3], 1, seed) - .5).reshape(np.shape(a)) * .009 + .003
def lost(H_, extra=None): return lambda a, b: any(((a - p) / (w * (1 + .6 * (noise([[a * 3, b * 3, 1]], 1, 9)[0] - .5)))) ** 2 + ((b - q) / h) ** 2 < 1 for p, q, w, h in H_) or (extra is not None and extra(a, b))
def slope(s, r, LR, SL, sagf, H_, gone, sd, cut=None, e0=.143):  # decking felt and shingles; H_ (a, b, w, h): where the wind took them; cut(a, b): no roof there at all
    n, m = max(4, int(LR / .3)), max(3, int(SL / .33)); a, b = np.meshgrid(np.linspace(0, LR, n + 1), np.linspace(0, SL, m + 1), indexing='ij'); i = (np.arange(n)[:, None] * (m + 1) + np.arange(m)).ravel(); a, b = a.ravel(), b.ravel(); rng = s.rng
    if cut: i = np.array([j for j in i if not cut(a[j] + LR / n / 2, b[j] + SL / m / 2)])
    s.add('felt', r(a, b, -.007 + sagf(a, b)), np.concatenate([np.c_[i, i + m + 1, i + m + 2], np.c_[i, i + m + 2, i + 1]]), np.c_[a, b], zone='roof' + sd, dirt=.2); shingles(s, r, LR, SL - .012, sagf, gone, sd, e0=e0)
    for p, q, w, h in H_:  # torn stubs, bare boards and nails
        if w > .3: s.box(r, p - w * .45, p + w * .30, q - h * .5, q - h * .5 + .135, -.012, -.0045, 'wood', dmg=.2); [s.lathe('nail', [(.005, 0), (.0045, .001), (0, .0014)], r(p + rng.uniform(-w, w) * .8, q + rng.uniform(-h, h) * .7, -.004), r.n, 6, dmg=.9) for _ in range(int(w * 26))]
        for _ in range(int(w * 9)): t = rng.uniform(0, 6.28); g = r.at(p + np.cos(t) * w * .9, q + np.sin(t) * h * .85, .004).turn(rng.uniform(-60, 60), 'n').turn(rng.uniform(2, 14), 'a'); s.box(g, 0, rng.uniform(.05, .16), 0, rng.uniform(.03, .1), 0, .004, 'shingle', bev=0, zone='roof' + sd, var=rng.random())
def eaves(s, r, LR, SL, ovs, FR, mat='trim', open_=False, rake=True):  # soffit boards with a vent strip (open_: bare rafter tails instead), barge boards, fascia, drip edges. ovs: how far the eave runs out, on the slope
    rng = s.rng; th = -.135
    if open_:
        n = max(2, int(round((LR - .3) / .61))); [s.box(r, a - .022, a + .022, .03, ovs + .02, th - .012, -.02, mat, axis='b', bev=.004, step=.3, dmg=.12, zone='out') for a in np.linspace(.17, LR - .17, n + 1)]; [s.box(r, .03, LR - .03, y + .001, y + .137, -.030, -.014, 'wood', step=.6, bev=.002, zone='out') for y in np.arange(.02, ovs - .1, .14)]
    else:
        [s.box(r, .035, LR - .035, y0 + .002, y1 - .002, th - .012, th, mat, step=.5, bev=.003, dmg=.05, zone='out') for y0, y1 in ((.02, .17), (.27, .42), (.42, max(ovs + .02, .45)))]; s.sheet(r, .035, LR - .035, .16, .28, th - .001, 'dark', back=True, step=9)
        for a in np.arange(.04, LR - .1, .8): b_ = min(a + .8, LR - .04); [s.box(r, a, b_, y, y + .010, th - .012, th - .008, 'metal', bev=0, step=1, dirt=.3) for y in np.arange(.175, .268, .0165)]; s.box(r, a, a + .03, .17, .27, th - .013, th - .002, mat)
    if rake:
        y_ = (ovs + .02) if not open_ else .03
        for a0, a1 in ((.03, FR), (LR - FR, LR - .03)): [s.box(r, a0, a1, y, y + .1185, th - .012 + rng.normal(0, .0008), th, mat, bev=.003, step=.2, dmg=.05, zone='out') for y in np.arange(y_, SL - .12, .12)]
        for a0, a1, dd in ((-.001, .034, -1), (LR - .034, LR + .001, 1)): s.box(r, a0, a1, -.02, SL + .02, -.175, -.012, mat, axis='b', step=.3, bev=.004, bend=(.004, -.010), dmg=.18, zone='out'); s.box(r, a0 - .016 * (dd < 0), a1 + .016 * (dd > 0), -.02, SL + .01, -.052, -.012, mat, axis='b', step=.3, bev=.004, bend=(.0, -.010), dmg=.18, zone='out'); x0, x1 = (-.022, .055) if dd < 0 else (LR - .055, LR + .022); s.box(r, x0, x1, -.01, SL, -.012, -.0098, 'flash', axis='b', step=.6, bev=0, bend=(0, -.010)); e = x0 if dd < 0 else x1 - .0016; s.box(r, e, e + .0016, -.01, SL, -.045, -.0105, 'flash', axis='b', step=.6, bev=0, bend=(0, -.010))
    fc = Frame(r.o + r.u * LR / 2 - UP * .012, r.u); s.box(fc, -LR / 2 + .02, LR / 2 - .02, -.165, .0, -.026, -.002, mat, step=.3, bev=.004, wob=.004, dmg=.15, zone='out'); s.box(fc, -LR / 2, LR / 2, -.055, .002, -.001, .001, 'flash', bev=0, step=1)
def ridge(s, o, u, X, L, K_, top, sag=.010, e=.145, n0=0., zone='roofn'):  # caps, each over the last. o: middle of the ridge line at height 0; top(z): height along it, X: level, square to it
    o, u, X = (A(*q) for q in (o, u, X)); c_ = 1 / np.hypot(1, K_); n = int(L / e); y_ = lambda z: top(z) - sag * np.sin(np.pi * np.clip((z + L / 2) / L, 0, 1)); y0 = top(0)
    for i in range(n):
        z0 = -L / 2 - .008 + i * L / n; v = np.clip(s.rng.normal(.45, .2), 0, 1); w = .145 + s.rng.normal(0, .004); cu = s.rng.exponential(.0018); z = np.array([z0 + .155, z0 + .10, z0, z0 - .12]); lift = np.array([.0135 + cu, .0125, .010, .006]); ang = np.array([-1, -.98, -.5, -.12, 0, .12, .5, .98, 1]); V = []; uv = []
        for zz, up in zip(z, lift):
            for t in ang: d = abs(t) * w; V.append(o + u * zz + X * np.sign(t) * d * c_ + UP * (min(y_(zz), y0) - d * K_ * c_ + up / c_ - .012 * np.exp(-(d / .02) ** 2) + (cu * abs(t) if up > .012 else 0))); uv.append((t * w, zz))
        V = np.array(V); fl = np.cross(X, u)[1] > 0; s.grid('shingle', V.reshape(4, 9, 3), np.array(uv) + s.r(0, 9), flip=fl, zone=zone, var=v, h=np.repeat([0, .3, .8, 1], 9)); q = np.r_[V[:9] - (0, .005, 0), V[:9]]; i_ = np.arange(8); T_ = np.concatenate([np.c_[i_, i_ + 1, i_ + 10], np.c_[i_, i_ + 10, i_ + 9]]); s.add('shingle', q, T_[:, ::-1] if fl else T_, np.c_[q @ X, q[:, 1]], v, .1, .2, zone=zone)
def raingutter(s, r, LR, sag, mat='metal', end=(True, True)):  # along the eave of a slope, closed at both ends; sag(t) from the end the frame starts at
    o = r.o + UP * -.040; out = np.cross(r.u, UP); gutter(s, o, r.u, LR, out, sag=sag, mat=mat); [s.solid(mat, [o + r.u * z + out * x + UP * (y + sag(z)) for x, y in ((0, 0), (0, -.105), (.078, -.105), (.125, -.023), (.125, -.005))], [(0, 1, 2, 3, 4)]) for z, on in ((0., end[0]), (LR, end[1])) if on]
def drop(s, r, F, w, wall_a, OVH, YE, mat='metal', straps=(4.2, 2.6, 1.0), low=.30, wob=0.):  # downpipe: out of the gutter, back under the eave, down the wall. wall_a: where on wall w
    f = F[w]; top = YE - .13; P = [(OVH + .055, top), (OVH + .055, top - .11), (.046, top - .39), (.046, low), (.046, low - .17)]; downpipe(s, [f(wall_a, y, d) for d, y in P], mat=mat, straps=straps, n=tuple(f.n)); s.streaks.append((w, wall_a - .12, wall_a + .12, top - .3, 1.8, .45))
def dormer(s, x, z, y, w, h, dep, main_y, K_main, siding_, sash_=None, hang='curtain', seed=61, tone=None):
    """A little gabled house on the roof slope that looks to +z, as dormer() in sb_houses.py: face (x - w/2 .. x + w/2, y .. y + h) at z, cheeks running back, its own roof."""
    F = Frame((x - w / 2, y, z), (1, 0, 0)); q = (.3, .25, w - .3, h - .12); rise = .62; rng = s.rng; g = gab(w, h, rise); low = -.06
    s.sheet(F, 0, w, low, h, -.0125, 'sheath', .4, [q]); s.solid('sheath', F([0, w, w / 2], [h, h, h + rise], [-.0125] * 3), [(0, 1, 2)]); siding_(s, F, .06, h + rise - .05, 0, w, [wide(q, .05)], ends=lambda b: (max(.075, g(b)[0] - .04), min(w - .075, g(b)[1] + .04)))
    for a in (0, w - .08): s.box(F, a, a + .08, low, h, -.012, .018, 'trim', axis='b', dmg=.1, **KB)
    window(s, F, *q, hang=hang, scr=False, t=.075, fr=.10, sillrun=.3, **(sash_ or {})); room(s, x - w / 2 + .06, x + w / 2 - .06, z - 1.5, z - .13, y + .02, y + h - .02, dict(f=[(x - w / 2 + q[0], y + q[1], x - w / 2 + q[2], y + q[3])]), 'wall', 'wood', .5, False)
    for sg in (1, -1):  # cheeks: boards that die into the roof, with zinc along the foot
        X = x + sg * w / 2; C = Frame((X, 0, z if sg > 0 else z - dep), (0, 0, -1 if sg > 0 else 1)); zz = (lambda a: z - a) if sg > 0 else (lambda a: z - dep + a); back = lambda b: min(dep, max(0, (b - main_y(z)) / K_main + 0.02)); sp = lambda b: (0., back(b + .15)) if sg > 0 else (dep - back(b + .15), dep)  # the upper edge of a board must reach the roof too; its tail runs in under the shingles
        s.solid('sheath', [C.at(0, 0, -.0125)(np.array([a]), np.array([b]), np.array([0]))[0] for a, b in ([(0, main_y(z) - .05), (back(y + h), y + h), (0, y + h)] if sg > 0 else [(dep, main_y(z) - .05), (dep, y + h), (dep - back(y + h), y + h)])], [(0, 1, 2)]); siding_(s, C, y + .03, y + h - .06, 0, dep, (), ends=sp)
        n = 9; L = back(y + h); a = np.linspace(0, L, n + 1)
        for i in range(n): p0, p1 = (z - a[i], z - a[i + 1]); lo0, lo1 = main_y(p0) + .012, main_y(p1) + .012; Q = [(X + sg * (.004 + .001 * (i % 2)), lo0 - .02, p0 + .01), (X + sg * (.004 + .001 * (i % 2)), lo1 - .02, p1 - .01), (X + sg * (.004 + .001 * (i % 2)), lo1 + .10, p1 - .01), (X + sg * (.004 + .001 * (i % 2)), lo1 + .10, p0 + .01)]; tin(s, Q if sg > 0 else [Q[1], Q[0], Q[3], Q[2]])
        Q = [(X, main_y(z) + .012, z), (X + sg * .12, main_y(z) + .012, z), (X + sg * .12, main_y(z - L) + .012, z - L), (X, main_y(z - L) + .012, z - L)]; tin(s, Q if sg > 0 else [Q[1], Q[0], Q[3], Q[2]])
    m0, m1 = main_y(z + .16) + .013, main_y(z) + .045; tin(s, [(x - w / 2 - .08, m0, z + .16), (x + w / 2 + .08, m0, z + .16), (x + w / 2 + .08, m1, z + .021), (x - w / 2 - .08, m1, z + .021)])
    e = w / 2 + .22; r_ = rise * e / (w / 2); ye = y + h - .1; sl = np.hypot(e, r_); LR = dep + .25; hid = lambda R: (lambda a, b: (lambda P: P[1] < main_y(P[2]) - .015)(R(a, b, 0.)))
    for sg in (1, -1):
        R = Frame((x + sg * e, ye, z + .25 if sg > 0 else z - dep), (0, 0, -sg), (-sg * e, r_, 0)); f0 = sagging(LR, sl, seed + sg, .3); H = hid(R); slope(s, R, LR, sl, f0, [], H, 'n' if sg > 0 else 's', cut=H, e0=.13); a0, a1 = (0, LR - .02) if sg > 0 else (.02, LR); vis = next((v for v in np.arange(LR, .3, -.05) if not H(v if sg > 0 else LR - v, .1)), LR); p, q_ = (0, vis) if sg > 0 else (LR - vis, LR); [s.box(R, p, q_, b_, b_ + .10, -.075, -.063, 'trim', bev=.002, step=.5) for b_ in (.02, .125)]; s.box(Frame(R.o, R.u), p, q_, -.10, 0., -.02, 0, 'trim', dmg=.15, **KB)
        ee = 0. if sg > 0 else LR; s.box(R, ee - (.0 if sg > 0 else .03), ee + (.03 if sg > 0 else 0.), -.01, sl + .01, -.12, -.012, 'trim', axis='b', dmg=.2, **KB); s.box(R, ee - (.02 if sg > 0 else .05), ee + (.05 if sg > 0 else .02), -.012, sl, -.012, -.010, 'flash', axis='b', bev=0, step=.6); mossy(s, R, LR, sl, int(round((sl - .012) / .13)), (sl - .012) / int(round((sl - .012) / .13)), 40 if sg > 0 else 10, H, f0, seed)
    rl = next(v for v in np.arange(LR, .3, -.05) if ye + r_ > main_y(z + .25 - v)); ridge(s, (x, 0, z + .25 - rl / 2), (0, 0, 1), (1, 0, 0), rl, r_ / e, lambda t: ye + r_, sag=.002, zone='roofn')
def save(n, build):
    import time, pickle; t = time.time(); s, G = build(n); WK = os.environ.get('HOMES_WORK', '/tmp/homes/work/'); pickle.dump(G, open(WK + n + '.pkl', 'wb'), 4); json.dump(s.boxes, open(WK + n + '_boxes.json', 'w')); c = s.tris(); print({k: v for k, v in sorted(c.items(), key=lambda q: -q[1])}); print(sum(c.values()), 'triangles', round(time.time() - t, 1), 's')
    a = np.concatenate([v[0] for v in G.values()]); print('from', a.min(0).round(3), 'to', a.max(0).round(3), 'bad', sum(int((~np.isfinite(v[0])).sum()) for v in G.values()))
