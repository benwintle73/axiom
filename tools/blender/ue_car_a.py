"""The sedan for Unreal. /opt/bl/v/bin/python tools/blender/ue_car_a.py [out.blend | out.glb]  (x > 0 is the driver's side, left)"""
from ue_car_parts import *
G_, R_ = .0021, .0028  # half a shut line; radius of the rolled edge
def lines(s):
    """regions of the skin (Edge), all named by what they are"""
    X, Y, Z = (lambda P: P[:, 0]), (lambda P: P[:, 1]), (lambda P: P[:, 2]); ax = lambda P: np.abs(P[:, 0]); E = lambda *r, rad=.02: Edge(s, *r, rad=rad); q = {}
    zz, low, cab, pane, roof = s.zz, s.low, s.cab, s.pane, s.roof; uf = lambda P: np.abs(P[:, 0]) + 2.25 - P[:, 2]; ur = lambda P: np.abs(P[:, 0]) + P[:, 2] + 2.25; ro0, ro1 = (lambda P: s.rho(P, 0)), (lambda P: s.rho(P, 1)); A = s.ARCH
    q['arch0'], q['arch1'] = E(lambda P: ro0(P) - A), E(lambda P: ro1(P) - A)
    lt, lb = Crv([(.0, .738), (.3, .738), (.6, .740), (.9, .746), (1.1, .753), (1.4, .764)]), Crv([(.0, .612), (.5, .614), (.8, .620), (1.0, .638), (1.2, .672), (1.4, .722)])
    hx, hfr = Crv([(.6, .765), (1.2, .745), (1.6, .720), (1.9, .690), (2.3, .65)]), lambda P: Y(P) - lt(uf(P)) - .001
    q['hood'] = E(lambda P: hx(P[:, 2]) - ax(P), hfr, lambda P: cab(P) - .034, Z, rad=.03)
    q['cowl'] = E(lambda P: hx(P[:, 2]) - ax(P), lambda P: .032 - cab(P), Z, lambda P: .008 - low(P), rad=.01)
    # glass of the cabin
    q['screen'] = E(lambda P: low(P) - .012, lambda P: -pane(P) - .040, lambda P: zz(P) - .345, rad=.05); q['roofg'] = E(lambda P: .335 - zz(P), lambda P: zz(P) + .985, lambda P: -pane(P) - .040, rad=.035); q['backl'] = E(lambda P: low(P) - .030, lambda P: -pane(P) - .055, lambda P: -.995 - zz(P), rad=.05)
    dlo = [lambda P: -roof(P) - .050, lambda P: low(P) - .012, X, lambda P: z_(P) + 1.44]; z_ = Z
    q['dlo'] = E(*dlo, rad=.04); q['gl_f'] = E(*dlo, lambda P: Z(P) + .275, lambda P: .86 - Z(P), rad=.018); q['pil_b'] = E(*dlo[:3], lambda P: -.279 - Z(P), lambda P: Z(P) + .361, rad=.004); q['pil_bf'] = E(*dlo[:3], lambda P: -.279 - Z(P), lambda P: Z(P) + .318, rad=.004); q['pil_br'] = E(*dlo[:3], lambda P: -.322 - Z(P), lambda P: Z(P) + .361, rad=.004); q['gl_r'] = E(*dlo, lambda P: -.365 - Z(P), lambda P: Z(P) + 1.075, rad=.018); q['pil_c'] = E(*dlo[:3], lambda P: -1.079 - Z(P), lambda P: Z(P) + 1.110, rad=.004); q['gl_q'] = E(*dlo, lambda P: -1.114 - Z(P), rad=.018); q['sail'] = E(*dlo, lambda P: Z(P) - .864, rad=.012)
    # doors
    zf_ = Crv([(.2, .90), (.4, .93), (.6, .935), (.75, .915), (.9, .87), (1.0, .82)]); zb_ = Crv([(.2, -.262), (.5, -.285), (.8, -.318), (1.0, -.33)]); ys = lambda P: P[:, 1] - .272 - .010 * P[:, 2]
    q['door_f'] = E(lambda P: zf_(P[:, 1]) - Z(P), lambda P: Z(P) - zb_(P[:, 1]), ys, lambda P: cab(P) - .006, X, rad=.05); q['door_r'] = E(lambda P: zb_(P[:, 1]) - Z(P), lambda P: ro1(P) - A - .050, lambda P: Z(P) + 1.205 - .25 * (P[:, 1] - .9), ys, lambda P: cab(P) - .006, X, rad=.05); q['front'] = E(lambda P: Z(P) - zf_(P[:, 1]), lambda P: cab(P) - .006, X)
    hy = Crv([(-1.4, .800), (0, .765), (1, .745)]); hd = lambda z0: E(lambda P: .017 - np.abs(P[:, 1] - hy(P[:, 2])), lambda P: .098 - np.abs(P[:, 2] - z0), X, rad=.016); q['han_f'], q['han_r'] = hd(-.135), hd(-1.020)
    q['flap'] = E(lambda P: .062 - np.abs(P[:, 1] - .860 - .06 * (P[:, 2] + 1.62)), lambda P: .078 - np.abs(P[:, 2] + 1.62), X, rad=.022)
    # nose
    q['lamp'] = E(lambda P: lt(uf(P)) - Y(P), lambda P: Y(P) - lb(uf(P)), lambda P: uf(P) - .515 - .55 * (lt(uf(P)) - Y(P)), lambda P: 1.300 - uf(P), X, Z, rad=.022)
    q['band'] = E(lambda P: .702 - Y(P), lambda P: Y(P) - .586, lambda P: .455 - .55 * (.702 - Y(P)) - ax(P), Z, rad=.020)  # the grille
    q['intake'] = E(lambda P: .368 - Y(P), lambda P: Y(P) - .235, lambda P: .50 + .5 * (.368 - P[:, 1]) - ax(P), Z, rad=.03); q['vent'] = E(lambda P: .392 - Y(P), lambda P: Y(P) - .272, lambda P: uf(P) - .765 - .5 * (P[:, 1] - .272), lambda P: 1.015 - .9 * (P[:, 1] - .272) - uf(P), X, Z, rad=.022)
    q['lip'] = E(lambda P: .212 - Y(P)); bc = Crv([(.2, 1.60), (.45, 1.735), (.56, 1.80), (.66, 1.905), (.75, 1.99), (.9, 2.05)]); q['bump_f'] = E(lambda P: Z(P) - bc(P[:, 1]), lambda P: lt(uf(P)) - Y(P), rad=.002)
    # tail
    bx = Crv([(.5, .52), (.64, .545), (.78, .605), (.90, .655), (.97, .69), (1.1, .70)]); q['boot'] = E(lambda P: bx(P[:, 1]) - ax(P), lambda P: cab(P) - .050 - .05 * sstep(-1.9, -1.6, P[:, 2]), lambda P: Y(P) - .598, lambda P: -1.5 - Z(P), rad=.045)
    tt, tb = Crv([(0, .902), (.5, .902), (.9, .898), (1.3, .880)]), Crv([(0, .772), (.45, .772), (.7, .768), (.9, .772), (1.1, .790), (1.3, .820)]); q['tail'] = E(lambda P: tt(ur(P)) - Y(P), lambda P: Y(P) - tb(ur(P)), lambda P: ax(P) - bx(P[:, 1]) - .001, lambda P: 1.215 - ur(P), X, lambda P: -Z(P), rad=.014); q['tailc'] = E(lambda P: tt(ur(P)) - Y(P), lambda P: Y(P) - tb(ur(P)), lambda P: bx(P[:, 1]) - .012 - ax(P), lambda P: ur(P) - .455 - .45 * (P[:, 1] - .772), X, lambda P: -Z(P), rad=.016)
    q['nump_r'] = E(lambda P: .205 - ax(P), lambda P: .085 - np.abs(Y(P) - .722), lambda P: -Z(P), rad=.03); rc = Crv([(.2, -1.62), (.45, -1.715), (.58, -1.775), (.72, -1.85), (.85, -1.95), (1.0, -2.0)]); q['bump_r'] = E(lambda P: rc(P[:, 1]) - Z(P), lambda P: tb(ur(P)) + .012 - Y(P), rad=.002); q['diff'] = E(lambda P: .385 - .13 * sstep(.45, .85, ax(P)) - Y(P), lambda P: -1.9 - Z(P)); q['refl'] = E(lambda P: .011 - np.abs(Y(P) - .400), lambda P: .075 - np.abs(ur(P) - .66), X, lambda P: -Z(P), rad=.008)
    q['left'] = E(X); q['well'] = E(lambda P: ax(P) - .655, lambda P: A - np.minimum(ro0(P), ro1(P)), rad=.03); q['_'] = dict(lt=lt, lb=lb, tt=tt, tb=tb, bx=bx); return q
shell = ((.004, .024), (.016, .030), (.024, .085))  # a door is a box: its edge goes on (inset, depth) to the inner sheet
def skins(s, C, Q, base, dens=1., web=None):
    """cuts the skin into its panels"""
    V, T = base; N0 = unit(grad(s, V)); ctr = V[T].mean(1)
    lo = bool(web and web.get('lo'))
    def take(e, box, off=G_ + R_, k=1, amin=4e-4):
        lo, hi = np.array(box, float); m = ((ctr > lo) & (ctr < hi)).all(1); v, t = compact(V, T[m]); return biggest(*cut(v, t, e, s, off), k=k, amin=amin)
    def panel(name, mat, e, box, n, fl=.018, r=R_, rows=2, tol=3.5e-4, gap=G_, k=1, two=False, long=.09):
        if lo and mat != 'paint': return
        if web: r, rows, fl = max(r, .0035), 1, min(fl, .010) * (mat == 'paint') * (not lo)
        for v, t in take(e, box, (.001 if box[0][0] == -2 else -.004) if lo else gap + r, k):
            v, t = (even(v, t, s, web['tol'], web['step'] * ((.8 if lo else .62) if name == 'boot' else 1 if n > 1000 or lo else .7), web['bend'], web['least'], name == 'boot' and not lo) if mat == 'paint' else fewer(v, t, s, n * .1, 3e-3, .3)) if web else fewer(v, t, s, n * dens, tol, long); g = roll(v, t, s, e, r, rows, fl, shell if name[:4] == 'door' and n > 1000 and not web else ()); (C.both if two else C.add)(name, mat, g)
    def pane(name, e, box, n, h=.0042, gap=G_, two=False, mat='glass'):
        for v, t in take(e, box, -.008 if lo else gap): v, t = even(v, t, s, web['tol'], web['step'] * 1.6, web['bend'], web['least']) if web else fewer(v, t, s, n * dens, 2.5e-4, .08); m = unit(grad(s, v)); g = Geo(v - m * .004 * lo, t, m) if web else thick(v, t, s, h); (C.both if two else C.add)(name, mat, g)
        return v, t
    A = 9; full = ((-A, -A, -A), (A, A, A)); L = ((-.02, -A, -A), (A, A, A)); N = Not; q = Q
    panel('bonnet', 'paint', q['hood'], ((-1, .5, .3), (1, 1.2, 2.3)), 3800, .024); panel('body', 'trim', All(q['cowl'], N(q['screen'])), ((-1, .5, .3), (1, 1.2, 2.3)), 700, .03, .002, 1)
    for n in 'fr' if not lo else '': panel(f'door_{n}%s', 'paint', All(q['door_' + n], N(q['han_' + n])), ((.3, .1, -1.6), (2, 1.1, 1.2)), 1500, .020, two=True); panel(f'door_{n}%s', 'paint', q['han_' + n], ((.3, .5, -1.6), (2, 1.1, 1.2)), 260, .012, .0025, gap=.0022, two=True)
    panel('body', 'paint', All(q['front'], N(q['hood']), N(q['cowl']), q['arch0'], N(q['bump_f']), N(q['lamp']), N(q['lip']), N(q['screen'])), ((.3, .1, .6), (2, 1.2, 2.3)), 2600, .030, two=True)
    panel('body', 'paint', All(q['bump_f'], q['arch0'], N(q['hood']), N(q['lamp']), N(mirror(q['lamp'])), N(q['band']), N(q['intake']), *(() if lo else (N(q['vent']), N(mirror(q['vent'])))), N(q['lip'])), ((-2, .1, 1.3), (2, 1.0, 2.4)), 4300, .030)
    pan = All(q['left'], *(() if lo else (N(q['door_f']), N(q['door_r']), N(q['flap']))), N(q['front']), N(Grow(q['dlo'], 0 if lo else .010)), N(q['screen']), N(q['roofg']), N(q['backl']), N(q['boot']), N(q['cowl']), N(q['hood']), q['arch1'], N(q['bump_r']), N(q['tail']), N(q['lip'])); panel('body', 'paint', pan, ((-.02, .1, -2.3), (2, 1.5, 1.4)), 3500, .024, two=True); lo or panel('body', 'paint', q['flap'], ((.3, .6, -2), (2, 1.1, -1.3)), 300, .010, two=True)
    panel('boot', 'paint', All(q['boot'], N(q['tailc']), N(mirror(q['tailc'])), N(q['nump_r'])), ((-1, .4, -2.4), (1, 1.2, -1.3)), 2300, .024, k=2)
    panel('body', 'paint', All(q['bump_r'], q['arch1'], N(q['boot']), N(q['tail']), N(mirror(q['tail'])), N(q['diff']), N(q['lip']), *(() if lo else (N(q['refl']), N(mirror(q['refl']))))), ((-2, .1, -2.4), (2, 1.2, -1.4)), 4000, .030)
    # black parts of the skin
    panel('body', 'trim', All(q['lip'], N(q['well']), N(q['diff'])), ((-2, .05, -2.4), (2, .4, 2.4)), 2000, .02, .002, 1); panel('body', 'trim', All(q['diff'], N(q['well'])), ((-2, .05, -2.4), (2, .5, -1.4)), 1600, .02, .002, 1)
    for n, d in (('gl_f', 'door_f%s'), ('gl_r', 'door_r%s'), ('gl_q', 'body')): pane(d if d == 'body' else d.replace('door', 'glass'), q[n], ((.3, .7, -1.7), (2, 1.5, 1.3)), 420, two=True, mat='glass')
    for n, d in (('pil_bf', 'door_f%s'), ('pil_br', 'door_r%s'), ('pil_c', 'door_r%s'), ('sail', 'door_f%s')): panel(d, 'gloss', q[n], ((.3, .7, -1.7), (2, 1.5, 1.3)), 160, .006, .001, 1, gap=.0008, two=True)
    panel('body', 'trim', All(Grow(q['dlo'], .0085), N(Grow(q['dlo'], -.0005)), rad=.001), ((.3, .7, -1.7), (2, 1.5, 1.3)), 1200, .008, .0015, 2, gap=.0003, two=True)
    pane('glass_front', q['screen'], ((-1, .7, .1), (1, 1.5, 1.7)), 900, .0050); panel('body', 'paint', q['roofg'], ((-1, 1, -1.4), (1, 1.5, .7)), 1500, .022); pane('glass_rear', q['backl'], ((-1, .7, -2.2), (1, 1.5, -.7)), 700, .0042)
    def frit(name, e, box, w, dep, n, two=False):  # the printed black edge on the inside of the glass
        if lo: return
        for v, t in take(All(e, N(Grow(e, -w)), rad=.001), box, .0002, 2): v, t = fewer(v, t, s, n * dens * (.12 if web else 1), 3e-3 if web else 4e-4, .3 if web else .08); m = unit(grad(s, v)); g = Geo(v - m * .003, t, m) if web else join([Geo(v - m * dep, t, m), Geo(v - m * (dep + .0004), t[:, ::-1], -m)]); (C.both if two else C.add)(name, 'frit', g)
        if web or w < .02: return
        for v, t in take(Grow(e, -w), box, 0.):  # the dots that thin out towards the clear glass
            v, t = fewer(v, t, s, n * dens, 3e-4, .05)
            for L in loops(t): p = v[L]; o = Grow(e, -w)(p)[1]; l = np.r_[0, np.cumsum(np.linalg.norm(np.roll(p, -1, 0) - p, axis=1))]; l = l / l[-1] * round(l[-1] / .020); k = np.r_[np.arange(len(L)), 0]; R = [onto(s, p - o * a, 2) for a in (0, .008, .016)]; M_ = [unit(grad(s, q)) for q in R]; m = len(k); C.add(name, 'frit_dots', Geo(np.concatenate([(q - n_ * dep)[k] for q, n_ in zip(R, M_)]), quads(3, m, flip=True), np.concatenate([n_[k] for n_ in M_]), np.concatenate([np.c_[l, np.full(m, b)] for b in (1., .5, 0.)])))
    frit('glass_front', Grow(q['screen'], -.003), ((-1, .7, .1), (1, 1.5, 1.7)), .034, .0054, 700); frit('glass_rear', Grow(q['backl'], -.003), ((-1, .7, -2.2), (1, 1.5, -.7)), .040, .0046, 700)
    for n, d in (('gl_f', 'glass_f%s'), ('gl_r', 'glass_r%s'), ('gl_q', 'body')): frit(d, Grow(q[n], -.002), ((.3, .7, -1.7), (2, 1.5, 1.3)), .012, .0046, 240, True)
    lens = {}
    for n, b in (('lamp', ((0, .5, 1.5), (1.2, .9, 2.4))), ('tail', ((0, .7, -2.4), (1.2, 1.1, -1.5))), ('refl', ((0, .3, -2.4), (1.2, .5, -1.5)))): lens[n] = None if lo and n == 'refl' else pane('body', q[n], b, 380 if n != 'refl' else 60, .003, .0012, True, 'lamp_clear' if n == 'lamp' else 'lamp_red')
    lens['tailc'] = pane('boot', q['tailc'], ((0, .7, -2.4), (1.2, 1.1, -1.5)), 260, .003, .0012, True, 'lamp_red')
    return lens, take, panel
def mirror(e):
    def f(P): d, t, n = e(P * (-1, 1, 1)); return d, t * (-1, 1, 1), n * (-1, 1, 1)
    return f
def panels(s, C, Q, base, dens=1., web=None):
    """the cut skin; kept on disk until its recipe changes"""
    import hashlib, pickle; here = os.path.dirname(os.path.abspath(__file__)); h = hashlib.md5(b''.join(open(f'{here}/{f}.py', 'rb').read() for f in ('ue_car_lib', 'ue_car_skin', 'ue_car_a')) + repr((s.name, dens, web)).encode()).hexdigest()[:12]; f = f'{WORK}/{s.name}_{h}.pkl'
    if os.path.exists(f): C.parts, lens = pickle.load(open(f, 'rb'))
    else: lens, _, _ = skins(s, C, Q, base, dens, web); pickle.dump((C.parts, lens), open(f, 'wb'))
    return lens
def build(s, base):
    """all parts of the car, whole and closed"""
    C = Car(); Q = lines(s); lens = panels(s, C, Q, base); V, T = base; ctr = V[T].mean(1)
    def take(e, box, off, k=1, amin=4e-4): lo, hi = np.array(box, float); m = ((ctr > lo) & (ctr < hi)).all(1); v, t = compact(V, T[m]); return biggest(*cut(v, t, e, s, off), k=k, amin=amin)
    for sd, sg in (('l', 1), ('r', -1)):  # hinges
        for n, p in (('door_f', (.86, .60, .915)), ('door_r', (.86, .60, -.315)), ('glass_f', (.80, .87, .3)), ('glass_r', (.80, .87, -.7))): C.part(n + sd); C.parts[n + sd]['pivot'] = np.array(p) * (sg, 1, 1)
    for n, p in (('bonnet', (0, .90, 1.14)), ('boot', (0, .985, -1.66)), ('glass_front', (0, .9, 1.0)), ('glass_rear', (0, 1.0, -1.6))): C.parts[n]['pivot'] = np.array(p, float)
    door_frames(s, C, Q, take); jambs(s, C, Q, take); wheels(s, C); liners(s, C); lamps(s, C, lens, *[Q['_'][k] for k in ('lt', 'lb', 'tt', 'tb', 'bx')]); mirrors(s, C); wipers(s, C); ends(s, C, Q, take); underside(s, C)
    for x in (.37, -.37): seat(C, 'body', x, .02)
    bench(C); belt(C, 'body', s); dash(s, C); lining(s, C, Q, take); return C, Q, lens, take
if __name__ == '__main__':
    import time; from ue_car_out import to_blend, to_glb, finish
    t0 = time.time(); s = Skin(); base = s.mesh(); print('skin', len(base[1]), round(time.time() - t0, 1), flush=True); C, Q, lens, take = build(s, base); print('built', round(time.time() - t0, 1), C.tris(), sum(C.tris().values()), flush=True)
    finish(s, C); out = sys.argv[1] if len(sys.argv) > 1 else WORK + '/car_a.blend'; (to_glb if out.endswith('.glb') else to_blend)(C, out); print('saved', round(time.time() - t0, 1))
