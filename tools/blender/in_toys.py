# Stock for Little Orbit, the toy shop in the arcade. toy(M, kind, (x, y, z), yaw, size, colour): origin on the shelf, front towards +z. Phones get the plainer kinds.
from in_lib import *
COL = ['#d8404e', '#3f98ac', '#ecb93c', '#6fa36a', '#7a5a9c', '#e8804a', '#e8e4da', '#3c5a9c']
def _ball(M, r, c, at, seg=14, mat='gloss', sq=1.): a = np.linspace(-P2, P2, 9); M.lathe([(max(.001, r * np.cos(t)), r * sq * np.sin(t)) for t in a], seg, mat, c, at, ang=80, capb=False, capt=False)
def toy(M0, kind, at, yaw=0, s=1., c='#d8404e', c2='#ecb93c'):
    M = Mesh('t')
    if LO and kind not in ('box', 'blocks', 'ball'): return
    if kind == 'bear':  # sits with its legs out
        b = lambda r, p, q=1., t=c: _ball(M, r * s, t, tuple(v * s for v in p), 12, 'cloth', q)
        b(.085, (0, .095, 0), 1.1); b(.066, (0, .225, .005)); b(.030, (0, .212, .058), .85, '#e2cba6'); b(.050, (0, .10, .045), 1.1, '#e2cba6'); [(b(.024, (q * .050, .278, 0)), b(.034, (q * .058, .036, .085)), b(.028, (q * .092, .125, .035), 1.5)) for q in (-1, 1)]; [M.box((q * .024 * s, .240 * s, .062 * s), (.010 * s, .010 * s, .008 * s), 'dark', '#14110e', .002) for q in (-1, 1)]; M.box((0, .220 * s, .087 * s), (.014 * s, .009 * s, .008 * s), 'dark', '#14110e', .002)
    elif kind == 'robot':  # tin robot with a key
        B = lambda p, d, t, m='gloss', e=.006: M.box(tuple(v * s for v in p), tuple(v * s for v in d), m, t, e * s)
        B((0, .150, 0), (.13, .13, .085), c); B((0, .262, 0), (.095, .075, .075), c2); [(B((q * .036, .048, 0), (.042, .095, .055), c2), B((q * .036, .012, .010), (.054, .024, .085), '#3a3f42'), B((q * .086, .150, 0), (.030, .115, .042), c2), M.lathe([(.013 * s, 0), (.013 * s, .010 * s)], 10, 'gloss', '#fbf6ea', (q * .023 * s, .268 * s, .038 * s), (P2, 0, 0))) for q in (-1, 1)]
        B((0, .158, .044), (.085, .055, .006), '#e8e4da'); [M.cyl(((i - 1) * .025 * s, .158 * s, .047 * s), ((i - 1) * .025 * s, .158 * s, .053 * s), .008 * s, 8, 'gloss', COL[i]) for i in range(3)]; M.cyl((0, .298 * s, 0), (0, .335 * s, 0), .004 * s, 6, 'steel'); _ball(M, .010 * s, '#d8404e', (0, .338 * s, 0), 8)
    elif kind == 'car':
        w, l = .085 * s, .19 * s; M.extrude([(-l / 2, .022 * s), (l / 2, .022 * s), (l / 2, .052 * s), (l * .30, .060 * s), (l * .14, .092 * s), (-l * .24, .092 * s), (-l * .40, .060 * s), (-l / 2, .056 * s)], w, 'gloss', c, (0, 0, 0), (0, -P2, 0), .004 * s); M.extrude([(-l * .33, .062 * s), (l * .22, .062 * s), (l * .12, .086 * s), (-l * .22, .086 * s)], w * 1.02, 'dark', '#1c2529', (0, 0, 0), (0, -P2, 0))
        [(M.lathe([(.022 * s, -.009 * s), (.022 * s, .009 * s)], 14, 'dark', '#15181a', (q * w * .48, .022 * s, z * l), (0, 0, P2)), M.lathe([(.012 * s, -.011 * s), (.012 * s, .011 * s)], 10, 'steel', '#b8bcbe', (q * w * .48, .022 * s, z * l), (0, 0, P2))) for q in (-1, 1) for z in (-.29, .29)]
    elif kind == 'rocket':
        M.lathe([(r * s, y * s) for r, y in ((.028, .03), (.055, .06), (.062, .16), (.052, .26), (.024, .335), (.001, .36))], 18, 'gloss', '#e8e4da'); M.lathe([(r * s, y * s) for r, y in ((.0535, .26), (.0255, .336), (.0015, .362))], 18, 'gloss', c, capb=False, capt=False); M.lathe([(.0635 * s, .10 * s), (.0635 * s, .125 * s)], 18, 'gloss', c, capb=False, capt=False); [M.extrude([(.050 * s, .035 * s), (.115 * s, 0), (.115 * s, .06 * s), (.058 * s, .13 * s)], .010 * s, 'gloss', c, (0, 0, 0), (0, i * 2 * np.pi / 3 + .5, 0)) for i in range(3)]; M.lathe([(.020 * s, 0), (.024 * s, .006 * s), (.017 * s, .008 * s)], 14, 'steel', '#c0c4c6', (0, .195 * s, .056 * s), (P2, 0, 0)); M.lathe([(.001, .004 * s), (.017 * s, .004 * s)], 12, 'gloss', '#2a5a78', (0, .195 * s, .057 * s), (P2, 0, 0))
    elif kind == 'blocks':
        q = np.random.default_rng(int(abs(at[0] * 97 + at[2] * 31) * 10)); u = .062 * s
        for i, (x, y) in enumerate(((-1, 0), (0, 0), (1, 0), (-.5, 1), (.5, 1), (0, 2))): M.box((x * u * 1.04, u * (.5 + y), 0), (u, u, u), 'wood' if i % 3 == 0 else 'gloss', '#c79a62' if i % 3 == 0 else COL[(i + int(q.integers(6))) % 6], .005 * s, (0, q.normal(0, .13), 0)); M.box((x * u * 1.04, u * (.5 + y), u * .5), (u * .5, u * .5, .004), 'gloss', '#f4efe2', .002) if i % 3 else None
    elif kind == 'ball': _ball(M, .085 * s, c, (0, .085 * s, 0), 20); M.lathe([(.0862 * s, -.014 * s), (.0868 * s, 0), (.0862 * s, .014 * s)], 22, 'gloss', c2, (0, .085 * s, 0), (.5, 0, .3), capb=False, capt=False)
    elif kind == 'rings':  # stacking rings
        M.cyl((0, 0, 0), (0, .24 * s, 0), .012 * s, 10, 'wood', '#c79a62'); M.lathe([(.075 * s, 0), (.075 * s, .016 * s)], 20, 'wood', '#c79a62')
        for i in range(5): r, y = (.066 - i * .009) * s, (.034 + i * .036) * s; M.lathe([(r - .016 * s, y - .016 * s), (r, y - .013 * s), (r + .006 * s, y), (r, y + .013 * s), (r - .016 * s, y + .016 * s)], 20, 'gloss', COL[(4 - i) % 6], ang=80)
        _ball(M, .021 * s, '#d8404e', (0, .245 * s, 0), 12)
    elif kind == 'box':  # game in a printed box: lid, picture, band
        w, h, d = .30 * s, .22 * s, .075 * s; M.b2((-w / 2, 0, -d / 2), (w / 2, h, d / 2), 'coat', c, .003); M.b2((-w * .43, h * .30, d / 2), (w * .43, h * .92, d / 2 + .002), 'gloss', c2, 0); M.lathe([(.001, .004), (h * .20, .004)], 20, 'gloss', '#f4efe2', (-w * .16, h * .60, d / 2), (P2, 0, 0)); M.lathe([(.001, .006), (h * .11, .006)], 16, 'gloss', c, (w * .20, h * .68, d / 2), (P2, 0, 0)); M.b2((-w * .36, h * .10, d / 2), (w * .20, h * .20, d / 2 + .002), 'gloss', '#f4efe2', 0)
    elif kind == 'drum': M.lathe([(.085 * s, 0), (.085 * s, .115 * s)], 24, 'gloss', c); [M.lathe([(.089 * s, y * s), (.091 * s, (y + .009) * s), (.089 * s, (y + .018) * s)], 24, 'gloss', c2, capb=False, capt=False) for y in (0, .099)]; M.lathe([(.084 * s, .1155 * s), (.001, .1165 * s)], 24, 'cloth', '#efe6d2', capb=False); [M.strut((.087 * s * np.cos(a), .014 * s, .087 * s * np.sin(a)), (.087 * s * np.cos(a + .26 * (1 if i % 2 else -1)), .102 * s, .087 * s * np.sin(a + .26 * (1 if i % 2 else -1))), .004 * s, .004 * s, 'cloth', '#f4efe2') for i, a in enumerate(np.arange(12) * np.pi / 6)]
    M0.merge(M, at, yaw)
KIND = ['box', 'box', 'blocks', 'box', 'ball'] if LO else ['bear', 'box', 'robot', 'rocket', 'blocks', 'car', 'rings', 'ball', 'drum', 'box']; WIDE = dict(bear=.26, box=.33, robot=.24, rocket=.25, blocks=.24, car=.15, rings=.20, ball=.20, drum=.21)
def row(M, q, a, b, put, k0=0, gap=.10):  # one shelf of stock. put(u) -> (x, y, z, yaw) for a place along it; some places are bare, somebody was in a hurry
    u, i = a, k0
    while True:
        k = KIND[i % len(KIND)]; w = WIDE[k]; i += int(q.integers(1, 4))
        if u + w > b: return
        if q.random() < gap: u += w * 1.3; continue
        x, y, z, yaw = put(u + w / 2); c = int(q.integers(8)); toy(M, k, (x, y, z), yaw + q.normal(0, .10 if k != 'box' else .03), q.uniform(.92, 1.08), COL[c] if k != 'bear' else ['#9a6a40', '#c79a62', '#6e4a30', '#d8c6a8'][c % 4], COL[(c + 2 + int(q.integers(3))) % 8]); u += w + q.uniform(.01, .05)
def unit(M, q, w, put, yaw, cols=('#e8e2d2', '#3f98ac'), H=2.3, D=.36, L=(.10, .52, .94, 1.36, 1.78)):  # wall shelving. put(u, y, d) -> world point: u along the wall, d out from it
    bx = lambda u0, u1, y0, y1, d0, d1, m, c, b=.004: M.b2(np.minimum(put(u0, y0, d0), put(u1, y1, d1)), np.maximum(put(u0, y0, d0), put(u1, y1, d1)), m, c, b)
    n = max(1, round(w / 1.25)); e = np.linspace(0, w, n + 1); bx(0, w, 0, .08, .0, D - .04, 'dark', '#22282b'); bx(0, w, .08, H, 0, .015, 'coat', cols[1]); bx(0, w, H - .03, H, 0, D, 'wood', '#b98c58')
    for u in e: bx(max(0, u - .018), min(w, u + .018), 0, H, 0, D, 'wood', '#b98c58')
    for j, y in enumerate(L):
        bx(0, w, y - .022, y, 0, D, 'coat', cols[0]); bx(0, w, y - .035, y + .006, D, D + .008, 'steel', '#c4c8c8', .001)
        for k, (u0, u1) in enumerate(zip(e[:-1], e[1:])):
            row(M, q, u0 + .05, u1 - .05, lambda u: (*put(u, y, D * .52), yaw), j * 3 + k * 2); LO or [bx(u - .035, u + .035, y - .030, y + .002, D + .008, D + .011, 'gloss', '#f8f4e8', 0) for u in np.arange(u0 + .2, u1 - .1, .31)]
def orbit(M, s, a, b, wall):  # fits out the shop: s = side of the hall, a..b its bay
    q = np.random.default_rng(61); xb = s * 17.8; yw = -s * P2
    unit(M, q, 7.6, lambda u, y, d: np.array((xb - s * d, y, b - 2.0 - u)), yw); unit(M, q, 4.4, lambda u, y, d: np.array((s * (12.2 + u), y, b - .03 - d)), np.pi, ('#e8e2d2', '#ecb93c'))
    # night-sky band over the shelves, with cut-out stars and planets
    Z = '#1d2f5c'; M.b2((min(xb, xb - s * .05), 2.42, a + .05), (max(xb, xb - s * .05), 3.4, b - .05), 'coat', Z, 0); M.b2((s * 9.3, 2.42, b - .05), (s * 17.8, 3.4, b - .031), 'coat', Z, 0)
    def star(p, r, face, c): t = np.arange(10) * np.pi / 5 + P2; M.extrude([(r * (1 if i % 2 == 0 else .45) * np.cos(v), r * (1 if i % 2 == 0 else .45) * np.sin(v)) for i, v in enumerate(t)], .012, 'gloss', c, p, face)
    for i in range(12 if LO else 34): r = q.uniform(.03, .10); star((xb - s * .057, q.uniform(2.55, 3.28), q.uniform(a + .3, b - .3)), r, (0, yw, 0), '#f4d88a' if i % 3 else '#f4efe2') if i % 2 else star((s * q.uniform(9.6, 17.4), q.uniform(2.55, 3.28), b - .058), r, (0, np.pi, 0), '#f4d88a' if i % 3 else '#f4efe2')
    # planets on wires, the sun a lamp that still works
    C = (s * 13.2, 3.55, (a + b) / 2 + .4); M.lathe([(max(.001, .30 * np.cos(t)), .30 * np.sin(t)) for t in np.linspace(-P2, P2, 13)], 28, 'gloss', '#ffcf62', C, ang=80, capb=False, capt=False); M.cyl((C[0], C[1] + .3, C[2]), (C[0], 5.9, C[2]), .006, 5, 'dark', INK)
    for i, (R, r, c, t, dy) in enumerate(((.75, .07, '#b99a78', .4, .05), (1.15, .11, '#e0b070', 2.3, -.12), (1.55, .12, '#3f7fb0', 4.4, .10), (1.95, .09, '#c2523a', 5.7, -.05), (2.55, .22, '#d8a878', 1.2, .14), (3.15, .18, '#e4c98a', 3.4, -.08), (3.6, .14, '#7cc0c8', 5.0, .06))):
        p = (C[0] + R * np.cos(t), C[1] + dy, C[2] + R * np.sin(t)); _ball(M, r, c, p, 20); M.cyl((p[0], p[1] + r, p[2]), (p[0], 5.9, p[2]), .003, 4, 'dark', INK); M.lathe([(R - .006, C[1] + .31), (R, C[1] + .316), (R + .006, C[1] + .31)], 56, 'steel', '#9aa0a2', (C[0], 0, C[2]), capb=False, capt=False)
        if i == 5: M.lathe([(r * 1.35, -.003), (r * 1.95, 0), (r * 1.35, .003)], 32, 'gloss', '#c9ab72', p, (.35, 0, .2), capb=False, capt=False)
    # round rug with a star, what was dropped on the way out
    g = (s * 15.6, 0, b - 2.2)
    for r, h0, h1, c in ((1.25, 0, .010, '#ecb93c'), (1.10, .010, .012, '#24406e'), (.95, .012, .014, '#2f5288')): M.lathe([(r, h0), (r, h1)], 40, 'cloth', c, g)
    t = np.arange(10) * np.pi / 5; M.extrude([((.62 if i % 2 == 0 else .28) * np.cos(v), (.62 if i % 2 == 0 else .28) * np.sin(v)) for i, v in enumerate(t)], .004, 'cloth', '#f4d88a', (g[0], .016, g[2]), (-P2, 0, .3))
    for k, x, z, yaw, c in (('bear', 15.3, b - 2.5, 2.4, '#c79a62'), ('blocks', 16.2, b - 1.9, .8, 0), ('ball', 12.1, b - 3.4, 0, '#d8404e'), ('car', 14.9, b - 1.5, 1.1, '#3f98ac'), ('box', 11.6, a + 2.0, 0, '#7a5a9c'), ('drum', 16.6, a + 3.0, 0, '#d8404e'), ('robot', 13.0, b - 1.2, 2.8, '#6fa36a'), ('ball', 16.9, a + 1.7, 0, '#3c5a9c')): toy(M, k, (s * x, .017 if k in ('bear', 'blocks', 'car') and x > 14.5 else 0, z), yaw, 1.15, c or COL[0])
