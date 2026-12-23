# Things that stand and lie in the streets. Every solid fills its box of layout.js. run: [LO=1] /opt/bl/v/bin/python tools/blender/city_props.py
from city_lib import *
L = []; HP = np.pi / 2; ST, ST2, BR, DK = '#f4f0e6', '#dcd6ca', '#6b5238', '#2b2d30'; CC = ['#d8d2c8', '#c4beb4', '#e4dfd4']
def new(n): m = Mesh(n); L.append(m); return m
def r(a, b): return a + (b - a) * rng.random()
def leafy(m, x0, x1, y, z, n, k=1., kinds=('shrub', 'flowers', 'sprig'), dz=.2):
    n = max(2, n if not LO else n // 2)
    for i in range(n): x = x0 + (x1 - x0) * (i + .5) / n + r(-.08, .08); m.card((x, y - .05, z + r(-dz, dz)), .62 * k * (1.4 if LO else 1), r(.5, .75) * k, str(rng.choice(kinds)), r(0, 6.28), r(-.25, .25), str(rng.choice(['#ffffff', '#e8f0d0', '#cfd8a8'])))
def slab(m, c, w, h, t, rot, mat='concrete', tint=None):  # torn plate
    n = 7; P = [(-w / 2, -h / 2), (w / 2 * r(.8, 1), -h / 2 * r(.8, 1))] + [(w / 2 - w * i / n + r(-.05, .05), h / 2 * r(.55, 1)) for i in range(n)] + [(-w / 2 * r(.8, 1), h / 2 * r(.6, 1))]; m.extrude(P, t, mat, tint or str(rng.choice(CC)), c, rot)
def rebar(m, p, d, n=4, s=.5):
    for i in range(n if not LO else max(1, n // 2)): a = np.array(p, float) + (r(-s, s), r(-.1, .1), r(-s, s) * .4); b = a + np.array(d, float) * r(.5, 1.2); m.tube([a, (a + b) / 2 + (r(-.08, .08), r(0, .1), r(-.08, .08)), b + (r(-.15, .15), -r(0, .2), r(-.15, .15))], .013, 5, 'char', '#a07860')
def heap(m, hx, hz, h, x0=0, z0=0, n=1.):  # a heap whose sides stand at the faces of its box
    m.box((x0, h * .36, z0), (hx * 1.7, h * .72, hz * 1.7), 'concrete', '#8f8a82', .2, (0, r(-.04, .04), 0))
    for s in (-1, 1):
        for ax, a, b in ((0, hx, hz), (1, hz, hx)):
            k = max(2, int(2 * a / 1.0 * n)); 
            for i in range(k):
                u_ = -a + (i + .5) * 2 * a / k + r(-.1, .1); w = 2 * a / k * r(.9, 1.35); hh = h * r(.55, .98); t = r(.12, .28); tilt = r(.06, .22); yaw = (0 if s > 0 else np.pi) if ax == 0 else s * HP; off = b - t / 2 - np.sin(tilt) * hh * .5; c = (x0 + u_, hh * .47, z0 + s * off) if ax == 0 else (x0 + s * off, hh * .47, z0 + u_)
                slab(m, c, w, hh, t, (-tilt, yaw + r(-.1, .1), r(-.3, .3)), 'stone' if rng.random() < .3 else 'concrete', ST if rng.random() < .3 else None)
    for i in range(int(5 * n)): w = r(.4, .9) * min(1, hx); slab(m, (x0 + r(-.6, .6) * hx, h * r(.68, .86), z0 + r(-.6, .6) * hz), w * 1.6, w, r(.1, .25), (HP + r(-.5, .5), r(0, 6), r(-.3, .3)))
    for i in range(int((14 if not LO else 5) * n)):
        s = r(.12, .4); e = rng.random() < .5; x = (rng.choice([-1, 1]) * hx * r(.9, 1.0) if e else r(-1, 1) * hx); z = (r(-1, 1) * hz if e else rng.choice([-1, 1]) * hz * r(.9, 1.0)); m.box((x0 + x, s * .35, z0 + z), (s, s * r(.5, .9), s * r(.6, 1.2)), 'concrete', str(rng.choice(CC)), .02, (r(-.4, .4), r(0, 6), r(-.4, .4)))
    for i in range(int(3 * n)): rebar(m, (x0 + r(-.7, .7) * hx, h * r(.5, .85), z0 + rng.choice([-1, 1]) * hz * .7), (r(-.5, .5), r(.2, .6), r(-.4, .4)), 3)
for i, (hx, hz, h) in enumerate([(1.2, 1.3, 1.3), (1.3, .9, 1.2), (3, 2.4, 3.2), (2.6, 2.4, 2.8)]): heap(new(f'rub{i}'), hx, hz, h)
# ---- barriers 1.5 x .3 x 1.05
m = new('bar0'); m.extrude([(-.30, 0), (.30, 0), (.30, .18), (.15, .42), (.12, 1.05), (-.12, 1.05), (-.15, .42), (-.30, .18)], 3.0, 'stone', ST2, (0, 0, 0), (0, HP, 0), .015); [m.b2((x - .16, -.01, -.31), (x + .16, .09, .31), 'rubber', b=0) for x in (-.8, .8)]
for s in (1, -1): m.quad((0, .74, s * .1375), 2.4, .22, 'decal', 'hazard', (-s * 0 - .045 * 1, 0 if s > 0 else np.pi, 0), off=.012)
m.sw((0, 1.055, 0), (2.7, .02, .05), 'amber')
m = new('bar1'); m.b2((-1.5, .16, -.045), (1.5, 1.05, .045), 'paint', '#e9ecea', .02)  # folding police panel
for x in (-1.45, -.5, .5, 1.45): m.b2((x - .04, 0, -.06), (x + .04, 1.03, .06), 'metal', DK, .01); m.b2((x - .05, 0, -.30), (x + .05, .06, .30), 'metal', DK, .015)
for s in (1, -1): m.quad((0, .80, s * .05), 2.6, .26, 'decal', 'hazard', (0, 0 if s > 0 else np.pi, 0), off=.004); m.b2((-1.36, .26, s * .05 - .006), (1.36, .30, s * .05 + .006), 'metal', '#8a9092', 0)
for x in (-1, 1): m.lathe([(.05, 1.05), (.055, 1.10), (.04, 1.16), (.001, 1.17)], 10, 'blink', at=(x, 0, 0), capb=False); 
r_ = ATLAS['signs']['c_amber']; m.parts['blink'] = [(P, N, np.tile([(r_[0] + r_[2]) / 2, (r_[1] + r_[3]) / 2], (3, 1)), C, c, a) for P, N, U, C, c, a in m.parts['blink']]
# ---- planters with trees
def tree(m, x, y, z, H=4.6, burnt=False, seed=1):
    global rng; keep = rng; tr = '#a89a86' if not burnt else '#5a5048'; p = np.array([x, y, z], float); tips = []
    def grow(p, d, L_, R, lev):
        n = 4; P = [p]; 
        for i in range(n): d = d + np.array([r(-.12, .12), .05, r(-.12, .12)]); d /= np.linalg.norm(d); P.append(P[-1] + d * L_ / n)
        k = Mesh('t'); k.tube(P, R, 7 if lev == 0 else 5, 'char' if burnt else 'concrete', tr, caps=False)
        for mm, q in k.parts.items():  # taper
            m.parts.setdefault(mm, []).extend(q)
        if lev == 2: tips.append((P[-1], d)); tips.append((P[2], d)); return
        c = 4 if lev == 0 else 3
        for i in range(c): a = r(0, 6.28) if lev else i * 6.28 / c + r(-.4, .4); q = P[-1] if i < 2 or lev else P[3]; e = d * .55 + np.array([np.cos(a), .55, np.sin(a)]) * .75; grow(q, e / np.linalg.norm(e), L_ * r(.5, .7), R * .52, lev + 1)
    grow(p, np.array([r(-.06, .06), 1., r(-.06, .06)]), H * .48, .085, 0)
    for q, d in tips:
        for i in range((4 if not LO else 2) if not burnt else 1): w = r(1.0, 1.5) * (1.25 if LO else 1); m.card(q + (r(-.25, .25), r(-.45, -.1), r(-.25, .25)), w, w, 'sprig_b' if burnt else str(rng.choice(['sprig', 'sprig2'])), r(0, 6.28), r(-.6, .6), str(rng.choice(['#ffffff', '#dfe8c0', '#f0e0b0'])), .85)
def planter(n, hx, hz, h=1.05, burnt=False, tr=True):
    m = new(n); a = .13
    for s in (-1, 1): m.b2((-hx, 0, s * hz - (a if s > 0 else 0)), (hx, h, s * hz + (0 if s > 0 else a)), 'stone', ST, .03); m.b2((s * hx - (a if s > 0 else 0), 0, -hz + a), (s * hx + (0 if s > 0 else a), h, hz - a), 'stone', ST, .03)
    m.b2((-hx + a, .5, -hz + a), (hx - a, h - .12, hz - a), 'char', '#6a4a34', 0); long = hx > hz; k = max(hx, hz)
    for s in (-1, 1): m.sw((0, .06, s * (hz + .004)) if long else (s * (hx + .004), .06, 0), (2 * k - .3, .02, .01) if long else (.01, .02, 2 * k - .3), 'warm')
    for i in range(int(k * 5)): t = -k + .3 + (2 * k - .6) * i / (k * 5 - 1); p = (t, h - .14, r(-.3, .3) * hz) if long else (r(-.3, .3) * hx, h - .14, t); [m.card(p, .75, r(.5, .8), ('sprig_b' if burnt else str(rng.choice(['shrub', 'flowers', 'flowers', 'grass']))), q + r(-.4, .4), r(-.2, .2), '#ffffff', .8) for q in ((0, 1.57) if not LO else (r(0, 3),))]
    if tr: tree(m, 0, h - .2, 0, 4.8, burnt)
planter('plant_t', .7, 1.6); planter('plant_b', .7, 1.6, burnt=True); planter('plant_w', 1.6, .7); planter('plant_l', .7, 1.8)
# ---- market stalls 1.5 x .8 x 1.15
def stall(n, col, goods):
    m = new(n); m.b2((-1.5, .92, -.8), (1.5, 1.0, .8), 'wood', '#f0d8b0', .015); m.b2((-1.46, .06, .72), (1.46, .92, .78), 'wood', '#e8c89c', .01); m.b2((-1.46, .06, -.78), (1.46, .92, -.72), 'wood', '#e8c89c', .01); [m.b2((s * 1.46 - .03, .06, -.74), (s * 1.46 + .03, .92, .74), 'wood', '#d8b080', .01) for s in (-1, 1)]
    for x in (-1.44, 1.44):
        for z in (-.74, .74): m.cyl((x, 0, z), (x, 2.5 if z > 0 else 2.75, z), .03, 8, 'metal', '#d0d2ce')
    for i in range(8): x0 = -1.7 + i * .425; V = [(x0, 2.82, -1.0), (x0 + .425, 2.82, -1.0), (x0, 2.42, 1.15), (x0 + .425, 2.42, 1.15), (x0, 2.20, 1.17), (x0 + .425, 2.20, 1.17)]; F = [[0, 2, 3, 1], [2, 4, 5, 3]]; m.add(V, F, 'fabric', col if i % 2 else '#f2ecdc'); m.add(V, [f[::-1] for f in F], 'fabric', '#8a8478')
    m.tube([(-1.44 + 2.88 * t, 2.40 - .12 * np.sin(np.pi * t * 3) ** 2, .8) for t in np.linspace(0, 1, 7 if LO else 19)], .008, 4, 'rubber')
    for i in range(7): m.sw((-1.3 + i * .43, 2.25, .8), (.05, .07, .05), 'warm', b=.02)
    for i in range(4):
        x = -1.1 + i * .74; m.b2((x - .34, 1.0, -.62), (x + .34, 1.03, .62), 'wood', '#c89868', 0); [m.b2((x - .34, 1.0, z - .012), (x + .34, 1.14, z + .012), 'wood', '#d8b080', 0) for z in (-.62, 0, .62)]
        if goods == 'fruit':
            c = ['#c8402c', '#e09a34', '#7fa040', '#d8c04c'][i]
            for a in range(3 if LO else 4):
                for b in range(5 if LO else 8): R = .072 if not LO else .085; q = [(R * np.sin(np.pi * t) + 1e-3, -R * np.cos(np.pi * t)) for t in np.linspace(0, 1, 4 if LO else 5)]; m.lathe(q, 5 if LO else 7, 'paint', c, (x - .27 + a * (.18 if not LO else .25) + r(-.01, .01), 1.09 + r(0, .035), -.54 + b * (.152 if not LO else .26)), capb=False, capt=False)
        else: [m.card((x + r(-.2, .2), 1.05, z), .5, .55, str(rng.choice(['flowers', 'flowers', 'shrub'])), q, r(-.15, .15)) for z in (-.4, 0, .4) for q in (0, 1.6)]
    return m
stall('stall0', '#b5483c', 'fruit'); stall('stall1', '#3f6656', 'flowers')
# ---- what people dropped
m = new('case'); m.b2((-.2, .05, -.13), (.2, .62, .13), 'paint', '#ffffff', .045); [m.b2((-.205, y, -.135), (.205, y + .02, .135), 'rubber', b=.0) for y in (.2, .42)]; [m.cyl((x, .60, -.10), (x, .98, -.10), .009, 5, 'chrome') for x in (-.1, .1)]; m.b2((-.12, .97, -.115), (.12, 1.0, -.085), 'rubber', b=.01); [m.cyl((x - .015, .03, z), (x + .015, .03, z), .03, 8, 'rubber') for x in (-.16, .16) for z in (-.1, .1)]
m = new('bag'); m.extrude([(-.22, 0), (.22, 0), (.25, .12), (.2, .30), (-.2, .30), (-.25, .12)], .16, 'fabric', '#ffffff', b=.03); m.tube([(-.12, .29, .03), (-.10, .46, .05), (.1, .46, .05), (.12, .29, .03)], .012, 5, 'fabric', '#ffffff')
m = new('pack'); m.box((0, .2, 0), (.32, .44, .2), 'fabric', '#ffffff', .07); m.box((0, .14, .12), (.24, .2, .09), 'fabric', '#dddddd', .035); [m.tube([(x, .38, -.1), (x * 1.2, .26, -.19), (x, .06, -.11)], .016, 5, 'fabric', '#999999') for x in (-.09, .09)]
m = new('paperbag'); m.b2((-.14, 0, -.09), (.14, .36, .09), 'fabric', '#d8b890', .01); [m.tube([(x, .35, z), (0, .50, z), (-x, .35, z)], .006, 4, 'fabric', '#f0e8d8') for x, z in ((.06, .08), (.06, -.08))]
m = new('pram')  # upright; street.js lays it on its side
bod = [(-.40, .0), (-.30, -.20), (.24, -.20), (.42, .02)]; m.extrude(bod, .42, 'fabric', '#7fa79e', (0, .78, 0), b=.02); m.b2((-.37, .77, -.18), (.38, .79, .18), 'fabric', '#f4efe4', 0)
for i in range(4 if LO else 7): a, b = np.pi / 2 + .1 + i * (1.5 / (4 if LO else 7)), np.pi / 2 + .1 + (i + 1) * (1.5 / (4 if LO else 7)); q = [(-.02 + .40 * np.cos(t), .80 + .40 * np.sin(t)) for t in (a, b)]; V = [(q[0][0], q[0][1], -.21), (q[0][0], q[0][1], .21), (q[1][0], q[1][1], .21), (q[1][0], q[1][1], -.21)]; m.add(V, [[0, 1, 2, 3], [3, 2, 1, 0]], 'fabric', '#6b938a'); [m.add([(-.02, .80, s), (q[0][0], q[0][1], s), (q[1][0], q[1][1], s)], [[0, 1, 2], [2, 1, 0]], 'fabric', '#6b938a') for s in (-.21, .21)]
for s in (-.2, .2):
    m.tube([(-.40, .16, s * 1.2), (.30, .60, s), (.62, 1.02, s)], .013, 6, 'metal', DK); m.tube([(.38, .13, s * 1.2), (-.2, .60, s)], .013, 6, 'metal', DK)
    for x, R in ((-.40, .16), (.38, .13)): m.lathe([(R - .03, -.018), (R, -.012), (R, .012), (R - .03, .018)], 14, 'rubber', at=(x, R, s * 1.2), rot=(HP, 0, 0)); m.lathe([(R - .035, -.006), (R - .035, .006)], 12, 'metal', '#c8caca', (x, R, s * 1.2), (HP, 0, 0))
m.cyl((.62, 1.02, -.2), (.62, 1.02, .2), .018, 8, 'fabric', '#5a4636')
m = new('bear'); [m.lathe([(R * np.sin(np.pi * t) + 1e-3, -R * np.cos(np.pi * t)) for t in np.linspace(0, 1, 7)], 10, 'fabric', c, p, capb=False, capt=False) for R, p, c in [(.09, (0, .09, 0), '#c89a6a'), (.07, (0, .225, .01), '#d0a474'), (.028, (-.055, .285, 0), '#c89a6a'), (.028, (.055, .285, 0), '#c89a6a'), (.036, (-.075, .02, .06), '#c89a6a'), (.036, (.075, .02, .06), '#c89a6a'), (.032, (-.09, .13, .03), '#c89a6a'), (.032, (.09, .13, .03), '#c89a6a'), (.03, (0, .21, .07), '#ecd8b8')]]
m = new('phone'); m.box((0, .008, 0), (.078, .012, .16), 'rubber', b=.004); m.quad((0, .0148, 0), .070, .148, 'lamp', 'phone', (-HP, 0, 0))
m = new('shoe'); m.extrude([(-.13, 0), (.13, 0), (.14, .035), (.05, .06), (-.03, .10), (-.12, .095)], .085, 'fabric', '#ffffff', b=.015); m.b2((-.135, 0, -.045), (.14, .022, .045), 'rubber', '#f8f8f8', .005)
m = new('brolly'); R = .5; n = 8; V = [(0, .12, 0)] + [(R * np.cos(i * 6.2832 / n), 0 + .0, R * np.sin(i * 6.2832 / n)) for i in range(n)]; F = [[0, (i + 1) % n + 1, i + 1] for i in range(n)]; m.add(V, F, 'fabric', '#c8643c', (0, .36, 0), (1.9, 0, 0)); m.add(V, [f[::-1] for f in F], 'fabric', '#8a4428', (0, .36, 0), (1.9, 0, 0)); m.cyl((0, .40, .12), (0, .12, -.62), .009, 5, 'chrome')
m = new('chair'); [m.cyl((x, 0, z), (x * .92, .45, z * .9), .013, 6, 'metal', BR) for x in (-.2, .2) for z in (-.2, .2)]; m.box((0, .46, 0), (.44, .03, .44), 'wood', '#e8c89c', .012); [m.cyl((x, .46, -.2), (x, .86, -.27), .013, 6, 'metal', BR) for x in (-.19, .19)]; m.box((0, .78, -.26), (.42, .16, .025), 'wood', '#e8c89c', .01, (-.15, 0, 0))
m = new('table'); m.lathe([(.38, 0), (.38, .025), (.36, .03)], 24, 'stone', ST, (0, .72, 0)); m.cyl((0, .02, 0), (0, .72, 0), .03, 8, 'metal', BR); m.lathe([(.24, 0), (.23, .02), (.04, .04)], 18, 'metal', BR)
for k in range(3):
    m = new(f'chunk{k}')
    for i in range(6 if not LO else 4): s = r(.08, .26); m.box((r(-.7, .7), s * .3, r(-.5, .5)), (s, s * r(.4, .8), s * r(.6, 1.3)), str(rng.choice(['concrete', 'stone'])), str(rng.choice(CC)), .012, (r(-.4, .4), r(0, 6), r(-.4, .4)))
# ---- street lamp head on a wall arm: local +z points away from the wall, head at the origin
m = new('lampwall'); m.b2((-.16, -.02, -.3), (.16, .06, .34), 'metal', '#cfd2cf', .02); m.b2((-.02, .02, -4.2), (.02, .09, -.1), 'metal', '#cfd2cf', .01)
m = new('bracket'); m.b2((-.14, -.3, -.02), (.14, .4, .05), 'metal', '#cfd2cf', .02)
# ---- barrier across a side street: 8 m, folded out of the ground, glass above
m = new('sidegate')
for x in np.arange(-4, 4.1, 2.): m.b2((x - .11, 0, -.12), (x + .11, 3.6, .12), 'metal', DK, .02); m.sw((x, 3.66, 0), (.16, .10, .16), 'red', 'blink', b=.02)
for i in range(4):
    x = -3 + i * 2; m.b2((x - .9, .08, -.05), (x + .9, 1.0, .05), 'paint', '#e4e6e2', .02); m.quad((x, .70, .055), 1.5, .2, 'decal', 'hazard'); m.pane((x, 2.25, 0), 1.8, 2.4, broken=(.12, .9, .4, .2)[i]); m.b2((x - .9, 1.0, -.03), (x + .9, 1.05, .03), 'metal', DK, 0); m.b2((x - .9, 3.45, -.03), (x + .9, 3.52, .03), 'metal', DK, 0)
# ---- wall screens
for n, w, h, rc in (('scr_tall', 3., 6., 'pz_tall'), ('scr_wide', 8., 3.5, 'pz_wide'), ('scr_band', 9.4, 1., 'pz_band'), ('scr_sq', 1.2, 1.2, 'pz_sq')): m = new(n); m.b2((-w / 2 - .08, -h / 2 - .08, -.16), (w / 2 + .08, h / 2 + .08, -.01), 'metal', DK, .03); m.quad((0, 0, .0), w, h, 'screen', rc); n == 'scr_tall' and m.quad((0, 0, -.175), w, h, 'screen', rc, (0, np.pi, 0))
if __name__ == '__main__':
    for m in L: m.bake(26, 1.0, 0. if m.name not in ('lampwall', 'bracket', 'scr_tall', 'scr_wide', 'scr_band', 'scr_sq') else None)
    write_glb(f'{MODELS}/city_props.glb.bin', L)
