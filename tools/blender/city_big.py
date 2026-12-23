# One-off structures: the fallen tower top, the fountain with the two hands, the fronts of arcade, metro and lobby. run: [LO=1] /opt/bl/v/bin/python tools/blender/city_big.py
from city_lib import *
from city_lib import _box
L = []; HP = np.pi / 2; ST, ST2, BR, DK = '#f4f0e6', '#dcd6ca', '#6b5238', '#2b2d30'; CC = ['#d8d2c8', '#c4beb4', '#e4dfd4']
def new(n): m = Mesh(n); L.append(m); return m
def r(a, b): return a + (b - a) * rng.random()
def slab(m, c, w, h, t, rot, mat='concrete', tint=None): n = 7; P = [(-w / 2, -h / 2), (w / 2 * r(.8, 1), -h / 2 * r(.8, 1))] + [(w / 2 - w * i / n + r(-.05, .05), h / 2 * r(.55, 1)) for i in range(n)] + [(-w / 2 * r(.8, 1), h / 2 * r(.6, 1))]; m.extrude(P, t, mat, tint or str(rng.choice(CC)), c, rot)
def wire(m, p, d, n=4, s=.5, R=.014):
    for i in range(n if not LO else max(1, n // 2)): a = np.array(p, float) + (r(-s, s), r(-.1, .1), r(-s, s)); b = a + np.array(d, float) * r(.5, 1.2); m.tube([a, (a + b) / 2 + (r(-.1, .1), r(-.1, .1), r(-.1, .1)), b], R, 5, 'char', '#a07860')
def arch(w, y0, R, n=17): n = 9 if LO else n; return [(w * np.cos(t), y0 + R * np.sin(t)) for t in np.linspace(np.pi, 0, n)]
def archwall(m, cx, W, H, w, y0, R, depth, z=0, tint=ST, base=0, b=.03): m.extrude(([(-W / 2, base), (-w, base)] + arch(w, y0, R) + [(w, base), (W / 2, base), (W / 2, H), (-W / 2, H)])[::-1], depth, 'stone', tint, (cx, 0, z - depth / 2), b=b)
# ---- the tower top, world position. Axis along x, centre y 5, radius 4.2, z -11.6; two ways through stay open below y 3.1 (x -8.8..-5) and east of x 2.2
m = new('t_top'); CY, CZ, RR = 5.0, -11.6, 4.2; Xs = np.arange(-26, 2.4, 2.9); NS = 14 if LO else 22; open_ = lambda x: -9.4 < x < -4.4
cut = lambda x: 3.35 if open_(x) else -.4
def ringp(t, R=RR): return CY + R * np.sin(t), CZ + R * np.cos(t)
for k, x in enumerate(Xs):  # floors, standing on edge
    P = []; c = cut(x)
    for t in np.linspace(0, 2 * np.pi, NS, endpoint=False): y, z = ringp(t, RR * .97); P.append((-(z - CZ), max(c + r(0, .5) if y < c else y, y if y > c else c)))
    m.extrude(P, .26, 'concrete', '#d8d2c8', (x, 0, CZ), (0, HP, 0)) if len(set(P)) > 4 else 0
    m.cyl((x + .2, CY, CZ), (x + 2.7, CY, CZ), 1.3, 12, 'concrete', '#b4aea4', capb=False, capt=False)  # core
A = np.linspace(0, 2 * np.pi, 17)
for k in range(len(Xs) - 1):
    x0, x1 = Xs[k] + .13, Xs[k + 1] - .13
    for i in range(16):
        a, b = A[i], A[i + 1]; am = (a + b) / 2; y, z = ringp(am); 
        if y < cut((x0 + x1) / 2) + .3: continue
        miss = rng.random() < (.62 if k == len(Xs) - 2 else .22); ya, za = ringp(a, RR); yb, zb = ringp(b, RR); n = np.array([0, np.sin(am), np.cos(am)]); e = np.array([0, yb - ya, zb - za]); w = np.linalg.norm(e); Rm3 = np.stack([np.array([1., 0, 0]), np.cross(n, (1, 0, 0)), n], 1); mid = np.array([(x0 + x1) / 2, (ya + yb) / 2, (za + zb) / 2])
        def plate(sx, sy, sz, off, mat, tint, dx=0, dy=0): V, F = _box(round(sx, 4), round(sy, 4), round(sz, 4), .02 if mat == 'stone' else 0, 1); m._pre(V, F, Rm3, mid + n * off + np.array([dx, 0, 0]) + Rm3[:, 1] * dy, mat, tint)
        if rng.random() < .93: plate(.62, w * 1.02, .22, 0, 'stone', ST, -(x1 - x0) / 2 + .3)  # white spandrel band
        plate(x1 - x0, .16, .30, .06, 'metal', BR, 0, -w / 2)
        if not miss and abs(n[1]) < .8 and rng.random() < .5: m.win(tuple(mid - n * .04 + np.array([.3, 0, 0])), x1 - x0 - .6, w * .94, (1, 1), tuple(Matrix(Rm3.tolist()).to_euler('XYZ')), fire=1, lit=.6, broken=.8)
        elif not miss: plate(x1 - x0 - .6, w * .94, .04, -.05, 'dglass', '#ffffff', .3)
        elif rng.random() < .4: slab(m, mid - n * r(.3, .9), 1.6, 1.1, .05, (r(0, 3), r(0, 3), r(0, 3)), 'dglass', '#ffffff')
for i in range(9 if not LO else 5): wire(m, (r(-9, -4.6), 3.6, CZ + r(-2.6, 2.6)), (r(-.3, .3), -r(.3, .75), r(-.3, .3)), 2)
for i in range(6): slab(m, (r(-8.6, -5), 3.9, CZ + r(-2.5, 2.5)), r(1.2, 2.2), r(.8, 1.4), .24, (HP + r(-.4, .4), r(0, 3), r(-.2, .2)))
x = Xs[-1]  # the open end: crown fins and the mast, resting on the shops across the road
for i in range(12):
    t = i * 2 * np.pi / 12 + .13; y, z = ringp(t, RR * .96); LL = r(1.2, 3.4)
    if y > 4.4 and rng.random() < .85: m.strut((x, y, z), (x + LL, y + (y - CY) * .10 * LL - .06 * LL * LL, z + (z - CZ) * .1 * LL), .16, .42, 'stone', ST, .03, up=(0, np.sin(t), np.cos(t)))
m.strut((x - 1, 5.6, -11.5), (9.5, 7.2, -9.6), .5, .5, 'metal', '#cfd2cf', .04); m.strut((9.3, 7.15, -9.65), (18.3, 8.9, -7.9), .24, .24, 'metal', '#cfd2cf', .02); m.sw((18.0, 9.05, -7.95), (.3, .3, .3), 'red', 'blink')
for q in (.25, .5, .75): a = np.array([x - 1, 5.6, -11.5]) * (1 - q) + np.array([9.5, 7.2, -9.6]) * q; m.lathe([(.5, -.05), (.5, .05)], 14, 'metal', '#cfd2cf', a, (0, 0, -HP + .2))
for i in range(5): m.hang((r(1.5, 3), r(4.5, 8), CZ + r(-3, 3)), (r(4, 9), r(5.8, 7), r(-11, -9.8)), r(.6, 1.8), .02, 9, mat='rubber', seg=4)
# heaps under it, up to the faces of the two solids of layout.js
def face(m, cx, cz, hx, hz, h, yaw):
    q = Mesh('q'); q.box((0, h * .4, 0), (hx * 1.8, h * .8, hz * 1.75), 'concrete', '#8f8a82', .2)
    for s in (-1, 1):
        for i in range(int(hx * 2 / .95)): u_ = -hx + (i + .5) * .95 + r(-.12, .12); hh = r(.45, 1.) * h; t = r(.14, .3); tl = r(.05, .16); slab(q, (u_, hh * .47, s * (hz - t / 2 - np.sin(tl) * hh * .5)), r(.9, 1.5), hh, t, (-tl, (0 if s > 0 else np.pi) + r(-.08, .08), r(-.35, .35)), 'stone' if rng.random() < .35 else 'concrete', ST if rng.random() < .35 else None)
        for i in range(int(hz * 2 / 1.1)): hh = r(.6, 1.) * h; slab(q, (s * (hx - .22), hh * .47, -hz + .6 + i * 1.1), 1.4, hh, .24, (-.08, s * HP, r(-.2, .2)))
        for i in range(10 if not LO else 4): z_ = r(.12, .42); q.box((r(-1, 1) * hx, z_ * .35, s * hz * r(.92, 1.02)), (z_, z_ * .7, z_ * r(.6, 1.2)), 'concrete', str(rng.choice(CC)), .02, (r(-.4, .4), r(0, 6), r(-.4, .4)))
    wire(q, (0, h * .8, hz * .8), (.2, .4, .4), 5, hx * .7); wire(q, (0, h * .8, -hz * .8), (.2, .4, -.4), 5, hx * .7); m.merge(q, (cx, 0, cz), yaw)
face(m, -13.4, -11.4, 4.6, 2.2, 2.6, .1); face(m, -1.4, -11.8, 3.6, 2., 2.7, -.08)
# ---- hands
import bpy
def solid(caps, voxel, smooth, faces):  # capsules -> one skin
    bm = bmesh.new()
    for a, b, ra, rb in caps:
        a, b = Vector(a), Vector(b); d = b - a
        for i in range(max(2, int(d.length / (min(ra, rb) * .35)) + 1)): t = i / max(1, int(d.length / (min(ra, rb) * .35))); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=ra + (rb - ra) * min(t, 1), matrix=Matrix.Translation(a + d * min(t, 1)))
    me = bpy.data.meshes.new('h'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('h', me); bpy.context.scene.collection.objects.link(o); q = o.modifiers.new('r', 'REMESH'); q.mode = 'VOXEL'; q.voxel_size = voxel; q = o.modifiers.new('s', 'SMOOTH'); q.iterations = smooth; q.factor = .5
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg).to_mesh(); q = o.modifiers.new('d', 'DECIMATE'); q.ratio = min(1, faces / max(1, len(e.polygons) * 2)); o.evaluated_get(dg).to_mesh_clear(); dg.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); V = np.array([v.co for v in e.vertices]); F = [list(p.vertices) for p in e.polygons]; bpy.data.objects.remove(o); return V, F
def finger(p, L3, ang, lean, z_, s=1):  # chain in the plane that curls towards +x; lean spreads along z
    P = [np.array(p, float)]; a = 0
    for l, c in zip(L3, ang): a += c; d = np.array([np.sin(a), np.cos(a), lean]); P.append(P[-1] + d / np.linalg.norm(d) * l)
    return P
FG = [((.03, .98, -.36), (.44, .30, .24), (.10, .30, .30), -.10), ((.02, 1.06, -.12), (.52, .36, .26), (.06, .26, .28), -.03), ((.02, 1.05, .12), (.50, .34, .26), (.05, .24, .26), .04), ((.03, .97, .35), (.42, .26, .22), (.08, .28, .28), .13)]; TH = [np.array(p) for p in ((.06, .22, .32), (.26, .56, .62), (.40, .88, .70), (.50, 1.14, .66))]
def human():
    C = [((-.02, -2.3, 0), (0, -.9, 0), .30, .25), ((0, -.9, 0), (0, 0, 0), .25, .20)]
    for (p, l, a, ln) in FG: q = finger(p, l, a, ln, 0); C.append(((0, .02, p[2] * .55), p, .19, .155)); C += [(q[i], q[i + 1], R0, R1) for i, (R0, R1) in enumerate(((.125, .115), (.115, .10), (.10, .078)))]
    C += [((0, .06, .12), TH[0], .19, .18), (TH[0], TH[1], .185, .135), (TH[1], TH[2], .135, .12), (TH[2], TH[3], .12, .085), ((.05, .1, -.25), (.04, .6, -.33), .16, .15)]; return solid(C, .035 if not LO else .06, 7 if not LO else 3, 5200 if not LO else 1500)
def robot(m, T):  # plates, joints and rods
    B = Mesh('rb'); mt = '#d2a566'; dk = '#3a3c3e'
    def link(a, b, w, h): B.strut(a, b, w, h, 'paint', mt, .03, up=(0, 0, 1)); 
    def joint(p, R, w): p = np.array(p, float); B.cyl(p - (0, 0, w / 2), p + (0, 0, w / 2), R, 14, 'metal', dk, .012)
    B.strut((0, -1.3, 0), (0, -.62, 0), .40, .46, 'paint', mt, .07); B.cyl((0, -.66, 0), (0, .02, 0), .15, 14, 'metal', dk); [B.cyl((x, -.70, z), (x * .7, .05, z), .035, 8, 'chrome') for x in (-.13, .13) for z in (-.16, .16)]
    for y in (-1.15, -.85): B.b2((-.22, y, -.255), (.22, y + .06, .255), 'metal', dk, .01)
    B.b2((-.15, .0, -.40), (.12, .30, .36), 'paint', mt, .05); B.sw((.13, .42, 0), (.02, .16, .16), 'warm', b=.02)
    for (p, l, a, ln) in FG:
        q = finger(p, l, a, ln, 0); link((0, .26, p[2] * .72), np.array(p) - (0, .06, 0), .20, .17); joint(q[0], .11, .22)
        for i in range(3): d = q[i + 1] - q[i]; d /= np.linalg.norm(d); w = .19 - .025 * i; link(q[i] + d * .07, q[i + 1] - d * (.07 if i < 2 else -.02), w, w * .95); i < 2 and joint(q[i + 1], .095 - i * .012, .2 - .02 * i)
    joint(TH[0], .13, .26); [link(TH[i] + (TH[i + 1] - TH[i]) * .16, TH[i + 1] - (TH[i + 1] - TH[i]) * (.14 if i < 2 else 0), .2 - .025 * i, .18 - .02 * i) for i in range(3)]; joint(TH[1], .10, .22); joint(TH[2], .09, .2)
    M4 = T
    for k, q in B.parts.items(): m.parts.setdefault(k, []).extend((P @ M4[:3, :3].T + M4[:3, 3], N @ np.linalg.inv(M4[:3, :3]).astype(float) / np.linalg.norm(N @ np.linalg.inv(M4[:3, :3]), axis=1, keepdims=True), U, C, M4[:3, :3] @ c + M4[:3, 3], a) for P, N, U, C, c, a in q)
def xf(at, tilt, yaw, s): M4 = np.eye(4); M4[:3, :3] = (np.array(Matrix.Rotation(tilt, 3, 'Z')) @ np.array(Matrix.Rotation(yaw, 3, 'Y'))) * s; M4[:3, 3] = at; return M4
m = new('hands'); s = 1.18
TL = xf((-.80, 3.75, 0), .06, .0, s); V, F = human(); V = np.array(V) @ TL[:3, :3].T + TL[:3, 3]; m.add(V, F, 'stone', '#fbf8f0', ang=80); TR_ = xf((.80, 3.75, 0), -.06, np.pi, s); robot(m, TR_)
m.box((0, 1.0, 0), (1.8, 2.3, 1.8), 'stone', ST2, .10); m.box((0, 2.2, 0), (1.95, .14, 1.95), 'stone', ST, .04); m.lathe([(.80, 2.2), (.62, 2.5), (.35, 2.65)], 24, 'stone', ST2)
q = [(.40 * np.sin(np.pi * t) + 1e-3, 5.05 - .40 * np.cos(np.pi * t)) for t in np.linspace(0, 1, 9 if LO else 15)]; r_ = ATLAS['signs']['c_warm']; m.lathe(q, 14 if LO else 24, 'lamp', capb=False, capt=False); m.parts['lamp'] = [(P, N, np.tile([(r_[0] + r_[2]) / 2, (r_[1] + r_[3]) / 2], (3, 1)), C, c, a) for P, N, U, C, c, a in m.parts['lamp']]
m = new('fountain')  # 7.2 m square with cut corners, h 1.1, dry
o, i_ = 3.6, 3.05; sq = lambda a, c: [(a, c), (c, a), (-c, a), (-a, c), (-a, -c), (-c, -a), (c, -a), (a, -c)]
OO, II = sq(3.6, 3.1), sq(3.05, 2.62)
for k in range(8):
    a, b, c, d = OO[k], OO[(k + 1) % 8], II[(k + 1) % 8], II[k]; m.extrude([(p[0], -p[1]) for p in (d, c, b, a)][::1], 1.02, 'stone', ST, (0, .51, 0), (-HP, 0, 0), b=.02); g = lambda p, k_: (p[0] * k_, -p[1] * k_); m.extrude([g(d, .985), g(c, .985), g(b, 1.0), g(a, 1.0)], .09, 'stone', ST2, (0, 1.055, 0), (-HP, 0, 0), b=.015)
m.extrude([(p[0], -p[1]) for p in II], .10, 'tile', '#8fb0ac', (0, .30, 0), (-HP, 0, 0)); m.lathe([(1.7, .35), (1.6, .62), (1.35, .70), (1.2, .70)], 8 if LO else 24, 'stone', ST2)
for a in np.arange(0, 6.28, .785): m.lathe([(.06, .35), (.05, .55), (.02, .6)], 8, 'metal', '#8d7a5a', (2.3 * np.cos(a), 0, 2.3 * np.sin(a)))
for k in range(5): slab(m, (r(-2.4, 2.4), .5, r(1.6, 2.5) * rng.choice([-1, 1])), r(.5, 1.1), r(.4, .8), .12, (r(-.5, 1.), r(0, 3), r(-.3, .3)))
# ---- arcade front: face z 0, x +-18.2, door 3.8 x 3
m = new('w_arcade')
for cx in (-12.4, -5.4, 5.4, 12.4):
    archwall(m, cx, 7., 10.4, 2.75, 5.2, 2.75, .7); m.win((cx, 4.2, -.52), 5.5, 8.0, (1.4, 2.4), lit=.6, broken=1); m.b2((cx - 2.75, 0, -.6), (cx + 2.75, .55, -.03), 'stone', ST2, .03); m.tube([(cx + x * .985, y, -.40) for x, y in [(-2.75, .5)] + arch(2.75, 5.2, 2.72) + [(2.75, .5)]], .08, 6, 'metal', BR)
    for x in (-1.6, -.55, .55, 1.6): m.b2((cx + x - .04, .5, -.50), (cx + x + .04, 7.6 if abs(x) < 1 else 7.0, -.36), 'metal', BR, 0)
    for y in (2.9, 5.2): m.b2((cx - 2.75, y - .06, -.50), (cx + 2.75, y + .06, -.32), 'metal', BR, .01)
    for a in (.5, 1.05, 1.57, 2.09, 2.64): m.strut((cx + .6 * np.cos(a), 5.2 + .6 * np.sin(a), -.42), (cx + 2.7 * np.cos(a), 5.2 + 2.7 * np.sin(a), -.42), .06, .08, 'metal', BR)
    m.b2((cx - .3, 7.7, -.1), (cx + .3, 8.5, .14), 'stone', ST, .04)
for x in (-15.9, -8.9, -1.9, 1.9, 8.9, 15.9): m.b2((x - .42, 0, -.4), (x + .42, 10.4, .04 if abs(x) < 17 else 0), 'stone', ST, .05); m.b2((x - .52, 9.7, -.4), (x + .52, 10.4, .22), 'stone', ST2, .05); m.sw((x, 3.4, .10), (.16, .5, .08), 'warm', b=.03)
for s in (-1, 1): m.b2((min(s * 15.9, s * 18.3), 0, -.6), (max(s * 15.9, s * 18.3), 10.4, -.02), 'stone', ST, .02)
archwall(m, 0, 3.0, 10.4, 1.25, 6.6, 1.25, .7, base=3.0); m.win((0, 6.3, -.5), 2.6, 3.4, lit=.5); m.b2((-1.9, 3.0, -.5), (1.9, 3.16, .04), 'metal', BR, .02); m.b2((-3.6, 4.35, .02), (3.6, 5.35, .20), 'metal', DK, .04); m.quad((0, 4.85, .21), 6.6, .92, 'sign', 's_arbour')
m.b2((-18.3, 10.4, -.7), (18.3, 11.0, .30), 'stone', ST2, .06); m.b2((-18.3, 11.0, -.7), (18.3, 11.3, .5), 'stone', ST, .06); m.b2((-18.3, 11.3, -.7), (18.3, 12.0, .05), 'stone', ST, .03)
for i in range(7 if not LO else 5):  # glass vault behind
    z = -1.2 - i * (3.2 if not LO else 4.8); m.tube([(9.5 * np.cos(t), 11.6 + 6.2 * np.sin(t), z) for t in np.linspace(np.pi, 0, 9 if LO else 17)], .11, 5, 'metal', '#c8d0cc')
for t in np.linspace(.25, np.pi - .25, 6 if LO else 9): m.strut((9.5 * np.cos(t), 11.6 + 6.2 * np.sin(t), -1.2), (9.5 * np.cos(t), 11.6 + 6.2 * np.sin(t), -20.4), .07, .07, 'metal', '#c8d0cc')
tt = np.linspace(np.pi, 0, 9); [m.add([(9.45 * np.cos(a), 11.6 + 6.15 * np.sin(a), -1.2), (9.45 * np.cos(b), 11.6 + 6.15 * np.sin(b), -1.2), (9.45 * np.cos(b), 11.6 + 6.15 * np.sin(b), -20), (9.45 * np.cos(a), 11.6 + 6.15 * np.sin(a), -20)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'glass', uv=[[(0, 0)] * 4] * 2) for a, b in zip(tt[:-1], tt[1:]) if rng.random() < .7]
# ---- arcade, plaza side: face z 0, x +-22, gate 4 x 3
m = new('w_arcback')
for cx in (-18, -12, -6, 6, 12, 18):
    archwall(m, cx, 6 if abs(cx) > 6 else 6, 11., 1.9, 5.4, 1.9, .6); m.win((cx, 3.9, -.45), 3.8, 6.8, (1, 2), lit=.4, broken=1); m.b2((cx - 1.9, 0, -.5), (cx + 1.9, .6, -.03), 'stone', ST2, .03); m.tube([(cx + x * .98, y, -.34) for x, y in [(-1.9, .6)] + arch(1.9, 5.4, 1.88) + [(1.9, .6)]], .07, 6, 'metal', BR); [m.b2((cx + x - .035, .6, -.43), (cx + x + .035, 6.9, -.3), 'metal', BR, 0) for x in (-.64, .64)]; m.b2((cx - 1.9, 3.3, -.43), (cx + 1.9, 3.42, -.28), 'metal', BR, .01)
for x in (-21.6, -15, -9, -3, 3, 9, 15, 21.6): m.b2((x - .38, 0, -.4), (x + .38, 11.4, .04), 'stone', ST, .05)
m.b2((-3, 3.0, -.6), (3, 11., -.0), 'stone', ST, .03); [m.b2((s * 2.5 - .5, 0, -.6), (s * 2.5 + .5, 3.0, .0), 'stone', ST, .02) for s in (-1, 1)]; m.b2((-2.1, 2.94, -.3), (2.1, 3.1, .03), 'metal', BR, .02); m.b2((-22.2, 11., -.6), (22.2, 11.6, .3), 'stone', ST2, .06); m.b2((-22.2, 11.6, -.6), (22.2, 14., .02), 'stone', ST, .03); m.b2((-22.2, 13.7, -.6), (22.2, 14.1, .25), 'stone', ST, .05); m.quad((0, 3.7, .03), 4.6, .66, 'sign', 's_arbour')
# ---- metro front: face z 0, x +-22, door 3.8 x 3
m = new('w_metro')
for s in (-1, 1):
    x0, x1 = 1.9, 22.3; f = lambda a: s * a
    m.b2((f(1.9), 0, -.6), (f(3.6), 12, 0), 'stone', ST, .03); m.b2((f(9.8), 0, -.6), (f(11.0), 12, .0), 'stone', ST, .03); m.b2((f(18.2), 0, -.6), (f(22.3), 12, .0), 'stone', ST, .03)
    for a, b in ((3.6, 9.8), (11.0, 18.2)):
        c = f((a + b) / 2); w = b - a; m.b2((f(a), 0, -.6), (f(b), .7, -.02), 'stone', ST2, .03); m.win((c, 3.0, -.30), w, 4.6, (round(w / 4.2, 2), 1.2), lit=1, broken=.8); m.b2((f(a), 5.3, -.6), (f(b), 12, -.02), 'stone', ST, .02); [m.b2((f(q) - .04, .7, -.32), (f(q) + .04, 5.3, -.04), 'metal', DK, .01) for q in np.linspace(a, b, 5)]; m.b2((f(a), 3.2, -.3), (f(b), 3.3, -.1), 'metal', DK, 0)
    for y in np.arange(6.9, 11.8, .55 if not LO else 1.1): m.b2((f(3.7), y, -.03), (f(18.1), y + .12, .22), 'stone', ST2, .03)
m.b2((-1.95, 3.0, -.6), (1.95, 12, .0), 'stone', ST, .02); N = 24 if not LO else 12; pr = [(x, 5.5 + .9 * np.cos(x / 14 * np.pi) ** 1) for x in np.linspace(-14, 14, N)]  # wave canopy
m.extrude([(x, y) for x, y in pr] + [(x, y + .30) for x, y in pr[::-1]], 4.6, 'paint', '#f2f2ee', (0, 0, 2.2), b=.03); m.extrude([(x, y - .05) for x, y in pr] + [(x, y - .0) for x, y in pr[::-1]], 4.3, 'wood', '#e8c89c', (0, 0, 2.15))
for x in (-9, -4.5, 4.5, 9): y = 5.5 + .9 * np.cos(x / 14 * np.pi); m.cyl((x, y + .3, 3.8), (x, y + 2.8, .0), .035, 8, 'metal', DK); m.sw((x, y - .07, 2.6), (.12, .04, 2.4), 'white')
m.b2((-6.4, 7.9, .22), (6.4, 9.5, .34), 'metal', DK, .04); m.quad((1.5, 8.7, .36), 8.2, 1.2, 'sign', 's_metro'); m.lathe([(1.25, -.08), (1.25, .08), (1.1, .1)], 32, 'metal', '#cfd2cf', (-4.4, 8.7, .42), (HP, 0, 0)); m.quad((-4.4, 8.7, .54), 1.7, 1.7, 'sign', 'm_metro'); m.quad((0, 4.0, .02), 3.6, .52, 'sign', 's_station')
# ---- lobby seen from the street: face z 0 looking +z. x here is minus world x: the way out is x 1.6..5.2, h 3.2
m = new('w_lobby')
for a, b in ((-11, -7.4), (-7.4, -3.6), (-3.6, 1.6), (5.2, 8.2), (8.2, 11)):
    w = b - a; c = (a + b) / 2; m.b2((a, 0, -.3), (b, .5, -.02), 'stone', ST2, .02); m.win((c, 2.5, -.2), w, 4., (round(w / 4, 2), 1.1), lit=.7, broken=1.4 if a < 0 else .8); m.b2((a - .16, 0, -.3), (a + .16, 5, .0), 'stone', ST, .03); [m.b2((q - .03, .5, -.24), (q + .03, 4.5, -.05), 'metal', DK, 0) for q in np.linspace(a, b, 4)[1:3]]
m.b2((5.04, 0, -.3), (5.36, 5, 0), 'stone', ST, .03); m.b2((10.84, 0, -.3), (11.16, 5, 0), 'stone', ST, .03); m.b2((-11.2, 4.4, -.4), (11.2, 5.0, .3), 'stone', ST, .05); m.b2((1.7, 3.2, -.25), (5.1, 4.4, -.02), 'char', '#ffffff', .02)
for i in range(6): slab(m, (r(1.8, 5), r(3.5, 4.3), r(.0, .5)), r(.7, 1.5), r(.5, 1.), .14, (r(-.5, .5), r(-.4, .4), r(-1, 1)))
wire(m, (3.4, 4.0, .3), (.1, -.7, .3), 6, 1.4)
if __name__ == '__main__':
    G0 = ('hands', 'fountain', 't_top')
    for m in L: m.bake(24, 1.6, 0. if not m.name.startswith('d_') else None)
    write_glb(f'{MODELS}/city_big.glb.bin', L)
