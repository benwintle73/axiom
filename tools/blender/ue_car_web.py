"""The Unreal sedan made light for the browser: the same skin, cut coarser, in the game's own materials (city_lib.py writes the file).
/opt/bl/v/bin/python tools/blender/ue_car_web.py        -> assets/models/city_cars.glb.bin     (desktop)
LO=1 /opt/bl/v/bin/python tools/blender/ue_car_web.py   -> assets/models/city_cars_lo.glb.bin  (phones)"""
import city_lib as K
from ue_car_a import *
from ue_car_lib import _rbox
LO = K.LO; LOG = []
def give(M, mat, g, tint='#ffffff', uv=None, ao=-1, T=1.6):
    """our shaded mesh into the game's"""
    c = np.sqrt(np.clip(K.srgb(tint) if isinstance(tint, str) else np.array(tint, float), 0, 1)); g = uv_box(g, T) if uv is None else g; q = M.parts.setdefault(mat, []); P, N, U = g.V[g.T], g.N[g.T], (g.U[g.T] if uv is None else uv(g.V)[g.T])
    A = tri_area(g.V, g.T); LOG.append((mat, tint, len(g.T)))
    for p, n, u, a in zip(P, N, U, A):
        if a > 1e-8: q.append((p, unit(n), u, c, p.mean(0), ao))
def swatch(col): r = K.ATLAS['signs']['c_' + col]; m = np.array([(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]); return lambda V: np.repeat([m], len(V), 0)
def pane_uv(V):
    lo, hi = V.min(0), V.max(0); a = 2 if hi[2] - lo[2] > hi[0] - lo[0] else 0; return np.c_[(V[:, a] - lo[a]) / (hi[a] - lo[a]), (V[:, 1] - lo[1]) / (hi[1] - lo[1])]
TO = dict(paint=('cpaint', '#ffffff'), trim=('rubber', '#8a8a8a'), gloss=('dglass', '#ffffff'), frit=('rubber', '#1c1c1c'), glass_dark=('dglass', '#ffffff'), lamp_clear=('dglass', '#e8eef2'), lamp_red=('dglass', '#ff3a2a'))
def car_web(s, name='car0'):
    global TO
    M = K.Mesh(name); C = Car(); Q = lines(s); base = s.mesh(); web = dict(tol=.010 if LO else 3.3e-3, fold=0. if LO else 1.); panels(s, C, Q, base, .012 if LO else .048, web); c = Q['_']
    if LO: TO = {**TO, 'paint': ('paint', '#ffffff'), 'glass': ('dglass', '#ffffff')}
    for n, p in C.parts.items():
        for m, g, k in p['geo']:
            if LO and (m == 'frit' or len(g.T) < 14 and m in ('trim', 'gloss')): continue
            if m == 'glass' and not LO: [give(M, 'cglass', g, (.09, 1, 1), pane_uv, 1.) for g in [g]]
            else: mt, ti = TO[m]; give(M, mt, g, ti, ao=1. if mt == 'dglass' else -1)
    # wheels
    na = 14 if LO else 24; W = .235; h = W / 2; prof = [(.246, -h * .8), (.300, -h), (.336, -h * .84), (.345, -h * .6), (.345, h * .6), (.336, h * .84), (.300, h), (.250, h * .80)] if not LO else [(.246, -h * .8), (.345, -h * .8), (.345, h * .8), (.246, h * .8)]
    gt = [lathe_x(prof, na, 45)]
    if not LO: gt += [lathe_x([(.3458, x - .005), (.3440, x), (.3458, x + .005)], na, 20) for x in ()]
    F = Dish(); ri = rim(False)[0] if not LO else lathe_x([(.246, .010), (.200, .0), (.080, -.02), (.0005, -.02)][::-1], 10); disc = lathe_x([(.030, -.045), (.080, -.045), (.098, -.0605), (.171, -.0605)][::-1], 18, 25)
    for i, a in enumerate(s.AX):
        for sg in (1, -1):
            pv = np.array([sg * .8255, s.R, a]); R = Rx(i * .5) if sg > 0 else Ry(PI)
            for g in gt: give(M, 'rubber', g.copy().move(R=R).move(pv), '#8c8a86')
            give(M, 'paint' if not LO else 'metal', ri.copy().move((.092, 0, 0)).move(R=R).move(pv), '#aeb2b5')
            if not LO:
                give(M, 'metal', disc.copy().move((.092, 0, 0)).move(R=R).move(pv), '#8f9294'); give(M, 'paint', _rbox(.05, .16, .07, .0001, 0).copy().move((0, .135, 0)).move(R=Rx(2.5)).move((sg * .02, 0, 0)).move(pv), '#4a4d50'); give(M, 'rubber', lathe_x([(.0005, .058), (.031, .058), (.034, .050)][::-1], 10).move(R=R).move(pv), '#555555')
                for q in range(5): t = q * T_ / 5; give(M, 'chrome', lathe_x([(.0005, .069), (.0095, .066), (.0095, .054)][::-1], 4).move((0, .0572 * np.cos(t), .0572 * np.sin(t))).move(R=R).move(pv))
        r = s.ARCH - .003; an = np.linspace(-.35, PI + .35, 7 if LO else 13); L = [(s.R + r * np.sin(t), a + r * np.cos(t)) for t in an]; g = grid(np.array([[(x, y, z) for x in (.55, .905)] for y, z in L]), flip=True); C2 = Geo(np.array([(.55, y, z) for y, z in L] + [(.55, .2, a)]), np.array([[j + 1, j, len(L)] for j in range(len(L) - 1)]), np.repeat([[1., 0, 0]], len(L) + 1, 0))
        for g in (g, C2): give(M, 'rubber', g, '#4a4a4a'); give(M, 'rubber', g.copy().mirror(), '#4a4a4a')
    # lamps: thin running light, lens blocks, amber; one red line round the tail
    def two(mat, g, tint='#ffffff', uv=None, ao=-1): give(M, mat, g, tint, uv, ao); give(M, mat, g.copy().mirror(), tint, uv, ao)
    bar = lambda P, w, h_: tube(P, 1, 4, sq=(w * 1.3, h_ * 1.3)); n = 5 if LO else 13; N_ = lambda y, e, u, d: along(s, y, e, u, d)
    two('lamp', bar(N_(lambda u: c['lt'](u) - .011, 1, np.linspace(.48, 1.26, n), -.001), .0040, .0040), uv=swatch('white'), ao=1.)
    if not LO:
        ym = lambda u: (c['lt'](u) + c['lb'](u)) / 2 - .006
        for uu in (.545, .655, .765, .875):
            P = N_(ym, 1, [uu], -.0005)[0]; nn = nrm(s, P[None])[0]; R = frame(nn); two('chrome', plate(rrect(.080, .028, .006, 2), .003, 0).move(P - R[:, 2] * .001, R), '#7c8084'); two('lamp', plate(rrect(.034, .010, .002, 1), .0015, 0).move(P + R[:, 2] * .002, R), uv=swatch('white'), ao=1.)
        for j in range(8): P = N_(ym, 1, [.955 + j * .032], -.001)[0]; two('chrome', _rbox(.003, .022, .004, .0004, 0).copy().move(P, frame(nrm(s, P[None])[0])), '#9a9ea2')
        two('blink', bar(N_(lambda u: c['lb'](u) + .010, 1, np.linspace(.95, 1.24, 6), -.001), .0032, .0032), uv=swatch('amber'), ao=1.)
    a = float(c['bx'](.88)) + .03; two('lamp', bar(N_(lambda u: c['tt'](u) - .012, -1, np.linspace(a, 1.19, n - 2), -.001), .0040, .0040), uv=swatch('red'), ao=1.); x = np.linspace(-.61, .61, 7 if LO else 15); P = end_pt(s, x, .8885 + 0 * x, -1); give(M, 'lamp', bar(P + nrm(s, P) * .001, .0045, .0045), uv=swatch('red'), ao=1.)
    if not LO: two('blink', bar(N_(lambda u: c['tb'](u) + .012, -1, np.linspace(a + .02, 1.17, 6), -.001), .0036, .0036), uv=swatch('red'), ao=1.)
    # mirrors, wipers, plates, grille
    p = side_pt(s, .842, .735)[0]; q = p + (.150, .062, -.035); wp = lambda P: np.stack([P[..., 0], P[..., 1] * (1 - .22 * P[..., 0] / .105), P[..., 2] * (1 + .15 * P[..., 0] / .1) - .20 * np.abs(P[..., 0])], 2); two('paint' if LO else 'cpaint', ellip(q, (.108, .058, .062), (.62, .62), (6, 5) if LO else (12, 9), wp)); two('rubber', bar([p + (-.03, 0, .01), q + (-.03, -.03, 0)], .03, .011), '#777777'); two('dglass', plate(rrect(.176, .092, .030, 1 if LO else 3), .004, 0).move(q + (.002, -.002, -.068), Ry(PI + .16)), ao=1.)
    if not LO:
        for x0, x1, li in ((.60, .02, 0.), (-.05, -.60, .01)):
            X = np.linspace(x0 - .05, x1, 7); Z = np.array([base_z(s, x) - .022 - .030 * i / 6 for i, x in enumerate(X)]); P = top_pt(s, X, Z); nn = nrm(s, P); give(M, 'rubber', bar(P + nn * .013, .0045, .0075), '#555555'); pv = top_pt(s, np.array([x0]), base_z(s, x0) + .012)[0]; m = P[3] + nn[3] * .028; give(M, 'rubber', bar(bez([pv + (0, .012, 0), pv + (-.05, .02, -.006), (pv + m) / 2 + (0, .012, .012), m], 6), .008, .004), '#555555')
        for y in np.linspace(.24, .37, 4): x = np.linspace(-.60, .60, 7); P = end_pt(s, x, y + 0 * x, 1); give(M, 'rubber', bar(P - (0, 0, .03), .010, .003), '#777777')
        x = np.linspace(-.66, .66, 7); P = end_pt(s, x, .30 + 0 * x, 1); give(M, 'rubber', grid(np.array([P * (1, 0, 1) + (0, y, -.07) for y in (.19, .41)])), '#222222'); two('rubber', _rbox(.24, .26, .01, .0001, 0).copy().move(R=Ry(.75)).move((.72, .36, 2.02)), '#222222')
    for y, e in ((.440, 1), (.722, -1)):
        P = end_pt(s, np.zeros(2), np.array([y, y + .02]), e); nn = nrm(s, P)[0]; tl = np.arctan2(nn[1], e * nn[2]); R = (Ry(PI) if e < 0 else np.eye(3)) @ Rx(-tl); b = P[0] + nn * (.010 if e > 0 else -.008)
        if e < 0: give(M, 'rubber', plate(rrect(.43, .19, .02, 1 if LO else 3), .002, 0).move(b - nn * .010, R), '#777777')
        give(M, 'cpaint' if not LO else 'paint', plate(rrect(.305, .152, .012, 1 if LO else 3), .002, 0).move(b, R), '#e9e6da', ao=.95)
        if not LO: r = K.ATLAS['decals']['t_auto']; g = Geo(np.array([(-.13, -.045, .0036), (.13, -.045, .0036), (.13, .045, .0036), (-.13, .045, .0036)]), np.array([[0, 1, 2], [0, 2, 3]]), np.repeat([[0, 0, 1.]], 4, 0)); give(M, 'decal', g.move(b, R), uv=lambda V: np.array([(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])]), ao=.95)
    # cabin
    B_ = lambda lo, hi, mt='rubber', ti='#77756f', r=.0001, sg=0: give(M, mt, b2(lo, hi, r, 2), ti, T=.8 if mt == 'fabric' else 1.6)
    give(M, 'rubber', rbox((0, .176, 0), (1.3, .03, 1.7), .0001), '#444444')
    for e, y0, y1, d in ((-1, .20, .62, .022), (1, .19, .60, .10)):  # a dark sheet behind, so no daylight shows through the joints
        x = np.linspace(-.72, .72, 5 if LO else 9); g = grid(np.array([end_pt(s, x, y + 0 * x, e) - (0, 0, e * d) for y in (y0, .40, y1)]), ang=60); give(M, 'rubber', g if (g.N[:, 2] * e).mean() > 0 else g.flip(), '#222222')
    if LO: return M
    B_((-.74, .19, -1.0), (.74, .225, 1.0), 'fabric', '#2c2c2e'); B_((-.72, .22, .98), (.72, .80, 1.02)); B_((-.60, .22, -1.46), (.60, .90, -1.42), 'fabric', '#2c2c2e')
    X = np.linspace(-.755, .755, 9); D = np.array([[(x, y, z - .075 * (x / .75) ** 2) for z, y in ((1.12, .85), (.88, .885), (.70, .872), (.662, .848), (.70, .80), (.690, .76), (.66, .67), (.80, .42))] for x in X]); give(M, 'rubber', grid(D, ang=50), '#8a857c')
    give(M, 'dglass', plate(rrect(.40, .225, .014, 2), .009, 0).move((0, .872, .625), Ry(PI - .06) @ Rx(-.16)), ao=1.); give(M, 'dglass', plate(rrect(.29, .095, .012, 2), .009, 0).move((.375, .90, .64), Ry(PI) @ Rx(-.12)), ao=1.); R = frame((0, .42, -.92)); cw = np.array([.375, .765, .455]); t = np.linspace(0, T_, 16, endpoint=False); give(M, 'rubber', tube(np.c_[.178 * np.cos(t), .166 * np.sin(t), 0 * t], .014, 5, closed=True).move(cw, R), '#5a5a5a'); give(M, 'rubber', bar([cw + R[:, 0] * .17, cw - R[:, 0] * .17], .018, .006), '#5a5a5a'); give(M, 'rubber', rbox(cw - R[:, 2] * .01, (.15, .11, .03), .012, 2, R), '#5a5a5a'); give(M, 'rubber', tube([cw, cw + (0, -.10, .22)], .03, 6), '#444444')
    B_((-.10, .22, -.28), (.10, .56, .60), ti='#8a857c'); st = '#8d8478'
    for z0, xs, w in ((.02, (.37, -.37), .52), (-.88, (.33, -.33), .60)):
        for x in xs:
            u = np.linspace(-1, 1, 9); prof = np.interp(np.abs(u), [0, .5, .8, .97, 1], [0, .004, .045, .02, -.04]); y0 = .43
            def pad(L, org, ax, th): V = np.linspace(0, 1, 5); e = np.array([-.045, 0, .004, 0, -.045]); P = np.array([[org + ax[:, 0] * uu * w / 2 + ax[:, 2] * (v - .5) * L + ax[:, 1] * (p + ev) for v, ev in zip(V, e)] for uu, p in zip(u, prof)]); g = grid(P, flip=True, ang=70); g = g if (g.N @ ax[:, 1]).mean() > 0 else g.flip(); return join([g, rbox(org - ax[:, 1] * (th / 2 + .03), (w * .96, th, L * .94), .02, 2, ax)])
            give(M, 'fabric', pad(.52, np.array([x, y0, z0]), Rx(-.10), .09), st, T=.8); rec = .38 if z0 > -.5 else .46; up = np.array([0, np.cos(rec), -np.sin(rec)]); ax = np.stack([np.array([1., 0, 0]), np.array([0, np.sin(rec), np.cos(rec)]), up], 1); L_ = .64 if z0 > -.5 else .52; o = np.array([x, .41 if z0 > -.5 else .38, z0 - .235]) + up * L_ * .52; give(M, 'fabric', pad(L_, o, ax, .06), st, T=.8); o2 = o + up * (L_ * .5 + .10);
            if z0 < -.5: continue
            give(M, 'fabric', rbox(o2, (.26, .07, .17), .03, 2, ax), st, T=.8); give(M, 'chrome', rbox(o2 - up * .10, (.10, .012, .06), .0001, 2, ax), '#8a8e90')
    # inner side of the doors and pillars
    for n, box in (('door_f', ((.3, .2, -1.6), (2, .93, 1.2))), ('door_r', ((.3, .2, -1.6), (2, .93, 1.2)))):
        V, T = base; ct = V[T].mean(1); m = ((ct > np.array(box[0])) & (ct < np.array(box[1]))).all(1); v, t = compact(V, T[m]); v, t = biggest(*cut(v, t, Q[n], s, .0))[0]; v, t = fewer(v, t, s, 70, 8e-3, .5); w = v - nrm(s, v) * .10 * np.array([1, .15, .6]); two('rubber', smooth_N(w, t[:, ::-1], 50), '#77756f')
    e = All(Q['left'], Not(Grow(Q['dlo'], .004)), Not(Q['screen']), Not(Q['roofg']), Not(Q['backl']), Edge(s, lambda P: s.low(P) - .004)); V, T = base; ct = V[T].mean(1); m = ((ct > (0, .8, -2.0)) & (ct < (1.2, 1.5, 1.4))).all(1); v, t = compact(V, T[m]); v, t = biggest(*cut(v, t, e, s, .0))[0]; v, t = fewer(v, t, s, 170, 3e-3, .4); two('rubber', smooth_N(v - nrm(s, v) * .022, t[:, ::-1], 60), '#b0aba2')
    return M
if __name__ == '__main__':
    M = car_web(Skin()); os.environ.get('LOGM') and [print(q) for q in LOG if q[2] > 60]; print(sum(M.tris().values()), M.tris(), flush=True); out = sys.argv[1] if len(sys.argv) > 1 else f'{K.MODELS}/city_cars.glb.bin'; M.bake(24, 1.2, 0.); K.write_glb(out, [M])
