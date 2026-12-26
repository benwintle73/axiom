# Helpers for chapter 12's wall, ridge and white rooms (lw_rwall, lw_rridge, lw_rpass, lw_rparts).
# node tools/dev/lw_dump_rock.mjs /tmp/l.json; /opt/bl/v/bin/python tools/blender/lw_rwall.py /tmp/l.json     and again with LO=1 for phones
# Material names get lw_ in front. rwall wants metres / 3 in its uv; a uv.x of 300 more means a broken face. Rock takes its picture from where it stands.
from wn_nkit import *
from ev_nkit import frame4
import wn_nkit as NK; from scipy.spatial import ConvexHull
RC = json.load(open(os.path.join(TEX, 'lw_rcards.json'))); REG[:] = ['one', 'wall', 'ridge', 'dome', 's0', 's1', 's2']; NAMES = {'rwall', 'rrock', 'rsteel', 'rpaint', 'rbags', 'rcards', 'rlamp', 'rdome', 'rwhite', 'rstill', 'rfloor'}
for T_ in (K.TILE, SI.TILE, TILE): T_.update(rwall=3., rrock=1., rsteel=1.8, rpaint=1.8, rbags=.7, rwhite=2., rstill=1., rfloor=3., rdome=1., lamp=1.)
TO = dict(steel='rsteel', metal='rsteel', dark='rpaint', coat='rpaint', paint='rpaint', gloss='rpaint', rubber='rpaint', wood='rpaint', fabric='rbags', cloth='rbags', lamp='rlamp', stone='rwall'); LD = {l['id']: l for l in LAY['lights']}
GAL, DKS, RST, CON, ROK = '#8f979b', '#4b5155', '#6e4a34', '#ffffff', '#ffffff'; BR = 300.
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
lean = lambda y: .95 * np.clip((np.asarray(y, float) - 3) / 37, 0, 1)  # how far the sea side hangs out
def card_(M, c, w, k, rot=(0, 0, 0), h=None, tint='#ffffff', off=0.): r = RC[k]; h = h or w * (r[3] - r[1]) / (r[2] - r[0]); return M.quad(c, w, h, 'rcards', list(r), rot, tint, off, 1.)
def grd(M, G, mat, to, tint='#ffffff', uv=None, ang=60, br=False, ao=None):  # uv(p): metres
    G = np.array(G, float); UV = None
    if uv: UV = np.array([[uv(p) for p in r] for r in G], float) / TILE.get(mat, 1.); UV[..., 0] += BR * br
    return grid(M, G, mat, tint, to, UV, ang, ao)
def bbox(M, lo, hi, tint=CON, b=.03, br=False, mat='rwall'):  # block of cast concrete, its pattern runs on from the wall's
    n = len(M.parts.get(mat, [])); M.b2(lo, hi, mat, tint, b if not LO else 0); q = M.parts[mat]
    for i in range(n, len(q)): P, N, U, C, ce, ao = q[i]; f = np.abs(np.cross(P[1] - P[0], P[2] - P[0])); a = int(np.argmax(f)); u = P[:, [(2, 1), (0, 2), (0, 1)][a]] / 3; q[i] = (P, N, u + (BR * br, 0), C, ce, ao)
def hull(M, P, mat, tint, br=False):  # angular lump from a cloud of points
    H = ConvexHull(P); c = P.mean(0); F = []
    for s, e in zip(H.simplices, H.equations): a, b, d = P[s]; F.append(list(s) if np.cross(b - a, d - a) @ e[:3] > 0 else list(s[::-1]))
    n = len(M.parts.get(mat, [])); M.add(P, F, mat, tint, ang=18)
    if mat == 'rwall':
        q = M.parts[mat]
        for i in range(n, len(q)): t = q[i]; q[i] = (t[0], t[1], np.stack([(t[0][:, 0] + t[0][:, 2]) / 3 + BR * br, t[0][:, 1] / 3 + t[0][:, 2] / 5], 1), *t[3:])
def lump(M, r, c, s, mat='rwall', tint=CON, n=11, rot=None, br=True):
    P = r.uniform(-1, 1, (n, 3)); P /= np.abs(P).max(1)[:, None] ** r.uniform(.6, 1.); hull(M, P * np.array(s) @ Rm(rot if rot is not None else r.uniform(0, 6.28, 3)).T + np.array(c, float), mat, tint, br)
DIP = np.array([.32, .93, -.18]); DIP /= np.linalg.norm(DIP)  # the beds of the island lean one way
def boulder(M, x, y, z, hx, hy, hz, yaw, seed, sub=3):  # fills its box; flat breaks, beds that stand back by turns
    import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); V = np.array([v.co for v in bm.verts]); F = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); r = np.random.default_rng(seed + 40); V = np.sign(V) * np.abs(V) ** .80; V /= np.abs(V).max(0)
    for _ in range(15): n = r.normal(size=3); n[1] = abs(n[1]) * .7; n /= np.linalg.norm(n); d = r.uniform(.60, .92) * (abs(n).sum() ** .5); h = V @ n; V = V - n * np.clip(h - d, 0, None)[:, None]
    if sub > 2: b = (V * (hx, hy, hz)) @ DIP * 4.2 + seed; f = b - np.floor(b); V *= (1 - (.035 + .06 * h2(np.floor(b), seed)) * (sm(0, .12, f) * sm(1, .82, f) < .5))[:, None] - (.05 * (fb(V[:, 0] * 3 + seed, V[:, 1] * 3 + V[:, 2] * 2) - .5))[:, None]
    V /= np.abs(V).max(0); M.add(V * (hx, hy, hz), F, 'rrock', ROK, (x, y, z), (0, yaw, 0), ang=24 if sub > 2 else 12)
def plate(M, r, c, R, t, tint=ROK, k=None, tilt=1.):  # one frost-cracked bed: a flat many-cornered stone lying with the dip
    k = k or int(r.integers(5, 8)); a = np.sort(r.uniform(0, 6.283, k)); a = np.arange(k) * 6.283 / k + r.uniform(-.35, .35, k); q = R * r.uniform(.7, 1.1, k); P = np.stack([q * np.cos(a), 0 * a, q * np.sin(a) * r.uniform(.6, .9)], 1); n = np.array([0, 1., 0]) * (1 - tilt) + DIP * tilt; n /= np.linalg.norm(n); u = np.cross(n, (0, 0, 1.)); u /= np.linalg.norm(u); w = np.cross(u, n); B = np.stack([u, n, w], 1); Z = np.concatenate([P * (.97, 1, .97) + (0, t, 0), P * 1.02 - (0, .25, 0)]) @ B.T + np.array(c, float); M.add(Z, [list(range(k))[::-1]] + [[i, (i + 1) % k, k + (i + 1) % k, k + i] for i in range(k)], 'rrock', tint, ang=20)
def fixwind(M, mat='rrock'):  # triangles whose winding disagrees with their normal
    if mat not in M.parts: return
    q = M.parts[mat]; M.parts[mat] = [t if np.cross(t[0][1] - t[0][0], t[0][2] - t[0][0]) @ t[1].mean(0) >= 0 else (t[0][::-1], t[1][::-1], t[2][::-1], *t[3:]) for t in q]
def bags(M, b, seed=0):  # stacked by people: headers and stretchers, sagging at the ends
    r = np.random.default_rng(seed); L_, D_, H_ = b['hx'] * 2, b['hz'] * 2, b['hy'] * 2; g0 = b['y'] - b['hy']; c, s = np.cos(b.get('yaw', 0)), np.sin(b.get('yaw', 0)); n = 7 if not LO else 4; hh = (H_ - .22) / n; w = .56 if not LO else .95; rows = 2 if D_ > .7 else 1
    for j in range(n):
        k = max(1, round((L_ - (.12 * j if not LO else 0)) / w)); half = .5 * (j % 2)
        for d in range(rows):
            for i in range(k + (1 if half else 0)):
                u = (i + .5 - half) * L_ / k - L_ / 2; ln = w * (.52 if abs(u) > L_ / 2 - .05 and half else 1.); u = np.clip(u, -L_ / 2 + ln / 2, L_ / 2 - ln / 2); 
                if j == n - 1 and r.random() < .3: continue
                v = (d - (rows - 1) / 2) * D_ / rows * .92 + r.normal(0, .015); y = float(gy(b['x'], b['z'])) - .06 if b['z'] > -150 else 16 - .02; y += (j + .5) * hh * 1.03; p = (b['x'] + u * c + v * s, y, b['z'] - u * s + v * c); t = ('#8c8a80', '#7a7972', '#98958a', '#6c6b66')[int(r.integers(4))]; S = (ln * 1.10, hh * 1.42, D_ / rows * 1.10); R_ = (r.normal(0, .05), b.get('yaw', 0) + r.normal(0, .06), r.normal(0, .035))
                if LO: M.box(p, S, 'rbags', t, 0, R_); continue
                A = []; q = np.linspace(-1, 1, 6)
                for e in q: f = (1 - abs(e) ** 5) ** .4 if abs(e) < 1 else .45; A.append([(e * S[0] / 2, math.copysign(abs(math.sin(a)) ** .6, math.sin(a)) * S[1] / 2 * max(f, .45), math.copysign(abs(math.cos(a)) ** .7, math.cos(a)) * S[2] / 2 * max(f, .62)) for a in np.arange(8) * .7854 + .39])
                V = np.array(A).reshape(-1, 3); F = [[i2 * 8 + k2, i2 * 8 + (k2 + 1) % 8, i2 * 8 + 8 + (k2 + 1) % 8, i2 * 8 + 8 + k2] for i2 in range(5) for k2 in range(8)] + [list(range(8))[::-1], [40 + z for z in range(8)]]; M.add(V, [f[::-1] for f in F], 'rbags', t, p, R_, ang=75)
def shade(M, near=None, rays=None, dist=1.6, floor=.3):  # AO; near: triangles (n x 3 x 3) that only throw shade
    if near is not None: M.parts['zz'] = [(t, np.tile([0., 1, 0], (3, 1)), np.zeros((3, 2)), np.ones(3), t.mean(0), 1.) for t in np.asarray(near, float)]
    for m in ('rcards', 'lamp'):
        if m in M.parts: M.parts[m] = [(*t[:5], 1.) for t in M.parts[m]]
    hide = {m: M.parts.pop(m) for m in ('rcards', 'lamp') if m in M.parts}; M.bake(rays or (26 if not LO else 10), dist, None, floor); M.parts.pop('zz', None); M.ao.pop('zz', None)
    for m, q in hide.items(): M.parts[m] = q; M.ao[m] = np.ones((len(q), 3))
def ground_tris(x0, x1, z0, z1, s=2.): X, Z = np.meshgrid(np.arange(x0, x1 + .1, s), np.arange(z0, z1 + .1, s)); P = np.stack([X, gy(X, Z), Z], -1); a, b, c, d = P[:-1, :-1], P[1:, :-1], P[1:, 1:], P[:-1, 1:]; return np.concatenate([np.stack([a, b, c], 2).reshape(-1, 3, 3), np.stack([a, c, d], 2).reshape(-1, 3, 3)])
def out(n, S, sub=''):
    S = [M for M in S if any(M.parts.values())]
    for M in S:
        fixwind(M)
        for m in list(M.parts):
            to = TO.get(m, m); assert to in NAMES, (M.name, m); A = np.asarray(M.ao[m]).reshape(-1, 3) if hasattr(M, 'ao') and m in M.ao else np.ones((len(M.parts[m]), 3)); q = M.parts.pop(m); hasattr(M, 'ao') and M.ao.pop(m, None); M.ao = getattr(M, 'ao', {}); k = 'lw_' + to
            if k in M.parts: M.parts[k] += q; M.ao[k] = np.concatenate([M.ao[k], A])
            else: M.parts[k] = q; M.ao[k] = A
        for m, q in M.parts.items(): assert all(np.isfinite(t[0]).all() and np.isfinite(t[1]).all() for t in q), (M.name, m)
    write_glb(os.path.join(MODELS, f'lw_{n}.glb.bin'), S)
def flood(M, p, t, reg, w=.9, h=.46, tint=DKS, pole=None):  # box of white light on a yoke, looks from p to t
    p, t = np.array(p, float), np.array(t, float); f = (t - p) / np.linalg.norm(t - p); u = np.cross(f, (0, 1, 0)); u /= np.linalg.norm(u); v = np.cross(u, f); yaw, pit = math.atan2(f[0], f[2]), -math.asin(f[1]); q = p - f * .16; Q = Mesh('q')
    Q.box((0, 0, -.05), (w, h, .20), 'coat', tint, .02); Q.box((0, 0, .065), (w + .06, h + .06, .05), 'steel', GAL, .008); 
    if not LO:
        for i in range(9): Q.b2((-w / 2 + .05 + i * (w - .1) / 8 - .008, -h / 2 + .03, -.25), (-w / 2 + .05 + i * (w - .1) / 8 + .008, h / 2 - .03, -.14), 'coat', tint, 0)
        for s in (-1, 1): Q.tube(fillet([(s * (w / 2 + .05), 0, -.03), (s * (w / 2 + .05), -h * .8, -.03), (0, -h * .8, -.03)], .06, 3), .018, 6, 'steel', GAL)
    lampof(Q, reg, lambda k: [k.b2((-w / 2 + .03 + i * (w - .06) / 3 + .01, -h / 2 + .03, .07), (-w / 2 + .03 + (i + 1) * (w - .06) / 3 - .01, h / 2 - .03, .094), 'coat', '#ffffff', 0) for i in range(3)], '#e6efff'); turn(M, Q, tuple(q), (pit, yaw, 0))
