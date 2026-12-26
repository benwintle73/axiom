# Helpers of chapter 13 (wh_white, wh_crag, wh_street, wh_dress, wh_hall, wh_works, wh_parts), on top of chapter 11's. World coordinates, metres, y up.
# node tools/dev/wh_dump.mjs /tmp/wh.json; SCAN=folder of scans /opt/bl/v/bin/python tools/blender/wh_street.py /tmp/wh.json     and again with LO=1 for phones
from tk_kit import *
import tk_kit as TK, ev_nkit as EV
from ev_nkit import part, robot, ARM, LEG
import si_lib as SL_; SL_.sh = lambda *a, **k: None  # its contact shadows are cards of another chapter's sheet
CD.clear(); CD.update(json.load(open(os.path.join(TEX, 'wh_cards.json')))); L2.clear(); SX, LIMES, FRONTS, HALL, ARCH, TABLE = (LAY[k] for k in ('SX', 'LIMES', 'FRONTS', 'HALL', 'ARCH', 'TABLE'))
SR1, SR2 = (json.load(open(os.path.join(TEX, f'{n}_{q}.json'))) for n, q in (('wn', 'oscan'), ('evn', 'scan')))
WT = dict(brick=1.05, brickb=1.9, brickp=1.05, clap=2.0, plas=3., stone=2.4, wood=1.6, metal=1.6, paint=1.6, cloth=.9, asph=3.2, walk=2.4, rock=3., pass13=3., shell=1., plaster=1.6, tile=1.2, lino=2., board=2.4, tar=2.4)
for T_ in (K.TILE, SI.TILE, TILE): T_.update(WT)
HAVE = set(WT) | {'cards', 'pane', 'lamp', 'leafc', 'scan', 'scan2', 'glass', 'names', 'paper', 'fasph', 'fwalk', 'fwood', 'flino', 'fconc', 'back', 'dark', 'glassy', 'foam', 'wool'}
for T_ in (K.TILE, SI.TILE, TILE): T_.update(fasph=3.2, fwalk=2.4, fwood=2.2, flino=2., fconc=2.4)
FO = dict(coat='paint', gloss='paint', enamel='paint', steel='metal', brass='metal', chrome='metal', rubber='dark', fabric='cloth', decal='cards', print='cards', wall='plas', stucco='plas', concrete='stone', iron='metal', stuc='plas', plank='wood', corr='metal', lacq='paint', skin='paint', ink='dark'); REG[:] = ['pass', 'hall', 'arch', 'crank', 'day']  # the same list stands in art_street.js
if LO: FO.update(cloth='paint', dark='paint', stone='plas', brickp='brick')
KEEP = {'foam', 'cards', 'glass', 'lamp', 'names', 'leafc', 'back', 'pane'}
def scan1(M, n, at=(0, 0, 0), rot=(0, 0, 0), s=1., tris=None, **k): EV.SR = SR1; EV._sc.clear(); EV.scan(M, n, at, rot, s, tris, mat='scan', mid=k.pop('mid', True), **k)
def scan2(M, n, at=(0, 0, 0), rot=(0, 0, 0), s=1., tris=None, **k): EV.SR = SR2; EV._sc.clear(); EV.scan(M, n, at, rot, s, tris, mat='scan2', mid=k.pop('mid', True), **k)
def out13(n, S, bake=None, rays=22, dist=1.6, ground=0., floor=.34):  # bake: names of the meshes that get their own shade
    for M in S:
        for m in list(M.parts):
            to = m
            for _ in range(3): to = FO.get(to, to)
            assert to in HAVE, (M.name, m)
            if to == m: continue
            q = M.parts.pop(m)
            if m in ('dark', 'rubber') and to == 'paint': q = [(P, N, U, np.asarray(C) * .5, *z) for P, N, U, C, *z in q]
            M.parts.setdefault(to, []).extend(q)
    for M in S:
        if bake is None or M.name in bake: M.bake(rays if hi else max(8, rays // 2), dist, ground, floor)
        for m, q in list(M.parts.items()):
            if not q: M.parts.pop(m); continue
            bad = sum(not (np.isfinite(t[0]).all() and np.isfinite(t[1]).all() and np.isfinite(t[2]).all()) for t in q); bad and print('BAD', M.name, m, bad)
            if not hasattr(M, 'ao'): M.ao = {}
            if m not in M.ao: M.ao[m] = np.array([[1.] * 3 if t[5] < 0 else [t[5]] * 3 for t in q])
            if m in KEEP: M.ao[m] = np.array([[1.] * 3 if t[5] < 0 else [t[5]] * 3 for t in q])
        M.ao = {'wh_' + k: v for k, v in M.ao.items() if k in M.parts}; M.parts = {'wh_' + k: v for k, v in M.parts.items()}
    write_glb(os.path.join(MODELS, f'wh_{n}.glb.bin'), S); print('seconds', round(time.time() - t0))
def merged(name, *Q):
    M = Mesh(name)
    for q in Q: M.merge(q)
    return M
def tri_(M, V, F, mat, tint='#ffffff', **k): return M.add(np.array(V, float), F, mat, tint, **k)
hi = not LO
def rg(seed): return np.random.default_rng(seed)
PN = lambda k, u0=0., u1=1., v0=0., v1=1.: [(k % 4 + .01 + .98 * u0) / 4, (1 - k // 4) / 2 + (.005 + .99 * v0) / 2, (k % 4 + .01 + .98 * u1) / 4, (1 - k // 4) / 2 + (.005 + .99 * v1) / 2]
def LC(k): u, v = k % 4 / 4, 1 - k // 4 / 4 - .25; return [u + .004, v + .004, u + .246, v + .246]  # fields of gd_leaf: 2 3 box, 4 5 lime, 10 ivy, 11 rose, 12 red, 13 pink, 14 blue, 15 yellow flowers
