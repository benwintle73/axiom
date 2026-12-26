"""House B of the suburb, realistic: ridge along the street, two dormers, half a porch beside a room that comes forward. Measures are those of B() in sb_houses.py.
B1: narrow lap boards below, board and batten in the gables, turned posts, a few panels above the dormers. B2: cedar shingles all over, a boarded railing, a limb through the roof.
run: /opt/bl/v/bin/python tools/blender/ue_home_b.py B1     -> $HOMES_WORK/B1.pkl (then ue_home_out.py)"""
from ue_home_build import *
W, D, DP, H, RISE, FL, CE = 9, 11, 1.7, 4.3, 3.7, .5, 2.8; K_ = RISE / (D / 2); OV, FR = .42, .3; E = D / 2 + OV; YE = H - OV * K_ + .16; YR = H + RISE + .16; SL = np.hypot(E, YR - YE); LR = W + 2 * FR; OVS = OV * SL / E; BX = 5.7  # BX: where the porch ends and the front room begins
GW = [(D / 2 - 1.5, H + .5, D / 2 - .4, H + 1.7), (D / 2 + .4, H + .5, D / 2 + 1.5, H + 1.7)]
WINS = dict(p=[(.7, 1.1, 2.9, 2.45)], f=[(6.5, 1.0, 8.4, 2.4)], r=[(1.4, 1.1, 2.8, 2.4), (5, 1.1, 6.2, 2.4), (8, 1.4, 8.9, 2.4)] + GW, l=[(3, 1.1, 4.4, 2.4), (6.8, 1.1, 8.2, 2.4)] + GW, b=[(.9, 1.0, 3.1, 2.5), (6.4, 1.2, 7.8, 2.4)])
DOOR = (3.8, 4.8, FL, FL + 2.1); BACK = (4.1, 5.2, .42, 2.55); GATE = (3.6, 4.9); DOORS = [('p', DOOR), ('b', BACK)]; PORCH = (0, BX); OPEN = (True, False); AXIS = 'x'; DORM = (-2.2, 2.2); DW, DH, DZ, DY = 1.7, 1.35, D / 2 - 1.15, H + .75; CH = (3.1, -1.2)
F = frames(W, D, DP); F['q'] = Frame((-W / 2 + BX, 0, D / 2 - DP), (0, 0, 1), name='q')
OPT = dict(
 B1=dict(seed=37, north=1, tint='#b5c5cf', door='#c08a2e', at=dict(a2=('3', '#bcd2c4'), c1=('7', '#b5c5cf'), e1=('11', '#e8d0a8')), moss={1: 1700, -1: 1700}, lap=.105, wall='lap', gables='battens', solar=True, sash=dict(bars=1), porch=dict(post='round', rail='bars', skirt='boards'), eaves=False,
  mats=dict(shingle=dict(tint='#4c4f52'), deck=dict(tint='#8a8f8c'), trim=dict(tint='#e4e3dd'), ceilpaint=dict(tint='#a9bcc4')),
  gone={('b', 0): [(12, 14, 6.0, 9)], ('r', 0): [(3, 4, 8.5, 11), (22, 23, 5, 8)]}, loose={('l', 0): [(9, 5.5, .017, 1)], ('f', 0): [(30, 2.5, .02, 1)], ('b', 0): [(20, 2.6, .03, -1)], ('r', 0): [(27, 8.6, .04, 1)]},
  holes={1: [(1.1, 1.2, .38, .2), (4.9, 3.0, .3, .16), (8.9, 3.4, .22, .14)], -1: [(6.4, 2.6, .6, .36), (2.2, 5.0, .3, .16)]}, bent=5.2, broken={('f', 0): {'top': [None, None, (.9, .2, 'crack')], 'low': [None, (.55, .62), (.12, .4, 'crack')]}}, board={('l', 0): 3}, torn={('r', 0): .5}, ajar={('r', 1): .19}, bare=[('f', 0), ('l', 0), ('r', 3), ('l', 2), ('b', 0)],
  hang=dict(p=['curtain:.2:.26+sheer'], f=['fallen'], r=['blind:.6:22', 'sheer', '', 'curtain', 'shut'], l=['', 'curtain:.4:.1', 'blind:1:35', 'curtain+sheer'], b=['curtain:.14:.2', 'blind:.4:15']), dorm=('blind:.55:20', 'curtain'), miss=((9, 10), (4,))))
def main_y(z): return YR - abs(z) * K_
def roof_y(x, z): return main_y(z)
def wall_top(w, a): return H + RISE - abs(a - D / 2) * K_ - .45 if w in 'rl' else CE - .1 if w in 'pq' else H - .42
def skip_roof(x, z, name):
    if abs(x - CH[0]) < .55 and abs(z - CH[1]) < .55: return True
    return any(abs(x - q) < 1.3 and 1.1 < z < 4.85 and not (abs(x - q) < .85 and 2.75 - abs(x - q) * 0 + abs(x - q) * 1.1 < z < 4.5) for q in DORM)
def skip_wall(w, a, b): return w == 'q' and a > DP - .1 or w == 'p' and a > BX - .05
def numbers(name): return {n: (lambda s: (number(s, F['p'], (DOOR[0] + DOOR[1]) / 2, DOOR[3] + .066, n), weather(s, F))[1])(Bag(5)) for n, _ in OPT[name]['at'].values()}
def build(name):
    o = OPT[name]; s = Bag(o['seed']); rng = s.rng; no = o['north']; g = gab(D, H, RISE); e_ = o['lap']; C = .098; zi = D / 2 - DP
    def boards(w, i, b0, b1, a0, a1, holes, **k):
        if o['wall'] == 'shakes': shakes(s, F[w], b0, b1, a0, a1, holes, **k)
        else: siding(s, F[w], b0, b1, a0, a1, holes, e=e_, gone=o['gone'].get((w, i), ()), loose=o['loose'].get((w, i), ()), **k)
    dh = lambda d: (d[0] - .055, d[2] - .1, d[1] + .055, d[3] + .055); sheath = lambda k, *q: s.sheet(F[k], *q[:4], -.0125, 'sheath', .6, q[4]); hole = lambda d: (d[0], 0, d[1], d[3])
    # ---- walls
    sheath('p', 0, BX, FL - .1, CE, WINS['p'] + [hole(DOOR)]); boards('p', 0, FL + .10, CE - .10, .02, BX - .02, [wide(q) for q in WINS['p']] + [dh(DOOR)]); sheath('q', 0, DP, FL - .1, CE, ()); boards('q', 0, FL + .01, CE - .02, .02, DP - .10, ())
    sheath('f', BX, W, .44, H, WINS['f']); sheath('f', 0, BX, CE - .06, H, ()); m = .53 + round((CE + .06 - .53) / e_) * e_; boards('f', 0, .53, m, BX + C, W - C, [wide(q) for q in WINS['f']]); boards('f', 1, m, H - .05, C, W - C, [])
    sheath('b', 0, W, .44, H, WINS['b'] + [hole(BACK)]); boards('b', 0, .53, H - .05, C, W - C, [wide(q) for q in WINS['b']] + [dh(BACK)])
    sheath('r', 0, D, .44, H, WINS['r'][:3]); boards('r', 0, .53, H - .09, C, D - C, [wide(q) for q in WINS['r'][:3]]); sheath('l', 0, D - DP, .44, CE, WINS['l'][:2]); sheath('l', 0, D, CE - .06, H, ()); boards('l', 0, .53, m, C, D - DP - C, [wide(q) for q in WINS['l'][:2]]); boards('l', 1, m, H - .09, C, D - C, [])
    for w in 'rl':
        gable_skin(s, F[w], D, H, RISE, GW); hs = [wide(q) for q in GW]
        if o['gables'] == 'battens': battens(s, F[w], H + .06, H + RISE, 0, D, hs, top=lambda a: H + RISE + .10 - abs(a - D / 2) * K_)
        else: boards(w, 2, H + .06, H + RISE - .02, 0, D, hs, ends=lambda b: (g(b)[0] - .10, g(b)[1] + .10))
        belt(s, F, w, -T, D + T, H)
    for w, a, y0, y1, c in (('f', 0, 2.70, H - .05, 0), ('f', W - .11, .5, H - .05, 1), ('f', BX, .5, CE + .08, 0), ('q', DP - .10, FL, CE, 0), ('p', 0, FL, CE, 0), ('p', BX - .09, FL, CE, 0), ('b', 0, .5, H - .05, 0), ('b', W - .11, .5, H - .05, 1), ('r', 0, .5, H, 0), ('r', D - .11, .5, H, 0), ('l', 0, .5, H, 0), ('l', D - .11, 2.70, H, 0), ('l', D - DP - .11, .5, CE + .08, 0)): corner(s, F, w, a, a + (.10 if w == 'q' else .09 if w == 'p' else .11), y0, y1, T if w in 'fb' else 0, T if c else 0)
    for w, a0, a1 in (('b', -T, BACK[0] - .11), ('b', BACK[1] + .11, W + T), ('r', -T, D + T), ('l', -T, D - DP + .01), ('f', BX - T, W + T)): plate(s, F, w, a0, a1)
    k = KB; s.box(F['p'], .09, DOOR[0] - .11, FL, FL + .105, -.012, .018, 'trim', wall='p', dmg=.25, **k); s.box(F['p'], DOOR[1] + .11, BX - .09, FL, FL + .105, -.012, .018, 'trim', wall='p', dmg=.25, **k); s.box(F['p'], .02, BX - .02, CE - .11, CE, -.012, .016, 'trim', wall='p', **k)
    for w in 'fb': s.box(F[w], -T, W + T, H - .16, H - .02, -.012, .0185, 'trim', wall=w, **k)  # frieze under the eave
    foundation(s, F, 'r', 0, D, [1.8, 4.6, 8.4], 8.4); foundation(s, F, 'b', 0, W, [1.9, 7.2]); foundation(s, F, 'l', 0, D - DP, [1.4, 5.4]); foundation(s, F, 'f', BX, W, [7.4]); conc(s, F['q'], 0, DP, -.25, FL - .02, -.2, -.02)
    dk = porch(s, F, W, D, DP, 0, BX, *GATE, FL, CE, 4.3, open_=OPEN, st=o['porch'], miss=o['miss'])
    # ---- windows and doors
    for w in 'pfrlb':
        for i, q in enumerate(WINS[w]): z = (w, i); sh = dict(o['sash']); sh['bars'] = 2 if q[2] - q[0] > 1.7 else sh['bars']; window(s, F[w], *q, hang=o['hang'][w][i], scr=z not in o['bare'], torn=o['torn'].get(z, 0), broken=o['broken'].get(z), open_=o['ajar'].get(z, 0), board=o['board'].get(z, 0), sillrun=.5 if w == 'p' else 1.1, **sh)
    door(s, F['p'], *DOOR); door(s, F['b'], *BACK, wall='b'); s.box(F['b'], BACK[0] - .12, BACK[1] + .12, -.1, .40, -.18, .012, 'concrete'); doormat(s, -W / 2 + 4.3, zi + .40, FL, 6)
    lamp(s, F['p'], 5.12, 2.25); mailbox(s, F['p'], 3.35, 1.12); bell(s, F['p'], 4.95, 1.50); leaves(s, dk, .2, BX - .2, .1, DP - .08, 0, 120, 1.); leaves(s, dk, 5.0, BX - .06, .7, DP - .05, 0, 90, .6); leaves(s, dk, .15, 1.0, .8, DP - .05, 0, 40, .6)
    sd = 'r' if no > 0 else 'l'; mx = 3.9 if sd == 'r' else 5.4; meter(s, F[sd], mx, 1.55, H + .75); gasmeter(s, F[sd], 7.1 if sd == 'r' else 2.0, .64); tap(s, F['f'], 8.72, .78); dryervent(s, F['b'], 3.72, 1.2); s.tube('dark', F['b']([5.75, 5.75, 5.8, 6.1], [H - .1, 2.9, 2.8, 2.6], [.02, .02, .02, -.03]), .0042, 6)
    # ---- roof
    sagf = sagging(LR, SL, 31 + o['seed'], .9); R = {1: Frame((-LR / 2, YE, E), (1, 0, 0), (0, YR - YE, -E)), -1: Frame((LR / 2, YE, -E), (-1, 0, 0), (0, YR - YE, E))}; along = lambda sg, x: x + LR / 2 if sg > 0 else LR / 2 - x; bz = lambda z: (E - abs(z)) / E * SL; ca, cb = along(-1, CH[0]), bz(CH[1]); G = {}
    de = DW / 2 + .22; dr = .62 * de / (DW / 2); dye = DY + DH - .1; dep = DZ - (YR - (dye + dr)) / K_ + .06
    def under(a, b): P = R[1](a, b, 0.); return any(abs(P[0] - q) < DW / 2 - .01 and P[2] < DZ - .01 and P[1] < dye + dr * (1 - abs(P[0] - q) / de) - .06 for q in DORM)
    for sg in (1, -1): ex = under if sg > 0 else (lambda a, b: abs(a - ca) < .36 and abs(b - cb) < .36 * SL / E); G[sg] = lost(o['holes'][sg], ex); slope(s, R[sg], LR, SL, sagf, o['holes'][sg], G[sg], 'n' if sg == 1 else 's', cut=under if sg > 0 else None); eaves(s, R[sg], LR, SL, OVS, FR, open_=o['eaves'])
    ridge(s, (0, 0, 0), (1, 0, 0), (0, 0, 1), LR, K_, lambda x: YR + float(sagf(np.array([LR / 2 + x]), np.array([SL]))[0]) * .5)
    for q, hg in zip(DORM, o['dorm']): dormer(s, q, DZ, DY, DW, DH, dep, main_y, K_, (lambda s, F_, b0, b1, a0, a1, h, ends=None: shakes(s, F_, b0, b1, a0, a1, h, ends=ends) if o['wall'] == 'shakes' or o['gables'] == 'shakes' else siding(s, F_, b0, b1, a0, a1, h, ends=ends, e=e_, nails=False)), dict(bars=1), hg, o['seed'] + 30)
    chimney(s, *CH, 6.8, 9.2, roof=roof_y); s.runs.append((R[-1], ca - .40, ca + .40, cb - .45, 2.8, .85))
    if o['solar']: b1, b2 = bz(DZ - dep) + .10, SL - .22; solar(s, R[1], 1.1, LR - 1.1, b1, b2, 5, 1, bad={(4, 0): -1.8}, off=.10); s.tube('steel', R[1]([LR - 1.15, LR - .9, LR - .9], [b1 + .1, b1 + .1, .05], [.05, .03, .03]), .0125, 8, zone='roof')
    for z, x, r_, h_ in ((-3.6, -1.6, .040, .34), (-2.2, 1.0, .030, .28)): pipevent(s, (x, roof_y(x, z), z), r_, h_, n=R[-1].n); s.runs.append((R[-1], along(-1, x) - .10, along(-1, x) + .10, bz(z) - .16, 1.6, .8))
    for x in (-2.9, -.4): boxvent(s, R[-1], along(-1, x), SL - .75); s.runs.append((R[-1], along(-1, x) - .15, along(-1, x) + .15, SL - .95, 2.3, .8))
    for q in DORM: [s.runs.append((R[1], along(1, q + e * (DW / 2 + .08)) - .10, along(1, q + e * (DW / 2 + .08)) + .10, bz(DZ) - .02, 1.1, .7)) for e in (1, -1)]
    bad = lambda t: -.10 * np.exp(-np.abs(t - o['bent']) / .7) + .012 * np.sin(t * 1.6); mild = lambda t: .010 * np.sin(t * 1.1) - .014 * np.sin(np.pi * t / LR)
    for sg in (1, -1): raingutter(s, R[sg], LR, bad if sg > 0 else mild)
    drop(s, R[1], F, 'f', 8.86, OV, YE, straps=(3.2, 1.6)); drop(s, R[-1], F, 'b', .16, OV, YE, straps=(3.2, 1.6))
    s.streaks += [('f', 0, 9, 4.2, 1.2, .5), ('b', 0, 9, 4.2, 1.8, .45), ('r', 0, .7, 4.4, 2.4, .5), ('l', 10.2, 11, 4.4, 1.6, .5), ('r', 0, D, H - .1, .5, .3), ('l', 0, D, H - .1, .5, .3), ('b', .1, 1.0, 4.2, 3., .5)]
    n = int(round((SL - .012) / .143)); [mossy(s, R[sg], LR, SL, n, (SL - .012) / n, o['moss'][sg], G[sg], sagf, 41 + o['seed'], 0) for sg in (1, -1)]
    # ---- inside
    y0, y1, u0, u1 = FL + .02, 2.72, H - .12, H + 2.05; I, J, Z = W / 2 - .16, D / 2 - .16, zi - .16; za, zb = .75, .65; s.zone = 'in'; wn = {k_: [world(k_, q, W, D) for q in v] for k_, v in WINS.items()}; xd = -W / 2 + DOOR[0]; dd = lambda d, w: (lambda q: (q[0], 0, q[2], d[3]))(world(w, (d[0], 0, d[1], d[3]), W, D))
    t1, t2, t3 = doorway(s, -2.75, -1.77, za, zb, y0, 2.05), doorway(s, -.35, .60, za, zb, y0, 2.05), doorway(s, 2.6, 3.55, za, zb, y0, 2.05); bx = -W / 2 + BX
    room(s, -I, -.95, za, Z, y0, y1, dict(b=[t1], f=wn['p'], l=wn['l'][1:2]), 'wall', 'carpet', .4); room(s, -.85, bx - .16, za, Z, y0, y1, dict(b=[t2], f=[dd(DOOR, 'p')]), 'wall', 'floor', .5); room(s, bx + .16, I, za, J, y0, y1, dict(b=[t3], f=wn['f'], r=wn['r'][:1]), 'wall', 'floor', .7)
    room(s, .95, I, -J, zb, y0, y1, dict(f=[t3], b=wn['b'][:1], r=wn['r'][1:3]), 'wall', 'floor', .75); room(s, -.95, .85, -J, zb, y0, y1, dict(f=[t2], b=[dd(BACK, 'b')]), 'wall', 'floor', .5); room(s, -I, -1.05, -J, zb, y0, y1, dict(f=[t1], b=wn['b'][1:2], l=wn['l'][:1]), 'wall', 'carpet', .2)
    for sg in (1, -1): room(s, *((I - 2.4, I) if sg > 0 else (-I, -I + 2.4)), -1.62, 1.62, u0, u1, {'r' if sg > 0 else 'l': wn['r' if sg > 0 else 'l'][-2:]}, 'wall', 'carpet', .5)
    s.box(Frame((0, 0, 0), (1, 0, 0)), -I - .02, I + .02, 2.74, 2.80, -J, Z, 'dark', bev=0, step=9); s.box(Frame((0, 0, 0), (1, 0, 0)), bx + .14, I + .02, 2.74, 2.80, Z, J, 'dark', bev=0, step=9)
    put(s, 'sofa_02', (-2.2, y0, 1.55), 176); put(s, 'side_table_01', (-3.9, y0, 1.3), 20); put(s, 'potted_plant_04', (-3.7, y0 + .52, 1.3), k=1.2); put(s, 'modern_arm_chair_01', (-3.6, y0, 2.9), 120); put(s, 'hanging_picture_frame_01', (-3.7, 1.45, za + .02), 0, (0, 0, 4)); put(s, 'modern_ceiling_lamp_01', (-2.6, 1.78, 2.2)); rubbish(s, -4.1, -1.2, .9, 3.4, y0, 22)
    put(s, 'dining_table', (2.9, y0, 3.2), 88, k=.95); put(s, 'painted_wooden_cabinet', (1.75, y0, 1.1), 0); put(s, 'hanging_picture_frame_01', (4.0, 1.5, za + .02), 0); put(s, 'modern_ceiling_lamp_01', (2.9, 1.78, 3.2)); rubbish(s, 1.5, 4.2, 1.0, 5.1, y0, 30); rubbish(s, -.8, .9, 1, 3.5, y0, 8)
    kf = Frame((0, 0, 0), (1, 0, 0)); [s.box(kf, *q, 'trim', bev=.004, zone='in') for q in ((I - .58, I, y0 + .1, y0 + .86, -J, -J + 1.8), (I - .34, I, 1.75, 2.4, -J, -J + .9))]; s.box(kf, I - .62, I, y0 + .86, y0 + .90, -J, -J + 1.85, 'floor', zone='in'); put(s, 'side_table_01', (2.2, y0, -3.2), 30); rubbish(s, 1.1, 4.0, -5, .4, y0, 16)
    bed(s, -3.3, -1.0, y0, 90); put(s, 'painted_wooden_cabinet', (-1.35, y0, -4.0), -90); rubbish(s, -4.2, -1.2, -5, .4, y0, 12); bed(s, 3.2, .3, u0, -90, 1.1); [s.box(Frame((x_, u0, z_), (np.cos(t), 0, np.sin(t))), -a / 2, a / 2, 0, h, -b / 2, b / 2, 'paper', bev=.004, zone='in') for x_, z_, t, a, b, h in ((-3.9, .9, .3, .5, .4, .9), (-3.8, .3, -.2, .6, .45, .6), (-3.9, -1.0, .1, .5, .4, .95))]
    s.zone = 'out'
    def cover(V): x, y, z = V.T; por = ((x < bx + .05) & (z < D / 2 - .1) & (z > zi - .05) & (y > FL - .02) & (y < CE)) * np.clip(1 - (z - zi) / (DP * 1.6), .25, 1); eav = ((np.abs(x) < W / 2 + .06) & (np.abs(z) < D / 2 + .06)) * .75 * ss(3.1, 4.2, y - (np.abs(x) > W / 2 - .06) * np.maximum(0, (D / 2 - np.abs(z))) * K_); return np.clip(np.maximum(por, eav), 0, 1)
    return s, weather(s, F, A(-no, 0, 0), A(no, 0, 0), cover=cover)
if __name__ == '__main__': save(sys.argv[1], build)
