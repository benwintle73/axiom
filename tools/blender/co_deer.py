# An elk, cow and bull, standing square, looking to -z. Rigid: src/level/country/herds.js bends legs, neck and back in the vertex shader, by where a vertex lies.
# run: [LO=1] /opt/bl/v/bin/python tools/blender/co_deer.py
from city_lib import *
L = []; q = 1 if not LO else .5
FUR, BACK, PALE, DARK, HOOF, NOSE = [srgb(c) for c in ('#8a7152', '#76603f', '#a58f6e', '#3d2d20', '#1d1815', '#141110')]
def curve(P, S, k=48):
    P, S = np.array(P, float), np.array(S, float); t = np.linspace(0, len(P) - 1, k)
    def cr(A, x): i = np.clip(np.floor(x).astype(int), 0, len(A) - 2); f = (x - i)[:, None]; g = lambda j: A[np.clip(j, 0, len(A) - 1)]; a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)
    return cr(P, t), np.maximum(cr(S, t), .003)
H = .0085 if not LO else .011; LOW, HIGH = np.array([0, -.02, -1.10]), np.array([.36, 1.74, .80]); GX = [np.arange(LOW[i] - (3 * H if i == 0 else 0), HIGH[i], H) for i in range(3)]
class Skin:  # one body out of many limbs: a field of distances, melted together where they meet, then a net drawn over the zero of it. x >= 0 only; the other half is its mirror
    def __init__(s): s.D = np.full([len(g) for g in GX], 1.)
    def put(s, P, S, melt=.03, pad=.10):
        C, R = curve(P, S); lo, hi = (C - R.max() - pad).min(0), (C + R.max() + pad).max(0); I = [slice(np.searchsorted(g, a), np.searchsorted(g, b)) for g, a, b in zip(GX, lo, hi)]; G = np.stack(np.meshgrid(*[g[i] for g, i in zip(GX, I)], indexing='ij'), -1); Q = G.reshape(-1, 3); d = np.gradient(C, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); x = np.array([1., 0, 0]) - d * d[:, :1]; x /= np.linalg.norm(x, axis=1, keepdims=True); y = np.cross(d, x); best = np.full(len(Q), 9.)
        for c, r, u, v, w in zip(C, R, x, y, d): q = Q - c; e = np.sqrt((q @ u / r[0]) ** 2 + (q @ v / r[1]) ** 2 + (q @ w / min(r)) ** 2 + 1e-9); g = np.sqrt((q @ u / r[0] ** 2) ** 2 + (q @ v / r[1] ** 2) ** 2 + (q @ w / min(r) ** 2) ** 2 + 1e-9); best = np.minimum(best, e * (e - 1) / g)
        n = best.reshape(G.shape[:3]); o = s.D[tuple(I)]; h = np.clip(melt - np.abs(o - n), 0, None) / melt; s.D[tuple(I)] = np.minimum(o, n) - h ** 3 * melt / 6; return s
    def ball(s, c, r, melt=.05): c, r = np.array(c, float), np.array(r, float); q = np.stack(np.meshgrid(*GX, indexing='ij'), -1) - c; e = np.sqrt(((q / r) ** 2).sum(-1) + 1e-9); g = np.sqrt(((q / r ** 2) ** 2).sum(-1) + 1e-9); n = e * (e - 1) / g; h = np.clip(melt - np.abs(s.D - n), 0, None) / melt; s.D = np.minimum(s.D, n) - h ** 3 * melt / 6; return s
    def net(s, tris):
        D = s.D.copy(); k = 3; D[:k] = D[2 * k:k:-1]; W = D < 0; c = np.zeros([n - 1 for n in D.shape], int); sm = np.zeros(c.shape + (3,)); O = np.array(list(np.ndindex(2, 2, 2))); at = lambda A, o: A[tuple(slice(o[i], A.shape[i] - 1 + o[i]) for i in range(3))]
        for i in range(8):
            for ax in range(3):
                if O[i][ax]: continue
                j = O[i].copy(); j[ax] = 1; a, b = at(D, O[i]), at(D, j); x = (a < 0) != (b < 0); f = np.where(x, a / np.where(x, a - b, 1), 0); c += x
                for m in range(3): sm[..., m] += np.where(x, O[i][m] + (f if m == ax else 0), 0)
        on = c > 0; idx = np.full(c.shape, -1); idx[on] = np.arange(on.sum()); base = np.stack(np.nonzero(on), 1); V = (base + sm[on] / c[on][:, None]) * H + np.array([g[0] for g in GX]); F = []
        for ax in range(3):
            u, v = (ax + 1) % 3, (ax + 2) % 3; a = np.moveaxis(W, ax, 0)[:-1]; b = np.moveaxis(W, ax, 0)[1:]; I = np.stack(np.nonzero(a != b), 1); s0 = a[tuple(I.T)]; rest = [k for k in range(3) if k != ax]; P = np.zeros((len(I), 3), int); P[:, ax] = I[:, 0]; P[:, rest[0]] = I[:, 1]; P[:, rest[1]] = I[:, 2]; ok = (P[:, u] > 0) & (P[:, v] > 0) & (P[:, u] < idx.shape[u]) & (P[:, v] < idx.shape[v]); P, s0 = P[ok], s0[ok]; q = []
            for du, dv in ((-1, -1), (0, -1), (0, 0), (-1, 0)): z = P.copy(); z[:, u] += du; z[:, v] += dv; q.append(idx[tuple(z.T)])
            q = np.stack(q, 1); q[~s0] = q[~s0][:, ::-1]; F.append(q)
        F = np.concatenate(F); F = F[(V[F][:, :, 0].min(1) >= -H * 1.01)]; V[np.abs(V[:, 0]) < H * .75, 0] = 0; F = F[(V[F][:, :, 0] > 1e-6).any(1) & (V[F][:, :, 0] >= 0).all(1)]
        import bpy; me = bpy.data.meshes.new('d'); me.from_pydata(V.tolist(), [], F.tolist()); o = bpy.data.objects.new('d', me); bpy.context.scene.collection.objects.link(o); n = len(F) * 2
        for t, a in (('MIRROR', {}), ('SMOOTH', dict(factor=.5, iterations=3 if not LO else 2)), ('DECIMATE', dict(ratio=min(1, tris / (n * 2)), use_symmetry=True, symmetry_axis='X'))):
            z = o.modifiers.new(t, t); [setattr(z, k, v) for k, v in a.items()]
            if t == 'MIRROR': z.use_clip = True; z.merge_threshold = .002
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); V = np.array([v.co[:] for v in e.vertices]); F = [list(p.vertices) for p in e.polygons]; C = V[[f[0] for f in F]]; return V, F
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
fur = lambda c: (lambda p, n: c)
def deer(name, stag):
    m = Mesh(name); L.append(m); g = 1.10 if stag else 1
    K = Skin(); K.put([(0, .94, -.47), (0, .92, -.38), (0, .875, -.22), (0, .865, .05), (0, .90, .28), (0, .935, .47), (0, .945, .58)], [(.075, .12), (.125 * g, .195), (.150 * g, .232), (.165, .215), (.150, .190), (.135, .165), (.070, .095)], .05)
    K.put([(0, .93, -.30), (0, 1.02, -.42), (0, 1.14, -.52), (0, 1.28, -.60), (0, 1.40, -.655), (0, 1.465, -.69)], [(.115 * g, .19), (.100 * g, .165 * g), (.078 * g, .125 * g), (.062 * g, .094 * g), (.054 * g, .076 * g), (.050, .062)], .10)   # neck, deep where it leaves the chest
    K.put([(0, .80, -.42), (0, .92, -.52), (0, 1.06, -.60), (0, 1.20, -.665)], [(.050, .06), (.060 * g, .07 * g), (.050 * g, .055 * g), (.030, .035)], .09)   # the mane under it
    K.put([(0, 1.03, -.36), (0, 1.10, -.22), (0, 1.085, -.08), (0, 1.06, .10)], [(.035, .03), (.045, .038), (.040, .03), (.03, .02)], .09)   # withers
    K.put([(0, 1.480, -.665), (0, 1.488, -.735), (0, 1.462, -.81), (0, 1.425, -.90), (0, 1.398, -.975), (0, 1.392, -1.005)], [(.046, .055), (.062, .068), (.051, .060), (.034, .042), (.031, .035), (.022, .026)], .04)
    K.put([(0, 1.420, -.735), (0, 1.395, -.83), (0, 1.372, -.93), (0, 1.368, -.985)], [(.046, .030), (.030, .024), (.020, .016), (.017, .013)], .035)   # jaw
    K.put([(.040, 1.520, -.735), (.047, 1.505, -.775), (.040, 1.480, -.82)], [(.014, .012), (.014, .012), (.010, .010)], .03)   # brow
    K.ball((.095 * g, .90, -.33), (.062, .17, .12), .07); K.ball((.088, .90, .43), (.072, .17, .16), .07); K.ball((.075, .80, .30), (.05, .09, .09), .08)   # shoulder, haunch, stifle
    K.put([(.090, .90, -.345), (.107, .76, -.35), (.100, .62, -.338), (.093, .50, -.330), (.091, .44, -.332), (.089, .36, -.328), (.088, .22, -.325), (.088, .11, -.32), (.088, .05, -.338)], [(.055, .10), (.055, .080), (.037, .047), (.026, .031), (.027, .032), (.020, .023), (.0175, .020), (.020, .024), (.021, .027)], .045)
    K.put([(.080, .95, .41), (.112, .80, .42), (.110, .67, .435), (.102, .57, .495), (.096, .49, .562), (.094, .42, .556), (.092, .28, .543), (.090, .11, .53), (.090, .05, .513)], [(.075, .15), (.072, .130), (.050, .083), (.032, .046), (.025, .038), (.021, .028), (.0185, .022), (.021, .025), (.022, .028)], .05)
    V, F = K.net(9000 if not LO else 1700); c = V[[f[0] for f in F]]; nose = np.array([V[f].mean(0)[2] < -.988 for f in F]); m.add(V, [f for f, k in zip(F, nose) if not k], 'paint', FUR, ang=180); m.add(V, [f for f, k in zip(F, nose) if k], 'paint', NOSE, ang=180)
    for s in (1, -1):
        tube(m, [(s * .045, 1.52, -.665), (s * .095, 1.58, -.650), (s * .145, 1.625, -.640), (s * .175, 1.645, -.635)], [(.014, .010), (.034, .012), (.028, .010), (.004, .004)], 8, 6, lambda p, n: PALE * .8 if n[2] < -.2 else FUR * .8); m.lathe([(0, -.012), (.0125, 0), (0, .012)], 8, 'chrome', '#0c0a09', at=(s * .0535, 1.486, -.775), rot=(0, 0, np.pi / 2))
        for z in (-.342, .508): [m.box((s * .089 + d, .026, z), (.019, .052, .052), 'paint', HOOF, .006) for d in (-.0115, .0115)]
    tube(m, [(0, 1.00, .60), (0, .955, .655), (0, .86, .672), (0, .80, .668)], [(.030, .026), (.034, .022), (.024, .016), (.006, .006)], 8, 6, lambda p, n: srgb('#c9b48c') if n[2] < .2 else FUR)
    if stag:
        for s in (1, -1):
            B = srgb('#5c4a35'); main = [(s * .035, 1.53, -.69), (s * .10, 1.68, -.62), (s * .23, 1.86, -.55), (s * .30, 2.06, -.60), (s * .27, 2.22, -.68)]; m.tube(main, .016, 6, 'paint', B); [m.tube([a, b, c], .010, 5, 'paint', srgb('#8d7a5c')) for a, b, c in (((s * .05, 1.57, -.68), (s * .08, 1.62, -.80), (s * .09, 1.73, -.88)), ((s * .13, 1.72, -.60), (s * .19, 1.78, -.72), (s * .20, 1.90, -.79)), ((s * .27, 1.94, -.56), (s * .36, 2.02, -.62), (s * .39, 2.14, -.66)), ((s * .295, 2.05, -.60), (s * .22, 2.14, -.54), (s * .20, 2.24, -.52)))]
    m.bake(rays=24, dist=.8, ground=None, floor=.4)
deer('hind', False); deer('stag', True); write_glb(os.path.join(MODELS, 'co_deer.glb.bin'), L)
