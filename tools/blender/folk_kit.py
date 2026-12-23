"""Things more than one person wears: boots, trousers, hands, faces, goggles, masks, belts. Left and right are made together."""
from folk_cloth import *
class M0_:  # a view of points folded onto the right-hand side
    def __init__(s, q): s.x = np.abs(q.x); s.y = q.y; s.z = q.z; s.p = q.p * [1, 1, 1]; s.shape = q.shape
Q0 = M0_
def M0(p): p = np.array(p, float); p[..., 0] = np.abs(p[..., 0]); return p
def al(q, a, b): return along(M0(q.p), a, b).reshape(q.shape)  # along(), the same for both arms, in the shape of the grid
def armcut(q, el, hd, t, r=.105):  # > 0 up to `t` along the forearm (0 elbow, 1 knuckles); only near the arm
    d = seg(Q0(q), el + (np.asarray(hd) - el) * .15, el + (np.asarray(hd) - el) * 1.6, r); return np.where(np.asarray(d) < 0, (t - al(q, el, hd)) * .25, .1)
def side(P, names, both=True): return lambda v: (lambda W: W)(np.array([[1. if ALL[b] == (names + ('R' if x[0] > 0 else 'L')) else 0 for b in range(NB)] for x in v]))
def trousers(P, mat, off=.012, bottom=.09, tris=900, grow=.06, top=None, name='trousers', flare=0, **k):
    j = P.j; h = j['hips'][2] + .10 if top is None else top; an = j['footR']; kn = j['shinR']
    def fn(q): m = Q0(q); return smin(smin(q.legs - off, q.torso - off * .8, k=.03), seg(m, kn, an + [0, -.005, .02], .062 + off + flare * .3, .054 + off + flare), k=.03)
    return P.garment(name, fn, lambda q: np.minimum(q.z - bottom, h - q.z), mat, tris, dict(grow=grow, bend=.5, stiff=15, frames=24, pin=lambda q: sm(q.z, h - .05, h - .01)), bones=['hips', 'spine', 'thighL', 'thighR', 'shinL', 'shinR'], **k)
def wellies(P, h, mat, big=1.1, tris=620, sole=('rubber', (.05, .045, .04)), laced=False):  # rubber boots or work boots: h is where they end
    j = P.j; a = j['footR']; t = j['toeR'] ; d = np.array([t[0] - a[0], t[1] - a[1], 0]); L = np.linalg.norm(d); d /= L; s = np.array([d[1], -d[0], 0]); b = big; kn = j['shinR']; at = lambda f, o, z: a * [1, 1, 0] + d * f + s * o + [0, 0, z]; up = lambda z: a + (kn - a) * ((z - a[2]) / (kn[2] - a[2]))
    r0 = .050 * b
    # one skin for the three volumes: a distance field through sampled capsules keeps it simple and smooth
    c = [(at(L * 1.0 * b, .008, .046), .044 * b), (at(L * .74, .006, .050), .051 * b), (at(L * .42, .002, .066), .056 * b), (at(L * .12, 0, .088), .055 * b), (at(-L * .30, 0, .052), .046 * b), (at(-L * .1, 0, .10), .050 * b)]
    def fn(q):
        m = Q0(q); r = seg(m, c[0][0], c[1][0], c[0][1], c[1][1]); r = smin(r, seg(m, c[1][0], c[2][0], c[1][1], c[2][1]), seg(m, c[2][0], c[3][0], c[2][1], c[3][1]), seg(m, c[3][0], c[4][0], c[3][1], c[4][1]), seg(m, c[5][0], up(h * .55), r0, r0 * 1.12), seg(m, up(h * .55), up(h + .05), r0 * 1.12, r0 * 1.3), k=.022); return np.maximum(r, .012 - m.z)
    vv, ff = P.shell(fn, lambda q: h - q.z, relax=8); vv[:, 2] = np.maximum(vv[:, 2], .012); W = P.wt(vv, ['shinL', 'shinR', 'footL', 'footR'], smooth=4, f=ff); z = vv[:, 2]; k = sm(z, .10, .16)[:, None]; F = np.zeros_like(W); S = np.zeros_like(W); r = vv[:, 0] > 0; F[r, I['footR']] = S[r, I['shinR']] = 1; F[~r, I['footL']] = S[~r, I['shinL']] = 1; W = F * (1 - k) + S * k
    if laced: n = normals(vv, ff); vv = vv + n * (.0025 * np.sin(z * 210) * sm(z, .10, .12))[:, None]
    P.part('boots', vv, ff, W, mat, tris, thick=.006, tex=.8); P.collider(obj(vv, ff, 'bc'))
    # sole: outline of the foot from below
    out = []; 
    for f_, w in ((-.53, .018), (-.46, .034), (-.2, .044), (.25, .042), (.62, .053), (.90, .055), (1.10, .046), (1.25 * b / 1.1, .020)): out.append((f_ * L, w * b))
    ring = [(x, -w) for x, w in out] + [(x, w) for x, w in out[::-1]]; n = len(ring); vs = np.array([at(x, o + .008 * (x > 0) * x / L, z) for z in (.0, .020) for x, o in ring]); fs = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]; l = mirror((vs, fs)); vs, fs = join((vs, fs), l); P.hard('soles', vs, fs, side(P, 'foot'), sole, 160, bevel=.004, tex=.5)
def shoes(P, mat, sole=('rubber', (.55, .55, .52)), tris=520, h=.115, big=1.0): return wellies(P, h, mat, big=big, tris=tris, sole=sole)
def cut_body(P, keep, W=None):  # part of the bare body, as triangles of the original quads
    v = P.v; F = [f for f, t in zip(P.b['f'], P.b['tag']) if t == 0]; k = keep(P.q(v[:13380])) > 0; F = np.array([f for f in F if all(k[i] for i in f)]); u = np.unique(F); re = -np.ones(len(v), int); re[u] = np.arange(len(u)); return v[u].copy(), re[F], P.W[u], u
def face(P, tris, skin, keep=None, tex=2.3, old=0, ears=True, lips=(.36, .16, .13), beard=None, brow=(.05, .035, .025), iris=(.10, .055, .03), eyes=True, stubble=0, flush=.5, hair=None, closed=False):
    j = P.j; nk = j['neck'][2] - .03; kp = lambda q: np.minimum(np.where(P.W[:13380][:, [I['head'], I['neck'], I['chest']]].sum(1) > .3, .1, -.1) if len(q.p) == 13380 else .1, np.minimum(q.z - nk, keep(q) if keep else 1)); v, f, W, u = cut_body(P, kp)
    P.part('face', v, f, W, ('skin', skin, dict(j={k: list(map(float, j[k])) for k in ('eyeL', 'eyeR', 'mouth', 'jaw', 'crown', 'head')}, old=old, lips=lips, brow=brow, stubble=stubble, flush=flush, hair=hair, closed=closed)), tris, sub=1, tex=tex)
    if eyes:
        g = P.b['grp']; E = [P.v[g[f'helper-{s}-eye'][0][0]:g[f'helper-{s}-eye'][0][1] + 1] for s in 'lr']; cs = [(q.min(0) + q.max(0)) / 2 for q in E]; r = float(np.linalg.norm(E[0] - cs[0], axis=1).max()) * .985; j['eyeL'], j['eyeR'] = cs
        if closed: return
        e = [lathe([(max(1e-6, r * math.cos(a)), r * math.sin(a)) for a in np.linspace(-1.5708, 1.5708, 9)], c, (0, 1, 0), 14) for c in cs]; v, f = join(*e); P.hard('eyes', v, f, 'head', ('eye', iris, dict(j={k: list(map(float, j[k])) for k in ('eyeL', 'eyeR')}, r=float(r))), 150, tex=2.2)
def hands(P, tris, glove=None, tip=None, skin=None, up=None, tex=1.3, grow=.004, cuff=None):
    """bare (skin) or in gloves (glove, and tip: fingertips cut off so skin shows)"""
    j = P.j; m = P.b['w'][:13380, 8] + P.b['w'][:13380, 12]; lim = -.35 if up is None else up
    def kp(q): p = M0(q.p); return along(p, j['handR'], j['knkR']) - lim
    kk = lambda q: np.where((P.b['w'][:13380][:, [7, 8, 11, 12]].sum(1) > .5), kp(q), -1); v, f, W, u = cut_body(P, kk); n = normals(v, f)
    if glove: v = v + n * grow
    t = [list(map(float, j['tips' + s][i])) for s in 'LR' for i in range(5)]; P.part('hands', v, f, W, ('hand', glove[1] if glove else skin, dict(tips=t, tip=tip, glove=bool(glove), kind=glove[0] if glove else 'skin')), tris, sub=1, tex=tex)
def cuffs(P, g, a, b, el, hd, mat, tris=300): return P.patch(g, 'cuffs', lambda q: np.where(seg(Q0(q), el + (hd - el) * .3, el + (hd - el) * 1.5, .1) < 0, np.minimum(al(q, el, hd) - a, b - al(q, el, hd)) * .2, -.1), mat, tris, off=.006, thick=.004)
def near(g, x, z, front=True): v = g['v']; m = (v[:, 1] > 0) == front; i = np.nonzero(m)[0]; k = i[np.argmin((v[i, 0] - x) ** 2 + (v[i, 2] - z) ** 2)]; n = normals(v, g['f'])[k]; return v[k], n, g['W'][k]
def snap(P, g, xz, mat, r=.0075, th=.005, tris=16, off=.004): p, n, w = near(g, *xz); v, f = lathe([(r, 0), (r, th * .6), (r * .7, th)], p + n * off, n, 8); P.hard('snap', v, f, lambda q: np.repeat(w[None], len(q), 0), mat, tris, tex=.6)
def headshell(P, off, keep, name, mat, tris, grow=.03, extra=None, tex=1.5, pin=None, bend=.5, frames=22, thick=.004, bones=('head', 'neck', 'chest'), sim=True, **k):
    fn = lambda q: extra(q, q.head - off) if extra else q.head - off; return P.garment(name, fn, keep, mat, tris, dict(grow=grow, bend=bend, stiff=12, frames=frames, pin=pin) if sim else None, bones=list(bones), thick=thick, tex=tex, **k)
def facegaiter(P, mat, up, down, grow=.08, tris=420, off=.009, bulk=.0, **k):  # a knitted tube pulled up over the nose
    j = P.j; nb = j['neck']
    def ex(q, d): return smin(d, seg(q, nb + [0, .005, 0], j['head'] + [0, .015, .0], .066 + bulk, .074 + bulk), k=.03)
    return headshell(P, off, lambda q: np.minimum(up - .022 * sm(np.abs(q.x), .02, .08) - q.z + np.where(q.y < j['eyeR'][1] - .09, -.015, 0), q.z - down), 'gaiter', mat, tris, grow=grow, extra=ex, pin=lambda q: sm(q.z, up - .03, up - .004) * .9, **k)
def goggles(P, r, strap, lens=(.04, .05, .05), rim=('metal', (.42, .30, .14)), on='eyes', tilt=0, gap=.004, tris=520):
    j = P.j; e = (j['eyeL'] + j['eyeR']) / 2; dz = .0; dy = .0
    if on == 'brow': dz = .062; dy = -.012; tilt = -.42
    parts, len_ = [], []; 
    for s in (-1, 1):
        d = np.array([s * .20, math.cos(tilt), -math.sin(tilt)]); d /= np.linalg.norm(d); c = e + [s * (r + gap) * .93, .020 + dy, dz]; parts.append(lathe([(r * 1.02, -.030), (r * 1.10, -.012), (r * 1.12, .010), (r * 1.18, .012), (r * 1.18, .021), (r * .98, .024), (r * .92, .017)], c, d, 22)); len_.append(lathe([(r * .95, .016), (r * .80, .0205), (r * .45, .0245), (0, .026)], c, d, 22))
    parts.append(cyl(e + [-.012, .040 + dy, dz], e + [.012, .040 + dy, dz], .006, n=8)); v, f = join(*parts); P.hard('goggles', v, f, 'head', rim, tris, tex=1.6); v, f = join(*len_); P.hard('lenses', v, f, 'head', ('glass', lens), 160, tex=1.6)
    st = P.shell(lambda q: q.head - .011, lambda q: np.minimum(.013 - np.abs(q.z - e[2] - dz - (e[1] - q.y) * (.10 if on == 'eyes' else -.15)), np.where(np.abs(q.x) < r * 1.7, np.where(q.y > e[1] - .04, -.02, .1), .1))); W = np.zeros((len(st[0]), NB)); W[:, I['head']] = 1; P.part('strap', *st, W, strap, 160, thick=.003, tex=.8)
def band(P, g, z, half, name, mat, tris, off=.007, tilt=.0, n=44, limit=.34, thick=.005, **k):  # a belt or sash: one smooth ring round everything the garment does at that height
    v = g['v']; W = g['W']; arm = W[:, [I[b] for b in ('uarmL', 'farmL', 'handL', 'uarmR', 'farmR', 'handR')]].sum(1); c = P.j['hips'][1]; A = np.linspace(0, 2 * math.pi, n, endpoint=False); R = np.zeros((3, n)); zs = (-half, 0, half)
    for i, dz in enumerate(zs):
        m = (np.abs(v[:, 2] - z - dz - v[:, 0] * tilt) < .014) & (arm < limit); q = v[m]; a = np.arctan2(q[:, 0], q[:, 1] - c); r = np.hypot(q[:, 0], q[:, 1] - c)
        for j_, t in enumerate(A): d = np.abs((a - t + math.pi) % (2 * math.pi) - math.pi) < .16; R[i, j_] = r[d].max() if d.any() else np.nan
        x = np.arange(n); ok = np.isfinite(R[i]); R[i] = np.interp(x, x[ok], R[i][ok], period=n); Rm = R[i].copy()
        for _ in range(6): Rm = np.maximum(Rm, .5 * Rm + .25 * (np.roll(Rm, 1) + np.roll(Rm, -1))) * .5 + .5 * (.5 * Rm + .25 * (np.roll(Rm, 1) + np.roll(Rm, -1)))
        R[i] = Rm + off
    R[:] = R.mean(0) * .6 + R * .4; vv = np.array([[math.sin(t) * R[i, k_], c + math.cos(t) * R[i, k_], z + dz + math.sin(t) * R[i, k_] * tilt] for i, dz in enumerate(zs) for k_, t in enumerate(A)]); f = np.array([(i * n + (k_ + 1) % n, i * n + k_, (i + 1) * n + k_, (i + 1) * n + (k_ + 1) % n) for i in range(2) for k_ in range(n)]); d, ix = cKDTree(v).query(vv, k=6); w = W[ix].mean(1); w[:, [I[b] for b in ('uarmL', 'farmL', 'handL', 'uarmR', 'farmR', 'handR')]] = 0; w /= w.sum(1, keepdims=True)
    P.part(name, vv, f, w, mat, tris, thick=thick + off, **k); return dict(v=vv, f=f, W=w)
def toolbelt(P, g, z, mat=('leather', (.17, .085, .04))):
    b = band(P, g, z, .021, 'belt', mat, 300, tilt=.06); w = lambda W: (lambda q: np.repeat(W[None], len(q), 0))
    def hang(x, front, dz, fn, name, mt, tris, **k): p, n, W = near(b, x, z + x * .06, front); n = n * [1, 1, 0]; n /= np.linalg.norm(n); t = np.array([n[1], -n[0], 0]); M = np.stack([t, n, np.array([0, 0, 1.])], 1); v, f = fn(); W = np.zeros(NB); W[I['skR' if x > .08 else 'skL' if x < -.08 else ('skFR' if x > 0 else 'skFL')]] = .5; W[0] = .5; P.hard(name, np.asarray(v) @ M.T + p + n * .012 + [0, 0, dz], f, w(W), mt, tris, **k)
    pouch = lambda a, h, d: (lambda: join(box((0, d, -h), (a, d, h)), box((0, d + .004, -h * .35), (a * 1.05, d, h * .38)))); hang(-.13, True, .0, pouch(.040, .050, .021), 'pouchA', mat, 90, bevel=.006); hang(.17, True, .0, pouch(.034, .060, .018), 'pouchB', ('canvas', (.16, .17, .10)), 90, bevel=.006); hang(-.10, False, 0, pouch(.055, .045, .024), 'pouchC', ('canvas', (.16, .17, .10)), 90, bevel=.006)
    hang(.205, True, .02, lambda: join(cyl((0, .036, -.02), (0, .036, .07), .011, .013), cyl((.0, .036, -.16), (0, .036, -.02), .0035)), 'driver', ('plastic', (.55, .06, .03)), 60); hang(-.205, True, .0, lambda: join(tube([(0, .02, .05), (0, .022, -.06), (0, .02, -.17)], .0075, 6, 5), lathe([(.012, 0), (.021, .0), (.021, .010), (.012, .010)], (0, .015, -.18), (0, 1, 0), 10)), 'spanner', ('metal', (.35, .36, .37)), 80)
    p, n, W = near(b, 0, z); hang(0, True, -.0, lambda: box((0, .002, 0), (.026, .004, .021)), 'buckle', ('metal', (.50, .40, .20)), 40, bevel=.002)
def clayview(P, path, views=(0, 40, 90, 180), res=(420, 860), h=None, z=None, samples=10, use='lo'):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = samples; s.cycles.max_bounces = 2; s.render.resolution_x, s.render.resolution_y = res; w = D.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.42, .46, .5, 1); ms = {}
    for p in P.parts:
        c = p['mat'][1]; k = str(p['mat'][:2]); 
        if k not in ms: m = ms[k] = D.materials.new('c'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = .5 if p['mat'][0] in ('coat', 'rubber', 'glass', 'leather') else .85
        p[use].data.materials.clear(); p[use].data.materials.append(ms[k]); p['hi'].hide_render = use != 'hi'; p['lo'].hide_render = use != 'lo'
    for o in P.col: o.hide_render = True
    cam = D.cameras.new('c'); cam.type = 'ORTHO'; H = h or P.v[:, 2].max() + .16; cam.ortho_scale = H; co = D.objects.new('c', cam); s.collection.objects.link(co); s.camera = co; l = D.lights.new('l', 'SUN'); l.energy = 2.6; l.angle = .2; lo = D.objects.new('l', l); s.collection.objects.link(lo); from PIL import Image; ims = []
    for a in views: t = math.radians(a); d = Vector((math.sin(t), math.cos(t), .06)); co.location = Vector((0, 0, (z or H / 2 - .04))) + d * 5; co.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); lo.rotation_euler = (Vector((-math.sin(t - .9), -math.cos(t - .9), -.9))).to_track_quat('-Z', 'Y').to_euler(); s.render.filepath = path; bpy.ops.render.render(write_still=True); ims.append(Image.open(path).convert('RGB').copy())
    W = Image.new('RGB', (sum(i.width for i in ims), res[1])); x = 0
    for i in ims: W.paste(i, (x, 0)); x += i.width
    W.save(path); log('tris', sum(len(p['lo'].data.polygons) for p in P.parts), path)
def save(P, path):
    import json
    for o in P.col: D.objects.remove(o)
    P.col = []; J = {b: [float(x) for x in P.j[b]] for b in ALL if b in P.j}; J.update({k: [float(x) for x in P.j[k]] for k in ('knkL', 'knkR', 'palmL', 'palmR', 'eyeL', 'eyeR', 'crown', 'toeL', 'toeR')}); json.dump(dict(j=J, parts=[dict(name=p['name'], hi=p['hi'].name, lo=p['lo'].name, mat=p['mat'], tex=p['tex']) for p in P.parts]), open(path + '.json', 'w'))
    bpy.ops.wm.save_as_mainfile(filepath=path + '.blend')
Person.save = save

def coat(P, name, mat, tris, off=.03, arm=.024, sleeve=(.046, .052), wrist=1.0, hem=.3, flare=(), waist=None, hood=None, neck=None, collar=.0, grow=.04, bend=3, stiff=25, frames=36, legs=0, cinch=None, open_=0, thick=.006, skirt=True, tex=1., k=.03, extra=None, face=None, **kw):
    """hem: height of the edge above the floor. flare: rows (height above the hips, half width, half depth). hood: dict(back, side, up, peak=(forward, up)). neck: height where a collar ends when there is no hood. open_: half angle of a front that hangs open, metres"""
    j = P.j; Z = j['hips'][2]; el, hd = j['farmR'], j['knkR']; nk = j['neck']; eye = (j['eyeL'] + j['eyeR']) / 2; c = j['hips'][1]; hc = (j['head'] + [0, .012, .075]) if hood else None
    def fn(q):
        m = Q0(q); r = smin(q.torso - off, q.arms - arm, seg(m, el, hd + (hd - el) * .3, *sleeve), k=k)
        if wrist > .95: r = smin(r, q.hands - .016, k=.03)
        if flare: t = [(Z + a, 0, c + (e[2] if len(e) > 2 else 0), e[0], e[1]) for a, *e in flare]; r = smin(r, np.maximum(loft_sdf(q, t), q.z - Z - flare[-1][0]), k=k)
        if legs: r = smin(r, q.legs - legs, k=.03)
        if hood: b, s_, u = hood['r']; r = smin(r, smin(ball(q, hc + hood.get('at', [0, -.02, .008]), (s_, b, u)), *([ball(q, hc + [0, hood['peak'][0], hood['peak'][1]], hood.get('pr', (.105, .07, .05)))] if 'peak' in hood else []), seg(q, nk + [0, -.01, -.02], j['head'] + [0, 0, .02], hood.get('neck', .105), hood.get('neck', .105) - .005), k=.05), k=.04)
        elif collar: r = smin(r, seg(q, nk + [0, -.004, -.04], nk + [0, .012, .06], collar), k=.025)
        return extra(q, r) if extra else r
    def keep(q):
        r = np.minimum(armcut(q, el, hd, wrist), q.z - hem)
        if hood: f = face or (.088, .112, -.012); fc = np.hypot(q.x / f[0], (q.z - eye[2] - f[2]) / f[1]) - 1; r = np.minimum(r, np.where(q.y > eye[1] - .055, fc * .09, .1))
        else: r = np.minimum(r, np.where(np.abs(q.x) < .13, (neck if neck is not None else nk[2] + .01) - q.z - (q.y - nk[1]) * .35, .1))
        if open_: r = np.minimum(r, np.where(q.y > c, np.abs(q.x) - open_, .1))
        return r
    top = lambda q: sm(q.z, nk[2] - .0, nk[2] + .05) * (np.abs(q.x) < .2) if hood else sm(q.z - (.35 * (nk[1] - q.y)), nk[2] - .05, nk[2] - .015) * (np.abs(q.x) < .11)
    pin = (lambda q: np.maximum(top(q), np.where(np.abs(q.x) < .24, 1 - sm(np.abs(q.z - Z - cinch), .012, .03), 0))) if cinch is not None else top
    return P.garment(name, fn, keep, mat, tris, dict(grow=grow, bend=bend, stiff=stiff, frames=frames, pin=pin), skirt=(Z + .10, Z - .12) if skirt else None, thick=thick, tex=tex, **kw)
def front(P, g, name, x0, x1, z0, z1, mat, tris, y=0, back=False, **k): return P.patch(g, name, lambda q: np.where((q.y < y) == back, np.minimum(np.minimum(q.x - x0, x1 - q.x), np.minimum(q.z - z0, z1 - q.z)), -.05), mat, tris, **k)
def scarf(P, mat, z=.0, R=.082, r=.030, grow=.12, tris=520, name='scarf', turns=((0, .0, 1.), (.012, .036, .92)), tail=None, bend=.35, squash=1.):  # a thick wool loop, twice round, one end hanging in front
    j = P.j; nk = j['neck'] + [0, .012, .035 + z]
    def fn(q):
        o = []
        for dy, dz, k in turns: y = q.y - nk[1] - dy; t = np.hypot(q.x, y / 1.02) - R * k; o.append(np.hypot(t, (q.z - nk[2] - dz + y * .38) / squash) - r)
        return smin(*o, k=.012)
    v, f = P.shell(fn, None, 5); v = P.drape(v, f, grow=grow, bend=bend, stiff=10, frames=22, gravity=.5, damp=6, pin=lambda q: np.full(len(q.p), .04)); W = np.zeros((len(v), NB)); k = sm(v[:, 2], nk[2] - .02, nk[2] + .07); W[:, I['neck']] = .45 + .1 * k; W[:, I['head']] = k * .45; W[:, I['chest']] = 1 - W.sum(1); P.part(name, v, f, W, mat, tris)
    if tail:
        x, w, L = tail; a = nk + [x, R + .012, -.03]; n = 16; nu = 9; vv = np.array([[a[0] + (u / (nu - 1) - .5) * w * (1 - .25 * math.sin(i / n * 3)) + .008 * math.sin(i * .6), a[1] + .022 * math.sin(i / n * 1.6) + .007 * math.cos(u * 1.9 + i * .3) + .02, a[2] - L * i / (n - 1)] for i in range(n) for u in range(nu)]); ff = np.array([(i * nu + u, i * nu + u + 1, (i + 1) * nu + u + 1, (i + 1) * nu + u) for i in range(n - 1) for u in range(nu - 1)]); t = np.repeat(np.linspace(0, 1, n), nu); W = np.zeros((len(vv), NB)); W[:, I['tail2']] = sm(t, .3, .75); W[:, I['tail']] = (1 - W[:, I['tail2']]) * sm(t, .0, .2); W[:, I['chest']] = 1 - W.sum(1); g = P.garment0(name + 'T', vv, ff, W, mat, 170, thick=.010)
def garment0(P, name, v, f, W, mat, tris, **k): P.part(name, v, f, W, mat, tris, **k); return dict(v=v, f=f, W=W)
Person.garment0 = garment0
def buttons(P, g, pts, mat=('metal', (.72, .52, .20)), r=.011, **k): [snap(P, g, p, mat, r=r, th=.007, tris=20, **k) for p in pts]
def strap(P, pts, w, mat, tris=140, bones=None, name='strap', t=.004, n=26):  # a flat strap through points, facing away from the body axis
    p = cat(pts, n); d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); c = np.array([0, P.j['chest'][1], 0]); o = p - c; o[:, 2] = 0; o -= d * (o * d).sum(1, keepdims=True); o /= np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-6); s = np.cross(o, d); v = []; 
    for i in range(n): v += [p[i] - s[i] * w, p[i] + s[i] * w, p[i] + s[i] * w + o[i] * t, p[i] - s[i] * w + o[i] * t]
    f = [(i * 4 + a, i * 4 + (a + 1) % 4, i * 4 + 4 + (a + 1) % 4, i * 4 + 4 + a) for i in range(n - 1) for a in range(4)] + [(0, 3, 2, 1), ((n - 1) * 4, (n - 1) * 4 + 1, (n - 1) * 4 + 2, (n - 1) * 4 + 3)]; P.hard(name, v, f, (lambda q: P.wt(q, bones)) if bones else 'chest', mat, tris, tex=.8)
def loop(P, g, a, b, mat, w=.02, tris=200, name='sling', off=.010, bones=('chest', 'spine', 'hips'), low=None):
    """a strap over one shoulder: the plane through the neck side `a` = (x, z) and the hip `b`, laid on a garment"""
    a, b = np.array(a, float), np.array(b, float); d = b - a; n = np.array([-d[1], d[0]]) / np.linalg.norm(d); arm = g['W'][:, [I[q] for q in ('uarmL', 'farmL', 'handL', 'uarmR', 'farmR', 'handR')]].sum(1); fn = lambda q: np.minimum(w - np.abs((q.x - a[0]) * n[0] + (q.z - a[1]) * n[1]), np.minimum(q.z - (low if low is not None else b[1]), .16 + a[0] * np.sign(a[0]) - np.abs(q.x) * 1.0)); return P.patch(g, name, fn, mat, tris, off=off, thick=.004, tex=.8)
def glasses(P, col=(.08, .06, .05)):
    j = P.j; e = (j['eyeL'] + j['eyeR']) / 2; l = []
    for s in (-1, 1): a = np.linspace(0, 2 * math.pi, 15); l.append(tube([(e[0] + s * .033 + math.cos(t) * .024, e[1] + .030 - abs(math.cos(t) * s * .5 + .5) * .004, e[2] - .003 + math.sin(t) * .019) for t in a], .0017, 5, 15)); l.append(tube([(e[0] + s * .057, e[1] + .024, e[2] + .004), (e[0] + s * .072, e[1] - .03, e[2] + .006), (e[0] + s * .074, e[1] - .085, e[2] + .003)], .0018, 5, 5))
    l.append(tube([(e[0] - .010, e[1] + .031, e[2] + .003), (e[0], e[1] + .034, e[2] + .006), (e[0] + .010, e[1] + .031, e[2] + .003)], .0017, 5, 4)); v, f = join(*l); P.hard('glasses', v, f, 'head', ('metal', col), 330, tex=.7)
def dustmask(P, mat=('paper', (.80, .81, .78)), off=.008, valve=True, straps=True, bulge=.016):
    j = P.j; e = (j['eyeL'] + j['eyeR']) / 2; m = j['mouth']; c = np.array([0, m[1] + .012, m[2] + .012])
    v, f = P.shell(lambda q: smin(q.head - off, ball(q, c + [0, -.012, 0], (.046, .046 + bulge, .050)), k=.02), lambda q: np.where(q.y > e[1] - .075, np.minimum(e[2] - .017 + .010 * sm(np.abs(q.x), .0, .012) * 0 - q.z, .057 - np.hypot(q.x * .92, (q.z - c[2]) * .95) - .012 * sm(q.z - c[2], .02, .05) * (1 - sm(np.abs(q.x), 0, .02))), -.1), relax=10); W = np.zeros((len(v), NB)); W[:, I['head']] = 1; P.part('mask', v, f, W, mat, 240, thick=.004, tex=1.8); 
    if valve: q = P.q(v); i = np.argmax(v[:, 1] - np.abs(v[:, 2] - c[2]) * .3 - np.abs(v[:, 0]) * .5); a, b = lathe([(.0125, 0), (.0125, .005), (.009, .008), (0, .008)], v[i] - [0, .001, .004], (0, 1, -.1), 12); P.hard('valve', a, b, 'head', ('plastic', (.55, .57, .57)), 60)
    if straps:
        for dz, k in ((.022, .22), (-.018, -.05)): st = P.shell(lambda q: q.head - .007, lambda q: np.where((np.abs(q.x) > .045) | (q.y < 0), .0035 - np.abs(q.z - c[2] - dz - (c[1] - .05 - q.y) * k), -.01)); W = np.zeros((len(st[0]), NB)); W[:, I['head']] = 1; P.part('mstrap', *st, W, ('cloth', (.7, .7, .66)), 90, tex=.5)
def capflat(P, mat, tris=420):  # a flat cap: a soft disc that leans forward onto a short peak
    j = P.j; h = j['crown']; c = np.array([0, j['head'][1] + .022, h[2] - .034])
    def fn(q): t = q.z - (q.y - c[1]) * -.22; z = t - c[2]; r = np.hypot(q.x / 1.0, (q.y - c[1]) / 1.24); return smax(np.hypot(np.maximum(r - .074, 0), z / 1.0) - .040, -(z + .022), k=.012)
    e = (j['eyeL'] + j['eyeR']) / 2; v, f = P.shell(lambda q: smin(fn(q), np.maximum(q.skull - .008, np.abs(q.z - c[2] + .012 + (q.y - c[1]) * .22) - .022), k=.022), lambda q: q.z + (q.y - c[1]) * .22 - c[2] + .032, relax=6); W = np.zeros((len(v), NB)); W[:, I['head']] = 1; P.part('cap', v, f, W, mat, tris, thick=.005, tex=1.4); peak(P, c + [0, .098, -.052], .072, .046, -.30, mat, .0045)
def peak(P, c, w, L, tilt, mat, t=.004, tris=160, name='peak', drop=.016):
    n, m = 15, 5; v = []
    for s in (0, 1):
        for i in range(m):
            for k in range(n): u = k / (n - 1) * 2 - 1; r = i / (m - 1); e = math.sqrt(max(0, 1 - u * u * .92)); v.append(c + np.array([u * w * (1 - .06 * r), -.052 * u * u * 1.0 + (L * e) * r, tilt * L * e * r - drop * u * u - s * t]))
    f = [(i * n + k, i * n + k + 1, (i + 1) * n + k + 1, (i + 1) * n + k) for i in range(m - 1) for k in range(n - 1)]; N = n * m; f += [tuple(N + q for q in g[::-1]) for g in f]; rim = [k for k in range(n)] + [i * n + n - 1 for i in range(1, m)] + [(m - 1) * n + k for k in range(n - 2, -1, -1)] + [i * n for i in range(m - 2, 0, -1)]; f += [(rim[i], rim[(i + 1) % len(rim)], N + rim[(i + 1) % len(rim)], N + rim[i]) for i in range(len(rim))]; P.hard(name, v, f, 'head', mat, tris, tex=1.2)
def beard(P, mat, L=.03, full=True, tris=300, name='beard'):  # hair on the jaw as one soft volume
    j = P.j; m = j['mouth']; e = (j['eyeL'] + j['eyeR']) / 2; jw = j['jaw']
    def fn(q): return q.head - .006 - L * .5 * sm(m[2] + .012 - q.z, 0, .05) * sm(q.y, e[1] - .08, e[1] - .02) - .0022 * np.sin(q.x * 260 + np.sin(q.z * 90) * 2)
    def kp(q): ch = np.hypot(q.x / .058, (q.z - m[2] - .055) / .062) - 1; lip = np.hypot(q.x / .024, (q.z - m[2]) / .008) - 1; return np.minimum(np.minimum(ch * .05, lip * .02), np.minimum(q.y - e[1] + .085, np.minimum(q.z - m[2] + .085, m[2] + .040 - q.z)))
    if not full: kp = lambda q: np.minimum(np.minimum(.034 - np.abs(q.x), np.minimum(m[2] + .0125 - q.z - np.abs(q.x) * .18, q.z - m[2] - .000 + np.abs(q.x) * .25)), q.y - e[1] + .02)
    v, f = P.shell(fn, kp, relax=4); W = np.zeros((len(v), NB)); W[:, I['head']] = 1; P.part(name, v, f, W, ('hair',) + tuple(mat), tris, thick=.004, tex=1.6)
def hairdo(P, col, off=.016, keep=None, extra=None, tris=460, wave=.004): j = P.j; e = (j['eyeL'] + j['eyeR']) / 2; kp = keep or (lambda q: np.where(q.y > e[1] - .055, q.z - e[2] - .052 + np.abs(q.x) * .3, q.z - e[2] + .06)); fn = lambda q: (extra(q, q.head - off) if extra else q.head - off) + wave * np.sin(np.arctan2(q.x, q.y - j['head'][1]) * 22 + q.z * 40); v, f = P.shell(fn, kp, relax=4); W = P.wt(v, ['head', 'neck'], smooth=2, f=f); P.part('hair', v, f, W, ('hair', col), tris, thick=.006, tex=1.3)
def bag(P, at, h, mat, bone=('hips', 'skR'), tris=200, name='bag', rot=0, flap=True):
    c, s = math.cos(rot), math.sin(rot); M = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]); l = [box((0, 0, 0), h)]; 
    if flap: l.append(box((0, 0, h[2] * .35), (h[0] * 1.03, h[1] * 1.14, h[2] * .68)))
    v, f = join(*l); W = np.zeros(NB); [W.__setitem__(I[b], 1 / len(bone)) for b in bone]; P.hard(name, v @ M.T + np.asarray(at), f, lambda q: np.repeat(W[None], len(q), 0), mat, tris, bevel=.012)
SHIFT = np.array([1.6, 0, 1.0])
def prop(P, l, mats, tris, name='prop'):  # things in the hand are built round their grip, pointing +Y, and stand to one side while they are painted
    P.j['prop'] = SHIFT.copy()
    for i, ((v, f), m, t, bev) in enumerate(zip(l, mats, tris, [.003] * 99)): P.hard(f'{name}{i}', np.asarray(v) + SHIFT, f, 'prop', m, t, bevel=bev if m[0] in ('metal', 'plastic', 'wood') and len(v) < 400 else 0, tex=1.)
def rifle(P, mat=('metal', (.055, .06, .062))):
    B = lambda c, h: box(c, h); poly = ('plastic', (.07, .075, .06)); wrap = ('cloth', (.20, .19, .13))
    body_ = join(B((0, .06, .055), (.019, .155, .030)), B((0, .13, .088), (.013, .13, .006)), B((0, -.245, .03), (.017, .012, .062)), B((0, -.16, .048), (.013, .09, .016)))
    fore = join(loft([(0, .20, .055, .025, .026, 3.4), (0, .32, .056, .024, .025, 3.4), (0, .43, .057, .020, .020, 3.4)], 12, 5, (0, 0, 1)), B((0, 0, -.045), (.014, .019, .050)))
    brl = join(cyl((0, .42, .058), (0, .62, .058), .0085, n=10), cyl((0, .615, .058), (0, .675, .058), .014, n=10), B((0, .59, .078), (.003, .008, .018)))
    mag = box((0, .098, -.035), (.012, .033, .075), rot=[[1, 0, 0], [0, .97, .22], [0, -.22, .97]]); sc = join(lathe([(.021, 0), (.021, .03), (.016, .045), (.016, .11), (.024, .13), (.024, .165), (.018, .165)], (0, -.02, .128), (0, 1, 0), 12), B((0, .05, .105), (.010, .03, .014)))
    prop(P, [body_, fore, brl, mag, sc, tube([(0, .20 + i * .012, .030 + (i % 2) * .002) for i in range(9)], .0275, 8, 9)], [mat, poly, mat, poly, mat, wrap], [160, 120, 90, 24, 110, 60])
