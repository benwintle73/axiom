"""The VK-7 for the Unreal game: the web carbine's own shape, then everything it is made of.
Seams that follow the shell, plates that sit on it, countersunk bolts, a real rail, cables, knurling, flutes."""
import sys, os; sys.path.insert(0, os.environ.get('BLTOOLS', '/home/user/axiom-cold/tools/blender'))
from weapons_lib import *
import weapons_lib as W, weapons_vantage as VK
from mathutils.bvhtree import BVHTree
V_ = Vector


def get(n, part='body'): return next(o for o in parts[part] if o.name.split('.')[0] == n)
def drop(n, part='body'):
    for o in [o for o in parts[part] if o.name.split('.')[0].removesuffix('_m') == n]: parts[part].remove(o); bpy.data.objects.remove(o)
def tree(*obs):
    v = []; f = []
    for o in obs: k = len(v); v += [x.co.copy() for x in o.data.vertices]; f += [tuple(i + k for i in p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons(v, f)
def hit(T, a, b, side=-1, view='x'):  # the point of the surface seen from the side (a=y, b=z) or from above (a=x, b=y)
    o, d = (V_((side * 200, a, b)), V_((-side, 0, 0))) if view == 'x' else (V_((a, b, 260)), V_((0, 0, -1)))
    p, n, i, q = T.ray_cast(o, d); return (None, None) if p is None else (p, n if n.dot(d) < 0 else -n)
def dense(pts, step=2.0, closed=True):
    out = []
    for i in range(len(pts) - (0 if closed else 1)):
        a, b = np.array(pts[i], float), np.array(pts[(i + 1) % len(pts)], float); k = max(1, int(np.hypot(*(b - a)) / step)); out += [tuple(a + (b - a) * t / k) for t in range(k)]
    return out + ([] if closed else [tuple(pts[-1])])
def rnd(pts, r, n=5):  # polygon with rounded corners
    out = []; N_ = len(pts)
    for i in range(N_):
        p, a, b = (np.array(q, float) for q in (pts[i], pts[i - 1], pts[(i + 1) % N_])); u, v = a - p, b - p; lu, lv = np.hypot(*u), np.hypot(*v); k = min(r, lu * .48, lv * .48); s, e = p + u / lu * k, p + v / lv * k
        out += [tuple((1 - t) ** 2 * s + 2 * t * (1 - t) * p + t * t * e) for t in np.linspace(0, 1, n)]
    return out


def groove(T, pts, w=1.1, d=1.0, side=-1, view='x', closed=True, step=2.0):  # a cutter lying in the surface along a line
    q = [hit(T, a, b, side, view) for a, b in dense(pts, step, closed)]; q = [(p, n) for p, n in q if p is not None]; m = len(q); v = []; f = []
    for i, (p, n) in enumerate(q):
        a, b = (q[i - 1][0], q[(i + 1) % m][0]) if closed or 0 < i < m - 1 else (q[max(0, i - 1)][0], q[min(m - 1, i + 1)][0]); t = (b - a).normalized(); s = n.cross(t).normalized()
        v += [p + n * 1.2 + s * w * .62, p + n * 1.2 - s * w * .62, p - n * d - s * w * .38, p - n * d + s * w * .38]
    for i in range(m if closed else m - 1): a, b = i * 4, ((i + 1) % m) * 4; f += [(a + k, a + (k + 1) % 4, b + (k + 1) % 4, b + k) for k in range(4)]
    if not closed: f += [(3, 2, 1, 0), tuple((m - 1) * 4 + k for k in range(4))]
    return new('gr', v, f, 'dark', None)
def seams(ob, *cs):
    for c in cs:
        old = ob.data.copy()
        for sol in ('MANIFOLD', 'EXACT'):
            m = ob.modifiers.new('c', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = c; m.solver = sol; apply(ob)
            if len(ob.data.polygons) > .8 * len(old.polygons): break
            ob.data = old.copy()
        else: print('SEAM LOST', ob.name, flush=True)
        bpy.data.objects.remove(c)
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.02); bmesh.ops.dissolve_limit(bm, angle_limit=.01, verts=bm.verts, edges=bm.edges); bm.to_mesh(ob.data); bm.free()
def patch(T, outline, lift, thick, mat, side=-1, view='x', bev=.7, step=3.2, part='body', name='plate'):
    """A plate cut to an outline, bent over the surface: lift above it, thick deep."""
    from mathutils.geometry import delaunay_2d_cdt
    if part: thick = max(thick, 5.2)   # thinner, and the wear in the bake takes the whole face for an edge
    ol = dense(outline, step); P = np.array(ol); a0, b0 = P.min(0); a1, b1 = P.max(0); ins = []
    def inside(x, y):
        c = False
        for i in range(len(ol)):
            (xa, ya), (xb, yb) = ol[i - 1], ol[i]
            if (ya > y) != (yb > y) and x < (xb - xa) * (y - ya) / (yb - ya) + xa: c = not c
        return c
    for x in np.arange(a0 + step / 2, a1, step):
        for y in np.arange(b0 + step / 2, b1, step):
            if inside(x, y) and np.min(np.hypot(P[:, 0] - x, P[:, 1] - y)) > step * .6: ins.append((x, y))
    n = len(ol); co, _, fa, _, _, _ = delaunay_2d_cdt([V_(p) for p in ol + ins], [], [list(range(n))], 1, 1e-5); top = []; bot = []
    for c in co:
        p, nn = hit(T, c.x, c.y, side, view)
        if p is None: print('PLATE OFF', name, tuple(c)); return None
        top.append(p + nn * lift); bot.append(p - nn * (thick - lift))
    m = len(co); f = [tuple(q) for q in fa] + [tuple(i + m for i in q)[::-1] for q in fa]; ec = {}
    for q in fa:
        for i in range(len(q)): e = (q[i], q[(i + 1) % len(q)]); ec[e] = ec.get(e, 0) + 1
    f += [(b, a, a + m, b + m) for a, b in ec if (b, a) not in ec]; o = new(name, top + bot, f, mat, part); return bevel(o, bev, 2, 40)


def star(p, n, r=3.0, mat='steel', part='body', dish=True, turn=.3):  # a six-lobed bolt sunk in its own seat
    u, w, d = frame(n); p = V_(p)
    if dish: lathe('seat', p - d * 1.2, d, [(0, r * 1.62), (1.5, r * 1.62), (1.75, r * 1.5), (1.75, r * 1.22), (.9, r * 1.12), (0, r * 1.12)], 'dark', 24, 0, 1, part)
    lob = lambda t, k: [p + d * t + (u * math.cos(a) + w * math.sin(a)) * k * r * (.46 + .09 * math.cos(6 * a + turn)) for a in [2 * math.pi * i / 36 for i in range(36)]]
    loft('bolt', [ring(p + d * t, u, w, q, 36) for t, q in ((-1.2, r), (.75, r), (1.1, r * .9), (1.1, r * .7))] + [lob(1.1, 1), lob(-.5, .92)], mat, 0, 1, part, ang=30)
def stars(T, pts, r=3.0, both_=True, view='x', mat='steel', lift=0):
    for i, (a, b) in enumerate(pts):
        for s in ((-1, 1) if both_ and view == 'x' else (-1,)):
            p, n = hit(T, a, b, s, view)
            if p is not None: star(p + n * lift, n, r, mat, turn=i * 1.7 + s)
def hexbolt(p, n, r, h, mat='steel', part='body'): u, w, d = frame(n); p = V_(p); loft('hex', [ring(p + d * t, u, w, q, 6) for t, q in ((-1, r), (h, r))], mat, .5, 2, part); lathe('wash', p - d, d, [(0, r * 1.35), (1.7, r * 1.35), (1.9, r * 1.25)], 'dark', 24, 0, 1, part)
def pipe(pts, r, mat, n=12, sub=6, part='body', braid=False):  # cable through points
    P = np.array(pts, float); c = []
    for i in range(len(P) - 1):
        a, b, e, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for t in np.arange(sub) / sub: c.append(.5 * (2 * b + (e - a) * t + (2 * a - 5 * b + 4 * e - d) * t * t + (3 * b - a - 3 * e + d) * t ** 3))
    c.append(P[-1]); c = [V_(q) for q in c]; R = []; u = None
    for i, p in enumerate(c):
        t = (c[min(i + 1, len(c) - 1)] - c[max(i - 1, 0)]).normalized(); u = (u - t * u.dot(t)).normalized() if u else t.cross(V_((0, .3, 1))).normalized(); w = t.cross(u); R.append(ring(p, u, w, r * (1 + (.07 * (-1) ** i if braid else 0)), n))
    return loft('cable', R, mat, 0, 1, part, ang=60)
def knurl(p0, axis, r, L, mat, n=36, part='body', d=.55):  # diamond grip cut in a turned knob
    u, w, a = frame(axis); p0 = V_(p0); m = max(3, int(L / .9)); R = []
    for i in range(m + 1): t = i / m; R.append([p0 + a * L * t + (u * math.cos(q) + w * math.sin(q)) * (r - d * (0 if (k + i) % 2 else 1)) for k, q in ((k, 2 * math.pi * k / n) for k in range(n))])
    return loft('knurl', R, mat, 0, 1, part, ang=20)


def markings():  # laid out again around the plates
    L = Sheet(-370, 650, -240, 130, True); R = Sheet(-370, 650, -240, 130)
    for s in (L, R):
        P, E = s.PNT, s.ENG
        s.text(-80, 21, 'VK-7', 11, P); s.text(-79.5, 13.2, 'VANTAGE', 4.6, P)   # on the rubber pad
        s.text(-12, 18.6, 'CAL 7', 3.2, E); s.text(-12, 14, 'SER 2065-0417', 3.2, E); s.text(-12, 9.4, 'INSPECT 09-65', 3.2, E)   # cut in the id plate
        s.text(-296, 31.5, 'CITY SAFETY', 4.6, P) if s is R else s.text(-294, 31.5, 'CITY SAFETY', 4.6, P)
        s.text(60, 4, 'KEEP THE PEACE', 3.2, P); s.text(104, 4, 'UNIT 0417', 3.2, P); s.text(86, -98, '30', 6, P)
        for i, w in enumerate((1, .5, 1.6, .5, .8, 1.4, .5, 1, .5, 2, .6, .6, 1.3, .5, 1, .5, 1.6)): s.poly([(136 + i * 1.3, 0), (136 + i * 1.3 + w * .65, 0), (136 + i * 1.3 + w * .65, 6.5), (136 + i * 1.3, 6.5)], P)
        s.text(-42, -40.5, 'S   1   A', 4.2, P); s.text(560, 6, 'HOT', 7, P); s.poly([(300, 40), (307, 40), (303.5, 46)], s.YEL); s.text(310, 42.4, 'HOT SURFACE', 2.8, P)
        for i in range(4): s.poly([(-66 + i * 5, 67), (-63 + i * 5, 67), (-60 + i * 5, 72), (-63 + i * 5, 72)], s.YEL)
        s.text(-42, 69.4, 'VK-7 OPTIC UNIT', 2.8, P); s.text(-42, 65.6, 'NO PARTS TO SERVICE', 1.9, P); s.text(-186, 6, 'LOCK', 3, P); s.text(-242, 12, 'PROPERTY OF THE CITY', 2.6, P) if 0 else None
    T = Sheet(-60, 60, -100, 60); T.text(-9.6, -29.4, 'M', 2.2, T.PNT); T.text(-.7, -29.4, 'I', 2.2, T.PNT); T.text(8.2, -29.4, 'P', 2.2, T.PNT)
    for i in range(6): T.text(-3.4, 254 + i, '', 1) if 0 else None
    return {'L': L.save('vk_L'), 'R': R.save('vk_R'), 'T': T.save('vk_T')}


def build():
    VK.build(); sheets = markings(); recv, fore, stock, keel, cowl = (get(n) for n in ('recv', 'fore', 'stock', 'keel', 'cowl')); drop('sp'); drop('gr'); drop('screw'); drop('cvent'); drop('pin2')
    Ts = tree(recv, fore); Tk = tree(keel); Tc = tree(cowl); Tst = tree(stock); Tg = tree(get('grip')); Tg2 = tree(get('grip2')); Tsp = tree(get('spine'), recv, fore); L = lambda f: [f(-1), f(1)]
    # ---- receiver: a service panel, a long seam low on the flank, breaks where the mouldings meet
    svc = rnd([(-112, 5), (-108, 34), (-58, 41), (18, 42), (30, 34), (30, 6), (20, -4), (-60, -5)], 6)
    low = [(-126, -1), (-60, -9), (40, -12.4), (226, -12.4)]
    seams(recv, *L(lambda s: groove(Ts, svc, 1.0, 1.1, s)), *L(lambda s: groove(Ts, low, .9, .9, s, closed=False)), *L(lambda s: groove(Ts, [(164, -11), (164, 30), (170, 47)], .9, .9, s, closed=False)))
    pocket = lambda s: patch(Ts, rnd([(172, 7), (172, 30), (220, 30), (220, 7)], 3.5), 1.5, 4.6, 'dark', s, bev=0, part=None); seams(recv, *L(pocket)); bevel(recv, .32, 2, 62)
    for s in (-1, 1):  # ribs standing in the pocket
        patch(Ts, rnd([(171, 6), (171, 31), (221, 31), (221, 6)], 3.5), -2.6, 1.6, 'dark', s, bev=0, name='pfloor')
        for y in range(178, 219, 6): patch(Ts, [(y - 2.6, 8.5), (y + .1, 8.5), (y + 3, 28.5), (y + .3, 28.5)], -.7, 2.6, 'gunmetal', s, bev=.3, step=2.2, name='prib')
    # plates over the shell: dark, bolted, with their own cut-outs
    armour = rnd([(-104, 9), (-101, 30), (-64, 36), (-34, 36), (-26, 28), (-26, 12), (-36, 2), (-84, 2)], 4)
    for s in (-1, 1): patch(Ts, armour, 2.2, 3.4, 'polymer2', s, bev=.8, name='armour'); patch(Ts, rnd([(-88, 10), (-86, 26), (-62, 30), (-42, 30), (-38, 25), (-38, 13), (-44, 9)], 3), 4.7, 2.9, 'rubber', s, bev=.9, name='armpad')
    stars(Ts, [(-96, 25), (-93, 8), (-32, 7), (-31, 30)], 2.5, lift=2.3)
    for s in (-1, 1): patch(Ts, rnd([(-16, 6), (-16, 22), (22, 22), (22, 6)], 2.2), .7, 1.8, 'ceramic2', s, bev=.4, name='idplate')
    stars(Ts, [(-12.4, 9.6), (-12.4, 18.4), (18.4, 9.6), (18.4, 18.4)], 1.15, lift=.6); stars(Ts, [(157, -6), (157, 41), (38, -6), (222, 42), (222, -5), (-118, 7), (-118, 28)], 2.7)
    # ---- slot and port get frames of metal
    outl = lambda y0, y1, z, h, g: ([(y, zz) for y, zz in pill(y0 - g, y1 + g, z, h + 2 * g)], pill(y0, y1, z, h))
    for s, a in ((-1, (48, 158, 26, 13)), (1, (28, 108, 25, 24))):
        o, i = outl(*a, 2.6); o, i = dense(o, 3), dense(i, 3); K = 96
        def res(P): Q = np.array(P + [P[0]]); d = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; t = np.linspace(0, d[-1], K, endpoint=False); return list(zip(np.interp(t, d, Q[:, 0]), np.interp(t, d, Q[:, 1])))
        o, i = res(o), res(i); R = [[], [], [], []]
        for (a1, b1), (a2, b2) in zip(o, i):
            p, n = hit(Ts, a1, b1, s); q = p + V_((0, a2 - a1, b2 - b1)); R[0].append(p - n * 1); R[1].append(p + n * .9); R[2].append(q + n * .9); R[3].append(q - V_((s * 5, 0, 0)))
        loft('frame', R, 'gunmetal', .35, 2, closed=True)
    lathe('defl', (27, 22, 26), (.75, -.5, .1), [(-4, 9), (4, 8), (9, 5), (10, 3)], 'polymer2', 20, 1.2, 3); box('extr', (19.6, 86, 27), (2, 16, 4), 'steel', .5, 2, 'bolt'); [box('bser', (19.3, 40 + i * 3.4, 25), (1.6, 1.5, 15), 'dark', .4, 1, 'bolt') for i in range(5)]; box('sray', (-20.2, 103, 20.6), (3, 104, 1.6), 'steel', .3, 1); box('sray', (-20.2, 103, 31.4), (3, 104, 1.6), 'steel', .3, 1)
    # ---- fore-end: seam, gas plug, plates between the gills and the nose, a cable run in clips
    seams(fore, *L(lambda s: groove(Ts, [(234, 6), (330, 5), (420, 6.5), (452, 9)], .9, .9, s, closed=False)), *L(lambda s: groove(Ts, rnd([(238, 37), (300, 37), (400, 33), (440, 28), (436, 36), (400, 41.5), (300, 47), (238, 48)], 3), .9, .8, s))); bevel(fore, .3, 2, 62)
    stars(Ts, [(243, 24), (243, -2), (434, 20), (340, -3), (392, 0), (290, -5)], 2.4); [hexbolt(hit(Ts, 452, 14, s)[0], hit(Ts, 452, 14, s)[1], 4.2, 1.6) for s in (-1, 1)]
    lathe('nose', (0, 455, 13), (0, 1, 0), [(0, 21), (5, 21), (8, 19), (12, 18.6), (12, 13), (0, 13)], 'gunmetal', 48, .7, 2, closed=True); [star((math.cos(a) * 15.9, 466.6, 13 + math.sin(a) * 15.9), (0, 1, 0), 1.7) for a in (.5, 1.57, 2.64, 3.7, 5.7)]
    # ---- a real rail in the crown, numbered slots, bolts through it
    rail(98, 230, 55.5, 'gunmetal', w=9.6, pitch=9.4); stars(Tsp, [(0, 240), (0, 252), (0, 322), (0, 410)], 2.4, view='z'); [star((0, y, 61.4), (0, 0, 1), 2.1) for y in (112.2, 215.6)]
    for i, y in enumerate(range(262, 318, 8)): p, n = hit(Tsp, 0, y, view='z'); box('sprib', p + n * .5, (11, 3.4, 2), 'rubber', .7, 2)
    for y in range(334, 402, 8): p, n = hit(Tsp, 0, y, view='z'); box('sprib', p + n * .5, (9.4, 3.4, 2), 'rubber', .7, 2)
    # cables: from the sight unit down the left flank to the light in the nose
    q = [(-24.5, -8, 74), (-29, 12, 63), (-30.5, 34, 54.5), (-28.5, 60, 52.5)] + [tuple(hit(Ts, y, z)[0] + hit(Ts, y, z)[1] * 2.0) for y, z in ((86, 47.5), (130, 48), (180, 47.5), (226, 47), (262, 45.6), (300, 43.6))]
    pipe(q, 1.9, 'rubber', 12, 14, braid=True); pipe([(x - .5, y + 1, z - 4.3) for x, y, z in q], 1.4, 'copper', 10, 10)
    for y in (92, 146, 204, 252, 292): p, n = hit(Ts, y, 45.4); box('clip', p + n * 1.8, (4.4, 6, 11), 'polymer', 1.2, 3, rot=(0, math.degrees(math.atan2(n.z, -n.x)) * .9, 0)); star(p + n * 3.8 - V_((0, 0, 0)), n, 1.2, dish=False)
    lathe('plug', q[-1], (0, 1, -.15), [(-3, 2.6), (0, 3.4), (8, 3.4), (9.5, 2.6), (12, 2.6)], 'gunmetal', 18, .4, 2); lathe('plug', q[0], (.15, -.55, .5), [(-2, 2.6), (0, 3.6), (5, 3.6), (6, 3)], 'gunmetal', 18, .4, 2)
    # ---- hand guard: pads in rows, cut by grooves
    for s in (-1, 1):
        for y in range(272, 398, 14): patch(Tg2, rnd([(y, -40), (y - 4, -28), (y, -15), (y + 9, -15), (y + 5, -28), (y + 9, -40)], 1.6), 1.5, 3, 'rubber', s, bev=.7, step=2.6, name='pad')
        stars(Tg2, [(250, -30), (420, -20)], 2.4) if s < 0 else None
    # ---- keel: button, bolt catch, pins with clips, checkered panels, ribs down the magazine well
    kp = rnd([(66, -30), (62, -66), (68, -76), (120, -76), (127, -68), (134, -44), (132, -30)], 4); seams(keel, *L(lambda s: groove(Tk, kp, 1.0, 1.0, s)), *L(lambda s: groove(Tk, [(-112, -22), (-70, -36), (-52, -44), (-20, -44), (14, -43), (38, -46)], .9, .8, s, closed=False))); bevel(keel, 1.0, 2, 40)
    for s in (-1, 1):
        for i, y in enumerate(range(74, 126, 7)): patch(Tk, rnd([(y, -71), (y, -36), (y + 3.4, -36), (y + 3.4, -71)], 1.2), 1.0, 2.2, 'polymer', s, bev=.5, step=2.2, name='wellrib')
        for y, z in ((214, -14), (58, -12)): p, n = hit(Tk, y, z, s); lathe('pin', p - n, n, [(0, 4.6), (1.6, 4.6), (2.1, 4.0), (2.1, 3.2), (1.2, 2.9), (1.2, 0.4)], 'steel', 28, .15)
        stars(Tk, [(40, -28), (-44, -10), (176, -24), (-100, -10)], 2.4) if s < 0 else None
    fence = rnd([(20, -40), (20, -22), (30, -14), (54, -14), (54, -20), (34, -22), (27, -28), (27, -40)], 2.4); patch(Tk, fence, 3.0, 4, 'polymer', -1, bev=.9, step=2.4, name='fence'); patch(Tk, fence, 3.0, 4, 'polymer', 1, bev=.9, step=2.4, name='fence')
    p, n = hit(Tk, 100, -22); prism('catch', rnd([(70, -26), (74, -14), (118, -14), (124, -20), (112, -26), (88, -26)], 2.5), p.x + 1, p.x - 3.6, 'gunmetal', .8, 3, taper=.8); [box('cser', (p.x - 3.7, y, -20), (1.0, 1.3, 9), 'dark', .3, 1) for y in range(78, 112, 4)]; star((p.x - 3.4, 117, -19), (-1, 0, 0), 1.5)
    for s in (-1, 1): [box('mbs', (s * (hit(Tk, 46, -38, s)[0].x * s + 2.6), y, -38), (1.4, 1.3, 6), 'dark', .3, 1) for y in range(36, 58, 4)]
    lathe('selring', (-29.6, -30, -24), (-1, 0, 0), [(0, 9.6), (1.2, 9.6), (1.2, 8.4), (0, 8.4)], 'steel', 48, .15, 1, closed=True); box('sellev', (-34.4, -24, -17.6), (3.4, 20, 6), 'gunmetal', 1.4, 3, rot=(47, 0, 0)); [box('ls', (-36.1, -21 + i * 2.1, -14.6 + i * 2.2), (.9, 1, 5.4), 'dark', .25, 1, rot=(47, 0, 0)) for i in range(4)]
    Tgu = tree(get('guard'))
    for y in range(6, 34, 5):
        p, n, _, _ = Tgu.ray_cast(V_((0, y, -200)), V_((0, 0, 1)))
        if p is not None: box('gser', p, (11, 2.4, 1.8), 'polymer2', .7, 2, rot=(math.degrees(math.atan2(-n.y, -n.z)) * -1, 0, 0))
    # ---- grip: panels of raised diamonds, ribs down the back, a plug in the heel
    for s in (-1, 1):
        for r in range(11):
            for c in range(5):
                z = -66 - r * 8; y = -44 + (z + 50) * .357 + (c - 2) * 8.4 + (4.2 if r % 2 else 0); p, n = hit(Tg, y, z, s)
                if p is not None and abs(n.x) > .72: patch(Tg, [(y - 3.4, z), (y, z + 3.4), (y + 3.4, z), (y, z - 3.4)], .85, 2, 'rubber', s, bev=.45, step=4, name='dia')
    for sgn, z0, k, stp, w in ((1, -64, 11, 8.2, 14), (-1, -74, 9, 9, 12)):   # ribs down the back and the finger side
        for i in range(k):
            z = z0 - i * stp; o = V_((0, -40 + (z + 50) * .357 - sgn * 90, z)); p, n, _, _ = Tg.ray_cast(o, V_((0, sgn, 0)))
            if p is not None: box('brib', p, (w, 2.6, 4.6), 'rubber', 1.1, 3, rot=(-19.6, 0, 0))
    star((0, -80, -170.5), (0, 0, -1), 4)
    # ---- readout housing: seams, soft keys, a dial with knurling, vents with mesh behind
    seams(cowl, groove(Tc, rnd([(-20, -46), (-20, -2), (-14, 8), (14, 8), (20, -2), (20, -46)], 5), .9, .9, view='z'), *L(lambda s: groove(Tc, rnd([(-70, 54), (-58, 74), (-24, 76), (-6, 70), (4, 54)], 4), .9, .9, s))); bevel(cowl, .3, 2, 62)
    stars(Tc, [(-15.5, -42), (15.5, -42), (-15.5, -2), (15.5, -2)], 2.0, view='z'); stars(Tc, [(-62, 58), (-12, 60)], 2.0)
    for i, x in enumerate((-9, 0, 9)): p, n = hit(Tc, x, -36, view='z'); box('key', p + n * .6, (7, 7.6, 3), 'rubber', 1.2, 3); box('keym', p + n * 2.15, (2.6 if i != 1 else 1, .9, .5), 'paint' if i == 1 else 'steel', .15, 1); box('keyr', p, (8.6, 9.2, 1.2), 'black', .8, 2)
    p, n = hit(Tc, 0, -14, view='z'); box('grille', p - n * .1, (24, 22, 1), 'black', .4, 1)
    for i in range(8): p, n = hit(Tc, 0, -23.4 + i * 2.7, view='z'); box('gbar', p + n * .9, (23, 1.2, 1.6), 'gunmetal', .35, 1)
    [box('gside', (x, -14, hit(Tc, x, -14, view='z')[0].z + .7), (1.8, 23, 2.2), 'polymer', .6, 2) for x in (-12.4, 12.4)]
    p, n = hit(Tc, -40, 62, 1); knurl(p - n, n, 6.4, 6.4, 'gunmetal', 44); lathe('dcap', p + n * 5.4, n, [(0, 6.0), (1, 5.4), (1, 4.2), (.3, 3.8), (.3, .4)], 'steel', 32, .1); box('dmark', p + n * 6.5 + V_((0, 2.6, 0)), (.6, 3, .9), 'paint', .1, 1); lathe('dbase', p - n * 1.5, n, [(0, 8.4), (2, 8.4), (2.6, 7.6)], 'polymer', 36, .4, 2)
    ringprism('seal2', rrect(27.4, 16.4, 5, 5, 0, 62.6), rrect(25.8, 14.9, 4.4, 5, 0, 62.6), -76.8, -73.2, 'gunmetal', .4, 2)
    # ---- sight arms and hoop: ribs, adjusters, the projector block
    for s in (-1, 1):
        [star((s * 33.4, y, z), (s, 0, 0), 2.0) for y, z in ((10, 72.6), (34, 88), (57, 107.4))]; knurl((s * 33.4, 63, 116.6), (s, 0, 0), 5.4, 4.4, 'gunmetal', 36); lathe('kc', (s * 37.4, 63, 116.6), (s, 0, 0), [(0, 4.8), (.9, 4.2), (.9, 1.6), (.1, 1.4), (.1, .2)], 'steel', 28, .1)
    box('proj', (0, 47, 90.6), (17, 11, 7.4), 'polymer2', 1.4, 3); [star((x, 41.3, 90.8), (0, -1, 0), 1.4) for x in (-6, 6)]; lathe('projl', (0, 47.4, 93.2), (0, .2, 1), [(0, 3.3), (1.6, 3.3), (1.6, 2.5), (.8, 2.2), (.8, .2)], 'steel', 28, .1)
    Z = VK.SIGHT_Z; [box('hr', (x, 62, Z + 28.5), (2.2, 13, 1.1), 'gunmetal', .4, 2) for x in (-12, -8, -4, 0, 4, 8, 12)]
    # ---- barrel: gas block, flutes, crown nut, set screws in the brake
    b = lathe('gas', (0, 474, 6), (0, 1, 0), [(0, 15.5), (24, 15.5)], 'gunmetal', 48, 1.0, 2); box('gast', (0, 486, 22), (13, 22, 12), 'gunmetal', 1.6, 3); star((0, 480, 28), (0, 0, 1), 2.2); star((0, 492, 28), (0, 0, 1), 2.2); [star((s * 15.4, 486, 6), (s, 0, 0), 2) for s in (-1, 1)]; drop('barrel')
    R = [[(math.cos(a) * r, y, 6 + math.sin(a) * r) for a, r in ((2 * math.pi * k / 96, 11.5 - (d * max(0, math.cos(8 * 2 * math.pi * k / 96)) ** .5)) for k in range(96))] for y, d in ((452, 0), (500, 0), (504, 1.7), (526, 1.7), (530, 0), (560, 0))]; loft('barrel', R, 'dark', 0, 1, ang=34)
    lathe('nut', (0, 530, 6), (0, 1, 0), [(0, 14), (7, 14)], 'steel', 6, .9, 2); [star((math.cos(a) * 18.3, 612, 6 + math.sin(a) * 18.3), (math.cos(a), 0, math.sin(a)), 1.7) for a in (0, 1.57, 3.14)]
    for y in (616, 620, 624): lathe('ringcut', (0, y, 6), (0, 1, 0), [(0, 18.0), (.8, 18.75), (1.6, 18.0)], 'dark', 48)
    # ---- stock: latch, sling loop, cheek plate bolts, ribbed pad, pockets
    seams(stock, *L(lambda s: groove(Tst, [(-140, 30), (-190, 34), (-300, 39.5), (-336, 34), (-344, 4), (-344, -56), (-336, -84)], 1.0, 1.0, s, closed=False)), *L(lambda s: groove(Tst, [(-140, -8), (-196, -15), (-250, -38), (-296, -70)], 1.0, 1.0, s, closed=False)), *L(lambda s: groove(Tst, [(-150, 33), (-152, -8)], 1.4, 1.3, s, closed=False))); bevel(stock, .35, 2, 62)
    stars(Tst, [(-144, 22), (-144, 0), (-176, 24), (-176, -4), (-334, 24), (-335, -72)], 2.7)
    for s in (-1, 1): patch(Tst, rnd([(-222, 24), (-222, 34), (-296, 37), (-296, 27)], 3), 1.4, 3, 'polymer2', s, bev=.6, name='chk'); stars(Tst, [(-230, 29.4), (-288, 32)], 1.9, lift=1.4) if s < 0 else None
    p, n = hit(Tst, -166, 10); lathe('swiv', p - n, n, [(0, 8.6), (2.4, 8.6), (3, 8), (3, 5), (0.6, 4.6), (.6, .4)], 'gunmetal', 40, .25, 2); p, n = hit(Tst, -166, 10, 1); lathe('swiv', p - n, n, [(0, 8.6), (2.4, 8.6), (3, 8), (3, 5), (0.6, 4.6), (.6, .4)], 'gunmetal', 40, .25, 2)
    Tp = tree(*[o for o in parts['body'] if o.name.split('.')[0] == 'pad' and max(v.co.y for v in o.data.vertices) < -300])
    for i in range(16):
        z = 32 - i * 8.0; p, n, _, _ = Tp.ray_cast(V_((0, -500, z)), V_((0, 1, 0)))
        if p is not None: box('prib', p, (34, 2.6, 4.2), 'rubber', 1.1, 3, rot=(math.degrees(math.atan2(n.z, -n.y)) * -1, 0, 0))
    for s in (-1, 1): p, n = hit(Tst, -318, -84, s); p is not None and lathe('sling', p - n * 2, n, [(0, 6.4), (3.4, 6.4), (4.2, 5.6), (4.2, 3.4), (1, 3), (1, .3)], 'gunmetal', 36, .3, 2)
    # ---- magazine: pressed ribs, a catch, round counts; the charging knob gets its knurl
    M = tree(get('mag', 'mag'))
    for s in (-1, 1):
        for i in range(8): z = -100 - i * 13.4; k = max(0, i - 1) ** 1.35 * .95; a = 68 + k; patch(M, rnd([(a, z), (a, z + 6), (a + 27, z + 4), (a + 27, z - 2)], 1.6), 1.2, 2.4, 'polymer', s, bev=.6, step=2.6, part='mag', name='mrib')
    box('mcatch', (0, 148.6, -219), (13, 4, 9), 'gunmetal', 1, 2, 'mag', rot=(-12, 0, 0)); star((0, 112, -243), (0, 0, -1), 2.4, part='mag')
    knurl((-38, 140.4, 26.5), (-30, 3, 1), 9.0, 8, 'ceramic2', 40, 'handle'); lathe('hcap', (-55.6, 142.2, 27.1), (-30, 3, 1), [(0, 7.2), (1.4, 6.6), (1.4, 4), (.6, 3.6), (.6, .3)], 'steel', 32, .15, 1, 'handle')
    return sheets
