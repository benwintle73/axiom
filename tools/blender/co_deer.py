# An elk, cow and bull, standing square, looking to -z. Rigid: src/level/country/herds.js bends legs, neck and back in the vertex shader, by where a vertex lies.
# run: [LO=1] /opt/bl/v/bin/python tools/blender/co_deer.py
from city_lib import *
L = []; q = 1 if not LO else .5
FUR, BACK, PALE, DARK, HOOF, NOSE = [srgb(c) for c in ('#8a7152', '#76603f', '#a58f6e', '#3d2d20', '#1d1815', '#141110')]
def tube(m, P, S, nu, nv, col):  # P points, S (half width, half height). col(p, n) -> linear colour. Ends closed to a point
    P, S = np.array(P, float), np.array(S, float); nu, nv = max(6, int(nu * q)), max(4, int(nv * q)); t = np.linspace(0, len(P) - 1, nv + 1)
    def cr(A, x): i = np.clip(np.floor(x).astype(int), 0, len(A) - 2); f = (x - i)[:, None]; g = lambda k: A[np.clip(k, 0, len(A) - 1)]; a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)
    C, R = cr(P, t), np.maximum(cr(S, t), .003); V, N = [], []
    for i in range(nv + 1):
        d = C[min(i + 1, nv)] - C[max(i - 1, 0)]; d /= np.linalg.norm(d); x = np.array([1., 0, 0]); x -= d * (x @ d); x /= np.linalg.norm(x); y = np.cross(d, x)
        for j in range(nu): a = 2 * np.pi * j / nu; V.append(C[i] + x * np.cos(a) * R[i, 0] + y * np.sin(a) * R[i, 1]); n = x * np.cos(a) / R[i, 0] + y * np.sin(a) / R[i, 1]; N.append(n / np.linalg.norm(n))
    F, T = [], []
    for i in range(nv):
        for j in range(nu):
            a, b = i * nu + j, i * nu + (j + 1) % nu; f = [a, b, b + nu, a + nu]; p = [V[k] for k in f]
            if np.cross(p[2] - p[0], p[3] - p[1]) @ (N[a] + N[b + nu]) < 0: f = f[::-1]
            F.append(f); c = sum(V[k] for k in f) / 4; nn = sum(N[k] for k in f); T.append(col(c, nn / np.linalg.norm(nn)))
    for i, s in ((0, -1), (nv, 1)):
        k = len(V); V.append(C[i] + (C[min(i + 1, nv)] - C[max(i - 1, 0)]) * .02 * s); d = (C[-1] - C[-2] if s > 0 else C[0] - C[1])
        for j in range(nu): f = [i * nu + j, i * nu + (j + 1) % nu, k]; p = [V[z] for z in f]; f = f if np.cross(p[1] - p[0], p[2] - p[0]) @ d > 0 else f[::-1]; F.append(f); T.append(col(V[k], d / np.linalg.norm(d)))
    by = {}
    for f, c in zip(F, T): by.setdefault(tuple(np.round(c, 2)), []).append(f)
    # one smooth skin in several colours: faces grouped by colour, a few steps of it
    for c, fs in by.items(): m.add(V, fs, 'paint', np.array(c), ang=80)
def coat(p, n):
    b = np.clip(.5 + .5 * n[1], 0, 1); c = PALE * (1 - b) ** 2.2 + FUR * (1 - (1 - b) ** 2.2); k = np.clip((b - .80) / .2, 0, 1) * .8; c = c * (1 - k) + BACK * k; rump = np.clip((p[2] - .56) / .10, 0, 1) * np.clip(1 - abs(p[0]) / .13, 0, 1) * (n[2] > .1); c = c * (1 - rump) + srgb('#c9b48c') * rump; return np.round(c * 18) / 18
fur = lambda c: (lambda p, n: c)
def deer(name, stag):
    m = Mesh(name); L.append(m); g = 1.10 if stag else 1
    tube(m, [(0, .93, -.52), (0, .92, -.42), (0, .87, -.24), (0, .87, .05), (0, .90, .30), (0, .93, .50), (0, .93, .63)], [(.05, .09), (.115 * g, .19), (.15 * g, .235), (.158, .215), (.145, .195), (.135, .175), (.05, .08)], 20, 18, coat)
    tube(m, [(0, .94, -.36), (0, 1.08, -.50), (0, 1.25, -.61), (0, 1.40, -.68), (0, 1.47, -.71)], [(.105 * g, .17), (.085 * g, .135 * g), (.062 * g, .095 * g), (.052 * g, .072 * g), (.045, .055)], 14, 10, lambda p, n: np.round((DARK * .8 + FUR * .2 if stag else DARK * .55 + FUR * .45) * 18) / 18)
    tube(m, [(0, 1.475, -.64), (0, 1.480, -.72), (0, 1.455, -.80), (0, 1.415, -.90), (0, 1.390, -.985), (0, 1.385, -1.01)], [(.035, .045), (.062, .072), (.058, .066), (.036, .044), (.030, .034), (.016, .018)], 14, 11, lambda p, n: NOSE if p[2] < -.985 else np.round((DARK * .6 + FUR * .4 if n[1] > -.35 else PALE) * 18) / 18)
    for s in (1, -1):
        tube(m, [(s * .045, 1.52, -.665), (s * .095, 1.58, -.650), (s * .145, 1.625, -.640), (s * .175, 1.645, -.635)], [(.014, .010), (.034, .012), (.028, .010), (.004, .004)], 8, 6, lambda p, n: PALE * .8 if n[2] < -.2 else FUR * .8); m.lathe([(0, -.012), (.0125, 0), (0, .012)], 8, 'chrome', '#0c0a09', at=(s * .0535, 1.486, -.775), rot=(0, 0, np.pi / 2))
        tube(m, [(s * .085, .92, -.36), (s * .105, .76, -.35), (s * .098, .60, -.335), (s * .092, .47, -.33), (s * .090, .43, -.332), (s * .088, .25, -.325), (s * .088, .10, -.32), (s * .088, .055, -.335)], [(.055, .10), (.058, .085), (.036, .046), (.025, .029), (.026, .030), (.0165, .018), (.018, .021), (.020, .024)], 10, 16, lambda p, n: np.round((FUR if p[1] > .5 else DARK * .7 + FUR * .3) * 18) / 18)
        tube(m, [(s * .075, .96, .40), (s * .115, .80, .42), (s * .110, .64, .43), (s * .098, .53, .52), (s * .094, .475, .565), (s * .092, .30, .545), (s * .090, .11, .53), (s * .090, .055, .515)], [(.075, .15), (.075, .135), (.050, .085), (.030, .042), (.026, .036), (.0175, .021), (.019, .022), (.021, .025)], 10, 16, lambda p, n: np.round((FUR if p[1] > .55 else DARK * .7 + FUR * .3) * 18) / 18)
        for z in (-.342, .508): [m.box((s * .089 + d, .026, z), (.019, .052, .052), 'paint', HOOF, .006) for d in (-.0115, .0115)]
    tube(m, [(0, 1.00, .60), (0, .955, .655), (0, .86, .672), (0, .80, .668)], [(.030, .026), (.034, .022), (.024, .016), (.006, .006)], 8, 6, lambda p, n: srgb('#c9b48c') if n[2] < .2 else FUR)
    if stag:
        for s in (1, -1):
            B = srgb('#5c4a35'); main = [(s * .035, 1.53, -.69), (s * .10, 1.68, -.62), (s * .23, 1.86, -.55), (s * .30, 2.06, -.60), (s * .27, 2.22, -.68)]; m.tube(main, .016, 6, 'paint', B); [m.tube([a, b, c], .010, 5, 'paint', srgb('#8d7a5c')) for a, b, c in (((s * .05, 1.57, -.68), (s * .08, 1.62, -.80), (s * .09, 1.73, -.88)), ((s * .13, 1.72, -.60), (s * .19, 1.78, -.72), (s * .20, 1.90, -.79)), ((s * .27, 1.94, -.56), (s * .36, 2.02, -.62), (s * .39, 2.14, -.66)), ((s * .295, 2.05, -.60), (s * .22, 2.14, -.54), (s * .20, 2.24, -.52)))]
    m.bake(rays=24, dist=.8, ground=None, floor=.4)
deer('hind', False); deer('stag', True); write_glb(os.path.join(MODELS, 'co_deer.glb.bin'), L)
