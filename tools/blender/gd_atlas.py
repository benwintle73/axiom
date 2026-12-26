# Picture atlas of chapter 8 (gd_cards.webp, rects in gd_atlas.json): signs, shop names, clock faces, papers, cloth. Common cards are taken over from chapter 2's sheet.
# run: /opt/bl/v/bin/python tools/blender/gd_atlas.py
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import si_tex as Q; from si_tex import *
from in_tex import T
Q.rng = np.random.default_rng(812); rng = Q.rng; MOB = os.path.join(OUT, '../mobile/textures')
A = Atlas(2048, 2048, 'RGBA'); A.K_ = {}
def add(n, im, k=1.): A.q.append((n, (im if k == 1 else im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)).convert('RGBA')))
J = json.load(open(f'{OUT}/si_atlas.json')); old = Image.open(f'{OUT}/si_decals.webp').convert('RGBA')
for n in 'quilt rug1 tartan stripe floral books blob shade crack damp streak rust photo0 photo1 photo2 photo3 photo4 photo5'.split():
    if n not in J['decals']: print('no', n); continue
    r = J['decals'][n]; im = old.crop((round(r[0] * 2048), round((1 - r[3]) * 2048), round(r[2] * 2048), round((1 - r[1]) * 2048))); add(n, im, .75 if n in ('rug1', 'quilt', 'books', 'floral') else 1)
CREAM, GREEN, NAVY, GOLD, BRICK = (240, 234, 216), (38, 72, 58), (34, 50, 74), (196, 158, 84), (150, 62, 46)
def grain(im, k=.05): a = np.asarray(im.convert('RGB')) / 255.; h, w = a.shape[:2]; n = N.gaussian_filter(rng.normal(0, 1, (h, w)), (1, 14)); n /= np.abs(n).max(); return im8(np.clip(a * (1 + n[..., None] * k), 0, 1))
def board(w, h, bg, fg, lines, edge=GOLD):  # painted board: (text, y, size[, font])
    im, d = new(w, h, bg); d.rectangle([9, 9, w - 10, h - 10], outline=edge, width=4); [T(d, (w / 2, y), s, F(f[0] if f else FB, z), fg, 'mm', 3) for s, y, z, *f in lines]; return grain(im)
add('stop', board(420, 420, GREEN, CREAM, [('THE GARDEN', 96, 50), ('NO. 3', 196, 84), ('EVERY DAY', 296, 34, FD), ('NO TICKET REQUIRED', 344, 28, FD)]))
im, d = new(520, 96, (12, 13, 14)); T(d, (22, 48), '3', F(FB, 70), (250, 214, 130), 'lm'); T(d, (104, 48), 'THE GARDEN', F(FB, 58), (250, 214, 130), 'lm', 2); add('blind', im)
im, d = new(120, 120, (0, 0, 0, 0)) if 0 else (Image.new('RGBA', (120, 120), (238, 226, 196, 0)), None); d = ImageDraw.Draw(im); T(d, (60, 62), '3', F(FB, 104), (238, 226, 196, 255), 'mm'); add('num3', im)
for n, s in (('bakery', 'BAKERY'), ('cafe', 'CAFE'), ('market', 'MARKET'), ('school', 'SCHOOL')): bg = dict(bakery=NAVY, cafe=BRICK, market=GREEN, school=(92, 74, 52))[n]; f = F(FB, 92); im, d = new(760, 130, bg); d.rectangle([8, 8, 751, 121], outline=GOLD, width=3); T(d, (380, 66), s, f, CREAM, 'mm', 16); add('s_' + n, grain(im))
im, d = new(760, 130, (150, 168, 166)); T(d, (380, 66), 'LITTLE ONES', F(FB, 88), (174, 188, 184), 'mm', 12); d.rectangle([8, 8, 751, 121], outline=(170, 184, 180), width=3); add('s_shut', grain(im, .09))
im = Image.new('RGBA', (980, 130), (206, 170, 96, 0)); d = ImageDraw.Draw(im); T(d, (490, 66), 'GRAND HOTEL', F(FB, 104), (206, 170, 96, 255), 'mm', 16); add('hotel', im)
# the clock: roman figures. What it shows is modelled
im, d = new(512, 512, (236, 232, 218)); d.ellipse([10, 10, 501, 501], outline=(44, 46, 48), width=7); d.ellipse([74, 74, 437, 437], outline=(70, 72, 74), width=3)
for i in range(60): a = i * np.pi / 30; q = 236 if i % 5 else 240; w = 226 if i % 5 else 214; d.line([(256 + np.sin(a) * w, 256 - np.cos(a) * w), (256 + np.sin(a) * q, 256 - np.cos(a) * q)], fill=(40, 42, 44), width=3 if i % 5 else 8)
for i, s in enumerate(('XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')): a = i * np.pi / 6; t = Image.new('L', (110, 60), 0); T(ImageDraw.Draw(t), (55, 30), s, F(FB, 46), 255, 'mm'); t = t.rotate(-i * 30, expand=True, resample=Image.BICUBIC); im.paste((36, 38, 40), (round(256 + np.sin(a) * 178 - t.width / 2), round(256 - np.cos(a) * 178 - t.height / 2)), t)
add('clock', im)
# papers
im, d = paper(330, 470, (238, 226, 190), False); T(d, (165, 66), 'THURSDAY', F(FB, 52), BRICK, 'mm', 2); d.line([(40, 104), (290, 104)], fill=BRICK, width=4); T(d, (165, 146), 'THE BAND', F(FB, 44), NAVY, 'mm', 2); T(d, (165, 196), 'SIX O\'CLOCK, THE SQUARE', F(FD, 22), INK, 'mm'); d.ellipse([110, 236, 220, 346], outline=GOLD, width=9); d.line([(60, 291), (112, 291)], fill=GOLD, width=9); d.line([(218, 270), (278, 240)], fill=GOLD, width=9); d.line([(218, 312), (278, 342)], fill=GOLD, width=9); [d.line([(142 + i * 22, 262), (142 + i * 22, 236)], fill=GOLD, width=7) for i in range(3)]; T(d, (165, 400), 'EVERY THURSDAY', F(FD, 24), INK, 'mm'); T(d, (165, 432), 'EVERYBODY', F(FD, 24), INK, 'mm'); add('poster', im)
im, d = new(330, 440, (34, 40, 38)); d.rectangle([5, 5, 324, 434], outline=(130, 96, 60), width=9); [hand(d, (165, 32 + i * 49), s, 25, (226, 226, 214), 3, a='m') for i, s in enumerate(('TODAY', '', 'SOUP', 'LEMON CAKE', 'COFFEE', '', 'IT IS ALL', 'YOURS'))]; add('menu', im)
im, d = paper(300, 170, (222, 204, 160), False); T(d, (150, 32), 'CLOAKROOM', F(FB, 30), BRICK, 'mm', 3); T(d, (150, 104), '47', F(FB, 104), INK, 'mm'); d.line([(262, 0), (262, 170)], fill=(180, 160, 120), width=2); add('ticket', im)
im, d = new(560, 230, (40, 62, 54)); d.rectangle([8, 8, 551, 221], outline=CREAM, width=4); T(d, (280, 66), 'WELCOME TO THE GARDEN', F(FB, 36), CREAM, 'mm', 1); T(d, (280, 124), 'PLEASE MIND THE WET STEP', F(FD, 27), CREAM, 'mm'); T(d, (280, 172), 'THE GATE IS NOT LOCKED', F(FD, 27), CREAM, 'mm'); add('welcome', grain(im))
for i, s in enumerate(('ELSIE', 'TOBIAS', 'NOOR', 'HENRY', 'MAEVE', 'IVO', 'ROSA', 'SAM', 'LILY', 'OTTO', 'WREN', 'FINN', 'ADA', 'THEO', 'JOSS', 'MAREN')): im, d = paper(150, 46, [(244, 236, 214), (226, 238, 228), (240, 226, 222), (224, 232, 242)][i % 4], False); hand(d, (75, 12), s, 22, [(60, 74, 128), (150, 62, 46), (52, 104, 74)][i % 3], 3, a='m'); add(f'peg{i}', im)
def kid(seed, what):
    im, d = paper(230, 170, (246, 242, 230), False); C = [(214, 92, 60), (70, 130, 80), (70, 100, 170), (228, 178, 60), (120, 80, 60)]
    if what == 0: wob(d, [(20, 140), (210, 136)], C[1], 6); wob(d, [(60, 138), (60, 84), (120, 84), (120, 138)], C[0], 5); wob(d, [(52, 86), (90, 50), (128, 86)], C[4], 5); d.ellipse([168, 18, 204, 54], outline=C[3], width=5); [wob(d, [(150 + i * 14, 136), (150 + i * 14, 108)], C[1], 4) for i in range(4)]
    if what == 1: [(d.ellipse([40 + i * 52 - 12, 50 + (i % 2) * 24, 40 + i * 52 + 12, 74 + (i % 2) * 24], outline=C[4], width=4), wob(d, [(40 + i * 52, 74 + (i % 2) * 24), (40 + i * 52, 122)], C[i % 4], 5), wob(d, [(26 + i * 52, 92), (54 + i * 52, 92)], C[i % 4], 4), wob(d, [(30 + i * 52, 146), (40 + i * 52, 122), (50 + i * 52, 146)], C[i % 4], 4)) for i in range(4)]
    if what == 2: wob(d, [(30, 100), (200, 100), (180, 134), (54, 134)], C[2], 5, close=True); wob(d, [(112, 100), (112, 26), (164, 84), (112, 84)], C[0], 5); wob(d, [(8, 148), (60, 142), (110, 150), (220, 144)], C[2], 5)
    return im
for i in range(3): add(f'kid{i}', kid(i, i))
im, d = new(460, 340, (150, 182, 206)); yy, xx = np.mgrid[:340, :460] / 340.; f = u(spec(1.8, 1))[:340, :460]; r1 = .52 - .28 * np.exp(-((xx - .5) / .22) ** 2) + f * .10; r2 = .66 - .18 * np.exp(-((xx - 1.05) / .3) ** 2) + f * .08; a = np.ones((340, 460, 3)) * (.62, .74, .82) * (1.12 - yy * .25)[..., None]
a[yy > r1] = (.80, .82, .84); a[(yy > r1 + .10 + f * .1)] = (.42, .46, .50); a[yy > r2] = (.24, .36, .22); a[yy > .82 + .05 * f] = (.46, .56, .26); a *= (.92 + .16 * u(spec(1., 8))[:340, :460])[..., None]; add('scape', im8(N.gaussian_filter(np.clip(a, 0, 1), (1.2, 1.2, 0))))
im, d = paper(300, 400); [([d.line([(24, 44 + j * 62 + i * 7), (276, 44 + j * 62 + i * 7)], fill=GREY, width=1) for i in range(5)], [(d.ellipse([x, y, x + 9, y + 7], fill=INK), d.line([(x + 8, y + 3), (x + 8, y - 22)], fill=INK, width=2)) for x, y in ((40 + k * 24, 42 + j * 62 + int(rng.integers(0, 6)) * 4) for k in range(10))]) for j in range(5)]; add('music', im)
# ---- the pass
add('halt', board(620, 170, NAVY, CREAM, [('HIGH PASS', 66, 72), ('ELEV. 6,340 FT', 130, 30, FD)], CREAM))
im, d = paper(420, 300, (228, 226, 214), False); T(d, (210, 34), 'POINTS AND SIGNALS', F(FB, 26), INK, 'mm', 1); d.line([(40, 180), (380, 180)], fill=INK, width=7); d.line([(150, 180), (220, 120), (330, 120)], fill=INK, width=7); d.line([(220, 180), (290, 240), (350, 240)], fill=INK, width=7); [(d.ellipse([x - 15, y - 15, x + 15, y + 15], fill=BRICK), T(d, (x, y), s, F(FB, 22), CREAM, 'mm')) for x, y, s in ((150, 180, '1'), (220, 180, '2'))]; T(d, (64, 214), 'GALLERY', F(FD, 17), INK, 'mm'); T(d, (330, 152), 'YARD', F(FD, 17), INK, 'mm'); add('diagram', im)
im, d = new(380, 250, (188, 40, 30)); d.rectangle([8, 8, 371, 241], outline=CREAM, width=5); T(d, (190, 52), 'LINE HOLD', F(FB, 50), CREAM, 'mm', 2); [T(d, (190, 112 + i * 38), s, F(FD, 21), CREAM, 'mm') for i, s in enumerate(('STOPS EVERY UNIT', 'ON THIS SECTION.', 'A PERSON MUST TURN THE KEY.'))]; add('hold', grain(im))
im, d = new(300, 300, (232, 190, 40)); d.polygon([(150, 26), (276, 250), (24, 250)], outline=INK, fill=(240, 236, 220)); d.line([(150, 26), (276, 250), (24, 250), (150, 26)], fill=(24, 26, 28), width=12); [d.ellipse([x, y, x + s, y + s], fill=(24, 26, 28)) for x, y, s in ((96, 190, 34), (136, 150, 28), (150, 206, 30), (186, 196, 20))]; add('slide', im)
for s in '1234': im, d = new(80, 80, (232, 228, 210)); T(d, (40, 42), s, F(FB, 62), INK, 'mm'); add('no' + s, im)
im, d = new(360, 90, (232, 228, 210)); T(d, (180, 46), 'SOUTH', F(FB, 62), INK, 'mm', 4); add('south', im); im, d = new(360, 90, (232, 228, 210)); T(d, (180, 46), 'NORTH', F(FB, 62), INK, 'mm', 4); add('north', im)
im = Image.new('RGBA', (128, 128), (214, 210, 196, 0)); d = ImageDraw.Draw(im); [d.line([(64 + np.cos(a) * r0, 64 + np.sin(a) * r0), (64 + np.cos(a + k) * r1_, 64 + np.sin(a + k) * r1_)], fill=(214, 210, 196, 120), width=1) for a in np.arange(9) * .698 for r0, r1_, k in ((4, 62, 0), (24, 24, .698), (42, 42, .698), (58, 58, .698))]; add('web', im)
A.pack(); a = np.asarray(A.im).copy(); m = a[..., 3] > 0; idx = N.distance_transform_edt(~m, return_distances=False, return_indices=True); a[..., :3] = a[..., :3][idx[0], idx[1]]; im = Image.fromarray(a); im.save(f'{OUT}/gd_cards.webp', quality=84, method=6, exact=True); im.resize((1024, 1024), Image.LANCZOS).save(f'{MOB}/gd_cards.webp', quality=82, method=6, exact=True); json.dump({'signs': J['signs'], 'decals': A.r}, open(f'{OUT}/gd_atlas.json', 'w'), separators=(',', ':')); print(len(A.r), os.path.getsize(f'{OUT}/gd_cards.webp') // 1024)
if len(sys.argv) > 1: b = Image.new('RGB', (2048, 2048), (90, 120, 90)); b.paste(A.im, (0, 0), A.im); b.resize((1400, 1400)).save(sys.argv[1])
