"""The Unreal sedan made light for the browser: the same skin, cut coarser, in the game's own materials (city_lib.py writes the file).
ue_car_webs.py writes the file with all of them."""
import functools
import city_lib as K
from ue_car_a import *
from ue_car_lib import _rbox
LO = K.LO; LOG = []
class Soft(Skin): name = 'car_a_softer' if LO else 'car_a_soft'; KC = (.030, .0); KR = .12 if LO else .09; KN = .12; TAIL = Skin.TAIL if not LO else [(0, -1.98), (.12, -2.08), (.22, -2.17), (.34, -2.225), (.46, -2.238), (.60, -2.234), (.75, -2.228), (.9, -2.224), (1.01, -2.222), (1.2, -2.222)]  # the same body with rounder folds, which few triangles can still follow
def give(M, mat, g, tint='#ffffff', uv=None, ao=-1, T=1.6):
    """our shaded mesh into the game's"""
    c = np.sqrt(np.clip(K.srgb(tint) if isinstance(tint, str) else np.array(tint, float), 0, 1)); g = uv_box(g, T) if uv is None else g; q = M.parts.setdefault(mat, []); P, N, U = g.V[g.T], g.N[g.T], (g.U[g.T] if uv is None else uv(g.V)[g.T])
    A = tri_area(g.V, g.T); LOG.append((mat, tint, len(g.T)))
    for p, n, u, a in zip(P, N, U, A):
        if a > 1e-8: q.append((p, unit(n), u, c, p.mean(0), ao))
def swatch(col): r = K.ATLAS['signs']['c_' + col]; m = np.array([(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]); return lambda V: np.repeat([m], len(V), 0)
def pane_uv(V):
    lo, hi = V.min(0), V.max(0); a = 2 if hi[2] - lo[2] > hi[0] - lo[0] else 0; return np.c_[(V[:, a] - lo[a]) / (hi[a] - lo[a]), (V[:, 1] - lo[1]) / (hi[1] - lo[1])]
TO = dict(chrome=('chrome', '#ffffff'), paint=('cpaint', '#ffffff'), trim=('rubber', '#8a8a8a'), gloss=('dglass', '#ffffff'), frit=('rubber', '#1c1c1c'), glass_dark=('dglass', '#ffffff'), lamp_clear=('dglass', '#e8eef2'), lamp_red=('dglass', '#ff3a2a'))
def patch(s, base, e, box, dep, step, tol=.004):
    """the piece of skin inside a region, sunk by dep"""
    V, T = base; ct = V[T].mean(1); m = ((ct > np.array(box[0])) & (ct < np.array(box[1]))).all(1); v, t = biggest(*cut(*compact(V, T[m]), e, s, -.004))[0]; v, t = even(v, t, s, tol, step, 1., .5); n = nrm(s, v); return Geo(v - n * dep, t, n)
if LO: TO = {**TO, 'paint': ('paint', '#ffffff'), 'glass': ('dglass', '#ffffff'), 'chrome': ('metal', '#ffffff')}
def paint_web(M, C):
    """the cut skin in the game's materials"""
    for n, p in C.parts.items():
        for m, g, k in p['geo']:
            if LO and (m == 'frit' or len(g.T) < 14 and m in ('trim', 'gloss')): continue
            if m == 'glass' and not LO: [give(M, 'cglass', g, (.09, 1, 1), pane_uv, 1.) for g in [g]]
            else: mt, ti = TO[m]; give(M, mt, g, ti, ao=1. if mt == 'dglass' else -1)
WEB = dict(tol=.008, step=.45, bend=.9, least=.35, lo=1) if LO else dict(tol=2.6e-3, step=.14, bend=.38, least=.16)
def pair(give): return lambda mat, g, tint='#ffffff', uv=None, ao=-1: (give(mat, g, tint, uv, ao), give(mat, g.copy().mirror(), tint, uv, ao))
def bar(P, w, h_): return tube(P, 1, 4, sq=(w * 1.3, h_ * 1.3))
def wheels_web(give, s):
    two = pair(give)
    na = 24; R_ = s.R; W = s.TW; h = W / 2; prof = [(.246, -h * .8), (R_ - .009, -h * .86), (R_, -h * .6), (R_, h * .6), (R_ - .011, h * .87), (.300, h), (.250, h * .80)]; gt = lathe_x(prof, na, 45); ri = rim(False, **s.WHEEL)[0]; disc = lathe_x([(.030, -.045), (.080, -.045), (.098, -.0605), (.171, -.0605)][::-1], 16, 25)
    for i, a in enumerate(s.AX):
        for sg in (1, -1):
            pv = np.array([sg * s.HUBX, s.R, a]); R = Rx(i * .5) if sg > 0 else Ry(PI); give('rubber', gt.copy().move(R=R).move(pv), '#8c8a86')
            give('paint', ri.copy().move((.092, 0, 0)).move(R=R).move(pv), '#aeb2b5'); give('metal', disc.copy().move((.092, 0, 0)).move(R=R).move(pv), '#8f9294'); give('paint', _rbox(.05, .16, .07, .0001, 0).copy().move((0, .135, 0)).move(R=Rx(2.5)).move((sg * .02, 0, 0)).move(pv), '#4a4d50'); give('rubber', lathe_x([(.0005, .058), (.031, .058), (.034, .050)][::-1], 10).move(R=R).move(pv), '#555555')
            for q in range(5): t = q * T_ / 5; give('chrome', lathe_x([(.0005, .069), (.0095, .066), (.0095, .054)][::-1], 4).move((0, .0572 * np.cos(t), .0572 * np.sin(t))).move(R=R).move(pv))
        r = s.ARCH - .003; an = np.linspace(-.35, PI + .35, 13); L = [(s.R + r * np.sin(t), a + r * np.cos(t)) for t in an]; g = grid(np.array([[(x, y, z) for x in (s.LIN[0] + .03, s.LIN[1])] for y, z in L]), flip=True); C2 = Geo(np.array([(s.LIN[0] + .03, y, z) for y, z in L] + [(s.LIN[0] + .03, .2, a)]), np.array([[j + 1, j, len(L)] for j in range(len(L) - 1)]), np.repeat([[1., 0, 0]], len(L) + 1, 0))
        for g in (g, C2): two('rubber', g, '#4a4a4a')
def mirrors_web(give, s):
    two = pair(give)
    p = side_pt(s, .842, .735)[0]; q = p + (.150, .062, -.035); wp = lambda P: np.stack([P[..., 0], P[..., 1] * (1 - .22 * P[..., 0] / .105), P[..., 2] * (1 + .15 * P[..., 0] / .1) - .20 * np.abs(P[..., 0])], 2); two('cpaint', ellip(q, (.108, .058, .062), (.62, .62), (14, 9), wp)); two('rubber', bar([p + (-.03, 0, .01), q + (-.03, -.03, 0)], .03, .011), '#777777'); two('dglass', plate(rrect(.184, .096, .032, 3), .010, 0).move(q + (.003, -.002, -.050), Ry(PI + .20)), ao=1.)
    for x0, x1 in ((.60, .02), (-.05, -.60)): X = np.linspace(x0 - .05, x1, 7); Z = np.array([base_z(s, x) - .022 - .030 * i / 6 for i, x in enumerate(X)]); P = top_pt(s, X, Z); nn = nrm(s, P); give('rubber', bar(P + nn * .013, .0045, .0075), '#555555'); pv = top_pt(s, np.array([x0]), base_z(s, x0) + .012)[0]; m = P[3] + nn[3] * .028; give('rubber', bar(bez([pv + (0, .012, 0), pv + (-.05, .02, -.006), (pv + m) / 2 + (0, .012, .012), m], 6), .008, .004), '#555555')
def plates_web(give, s, ys, recess=True):
    for y, e in ys:
        P = end_pt(s, np.zeros(2), np.array([y, y + .02]), e); nn = nrm(s, P)[0]; tl = np.arctan2(nn[1], e * nn[2]); R = (Ry(PI) if e < 0 else np.eye(3)) @ Rx(-tl); b = P[0] + nn * (.010 if e > 0 else -.008)
        if e < 0 and recess: give('rubber', plate(rrect(.43, .19, .02, 3), .002, 0).move(b - nn * .010, R), '#777777')
        give('cpaint', plate(rrect(.305, .152, .012, 3), .002, 0).move(b, R), '#e9e6da', ao=.95); r = K.ATLAS['decals']['t_auto']; g = Geo(np.array([(-.13, -.045, .0036), (.13, -.045, .0036), (.13, .045, .0036), (-.13, .045, .0036)]), np.array([[0, 1, 2], [0, 2, 3]]), np.repeat([[0, 0, 1.]], 4, 0)); give('decal', g.move(b, R), uv=lambda V: np.array([(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])]), ao=.95)
def cabin_web(give, s, Q, base, saloon=True, bench=True):
    two = pair(give)
    # cabin
    B_ = lambda lo, hi, mt='rubber', ti='#77756f', r=.0001, sg=0: give(mt, b2(lo, hi, r, 2), ti, T=.8 if mt == 'fabric' else 1.6)
    give('rubber', rbox((0, .176, 0), (1.3, .03, 1.7), .0001), '#444444')
    for e, y0, y1, d in ((-1, .20, .62, .022), (1, .19, .60, .10)):  # a dark sheet behind, so no daylight shows through the joints
        x = np.linspace(-.72, .72, 9); g = grid(np.array([end_pt(s, x, y + 0 * x, e) - (0, 0, e * d) for y in (y0, .40, y1)]), ang=60); give('rubber', g if (g.N[:, 2] * e).mean() > 0 else g.flip(), '#222222')
    B_((-.74, .19, -1.0), (.74, .225, 1.0), 'fabric', '#2c2c2e'); B_((-.72, .22, .98), (.72, .80, 1.02)); B_((-.60, .22, -1.46), (.60, .90, -1.42), 'fabric', '#2c2c2e')
    X = np.linspace(-.755, .755, 9); D = np.array([[(x, y, z - .075 * (x / .75) ** 2) for z, y in ((1.12, .85), (.88, .885), (.70, .872), (.662, .848), (.70, .80), (.690, .76), (.66, .67), (.80, .42))] for x in X]); give('rubber', grid(D, ang=50), '#8a857c')
    give('dglass', plate(rrect(.40, .225, .014, 2), .009, 0).move((0, .872, .625), Ry(PI - .06) @ Rx(-.16)), ao=1.); give('dglass', plate(rrect(.29, .095, .012, 2), .009, 0).move((.375, .90, .64), Ry(PI) @ Rx(-.12)), ao=1.); R = frame((0, .42, -.92)); cw = np.array([.375, .765, .455]); t = np.linspace(0, T_, 16, endpoint=False); give('rubber', tube(np.c_[.178 * np.cos(t), .166 * np.sin(t), 0 * t], .014, 5, closed=True).move(cw, R), '#5a5a5a'); give('rubber', bar([cw + R[:, 0] * .17, cw - R[:, 0] * .17], .018, .006), '#5a5a5a'); give('rubber', rbox(cw - R[:, 2] * .01, (.15, .11, .03), .012, 2, R), '#5a5a5a'); give('rubber', tube([cw, cw + (0, -.10, .22)], .03, 6), '#444444')
    B_((-.10, .22, -.28), (.10, .56, .60), ti='#8a857c'); st = '#8d8478'
    for z0, xs, w in ((.02, (.37, -.37), .52), (-.88, (.33, -.33), .60))[:1 + bench]:
        for x in xs:
            u = np.array([-1, -.95, -.78, -.45, .45, .78, .95, 1]); prof = np.interp(np.abs(u), [0, .5, .8, .97, 1], [0, .004, .045, .02, -.04]); y0 = .43
            def pad(L, org, ax, th): V = np.linspace(0, 1, 5); e = np.array([-.045, 0, .004, 0, -.045]); P = np.array([[org + ax[:, 0] * uu * w / 2 + ax[:, 2] * (v - .5) * L + ax[:, 1] * (p + ev) for v, ev in zip(V, e)] for uu, p in zip(u, prof)]); g = grid(P, flip=True, ang=70); g = g if (g.N @ ax[:, 1]).mean() > 0 else g.flip(); return join([g, rbox(org - ax[:, 1] * (th / 2 + .03), (w * .96, th, L * .94), .02, 2, ax)])
            give('fabric', pad(.52, np.array([x, y0, z0]), Rx(-.10), .09), st, T=.8); rec = .38 if z0 > -.5 else .46; up = np.array([0, np.cos(rec), -np.sin(rec)]); ax = np.stack([np.array([1., 0, 0]), np.array([0, np.sin(rec), np.cos(rec)]), up], 1); L_ = .64 if z0 > -.5 else .52; o = np.array([x, .41 if z0 > -.5 else .38, z0 - .235]) + up * L_ * .52; give('fabric', pad(L_, o, ax, .06), st, T=.8); o2 = o + up * (L_ * .5 + .10);
            if z0 < -.5: continue
            give('fabric', rbox(o2, (.26, .07, .17), .03, 2, ax), st, T=.8); give('chrome', rbox(o2 - up * .10, (.10, .012, .06), .0001, 2, ax), '#8a8e90')
    # inner side of the doors and pillars
    for n, box in (('door_f', ((.3, .2, -1.6), (2, .93, 1.2))), ('door_r', ((.3, .2, -1.6), (2, .93, 1.2)))):
        V, T = base; ct = V[T].mean(1); m = ((ct > np.array(box[0])) & (ct < np.array(box[1]))).all(1); v, t = compact(V, T[m]); v, t = biggest(*cut(v, t, Q[n], s, .0))[0]; v, t = fewer(v, t, s, 70, 8e-3, .5); w = v - nrm(s, v) * .10 * np.array([1, .15, .6]); two('rubber', smooth_N(w, t[:, ::-1], 50), '#77756f')
    e = All(Q['left'], Not(Grow(Q['dlo'], .004)), Not(Q['screen']), Not(Q['roofg']), Not(Grow(Q['backl' if saloon else 'boot'], 0 if saloon else .03)), Edge(s, lambda P: s.low(P) - .004)); V, T = base; ct = V[T].mean(1); m = ((ct > s.PILB[0]) & (ct < s.PILB[1])).all(1); v, t = compact(V, T[m]); v, t = biggest(*cut(v, t, e, s, .0))[0]; v, t = fewer(v, t, s, 170, 3e-3, .4); two('rubber', smooth_N(v - nrm(s, v) * .022, t[:, ::-1], 60), '#b0aba2')
    for v, t in biggest(*cut(*compact(V, T[((ct > s.ROOFB[0]) & (ct < s.ROOFB[1])).all(1)]), Q['roofg'], s, -.004)): v, t = even(v, t, s, 4e-3, .30); give('rubber', Geo(v - nrm(s, v) * .024, t[:, ::-1], -nrm(s, v)), '#b0aba2')
    P = side_pt(s, np.array([.30, .60, .86, .95, s.POST]), np.array([-.27, -.295, -.32, -.32, -.32])); two('rubber', bar(P - nrm(s, P) * (.07, .02, 0), .022, .045), '#8a857c')
def ribber(s, C):
    """flat lines on the skin; on the phone laid on the coarse triangles"""
    fv = [g for m, g, _ in (q for p in C.parts.values() for q in p['geo']) if LO and m == 'paint']; fv = join(fv) if fv else None
    def drape(P, d):  # on the phone the skin is coarse: the line is laid on its triangles, not on the true body
        n = nrm(s, P); A, B_, D_ = (fv.V[fv.T[:, i]] for i in range(3)); e1, e2 = B_ - A, D_ - A; out = []
        for p, m in zip(P, n):
            for sg in (1, -1):
                o = p + m * .05; h = np.cross(-m, e2); a = (e1 * h).sum(1); a = np.where(np.abs(a) < 1e-12, 1e-12, a); q = (o - A) * (1, 1, 1) ; u = (q * h).sum(1) / a; r = np.cross(q, e1); v = (r @ -m) / a; t = (e2 * r).sum(1) / a; ok = (u > -.01) & (v > -.01) & (u + v < 1.01) & (t > 0) & (t < .1)
                break
            out.append(o - m * (t[ok].min() if ok.any() else .05) + m * d)
        return np.array(out), n
    def rib(P, w, d=.0015):  # a flat line lying on the skin
        if LO and fv is not None and d >= 0 and d != 0.: P, n = drape(P, .0045); d = 0.
        else: n = nrm(s, P)
        t = unit(np.gradient(P, axis=0)); q = np.cross(n, t) * w / 2; k = len(P); V = np.concatenate([P + q + n * d, P - q + n * d]); T = np.array([f for i in range(k - 1) for f in ((i, k + i, k + i + 1), (i, k + i + 1, i + 1))]); c = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); T = T if (c * n[T[:, 0] % k]).sum() > 0 else T[:, ::-1]; return Geo(V, T, np.concatenate([n, n]))
    return rib
def wheels_lo(give, s, n=5):
    h = s.TW / 2; R_ = s.R; an = lambda n: np.arange(n) * T_ / n; ty = lathe_x([(R_, -h * .75), (R_ - .002, h * .80), (.243, h * .90)], 16, 50); lip = lathe_x([(.243, h * .86), (.216, h * .74)], 16, 30); c16 = np.c_[np.full(16, h * .45), .218 * np.cos(an(16)), .218 * np.sin(an(16))]; hub = Geo(c16, np.array([[0, i, i + 1] for i in range(1, 15)]), np.repeat([[1., 0, 0]], 16, 0)); sp = []
    for t in an(n): d, w = np.array([0, np.cos(t), np.sin(t)]), np.array([0, -np.sin(t), np.cos(t)]); sp.append(Geo(np.array([d * .222 + w * .030 + (h * .74, 0, 0), d * .222 - w * .030 + (h * .74, 0, 0), -d * .03 - w * .046 + (h * .60, 0, 0), -d * .03 + w * .046 + (h * .60, 0, 0)]), np.array([[0, 2, 1], [0, 3, 2]]), np.repeat([[1., 0, 0]], 4, 0)))
    for i, a in enumerate(s.AX):
        for sg in (1, -1):
            pv = np.array([sg * s.HUBX, s.R, a]); R = Rx(i * .5) if sg > 0 else Ry(PI); [give(m, g.copy().move(R=R).move(pv), t) for m, g, t in (('rubber', ty, '#8c8a86'), ('metal', lip, '#aeb2b5'), ('rubber', hub, '#333333'), ('metal', join(sp), '#a4a8ab'))]
        give('rubber', rbox((0, s.R + .125, a), (2 * s.HUBX - .24, .58, .76), .0001), '#222222')
def car_web(s, name='car0'):
    M = K.Mesh(name); C = Car(); Q = lines(s); base = s.mesh(); panels(s, C, Q, base, skins, (lines,), 1., WEB); c = Q['_']
    paint_web(M, C)
    def two(mat, g, tint='#ffffff', uv=None, ao=-1): give(M, mat, g, tint, uv, ao); give(M, mat, g.copy().mirror(), tint, uv, ao)
    N_ = lambda y, e, u, d: along(s, y, e, np.atleast_1d(u), d); tt, tb, lt, lb = c['tt'], c['tb'], c['lt'], c['lb']; T_o = lambda k: lambda u: tt(u) - .017 - (tt(u) - tb(u) - .034) * k; y1 = lambda u: lb(u) + .0125 + .060 * sstep(1.05, 1.235, u); a1, a2 = float(c['bx'](.84)) + .070, float(c['bx'](.84)) + .020
    rib = ribber(s, C)
    if LO: return light(s, M, C, Q, base, two, N_, rib, y1, T_o, a1, a2)
    G = functools.partial(give, M); wheels_web(G, s); mirrors_web(G, s); plates_web(G, s, ((.476, 1), (.722, -1))); cabin_web(G, s, Q, base)
    # headlamps: running light with its hook, two projectors, amber; the grille; fog lamps
    ym = lambda u: (lt(u) + lb(u)) / 2 + .008; two('lamp', bar(N_(y1, 1, np.linspace(.60, 1.235, 13), -.001), .0040, .0040), uv=swatch('white'), ao=1.); two('blink', bar(N_(lambda u: lt(u) - .016, 1, np.linspace(.945, 1.215, 6), -.001), .0030, .0042), uv=swatch('amber'), ao=1.)
    for uu, w, h_ in ((.680, .118, .066), (.832, .112, .062)):
        P = N_(ym, 1, [uu], -.0008)[0]; R = frame(nrm(s, P[None])[0]); two('chrome', plate(rrect(w, h_, .012, 3), .003, 0).move(P - R[:, 2] * .002, R), '#7c8084'); two('dglass', plate(rrect(w - .016, h_ - .016, .008, 2), .0015, 0).move(P + R[:, 2] * .001, R), '#9aa4aa', ao=1.); two('lamp', plate(rrect(w * .5, .010, .002, 1), .0015, 0).move(P + R[:, 2] * .002, R), uv=swatch('white'), ao=1.)
    for j in range(6): uu = .965 + j * .034; P = N_(lambda u: (lt(u) + lb(u)) / 2 + .004, 1, [uu], -.001)[0]; two('chrome', _rbox(.003, float(lt(uu) - lb(uu)) * .40, .004, .0004, 0).copy().move(P, frame(nrm(s, P[None])[0])), '#9a9ea2')
    for y in np.linspace(.605, .684, 5): x = np.linspace(-.41 - .55 * (y - .610), .41 + .55 * (y - .610), 7); P = end_pt(s, x, y + 0 * x, 1); give(M, 'dglass', bar(P - (0, 0, .018), .010, .0036), ao=.9)
    x = np.linspace(-.52, .52, 7); P = end_pt(s, x, .645 + 0 * x, 1); give(M, 'rubber', grid(np.array([P * (1, 0, 1) + (0, y, -.05) for y in (.55, .73)]), flip=False), '#222222')
    for y in np.linspace(.250, .355, 4): x = np.linspace(-.54, .54, 7); P = end_pt(s, x, y + 0 * x, 1); give(M, 'rubber', bar(P - (0, 0, .03), .010, .003), '#777777')
    x = np.linspace(-.66, .66, 7); P = end_pt(s, x, .30 + 0 * x, 1); give(M, 'rubber', grid(np.array([P * (1, 0, 1) + (0, y, -.07) for y in (.19, .41)])), '#222222'); P = N_(lambda u: np.full(np.shape(u), .334), 1, [.868], .022)[0]; R = frame(nrm(s, P[None])[0] * (.7, 0, 1)); [two('rubber', patch(s, base, Q['vent'], ((0, .2, 1.3), (1.2, .6, 2.4)), .016, .15), '#222222')]; two('blink', patch(s, base, Q['refl'], ((0, .3, -2.4), (1.2, .5, -1.5)), .001, .2), uv=swatch('red'), ao=1.); two('chrome', lathe([(.036, .001), (.036, .010), (.030, .011)][::-1], 14).move(R=Rx(PI / 2)).move(P, R)); two('dglass', lathe([(.031, .008), (.0003, .012)], 14).move(R=Rx(PI / 2)).move(P, R), '#aab2b6', ao=1.)
    # tail lamps: a bright loop and two rows of blocks each side
    q = np.linspace(0, 1, 3); red = swatch('red')
    for u in (np.linspace(a1, 1.185, 8), np.linspace(.535, a2, 3)): [two('lamp', bar(N_(T_o(k), -1, u, -.001), .0042, .0042), uv=red, ao=1.) for k in (0, 1)]
    for e in (1.185, .535): two('lamp', bar(np.array([N_(T_o(k), -1, [e], -.001)[0] for k in q]), .0042, .0042), uv=red, ao=1.)
    for row in (.32, .68): two('blink', rib(N_(T_o(row), -1, np.linspace(a1 + .02, 1.14, 7), 0.), .024), uv=red, ao=1.)
    P = N_(T_o(.5), -1, np.linspace(.545, a2 - .012, 3), 0.); two('chrome', rib(P, .052), '#d8dcde')
    return M
def light(s, M, C, Q, base, two, N_, rib, y1, T_o, a1, a2):
    """what the phone adds to the skin: wheels of 16 sides with five plain spokes, flat lamps, drawn shut lines"""
    G = functools.partial(give, M); wheels_lo(G, s)
    for lo_, hi_ in (((-.885, .165, -.99), (.885, .235, 1.01)), ((-.62, .175, 1.78), (.62, .245, 2.08))): give(M, 'rubber', b2(lo_, hi_, .0001), '#555555')
    c = Q['_']; w, r = swatch('white'), swatch('red'); two('lamp', rib(N_(y1, 1, np.linspace(.60, 1.235, 6), 0.), .012), uv=w, ao=1.); two('lamp', rib(N_(lambda u: (c['lt'](u) + c['lb'](u)) / 2 + .008, 1, [.63, .88], 0.), .045), '#8a9298', uv=w, ao=1.)
    for k in (.08, .92): two('lamp', rib(N_(T_o(k), -1, np.linspace(.55, 1.17, 4), 0.), .016), uv=r, ao=1.)
    for q, box in (('band', ((-1, .5, 1.5), (1, .9, 2.4))), ('intake', ((-1, .1, 1.5), (1, .6, 2.4)))): V, T = base; ct = V[T].mean(1); m = ((ct > np.array(box[0])) & (ct < np.array(box[1]))).all(1); v, t = biggest(*cut(*compact(V, T[m]), Q[q], s, -.008))[0]; v, t = even(v, t, s, .006, .5, 1.); give(M, 'rubber', Geo(v - nrm(s, v) * .004, t, nrm(s, v)), '#222222')
    y = np.array([.90, 1.08, 1.275]); two('dglass', rib(side_pt(s, y, 0 * y - .320), .090, -.003), ao=1.)
    give(M, 'rubber', patch(s, base, Q['diff'], ((-2, .05, -2.4), (2, .5, -1.4)), .003, .6, .008), '#333333')
    # shut lines
    zb = lambda y: np.interp(y, [.2, .5, .8, .92], [-.262, -.285, -.318, -.326]); zf = lambda y: np.interp(y, [.28, .5, .7, .9], [.915, .932, .922, .87])
    for z, y0, y1_ in ((zf, .28, .87), (zb, .27, .885)): y = np.linspace(y0, y1_, 5); two('rubber', rib(side_pt(s, y, z(y)), .008), '#111111')
    y = np.linspace(.66, .87, 4); two('rubber', rib(side_pt(s, y, np.interp(y, [.60, .73, .90], [-1.06, -1.13, -1.205])), .008), '#111111'); z = np.linspace(-.93, .90, 4); two('rubber', rib(side_pt(s, .275 + .01 * z, z), .008), '#111111'); z = np.linspace(1.12, 2.10, 5); two('rubber', rib(top_pt(s, np.interp(z, [.6, 1.2, 1.6, 1.9, 2.3], [.765, .745, .720, .690, .65]), z), .008), '#111111')
    for z in (-.135, -1.02): two('rubber', rib(side_pt(s, .776 + .02 * (z < -.5), np.array([z + .09, z - .09])), .026), '#3a3a3a')
    p = side_pt(s, .842, .735)[0]; q = p + (.150, .062, -.035); two('paint', ellip(q, (.108, .058, .062), (.62, .62), (6, 4))); two('dglass', Geo(np.array([q + (x, y, -.064) for x, y in ((-.085, -.045), (.09, -.04), (.09, .04), (-.085, .045))]), np.array([[0, 2, 1], [0, 3, 2]]), np.repeat([[0, 0, -1.]], 4, 0)), ao=1.)
    for y, e in ((.476, 1), (.722, -1)):
        P = end_pt(s, np.zeros(1), np.array([y]), e)[0]; nn = nrm(s, P[None])[0]; R = (Ry(PI) if e < 0 else np.eye(3)) @ Rx(-np.arctan2(nn[1], e * nn[2])); f = lambda a, b, d, t: give(M, 'paint' if t[1] == 'e' else 'rubber', Geo(np.array([(-a, -b, d), (a, -b, d), (a, b, d), (-a, b, d)]), np.array([[0, 1, 2], [0, 2, 3]]), np.repeat([[0, 0, 1.]], 4, 0)).move(P, R), t, ao=.95)
        e < 0 and f(.21, .092, .003, '#333333'); f(.152, .076, .008, '#e9e6da'); f(.125, .036, .010, '#33404c')
    return M
