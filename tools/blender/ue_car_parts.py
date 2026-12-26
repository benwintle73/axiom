"""What hangs on the skin of the Unreal cars: wheels, lamps, mirrors, wipers, plates, the cabin and the underside. Everything finds its place by asking the skin."""
from ue_car_skin import *
from ue_car_lib import _rbox
T_ = 2 * PI
def top_pt(s, x, z): return ray(s, np.c_[x, np.full(np.size(x), 1.9), np.broadcast_to(z, np.shape(x))], (0, -1, 0), 1.9)
def side_pt(s, y, z): y, z = np.broadcast_arrays(np.atleast_1d(y), np.atleast_1d(z)); return ray(s, np.c_[np.full(len(y), 1.3), y, z], (-1, 0, 0), 1.3)
def end_pt(s, x, y, e): x, y = np.broadcast_arrays(np.atleast_1d(x), np.atleast_1d(y)); return ray(s, np.c_[x, y, np.full(len(y), e * 2.6)], (0, 0, -e), 1.8)
class Round:
    """a level line round the front (e 1) or tail (e -1) corner at height y(u): P(u), u = |x| + distance back from the end"""
    def __init__(s, F, yf, e): s.F, s.y, s.e = F, yf, e; s.E = F.END[e < 0]; s.z0 = s.E - .80
    def __call__(s, u):
        u = np.atleast_1d(np.array(u, float)); y = s.y(u); a = np.linspace(-.10, PI / 2 + .06, 70); out = []
        for uu, yy in zip(u, y):
            D = np.c_[np.sin(a), 0 * a, s.e * np.cos(a)]; c = np.array([.0, yy, s.e * s.z0]); P = ray(s.F, c + D * 1.2, -D, 1.2, 90); w = P[:, 0] + s.E - s.e * P[:, 2]; k = np.argsort(w); out.append([np.interp(uu, w[k], P[k, j]) for j in range(3)])
        return np.array(out)
def nrm(s, P): return unit(grad(s, P))
# ================================================================ wheels: made round the x axis, outside towards +x, centre at 0
def tyre(R=.345, W=.235, rim=.2413, hi=True):
    h = W / 2; prof = [(rim + .004, -h * .80), (rim + .014, -h * .86), (.270, -h * .955), (.288, -h * .995), (.302, -h), (.316, -h * .975), (.327, -h * .925), (.3345, -h * .86)]  # inner side up to the shoulder
    k = R / .345; prof = [(a * k if a > rim + .02 else a, b) for a, b in prof]; g = []; na = 80 if hi else 28
    def ring(p, seg, **q): return lathe_uv(p, seg, W, R, **q)
    out = [(r, -x) for r, x in prof][::-1]
    if not hi: return ring(prof + [(R, -h * .70), (R, h * .70)] + out, na)
    out = [out[0], out[1], out[2], out[3], (.2925 * k, h * 1.0), (.2915 * k, h * 1.006), (.2895 * k, h * 1.006), (.2885 * k, h * .994)] + out[4:]  # a raised ring round the lettering
    g += [ring(prof, na), ring(out, na)]
    # ribs with grooves between them; the outer ones carry real cuts, the fine ones are in the texture
    dep = .0068; e = [-.62, -.31, 0, .31, .62]; gr = [(-.47, .034), (-.16, .040), (.16, .040), (.47, .034)]; crown = lambda x: R - .0030 * (x / .62) ** 2 * (1 if abs(x) < .7 else 1.2); P = [(crown(-.62), -.62 * h)]
    for c, w in gr: P += [(crown(c - w), (c - w) * h), (crown(c) - dep, (c - w * .62) * h), (crown(c) - dep, (c + w * .62) * h), (crown(c + w), (c + w) * h)]
    P.append((crown(.62), .62 * h)); g.append(ring(P, 88, ang=30))
    n = 68; a = []; d = []
    for i in range(n): p = T_ / n; o = i * p + (.10 * p if i % 3 == 0 else 0); a += [o, o + .80 * p, o + .815 * p, o + .965 * p]; d += [0, 0, 1, 1]
    a, d = np.array(a), np.array(d, float); xs = [(.62, 0), (.632, 1.), (.72, 1.), (.79, .92), (.83, .62), (.86, 0)]; rs = [crown(.62), crown(.632), R - .0044, R - .0062, R - .0080, prof[-1][0]]
    g.append(ring([(prof[-1][0], -.86 * h), (R - .0070, -.80 * h), (R - .0042, -.71 * h), (crown(.62), -.62 * h)], na))  # nobody sees the inner shoulder
    for sg in (1,):
        X = np.array([x for x, _ in xs]) * h * sg; Q = np.zeros((len(xs), len(a), 3))
        for i in range(len(xs)): r = rs[i] - d * dep * .9 * xs[i][1] * (sg > 0); aa = a + sg * .14 * (xs[i][0] - .62); Q[i] = np.c_[np.full(len(a), X[i]), r * np.cos(aa), r * np.sin(aa)]
        q = smooth_N(*weld(Q.reshape(-1, 3), quads(len(xs), len(a), cv=True, flip=sg > 0)), ang=32); g.append(tyre_uv(q, W, R))
    return join(g)
def tyre_uv(g, W, R):
    """round the wheel, and across the section: 0 inner bead, .5 middle of the tread, 1 outer bead"""
    V, T, N = g.V[g.T.ravel()], np.arange(len(g.T) * 3).reshape(-1, 3), g.N[g.T.ravel()]; a = np.arctan2(V[:, 2], V[:, 1]) / T_; t = a.reshape(-1, 3); t = np.where(t.max(1, keepdims=True) - t > .5, t + 1, t); r = np.hypot(V[:, 1], V[:, 2]); h = W / 2; x = V[:, 0]; side = np.clip((R * .97 - r) / (R * .97 - .243), 0, 1); v = np.where(r > R * .968, .5 + .22 * x / (h * .88), np.where(x > 0, .72 + .28 * side, .28 - .28 * side)); U = np.c_[t.ravel(), v]
    K = np.round(np.c_[V * 1e5, N * 200, U * 1e5]).astype(np.int64); _, ix, inv = np.unique(K, axis=0, return_index=True, return_inverse=True); return Geo(V[ix], inv.ravel().reshape(-1, 3), N[ix], U[ix])
def lathe_x(p, seg, ang=35, arc=None):
    p = np.array(p, float); a = np.linspace(0, T_, seg, endpoint=False) if arc is None else np.linspace(*arc, seg); P = np.stack([np.repeat(p[:, 1:], seg, 1), p[:, None, 0] * np.cos(a), p[:, None, 0] * np.sin(a)], 2); return grid(P, cv=arc is None, flip=True, ang=ang)
def lathe_uv(p, seg, W, R, ang=40): return tyre_uv(lathe_x(p, seg, ang), W, R)
class Dish:
    """the outer face of the rim: x = h(radius), with a little crown over each spoke"""
    H = [(0, -.030), (.03, -.030), (.06, -.031), (.09, -.026), (.13, -.014), (.17, -.004), (.21, .003), (.235, .004), (.27, .004)]; N = 5
    def __init__(s, N=5): s.N = N; s.h = Crv(s.H)
    def fold(s, P): p = T_ / s.N; return (np.arctan2(P[:, 2], P[:, 1]) + p / 2 + 20 * PI) % p - p / 2
    def __call__(s, P): r = np.hypot(P[:, 1], P[:, 2]); t = r * s.fold(P); return P[:, 0] - s.h(r) + .0045 * np.clip(1 - (r - .20) / .03, 0, 1) * sstep(.05, .09, r) * (t / .05) ** 2 / (1 + (t / .05) ** 2)
def rim(hi=True, dens=1., N=5, half=(.15, .004, .16), slot=True, lugs=5):
    """N spokes, each `half` = (a, b, c) wide: a r + b - c (r - .15) to either side of its middle; slot: split down the middle"""
    F = Dish(N); C = []; rr = lambda P: np.hypot(P[:, 1], P[:, 2]); p = T_ / F.N; mid = lambda P: rr(P) * (p / 2 - np.abs(F.fold(P)))  # distance from the middle of the gap between two spokes
    t = lambda P: rr(P) * np.abs(F.fold(P)); gap = Edge(F, lambda P: .2165 - rr(P), lambda P: rr(P) - .084, lambda P: (p / 2 - half[0]) * rr(P) - half[1] - mid(P) + half[2] * np.maximum(rr(P) - .15, 0), rad=.016); L_ = Dish(lugs); split = slot; slot = Edge(F, lambda P: .2165 - rr(P), lambda P: rr(P) - .110, lambda P: .0105 + .035 * (rr(P) - .11) - t(P), rad=.008); nut = Edge(F, lambda P: .0135 - np.hypot(*(lambda q: (rr(P) * np.cos(q) - .0572, rr(P) * np.sin(q)))(L_.fold(P))), rad=.004); hub = Edge(F, lambda P: .031 - rr(P))
    r = np.linspace(.0, .2335, 78 if hi else 40)[1:]; a = np.linspace(0, T_, 400 if hi else 200, endpoint=False); q = np.stack([np.zeros((len(r), len(a))), r[:, None] * np.cos(a), r[:, None] * np.sin(a)], 2).reshape(-1, 3); q[:, 0] -= F(q); T = quads(len(r), len(a), cv=True)
    e = All(Not(gap), *([Not(slot)] if split else []), Not(nut), Not(hub)) if hi else Not(gap)
    for v, t_ in biggest(*cut(q, T, e, F, .0025)): v, t_ = fewer(v, t_, F, (1600 if hi else 200) * dens, 3e-4 if hi else 3.5e-3 if N < 7 else 6e-3, .05 if hi else .2); C.append(roll(v, t_, F, e, .0025, 2 if hi else 1, .030))
    # lip, barrel, back of the face
    if hi: prof = [(.2335, .004), (.2375, .0055), (.2400, .0085), (.2460, .0100), (.2505, .0090), (.2525, .0060), (.2520, .0010), (.2470, -.0030), (.2420, -.0040)]
    else: prof = [(.2335, .004), (.2420, .0095), (.2520, .0060), (.2420, -.0040)]
    n = 80 if hi else 20; C.append(lathe_x(prof[::-1], n)); C.append(lathe_x([(.2335, .004), (.2300, -.030), (.2220, -.050), (.2180, -.120), (.2240, -.200), (.2440, -.212)] if hi else [(.2335, .004), (.2200, -.060), (.2440, -.212)], n if hi else 14)); cap = None
    if hi:
        cap = join([lathe_x([(.0305, -.034), (.0305, -.0275), (.0295, -.0262), (.0240, -.0255), (.0232, -.0265), (.0215, -.0268), (.0200, -.0252), (.0001, -.0245)][::-1], 40)]); C.append(lathe_x([(.0335, -.031), (.0335, -.050), (.0005, -.050)][::-1], 32))
        nuts = []
        for i in range(lugs): a = i * T_ / lugs; c = np.array([0, .0572 * np.cos(a), .0572 * np.sin(a)]); nuts += [lathe_x([(.0001, -.032), (.006, -.032), (.0095, -.0345), (.0095, -.052)], 6, ang=20).move(c), lathe_x([(.0160, -.052), (.0001, -.052)][::-1], 12).move(c)]
        return join(C), cap, join(nuts)
    return join(C), None, None
def brake(front=True, hi=True):
    r = .172 if front else .160; n = 60 if hi else 20; D = [lathe_x([(.098, -.062), (.100, -.0605), (r - .002, -.0605), (r, -.062), (r, -.068), (r - .002, -.0695), (.098, -.0695)][::-1], n, 25)]; bell = lathe_x([(.030, -.040), (.070, -.040), (.076, -.044), (.080, -.060), (.100, -.0625)][::-1], 48 if hi else 16); out = {}
    if hi:
        D.append(lathe_x([(.098, -.078), (r, -.078), (r, -.086), (.098, -.086)][::-1], n, 25)); D += [_rbox(.0085, r - .102, .0035, .0005, 0).copy().move((-.0737, (r + .098) / 2, 0)).move(R=Rx(i * T_ / 40)) for i in range(40)]
    a0, a1 = 2.0, 3.15; o = [(np.cos(t) * (r + .014) + .0, np.sin(t) * (r + .014)) for t in np.linspace(a0, a1, 14)] + [(np.cos(t) * .108, np.sin(t) * .108) for t in np.linspace(a1 - .04, a0 + .04, 10)]
    c = plate(o, .032, .006, 3); cal = []
    for x0, s in ((-.052, 1), (-.096, -1)): g = c.copy(); g.V = np.c_[g.V[:, 2] * s * (1 if s > 0 else .8), g.V[:, 0], g.V[:, 1]]; g.N = np.c_[g.N[:, 2] * s, g.N[:, 0], g.N[:, 1]]; g.T = g.T if s > 0 else g.T[:, ::-1]; cal.append(g.move((x0 - (.012 if s > 0 else -.012), 0, 0)))
    if hi:
        o2 = [(np.cos(t) * (r + .016), np.sin(t) * (r + .016)) for t in np.linspace(a0 + .15, a1 - .15, 12)]; cal.append(tube([(-.074, x, y) for x, y in o2], 1, 16, sq=(.013, .046))); cal += [lathe_x([(.0001, -.028), (.007, -.029), (.0075, -.034)], 6, 20).move((0, np.cos(t) * .128, np.sin(t) * .128)) for t in (a0 + .2, a1 - .2)]
    return dict(disc=join(D), hub=bell, caliper=join(cal))
def wheels(s, C, tex=True):
    ty, (ri, cap, nuts) = tyre(s.R, s.TW), rim(**s.WHEEL); hubx = s.HUBX  # middle of the tyre; its outer wall ends flush inside the arch
    for i, a in enumerate(s.AX):
        b = brake(i == 0)
        for sd, sg in (('l', 1), ('r', -1)):
            n = f'wheel_{"fr"[i]}{sd}'; piv = (sg * hubx, s.R, a); C.part(n, piv); C.part(f'hub_{"fr"[i]}{sd}', piv)
            for m, g, dx in (('tyre', ty, 0), ('wheel', ri, .092), ('wheel_cap', cap, .092), ('chrome', nuts, .092)): q = g.copy().move((dx, 0, 0)).move(R=Rx(i * .5 + (sg > 0) * .9)); q = q if sg > 0 else q.move(R=Ry(PI)); C.add(n, m, q.move(piv))
            for m, g in (('disc', b['disc']), ('hub', b['hub']), ('caliper', b['caliper'])): q = g.copy().move((.092, 0, 0)); q = q if sg > 0 else q.mirror(); C.add(f'hub_{"fr"[i]}{sd}' if m == 'caliper' else n, m, q.move(piv))
def liners(s, C):
    """the plastic house round each wheel"""
    r = s.ARCH - .004; xi, xo = s.LIN; g0 = xi - .52
    for a in s.AX:
        an = np.linspace(-.42, PI + .42, 40); P = np.array([[(x, s.R + (r - (.007 if i % 2 and xi + .05 < x < xo - .07 else 0)) * np.sin(t), a + (r - (.007 if i % 2 and xi + .05 < x < xo - .07 else 0)) * np.cos(t)) for x in (xi, xi + .04, xi + .08, xo - .10, xo - .06, xo)] for i, t in enumerate(an)]); C.both('body', 'liner', grid(P, flip=True, ang=50))
        w = [(xi, s.R + r * np.sin(t), a + r * np.cos(t)) for t in an]; C.both('body', 'liner', Geo(np.array(w + [(xi, .2, a)]), np.array([[i + 1, i, len(w)] for i in range(len(w) - 1)]), np.repeat([[1., 0, 0]], len(w) + 1, 0)))
        C.both('body', 'under', join([tube([(.80, s.R, a), (.50, s.R, a)], .024, 14), tube([(.72, s.R - .10, a), (.40, s.R - .11, a + .10)], .019, 10), tube([(.72, s.R - .10, a), (.40, s.R - .11, a - .12)], .019, 10), rbox((.715, s.R, a), (.055, .24, .10), .02, 4), tube([(.66, s.R - .02, a - .02), (.60, s.R + .30, a - .03)], .026, 14)]).move((g0, 0, 0)))
# ================================================================ lamps
def bucket(s, v, t, depth, mat, C, name, two=True):
    N = nrm(s, v); W = v - N * depth; G = [Geo(W, t, N)]
    for L in loops(t): p, n = v[L] - N[L] * .003, N[L]; P = np.array([p, p - n * depth * .5, W[L]]); g = grid(P, cv=True, ang=30).flip(); G.append(g)
    (C.both if two else C.add)(name, mat, join(G))
def along(s, y, e, u, d): Q = Round(s, y, e); P = Q(u); return P - nrm(s, P) * np.reshape(d, (-1, 1)) if np.ndim(d) else P - nrm(s, P) * d
def ribbon(P, up, w, h): return tube(P, 1, 8, sq=(w, h))
def projector(s, C, P, n, w, h):
    """one low-beam module: frame, reflector cup, thick lens"""
    from shapely.geometry import Polygon
    R = frame(n); c = P; o = rrect(w, h, .014); C.both('body', 'chrome', plate(Polygon(o, [rrect(w - .008, h - .008, .011)]), .014, .0015, 1).move(c, R)); k = np.array(rrect(w - .008, h - .008, .011, 5)); C.both('body', 'lamp_clear', grid(np.array([np.c_[k * f, np.full(len(k), z)] for f, z in ((1, .0), (.96, .007), (.80, .0135), (.5, .0175), (.02, .019))]), cv=True, ang=60).move(c, R))
    C.both('body', 'chrome', grid(np.array([np.c_[k[:, 0] * f, k[:, 1] * f2, np.full(len(k), z)] for f, f2, z in ((1, 1, .004), (.90, .86, -.006), (.74, .66, -.016), (.60, .46, -.020))]), cv=True, ang=60).flip().move(c, R)); C.both('body', 'chrome', plate(rrect(w * .62, h * .50, .003), .002, 0).move(c - R[:, 2] * .0215, R)); C.both('body', 'lamp_white', join([plate(rrect(w * .155, h * .30, .002), .003, .001, 1).move(c - R[:, 2] * .0200 + R[:, 0] * i * w, R) for i in (-.19, 0, .19)]))
def lamps(s, C, lens, lt, lb, tt, tb, bx):
    # front: a deep black house, two square projectors, a running light that hooks up at the outer end, amber above it
    v, t = lens['lamp']; bucket(s, v, t, .085, 'lamp_in', C, 'body'); ym = lambda u: (lt(u) + lb(u)) / 2 + .008
    for uu, w, h in ((.680, .118, .066), (.832, .112, .062)): P = along(s, ym, 1, [uu, uu + .004], .046); n = nrm(s, P[:1])[0] * (.45, 0, 1); projector(s, C, P[0], n, w, h)
    y1 = lambda u: lb(u) + .0125 + .060 * sstep(1.05, 1.235, u); u = np.linspace(.60, 1.235, 40); C.both('body', 'lamp_white', tube(along(s, y1, 1, u, .014), 1, 8, sq=(.0040, .0040))); C.both('body', 'chrome', tube(along(s, lambda u: y1(u) - .0068, 1, u, .017), 1, 8, sq=(.0010, .012)))
    C.both('body', 'lamp_amber', tube(along(s, lambda u: lt(u) - .016, 1, np.linspace(.945, 1.215, 20), .018), 1, 8, sq=(.0030, .0042))); C.both('body', 'chrome', tube(along(s, lambda u: lt(u) - .023, 1, np.linspace(.93, 1.225, 20), .024), 1, 8, sq=(.0010, .013)))
    for i in range(7): uu = .955 + i * .030; P = along(s, lambda u: (lt(u) + lb(u)) / 2 + .004, 1, [uu] * 2, .050); n = nrm(s, P[:1])[0]; C.both('body', 'chrome', _rbox(.0025, float(lt(uu) - lb(uu)) * .42, .034, .0008, 2).copy().move(P[0], frame(n)))
    # tail: a separate lamp each side, split by the boot line: a bright loop round two rows of blocks, clear reversing lamp inside
    v, t = lens['tail']; bucket(s, v, t, .045, 'lamp_back', C, 'body'); v, t = lens['tailc']; bucket(s, v, t, .040, 'lamp_back', C, 'boot'); v, t = lens['refl']; bucket(s, v, t, .004, 'lamp_block', C, 'body'); a, b = float(bx(.84)) + .070, 1.185
    lp = lambda y, u, d=.010, r=.0042: tube(along(s, y, -1, u, d), r, 8); u = np.linspace(a, b, 30); q = np.linspace(0, 1, 7); T_o = lambda k: lambda u: tt(u) - .017 - (tt(u) - tb(u) - .034) * k
    C.both('body', 'lamp_glow', join([lp(T_o(0), u), lp(T_o(1), u), tube(np.array([along(s, T_o(k), -1, [b], .010)[0] for k in q]), .0042, 8)])); a2 = float(bx(.84)) + .020; u2 = np.linspace(.535, a2, 9); C.both('boot', 'lamp_glow', join([lp(T_o(0), u2), lp(T_o(1), u2), tube(np.array([along(s, T_o(k), -1, [.535], .010)[0] for k in q]), .0042, 8)]))
    for row in (.32, .68):
        for i in range(13): uu = a + .012 + i * .033; P = along(s, T_o(row), -1, [uu] * 2, .024); n = nrm(s, P[:1])[0]; C.both('body', 'lamp_block' if row < .5 or i < 7 else 'lamp_amber', _rbox(.028, .026, .012, .002, 2).copy().move(P[0], frame(n)))
    for i in range(3): P = along(s, T_o(.5), -1, [.556 + i * .032] * 2, .022); n = nrm(s, P[:1])[0]; C.both('boot', 'lamp_led', _rbox(.028, .058, .012, .003, 2).copy().move(P[0], frame(n)))
# ================================================================ outside bits
def ellip(c, r, e=(.55, .55), n=(28, 20), warp=None):
    """rounded shell of radii r; small exponents are boxier"""
    f = lambda c_, p: np.sign(c_) * np.abs(c_) ** p; a = np.linspace(0, T_, n[0], endpoint=False); b = np.linspace(-PI / 2, PI / 2, n[1]); A, B = np.meshgrid(a, b, indexing='ij'); P = np.stack([f(np.cos(B), e[1]) * f(np.cos(A), e[0]), f(np.sin(B), e[1]), f(np.cos(B), e[1]) * f(np.sin(A), e[0])], 2) * r; P = warp(P) if warp else P; return grid(P + np.array(c), cu=True, ang=70)
def door_frames(s, C, Q, take):
    """the channel round each side pane: it belongs to the door, so an open door keeps the outline of its window"""
    for n, d in (('gl_f', 'door_f%s'), ('gl_r', 'door_r%s')):
        for v, t in take(Q[n], ((.3, .7, -1.7), (2, 1.5, 1.3)), .002):
            v, t = thin_edges(v, t, 6e-4, .06)
            for L in loops(t):
                p = v[L]; _, o, m = Q[n](p); S = [(.004, .0058), (-.013, .0058), (-.014, .012), (-.012, .032), (.004, .036)]; C.both(d, 'trim', grid(np.array([p + o * a - m * b for a, b in S] + [p + o * .004 - m * .0058]), cv=True, ang=40))
def jambs(s, C, Q, take):
    """what an open door shows: the pressed edge of the opening, the post between the doors, kick panels"""
    e = Any(Q['door_f'], Q['door_r'], rad=.004)
    for v, t in take(e, ((.3, .1, -1.6), (2, 1.1, 1.2)), -.004):
        v, t = thin_edges(v, t, 8e-4, .07)
        for L in loops(t):
            p = v[L]; _, o, m = e(p); S = [(.0, .020), (.0, .030), (-.004, .092), (-.018, .096), (-.018, .125)]; P = np.array([p + o * a - m * b for a, b in S]); up = (p[:, 1] > .80) & (np.abs(o[:, 2]) < .6); k = len(L); T = quads(len(S), k, cv=True); j = T % k; T = T[~(up[j].all(1))]; g = smooth_N(*compact(P.reshape(-1, 3), T), ang=35); C.both('body', 'paint', g)
            w = np.array([p + o * .001 - m * .094, p - o * .012 - m * .088, p - o * .020 - m * .098, p - o * .014 - m * .106]); T = quads(4, k, cu=True, cv=True); T = T[~(up[T % k].all(1))]; C.both('body', 'rubber', smooth_N(*compact(w.reshape(-1, 3), T), ang=80))
    y = np.r_[np.linspace(.27, .84, 7), np.linspace(.93, s.POST, 6)]; z = np.interp(y, [.2, .5, .8, .95, 1.3], [-.264, -.287, -.320, -.320, -.320]); p = side_pt(s, y, z); m = nrm(s, p); m[:, 2] = 0; m = unit(m); up = y > .9; W = lambda S, d: np.array([[p[i] + (0, 0, a) - m[i] * (b + (.010 if up[i] else 0)) for i in range(len(y))] for a, b in S])
    C.both('body', 'paint', grid(W([(.012, .090), (.017, .040), (.015, .033), (-.015, .033), (-.017, .040), (-.012, .090)], 0), ang=40)); q = W([(.014, .088), (.030, .092), (.034, .108), (.026, .124), (-.026, .124), (-.034, .108), (-.030, .092), (-.014, .088)], 0); g = grid(q, ang=50); C.both('body', 'interior_soft', Geo(*compact(g.V, g.T, g.N)[:2], N=compact(g.V, g.T, g.N)[2]))
    C.both('body', 'interior_plastic', rbox((.712, .52, .965), (.030, .66, .26), .008, 2)); C.both('body', 'interior_plastic', rbox((.700, .50, -1.17), (.035, .62, .20), .008, 2)); C.both('body', 'trim', b2((.70, .246, -1.10), (.800, .262, .88), .003))
def mirrors(s, C):
    p = side_pt(s, .842, .735)[0]; c = p + (.150, .062, -.035); wp = lambda P: np.stack([P[..., 0], P[..., 1] * (1 - .22 * P[..., 0] / .105), P[..., 2] * (1 + .15 * P[..., 0] / .1) - .20 * np.abs(P[..., 0] + .0)], 2)
    g = ellip(c, (.108, .058, .062), (.62, .62), (40, 28), wp); keep = lambda g, m: Geo(*compact(g.V, g.T[m], g.N)[:2], N=compact(g.V, g.T[m], g.N)[2]); z = g.V[g.T].mean(1); back = z[:, 2] < c[2] - .058 - .20 * (z[:, 0] - c[0]); y = z[:, 1] < c[1] - .030
    C.both('door_f%s', 'paint', keep(g, ~back & ~y)); C.both('door_f%s', 'trim', keep(g, ~back & y)); o = rrect(.172, .088, .030, 7); m = plate(o, .003, .001, 1).move(c + (.003, -.002, -.054), Ry(PI + .20) @ Rx(.02)); C.both('door_f%s', 'chrome', m); C.both('door_f%s', 'trim', plate(rrect(.196, .106, .040, 7), .010, .002, 1).move(c + (.003, -.002, -.042), Ry(PI + .20)))
    C.both('door_f%s', 'trim', tube(bez([p + (-.03, -.004, .015), p + (.03, .006, .012), p + (.07, .030, -.004), c + (-.03, -.030, -.006)], 9), 1, 16, sq=(.036, .013))); b = [c + (x, .004 - .02 * abs(x), .067 + -.20 * abs(x)) for x in np.linspace(-.02, .092, 9)]; C.both('door_f%s', 'lamp_amber', tube(b, 1, 8, sq=(.0035, .0035)))
def base_z(s, x, up=.02):
    """how far forward the windscreen reaches at x"""
    z = np.linspace(.7, 1.45, 151); P = top_pt(s, np.full(151, x), z); l = s.low(P); return float(z[np.argmax(l < up)])
def wipers(s, C):
    for x0, x1, lift in ((.60, .02, 0.), (-.05, -.60, .012)):
        pv = top_pt(s, np.array([x0]), base_z(s, x0) + .012)[0] + (0, .004, 0); X = np.linspace(x0 - .05, x1, 26); Z = np.array([base_z(s, x) - .022 - .030 * i / 25 for i, x in enumerate(X)]); Z = np.polyval(np.polyfit(X, Z, 3), X); P = top_pt(s, X, Z); N = nrm(s, P); C.add('body', 'rubber', tube(P + N * .007, 1, 6, sq=(.0022, .0055))); C.add('body', 'trim', tube(P + N * .0165, 1, 8, sq=(.0062, .0042)))
        m = len(X) // 2; q = P[m] + N[m] * .030; arm = bez([pv + (0, .010, 0), pv + (-.05, .016, -.006), (pv + q) / 2 + (0, .012, .012), q], 14); C.add('body', 'trim', tube(arm, 1, 10, sq=(.0085, .0045))); C.add('body', 'trim', lathe([(.017, -.02), (.017, .012), (.013, .017), (.0001, .018)], 20, at=pv)); C.add('body', 'trim', rbox(P[m] + N[m] * .022, (.045, .012, .016), .004))
def number_plate(C, name, c, tilt, back, holder=True):
    R = (Ry(PI) if back else np.eye(3)) @ Rx(-tilt); g = plate(rrect(.3048, .1524, .012, 6), .0014, .0006, 2); g.U = g.V[:, :2] / (.3048, .1524) + .5; C.add(name, 'plate', g.move(c, R)); holder and C.add(name, 'trim', plate(rrect(.325, .172, .014, 6), .006, .002, 2).move(np.array(c) - R[:, 2] * .0065, R))
    for x in (-.089, .089): C.add(name, 'chrome', lathe([(.0055, 0), (.005, .0018), (.0001, .0022)], 10).move(R=Rx(PI / 2)).move((x, .062, .001)).move(c, R))
def ends(s, C, Q, take):
    """what is seen through the openings of the bumpers, plates, sensors, badges of nobody"""
    zf = end_pt(s, 0., .30, 1)[0, 2]; g = []
    for y in np.linspace(.222, .378, 8): x = np.linspace(-.62, .62, 25); P = end_pt(s, x, np.full(25, y), 1); C.add('body', 'trim', tube(P - np.c_[0 * x, 0 * x, 0 * x + .040], 1, 6, sq=(.010, .0016)))
    for x in np.linspace(-.58, .58, 30): P = end_pt(s, np.full(5, x), np.linspace(.215, .385, 5), 1); C.add('body', 'trim', tube(P - (0, 0, .046), .0018, 4, caps=False))
    x = np.linspace(-.66, .66, 21); P = end_pt(s, x, np.full(21, .30), 1); C.add('body', 'under', grid(np.array([P * (1, 0, 1) + (0, y, -.085) for y in (.19, .41)]), flip=False)); C.add('body', 'under', join([rbox((0, .30, 1.98), (1.0, .20, .03), .004)]))
    v, t = take(Q['band'], ((-1, .5, 1.5), (1, .9, 2.4)), 0.)[0]; v, t = fewer(v, t, s, 200, 4e-4, .06); bucket(s, v, t, .075, 'under', C, 'body', False)  # upper grille: a deep box with slats
    for i, y in enumerate(np.linspace(.605, .684, 5)): x = np.linspace(-.41 - .55 * (y - .610), .41 + .55 * (y - .610), 25); P = end_pt(s, x, np.full(25, y), 1); C.add('body', 'gloss', tube(P - (0, 0, .024), 1, 8, sq=(.0125, .0032)))
    for x in np.linspace(-.38, .38, 11): P = end_pt(s, np.full(2, x), np.array([.590, .698]), 1); C.add('body', 'trim', tube(P - (0, 0, .044), 1, 6, sq=(.0022, .010), caps=False))
    v, t = take(Q['vent'], ((0, .2, 1.3), (1.2, .6, 2.4)), 0.)[0]; v, t = fewer(v, t, s, 90, 4e-4, .06); bucket(s, v, t, .034, 'trim', C, 'body'); P = along(s, lambda u: np.full(np.shape(u), .334), 1, [.868, .870], .030); R = frame(nrm(s, P[:1])[0] * (.6, 0, 1)); C.both('body', 'chrome', lathe([(.0340, .001), (.0345, .012), (.0365, .013), (.0370, 0)][::-1], 28).move(R=Rx(PI / 2)).move(P[0], R)); C.both('body', 'chrome', lathe([(.034, .008), (.024, .000), (.008, -.004), (.0001, -.004)][::-1], 24).move(R=Rx(PI / 2)).move(P[0], R)); C.both('body', 'lamp_clear', lathe([(.0342, .0100), (.022, .0135), (.0001, .0150)], 24).move(R=Rx(PI / 2)).move(P[0], R))
    # front plate on its bracket, rear one in its recess with two small lamps
    P = end_pt(s, np.zeros(2), np.array([.476, .500]), 1); n = nrm(s, P[:1])[0]; number_plate(C, 'body', P[0] + n * .012, -np.arctan2(n[1], n[2]) * -1., False)
    P = end_pt(s, np.zeros(2), np.array([.722, .707]), -1); N = nrm(s, P); base = P[0] - N[0] * .018; w = plate(rrect(.44, .20, .03, 6), .002, 0); tl = np.arctan2(N[0, 1], -N[0, 2]); R = Ry(PI) @ Rx(-tl); C.add('boot', 'trim', w.move(base, R)); number_plate(C, 'boot', base + N[0] * .010, tl, True); C.add('boot', 'trim', rbox(base + N[0] * .010 + (0, .083, 0), (.20, .012, .020), .003)); [C.add('boot', 'lamp_led', rbox(base + N[0] * .012 + (x, .0765, 0), (.03, .003, .010), .001)) for x in (-.06, .06)]
    for e, xs, y in ((1, (.24, .56, .76), .470), (-1, (.22, .55, .76), .47)):
        for x in xs: p = end_pt(s, np.array([x, x]), np.array([y, y]), e); n = nrm(s, p[:1])[0]; R = frame(n); C.both('body', 'paint', lathe([(.0090, -.003), (.0090, .0004), (.0084, .0010), (.0001, .0012)], 20).move(R=Rx(PI / 2)).move(p[0], R)); C.both('body', 'gloss', lathe([(.0106, -.002), (.0106, .0002), (.0090, .0004)], 20).move(R=Rx(PI / 2)).move(p[0], R))
    p = end_pt(s, np.zeros(2), np.array([.7195, .7195]), 1); n = nrm(s, p[:1])[0]; R = frame(n); C.add('body', 'lamp_clear', lathe([(.0085, 0), (.008, .002), (.005, .0035), (.0001, .004)], 20).move(R=Rx(PI / 2)).move(p[0], R)); C.add('body', 'gloss', plate(rrect(.05, .021, .007), .003, .001).move(p[0] - n * .0012, R))
    q = top_pt(s, np.zeros(6), np.linspace(-1.02, -1.20, 6) * 1.)  # the aerial on the roof
    fin = [];
    for i, (z, h, w) in enumerate(((-.86, .001, .003), (-.90, .012, .014), (-.95, .026, .019), (-1.0, .036, .018), (-1.03, .038, .012), (-1.04, .034, .003))): p = top_pt(s, np.zeros(2), z)[0]; fin.append([(w * np.cos(t) * (1 - .75 * np.sin(t)), p[1] - .002 + h * np.sin(t), z) for t in np.linspace(0, PI, 13)])
    C.add('body', 'paint', grid(np.array(fin), flip=True, ang=50))
    for i in range(5): x = (i - 2) * .17; C.add('body', 'trim', plate([(-.02, .035), (.085, .020), (.085, .075), (-.02, .075)], .012, .002, 1).move((x, .222, -2.10), Ry(PI / 2)))
def underside(s, C):
    f = float(s.fl(0.)); C.add('body', 'under', rbox((0, f - .002, 0), (1.30, .035, 1.72), .012)); [C.add('body', 'under', rbox((x, f - .021, 0), (.05, .012, 1.66), .004)) for x in np.linspace(-.55, .55, 7)]; [C.add('body', 'under', lathe([(.0001, -.010), (.008, -.010), (.009, -.004), (.009, .002)], 8, at=(sx * .60, f - .012, z))) for sx in (-1, 1) for z in np.linspace(-.8, .8, 9)]
    for z in (1.06, -1.02): C.add('body', 'under', join([tube([(-.56, f - .012, z), (.56, f - .012, z)], 1, 6, sq=(.012, .004))] + [lathe([(.0001, -.009), (.007, -.009), (.012, -.004), (.012, .003)], 8, at=(x, f - .008, z + q)) for x in np.linspace(-.5, .5, 6) for q in (-.03, .03)]))
    for x in (.66, -.66): [C.add('body', 'rubber', b2((x - .03, f - .024, z - .04), (x + .03, f + .004, z + .04), .004)) for z in (.78, -.80)]
    for a in s.AX: C.add('body', 'under', rbox((0, s.R - .08, a), (.84, .10, .34), .03, 4)); C.add('body', 'under', tube([(-.5, s.R - .115, a + .2), (0, s.R - .125, a + .24), (.5, s.R - .115, a + .2)], .013, 8))
# ================================================================ cabin
def seam(P, n, lift=.0012, dash=.0105, gap=.0055, r=.00085):
    """a row of stitches along a line that lies on a surface with normals n"""
    P, n = np.array(P, float), np.broadcast_to(np.array(n, float), np.shape(P)); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; k = int(s[-1] / (dash + gap)); a = np.arange(k) * (dash + gap); I = lambda t, Q: np.stack([np.interp(t, s, Q[:, j]) for j in range(3)], 1); A, B, N = I(a, P), I(a + dash, P), unit(I(a + dash / 2, n)); d = unit(B - A); w = np.cross(N, d); V = []; M = (A + B) / 2 + N * (lift + r)
    V = np.stack([A - w * r, A + w * r, M + w * r * .6, M - w * r * .6, B - w * r, B + w * r], 1); T = np.array([[0, 3, 2], [0, 2, 1], [3, 4, 5], [3, 5, 2], [0, 4, 3], [1, 2, 5]]); return Geo(V.reshape(-1, 3), (T[None] + np.arange(k)[:, None, None] * 6).reshape(-1, 3), np.repeat(N, 6, 0))
def cushion(L, W, th, bol, seams=(.52,), nose=.0, n=(24, 20), taper=None, pleat=0, inset=.0):
    """upholstered pad lying on xz, front towards +z, top at +y: a crowned middle, raised bolsters, sewn grooves. Returns pad, stitches"""
    a = np.linspace(-1, 1, n[0]); a = np.sign(a) * (1 - (1 - np.abs(a)) ** 1.35); b = np.linspace(0, 1, n[1]); b = .5 - .5 * np.cos(PI * b); b = .35 * b + .65 * np.linspace(0, 1, n[1])
    def pt(u, v):
        w = W / 2 * (taper(v) if taper else 1); e = np.minimum(1, (1 - np.abs(u)) / .16); f = np.minimum(1, np.minimum(v, 1 - v) / .07); rd = lambda q: np.sqrt(np.maximum(0, 1 - (1 - q) ** 2)); y = th * (.45 + .55 * rd(e) * rd(f)) + bol * np.exp(-((np.abs(u) - .80) / .17) ** 2) * sstep(0, .18, v) * sstep(1, .82, v) * rd(e) - .010 * np.maximum(0, 1 - np.abs(u) / .5) ** 1 * 0
        for q in seams: y = y - .006 * np.exp(-((np.abs(u) - q) * w / .0065) ** 2)
        if pleat: m = np.abs(u) < seams[0] - .01; ph = (v - .10) * pleat; y = y - np.where(m & (v > .08) & (v < .92), .0045 * np.exp(-((((ph % 1) - .5) * L / pleat) / .006) ** 2), 0)
        return np.stack([u * w, y + nose * v ** 3 * 0, (v - .5) * L], -1)
    U, V_ = np.meshgrid(a, b, indexing='ij'); P = pt(U, V_); g = [grid(P, flip=True, ang=75)]; rim_ = np.concatenate([P[:, 0], P[-1, 1:], P[-2::-1, -1], P[0, -2:0:-1]]); lo = rim_ * (.97, 0, .97); g.append(grid(np.array([rim_, (rim_ + lo) / 2 * (1.012, 1, 1.012), lo]), cv=True, ang=60)); st = []
    for q in seams:
        for sg in (-1, 1):
            for o in (-.010, .010): t = np.linspace(.09, .91, 60); u = np.full(60, sg * (q + o / (W / 2))); Q = pt(u, t); st.append(seam(Q, (0, 1, 0)))
    if g[1].N[len(g[1].N) // 2] @ (g[1].V[len(g[1].N) // 2] * (1, 0, 1)) < 0: g[1].flip()
    return join(g), join(st)
def seat(C, name, x, z, rec=.38, y=.255, W=.53, front=True, leather='interior_leather'):
    """one front seat: base, cushion, back, headrest, belt buckle"""
    c, st = cushion(.54, W, .125, .040, (.50,), pleat=5); R = Rx(-.10); at = np.array([x, y + .06, z]); C.add(name, leather, c.move(at, R)); C.add(name, 'interior_stitch', st.move(at, R)); C.add(name, 'interior_plastic', rbox((x, y + .035, z), (W - .03, .10, .50), .03, 4)); [C.add(name, 'chrome', rbox((x + q, y - .045, z), (.035, .03, .54), .004)) for q in (-.19, .19)]; [C.add(name, 'under', rbox((x + q, y - .02, z + w), (.02, .07, .06), .004)) for q in (-.19, .19) for w in (-.18, .18)]
    b, sb = cushion(.66, W - .01, .105, .052, (.48,), pleat=6, taper=lambda v: 1 - .20 * sstep(.45, 1, v) - .04 * sstep(.25, 0, v)); RB = Rx(-PI / 2 - rec) @ np.diag([1, 1, 1.]); up = np.array([0, np.cos(rec), -np.sin(rec)]); ax = np.stack([np.array([1., 0, 0]), np.cross(up, (1., 0, 0)), up], 1); fwd = ax[:, 1]; ax = ax if fwd[2] > 0 else ax * (1, -1, 1); root = np.array([x, y + .13, z - .255]); m = root + up * .33 - ax[:, 1] * .045
    def put(g): g = g.move(m, ax); return g if np.linalg.det(ax) > 0 else Geo(g.V, g.T[:, ::-1], g.N)
    C.add(name, leather, put(b)); C.add(name, 'interior_stitch', put(sb)); bk = ellip((0, 0, 0), (W * .455, .055, .325), (.45, .45), (32, 20)); C.add(name, 'interior_plastic', put(bk))
    h, sh = cushion(.205, .285, .085, .012, (.62,), n=(26, 22)); q = root + up * .775 - ax[:, 1] * .030; g = h.move(q, ax); C.add(name, leather, g if np.linalg.det(ax) > 0 else Geo(g.V, g.T[:, ::-1], g.N)); C.add(name, leather, ellip(q, (.135, .045, .096), (.5, .5), (24, 16)).move(-q).move(q, ax) if np.linalg.det(ax) > 0 else None); [C.add(name, 'chrome', tube([q + (o, 0, 0) - up * .16, q + (o, 0, 0) - up * .05], .006, 8)) for o in (-.065, .065)]
    C.add(name, 'interior_plastic', rbox((x - np.sign(x) * (W / 2 + .018), y + .115, z - .19), (.022, .11, .035), .006)); C.add(name, 'lamp_block', rbox((x - np.sign(x) * (W / 2 + .018), y + .1705, z - .19), (.014, .002, .022), .0006))
def bench(C, z=-.93, y=.265, xw=1.24):
    n = 'body'; c, st = cushion(.50, xw, .13, .010, (.36, .92), n=(36, 20), pleat=0); at = np.array([0, y + .05, z]); C.add(n, 'interior_leather', c.move(at, Rx(-.12))); C.add(n, 'interior_stitch', st.move(at, Rx(-.12))); rec = .46; up = np.array([0, np.cos(rec), -np.sin(rec)]); ax = np.stack([np.array([1., 0, 0]), np.array([0, np.sin(rec), np.cos(rec)]), up], 1); f = lambda g: Geo(g.V, g.T[:, ::-1], g.N); m = np.array([0, y + .10, z - .22]) + up * .33 - ax[:, 1] * .06
    b, sb = cushion(.64, xw, .12, .012, (.36, .92), n=(36, 20)); C.add(n, 'interior_leather', f(b.move(m, ax))); C.add(n, 'interior_stitch', f(sb.move(m, ax)))
    for x in (-.40, 0, .40): q = m + up * .385 + (x, 0, 0) + ax[:, 1] * .02; h, sh = cushion(.13, .24 if x else .20, .075, .006, (.7,), n=(22, 18)); C.add(n, 'interior_leather', f(h.move(q, ax))); C.add(n, 'interior_leather', ellip((0, 0, 0), (.112 if x else .095, .035, .062), (.5, .5), (20, 12)).move(q, ax).flip())
def belt(C, name, s):  # hangs from the pillar down to the sill
    a = np.array([.655, s.BELT, -.325]); b = np.array([.735, .36, -.36]); P = bez([a, a + (.018, -.10, .01), (a + b) / 2 + (.016, 0, .015), b + (0, .1, 0), b], 14); C.both(name, 'belt', tube(P, 1, 8, sq=(.0009, .0235))); C.both(name, 'interior_plastic', rbox(a + (.006, .012, 0), (.022, .05, .070), .008, 4)); C.both(name, 'chrome', rbox(P[7] + (-.004, 0, 0), (.003, .055, .040), .001)); C.both(name, 'interior_plastic', rbox(b, (.03, .06, .07), .008))
def dash(s, C):
    X = np.linspace(-.755, .755, 45); bow = lambda x: -.075 * (x / .75) ** 2; ed = lambda x: 1 - .0 * x
    def loft(pts, mat, lim=None, ang=55):
        q = bez(pts, len(pts) * 5); P = np.array([[(x, y, z + bow(x)) for y, z in q] for x in (X if lim is None else np.linspace(*lim, 24))]); C.add('body', mat, grid(P, flip=False, ang=ang))
    loft([(.845, 1.15), (.868, 1.02), (.886, .88), (.884, .74), (.876, .675), (.855, .660), (.838, .672), (.832, .700)], 'interior_soft'); loft([(.833, .698), (.812, .706), (.800, .706)], 'interior_plastic'); loft([(.801, .7055), (.796, .690), (.780, .683), (.760, .688), (.752, .700)], 'interior_trim'); loft([(.752, .699), (.742, .700), (.730, .688), (.68, .678), (.60, .705), (.50, .78), (.40, .86), (.24, .95)], 'interior_plastic')
    from shapely.geometry import Polygon; pr = np.concatenate([bez(q, 14) for q in ([(.845, 1.15), (.868, 1.02), (.886, .88), (.884, .74), (.876, .675), (.855, .660), (.838, .672), (.832, .700)], [(.801, .7055), (.796, .690), (.780, .683), (.760, .688), (.752, .700)], [(.752, .699), (.742, .700), (.730, .688), (.68, .678), (.60, .705), (.50, .78), (.40, .86), (.24, .95)])] + [np.array([(.24, 1.15)])])
    pg = Polygon(np.c_[-pr[:, 1], pr[:, 0]]); end = plate(pg, .006, .002, 1); C.both('body', 'interior_plastic', end.move((.7525, 0, bow(.755)), Ry(PI / 2)))
    st = bez([(.876, .675), (.872, .672)], 2); [C.add('body', 'interior_stitch', seam([(x, .8835, .705 + dz + bow(x)) for x in X], (0, 1, 0))) for dz in (0, .012)]
    # air slots: one long blade line across the car
    for y in (.806, .813, .820): C.add('body', 'interior_trim', tube([(x, y, .701 + bow(x)) for x in np.linspace(-.70, .70, 30)], 1, 6, sq=(.0010, .006)))
    # screens
    def scr(c, w, h, yaw, tilt, r=.014): R = Ry(PI + yaw) @ Rx(-tilt); g = plate(rrect(w, h, r, 6), .009, .0025, 2); C.add('body', 'gloss', g.move(c, R)); q = Geo(np.array([(-w / 2 + .008, -h / 2 + .008, .0092), (w / 2 - .008, -h / 2 + .008, .0092), (w / 2 - .008, h / 2 - .008, .0092), (-w / 2 + .008, h / 2 - .008, .0092)]), np.array([[0, 1, 2], [0, 2, 3]]), np.repeat([[0, 0, 1.]], 4, 0), np.array([(0, 0), (1, 0), (1, 1), (0, 1)], float)); return q.move(c, R)
    q = scr(np.array([0, .872, .625]), .40, .225, -.06, .16); q.U = q.U * (1, .72) + (0, .28); C.add('body', 'screen', q); C.add('body', 'interior_plastic', rbox((0, .80, .665), (.12, .10, .03), .01)); q = scr(np.array([.375, .900, .640]), .29, .095, .0, .12, .012); q.U = q.U * (1, .28); C.add('body', 'screen', q); C.add('body', 'interior_plastic', rbox((.375, .872, .665), (.20, .05, .05), .012))
    # wheel
    c = np.array([.375, .765, .455]); R = frame((0, .42, -.92)); t = np.linspace(0, T_, 72, endpoint=False); e = .72; f = lambda v: np.sign(v) * np.abs(v) ** e; ring = np.c_[.182 * f(np.cos(t)) * .98, .170 * f(np.sin(t)), 0 * t]; C.add('body', 'interior_leather', tube(ring, .0150, 16, closed=True).move(c, R)); C.add('body', 'interior_stitch', seam(np.r_[ring, ring[:1]] * .915 + (0, 0, .004), (0, 0, 1), .0005).move(c, R))
    hubp = [(x, y) for x, y in rrect(.165, .125, .035, 7)]; C.add('body', 'interior_plastic', plate(hubp, .038, .012, 4).move(c - R[:, 2] * .030, R)); [C.add('body', 'interior_plastic', tube([(a[0], a[1], -.014), (b[0], b[1], -.004)], 1, 12, sq=(.021, .0085)).move(c, R)) for a, b in (((-.06, .005), (-.176, .020)), ((.06, .005), (.176, .020)), ((0, -.04), (0, -.165)))]; [C.add('body', 'gloss', plate(rrect(.045, .032, .008), .004, .001).move(c + R @ np.array([x, .008, .004]), R)) for x in (-.115, .115)]
    C.add('body', 'interior_plastic', tube([c - R[:, 2] * .03, c - R[:, 2] * .26], .034, 16)); [C.add('body', 'interior_plastic', tube(bez([c + R @ np.array([sx * .03, .01, -.06]), c + R @ np.array([sx * .10, .03, -.055]), c + R @ np.array([sx * .16, .045, -.045])], 8), 1, 10, sq=(.010, .006))) for sx in (-1, 1)]
    for x, w in ((.42, .055), (.30, .10)): C.add('body', 'interior_plastic', rbox((x, .335, .86), (w, .10, .012), .004, 2, Rx(-.45))); C.add('body', 'under', tube([(x, .38, .885), (x, .56, .95)], .008, 8))
    # between the seats
    con = bez([(.245, 0), (.56, 0), (.605, .0), (.61, .012)], 8); C.add('body', 'interior_plastic', rbox((0, .40, .16), (.205, .30, .92), .03, 4)); C.add('body', 'interior_leather', rbox((0, .565, -.13), (.200, .055, .33), .024, 6)); C.add('body', 'interior_stitch', join([seam([(x, .5925, z) for z in np.linspace(-.27, .01, 12)], (0, 1, 0)) for x in (-.070, .070)])); C.add('body', 'interior_trim', rbox((0, .5525, .28), (.165, .006, .42), .002)); [C.add('body', 'interior_plastic', lathe([(.0001, -.045), (.036, -.045), (.038, .004), (.042, .0065), (.045, .004), (.045, 0)][::-1], 28, at=(.0, .556, z)).flip()) for z in (.16, .27)]; C.add('body', 'gloss', rbox((0, .557, .42), (.12, .006, .085), .002))
def lining(s, C, Q, take, saloon=True):
    """floor, door cards, pillars and headlining"""
    C.add('body', 'interior_carpet', rbox((0, .205, .02), (1.44, .03, 1.95), .004)); C.add('body', 'interior_carpet', rbox((0, .40, 1.02), (1.40, .45, .03), .01, 2, Rx(.35))); C.both('body', 'interior_plastic', rbox((.735, .235, -.12), (.10, .07, 2.0), .012))
    E = lambda *r, rad=.01: Edge(s, *r, rad=rad); Yp = lambda P: P[:, 1]
    for n, (za, zb) in (('f', (-.262, .845)), ('r', (-1.02, -.34))):
        d = 'door_%s%%s' % n; q = Q['door_' + n]
        def card(e, dep, mat, fl=.012, cnt=700, box=((.3, .2, -1.6), (2, .93, 1.2))):
            for v, t in take(e, box, .004): v, t = fewer(v, t, s, cnt, 6e-4, .08); N = nrm(s, v); w = v - N * dep * (1, .15, .6) - (0, 0, 0); g = smooth_N(w, t[:, ::-1], 50); G = [g]; [G.append(grid(np.array([w[L], w[L] + N[L] * fl]), cv=True).flip()) for L in loops(t)]; C.both(d, mat, join(G))
        ins = Grow(q, -.030); card(All(ins, E(lambda P: Yp(P) - .735)), .118, 'interior_soft', .03); card(All(ins, E(lambda P: .733 - Yp(P)), E(lambda P: Yp(P) - .515)), .104, 'interior_leather', .02); card(All(ins, E(lambda P: .513 - Yp(P))), .110, 'interior_plastic', .025)
        z = np.linspace(za + .13, zb - (.24 if n == 'f' else .10), 14); p = side_pt(s, .60, z); k = np.linspace(0, 1, 14); P = p - np.c_[.150 + .018 * np.sin(PI * k), 0 * k + .0, 0 * k] + np.c_[0 * k, .006 * k, 0 * k]; C.both(d, 'interior_leather', tube(P, 1, 18, sq=(.044, .024))); C.both(d, 'interior_stitch', seam(P + (.012, .0245, 0), (0, 1, 0))); C.both(d, 'gloss', rbox(P[9] + (-.010, .025, 0), (.050, .005, .13), .002)); [C.both(d, 'interior_plastic', rbox(P[9] + (-.010 + o, .030, w), (.014, .006, .022), .002)) for o in (-.011, .011) for w in (-.03, .015)]; h = side_pt(s, .765, z[-3:])[0] - (.128, 0, 0); C.both(d, 'interior_trim', tube([h, h + (-.002, .002, .11)], 1, 10, sq=(.006, .010)))
        if n == 'f': c = side_pt(s, .37, np.array([.52, .52]))[0] - (.117, 0, 0); C.both(d, 'interior_trim', lathe([(.0001, .004), (.066, .003), (.074, .006), (.080, .002), (.080, 0)][::-1], 40).move(R=Rz(PI / 2)).move(c)); C.both(d, 'interior_plastic', rbox((c[0] + .01 - .03, .33, .10), (.07, .11, .52), .02, 4))
    # inner sheet of pillars and roof edge
    e = All(Q['left'], Not(Grow(Q['dlo'], .004)), Not(Q['screen']), Not(Q['roofg']), Not(Grow(Q['backl' if saloon else 'boot'], 0 if saloon else .030)), E(lambda P: s.low(P) - .004))
    for v, t in take(e, s.PILB, .001, 2): v, t = fewer(v, t, s, 1500, 5e-4, .08); N = nrm(s, v); g = smooth_N(v - N * .026, t[:, ::-1], 60); G = [g] + [grid(np.array([v[L] - N[L] * .026, v[L] - N[L] * .006]), cv=True).flip() for L in loops(t)]; C.both('body', 'interior_head', join(G))
    if saloon:  # shelf behind the seats
        C.add('body', 'interior_carpet', rbox((0, .905, -1.50), (1.18, .02, .46), .006)); C.add('body', 'interior_carpet', rbox((0, .58, -1.42), (1.30, .66, .02), .004, 2, Rx(-.44)))
    for v, t in take(Q['roofg'], s.ROOFB, .001): v, t = fewer(v, t, s, 700, 8e-4, .10); N = nrm(s, v); C.add('body', 'interior_head', Geo(v - N * .030, t[:, ::-1], -N))
    p = top_pt(s, np.array([0., 0.]), .36)[0]; C.add('body', 'interior_plastic', rbox(p + (0, -.055, .045), (.09, .05, .10), .014, 4)); m = plate(rrect(.245, .062, .022, 7), .010, .004, 3).move(p + (0, -.105, .012), Ry(PI - .12) @ Rx(-.12)); C.add('body', 'gloss', m); [C.add('body', 'interior_head', rbox(p + (x, -.040, -.105), (.36, .016, .145), .007, 2, Rx(-.06))) for x in (-.29, .29)]
    X = np.linspace(-.58, .58, 25)
    for z, w in ((s.HEAD, .045), (-.99, .055))[:1 + saloon]: P = np.array([top_pt(s, X, np.array([zz_inv(s, x, z + o) for x in X])) - (0, .020, 0) for o in np.linspace(-w, w, 5)]); C.add('body', 'interior_head', grid(P, flip=True)); C.add('body', 'interior_head', grid(P + (0, .012, 0), flip=False))
def zz_inv(s, x, zz):
    z = zz
    for _ in range(12): z = z - (s.zz(np.array([[x, 1., z]]))[0] - zz)
    return z
