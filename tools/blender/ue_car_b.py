"""The SUV for Unreal: a mid-size family car on tall wheels. /opt/bl/v/bin/python tools/blender/ue_car_b.py [out.blend | out.glb]"""
from ue_car_fam import *
from ue_car_lib import _rbox
class SkinB(Skin):
    name = 'car_b'; R = .368; AX = (1.44, -1.42); ARCH = .425; CYC = .82; ZF, ZR = 1.95, -1.98; HALF = (.95, .72); LIFT = (.20, 1.035); END = (2.33, 2.40)
    WID = [(-2.6, .80), (-2.35, .900), (-2.0, .950), (-1.6, .972), (-1.2, .968), (-.6, .952), (0, .946), (.6, .950), (1.1, .962), (1.45, .974), (1.8, .962), (2.05, .925), (2.25, .860), (2.5, .76)]
    CREASE = [(-2.5, 1.000), (-1.6, .985), (-.8, .965), (0, .950), (.9, .940), (1.6, .925), (2.4, .90)]; SILL = .22
    LOW = [(-.6, -.07), (0, 0), (.10, .012), (.24, .026), (.42, .050), (.58, .058), (.74, .040), (.86, .022), (.97, .032), (1.1, .09), (1.3, .2)]
    TOP = [(-2.7, 1.12), (-2.2, 1.12), (-1.6, 1.115), (-.8, 1.105), (.1, 1.098), (.7, 1.100), (1.1, 1.098), (1.45, 1.085), (1.8, 1.058), (2.05, 1.022), (2.22, .982), (2.5, .89)]; CROWN = .070
    CREST = (.018, .70, .10, 1.45, .55); CREST_R = (0, .7, .1, -1.4, .5)
    NOSE = [(0, 2.05), (.15, 2.17), (.26, 2.255), (.38, 2.305), (.50, 2.325), (.62, 2.330), (.74, 2.328), (.86, 2.318), (.94, 2.300), (1.02, 2.24), (1.2, 2.08)]; NS = (.045, .20)
    TAIL = [(0, -2.12), (.16, -2.22), (.28, -2.320), (.40, -2.385), (.52, -2.405), (.60, -2.402), (.68, -2.372), (.80, -2.362), (.95, -2.362), (1.08, -2.352), (1.20, -2.318), (1.35, -2.262), (1.50, -2.200), (1.62, -2.150), (1.8, -2.07)]; TS = (.030, .13)
    FLOOR = [(-2.6, .40), (-2.2, .27), (-1.8, .225), (0, .215), (1.7, .225), (2.1, .26), (2.5, .35)]
    ROOF = [(-3.0, 1.60), (-2.4, 1.645), (-1.9, 1.688), (-1.2, 1.722), (-.6, 1.728), (-.1, 1.716), (.28, 1.655), (.60, 1.530), (.92, 1.335), (1.3, 1.10), (1.8, .78), (2.4, .4)]; SWEEP = (.17, 0.); RCROWN = .070
    CAB = [(-2.8, .770), (-2.2, .815), (-1.6, .850), (-1.0, .866), (-.5, .872), (.2, .868), (.8, .845), (1.3, .785), (2.0, .65)]; TUMBLE = (.30, .22, 1.07)
    KE, KN, KG = .20, .10, .11; KB = (.020, .020); KT = (.17, .06)  # corners of the tail: at the body, at the roof
    ROOFB = ((-1, 1, -2.2), (1, 1.7, .7)); PILB = ((0, .85, -2.3), (1.2, 1.7, 1.4)); POST, BELT = 1.385, 1.18; HEAD = .285
    TW, HUBX, LIN = .245, .842, (.53, .925); WHEEL = dict(N=10, half=(.050, .0065, .0), slot=False)
    def front(s, P): a = smax(s.side(P), s.lid(P), s.KS); a = smax(a, s.nose(P), s.KN + (s.KE - s.KN) * sstep(.40, .80, np.abs(P[:, 0]))); return smax(a, s.under(P), s.KF)
    def low(s, P): return smax(s.front(P), s.tail(P), s.KT[0])
    def cab(s, P): return smax(smax(s.roof(P), s.pane(P), s.KG), s.t(P[:, 2]) - .14 + .4 * sstep(1.35, 1.8, P[:, 2]) - P[:, 1], .02)
    def __call__(s, P): return smax(smin(s.front(P), s.cab(P), s.KB[0]), s.tail(P), s.KT[0] + (s.KT[1] - s.KT[0]) * sstep(1.0, 1.35, P[:, 1]))
def lines(s):
    """regions of the skin, all named by what they are"""
    X, Y, Z = (lambda P: P[:, 0]), (lambda P: P[:, 1]), (lambda P: P[:, 2]); ax = lambda P: np.abs(P[:, 0]); E = lambda *r, rad=.02: Edge(s, *r, rad=rad); q = {}
    zz, low, cab, pane, roof = s.zz, s.front, s.cab, s.pane, s.roof; E0, E1 = s.END; uf = lambda P: ax(P) + E0 - Z(P); ur = lambda P: ax(P) + Z(P) + E1; ro0, ro1 = (lambda P: s.rho(P, 0)), (lambda P: s.rho(P, 1)); A = s.ARCH; CL = A + .055
    q['arch0'], q['arch1'] = E(lambda P: ro0(P) - A), E(lambda P: ro1(P) - A); q['well'] = E(lambda P: ax(P) - .665, lambda P: A - np.minimum(ro0(P), ro1(P)), rad=.03); q['left'] = E(X); q['rear'] = E(lambda P: -Z(P))
    # nose lines
    lt, lb = Crv([(0, .930), (.4, .930), (.8, .934), (1.1, .944), (1.4, .958)]), Crv([(0, .775), (.5, .778), (.8, .784), (1.0, .800), (1.2, .838), (1.4, .89)])
    hx = Crv([(.6, .775), (1.2, .760), (1.6, .738), (1.9, .708), (2.3, .66)]); hfr = lambda P: Y(P) - lt(uf(P)) - .001
    q['hood'] = E(lambda P: hx(Z(P)) - ax(P), hfr, lambda P: cab(P) - .034, Z, rad=.03); q['cowl'] = E(lambda P: hx(Z(P)) - ax(P), lambda P: .032 - cab(P), Z, lambda P: .008 - low(P), rad=.01)
    q['lamp'] = E(lambda P: lt(uf(P)) - Y(P), lambda P: Y(P) - lb(uf(P)), lambda P: uf(P) - .560 - .30 * (lt(uf(P)) - Y(P)), lambda P: 1.235 - uf(P), X, Z, rad=.024)
    q['band'] = E(lambda P: .905 - Y(P), lambda P: Y(P) - .690, lambda P: .515 - .28 * (.905 - Y(P)) - ax(P), Z, rad=.030)
    clf = Crv([(0, .468), (.6, .468), (.9, .480), (1.2, .52), (1.6, .56)]); q['intake'] = E(lambda P: .430 - Y(P), lambda P: Y(P) - .315, lambda P: .48 + .4 * (.430 - Y(P)) - ax(P), Z, rad=.025)
    q['vent'] = E(lambda P: .735 - Y(P), lambda P: Y(P) - .585, lambda P: uf(P) - .900 - .25 * (Y(P) - .585), lambda P: 1.010 + .10 * (Y(P) - .585) - uf(P), X, Z, rad=.016)
    bc = Crv([(.2, 1.70), (.45, 1.80), (.62, 1.87), (.74, 1.935), (.86, 2.00), (1.1, 2.08)]); q['bump_f'] = E(lambda P: Z(P) - bc(Y(P)), lambda P: lt(uf(P)) - Y(P), rad=.002)
    # black cladding: over the arches, along the sills, under both bumpers
    clr = Crv([(0, .535), (.7, .535), (1.0, .530), (1.3, .54), (1.6, .56)]); q['clad'] = Any(E(lambda P: CL - ro0(P)), E(lambda P: CL - ro1(P)), E(lambda P: .405 - Y(P)), E(lambda P: Z(P) - 1.6, lambda P: clf(uf(P)) - Y(P), rad=.002), E(lambda P: -1.6 - Z(P), lambda P: clr(ur(P)) - Y(P), rad=.002), rad=.012)
    q['lip'] = E(lambda P: .262 - Y(P)); q['side'] = E(lambda P: 1.70 - Z(P), lambda P: Z(P) + 1.72); q['nosec'] = E(lambda P: Z(P) - 1.70); q['tailc_'] = E(lambda P: -1.72 - Z(P)); q['skid'] = E(lambda P: .312 - Y(P), lambda P: .43 - ax(P) + .3 * (Y(P) - .312), Z, rad=.03)
    # glass
    q['screen'] = E(lambda P: low(P) - .012, lambda P: -pane(P) - .042, lambda P: zz(P) - .275, rad=.05); q['roofg'] = E(lambda P: .265 - zz(P), lambda P: Z(P) + 1.985, lambda P: -pane(P) - .045, rad=.035)
    top = lambda P: -roof(P) - .062; bel = lambda P: low(P) - .014; dlo = [top, bel, X, lambda P: Z(P) + 2.00 - .30 * (Y(P) - 1.13)]; q['dlo'] = E(*dlo, rad=.045); three = [top, bel, X]
    q['gl_f'] = E(*dlo, lambda P: Z(P) + .275, lambda P: .86 - Z(P), rad=.018); q['pil_bf'] = E(*three, lambda P: -.279 - Z(P), lambda P: Z(P) + .318, rad=.004); q['pil_br'] = E(*three, lambda P: -.322 - Z(P), lambda P: Z(P) + .361, rad=.004); cq = lambda P: Z(P) + 1.090 - .10 * (Y(P) - 1.13)
    q['gl_r'] = E(*dlo, lambda P: -.365 - Z(P), cq, rad=.018); q['pil_c'] = E(*three, lambda P: -cq(P) - .004, lambda P: cq(P) + .060, rad=.004); q['gl_q'] = E(*dlo, lambda P: -cq(P) - .064, rad=.030); q['sail'] = E(*dlo, lambda P: Z(P) - .864, rad=.012)
    zf_ = Crv([(.35, .90), (.6, .93), (.8, .935), (.95, .915), (1.1, .87), (1.2, .82)]); zb_ = Crv([(.35, -.262), (.7, -.285), (1.0, -.318), (1.2, -.33)]); ys = lambda P: Y(P) - .409
    q['door_f'] = E(lambda P: zf_(Y(P)) - Z(P), lambda P: Z(P) - zb_(Y(P)), ys, lambda P: cab(P) - .006, X, rad=.05); q['door_r'] = E(lambda P: zb_(Y(P)) - Z(P), lambda P: ro1(P) - CL - .004, lambda P: Z(P) + 1.215 - .25 * (Y(P) - 1.1), ys, lambda P: cab(P) - .006, X, rad=.05); q['front'] = E(lambda P: Z(P) - zf_(Y(P)), lambda P: cab(P) - .006, X)
    hy = Crv([(-1.4, 1.010), (0, .985), (1, .972)]); hd = lambda z0: E(lambda P: .018 - np.abs(Y(P) - hy(Z(P))), lambda P: .104 - np.abs(Z(P) - z0), X, rad=.017); q['han_f'], q['han_r'] = hd(-.140), hd(-1.030)
    q['flap'] = E(lambda P: .070 - np.abs(Y(P) - 1.005), lambda P: .080 - np.abs(Z(P) + 1.66), X, rad=.024)
    # tail: the gate with its glass, upright lamps that turn the corner and run a short way into the gate
    bx = Crv([(.58, .655), (.80, .700), (1.0, .715), (1.15, .700), (1.35, .640), (1.55, .580), (1.72, .54)]); inn = lambda P: bx(Y(P)) - ax(P); q['boot'] = E(inn, lambda P: Y(P) - .610, lambda P: -1.985 - Z(P), rad=.040)
    q['backl'] = E(lambda P: inn(P) - .050, lambda P: Y(P) - 1.150, lambda P: 1.560 - Y(P), lambda P: -Z(P) - 1.6, rad=.050)
    tt, tb = Crv([(.3, 1.045), (.6, 1.050), (.75, 1.10), (.9, 1.145), (1.3, 1.150)]), Crv([(.3, .935), (.6, .930), (.75, .875), (.9, .845), (1.3, .880)])
    q['tail'] = E(lambda P: tt(ur(P)) - Y(P), lambda P: Y(P) - tb(ur(P)), lambda P: -inn(P) - .001, lambda P: 1.115 - ur(P), X, lambda P: -Z(P), rad=.018); q['tailc'] = E(lambda P: tt(ur(P)) - Y(P), lambda P: Y(P) - tb(ur(P)), lambda P: inn(P) - .012, lambda P: ax(P) - .420, X, lambda P: -Z(P), rad=.018)
    q['nump_r'] = E(lambda P: .205 - ax(P), lambda P: .088 - np.abs(Y(P) - .835), lambda P: -Z(P), rad=.03); rc = Crv([(.2, -1.72), (.55, -1.80), (.70, -1.90), (.85, -2.0), (1.0, -2.06)]); q['bump_r'] = E(lambda P: rc(Y(P)) - Z(P), lambda P: tb(ur(P)) + .012 - Y(P), rad=.002)
    q['refl'] = E(lambda P: .013 - np.abs(Y(P) - .520), lambda P: .085 - np.abs(ur(P) - .72), X, lambda P: -Z(P), rad=.009)
    q['_'] = dict(lt=lt, lb=lb, tt=tt, tb=tb, bx=bx, rc=rc, bc=bc, clf=clf, clr=clr); return q
def skins(s, C, Q, base, dens=1., web=None):
    """cuts the skin into its panels"""
    K = Cutter(s, C, base, dens, web); lo, panel, pane, frit = K.lo, K.panel, K.pane, K.frit; N = Not; q = Q; M = lambda k: N(mirror(q[k])); some = lambda *k: () if lo else k; W2 = (2, 1.75)
    cl = N(Grow(q['clad'], .0)); nose = ((-2, .1, 1.3), (2, 1.2, 2.5)); aft = ((-2, .1, -2.6), (2, 1.3, -1.5)); L = ((.3, .1, -2.6), (2, 1.75, 2.5)); side = ((.3, .9, -2.3), (2, 1.75, 1.3))
    panel('bonnet', 'paint', q['hood'], ((-1, .7, .3), (1, 1.4, 2.4)), 3800, .024); panel('body', 'trim', All(q['cowl'], N(q['screen'])), ((-1, .7, .3), (1, 1.4, 2.4)), 700, .03, .002, 1)
    for n in some(*'fr'): panel(f'door_{n}%s', 'paint', All(q['door_' + n], N(q['han_' + n])), ((.3, .3, -1.6), (2, 1.3, 1.2)), 1500, .020, two=True, fine=1.3); panel(f'door_{n}%s', 'paint', q['han_' + n], ((.3, .7, -1.6), (2, 1.3, 1.2)), 260, .012, .0025, gap=.0022, two=True)
    panel('body', 'paint', All(q['front'], N(q['hood']), N(q['cowl']), cl, N(q['bump_f']), N(q['lamp']), N(q['screen'])), ((.3, .3, .6), (2, 1.4, 2.4)), 2400, .030, two=True)
    panel('body', 'paint', All(q['bump_f'], cl, N(q['hood']), N(q['lamp']), M('lamp'), N(q['band']), *some(N(q['vent']), M('vent'))), nose, 4000, .030, fine=1.3)
    panel('body', 'paint', All(q['left'], *some(N(q['door_f']), N(q['door_r']), N(q['flap'])), N(q['front']), N(Grow(q['dlo'], 0 if lo else .010)), N(q['screen']), N(q['roofg']), N(q['boot']), N(q['cowl']), N(q['hood']), cl, N(q['bump_r']), N(q['tail'])), ((-.02, .3, -2.6), (2, 1.8, 1.4)), 3000, .024, two=True, fine=1.35); lo or panel('body', 'paint', q['flap'], ((.3, .8, -2), (2, 1.3, -1.3)), 300, .010, two=True)
    panel('boot', 'paint', All(q['boot'], N(q['backl']), N(q['tailc']), M('tailc'), N(q['nump_r'])), ((-1, .5, -2.6), (1, 1.8, -1.8)), 2600, .024, k=2)
    panel('body', 'paint', All(q['bump_r'], cl, N(q['boot']), N(q['tail']), M('tail')), aft, 3000, .030, k=2); panel('body', 'paint', q['roofg'], ((-1, 1.3, -2.2), (1, 1.8, .7)), 1700, .022)
    # cladding, a little proud of the paint
    dark = lambda e, box, n, **k: panel('body', 'trim', e, box, n, .020, .004, 3, out=.007, gap=.0004, fine=2.2, **k); cz = lambda a, b: Edge(s, lambda P: P[:, 2] - a, lambda P: b - P[:, 2]); base_ = (q['clad'], q['arch0'], q['arch1'], N(q['well']), N(q['lip']))
    dark(All(*base_, q['nosec'], N(q['intake']), N(q['skid'])), nose, 1700); dark(All(*base_, q['side'], q['left']), ((.3, .1, -2), (2, 1.0, 2.0)), 1200, two=True, k=2); dark(All(*base_, q['tailc_'], *some(N(q['refl']), M('refl'))), aft, 1700)
    panel('body', 'chrome', All(q['skid'], N(q['lip'])), nose, 300, .02, .003, 2, out=.010, gap=-.004, fine=2.); panel('body', 'trim', All(q['lip'], N(q['well'])), ((-2, .05, -2.6), (2, .4, 2.5)), 2000, .02, .002, 1)
    for n, d in (('gl_f', 'glass_f%s'), ('gl_r', 'glass_r%s'), ('gl_q', 'body')): pane(d, q[n], side, 420, two=True); frit(d, Grow(q[n], -.002), side, .012 if n != 'gl_q' else .019, .0046, 240, True)
    for n, d in (('pil_bf', 'door_f%s'), ('pil_br', 'door_r%s'), ('pil_c', 'body'), ('sail', 'door_f%s')): panel(d, 'gloss', q[n], side, 160, .006, .001, 1, gap=.0008, two=True)
    panel('body', 'trim', All(Grow(q['dlo'], .0085), N(Grow(q['dlo'], -.0005)), rad=.001), side, 1200, .008, .0015, 2, gap=.0003, two=True)
    S = ((-1, .9, .1), (1, 1.75, 1.7)); G = ((-1, .9, -2.6), (1, 1.75, -1.7)); pane('glass_front', q['screen'], S, 900, .0050); frit('glass_front', Grow(q['screen'], -.003), S, .034, .0054, 700); pane('glass_rear', q['backl'], G, 700, .0042); frit('glass_rear', Grow(q['backl'], -.003), G, .040, .0046, 700)
    lens = {}
    for n, b, d in (('lamp', ((0, .6, 1.5), (1.2, 1.1, 2.5)), 'body'), ('tail', ((0, .7, -2.6), (1.2, 1.3, -1.5)), 'body'), ('refl', ((0, .4, -2.6), (1.2, .7, -1.5)), 'body'), ('tailc', ((0, .7, -2.6), (1.2, 1.3, -1.5)), 'boot')): lens[n] = None if lo and n == 'refl' else pane(d, q[n], b, 380 if n != 'refl' else 60, .003, .0012, True, 'lamp_clear' if n == 'lamp' else 'lamp_red')
    return lens
PIV = {'door_f%s': (.90, .82, .915), 'door_r%s': (.90, .82, -.315), 'glass_f%s': (.84, 1.07, .3), 'glass_r%s': (.84, 1.07, -.7), 'bonnet': (0, 1.09, 1.12), 'boot': (0, 1.675, -2.0), 'glass_front': (0, 1.1, 1.0), 'glass_rear': ((0, 1.35, -2.26), 'boot')}
def lamps(s, C, lens, q):
    lt, lb, tt, tb, bx = (q[k] for k in ('lt', 'lb', 'tt', 'tb', 'bx')); v, t = lens['lamp']; bucket(s, v, t, .095, 'lamp_in', C, 'body'); ym = lambda u: (lt(u) + lb(u)) / 2 - .004
    # front: two deep square projectors, a running light along the top that turns down between them and the wing, amber blocks in the corner
    for uu, w, h in ((.690, .104, .092), (.812, .104, .088)): P = along(s, ym, 1, [uu, uu + .004], .050); projector(s, C, P[0], nrm(s, P[:1])[0] * (.45, 0, 1), w, h)
    y1 = lambda u: lt(u) - .014; u = np.linspace(.600, 1.205, 40); P = np.r_[along(s, y1, 1, u, .014)]; C.both('body', 'lamp_white', tube(P, 1, 8, sq=(.0045, .0045))); C.both('body', 'chrome', tube(along(s, lambda u: y1(u) - .0075, 1, u, .018), 1, 8, sq=(.0010, .014)))
    dn = np.array([along(s, (lambda q, y=y: np.full(np.shape(q), y)), 1, [.893], .014)[0] for y in np.linspace(float(lt(.89)) - .016, float(lb(.89)) + .016, 9)]); C.both('body', 'lamp_white', tube(dn, 1, 8, sq=(.0045, .0045)))
    ya = lambda u: (lt(u) + lb(u)) / 2 - .002; h = lambda u: float(lt(u) - lb(u)) * .36 - .004  # amber: a row of ribs on a bright strip that narrows towards the wing
    for k in np.linspace(-.5, .5, 5): C.both('body', 'lamp_amber', tube(along(s, lambda u: ya(u) + (lt(u) - lb(u)) * .40 * k, 1, np.linspace(.930, 1.170, 24), .030), 1, 8, sq=(.0030, .0052)))
    G = np.array([along(s, lambda u: ya(u) + (lt(u) - lb(u)) * .52 * k, 1, np.linspace(.922, 1.180, 24), .036) for k in (-.5, .5)]); g = grid(G); C.both('body', 'chrome', g if (g.N[:, 2]).mean() > 0 else g.flip())
    # tail: an upright lamp round the corner with a short arm in the gate
    v, t = lens['tail']; bucket(s, v, t, .045, 'lamp_back', C, 'body'); v, t = lens['tailc']; bucket(s, v, t, .036, 'lamp_back', C, 'boot'); v, t = lens['refl']; bucket(s, v, t, .004, 'lamp_block', C, 'body'); a = float(bx(1.0)) + .075
    C.both('body', 'lamp_glow', loop_line(s, tt, tb, -1, a, 1.075, .010, .0045)); T = lambda k: lambda u: tt(u) - .034 - (tt(u) - tb(u) - .068) * k
    for i in range(6):
        for k in (.22, .50, .78): uu = a + .030 + i * .043; P = along(s, T(k), -1, [uu] * 2, .024); C.both('body', 'lamp_block' if k < .7 else 'lamp_amber', _rbox(.036, float(tt(uu) - tb(uu)) * .19, .012, .002, 2).copy().move(P[0], frame(nrm(s, P[:1])[0])))
    a2 = float(bx(1.0)) + .030; u = np.linspace(.500, a2, 12); C.both('boot', 'lamp_glow', tube(along(s, T(.0), -1, u, .010), .0045, 8)); [C.both('boot', 'lamp_led', _rbox(.040, .036, .012, .003, 2).copy().move((lambda P: P[0])(along(s, T(.72), -1, [.530 + i * .048] * 2, .022)), at_skin(s, .985, -1, .530 + i * .048)[1])) for i in range(4)]
def ends(s, C, Q, K):
    # grille: a dark box, three broad slats, a fine mesh behind
    v, t = K.take(Q['band'], ((-1, .5, 1.5), (1, 1.1, 2.5)), 0.)[0]; v, t = fewer(v, t, s, 240, 4e-4, .06); bucket(s, v, t, .080, 'under', C, 'body', False)
    sheets(s, C, 'gloss', 1, -.475, .475, (.735, .797, .859), .020, .013, .0125, taper=.27)
    for y in np.linspace(.700, .895, 14): x = np.linspace(-.46 - .25 * (y - .7), .46 + .25 * (y - .7), 21); P = end_pt(s, x, np.full(21, y), 1); C.add('body', 'trim', tube(P - (0, 0, .050), 1, 6, sq=(.004, .0016)))
    for x in np.linspace(-.47, .47, 33): P = end_pt(s, np.full(2, x), np.array([.694, .900]), 1); C.add('body', 'trim', tube(P - (0, 0, .052), 1, 6, sq=(.0016, .004), caps=False))
    P = end_pt(s, np.zeros(2), np.array([.797, .80]), 1)[0]; C.add('body', 'gloss', plate(rrect(.17, .075, .016, 6), .016, .005, 3).move(P + (0, 0, -.012), Rx(0)))  # radar cover, no badge
    C.add('body', 'lamp_clear', lathe([(.0085, 0), (.008, .002), (.005, .0035), (.0001, .004)], 20).move(R=Rx(PI / 2)).move(P + (0, .024, .0045)))
    v, t = K.take(Q['intake'], ((-1, .2, 1.5), (1, .6, 2.5)), 0.)[0]; v, t = fewer(v, t, s, 200, 4e-4, .06); bucket(s, v, t, .070, 'under', C, 'body', False); sheets(s, C, 'trim', 1, -.47, .47, (.340, .372, .404), .022, .010, .0026, taper=.3)
    v, t = K.take(Q['vent'], ((0, .4, 1.3), (1.2, .9, 2.5)), 0.)[0]; v, t = fewer(v, t, s, 90, 4e-4, .06); bucket(s, v, t, .040, 'trim', C, 'body')
    for y in (.690, .640): p, f = at_skin(s, y, 1, .960, .020); C.both('body', 'chrome', plate(rrect(.070, .034, .006, 4), .010, .002, 1).move(p - f[:, 2] * .010, f)); C.both('body', 'lamp_clear', plate(rrect(.064, .028, .005, 4), .006, .003, 2).move(p + f[:, 2] * .001, f))
    fit_plate(s, C, 'body', .575, 1, .012); fit_plate(s, C, 'boot', .835, -1, .010, .018); sensors(s, C, 1, (.26, .60), .530); sensors(s, C, -1, (.24, .56), .575)
def outside(s, C, Q, K):
    # roof rails on three feet, spoiler with the third brake light, rear wiper, aerial
    z = np.linspace(.02, -1.80, 40); p = top_pt(s, np.full(40, .600), z); r = p + np.c_[0 * z, .040 * np.minimum(1, np.minimum(np.arange(40), np.arange(40)[::-1]) / 3.) ** .6 - .004, 0 * z]; C.both('body', 'trim', tube(r, 1, 12, sq=(.013, .010))); [C.both('body', 'trim', rbox(p[i] + (0, .012, 0), (.026, .040, .11), .008, 4)) for i in (3, 20, 36)]
    X = np.linspace(-.545, .545, 31); sec = lambda x: [(-1.990, .004), (-2.06, .012), (-2.15, .020), (-2.235, .016), (-2.262, .004), (-2.258, -.010), (-2.20, -.022), (-2.10, -.046)]; ry = lambda x, z: float(top_pt(s, np.array([x]), max(z, -2.02))[0, 1]); G = np.array([[(x, ry(x, z) + dy - .30 * max(0, -2.02 - z) * .35, z + .20 * x * x) for z, dy in sec(x)] for x in X]); g = grid(G, cv=True, ang=50); C.add('boot', 'paint', g if (g.N[:, 1] * (g.V[:, 1] - g.V[:, 1].mean())).sum() > 0 else g.flip()); [C.add('boot', 'paint', fan(G[i], q)) for i, q in ((0, 1), (-1, -1))]
    y = ry(0, -2.02) - .028; C.add('boot', 'lamp_red', rbox((0, y + .002, -2.258), (.36, .012, .012), .004, 4)); C.add('boot', 'lamp_block', rbox((0, y + .002, -2.254), (.34, .007, .010), .001))
    pv = end_pt(s, 0., 1.118, -1)[0]; n = nrm(s, pv[None])[0]; X = np.linspace(-.02, -.40, 16); P = end_pt(s, X, 1.178 + 0 * X, -1); N = nrm(s, P); C.add('boot', 'trim', tube(P + N * .012, 1, 8, sq=(.005, .007))); C.add('boot', 'trim', tube(bez([pv + n * .020, pv + n * .030 + (-.05, .02, 0), P[8] + N[8] * .030, P[8] + N[8] * .018], 10), 1, 8, sq=(.008, .005))); C.add('boot', 'trim', lathe([(.024, -.02), (.024, .016), (.018, .022), (.0001, .024)], 20).move(R=Rx(PI / 2)).move(pv, frame(n)))
    fin = []
    for z, h, w in ((-1.60, .001, .003), (-1.64, .014, .016), (-1.70, .032, .022), (-1.76, .044, .021), (-1.80, .046, .014), (-1.81, .042, .003)): p = top_pt(s, np.zeros(2), z)[0]; fin.append([(w * np.cos(t) * (1 - .75 * np.sin(t)), p[1] - .002 + h * np.sin(t), z) for t in np.linspace(0, PI, 13)])
    C.add('body', 'paint', grid(np.array(fin), flip=True, ang=50)); [C.add('body', 'chrome', tube([(x, .262, -2.02), (x, .250, -2.30)], .030, 18)) for x in ()]
    C.add('body', 'under', rbox((0, .40, -2.05), (1.30, .16, .30), .03, 4)); C.add('body', 'under', rbox((0, .285, -2.24), (.070, .060, .16), .006)); C.add('body', 'under', rbox((0, .285, -2.326), (.050, .040, .02), .002))
def cargo(s, C, Q, K):
    """behind the seats: floor, side trims with their wheel boxes, seat backs, the inside of the gate"""
    B_ = lambda lo_, hi_, m='interior_plastic', r=.012: C.add('body', m, b2(lo_, hi_, r, 4)); B_((-.60, .655, -2.22), (.60, .690, -1.28), 'interior_carpet', .006); B_((-.70, .60, -2.27), (.70, .672, -2.215), 'interior_plastic', .010); C.add('body', 'interior_carpet', rbox((0, .93, -1.375), (1.20, .60, .02), .006, 2, Rx(-.46))); B_((-.66, .40, -2.20), (.66, .655, -1.24), 'under', .01)
    for lo_, hi_ in (((.600, .66, -2.20), (.76, 1.09, -1.20)), ((.585, 1.075, -2.20), (.79, 1.110, -1.20))): C.both('body', 'interior_plastic', b2(lo_, hi_, .014, 4))
    C.both('body', 'interior_plastic', rbox((.62, .80, -1.45), (.16, .26, .62), .06, 6)); C.both('body', 'interior_trim', rbox((.592, .98, -1.95), (.006, .030, .09), .004, 2))
    aperture(C, K, Q['boot'], ((-1, .5, -2.6), (1, 1.8, -1.8)))
    e = All(Grow(Q['boot'], -.030), Not(Grow(Q['backl'], .012)))
    for v, t in K.take(e, ((-1, .5, -2.6), (1, 1.8, -1.8)), .001): v, t = fewer(v, t, s, 500, 1e-3, .10); N = nrm(s, v); g = smooth_N(v - N * .055, t[:, ::-1], 50); C.add('boot', 'interior_plastic', join([g] + [grid(np.array([v[l] - N[l] * .055, v[l] - N[l] * (.012 if np.ptp(v[l][:, 1]) < .5 else .020)]), cv=True).flip() for l in loops(t)]))
    C.add('boot', 'interior_plastic', rbox((0, .72, -2.305), (.20, .035, .04), .01)); C.add('body', 'chrome', rbox((0, .69, -2.25), (.05, .02, .03), .004))
def cabin(s, C, Q, K, rear=True):
    L, U, QL, tk = lifted(s, C, Q, K); door_frames(L, U, QL, tk); jambs(L, U, QL, tk); mirrors(L, U); wipers(L, U); [seat(U, 'body', x, .02) for x in (.37, -.37)]; bench(U); belt(U, 'body', L); dash(L, U); lining(L, U, QL, tk, False)
def build():
    s = SkinB(); base = s.mesh(); C = Car(); Q = lines(s); lens = panels(s, C, Q, base, skins, (lines,)); K = Cutter(s, C, base); wheels(s, C); liners(s, C); lamps(s, C, lens, Q['_']); ends(s, C, Q, K); outside(s, C, Q, K); cabin(s, C, Q, K); cargo(s, C, Q, K); underside(s, C); pivots(C, PIV); return C, s
if __name__ == '__main__': main(build, 'car_b')
