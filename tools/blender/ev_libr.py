# The white hall: a floor of milk glass, walls of drawers, eight benches where fine arms have stopped in the air. And the short throat that leads in.
from ev_nkit import *
S = []; r = lines_(66)
def begin(n): M = Mesh(n); S.append(M); return M
X0, X1, Z0, Z1, H, W_ = 98., 142., -59.7, -16.3, 12., '#e9ecec'
B9 = [tuple(b[:2]) for b in LAY['BENCH9']]; Hz = LAY['HANDLE']['z']
# ================================================================ the throat: black at one end, white at the other
M = begin('throat'); n = 12
for i in range(n):
    za, zb = -3.9 - 12.4 * i / n, -3.9 - 12.4 * (i + 1) / n; t = i / (n - 1); c = '#%02x%02x%02x' % tuple(int(a + (b - a) * t ** .8) for a, b in ((0x4a, 0xe2), (0x4e, 0xe6), (0x54, 0xe7))); mt = 'worn' if i < 5 else 'hwall'
    for x0, x1, s in ((118.5, 118.5, 1), (121.5, 121.5, -1)): sheet(M, (x0, 0, zb) if s < 0 else (x0, 0, za), (0, 0, za - zb) if s < 0 else (0, 0, zb - za), (0, 2.8, 0), mt, c, .8)
    if s: q = M.parts[mt][-1]
    ceil(M, 118.5, 121.5, zb, za, 2.8, mt, c, .8); fl(M, 118.5, 121.5, zb, za, 0, 'fnames' if i < 5 else 'fland', c if i >= 5 else '#5c6066', .8)
    if i % 3 == 2: [M.b2((x - .05, 0, zb - .04), (x + .05, 2.8, zb + .04), 'steel', '#a4a9ac', .012) for x in (118.52, 121.48)]; M.b2((118.5, 2.72, zb - .04), (121.5, 2.8, zb + .04), 'steel', '#a4a9ac', .012)
q_ = M.parts
for m in ('worn', 'hwall'):  # walls look inwards, whatever way they were laid
    for i, t in enumerate(q_.get(m, [])):
        g = np.cross(t[0][1] - t[0][0], t[0][2] - t[0][0]); inw = np.array([120 - t[4][0] if abs(t[4][0] - 120) > 1.45 else 0, -1. if t[4][1] > 2.79 else 0, 0])
        if g @ inw < 0: q_[m][i] = (t[0][::-1], -t[1][::-1], t[2][::-1], *t[3:])
frame4(M, 118.4, 121.6, 0, 2.8, -16.34, .14, .05, 'coat', W_, .012); M.bake(16 if not LO else 8, 1.4, None, .3)
# ================================================================ the hall
M = begin('hall'); holes = dict(s=[(118.4, 121.6, 0, 2.8)], n=[(118.8, 121.2, 0, 2.5)], w=[], e=[])
fl(M, X0, X1, Z0, Z1, 0, 'flib', '#ffffff', 2.2)
for sd, pl, a, b in (('n', Z0, X0, X1), ('s', Z1, X0, X1), ('w', X0, Z0, Z1), ('e', X1, Z0, Z1)):
    wall(M, sd, pl, a, b, H, holes[sd], 'plaster', '#dfe3e3', 0, .1, 2.0, reveal=False); g = holes[sd]
    cw, ch, y0, rows = .55, .30, .34, 11; nn = int((b - a - 1.0) / cw); s0 = a + (b - a - nn * cw) / 2
    clear = lambda u: not any(h[0] - .45 < u < h[1] + .45 for h in g) and not (sd == 'w' and abs(u - Hz) < 1.35)
    if LO: cw, ch, rows = 1.1, .6, 5; nn = int((b - a - 1.0) / cw)
    seg = [(a, b)] if not g and sd != 'w' else [(a, (g[0][0] - .4) if g else Hz - 1.3), ((g[0][1] + .4) if g else Hz + 1.3, b)]
    for p, q in seg: onwall(M, sd, pl, p, q, 0, .24, 0, .30, 'coat', '#c9cdce', .012); onwall(M, sd, pl, p, q, .24, .24 + .04, 0, .345, 'coat', W_, .004); onwall(M, sd, pl, p, q, y0 + rows * ch + .02, y0 + rows * ch + .10, 0, .40, 'coat', W_, .012); onwall(M, sd, pl, p, q, .28, y0 + rows * ch + .02, 0, .272, 'coat', '#a4a9ab', 0)
    for i in range(nn):  # drawers, some standing open by a finger, a few empty
        u = s0 + cw * (i + .5)
        if not clear(u): continue
        for j in range(rows):
            y = y0 + ch * j; o = .30; k = r.random(); o += r.uniform(.05, .28) if k < .018 else 0
            if .018 < k < .026: continue
            onwall(M, sd, pl, u - cw / 2 + .012, u + cw / 2 - .012, y + .010, y + ch - .010, .10 if k < .018 else .272, o, 'coat', ('#e9ecec', '#e4e7e7', '#eceeee', '#dfe2e2')[int(r.integers(4))], 0)
            if not LO: onwall(M, sd, pl, u - .055, u + .055, y + .10, y + .115, o, o + .020, 'steel', '#c3c8ca', 0); M.quad(wp(sd, pl, u, y + .195, o + .0015), .13, .05, 'evprint', [(lambda t: t[0] + (t[2] - t[0]) * .0)(PR['tag%d' % ((i * 7 + j) % 12)]), *PR['tag%d' % ((i * 7 + j) % 12)][1:]], (0, dict(n=0, s=np.pi, w=P2, e=-P2)[sd], 0))
    top = y0 + rows * ch + .10
    for i in range(int((b - a) / 2.2) + 1):  # fins, floor of the shelf to the roof
        u = min(max(a + 2.2 * i, a + .06), b - .06); onwall(M, sd, pl, u - .05, u + .05, top, H, 0, .34, 'coat', W_, .008)
    for y in (6.4, 9.2): onwall(M, sd, pl, a, b, y, y + .07, 0, .30, 'coat', W_, .006)
    q = K.ATLAS['signs']['c_white']; mm = [(q[0] + q[2]) / 2, (q[1] + q[3]) / 2]
    for p, q2 in seg: L_ = q2 - p - .2; c_ = (p + q2) / 2; M.quad(wp(sd, pl, c_, top + .012, .20), L_ if sd in 'ns' else .05, .05 if sd in 'ns' else L_, 'lamp_lib', [mm[0], mm[1], mm[0], mm[1]], (-P2, 0, 0))
frame4(M, 118.4, 121.6, 0, 2.8, Z1 - .17, .34, .17, 'coat', W_, .012)
ceil(M, X0, X1, Z0, Z1, H, 'plaster', '#e2e6e6', 3.0)
for x in np.linspace(X0 + 4.4, X1 - 4.4, 9): M.b2((x - .16, H - .55, Z0), (x + .16, H, Z1), 'coat', W_, .012)
for z in np.linspace(Z0 + 4.34, Z1 - 4.34, 9): M.b2((X0, H - .42, z - .10), (X1, H, z + .10), 'coat', W_, .010)
for x, z in ((112.6, -34.6), (127.4, -43)):
    M.b2((x - .5, 0, z - .5), (x + .5, H, z + .5), 'plaster', '#e6e9e9', .03); M.b2((x - .53, 0, z - .53), (x + .53, .16, z + .53), 'steel', '#a4a9ac', .008); [M.b2((x - .506, y, z - .506), (x + .506, y + .014, z + .506), 'dark', '#5d6163', 0) for y in (3, 6, 9)]; M.b2((x + .5, 1.2, z - .13), (x + .53, 1.5, z + .13), 'steel', '#b9bec1', .006)
M.bake(12 if not LO else 7, 1.5, None, .36)
# ================================================================ the handle, what it is wired to, the eye in the roof, the drum
M = begin('fittings'); st, dk = '#b4babd', '#1b1d1f'
M.b2((98.0, .34, Hz - 1.0), (98.03, 2.9, Hz + 1.0), 'coat', '#d3d7d7', .01); M.b2((98.02, .80, Hz - .30), (98.20, 1.50, Hz + .30), 'steel', '#868c90', .02); M.b2((98.20, .86, Hz - .24), (98.215, 1.44, Hz + .24), 'steel', st, .003); [M.b2((98.212, .95, Hz + q * .070 - .014), (98.222, 1.42, Hz + q * .070 + .014), 'dark', dk, 0) for q in (-1, 1)]; [M.b2((98.21, 1.04, Hz + q * .115 - .020), (98.33, 1.26, Hz + q * .115 + .020), 'steel', '#8d9397', .008) for q in (-1, 1)]; bolts(M, [(98.215, y, Hz + q) for y in (.90, 1.40) for q in (-.20, .20)], (1, 0, 0), .014, .010)
[pipe(M, [(98.10, 1.5, Hz + q), (98.10, 2.95, Hz + q), (98.10, 11.2, Hz + q), (98.4, 11.35, Hz + q), (103, 11.35, Hz + q)], .028, '#a4a9ac', flange=2.2) for q in (-.12, .12)]; tray(M, (98.6, 11.30, Hz), (119.7, 11.30, Hz), .30, 4, 12, 3.2, 5, '#c9cdce')
M.b2((98.0, 2.40, Hz - .09), (98.10, 2.62, Hz + .09), 'steel', '#868c90', .012); M.sw((98.15, 2.51, Hz), (.10, .12, .10), 'red', 'lampE', b=.03); [M.tube([(98.10, 2.51 + .075 * np.cos(a), Hz + .065 * np.sin(a)), (98.215, 2.51 + .072 * np.cos(a), Hz + .062 * np.sin(a))], .004, 5, 'steel', st) for a in np.arange(6) * 1.047]
ax, ay, az = LAY['ANCHOR'][:3]; M.b2((ax - .24, 11.92, az - .24), (ax + .24, 12.0, az + .24), 'steel', '#9aa0a4', .012); bolts(M, [(ax + a, 11.92, az + b) for a in (-.18, .18) for b in (-.18, .18)], (0, -1, 0), .022, .018); M.cyl((ax, 11.92, az), (ax, ay + .16, az), .035, 14, 'steel', st, .004); M.tube([(ax + .11 * np.cos(t), ay + .05 + .11 * np.sin(t), az) for t in np.linspace(0, 6.283, 25)], .024, 10, 'steel', st, caps=False)
M.lathe([(.05, 0), (.075, .03), (.075, .10), (.055, .12), (.055, .16)], 20, 'steel', '#868c90', (ax + .62, 11.84, az)); M.tube(fillet([(ax + .62, 11.84, az), (ax + .62, 11.62, az), (ax + .56, 11.44, az + .02), (ax + .60, 11.36, az + .05)], .08, 5), .026, 10, 'dark', dk); [M.cyl((ax + .60 + .008 * a, 11.36, az + .05 + .008 * b), (ax + .60 + .02 * a, 11.27, az + .05 + .02 * b), .0045, 5, 'steel', '#c98a5a') for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1), (0, 0))]
scan(M, 'barrel_03', (138.6, 0, -20), (0, .7, 0), (1.42, 1.075, 1.42), 1400, None); dec(M, (138.6, 0, -20), 2.6, 2.4, 'blob', 'u', .4, .006, '#7a6a4a'); dec(M, (138.0, 0, -19.2), 1.1, .8, 'damp', 'u', 1.4, .007, '#4a3e2c'); scan(M, 'can_rusted', (138.45, 1.0, -19.8), (0, .5, 0), 1.3, 500)
M.bake(16 if not LO else 8, 1.2, 0, .34)
for i, (x, z) in enumerate(B9[:7]):  # hung lamps
    y = 4.40; mt = f'evn_lb{i}'; M.cyl((x, y + .20, z), (x, H, z), .005, 6, 'dark', dk); M.lathe([(.34, 0), (.345, .012), (.20, .085), (.06, .15), (.03, .20), (.012, .22)], 34, 'coat', '#e6e9e9', (x, y - .01, z), capb=False); q = K.ATLAS['signs']['c_cool']; m = [(q[0] + q[2]) / 2, (q[1] + q[3]) / 2]; M.add(np.array([(x + .315 * np.cos(t), y + .012, z + .315 * np.sin(t)) for t in np.arange(28) * .2244]), [list(range(28))], mt, '#ffffff', uv=[[m] * 28], ao=1.)
# ================================================================ benches
BIG = [('pliers', .185), ('screwdriver', .21), ('combination_wrench', .35), ('adjustable_wrench', .26), ('cross_pein_hammer', .30), ('ratchet_wrench', .25), ('screwdrivers_02', .27), ('tongue_groove_pliers', .24), ('wooden_spoon', .27), ('magnifying_glass_01', .27), ('pipe_wrench', .40), ('vintage_hand_drill', .49)]
TT = [load(n, 150 if not LO else 240) for n, _ in BIG]
def upright(P, N):  # tool along +z, its middle at 0
    e = P.reshape(-1, 3); a = int(np.argmax(np.ptp(e, axis=0))); c = (e.max(0) + e.min(0)) / 2; R_ = {0: Rm((0, -P2, 0)), 1: Rm((P2, 0, 0)), 2: np.eye(3)}[a]; return (P - c) @ R_.T, N @ R_.T
TT = [upright(P, N) for P, N, U in TT]; TN = ['#dfe3e6', '#c4cacd', '#aab0b4', '#e8e2d2', '#5c6267']
def bristle(Q, p, d, k):  # simple small things: hooks, brushes, needles, tongs, cups
    d = np.array(d, float); d /= np.linalg.norm(d); u = np.cross(d, (.2, 1, .3)); u /= np.linalg.norm(u); v = np.cross(d, u); p = np.array(p)
    if k == 0: Q.cyl(p, p + d * .12, .004, 5, 'steel', TN[0], 0, .0008)
    elif k == 1: Q.tube([p, p + d * .08, p + d * .10 + u * .014, p + d * .085 + u * .028], .0032, 5, 'steel', TN[1])
    elif k == 2: Q.cyl(p, p + d * .07, .0045, 6, 'wood', '#c9a878'); Q.cyl(p + d * .07, p + d * .11, .006, 6, 'cloth', '#4a3a2c', 0, .003)
    elif k == 3: [Q.tube([p, p + d * .05 + u * s * .012, p + d * .11 + u * s * .002], .0026, 4, 'steel', TN[0]) for s in (-1, 1)]
    elif k == 4: Q.cyl(p, p + d * .03, .003, 5, 'steel', TN[1]); Q.cyl(p + d * .03, p + d * .05, .013, 9, 'steel', TN[0], .002, .009)
    else: Q.cyl(p, p + d * .055, .008, 7, 'dark', ('#8d2f1e', '#2b4a6a', '#d0a030', '#2c2f33')[int(r.integers(4))], .002); Q.cyl(p + d * .055, p + d * .115, .0028, 5, 'steel', TN[0])
WORK = [('alarm_clock_01', 2.2, 3000, P2 * 0), ('industrial_microscope', 1.15, 3600, .4), ('circuit_board', 1.5, 3800, 0), ('drill_press_01', 1.0, 4600, np.pi), ('boombox', 1.0, 3200, .15), ('desk_lamp_arm_01', .85, 3400, 1.2), ('ceramic_vase_01', 1.15, 1600, 0), ('vintage_electric_kettle', 1.1, 2800, .5)]
for i, (x, z) in enumerate(B9):
    M = begin(f'bench{i}'); h = 1.0; HX, HZ = 2.5, .8; M.b2((x - HX, h - .055, z - HZ), (x + HX, h, z + HZ), 'lacq', '#eceeee', .012); M.b2((x - HX + .05, h - .13, z - HZ + .05), (x + HX - .05, h - .055, z + HZ - .05), 'steel', '#c3c8ca', .006); [M.b2((x + a - .035, 0, z + b - .035), (x + a + .035, h - .13, z + b + .035), 'coat', W_, .010) for a in (-HX + .10, 0, HX - .10) for b in (-HZ + .10, HZ - .10)]; [M.cyl((x + a, 0, z + b), (x + a, .03, z + b), .05, 14, 'steel', '#9aa0a4', .004) for a in (-HX + .10, 0, HX - .10) for b in (-HZ + .10, HZ - .10)]
    M.b2((x - HX + .12, .30, z - HZ + .12), (x + HX - .12, .325, z + HZ - .12), 'coat', '#d6dadb', .004); [crate(M, x - 1.9 + j * .95, .325, z + r.uniform(-.2, .2), .66, .22, .5, r.normal(0, .04), ('#dfe2e2', '#c9cdce', '#e8e0cc')[int(r.integers(3))]) for j in range(5) if r.random() < .8]
    # a rail on two posts over the bench; the fine arms hang and rise from it
    for a in (-2.3, 2.3): M.cyl((x + a, h, z - .62), (x + a, h + 1.18, z - .62), .016, 12, 'steel', '#d3d8da'); M.cyl((x + a, h, z - .62), (x + a, h + .02, z - .62), .04, 16, 'steel', '#b4babd', .003)
    for y in (h + .42, h + .80, h + 1.17): M.cyl((x - 2.36, y, z - .62), (x + 2.36, y, z - .62), .013, 10, 'steel', '#d3d8da')
    nm, s_, tr, yw = WORK[i]; scan(M, nm, (x + (.0, .2, -.1, .1, 0, .1, 0, -.2)[i], h, z + .16), (0, yw, 0), s_, tr, tint='#ffffff', mid=True); core = np.array([x, h + .22, z + .16])
    arms = 58 if not LO else 12
    for a in range(arms):
        u = -2.25 + 4.5 * (a + r.uniform(.2, .8)) / arms; y = (h + .42, h + .80, h + 1.17)[a % 3]; b = np.array([x + u, y, z - .62]); near = r.random() < .55; e = core + r.normal(0, 1, 3) * (.34, .16, .20) + (0, .30, 0) if near else np.array([x + u * .92 + r.normal(0, .15), h + r.uniform(.16, .95), z + r.uniform(-.35, .52)]); e[1] = max(e[1], h + .12); e[2] = min(e[2], z + .74)
        k1 = b + (e - b) * .38 + np.array([r.normal(0, .06), r.uniform(.12, .34), 0]); k2 = b + (e - b) * .80 + np.array([r.normal(0, .05), r.uniform(.10, .26), 0]); L_ = [b, k1, k2, e]
        for p, q, w in zip(L_[:-1], L_[1:], (.0085, .0065, .0045)): M.cyl(p, q, w, 5, 'steel', '#e4e8ea', 0, w * .8)
        for p, w in ((b, .020), (k1, .015), (k2, .012)): c = np.cross(e - b, (0, 1, 0)); c /= np.linalg.norm(c) + 1e-6; M.cyl(p - c * w, p + c * w, w, 7, 'dark' if w < .02 else 'steel', '#2b2e31' if w < .02 else '#c3c8ca', .002)
        d = (core - e) if near else np.array([r.normal(0, .3), -1, r.normal(0, .3)]); d /= np.linalg.norm(d); yaw, pit = np.arctan2(d[0], d[2]), -np.arcsin(np.clip(d[1], -1, 1))
        if a % 5 < 2: t = int(r.integers(len(TT))); P, N = TT[t]; R_ = Rm((pit, yaw, r.uniform(0, 6))) * r.uniform(.55, .8); raw(M, 'steel' if t != 8 else 'wood', P @ R_.T + e + d * .10, N @ R_.T / np.cbrt(np.linalg.det(R_)), np.zeros((len(P), 3, 2)), np.tile(np.sqrt(srgb(TN[int(r.integers(4))] if t != 8 else '#c9a878')), (len(P), 1)))
        else: bristle(M, e, d, int(r.integers(6))); LO or [bristle(M, e, d + r.normal(0, .5, 3), int(r.integers(6))) for _ in range(1)]
    for a in range(150 if not LO else 24):  # what stands on the top in rows, sorted by size
        row, col = divmod(a, 50 if not LO else 12); xx = x - 2.3 + col * 4.6 / (49 if not LO else 11); zz = z + .70 - row * .055 if row < 2 else z - .70; 
        if abs(xx - x) < .5 and row < 2 and i == 7: continue
        bristle(M, (xx, h + .002, zz), (r.normal(0, .02), 1, r.normal(0, .02)), (0, 5, 2)[row % 3] if col % 9 else 4)
    M.b2((x - 2.36, h, z + .62), (x + 2.36, h + .018, z + .73), 'coat', '#d6dadb', .004)
    if i == 7: pr(M, (x + .02, h + .098, z + .640), .30, 'card', (-.35, 0, 0)); M.b2((x - .16, h, z + .55), (x + .16, h + .012, z + .66), 'wood', '#a07a50', .003)
    M.bake(9 if not LO else 5, .7, 0, .40)
out('libr', S)
