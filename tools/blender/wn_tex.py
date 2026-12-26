# Textures of chapter 10's hospital. Photographed sets and scanned things: Poly Haven, CC0.
# PH=folder of 1k jpgs  SCAN=folder of 1k gltf  /opt/bl/v/bin/python tools/blender/wn_tex.py [sets scan cards]
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sg_tex as Q; from sg_tex import *; from si_tex import hand, wob, brush; import ev_tex_new as EV
from in_tex import T, F, FB, FD, FR, FM, Atlas
save_ = Image.Image.save; both = EV.both; SERIF = '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'
def phw(src, name, **k):
    def sv(im, p, *a, **q): return save_(im, p.replace('/sg_', '/wn_') if isinstance(p, str) else p, *a, **q)
    Image.Image.save = sv
    try: Q.ph(src, name, **k)
    finally: Image.Image.save = save_
def sets():
    phw('red_bricks_04', 'brick', gain=.150, sat=.62, nk=1.5); phw('sandstone_blocks_08', 'stone', gain=.40, sat=.40, nk=1.5)
    phw('peeling_painted_wall', 'peel', gain=.60, sat=0, nk=1.4, bare=lambda a: blur(ss(.16, .07, (a[..., 0] - a[..., 2]) / (a.max(-1) + 1e-3)), 1.2))  # r: where the paint has come off
    phw('floor_tiles_06', 'chess', gain=.26, sat=.35, nk=1.2); phw('worn_tile_floor', 'quarry', gain=.16, sat=.4, nk=1.2)
SCANS = dict(wheelchair_01=1024, large_iron_gate=512, vintage_crutches_01=256, metal_trash_can=512, wooden_broom=256, wall_clock=512, small_oil_can_01=256, barrel_stove=512, Rockingchair_01=512, SchoolChair_01=512, wooden_crate_02=512, rusted_spade_01=256, metal_toolbox=512, wooden_bucket_02=512, vintage_day_bed=512, painted_wooden_nightstand=512, power_box_01=512, vintage_oil_lamp=256, metal_jerrycan=512, sledgehammer_01=256, painted_wooden_bench=512, standing_chalkboard_01=512, tea_set_01=512)
def scan(): EV.SCANS = SCANS; EV.SCAN = os.environ['SCAN']; EV.name = 'wn'; scan_()
def scan_():
    W, H = 4096, 2048; A = {k: Image.new('RGB', (W, H), c) for k, c in (('a', (90, 90, 90)), ('n', (128, 128, 255)), ('o', (255, 160, 0)))}; R = {}; free = [(x * 512, y * 512) for y in range(4) for x in range(8)]; pos = {}
    for n in [n for n, s in SCANS.items() if s == 1024]: pos[n] = (0, 0, 1024); [free.remove(q) for q in ((0, 0), (512, 0), (0, 512), (512, 512))]
    for n in [n for n, s in SCANS.items() if s == 512]: pos[n] = (*free.pop(0), 512)
    sm = [n for n, s in SCANS.items() if s == 256]
    for i in range(0, len(sm), 4): x, y = free.pop(0); [pos.__setitem__(n, (x + j % 2 * 256, y + j // 2 * 256, 256)) for j, n in enumerate(sm[i:i + 4])]
    for n, (x, y, s) in pos.items():
        T_ = sorted(EV.glob.glob(f'{EV.SCAN}/{n}/textures/*')); g = lambda w: min((t for t in T_ if w in t), key=len, default=None); print(n, [os.path.basename(t) for t in T_][:7])
        for c, w in (('a', '_diff_'), ('n', '_nor_gl_'), ('o', '_arm_')):
            try: A[c].paste(EV.pic_(g, w).resize((s, s), Image.LANCZOS), (x, y))
            except Exception as e: print('  none', w, e)
        R[n] = [x / W, 1 - (y + s) / H, s / W, s / H]
    both(A['a'], 'wn_scan_a', 82); both(A['n'], 'wn_scan_n', 84); both(A['o'], 'wn_scan_o', 70); json.dump(R, open(f'{OUT}/wn_scan.json', 'w'), separators=(',', ':'))
# ---- cards with an alpha channel: paint, plates, papers, dirt, frost, what a lit window shows
def new(w, h, c=(0, 0, 0, 0)): im = Image.new('RGBA', (w, h), c); return im, ImageDraw.Draw(im)
def worn_(im, k=.35, fine=26, seed=1):  # paint that has not covered everywhere
    a = np.asarray(im).astype(np.float32).copy(); r = np.random.default_rng(seed); n = N.gaussian_filter(r.random(a.shape[:2]), 1.1); n = (n - n.min()) / (np.ptp(n) + 1e-6); m = N.gaussian_filter(r.random(a.shape[:2]), fine); m = (m - m.min()) / (np.ptp(m) + 1e-6); a[..., 3] *= 1 - k * ss(.45, .85, n * .55 + m * .45); return Image.fromarray(a.astype(np.uint8))
def brushed(s, h, c=(236, 236, 228), seed=0, w=None):  # a name in brush lettering: strokes with bristle marks, thin where the brush ran dry
    import si_tex as SX, in_tex as IT; SX.rng = np.random.default_rng(70 + seed); W = int(len(s) * h * .90 + h); im, d = new(W, int(h * 1.75)); plain = ''.join({'É': 'E', 'Í': 'I', 'Ó': 'O', 'Á': 'A', 'Ñ': 'N'}.get(q, q) for q in s.upper()); hand(d, (h * .3, h * .42), plain, h, (*c, 255), max(3, w or h * .155), j=.015, slant=.06, sp=.86)
    for i, q in enumerate(s.upper()):
        if q in 'ÉÍÓÁ': x = h * .3 + i * h * .86 + h * .36; d.line([(x - h * .05, h * .34), (x + h * .13, h * .16)], fill=(*c, 255), width=int(h * .12))
    a = np.asarray(im).astype(np.float32).copy(); r = np.random.default_rng(seed); b = N.gaussian_filter(r.random(a.shape[:2]), (.7, 7)); b = (b - b.min()) / np.ptp(b); e = N.gaussian_filter(a[..., 3], 1.) / 255; a[..., 3] = np.clip(e * 1.5 - .2, 0, 1) * (1 - .55 * ss(.55, .8, b)) * 255; a[..., :3] = np.array(c) * (.90 + .16 * b[..., None]); return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def frost(w, h, seed, k=.5, col=(226, 236, 246)):  # ferns of ice that grow in from the edges
    r = np.random.default_rng(seed); y, x = np.mgrid[:h, :w]; e = np.minimum(np.minimum(x, w - x), np.minimum(y * 1.4, h - y)) / min(w, h) * 2; im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im)
    def fern(p, a, l, dep):
        n = max(3, int(l / 7)); q = np.array(p, float); b = r.normal(0, .02)
        for i in range(n):
            t = i / n; q2 = q + 7 * np.array([np.cos(a), np.sin(a)]); d.line([tuple(q), tuple(q2)], fill=int(210 - 60 * t), width=2 if dep else 1); a += b
            if dep and i % 2 == 0: [fern(q2, a + s * r.uniform(.75, 1.05), l * (1 - t) * r.uniform(.28, .5), dep - 1) for s in (-1, 1)]
            q = q2
    for i in range(46): s = r.integers(4); p = [(r.random() * w, h), (0, r.random() * h), (w, r.random() * h), (r.random() * w, 0)][s]; a = [-np.pi / 2, 0, np.pi, np.pi / 2][s] + r.normal(0, .5); fern(p, a, r.uniform(.12, .42) * min(w, h), 2 if i % 2 else 1)
    f = N.gaussian_filter(np.asarray(im) / 255., .7); n = N.gaussian_filter(r.random((h, w)), 9); n = (n - n.min()) / np.ptp(n); g = N.gaussian_filter(r.random((h, w)), .8); g = (g - g.min()) / np.ptp(g); a = ss(.95, .0, e + (n - .5) * 1.1) * (.55 + .45 * g) * .85 + f * .9 * ss(1.3, .2, e); a = np.clip(a * (1 + k), 0, 1) * .92 + .05
    return Image.fromarray(np.dstack([np.full((h, w), c) for c in col] + [a * 255]).astype(np.uint8))
def litw(seed):  # a room with one lamp in it, seen through curtains and ice from the yard
    w, h = 208, 320; r = np.random.default_rng(seed); y, x = np.mgrid[:h, :w] / np.array([h, w])[:, None, None]; c = np.exp(-((x - r.uniform(.35, .65)) ** 2 * 5 + (y - .36) ** 2 * 3.2)); v = .34 + .75 * c; f = np.sin(x * 60 + 3 * np.sin(y * 4 + seed)) * .5 + .5; cur = ss(.24, .20, np.minimum(x, 1 - x) + .03 * np.sin(y * 9 + seed)); v = v * (1 - cur * (.48 + .30 * f)); sill = ss(.80, .83, y); v *= 1 - .45 * sill
    if seed % 3 == 1: v *= 1 - .8 * ss(1.05, .95, np.hypot((x - .62) / .13, (y - .62) / .13)) ; v *= 1 - .8 * ss(1.05, .95, np.hypot((x - .62) / .24, (y - 1.0) / .28))
    if seed % 3 == 2: v *= 1 - .45 * ss(.16, .14, y) * ss(.0, .02, y)
    a = np.asarray(frost(w, h, seed + 5, .2)).astype(float)[..., 3] / 255; v = v * (1 - .35 * a) + .20 * a; q = np.dstack([v, v * .86 + .05 * a, v * .66 + .12 * a, np.ones_like(v)]); return Image.fromarray((np.clip(q, 0, 1) * 255).astype(np.uint8))
def cards():
    A = Atlas(2048, 2048, 'RGBA'); add = A.add; m = Image.open(f'{OUT}/mc_cards.webp').convert('RGBA'); J = json.load(open(f'{OUT}/mc_atlas.json'))['decals']
    def old(n, fade=.45, s=1., tone=(196, 184, 156)):  # a card of forty years ago
        r = J[n]; im = m.crop((round(r[0] * m.width), round((1 - r[3]) * m.height), round(r[2] * m.width), round((1 - r[1]) * m.height))); a = np.asarray(im).astype(np.float32).copy(); g = a[..., :3].mean(-1, keepdims=True); y, x = np.mgrid[:a.shape[0], :a.shape[1]]; b = N.gaussian_filter(np.random.default_rng(len(n)).random(a.shape[:2]), 14); b = ((b - b.min()) / np.ptp(b))[..., None]; a[..., :3] = (a[..., :3] * (1 - fade) + fade * (.55 * g + .45 * np.array(tone))) * (.80 + .22 * b); im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); add(n, im.resize((max(8, round(im.width * s)), max(8, round(im.height * s))), Image.LANCZOS))
    for n in 'howto post0 post1 post2 post3 beds dial cal kid0 kid1 kid2 kid3 kid4 fire chart rug1'.split(): old(n, .5, .56)
    for n in 'n1 n2 n3 n4 n5 n6 n7 n8 n9 n10 n11'.split(): old(n, .25, .6)
    for n in 'b_plant b_lift b_w6 dir1 dir2 dir4 exit'.split(): old(n, .2, .7)
    for n in 'soot puddle crack streak shade blob damp scuff'.split(): old(n, 0, .5, (0, 0, 0)) if n in J else print('no', n)
    # letters cut in stone: dark in the cut, a pale lower edge
    def cut(s, h, tr=10): f = F(SERIF, h); w = int(f.getlength(s) + tr * len(s)) + 30; im, d = new(w, int(h * 1.25)); T(d, (16, h * .62 + 2), s, f, (222, 214, 194, 150), 'lm', tr); T(d, (15, h * .62), s, f, (34, 31, 28, 235), 'lm', tr); return worn_(im, .25, 20, h)
    add('t_name', cut("ST. COLUMB'S HOSPITAL", 78)); add('t_year', cut('A.D. 1910', 60, 6)); add('t_em', cut('MATERNITY', 44, 6))
    # brass, engraved and blackened
    w, h = 640, 330; r = np.random.default_rng(4); b = np.dstack([np.full((h, w), c, float) for c in (150, 116, 62)]) * (.85 + .3 * N.gaussian_filter(r.random((h, w)), (.6, 9))[..., None]); im = Image.fromarray(np.dstack([np.clip(b, 0, 255), np.full((h, w), 255)]).astype(np.uint8)); d = ImageDraw.Draw(im); K = (38, 28, 16, 255); d.rectangle([10, 10, w - 11, h - 11], outline=K, width=3)
    for i, (s, z) in enumerate((("ST. COLUMB'S", 42), ('In the week of January 11, 2027,', 27), ('two thousand one hundred and six people', 27), ('died in this city.', 27), ('The power was restored in this wing', 27), ('by a child of eight.', 27))): T(d, (w / 2, 52 + i * 44 + (10 if i else 0)), s, F(SERIF, z), K, 'mm', 1)
    [d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(196, 160, 96, 255), outline=K, width=2) for x in (26, w - 26) for y in (26, h - 26)]; add('brass', im)
    # the names: white paint and a brush, letter by letter
    for i, s in enumerate(['Inés Reyes', 'Mateo Reyes', 'Lucía Reyes', 'Elias Kade', 'Ellen Marsh', 'Oscar Finn', 'Walter Abbott', 'Joan Kelly', 'Tomás Vidal', 'Peter Lund', 'Marian Cole', 'Ruth']): add(f'w{i}', brushed(s, 46, seed=i))
    add('mercer', brushed('Juno Mercer', 56, (246, 246, 240), 40)); add('drips', worn_(brushed('||', 40, seed=9), .2))
    im = brushed('mind the step', 40, (222, 190, 60), 31); add('step', worn_(im, .35))
    # chalk on the motor's side: three towns, lines between them, a small house with a plant
    im, d = new(620, 420); K = (226, 228, 222, 230); hand(d, (30, 24), 'THREE RELAYS.', 30, K, 4); hand(d, (30, 74), 'TWO OUT OF THREE', 30, K, 4); P = [(110, 300), (300, 200), (500, 290)]; wob(d, P + [P[0]], K, 3); [d.ellipse([x - 12, y - 12, x + 12, y + 12], outline=K, width=4) for x, y in P]; hand(d, (110, 326), 'HERE', 20, K, 3, a='m'); hand(d, (300, 156), 'GARDEN', 20, K, 3, a='m'); hand(d, (500, 312), 'TOKYO', 20, K, 3, a='m')
    wob(d, [(470, 398), (470, 364), (490, 344), (510, 364), (510, 398), (470, 398)], K, 3); wob(d, [(530, 398), (530, 376)], K, 3); wob(d, [(520, 372), (530, 380), (541, 368)], K, 3); wob(d, [(523, 398), (538, 398)], K, 4); add('chalk', worn_(im, .7, 5, 3))
    im, d = new(660, 440, (28, 52, 42, 255)); K = (232, 224, 196, 255); Y = (226, 172, 62, 255)  # six pictures, painted by hand
    for i in range(6):
        x, y = 14 + i % 3 * 216, 14 + i // 3 * 212; d.rounded_rectangle([x, y, x + 200, y + 200], 10, outline=K, width=5); hand(d, (x + 14, y + 12), str(i + 1), 34, Y, 6); c = (x + 108, y + 112); q = lambda *p: [(c[0] + a, c[1] + b) for a, b in p]
        if i == 0: wob(d, q((-50, 40), (-50, -20), (30, -20), (30, 40), (-50, 40)), K, 6); wob(d, q((30, -6), (62, -6), (62, 24)), K, 6); d.ellipse([c[0] + 54, c[1] + 32, c[0] + 70, c[1] + 54], fill=Y)
        if i == 1: wob(d, q((-60, 10), (0, 10), (0, 56)), K, 7); wob(d, q((-30, 10), (-10, -46), (44, -62)), K, 7); wob(d, q((40, 0), (40, 56)), Y, 9)
        if i == 2: [wob(d, q((e, 56), (e, -20)), K, 8) or d.ellipse([c[0] + e - 12, c[1] - 42, c[0] + e + 12, c[1] - 18], fill=K) or wob(d, q((e + 22, 10), (e + 22, -40), (e + 12, -28)), Y, 5) for e in (-40, 24)]
        if i == 3: d.ellipse([c[0] - 56, c[1] - 56, c[0] + 56, c[1] + 56], outline=K, width=7); wob(d, q((0, 0), (44, -34), (74, -34)), K, 8); d.arc([c[0] - 74, c[1] - 74, c[0] + 74, c[1] + 74], 190, 280, fill=Y, width=6)
        if i == 4: wob(d, q((-50, 56), (-50, -20)), K, 8); wob(d, q((14, 56), (54, 24)), K, 8); [wob(d, q((-26 + e, -40), (-14 + e, -56), (-2 + e, -40), (10 + e, -56)), Y, 5) for e in (0, 34)]
        if i == 5: d.ellipse([c[0] - 14, c[1] - 62, c[0] + 14, c[1] - 34], fill=K); wob(d, q((0, -34), (0, 14), (-20, 56)), K, 8); wob(d, q((0, 14), (20, 56)), K, 8); wob(d, q((-28, -10), (28, -10)), K, 7); wob(d, q((44, 10), (74, 10), (62, 0)), Y, 5)
    add('six', worn_(im, .0)); im, d = new(180, 90, (212, 206, 190, 255)); d.rectangle([4, 4, 175, 85], outline=(40, 44, 48, 255), width=3); T(d, (90, 46), 'WARD 2', F(FB, 34), (40, 44, 48, 255), 'mm', 1); add('ward2', im); im, d = new(330, 90, (30, 58, 48, 255)); T(d, (165, 46), 'DAY ROOM', F(FB, 46), (226, 218, 192, 255), 'mm', 2); add('dayroom', worn_(im, .0)); im, d = new(330, 90, (30, 58, 48, 255)); T(d, (165, 46), 'WARD 6', F(FB, 46), (226, 218, 192, 255), 'mm', 2); add('ward6', im); im, d = new(120, 120, (30, 58, 48, 255)); T(d, (60, 62), '4', F(FB, 92), (226, 218, 192, 255), 'mm'); add('floor4', im); im, d = new(120, 120, (30, 58, 48, 255)); T(d, (60, 62), '1', F(FB, 92), (226, 218, 192, 255), 'mm'); add('floor1', im)
    im, d = new(330, 90, (30, 58, 48, 255)); T(d, (165, 46), 'ELEVATORS', F(FB, 44), (226, 218, 192, 255), 'mm', 1); add('elev', im); im, d = new(260, 110, (226, 222, 208, 255)); T(d, (130, 38), 'OUT OF ORDER', F(FB, 30), (150, 34, 28, 255), 'mm'); T(d, (130, 78), 'SINCE NOVEMBER 2055', F(FD, 19), (60, 60, 60, 255), 'mm'); add('ooo', worn_(im, 0))
    im, d = new(230, 64, (30, 30, 32, 255)); T(d, (115, 33), 'FUEL OIL FILL', F(FB, 25), (214, 200, 150, 255), 'mm', 1); d.rectangle([3, 3, 226, 60], outline=(214, 200, 150, 255), width=2); add('fill', im)
    # snow blown over a floor, rust that has run, dust, salt
    def patch(n, w, h, c, k, seed, beta=2.): r = np.random.default_rng(seed); q = spec(beta, 1, 40)[:h, :w]; q = u(q); y, x = np.mgrid[:h, :w]; e = np.hypot((x / w - .5) * 2, (y / h - .5) * 2); g = u(spec(.4, 60)[:h, :w]); a = ss(.35, .8, q * .9 + .55 * (1 - e)) * ss(1., .55, e) * (.72 + .28 * g) * k; add(n, Image.fromarray(np.dstack([np.full((h, w), v) for v in c] + [np.clip(a, 0, 1) * 255]).astype(np.uint8)))
    patch('snowp', 340, 340, (222, 230, 242), 1.15, 2); patch('dustp', 260, 260, (120, 112, 100), .6, 3); patch('oil', 260, 230, (10, 9, 8), 1., 4); patch('rubble', 200, 200, (150, 146, 138), .8, 6, 1.2)
    y, x = np.mgrid[:380, :150]; q = N.gaussian_filter(np.random.default_rng(6).random((380, 150)), (40, 1.6)); q = (q - q.min()) / np.ptp(q); a = ss(.42, .85, q) * ss(1, .1, y / 380) * ss(1, .5, np.abs(x / 75 - 1)); add('rust', Image.fromarray(np.dstack([np.full(a.shape, v) for v in (84, 40, 18)] + [a * 200]).astype(np.uint8)))
    for i in range(2): add(f'frost{i}', frost(256, 400, 11 + i, .5))
    for i in range(3): add(f'lit{i}', litw(3 + i))
    im, d = new(64, 64, (250, 250, 250, 255)); add('white', im)
    A.pack(); a = np.asarray(A.im).copy(); k = a[..., 3] > 0; idx = N.distance_transform_edt(~k, return_distances=False, return_indices=True); a[..., :3] = a[..., :3][idx[0], idx[1]]; both(Image.fromarray(a), 'wn_cards', 84, exact=True); json.dump(A.r, open(f'{OUT}/wn_cards.json', 'w'), separators=(',', ':')); print(len(A.r), 'cards')
if __name__ == '__main__':
    for n in sys.argv[1:] or ['sets', 'scan', 'cards']: globals()[n]()
