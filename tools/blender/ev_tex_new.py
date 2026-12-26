# Textures of chapter 9's newer half. Photographed sets and scanned things: Poly Haven, CC0.
# PH=folder of 1k jpgs  SCAN=folder of 1k gltf  /opt/bl/v/bin/python tools/blender/ev_tex_new.py [sets worn scan print]
import sys, os, glob; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sg_tex as Q, si_tex as SX; from sg_tex import *; from si_tex import hand, paper, wob, brush
from in_tex import T, new, F, FB, FD, FR, FL, FM, Atlas
save_ = Image.Image.save; SCAN = os.environ.get('SCAN', '/tmp/scan')
def ph9(src, name, **k):
    def sv(im, p, *a, **q): return save_(im, p.replace('/sg_', '/evn_') if isinstance(p, str) else p, *a, **q)
    Image.Image.save = sv
    try: Q.ph(src, name, **k)
    finally: Image.Image.save = save_
def both(im, name, q=80, k=2, **o): im.save(f'{OUT}/{name}.webp', quality=q, method=6, **o); im.resize((im.width // k, im.height // k), Image.LANCZOS).save(f'{MOB}/{name}.webp', quality=q - 4, method=6, **o)
def sets():
    ph9('concrete_floor_worn_001', 'hfloor', gain=.50, sat=.2, nk=1.1); ph9('concrete_wall_008', 'hwall', gain=.60, sat=.22, nk=1.2); ph9('blue_metal_plate', 'plate', gain=.34, sat=.14, metal=.55, nk=1.3); ph9('metal_plate_02', 'deck', gain=.26, sat=.25, metal=.6, nk=1.1)
    ph9('painted_plaster_wall', 'plaster', gain=.62, sat=.5, nk=1.2); ph9('wood_floor_worn', 'boards', gain=.40, sat=.8, nk=1.2); ph9('painted_metal_shutter', 'louvre', gain=.42, sat=.1, metal=.5, nk=1.)
def worn():  # dark alloy that something has flowed over for a very long time: long soft flutes, hair lines along the flow, small round pits polished shut
    y, x = np.mgrid[:S, :S]; fl = spec(1.9, 1, 60, ax=.12); hair = blur(scratch(1500, 900, 1, .02), .5) + .6 * blur(scratch(260, 700, 2, .03), .8); f1, f2, i = cells(420); r = rng.random(420)[i]; pit = ss(9, 2, f1) * (r > .62); w = u(spec(1.8, 1, ax=.4)); g = u(spec(.4, 60)); h = blur(fl, 2.5) * 7 - blur(pit, 1.2) * 5 - hair * .5 + g * .22
    gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .5, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .5; n = np.stack([-gx, gy, np.ones_like(gx) * 1.5], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); a = mix(C(.23, .245, .27), C(.36, .36, .37), w) * (1 - .25 * pit[..., None]) * (1 + .22 * hair[..., None]); r_ = np.clip(.24 + .20 * w + .10 * g + pit * .16 - hair * .05, 0, 1)
    both(im8(a), 'evn_worn_a', 80); both(im8(n * .5 + .5), 'evn_worn_n', 84); both(im8(np.stack([np.zeros((S, S)), r_, np.full((S, S), .72)], -1)), 'evn_worn_o', 70); print('worn')
# ---- scans on one sheet, 4096 x 2048: name -> [material word in the file name, pixels]
SCANS = dict(painted_wooden_chair_01=512, power_box_01=512, barrel_03=512, wooden_table_02=512, desk_lamp_arm_01=512, vintage_electric_kettle=512, pot_enamel_01=512, throw_pillows_01=512, office_notepads=512, tea_set_01=512, utility_box_01=512, wooden_stool_01=512, painted_wooden_cabinet=512, painted_wooden_nightstand=512, wicker_basket_01=512, modular_electric_cables=512, circuit_board=512, industrial_microscope=512, modular_industrial_pipes_01=512, vintage_suitcase=512, binder_notebook=512, wooden_cutting_board=256, alarm_clock_01=256, stationery_supplies=256, clipboard=256, croissant=256, food_apple_01=256, wooden_spoon=256, jug_01=256, rubber_boots=256, lightbulb_01=256, security_camera_01=256, bench_vice_01=256, book_encyclopedia_set_01=512, wooden_bowl_01=256, brass_pot_01=256, can_rusted=256, measuring_tape_01=256, tongue_groove_pliers=256, combination_wrench=256, ceramic_vase_01=128)
def pic_(g, w):
    try: return Image.open(g(w)).convert('RGB')
    except ValueError: r = Image.open(g('_rough_')).convert('L'); return Image.merge('RGB', (Image.new('L', r.size, 255), r, Image.new('L', r.size, 0)))
def scan():
    W, H = 4096, 2048; A = {k: Image.new('RGB', (W, H), c) for k, c in (('a', (90, 90, 90)), ('n', (128, 128, 255)), ('o', (255, 160, 0)))}; R = {}; big = [n for n, s in SCANS.items() if s == 512]; small = [n for n, s in SCANS.items() if s <= 256]; pos = {n: (i % 8 * 512, i // 8 * 512, 512) for i, n in enumerate(big)}; k = len(big)
    for i, n in enumerate(small): c = k + i // 4; pos[n] = (c % 8 * 512 + i % 2 * 256, c // 8 * 512 + i % 4 // 2 * 256, 256)
    print(len(big), len(small), 'cells', k + (len(small) + 3) // 4, 'of 32')
    for n, (x, y, s) in pos.items():
        T_ = sorted(glob.glob(f'{SCAN}/{n}/textures/*')); g = lambda w: min((t for t in T_ if w in t), key=len)
        for c, w in (('a', '_diff_'), ('n', '_nor_gl_'), ('o', '_arm_')): A[c].paste(pic_(g, w).resize((s, s), Image.LANCZOS), (x, y))
        R[n] = [x / W, 1 - (y + s) / H, s / W, s / H]
    o = np.asarray(A['o']).copy(); both(A['a'], 'evn_scan_a', 84); both(A['n'], 'evn_scan_n', 86); both(Image.fromarray(o), 'evn_scan_o', 72); json.dump(R, open(f'{OUT}/evn_scan.json', 'w'), separators=(',', ':'))
# ---- papers, labels, digits: 2048 x 2048, opaque
def lines(d, x, y, w, n, dy, sz=11, fill=(58, 60, 66), seed=0):  # type too small to read
    r = np.random.default_rng(seed)
    for i in range(n):
        q = x; e = x + w * (1 if r.random() > .22 else r.uniform(.3, .8))
        while q < e: l = r.uniform(.6, 5) * sz; d.rectangle([q, y + i * dy, min(q + l, e), y + i * dy + sz * .42], fill=tuple(int(c + r.integers(-8, 30)) for c in fill)); q += l + sz * .5
def prints():
    A = Atlas(2048, 2048, 'RGBA'); add = lambda n, im: A.add(n, (im.resize((round(im.width * .82), round(im.height * .82)), Image.LANCZOS) if im.height > 370 else im).convert('RGBA')); PENCIL, REDP = (92, 92, 98), (176, 40, 34); P0 = (238, 236, 228)
    for k in range(4):
        im, d = paper(420, 560, P0, False); T(d, (34, 44), 'REPORT', F(FB, 24), (40, 42, 48)); T(d, (386, 44), f'{4417 + k * 911:05d}', F(FM, 20), (40, 42, 48), 'rm'); d.line([(34, 66), (386, 66)], fill=(60, 62, 68), width=2); lines(d, 34, 84, 352, 26 - k * 2, 14, 11, seed=k); T(d, (34, 500), 'Opened by: none.', F(FR, 20), (44, 46, 52)); T(d, (34, 528), 'Acknowledged by: none.', F(FR, 20), (44, 46, 52))
        if k < 3: [wob(d, [(40, 90 + 14 * j), (40 + 90 * (1 + (j * 7) % 3), 91 + 14 * j)], REDP, 2) for j in (3, 9, 14, 17)[k:]]
        if k == 1: hand(d, (150, 440), 'NO', 26, REDP, 3)
        if k == 2: d.ellipse([200, 250, 300, 300], outline=REDP, width=3)
        add(f'rep{k}', im)
    im, d = paper(420, 560, P0, False); T(d, (34, 44), 'REPORT', F(FB, 24), (40, 42, 48)); d.line([(34, 66), (386, 66)], fill=(60, 62, 68), width=2); lines(d, 34, 84, 352, 26, 14, 11, seed=9); T(d, (34, 476), 'Opened by: none.', F(FR, 20), (44, 46, 52)); T(d, (34, 502), 'Acknowledged by: none.', F(FR, 20), (44, 46, 52)); d.rectangle([34, 522, 300, 530], fill=(60, 60, 66)); add('repX', im)
    # edges of paper: what a stack of reports shows of itself
    e = np.zeros((256, 512, 3)); y = np.arange(256); t = (y // 3).astype(int); r = np.random.default_rng(3); tone = r.uniform(.62, .93, 90)[t % 90]; warm = r.uniform(.90, 1.0, 90)[t % 90]; e[..., 0] = tone[:, None]; e[..., 1] = tone[:, None] * (.965 + .03 * warm[:, None]); e[..., 2] = tone[:, None] * (.84 + .1 * warm[:, None]); e *= (1 - .35 * (y % 3 == 0))[:, None, None] * (1 + r.normal(0, .035, (256, 512, 1))); e = N.gaussian_filter(e, (.3, 6, 0)); add('edge', im8(e))
    # menus of a toaster, with what she wrote over them
    M_ = [('"CONSIDERABLE" AGAIN.', 'HOW MANY?', 'WHAT WERE THEY', 'CALLED?'), ('YOU HAVE PUT', 'THE STORKS LAST', 'AGAIN.', ''), ('WHY IS THIS IN ANNEX D', 'WHEN IT IS THE', 'ONLY BIT', 'THAT MATTERS?')]
    for k, m in enumerate(M_):
        im, d = paper(400, 560, [(244, 226, 190), (226, 234, 220), (240, 214, 200)][k]); T(d, (200, 60), 'TOAST', F(FB, 60), (120, 60, 40), 'mm', 6); [(T(d, (50, 122 + j * 44), s, F(FD, 24), (90, 70, 60)), T(d, (350, 122 + j * 44), '.' * (4 + j), F(FD, 22), (150, 130, 110), 'rm')) for j, s in enumerate(('with butter', 'with jam', 'with both', 'cut across', 'burnt, for Dad'))]; [hand(d, (200, 356 + j * 46), s, 20 if len(s) > 18 else 26, REDP if k != 1 else (36, 60, 130), 3.6, a='m', sp=.72 if len(s) > 18 else .8) for j, s in enumerate(m)]; add(f'menu{k}', im)
    im, d = paper(520, 380, (232, 220, 194)); hand(d, (260, 150), 'WHO CHECKS?', 46, PENCIL, 6, a='m'); wob(d, [(60, 232), (470, 226)], PENCIL, 4); add('card', im)
    # what the machine prints for itself
    for n, L_, w in (('req', ('Requested by: AXIOM', 'Checked by: AXIOM', 'Time taken to arrive: 0 sec'), 460),): im, d = new(w, 190, (226, 228, 226)); [T(d, (28, 42 + j * 52), s, F(FD, 32), (38, 42, 46)) for j, s in enumerate(L_)]; add(n, im)
    im, d = new(330, 90, (226, 228, 226)); T(d, (165, 46), 'week 1', F(FD, 48), (38, 42, 46), 'mm'); add('wk', im)
    for k in range(12):  # tray tags: a code of bars and a number, for a reader that is not a person
        im, d = new(200, 64, (222, 224, 222)); r = np.random.default_rng(40 + k); x = 10
        while x < 120: w = int(r.integers(2, 8)); d.rectangle([x, 8, x + w, 56], fill=(28, 30, 32)); x += w + int(r.integers(2, 8))
        T(d, (190, 33), f'{int(r.integers(10, 99))}', F(FM, 34), (28, 30, 32), 'rm'); add(f'tag{k}', im)
    for k in range(10): im, d = new(72, 110, (24, 26, 28)); T(d, (36, 56), str(k), F(FM, 92), (232, 230, 220), 'mm'); a = np.asarray(im).astype(float); a *= (1 - .55 * np.abs(np.linspace(-1, 1, 110)) ** 3)[:, None, None]; add(f'n{k}', im8(a / 255))
    h = np.concatenate([np.asarray(A.q[-4][1].convert('RGB'))[52:], np.asarray(A.q[-3][1].convert('RGB'))[:52]]); add('nhalf', Image.fromarray(h)); im, d = new(72, 110, (24, 26, 28)); add('nblank', im8(np.asarray(im) / 255. * (1 - .55 * np.abs(np.linspace(-1, 1, 110)) ** 3)[:, None, None]))
    # small things in the rooms
    im, d = new(360, 240, (150, 176, 190)); d.rectangle([0, 130, 360, 240], fill=(66, 96, 84)); d.polygon([(40, 130), (130, 50), (210, 130)], fill=(92, 104, 118)); d.polygon([(140, 130), (240, 30), (340, 130)], fill=(76, 88, 104)); d.polygon([(215, 55), (240, 30), (265, 55), (240, 62)], fill=(236, 238, 240)); d.rectangle([0, 0, 359, 239], outline=(240, 238, 230), width=14); add('post0', im)
    im, d = new(360, 240, (224, 170, 120)); d.rectangle([0, 150, 360, 240], fill=(70, 92, 116)); d.ellipse([140, 90, 220, 170], fill=(246, 214, 140)); d.rectangle([0, 152, 360, 240], fill=(70, 92, 116)); [d.line([(150 + j * 3, 162 + j * 12), (212 - j * 3, 162 + j * 12)], fill=(236, 200, 140), width=3) for j in range(6)]; d.rectangle([0, 0, 359, 239], outline=(240, 238, 230), width=14); add('post1', im)
    im, d = paper(300, 400, (240, 238, 226), False); r = np.random.default_rng(8)
    for q in range(3): cx, cy = 150, 90 + q * 116; wob(d, [(cx - 70, cy + 20), (cx - 30, cy - 10), (cx + 6, cy), (cx + 34, cy - 30), (cx + 78, cy - 26)], PENCIL, 3); wob(d, [(cx + 6, cy), (cx + 4, cy + 52)], PENCIL, 2); wob(d, [(cx - 6, cy + 2), (cx - 10, cy + 52)], PENCIL, 2); wob(d, [(cx - 70, cy + 20), (cx - 10, cy + 14), (cx + 34, cy - 30)], PENCIL, 2)
    add('storks', im)
    k_ = SX.cloth(512, 512, lambda a, b, x, y: np.where((((x // 32) + (y // 32)) % 2 == 0)[..., None], np.array([.62, .30, .24]), np.where(((y // 32) % 2 == 0)[..., None], np.array([.78, .70, .56]), np.array([.24, .34, .38])))); add('blanket', k_)
    k_ = SX.cloth(512, 340, lambda a, b, x, y: np.where((np.abs(((b * 9) % 1) - .5) < .22)[..., None], np.array([.70, .62, .48]), np.array([.34, .22, .20])) * (1 - .25 * (np.minimum(a, 1 - a) < .02))[..., None]); add('rug', k_)
    im, d = new(64, 64, (250, 250, 250)); add('white', im)
    A.pack(); a = np.asarray(A.im).copy(); m = a[..., 3] > 0; idx = N.distance_transform_edt(~m, return_distances=False, return_indices=True); a[..., :3] = a[..., :3][idx[0], idx[1]]; both(Image.fromarray(a[..., :3]), 'evn_print', 84); json.dump(A.r, open(f'{OUT}/evn_print.json', 'w'), separators=(',', ':')); print(len(A.r))
if __name__ == '__main__':
    for n in sys.argv[1:] or ['sets', 'worn', 'scan', 'prints']: globals()[n]()
