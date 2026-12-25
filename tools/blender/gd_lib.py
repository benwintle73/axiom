# Chapter 8 on top of chapter 2's room helpers, with its own sheet of cards. Run every gd_*.py as:
# node tools/dev/garden_dump.mjs /tmp/l8.json; /opt/bl/v/bin/python tools/blender/gd_x.py /tmp/l8.json   and again with LO=1 for phones
import si_lib as SL, in_kit as K, json, os, sys
import sg_lib_part as SP
from sg_lib_part import *
GR = LAY["grid"]; _H = np.array(GR["h"]).reshape(GR["nz"], GR["nx"])
def gy(x, z): u, v = np.clip(np.asarray(x, float) - GR["x0"], 0, GR["nx"] - 1.001), np.clip(np.asarray(z, float) - GR["z0"], 0, GR["nz"] - 1.001); i, j = u.astype(int), v.astype(int); f, g = u - i, v - j; return (_H[j, i] * (1 - f) + _H[j, i + 1] * f) * (1 - g) + (_H[j + 1, i] * (1 - f) + _H[j + 1, i + 1] * f) * g
def out(n, S):
    for M in S:  # what was put on after the baking is lit in full
        if hasattr(M, 'ao'):
            for m, q in M.parts.items(): k = sum(len(t[0]) for t in q); h = np.ravel(M.ao.get(m, np.zeros(0))); M.ao[m] = np.concatenate([h, np.ones(k - len(h))]) if len(h) < k else h
    write_glb(os.path.join(MODELS, f'gd_{n}.glb.bin'), S)
B = LAY['boxes']; TRIM = '#efece2'
def of(k, z=None): return [b for b in B if b['kind'] == k and (z is None or z[0] <= b['z'] <= z[1])]
def warm(M, side, plane, a, b, y0, y1, d, k=1.): r = K.ATLAS['signs']['c_warm']; m = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2); f = FACE[FC[side]]; M.quad(wp(side, plane, (a + b) / 2, (y0 + y1) / 2, d), b - a, y1 - y0, 'lamp', [m[0], m[1], m[0], m[1]], f, '#%02x%02x%02x' % tuple([int(255 * k)] * 3))
def gable(M, side, plane, a0, a1, y0, y1, mat, tint):  # triangle over an end wall; side: which side of a room the wall would be on (n looks south)
    n = 8 if not LO else 4; am = (a0 + a1) / 2; T_ = TILE.get(mat, 1.); V, U = [], []; sw_ = side in 'ns'; s = {'n': 1, 's': -1, 'w': -1, 'e': 1}[side]
    for i in range(n + 1): a = a0 + (a1 - a0) * i / n; h = (y1 - y0) * (1 - abs(a - am) / (a1 - am)); V += [((a, y, plane) if sw_ else (plane, y, a)) for y in (y0, y0 + h)]; U += [(a / T_, y0 / T_), (a / T_, (y0 + h) / T_)]
    F = [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] if s > 0 else [2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(n)]; M.add(V, F, mat, tint, uv=[[U[q] for q in f] for f in F])
def roof(M, x0, x1, z0, z1, ye, yr, ridge='z', over=.5, tint='#8a7464', mat='shake', barge=TRIM, t=.09, gut=True, bulge=.012):
    """saddle roof laid in a true surface of its own (shakes run down the slope), boards under the eaves, barge boards, gutters. ridge along z or x"""
    Q = Mesh('r'); W, L_ = ((x1 - x0) / 2, (z1 - z0) / 2) if ridge == 'z' else ((z1 - z0) / 2, (x1 - x0) / 2); k = (yr - ye) / W; X, Z = W + over, L_ + over * .8; sl = np.hypot(X, k * X); r_ = np.random.default_rng(int(abs(x0 * 7 + z0 * 3)) + 1); ph = r_.random(4) * 6; bump = lambda a, b: bulge * (np.sin(a * 9 + ph[0]) + np.sin(b * 7 + ph[1]) * .7)
    for s in (-1, 1):
        o = np.array([s * X, yr - k * X + t, s * Z]); u = np.array([0, 0, -s * 2 * Z]); v = np.array([-s * X, k * X, 0]); sheet(Q, o, u, v, mat, tint, .9, bump=bump); a = np.array([s * X, yr - k * X, 0]); up = np.array([s * k, 1, 0]) / np.hypot(k, 1)
        sheet(Q, (0, yr - .02, s * Z), (0, 0, -s * 2 * Z), (s * X, -k * X, 0), 'wood', '#e2dccb', 3)
        for q in (-1, 1): Q.strut((0, yr + t * .35 - .06, q * (Z + .015)), (s * (X + .01), yr - k * (X + .01) + t * .35 - .06, q * (Z + .015)), .035, .20, 'wood', barge)
        Q.b2((min(s * X, s * (X + .03)), yr - k * X - .12, -Z), (max(s * X, s * (X + .03)), yr - k * X + t + .005, Z), 'wood', barge, .004)
        if gut: n = 5; P = [(s * (X + .03 + .055 + .055 * np.cos(q)), yr - k * X + .02 + .055 * np.sin(q)) for q in np.linspace(np.pi, 2 * np.pi, n)]; V = [(x, y, z) for z in (-Z, Z) for x, y in P]; F = [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)]; Q.add(V, F + [f[::-1] for f in F], 'coat', '#8c9694', ang=70)
    n = max(2, int(Z * 2 / .45)); [Q.strut((0, yr + t + .012, -Z + i * 2 * Z / n), (0, yr + t + .012 + .012 * (i % 2), -Z + (i + 1) * 2 * Z / n + .03), .20, .05, mat, tint) for i in range(n if not LO else 1)] if not LO else Q.strut((0, yr + t + .01, -Z), (0, yr + t + .01, Z), .2, .05, mat, tint)
    M.merge(Q, ((x0 + x1) / 2, 0, (z0 + z1) / 2), 0 if ridge == 'z' else P2)
def win(M, side, plane, a, b, y0, y1, tint=TRIM, cols=2, rows=3, shut=None, lit=.5, box=None, arch=False, dark=False, curt='#e9e1cf', deep=.11, head=True):
    """a window in a solid house: a set-back pane with a curtain and a lit room behind it, sash bars, frame, sill, shutters, a flower box. side as for `wall`, i.e. n looks south"""
    P = lambda p, q, c, d, e0, e1, t=tint, m='coat', bv=.004: onwall(M, side, plane, p, q, c, d, e0, e1, m, t, bv if not LO else 0); w = .075
    f = FACE[FC[side]]; c = lambda d, y=(y0 + y1) / 2: wp(side, plane, (a + b) / 2, y, d)
    if dark: M.quad(c(.006), b - a, y1 - y0, 'coat', [0, 0, .1, .1], f, '#1b1f20')
    else: warm(M, side, plane, a, b, y0, y1, .006, lit); [curtain(M, side, plane, p, q, y0 + .02, y1 - .02, None, curt, max(2, int((q - p) * 9)), .035, .010) for p, q in ((a, a + (b - a) * .24), (b - (b - a) * .24, b))]; P(a, b, y0 + (y1 - y0) * .86, y1, .012, .03, curt, 'cloth', .01)
    M.quad(c(.058), b - a, y1 - y0, 'glass', [0, 0, 1, 1], f)
    P(a - w, a + .035, y0 - .02, y1 + .02, 0, deep); P(b - .035, b + w, y0 - .02, y1 + .02, 0, deep); P(a - w, b + w, y1 - .03, y1 + w, 0, deep + .002); head and P(a - w - .05, b + w + .05, y1 + w, y1 + w + .045, 0, deep + .05); P(a - w - .05, b + w + .05, y0 - .07, y0 + .02, 0, deep + .06, '#d9d4c6')
    ym = y0 + (y1 - y0) * .55; P(a, b, ym - .022, ym + .022, .045, .085)
    for i in range(1, cols): x = a + (b - a) * i / cols; P(x - .013, x + .013, y0, y1, .05, .078)
    for i in range(1, rows): y = y0 + (y1 - y0) * i / rows; abs(y - ym) > .08 and P(a, b, y - .011, y + .011, .05, .076)
    if shut:
        W = min(.5, (b - a) * .5)
        for p, q in ((a - w - W - .02, a - w - .02), (b + w + .02, b + w + W + .02)):
            P(p, q, y0 - .02, y1 + .02, .012, .042, shut); 
            if LO: continue
            for u, v in ((p, p + .055), (q - .055, q)): P(u, v, y0 - .02, y1 + .02, .04, .058, shut)
            for u in (y0 - .02, (y0 + y1) / 2 - .03, y1 - .04): P(p, q, u, u + .06, .04, .058, shut)
            n = int((y1 - y0) / .075)
            for i in range(n): y = y0 + .05 + i * (y1 - y0 - .08) / n; abs(y - (y0 + y1) / 2) > .05 and M.strut(wp(side, plane, p + .05, y, .05), wp(side, plane, q - .05, y, .05), .008, .05, 'coat', shut, up=np.array(AX[side][1]) * .7 + (0, .7, 0))
    if box: P(a - .06, b + .06, y0 - .30, y0 - .08, deep + .02, deep + .24, box, 'wood', .008); return [(np.array(wp(side, plane, p, y0 - .10, deep + .13)), FC[side]) for p in np.arange(a + .08, b, .19)]
    return []
def panelled(M, side, plane, a, b, h, tint, y0=0., glass=False, d=.05, light=.6, knob=1):  # shut front door in its frame
    P = lambda p, q, c, e, u, v, t=tint, m='coat', bv=.006: onwall(M, side, plane, p, q, c, e, u, v, m, t, bv if not LO else 0); P(a, b, y0, y0 + h, .0, d); w = b - a; g = .11; m_ = (a + b) / 2
    for p, q in ((a + g, m_ - g / 3), (m_ + g / 3, b - g)): P(p, q, y0 + .2, y0 + .95, d - .012, d + .016); (P(p, q, y0 + 1.1, y0 + h - .16, d - .012, d + .016) if not glass else None)
    if glass: warm(M, side, plane, a + g, b - g, y0 + 1.1, y0 + h - .14, d + .003, light); M.quad(wp(side, plane, m_, y0 + h / 2 + .48, d + .010), w - 2 * g, h - 1.24, 'glass', [0, 0, 1, 1], FACE[FC[side]]); P(m_ - .014, m_ + .014, y0 + 1.1, y0 + h - .14, d, d + .02)
    for p, q in ((a - .12, a), (b, b + .12)): P(p, q, y0, y0 + h + .02, 0, d + .05, TRIM)
    P(a - .12, b + .12, y0 + h, y0 + h + .13, 0, d + .05, TRIM); P(a - .18, b + .18, y0 + h + .13, y0 + h + .18, 0, d + .10, TRIM); k = b - .07 if knob > 0 else a + .07; c = np.array(wp(side, plane, k, y0 + 1.02, d + .05)); M.lathe([(.001, 0), (.022, .006), (.028, .02), (.02, .034), (.001, .04)], 12, 'steel', '#c9b27a', c, {'n': (P2, 0, 0), 's': (-P2, 0, 0), 'w': (0, 0, -P2), 'e': (0, 0, P2)}[side]); P(k - .025, k + .025, y0 + .92, y0 + 1.12, d, d + .012, '#b9a878', 'steel', .002)
def lap4(M, x0, x1, z0, z1, y0, y1, mat='stucco', tint='#e9e2d2', corners=None, step=1.6):  # four outer walls
    for side, pl, a, b in (('n', z1, x0, x1), ('s', z0, x0, x1), ('w', x1, z0, z1), ('e', x0, z0, z1)): wall(M, side, pl, a, b, y1, (), mat, tint, y0, 0, step, reveal=False)
    if corners: [M.b2((x - .09, y0, z - .09), (x + .09, y1, z + .09), 'coat', corners, .008) for x in (x0, x1) for z in (z0, z1)]
def globe(M, x, y, z, r=.17, k=1.): r_ = K.ATLAS['signs']['c_warm']; m = ((r_[0] + r_[2]) / 2, (r_[1] + r_[3]) / 2); n = 14 if not LO else 8; q = 7 if not LO else 5; V = [(x + r * np.sin(p) * np.cos(a), y - r * np.cos(p), z + r * np.sin(p) * np.sin(a)) for p in np.linspace(.12, np.pi - .12, q) for a in np.arange(n) * 6.2832 / n]; F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j][::-1] for i in range(q - 1) for j in range(n)]; M.add(np.array(V), F, 'globe', '#ffffff', uv=[[m] * 4] * len(F), ao=1.)
def slats(M, x0, x1, y, z0, z1, n, tint, along='x', t=.028, gap=.014):  # boards side by side
    for i in range(n): (M.b2((x0, y - t, z0 + (z1 - z0) * i / n + gap / 2), (x1, y, z0 + (z1 - z0) * (i + 1) / n - gap / 2), 'wood', tint, .005) if along == 'x' else M.b2((x0 + (x1 - x0) * i / n + gap / 2, y - t, z0), (x0 + (x1 - x0) * (i + 1) / n - gap / 2, y, z1), 'wood', tint, .005))
def bloom(M, p, s, cell, yaw=0, tilt=0., w=1., tint='#ffffff', ao=.95): c, r = cell % 4, cell // 4; R = Rm((tilt, yaw, 0)); return M.quad(np.array(p, float) + R @ np.array([0, s / 2, 0]), s * w, s, 'bloom', [c * .25 + .003, 1 - (r + 1) * .25 + .003, c * .25 + .247, 1 - r * .25 - .003], (tilt, yaw, 0), tint, ao=ao)
def flowers(M, pts, s=.34, cells=(12, 13, 15, 14)):  # what `win` gives back for a window box: a row of plants
    for i, (p, f) in enumerate(pts): k = cells[i % len(cells)]; y = FACE[f][1]; [bloom(M, p + (0, -.02, 0), s * rng.uniform(.85, 1.15), k, y + q + rng.normal(0, .2), .25) for q in ((0, 1.4) if not LO else (0,))]
def barrel(M, x, y, z, r=.24, h=.4, tint='#8a6848', cell=8, s=.8, n=3): M.lathe([(r * .82, 0), (r, h * .5), (r * .92, h), (r * .82, h), (r * .8, h - .06)], 16, 'wood', tint, (x, y, z)); M.cyl((x, y + h - .07, z), (x, y + h - .05, z), r * .8, 12, 'cloth', '#33261c'); [M.lathe([(r * q + .004, y_), (r * q + .008, y_ + .03)], 16, 'steel', '#4a4e4e', (x, y, z), capb=False, capt=False) for q, y_ in ((.9, h * .2), (.96, h * .74))]; a0 = rng.random() * 3; [bloom(M, (x, y + h - .08, z), s * rng.uniform(.9, 1.1), cell, a0 + i * np.pi / n) for i in range(n)]
