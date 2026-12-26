"""All the cars for the browser in one file, in the game's own materials.
/opt/bl/v/bin/python tools/blender/ue_car_webs.py [out] [names]        -> assets/models/city_cars.glb.bin     (desktop)
LO=1 /opt/bl/v/bin/python tools/blender/ue_car_webs.py                 -> assets/models/city_cars_lo.glb.bin  (phones)
car0 the sedan, car1 the SUV, pickup"""
import ue_car_web as W, ue_car_b as SB
from ue_car_web import *
from ue_car_fam import lifted, at_skin
def start(s, mod, name):
    M = K.Mesh(name); C = Car(); Q = mod.lines(s); base = s.mesh(); panels(s, C, Q, base, mod.skins, (mod.lines,), 1., WEB); paint_web(M, C); cut_ = Cutter(s, C, base); L, _, QL, _ = lifted(s, C, Q, cut_)
    def up(mat, g, *a, **k): g = g.copy(); g.V = L.to(g.V); give(M, mat, g, *a, **k)
    return M, C, Q, base, L, QL, ((cut_.V - L.d) / L.k, cut_.T), functools.partial(give, M), up
def line(s, y, e, u, d=0.): return along(s, (lambda q: np.full(np.shape(q), y)) if not callable(y) else y, e, np.atleast_1d(np.array(u, float)), d)
def quad(c, R, w, h, z=0.): return Geo(np.array([(-w / 2, -h / 2, z), (w / 2, -h / 2, z), (w / 2, h / 2, z), (-w / 2, h / 2, z)]), np.array([[0, 1, 2], [0, 2, 3]]), np.repeat([[0, 0, 1.]], 4, 0)).move(c, R)
def pocket(s, G, e, box, dep, tint='#222222', step=.5, two=False, mat='rubber'):
    """the dark bottom of an opening"""
    g = patch(s, s.mesh(), e, box, dep, step, .006); G(mat, g, tint); two and G(mat, g.copy().mirror(), tint)
def hollow(G, Z, w=(.62, .30), y=(.40, 1.00)):
    """dark sheets inside, so no daylight shows through the joints"""
    for z in Z: G('rubber', rbox((0, (y[0] + y[1]) / 2, z), (w[0] * 2, y[1] - y[0], .02), .0001), '#222222')
def suv():
    class Soft(SB.SkinB): name = 'car_b_softer' if LO else 'car_b_soft'; KC = (.030, .0); KN = .13; KT = (.20, .10)
    s = Soft(); M, C, Q, base, L, QL, bl, G, up = start(s, SB, 'car1'); two = pair(G); c = Q['_']; lt, lb, tt, tb = c['lt'], c['lb'], c['tt'], c['tb']; rib = ribber(s, C); white, red, amber = swatch('white'), swatch('red'), swatch('amber'); T = lambda k: lambda u: tt(u) - .020 - (tt(u) - tb(u) - .040) * k; a = float(c['bx'](1.0)) + .075
    nose = ((-1, .2, 1.5), (1, 1.1, 2.5)); y1 = lambda u: lt(u) - .014
    if LO:
        wheels_lo(G, s, 6); two('lamp', rib(line(s, y1, 1, np.linspace(.62, 1.19, 5)), .012), uv=white, ao=1.); two('lamp', rib(line(s, lambda u: (lt(u) + lb(u)) / 2 - .006, 1, [.65, .86]), .055), '#8a9298', uv=white, ao=1.); two('lamp', rib(line(s, lambda u: (lt(u) + lb(u)) / 2, 1, [.94, 1.16]), .050), uv=amber, ao=1.)
        for k in (.15, .85): two('lamp', rib(line(s, T(k), -1, np.linspace(a, 1.07, 3)), .024), uv=red, ao=1.)
        for q in ('band', 'intake'): pocket(s, G, Q[q], nose, -.004)
        for lo_, hi_ in (((-.90, .215, -.98), (.90, .30, 1.0)), ((-.62, .235, 1.84), (.62, .30, 2.10))): G('rubber', b2(lo_, hi_, .0001), '#555555')
        zb = lambda y: np.interp(y, [.35, .7, 1.0, 1.12], [-.262, -.285, -.318, -.326]); zf = lambda y: np.interp(y, [.41, .7, .9, 1.1], [.915, .932, .922, .87])
        for z, y0 in ((zf, .41), (zb, .41)): y = np.linspace(y0, 1.075, 4); two('rubber', rib(side_pt(s, y, z(y)), .008), '#111111')
        y = np.linspace(.88, 1.075, 3); two('rubber', rib(side_pt(s, y, np.interp(y, [.80, .93, 1.1], [-1.09, -1.15, -1.215])), .008), '#111111'); z = np.linspace(1.12, 2.14, 5); two('rubber', rib(top_pt(s, np.interp(z, [.6, 1.2, 1.6, 1.9, 2.3], [.775, .760, .738, .708, .66]), z), .008), '#111111')
        for z in (-.14, -1.03): two('rubber', rib(side_pt(s, .985 + .02 * (z < -.5), np.array([z + .09, z - .09])), .028), '#3a3a3a')
        p = side_pt(s, 1.042, .735)[0]; q = p + (.150, .062, -.035); two('paint', ellip(q, (.112, .062, .064), (.62, .62), (6, 4))); y = np.array([1.12, 1.33, 1.56]); two('dglass', rib(side_pt(s, y, 0 * y - .320), .090, -.003), ao=1.); z = np.array([.02, -1.80]); p = top_pt(s, np.full(2, .600), z); two('rubber', tube(p + (0, .032, 0), 1, 4, caps=False, sq=(.022, .018)), '#333333')
        G('paint', rbox((0, 1.655, -2.14), (1.06, .020, .22), .0001, 0, Rx(-.10)), '#ffffff')
        for y, e, z in ((.575, 1, .008), (.835, -1, .008)): P = end_pt(s, np.zeros(1), np.array([y]), e)[0]; n = nrm(s, P[None])[0]; R = (Ry(PI) if e < 0 else np.eye(3)) @ Rx(-np.arctan2(n[1], e * n[2])); e < 0 and G('rubber', quad(P, R, .42, .19, .003), '#333333'); G('paint', quad(P, R, .305, .152, z), '#e9e6da', ao=.95); G('rubber', quad(P, R, .25, .072, z + .002), '#33404c', ao=.95)
        return M
    wheels_web(G, s); mirrors_web(up, L); plates_web(G, s, ((.575, 1), (.835, -1))); cabin_web(up, L, QL, bl, False)
    # lamps
    two('lamp', bar(line(s, y1, 1, np.linspace(.600, 1.205, 12), -.001), .0045, .0045), uv=white, ao=1.); two('lamp', bar(np.array([line(s, y, 1, .893, -.001)[0] for y in np.linspace(float(lt(.89)) - .016, float(lb(.89)) + .016, 3)]), .0045, .0045), uv=white, ao=1.); ym = lambda u: (lt(u) + lb(u)) / 2 - .004
    for uu, w, h in ((.690, .104, .092), (.812, .104, .088)): P = line(s, ym, 1, uu, -.0008)[0]; R = frame(nrm(s, P[None])[0]); two('chrome', plate(rrect(w, h, .012, 3), .003, 0).move(P - R[:, 2] * .002, R), '#7c8084'); two('dglass', plate(rrect(w - .016, h - .016, .008, 2), .0015, 0).move(P + R[:, 2] * .001, R), '#9aa4aa', ao=1.); two('lamp', plate(rrect(w * .5, .012, .002, 1), .0015, 0).move(P + R[:, 2] * .002, R), uv=white, ao=1.)
    ya = lambda u: (lt(u) + lb(u)) / 2 - .002
    for k in (-.4, 0, .4): two('blink', rib(line(s, lambda u: ya(u) + (lt(u) - lb(u)) * .40 * k, 1, np.linspace(.930, 1.170, 5)), .013), uv=amber, ao=1.)
    for u in (np.linspace(a, 1.075, 7),): [two('lamp', bar(line(s, T(k), -1, u, -.001), .0045, .0045), uv=red, ao=1.) for k in (0, 1)]
    for u in (a, 1.075): two('lamp', bar(np.array([line(s, T(k), -1, u, -.001)[0] for k in (0, .5, 1)]), .0045, .0045), uv=red, ao=1.)
    for k in (.25, .5, .75): two('blink', rib(line(s, T(k), -1, np.linspace(a + .02, 1.05, 5)), .034), uv=red if k < .7 else amber, ao=1.)
    a2 = float(c['bx'](1.0)) + .030; two('lamp', bar(line(s, T(0.), -1, np.linspace(.500, a2, 4), -.001), .0045, .0045), uv=red, ao=1.); two('chrome', rib(line(s, T(.72), -1, np.linspace(.51, .70, 3)), .036), '#d8dcde')
    two('blink', patch(s, base, Q['refl'], ((0, .4, -2.6), (1.2, .7, -1.5)), -.008, .2), uv=red, ao=1.)
    # openings
    pocket(s, G, Q['band'], nose, .070); pocket(s, G, Q['intake'], nose, .050); pocket(s, G, Q['vent'], ((0, .4, 1.3), (1.2, .9, 2.5)), .020, two=True)
    for y in (.735, .797, .859): x = np.linspace(-.475 - .27 * (y - .735), .475 + .27 * (y - .735), 7); P = end_pt(s, x, y + 0 * x, 1); G('dglass', bar(P - (0, 0, .018), .012, .0125), ao=.9)
    for y in (.350, .395): x = np.linspace(-.47, .47, 5); P = end_pt(s, x, y + 0 * x, 1); G('rubber', bar(P - (0, 0, .025), .010, .003), '#777777')
    for y in (.690, .640): p, f = at_skin(s, y, 1, .960, .004); two('chrome', plate(rrect(.070, .034, .006, 2), .008, 0).move(p - f[:, 2] * .008, f), '#c8ccd0')
    # rails, spoiler, wiper, load floor
    z = np.linspace(.02, -1.80, 7); p = top_pt(s, np.full(7, .600), z); two('rubber', bar(p + (0, .034, 0), .011, .009), '#444444'); [two('rubber', rbox(p[i] + (0, .010, 0), (.026, .044, .11), .0001), '#444444') for i in (0, 3, 6)]
    X = np.linspace(-.545, .545, 7); G_ = np.array([[(x, float(top_pt(s, np.array([x]), max(z, -2.02))[0, 1]) + dy - .105 * max(0, -2.02 - z), z + .20 * x * x) for z, dy in ((-1.99, .004), (-2.06, .012), (-2.16, .020), (-2.255, .008), (-2.258, -.010), (-2.10, -.046))] for x in X]); g = grid(G_, cv=True, ang=50); G('cpaint', g if (g.N[:, 1] * (g.V[:, 1] - g.V[:, 1].mean())).sum() > 0 else g.flip()); [G('cpaint', fan(G_[i], q)) for i, q in ((0, 1), (-1, -1))]; G('blink', rbox((0, float(top_pt(s, np.zeros(1), -2.02)[0, 1]) - .026, -2.257), (.34, .010, .010), .0001), uv=red, ao=1.)
    P = end_pt(s, np.linspace(-.02, -.40, 5), 1.178, -1); G('rubber', bar(P + nrm(s, P) * .012, .006, .007), '#555555'); B_ = lambda lo_, hi_, ti='#3c3c3e': G('rubber', b2(lo_, hi_, .0001), ti); B_((-.62, .655, -2.24), (.62, .69, -1.28)); [B_((sg * .60, .66, -2.22), (sg * .76, 1.10, -1.20), '#55534f') for sg in (1, -1)]; G('fabric', rbox((0, .93, -1.375), (1.20, .60, .02), .0001, 2, Rx(-.46)), '#4a4744', T=.8); B_((-.60, .29, -2.16), (.60, .33, -1.80), '#222222')
    return M
MAKE = dict(car0=lambda: car_web(Soft()), car1=suv)
if __name__ == '__main__':
    names = sys.argv[2].split(',') if len(sys.argv) > 2 else list(MAKE); out = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] != '-' else f'{K.MODELS}/city_cars.glb.bin'; L = []
    for n in names: W.LOG.clear(); M = MAKE[n](); os.environ.get('LOGM') and [print(q) for q in LOG if q[2] > (18 if LO else 60)]; print(n, sum(M.tris().values()), M.tris(), flush=True); M.bake(24, 1.2, 0.); L.append(M)
    K.write_glb(out, L)
