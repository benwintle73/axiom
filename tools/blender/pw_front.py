# Chapter 14: the fronts of the avenue. Meshes: wn ws en es (west/east, north/south half), nend (the arcade), send (the two ends by the lobby and the lobby's own face), cross (the side street and what stands in it), roofs.
from pw_kit import *
FL = 3.4
# ================ upper floors
def upwin(M, x, y, w, h, tint, k, kind=1, z=-.18, stone=PST, style=0, sill=True, bars=1, box=None, awn=None):
    room_(M, x, y, w, h, kind, k, z - .02, .3 + .4 * ((k * 7) % 5) / 4, .22); a, b = x - w / 2, x + w / 2; rectf(M, a, b, y, y + h, .07, z - .03, z + .05, 'gloss', tint)
    if style == 0: M.b2((a + .07, y + h * .52 - .03, z - .03), (b - .07, y + h * .52 + .03, z + .035), 'gloss', tint, 0); LO or bars and M.b2((x - .016, y + h * .55, z - .02), (x + .016, y + h - .07, z + .018), 'gloss', tint, 0)
    elif style == 1: [M.b2((x + s * w * .25 - .03, y + .07, z - .03), (x + s * w * .25 + .03, y + h - .07, z + .035), 'gloss', tint, 0) for s in (-1, 1)]; [M.b2((x + s * w * .385 - w * .115, y + h * .5 - .02, z - .02), (x + s * w * .385 + w * .115, y + h * .5 + .02, z + .025), 'gloss', tint, 0) for s in (-1, 1)]
    else: M.b2((x - .035, y + .07, z - .03), (x + .035, y + h - .07, z + .04), 'gloss', tint, 0); LO or [M.b2((a + .07, y + h * q - .014, z - .02), (b - .07, y + h * q + .014, z + .018), 'gloss', tint, 0) for q in (.3, .62)]
    if sill: M.b2((a - .10, y - .13, z), (b + .10, y, .09), 'stone', stone, .015)
    if box:
        M.b2((a + .03, y + .0, .0), (b - .03, y + .20, .24), 'gloss', box[0], .01); n = max(2, int(w / (.34 if not LO else .7))); r = rr(k + 5)
        for i in range(n): q = a + .12 + (w - .24) * i / (n - 1); lf(M, (q, y + .16, .12 + r.uniform(-.04, .05)), r.uniform(.36, .50), box[1][i % len(box[1])], r.uniform(-.5, .5), r.uniform(-.1, .25)); not LO and i % 2 and lf(M, (q, y - .18, .25), .36, 'ivy', r.uniform(-.4, .4), .06)
def upper(M, W, nb, nf, st, seed, y0=5., x0=None):  # nf storeys of 3.4 m on a front W wide with nb bays
    r = rr(seed); x0 = -W / 2 if x0 is None else x0; mat, tint, trim, frame, style = st['mat'], st['tint'], st['trim'], st['frame'], st.get('win', 0); bw = W / nb; top = y0 + nf * FL; ho = []; kinds = st.get('kinds', (1, 2, 3, 5, 1, 0))
    pier = st.get('pier', 0); ww = min(bw - (.9 if style == 1 else 1.05), {0: 1.35, 1: 2.7, 2: 1.9}[style]); pair = style == 0 and bw > 3.6; arch = st.get('arch')
    for f in range(nf):
        y = y0 + f * FL + (.75 if style != 1 else .85); h = 2.05 if style != 1 else 1.95
        if arch and f == nf - 1: h = 1.95
        for i in range(nb):
            c = x0 + bw * (i + .5)
            for d in ((-.86, .86) if pair else (0,)): ho.append((c + d - ww / 2, c + d + ww / 2, y, y + h, f, i, c + d))
    skin(M, x0, x0 + W, y0, top, [q[:4] for q in ho], mat, tint, 0., .18, rmat=st.get('rev', mat), step=3.4)
    fbox = st.get('box'); used = 0
    for a, b, y, y1, f, i, c in ho:
        k = int(r.integers(1, 60)); bx_ = fbox if fbox and (f < 3) and r.random() < .55 else None; upwin(M, c, y, b - a, y1 - y, frame, k, int(kinds[int(r.integers(len(kinds)))]), stone=trim, style=style, bars=st.get('bars', 1), box=bx_)
        w = b - a; yt = y1
        if arch and f == nf - 1:  # a half round hood over the top windows
            n = 9 if not LO else 5; A = np.linspace(0, np.pi, n); grid(M, [[(c + q * math.cos(a_), yt + .02 + (q - .0) * math.sin(a_) * .62, z) for a_ in A] for q, z in ((w / 2 + .02, .02), (w / 2 + .02, .09), (w / 2 + .24, .09), (w / 2 + .24, .0))], 'stone', trim, (0, 0, 1), ang=30); M.add([(c, yt + .02, .012)] + [(c + (w / 2 + .03) * math.cos(a_), yt + .02 + (w / 2 + .03) * math.sin(a_) * .62, .012) for a_ in A], [[0, j + 1, j + 2] for j in range(n - 1)], 'terr', st.get('tymp', trim))
        elif st.get('lintel') == 'key':
            M.b2((a - .14, yt, 0), (b + .14, yt + .24, .05), 'stone', trim, .012); LO or M.add([(c - .10, yt - .03, .10), (c + .10, yt - .03, .10), (c + .15, yt + .32, .10), (c - .15, yt + .32, .10), (c - .10, yt - .03, 0), (c + .10, yt - .03, 0), (c + .15, yt + .32, 0), (c - .15, yt + .32, 0)], [[0, 1, 2, 3], [1, 5, 6, 2], [4, 0, 3, 7], [3, 2, 6, 7], [4, 5, 1, 0]], 'stone', trim, ang=20)
        elif st.get('lintel') == 'soldier': M.b2((a - .10, yt, 0), (b + .10, yt + .24, .025), mat, st.get('soldier', tint), 0)
        elif st.get('lintel') == 'hood': mould(M, a - .16, b + .16, [(yt + .02, .0), (yt + .04, .06), (yt + .14, .07), (yt + .18, .16), (yt + .24, .18), (yt + .27, .0)], 'stone', trim)
    if pier:
        for i in range(nb + 1): c = x0 + bw * i; a, b = max(x0, c - .26), min(x0 + W, c + .26); M.b2((a, y0 + .1, 0), (b, top - .02, .12), mat, st.get('ptint', tint), 0); LO or M.b2((a - .02, top - .75, 0), (b + .02, top - .45, .17), 'stone', trim, .02); M.b2((a - .02, y0 + .1, 0), (b + .02, y0 + .5, .16), 'stone', trim, .02)
    if st.get('spandrel') and not LO:
        for f in range(1, nf):
            for i in range(nb): c = x0 + bw * (i + .5); rectf(M, c - ww / 2, c + ww / 2, y0 + f * FL - .30, y0 + f * FL + .52, .06, 0, .035, 'terr', trim); M.box((c, y0 + f * FL + .11, .02), (.34, .34, .05), 'terr', trim, .01, (0, 0, np.pi / 4))
    for f in st.get('bands', ()): y = y0 + f * FL; mould(M, x0, x0 + W, [(y - .16, .0), (y - .14, .06), (y - .04, .08), (y, .15), (y + .06, .16), (y + .10, .0)], 'stone', trim, False)
    # cornice and parapet
    ch = st.get('cornice', .62); prof = [(top - .10, .0), (top - .08, .07), (top + .10, .09), (top + .14, .20), (top + ch * .5, .24), (top + ch * .55, ch * .85), (top + ch * .85, ch * .95), (top + ch, ch * 1.02), (top + ch + .03, .0)]; mould(M, x0, x0 + W, prof, 'stone' if st.get('cmat') is None else st['cmat'], st.get('ctint', trim))
    if not LO:
        n = int(W / .62); [M.b2((x0 + (i + .5) * W / n - .075, top + .12, .15), (x0 + (i + .5) * W / n + .075, top + ch * .54, ch * .72), st.get('cmat', 'stone'), st.get('ctint', trim), .01) for i in range(n)]
    M.b2((x0, top + ch * .5, -.4), (x0 + W, top + ch + .42, -.02), mat, tint, 0); M.b2((x0 - .02, top + ch + .42, -.45), (x0 + W + .02, top + ch + .50, .04), 'stone', trim, 0)
    if st.get('ped'): c = x0 + W / 2; M.add([(c - 2.2, top + ch + .5, .02), (c + 2.2, top + ch + .5, .02), (c, top + ch + 1.45, .02), (c - 2.2, top + ch + .5, -.4), (c + 2.2, top + ch + .5, -.4), (c, top + ch + 1.45, -.4)], [[0, 1, 2], [1, 4, 5, 2], [3, 0, 2, 5]], 'stone', trim, ang=20)
    return top + ch + .5
def balcony(M, x, y, w, d=.95, tint=IRN, fl_=('fl_cosmos', 'fl_aster', 'grass0')):
    M.b2((x - w / 2, y - .14, 0), (x + w / 2, y, d), 'stone', PST, .02); [M.b2((x + s * (w / 2 - .25) - .06, y - .5, 0), (x + s * (w / 2 - .25) + .06, y - .14, d * .6), 'stone', PST, .03) for s in (-1, 1)]; M.b2((x - w / 2 + .03, y + .98, d - .07), (x + w / 2 - .03, y + 1.03, d - .02), 'gloss', tint, 0); [M.b2((x + s * (w / 2 - .055) - .025, y + .98, 0), (x + s * (w / 2 - .055) + .025, y + 1.03, d - .02), 'gloss', tint, 0) for s in (-1, 1)]
    n = int(w / (.115 if not LO else .3)); [M.b2((x - w / 2 + .045 + (w - .09) * i / n - .007, y, d - .052), (x - w / 2 + .045 + (w - .09) * i / n + .007, y + .98, d - .038), 'gloss', tint, 0) for i in range(n + 1)]; [[M.b2((x + s * (w / 2 - .055) - .007, y, d * j / 7 - .007), (x + s * (w / 2 - .055) + .007, y + .98, d * j / 7 + .007), 'gloss', tint, 0) for j in range(1, 7, 1 if not LO else 3)] for s in (-1, 1)]
    for i in range(int(w / .55)): lf(M, (x - w / 2 + .35 + i * .55, y + .0, d - .2), .75, fl_[i % len(fl_)], .3 * (-1) ** i, .1)
# ================ what lies in the windows. Each: goods(M, a, b, r) between x a..b, behind the glass (z -.16 .. -1.12), on a floor at y .60
Y0 = .60; PASTEL = ('#c9805a', '#7fa39a', '#d9b45a', '#a8b9c4', '#8e3a2c', '#efe6d2', '#51705c')
def stand(M, x, z, h, w=.34, tint=CRM, y=Y0): M.b2((x - w / 2, y, z - w / 2), (x + w / 2, y + h, z + w / 2), 'goods', tint, .008); return y + h
def vase(M, x, y, z, s, tint, k=0): P = [[(.06, 0), (.10, .10), (.11, .20), (.05, .32), (.045, .36), (.06, .38)], [(.05, 0), (.075, .04), (.13, .16), (.10, .26), (.03, .30), (.03, .40), (.045, .42)], [(.09, 0), (.12, .06), (.125, .14), (.11, .17)], [(.04, 0), (.05, .02), (.02, .04), (.02, .08), (.13, .16), (.15, .19)]][k % 4]; M.lathe([(a * s, b * s) for a, b in P], 14, 'goods', tint, (x, y, z), ang=60)
def fruit(M, x, y, z, w, d, tint, seed, rad=.042, tilt=.30):  # a crate of them, tipped to the street
    r = rr(seed); Q = Mesh('f'); [Q.b2((s * w / 2 - .008, 0, -d / 2), (s * w / 2 + .008, .12, d / 2), 'wood', OAK, 0) for s in (-1, 1)]; [Q.b2((-w / 2, 0, s * d / 2 - .008), (w / 2, .12, s * d / 2 + .008), 'wood', OAK, 0) for s in (-1, 1)]; Q.quad((0, .085, 0), w, d, 'goods', [0, 0, 1, 1], (-P2, 0, 0), tuple(srgb(tint) * .35)); nx, nz = max(2, int(w / rad / 2.05)), max(2, int(d / rad / 2.05))
    if not LO:
        for i in range(nx):
            for j in range(nz): bump(Q, (-w / 2 + (i + .5) * w / nx + r.normal(0, .004), .105 + r.uniform(0, .018), -d / 2 + (j + .5) * d / nz), rad * r.uniform(.9, 1.05), 'goods', tuple(np.clip(srgb(tint) * r.uniform(.75, 1.25), 0, 1)), 7, 1, 4)
    else:
        for i in range(max(2, nx // 2)):
            for j in range(max(1, nz // 2)): bump(Q, (-w / 2 + (i + .5) * w / max(2, nx // 2), .09, -d / 2 + (j + .5) * d / max(1, nz // 2)), rad * 1.7, 'goods', tint, 5, .8, 3)
    turn(M, Q, (x, y, z), (tilt, 0, 0))
def loaf(M, x, y, z, k=0, yaw=0.):
    Q = Mesh('l')
    if k == 0: loft(Q, [((t * .13, .045, 0), .001 + .05 * (1 - abs(t) ** 3) ** .5, .001 + .055 * (1 - abs(t) ** 3) ** .5) for t in np.linspace(-1, 1, 7)], 'goods', '#b9773a', 9); LO or [Q.box((q * .06, .092, 0), (.012, .008, .07), 'goods', '#e8c48a', .003, (0, .5, 0)) for q in (-1, 0, 1)]
    elif k == 1: bump(Q, (0, .045, 0), .085, 'goods', '#a5622e', 12, .55); LO or [Q.box((q * .035, .088, 0), (.010, .008, .10), 'goods', '#ecd2a2', .003, (0, .7, 0)) for q in (-1, 0, 1)]
    elif k == 2: Q.lathe([(.05, 0), (.062, .02), (.06, .04), (.03, .055), (.001, .058)], 12, 'goods', '#c98a48'); Q.lathe([(.038, .046), (.02, .058), (.001, .06)], 10, 'goods', '#f3e8d4')
    else: Q.lathe([(.11, 0), (.112, .005), (.10, .008), (.10, .085), (.095, .095), (.001, .097)], 20, 'goods', ('#f3df86', '#8a4a34', '#f3ece0')[k % 3]); LO or [bump(Q, (.078 * math.cos(a), .105, .078 * math.sin(a)), .013, 'goods', '#fbf4e2' if k % 3 != 2 else '#c4405a', 6, 1, 4) for a in np.arange(9) * .698]
    M.merge(Q, (x, y, z), yaw)
def cakestand(M, x, y, z, h, k): M.lathe([(.075, 0), (.07, .012), (.015, .03), (.013, h - .03), (.05, h - .012), (.145, h - .006), (.145, h)], 18, 'goods', WHI, (x, y, z)); loaf(M, x, y + h, z, k)
def form(M, x, z, tint, y=Y0, coat=True, scarf=None, s=1.):  # a dressmaker's figure in a coat
    P = [(.86, .20, .13), (.95, .175, .12), (1.06, .145, .105), (1.22, .19, .13), (1.36, .215, .12), (1.44, .16, .085), (1.48, .06, .055), (1.56, .05, .05)]; lo_ = [(.42, .27, .20), (.6, .245, .18)] if coat else [(.60, .19, .13)]
    loft(M, [((x, y + a * s - .30, z), b * s, c * s, 2.4) for a, b, c in lo_ + P], 'fabric' if False else 'goods', tint, 14, ang=60); M.cyl((x, y, z), (x, y + .32 * s, z), .014, 7, 'metal', BRS); M.lathe([(.16, 0), (.15, .02), (.03, .035)], 14, 'metal', BRS, (x, y, z)); M.lathe([(.035, 0), (.03, .03), (.012, .06), (.001, .08)], 9, 'wood', OAK, (x, y + 1.24 * s, z))
    if coat: M.b2((x - .008, y + .16, z + .13 * s), (x + .008, y + 1.05, z + .15 * s), 'goods', tuple(srgb(tint) * .5), 0); [loft(M, [((x + q * .20 * s, y + 1.06 * s, z), .055, .06), ((x + q * .27 * s, y + .80 * s, z + .02), .05, .055), ((x + q * .28 * s, y + .50 * s, z + .05), .042, .045)], 'goods', tint, 8) for q in (-1, 1)]
    if scarf: loft(M, [((x, y + 1.14, z), .10, .09), ((x, y + 1.19, z), .085, .075)], 'goods', scarf, 10); M.b2((x + .03, y + .70, z + .13), (x + .13, y + 1.14, z + .155), 'goods', scarf, .01)
def g_grocer(M, a, b, r):
    W = b - a; n = max(2, int(W / .52)); T_ = ('#c8402e', '#e08a2e', '#d8c23c', '#7f9f3a', '#8c2f4a', '#e6b04a')
    for i in range(n): x = a + .28 + (W - .56) * i / (n - 1); fruit(M, x, Y0 + .10, -.42, .44, .36, T_[(i + int(a * 3)) % 6], int(r.integers(99))); fruit(M, x, Y0 + .34, -.82, .44, .36, T_[(i * 2 + 3 + int(a * 3)) % 6], int(r.integers(99))); pc(M, (x, Y0 + .20, -.225), .15, ('tag0', 'tag1')[i % 2], (-.2, 0, 0), mat='gcards')
    M.b2((a + .04, Y0, -.62), (b - .04, Y0 + .30, -1.05), 'wood', TIM, 0)
def g_wine(M, a, b, r):
    n = int((b - a) / .16)
    for j in range(2):
        y = Y0 + .22 * (j + 1); M.b2((a + .05, y - .03, -.42 - .35 * j), (b - .05, y, -.80 - .35 * j), 'wood', TIM, 0); M.b2((a + .05, Y0, -.44 - .35 * j), (b - .05, y - .03, -.47 - .35 * j), 'wood', TIM, 0)
        for i in range(n if not LO else n // 2): x = a + .14 + (b - a - .28) * i / max(1, (n if not LO else n // 2) - 1); t = ('#1f3a28', '#3a1620', '#c9b264', '#20301e')[int(r.integers(4))]; M.lathe([(.037, 0), (.037, .19), (.014, .235), (.013, .30), (.001, .302)], 9, 'gloss', t, (x, y, -.56 - .35 * j)); M.quad((x, y + .09, -.56 - .35 * j + .0385), .05, .07, 'gcards', list(PC[('lab0', 'lab1')[i % 2]]), (0, 0, 0), ao=1.)
def g_books(M, a, b, r):
    x = a + .22; i = 0
    while x < b - .15:
        h = stand(M, x, -.45 - .3 * (i % 2), (.10, .34, .20)[i % 3], .30, TIM); pc(M, (x, h + .17, -.42 - .3 * (i % 2)), .22, f'cover{(i + int(a * 2)) % 6}', (-.22, 0, 0), mat='gcards'); LO or M.box((x, h + .165, -.435 - .3 * (i % 2)), (.215, .30, .03), 'goods', '#e9e2d0', 0, (-.22, 0, 0)); [M.box((x + .23, Y0 + .02 + .036 * q, -.6), (.20, .034, .27), 'goods', PASTEL[int(r.integers(7))], .004, (0, r.normal(0, .12), 0)) for q in range(int(r.integers(2, 7)))]; x += .47; i += 1
    M.b2((a + .05, Y0 + 1.1, -1.12), (b - .05, Y0 + 1.13, -.9), 'wood', TIM, 0); M.quad(((a + b) / 2, Y0 + 1.27, -.93), b - a - .16, .28, 'gcards', list(PC['books0']), ao=1.); M.quad(((a + b) / 2, Y0 + 1.63, -.93), b - a - .16, .28, 'gcards', list(PC['books1']), ao=1.); M.b2((a + .05, Y0 + 1.46, -1.12), (b - .05, Y0 + 1.49, -.9), 'wood', TIM, 0)
def g_gym(M, a, b, r):
    M.b2((a + .1, Y0, -.9), (b - .1, Y0 + .06, -.3), 'goods', '#26282a', 0); n = int((b - a) / .36)
    for i in range(n): x = a + .28 + (b - a - .56) * i / max(1, n - 1); s = .8 + .12 * (i % 4); t = ('#d8442c', '#e8b030', '#3a7ab0', '#303438')[i % 4]; bump(M, (x, Y0 + .06 + .10 * s, -.5), .10 * s, 'goods', t, 12); M.tube([(x + .062 * s * math.cos(q), Y0 + .14 + (.10 + .085 * math.sin(q)) * s, -.5) for q in np.linspace(-.35, 3.5, 9)], .014, 6, 'goods', t)
    [M.cyl((a + .3, Y0 + .55 + .4 * j, -.95), (b - .3, Y0 + .55 + .4 * j, -.95), .016, 8, 'metal', '#c9cdd0') for j in range(2)]; [[M.cyl((c + q * .03 - .012, Y0 + .55 + .4 * j, -.95), (c + q * .03 + .012, Y0 + .55 + .4 * j, -.95), .17 - .02 * abs(q), 18, 'goods', ('#d8442c', '#202326')[q % 2]) for q in range(3)] for j in range(2) for c in (a + .42, b - .48)]; [M.b2((c - .03, Y0, -1.06), (c + .03, Y0 + 1.5, -1.0), 'metal', '#50555a', 0) for c in (a + .6, b - .6)]
def g_optics(M, a, b, r):
    n = max(3, int((b - a) / .42))
    for i in range(n):
        x = a + .24 + (b - a - .48) * i / (n - 1); h = stand(M, x, -.45 - .28 * (i % 2), .28 + .2 * (i % 3), .22, ('#f4f1ea', '#dfe9ea')[i % 2]); t = ('#6a3a22', '#20242a', '#c9a24a', '#8a2a34')[i % 4]
        for q in (-1, 1): M.tube([(x + q * .038 + .030 * math.cos(w), h + .045 + .026 * math.sin(w), -.36 - .28 * (i % 2)) for w in np.linspace(0, 6.283, 13 if not LO else 7)], .0045, 5, 'goods', t); LO or M.tube([(x + q * .068, h + .05, -.36 - .28 * (i % 2)), (x + q * .070, h + .05, -.46 - .28 * (i % 2)), (x + q * .070, h + .03, -.49 - .28 * (i % 2))], .003, 4, 'goods', t)
        M.b2((x - .012, h + .046, -.362 - .28 * (i % 2)), (x + .012, h + .052, -.357 - .28 * (i % 2)), 'goods', t, 0)
def g_cafe(M, a, b, r):
    M.b2((a + .08, Y0 + .30, -.85), (b - .08, Y0 + .34, -.35), 'wood', OAK, .008); [M.b2((c - .03, Y0, -.80), (c + .03, Y0 + .30, -.40), 'wood', OAK, 0) for c in (a + .2, b - .2)]; y = Y0 + .34; n = max(3, int((b - a) / .40))
    for i in range(n):
        x = a + .30 + (b - a - .6) * i / (n - 1); k = i % 4
        if k == 0: cakestand(M, x, y, -.60, .16, 4)
        elif k == 1: M.lathe([(.075, 0), (.08, .008), (.05, .012), (.045, .015), (.052, .06), (.056, .075), (.050, .075), (.046, .03)], 14, 'goods', WHI, (x, y, -.52)); M.lathe([(.075, 0), (.08, .008), (.05, .012), (.045, .015), (.052, .06), (.056, .075), (.050, .075), (.046, .03)], 14, 'goods', '#7fa39a', (x + .10, y, -.68))
        elif k == 2: M.lathe([(.055, 0), (.075, .10), (.08, .10), (.07, .10)], 12, 'goods', TER, (x, y, -.6)); clump(M, (x, y + .06, -.6), .36, 'fern', 3)
        else: cakestand(M, x, y, -.60, .22, 3)
def g_pharm(M, a, b, r):
    n = max(3, int((b - a) / .36))
    for i in range(n):
        x = a + .22 + (b - a - .44) * i / (n - 1); h = stand(M, x, -.5, (.16, .36)[i % 2], .24, '#e8efe8')
        if i % 2: M.lathe([(.07, 0), (.10, .06), (.11, .18), (.05, .28), (.045, .32), (.06, .33), (.02, .38), (.03, .42), (.001, .45)], 14, 'gloss', ('#2f8a5a', '#c8742e', '#2f6a9a')[i // 2 % 3], (x, h, -.5))
        else: [M.b2((x - .09 + .062 * q, h, -.55), (x - .09 + .062 * q + .054, h + .13 + .02 * (q % 2), -.45), 'goods', ('#f4f1ea', '#a8cbb8', '#e4b9a0')[q % 3], .003) for q in range(3)]
def g_flowers(M, a, b, r):
    n = max(3, int((b - a) / .34)); F_ = ('fl_dahlia', 'fl_cosmos', 'fl_susan', 'fl_aster', 'fl_salvia')
    for i in range(n): x = a + .22 + (b - a - .44) * i / (n - 1); z = -.42 - .36 * (i % 2); h = Y0 if not i % 2 else stand(M, x, z, .26, .30, TIM); M.lathe([(.085, 0), (.12, .26), (.128, .26), (.118, .25)], 14, 'metal', ('#c9cdc8', '#b9a07a')[i % 2], (x, h, z)); clump(M, (x, h + .12, z), .58, F_[(i + int(a * 5)) % 5], 4, i, .05, .22)
def g_glass(M, a, b, r):
    T_ = ('#d85a3a', '#e8b23c', '#3a7fa8', '#4f9a6a', '#8a5aa8', '#e8e2d0'); c = (a + b) / 2; w, h = min(1.1, b - a - .3), 1.7; nx, ny = 5, 8
    for i in range(nx):
        for j in range(ny): u, v = i - (nx - 1) / 2, j - 3.; q = math.hypot(u * 1.1, v); k = 1 if q < 1.2 else 0 if q < 2.4 else 3 if v < -1.4 else 2 if (i + j) % 3 else 5; M.quad((c + u * w / nx, Y0 + .25 + (j + .5) * h / ny, -.62), w / nx - .014, h / ny - .014, 'gcards', [PC['white'][0] + .004, PC['white'][1] + .01, PC['white'][2] - .004, PC['white'][3] - .01], tint=T_[k], ao=1.)
    M.b2((c - w / 2 - .05, Y0 + .2, -.68), (c + w / 2 + .05, Y0 + .3 + h, -.635), 'goods', '#26282a', 0); [M.box((a + .16 + .05 * q, Y0 + .6, -.9), (.012, 1.2, .75), 'gloss', '#a9c9c4', 0, (0, .5, .08)) for q in range(3 if b - a > 1.5 else 0)]
def g_bakery(M, a, b, r):
    for j, (z, y) in enumerate(((-.40, Y0 + .10), (-.75, Y0 + .38))):
        M.b2((a + .06, y - .02, z - .17), (b - .06, y, z + .15), 'wood', OAK, 0); M.b2((a + .06, Y0, z - .17), (b - .06, y - .02, z - .14), 'wood', OAK, 0); n = int((b - a) / .26)
        for i in range(n): x = a + .20 + (b - a - .4) * i / max(1, n - 1); k = (i + j) % 5; loaf(M, x, y, z, (0, 1, 2, 5, 0)[k] if j == 0 else (3, 1, 0, 4, 1)[k], r.uniform(-.4, .4) + (P2 if k == 0 else 0)); not LO and k == 0 and loaf(M, x + .02, y + .075, z, 0, P2 + .2)
def g_beauty(M, a, b, r):
    c = (a + b) / 2; M.cyl((c, Y0 + .95, -.95), (c, Y0 + .95, -.93), .40, 28, 'metal', '#e6c9a0'); M.cyl((c, Y0 + .95, -.935), (c, Y0 + .95, -.925), .36, 28, 'metal', '#dfe6e8'); n = int((b - a) / .24)
    for i in range(n): x = a + .16 + (b - a - .32) * i / max(1, n - 1); z = -.42 - .22 * (i % 2); h = stand(M, x, z, .08 + .12 * (i % 3), .18, ('#f3e4da', '#e9cfc0')[i % 2]); M.lathe([(.032, 0), (.034, .07), (.02, .085), (.02, .10), (.024, .10), (.024, .135), (.001, .137)], 10, 'goods', ('#d99a88', '#f4f1ea', '#c9a56a')[i % 3], (x, h, z))
    for q in (a + .22, b - .22): M.lathe([(.09, 0), (.12, .22), (.13, .22), (.12, .2)], 12, 'goods', WHI, (q, Y0, -.86)); clump(M, (q, Y0 + .16, -.86), .75, 'olive', 4, 1, .04, .25)
def g_clothes(M, a, b, r):
    n = max(1, int((b - a) / .62)); T_ = ('#8a6a4a', '#39505c', '#a8583c', '#51634a', '#d6c6a4'); [form(M, a + (b - a) * (i + .5) / n, -.62 - .1 * (i % 2), T_[(i + int(abs(a) * 3)) % 5], scarf=(None, '#d9b45a', '#a8b9c4')[i % 3]) for i in range(n)]
def g_tints(M, a, b, r):
    n = int((b - a) / .20)
    for i in range(n): x = a + .16 + (b - a - .32) * i / max(1, n - 1); t = ('#1d2a30', '#3f6f5a', '#b88a3a', '#6f4a7a', '#2f5f8a', '#8a3a34')[i % 6]; M.cyl((x, Y0, -.55), (x, Y0 + 1.0 + .16 * (i % 3), -.60), .055, 12, 'gloss', t); M.cyl((x, Y0 + 1.0 + .16 * (i % 3), -.60), (x, Y0 + 1.06 + .16 * (i % 3), -.60), .030, 8, 'goods', '#c9b28a')
def g_tessera(M, a, b, r):
    n = max(3, int((b - a) / .36))
    for i in range(n): x = a + .22 + (b - a - .44) * i / (n - 1); h = stand(M, x, -.42 - .3 * (i % 2), (.06, .34, .18, .5)[i % 4], .28, ('#efe6d2', '#cdbfa6')[i % 2]); vase(M, x, h, -.42 - .3 * (i % 2), r.uniform(.8, 1.2), PASTEL[int(r.integers(7))], i)
    m = int((b - a - .2) / .15); [[M.quad((a + .175 + i * .15, Y0 + 1.15 + j * .15, -1.0), .142, .142, 'goods', [0, 0, 1, 1], tint=PASTEL[(i * 2 + j * 3 + (i * j) % 2) % 7]) for i in range(m)] for j in range(5)]
def g_toys(M, a, b, r):
    M.b2((a + .1, Y0, -.95), (b - .1, Y0 + .28, -.62), 'wood', OAK, 0); n = int((b - a) / .30)
    for i in range(n): x = a + .22 + (b - a - .44) * i / max(1, n - 1); [M.b2((x - .05 + .01 * q, Y0 + .10 * q, -.45), (x + .05 + .01 * q, Y0 + .10 * q + .096, -.35), 'goods', PASTEL[(i + q * 2) % 7], .006) for q in range(1 + i % 3)]
    x = a + .3; [(M.b2((x + .26 * i, Y0 + .32, -.84), (x + .26 * i + .21, Y0 + .44, -.72), 'goods', ('#b8402e', '#3f6f8a', '#d9b45a', '#51705c')[i % 4], .01), [M.cyl((x + .26 * i + q, Y0 + .31, -.86), (x + .26 * i + q, Y0 + .31, -.70), .03, 10, 'goods', '#2b2320') for q in (.05, .16)]) for i in range(int((b - a - .6) / .26))]
    for i, q in enumerate(np.arange(a + .4, b - .2, .75)): y = 2.35 - .2 * (i % 2); M.add([(q, y + .28, -.6), (q + .20, y + .04, -.6), (q, y - .32, -.6), (q - .20, y + .04, -.6)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'goods', PASTEL[i * 2 % 7]); M.tube([(q, y - .32, -.6), (q + .06, y - .5, -.58), (q - .04, y - .68, -.6), (q + .05, y - .86, -.6)], .006, 4, 'goods', '#e8dcc0')
def g_paper(M, a, b, r):
    for i, q in enumerate(np.arange(a + .3, b - .1, .55)):
        y = 2.2 + .22 * (i % 2); A = np.linspace(-1.9, 1.9, 13); V = [(q + .17 * math.sin(t), y + .17 * math.cos(t), -.55) for t in A] + [(q + .055 + .13 * math.sin(t), y + .13 * math.cos(t), -.55) for t in A * .93]; M.add(V, [[j, j + 1, j + 14, j + 13] for j in range(12)] + [[j + 13, j + 14, j + 1, j] for j in range(12)], 'goods', '#f3dc96'); M.cyl((q, y + .17, -.55), (q, 3.0, -.55), .002, 3, 'goods', '#777777')
    n = int((b - a) / .28); [(M.box((a + .2 + (b - a - .4) * i / max(1, n - 1), Y0 + .04 + .028 * j, -.45 - .25 * (i % 2)), (.17, .026, .23), 'goods', PASTEL[(i + j) % 7], .003, (0, r.normal(0, .15), 0))) for i in range(n) for j in range(1 + (i * 3) % 6)]
def g_table(M, a, b, r):
    n = max(1, int((b - a) / 1.1))
    for i in range(n):
        x = a + (b - a) * (i + .5) / n; M.lathe([(.42, .60), (.43, .62), (.43, .635)], 24, 'goods', WHI, (x, Y0 - .45, -.66)); M.lathe([(.43, .635), (.44, .60), (.45, .40), (.43, .20)], 24, 'goods', '#efe9dc', (x, Y0 - .45, -.66), capb=False, capt=False)
        for s in (-1, 1): M.lathe([(.05, 0), (.10, .006), (.13, .014), (.10, .010)], 16, 'goods', '#ffffff', (x + s * .22, Y0 + .185, -.62)); M.lathe([(.03, 0), (.004, .006), (.004, .08), (.03, .11), (.034, .16)], 10, 'gloss', '#dfe8ea', (x + s * .10, Y0 + .185, -.80))
        M.lathe([(.05, 0), (.03, .01), (.012, .02), (.010, .14)], 10, 'metal', BRS, (x, Y0 + .185, -.62)); glow(M, 'shop', lambda q: q.lathe([(.075, .11), (.045, .21)], 14, 'coat', '#ffffff', (x, Y0 + .185, -.62), capt=False, capb=False), '#ffc98c')
GOODS = dict(grocer=(g_grocer, 9), wine=(g_wine, 9), books=(g_books, 6), gym=(g_gym, 11), optics=(g_optics, 10), cafe=(g_cafe, 7), pharm=(g_pharm, 9), flowers=(g_flowers, 10), glass=(g_glass, 4), bakery=(g_bakery, 7), beauty=(g_beauty, 10), clothes=(g_clothes, 8), tints=(g_tints, 4), tessera=(g_tessera, 8), toys=(g_toys, 6), paper=(g_paper, 6), table=(g_table, 12), none=(None, 1))
# ================ a shopfront. Local x from a to b, 5 m high
def awning(M, a, b, tint, tint2=CRM, y=3.18, d=1.35, drop=.62, val=.22):
    n = max(3, int((b - a) / .34)); n += 1 - n % 2; s = (b - a) / n
    for i in range(n):
        t = tint if i % 2 == 0 else tint2; x0, x1 = a + i * s, a + (i + 1) * s; grid(M, [[(x, y - drop * u - .05 * math.sin(np.pi * u), .06 + d * u) for x in (x0, x1)] for u in (np.linspace(0, 1, 5) if not LO else (0, 1))], 'fabric', t, (0, 1, .5), ang=80); grid(M, [[(x, y - drop * u - .05 * math.sin(np.pi * u) - .012, .06 + d * u) for x in (x0, x1)] for u in (0, .5, 1)], 'fabric', tuple(srgb(t) * .8), (0, -1, -.5), ang=80)
        k = 5 if not LO else 2; E = [(x0 + s * j / (k - 1), y - drop - val * (.72 + .28 * math.sin(np.pi * j / (k - 1)))) for j in range(k)]; V = [(p[0], y - drop, .06 + d) for p in E] + [(p[0], p[1], .065 + d) for p in E]; F = [[j + k, j + k + 1, j + 1, j] for j in range(k - 1)]; M.add(V, F, 'fabric', t); M.add([(v[0], v[1], v[2] - .012) for v in V], [f[::-1] for f in F], 'fabric', t)
    for x in (a, b): M.add([(x, y, .06), (x, y - drop, .06 + d), (x, y - drop - val * .7, .06 + d), (x, y - drop * .6, .06)], [[0, 1, 2, 3], [3, 2, 1, 0]], 'fabric', tint); M.strut((x, y - drop + .02, .06 + d), (x, y - .85, .02), .02, .02, 'gloss', IRN)
    M.cyl((a, y - drop - .01, .05 + d), (b, y - drop - .01, .05 + d), .014, 6, 'gloss', IRN)
def lampgoose(M, x, y=4.62, reg='street', tint=IRN):  # swan-necked lamp over a sign
    M.tube([(x, y, .10), (x, y + .16, .22), (x, y + .20, .42), (x, y + .12, .58), (x, y + .02, .62)] if not LO else [(x, y, .1), (x, y + .2, .4), (x, y + .02, .62)], .013, 6, 'gloss', tint); M.lathe([(.12, -.10), (.105, -.05), (.05, .0), (.02, .03)], 14, 'gloss', tint, (x, y, .62), capb=False); bulb(M, (x, y - .07, .62), .042, reg)
def door_(M, a, b, y1, z, tint, glass=True, side=1, num=None, kind=6, k=3, handle=BRS):  # a shop door with a long pane
    w = b - a; rectf(M, a, b, .04, y1, .12, z - .03, z + .025, 'gloss', tint); M.b2((a + .12, .16, z - .03), (b - .12, .42, z + .02), 'gloss', tint, .01); LO or rectf(M, a + .17, b - .17, .21, .37, .02, z + .02, z + .032, 'gloss', tint)
    if glass: room_(M, (a + b) / 2, .42, w - .24, y1 - .54, kind, k, z - .01, .5, .10, 1.); M.quad(((a + b) / 2, (y1 + .30) / 2, z + .012), w - .24, y1 - .54, 'glass', [0, 0, 1, 1], ao=1.)
    x = b - .06 if side > 0 else a + .06; M.cyl((x, .95, z + .075), (x, 1.45, z + .075), .013, 8, 'metal', handle); [M.cyl((x, q, z + .02), (x, q, z + .08), .009, 6, 'metal', handle) for q in (1.0, 1.4)]; M.b2((a + .12, .05, z + .024), (b - .12, .15, z + .030), 'metal', handle, 0)
def shopfront(M, a, b, kinds, tint, sign=None, sw=3., sx=None, door=None, base='stone', btint=PST, awn=None, glassmat=True, fasc=None, seed=0, trim=None, lamps=True, name=None, mods=1., pil=True, kd=None, ftint=None, top=5., glz=-.12, hatch=None, signk=1., lite=False):
    """kinds: what each window shows, left to right; door: (x, width) or None; hatch: (x0, x1) an open counter with nothing behind it but the shop"""
    r = rr(seed + 100); trim = trim or tint; fasc = fasc or tint; ftint = ftint or trim; pw = .40 if pil else .10; ya, yt = .60, 3.10; yh = 3.66
    if pil:
        for c0, c1 in ((a, a + pw), (b - pw, b)):
            M.b2((c0, 0, -.30), (c1, .62, .16), base, btint, .02); M.b2((c0 + .02, .62, -.30), (c1 - .02, 3.62, .11), 'gloss' if base == 'gloss' else base, trim if base == 'gloss' else btint, .012); LO or rectf(M, c0 + .08, c1 - .08, .75, 3.45, .03, .10, .135, base, btint, .006); M.b2((c0 - .01, 3.60, -.30), (c1 + .01, 3.76, .18), base, btint, .02); LO or M.b2((c0 + .06, 3.40, .11), (c1 - .06, 3.60, .20), base, btint, .03)
    x0, x1 = a + pw, b - pw; segs = []; cuts = sorted(([(door[0] - door[1] / 2, door[0] + door[1] / 2, 'door')] if door else []) + ([(hatch[0], hatch[1], 'hatch')] if hatch else [])); p = x0
    for q in cuts:
        if q[0] - p > .25: segs.append((p, q[0], 'win'))
        segs.append(q); p = q[1]
    if x1 - p > .25: segs.append((p, x1, 'win'))
    tot = sum(s[1] - s[0] for s in segs if s[2] == 'win'); acc = 0.
    def kind_at(u): return kinds[min(len(kinds) - 1, int(u / max(tot, .1) * len(kinds) - 1e-6))]
    for s0, s1, t in segs:
        w = s1 - s0; c = (s0 + s1) / 2
        if t == 'win':
            n = max(1, round(w / (1.7 * mods))); fn, room = GOODS[kind_at(acc + w / 2)]
            M.b2((s0, 0, -.22), (s1, .12, .06), 'stone', '#8f8a80', .01); M.b2((s0, .12, -.20), (s1, ya - .06, -.03), 'gloss' if ftint else base, ftint, 0); M.b2((s0, ya - .07, -.22), (s1, ya, .03), 'gloss' if not base == 'terr' else 'stone', trim, .012)
            for i in range(n):  # panelled riser, panes, bars
                u, v = s0 + w * i / n, s0 + w * (i + 1) / n; LO or rectf(M, u + .08, v - .08, .20, ya - .14, .035, -.035, -.008, 'gloss', ftint, .006); LO or M.b2((u + .16, .27, -.04), (v - .16, ya - .21, -.016), 'gloss', ftint, .012)
                M.quad(((u + v) / 2, (ya + yt) / 2, glz), v - u - .05, yt - ya, 'glass', [0, 0, 1, 1], ao=1.); M.quad(((u + v) / 2, (yt + .10 + yh) / 2, glz), v - u - .05, yh - yt - .12, 'win', [room + .2, 7 + .80, room + .8, 7 + .93], ao=1.)
                if not LO and not lite: [M.b2((u + (v - u) * j / 4 - .010, yt + .06, glz), (u + (v - u) * j / 4 + .010, yh - .04, glz + .03), 'gloss', trim, 0) for j in (1, 2, 3)]
            for i in range(n + 1): u = s0 + w * i / n; M.b2((max(s0, u - .035), ya, glz - .05), (min(s1, u + .035), yh, glz + .06), 'gloss', trim, .008)
            M.b2((s0, yt, glz - .05), (s1, yt + .09, glz + .07), 'gloss', trim, .010); M.b2((s0, yh - .06, glz - .05), (s1, yh, glz + .06), 'gloss', trim, 0)
            # the window's own box: floor, ends, back with the room, light
            M.quad((c, ya, -.66), w, 1.08, 'goods', [0, 0, 1, 1], (-P2, 0, 0), '#b99b74'); [M.quad((q, (ya + yt) / 2 + .015, -.66), 1.10, yt - ya + .03, 'goods', [0, 0, 1, 1], (0, y_, 0), '#e6dcc8') for q, y_ in ((s0 + .002, P2), (s1 - .002, -P2))]; M.quad((c, yt + .02, -.66), w, 1.08, 'goods', [0, 0, 1, 1], (P2, 0, 0), '#efe8da')
            m = max(1, round(w / 4.2)); [room_(M, s0 + w * (i + .5) / m, ya, w / m, yt - ya, room, int(r.integers(1, 60)), -1.2, .5, .12, 1.) for i in range(m)]
            if fn and not lite: fn(M, s0 + .02, s1 - .02, r)
            for i in range(max(1, round(w / 1.1))): q = s0 + w * (i + .5) / max(1, round(w / 1.1)); M.lathe([(.045, -.10), (.04, 0)], 10, 'goods', '#2b2e30', (q, yt, -.34), capb=False); bulb(M, (q, yt - .085, -.34), .03)
            acc += w
        elif t == 'hatch':  # bakery: a counter, no glass; whoever stands behind it has his light from the shop
            M.b2((s0, 0, -.22), (s1, .12, .06), 'stone', '#8f8a80', .01); M.b2((s0, .12, -.08), (s1, 1.0, .0), 'gloss', ftint, 0); LO or rectf(M, s0 + .08, s1 - .08, .20, .92, .04, -.01, .024, 'gloss', ftint); M.b2((s0 - .03, 1.0, -.10), (s1 + .03, 1.05, .30), 'wood', OAK, .012)
            [M.quad((q, 1.43, -1.05), 1.92, 2.86, 'goods', [0, 0, 1, 1], (0, y_, 0), '#eadfca') for q, y_ in ((s0 + .002, P2), (s1 - .002, -P2))]; M.quad((c, 2.85, -1.05), w, 1.9, 'goods', [0, 0, 1, 1], (P2, 0, 0), '#efe8da'); M.b2((s0, 2.84, glz - .05), (s1, yt + .09, glz + .07), 'gloss', trim, .01); M.quad((c, .02, -1.05), w, 1.9, 'goods', [0, 0, 1, 1], (-P2, 0, 0), '#8a6a4a')
            M.quad((c, 1.45, -1.98), w, 2.85, 'goods', [0, 0, 1, 1], tint='#d9c6a2')
            for q in (-1, 1):  # boards to the elbow, a rail of baskets on one side, today's list on the other
                e = c + q * (w / 2 - .004); f = -q * P2; n_ = 12 if not LO else 4; [M.b2((min(e, e - q * .02), .02, -1.96 + 1.80 * i / n_ + .004), (max(e, e - q * .02), 1.18, -1.96 + 1.80 * (i + 1) / n_ - .004), 'goods', '#7f9a86', 0) for i in range(n_)]; M.b2((min(e, e - q * .05), 1.18, -1.96), (max(e, e - q * .05), 1.22, -.16), 'goods', '#8a5c34', 0)
                if q > 0: pc(M, (e - .012, 1.80, -.80), .52, 'bakes', (0, f, 0), mat='gcards'); LO or [M.b2((e - .03, 1.80 + s_ * .375 - .012, -1.08), (e - .004, 1.80 + s_ * .375 + .012, -.52), 'goods', '#8a5c34', 0) for s_ in (-1, 1)]
                else:
                    M.b2((e, 1.70, -1.60), (e + .16, 1.725, -.30), 'goods', '#8a5c34', 0)
                    for i in range(4): M.lathe([(.075, 0), (.11, .13), (.115, .14), (.10, .13), (.07, .02)], 10 if not LO else 6, 'goods', '#a9803f', (e + .115, 1.725, -.46 - .32 * i)); LO or [M.cyl((e + .115 + .02 * k_, 1.76, -.46 - .32 * i), (e + .125 + .05 * k_, 2.13, -.44 - .32 * i + .03 * k_), .022, 7, 'goods', '#b9783c') for k_ in (-1, 0, 1)]
            M.lathe([(.02, 2.62), (.14, 2.48), (.15, 2.46), (.13, 2.48)], 16 if not LO else 8, 'goods', '#c8573c', (c, 0, -1.0)); M.cyl((c, 2.62, -1.0), (c, 2.85, -1.0), .008, 5, 'goods', '#2b2e30'); bulb(M, (c, 2.47, -1.0), .045)
            for j in range(3): y = 1.15 + .48 * j; M.b2((s0 + .04, y - .03, -1.97), (s1 - .04, y, -1.66), 'wood', OAK, .004); [loaf(M, s0 + .2 + (w - .4) * i / 4, y, -1.8, (0, 1, 1, 0, 1)[(i + j) % 5], r.uniform(-.3, .3)) for i in range(5)]
            M.quad((c, (yt + .10 + yh) / 2, glz), w - .05, yh - yt - .12, 'win', [7 + .2, 7 + .80, 7 + .8, 7 + .93], ao=1.); [bulb(M, (q, 2.72, -.6), .05) for q in (c - .35, c + .35)]
            for q in (s0, s1): M.b2((q - .035, 1.05, glz - .05), (q + .035, yh, glz + .06), 'gloss', trim, .008)
        else:  # recessed door
            d = .95 if not lite else .35; z = -d; M.quad((c, .012, -d / 2), w, d + .1, 'goods', [0, 0, 1, 1], (-P2, 0, 0), '#cfc4ae')
            if not LO: m = int(w / .11); [[M.quad((s0 + w * (i + .5) / m, .014, -d + (j + .5) * w / m), w / m * .92, w / m * .92, 'goods', [0, 0, 1, 1], (-P2, 0, 0), ('#3a4a4a', '#e6dcc4')[(i + j) % 2]) for i in range(m)] for j in range(int(d * m / w)) if i or True]
            for q, y_ in ((s0, P2), (s1, -P2)):
                M.quad((q, .33, z / 2), d, .66, 'gloss', [0, 0, .5, .5], (0, y_, 0), ftint); M.quad((q, (ya + yt) / 2, z / 2), d, yt - ya, 'glass', [0, 0, 1, 1], (0, y_, 0), ao=1.); M.b2((q - .035, 0, z), (q + .035, yh, z + .07), 'gloss', trim, 0); M.b2((q - .035, 0, glz - .05), (q + .035, yh, glz + .06), 'gloss', trim, .008)
            M.quad((c, yt + .02, z / 2), w, d, 'gloss', [0, 0, .5, .5], (P2, 0, 0), trim); dw = min(w - .1, 1.05); door_(M, c - dw / 2, c + dw / 2, 2.45, z, trim, True, 1, None, kd or GOODS[kinds[0]][1], int(r.integers(1, 60))); w - dw > .16 and [M.b2((p0, 0, z - .04), (p1, 2.45, z + .02), 'gloss', trim, 0) for p0, p1 in ((s0, c - dw / 2), (c + dw / 2, s1))]
            M.b2((s0, 2.45, z - .04), (s1, 2.55, z + .03), 'gloss', trim, .006); M.quad((c, 2.83, z), w, .56, 'win', [(kd or GOODS[kinds[0]][1]) + .3, 9.7, (kd or GOODS[kinds[0]][1]) + .7, 9.86], ao=1.); M.quad((c, (yt + .10 + yh) / 2, glz), w - .05, yh - yt - .12, 'win', [6.3, 7.80, 6.7, 7.93], ao=1.); M.b2((s0, yt, glz - .05), (s1, yt + .09, glz + .07), 'gloss', trim, .01); M.b2((s0, yh - .06, glz - .05), (s1, yh, glz + .06), 'gloss', trim, 0)
            name and pc(M, (c, 2.83, z + .02), .34, name); bulb(M, (c, 2.98, z + .4), .06)
    # fascia, cornice over it
    M.b2((a, yh, -.24), (b, 4.50, .02), 'gloss', fasc, 0); rectf(M, a + .02, b - .02, yh + .06, 4.46, .05, .0, .045, 'gloss', trim); mould(M, a - .02, b + .02, [(4.46, .0), (4.48, .06), (4.60, .08), (4.66, .22), (4.78, .26), (4.82, .32), (4.90, .33), (4.94, .0)], base if base != 'gloss' else 'stone', btint); M.b2((a, 4.90, -.2), (b, top, .0), base if base != 'gloss' else 'stone', btint, 0)
    if sign: sg(M, (sx if sx is not None else (a + b) / 2, 4.06, .03), sw, sign)
    if lamps: m = max(2, round((b - a) / 2.6)); [lampgoose(M, a + (b - a) * (i + .5) / m) for i in range(m)]
    if awn: [awning(M, p0, p1, t0, t1) for p0, p1, t0, t1 in awn]
def stairs_door(M, x, num, tint, st=PST):  # the way up to the flats: stone surround, panelled door, fanlight, bells, a step
    M.b2((x - .95, 0, -.3), (x - .60, 3.3, .14), 'stone', st, .02); M.b2((x + .60, 0, -.3), (x + .95, 3.3, .14), 'stone', st, .02); mould(M, x - 1.05, x + 1.05, [(3.3, .0), (3.32, .16), (3.52, .18), (3.58, .30), (3.70, .34), (3.74, .0)], 'stone', st); M.b2((x - .6, 0, -.32), (x + .6, .10, .30), 'stone', st, .02)
    rectf(M, x - .58, x + .58, .10, 3.28, .07, -.28, -.18, 'gloss', tint); M.b2((x - .51, .10, -.27), (x + .51, 2.36, -.22), 'gloss', tint, 0); [rectf(M, x + s * .25 - .19, x + s * .25 + .19, p, q, .035, -.225, -.195, 'gloss', tint) for s in (-1, 1) for p, q in ((.25, .95), (1.08, 2.24))]; M.b2((x - .51, 2.36, -.27), (x + .51, 2.44, -.19), 'gloss', tint, 0); M.quad((x, 2.82, -.24), 1.02, .76, 'win', [1.3, 4.7, 1.7, 4.9], ao=1.); pc(M, (x, 2.80, -.235), .30, num); bump(M, (x + .38, 1.15, -.17), .035, 'metal', BRS, 12); M.b2((x + .68, 1.25, .14), (x + .86, 1.62, .155), 'metal', BRS, .004); bulb(M, (x, 3.12, .06), .07, 'street')
def ivywall(M, x0, x1, y0, y1, n, seed=0): r = rr(seed); [lf(M, (r.uniform(x0, x1), r.uniform(y0, y1), .05 + r.uniform(0, .05)), r.uniform(.9, 1.4), 'ivy', r.uniform(-.3, .3), .05, roll=r.uniform(-.2, .2)) for _ in range(n if not LO else n // 2)]
# ================ the buildings
BR1 = dict(mat='brick', tint='#c98a6c', trim=PST, frame='#e8e2d2', lintel='key', bands=(1, 5), box=('#2f5a48', ('fl_cosmos', 'fl_aster')), kinds=(1, 2, 3, 5, 1))
BR2 = dict(mat='brick', tint='#a9634c', trim='#d9cdb4', frame='#2f4a42', lintel='soldier', arch=True, bands=(1,), pier=1, tymp='#c9805a', kinds=(1, 5, 3, 1))
BU1 = dict(mat='buff', tint='#efe0c0', trim='#e9dcc0', frame='#3a4a4a', win=1, pier=1, spandrel=True, bands=(1,), cmat='terr', ctint='#dcc394', kinds=(0, 5, 1, 0, 4))
ST1 = dict(mat='stone', tint='#e9e1d0', trim='#e4dccb', frame='#efe9dc', lintel='hood', bands=(1, 4), cornice=.8, box=('#27405a', ('fl_susan', 'fl_salvia')), kinds=(1, 2, 5, 1))
TE1 = dict(mat='terr', tint='#dcb08a', trim='#efe3cc', frame='#4a2f26', win=2, lintel='hood', bands=(1, 5), box=('#8e3a2c', ('fl_dahlia', 'grass0')), kinds=(1, 3, 2, 5))
TE2 = dict(mat='terr', tint='#c9d2c4', trim='#efe9dc', frame='#51634a', win=0, lintel='key', bands=(1,), arch=True, box=('#efe6d2', ('fl_cosmos', 'fl_salvia')), kinds=(1, 3, 2))
WD1 = dict(mat='wood', tint='#c79a68', trim='#d8d0c0', frame='#26282a', win=1, bands=(), cornice=.35, spandrel=False, kinds=(0, 1, 5, 4))
def lot(M, side, z0, z1, st, nf, nb, seed, fn):
    W = z1 - z0; Q = Mesh('q'); fn(Q, W); upper(Q, W, nb, nf, st, seed); put(M, Q, side, -18. if side == 'w' else 18., (z0 + z1) / 2)
def bayhouse(M, side, z0, z1, st, seed, fn, d=2.8, h=9.):  # the two storey piece that stands out into the street, with a terrace on it
    W = z1 - z0; Q = Mesh('q'); fn(Q, W); r = rr(seed); nb = max(2, round(W / 3.3)); bw = W / nb; ho = [(-W / 2 + bw * i + .45, -W / 2 + bw * (i + 1) - .45, 5.55, 7.75) for i in range(nb)]; skin(Q, -W / 2, W / 2, 5., 8.3, ho, st['mat'], st['tint'], step=3.)
    for i, (a, b, y, y1) in enumerate(ho): upwin(Q, (a + b) / 2, y, b - a, y1 - y, st['frame'], int(r.integers(1, 60)), (5, 0, 1)[i % 3], stone=st['trim'], style=1, box=st.get('box') if i % 2 == 0 else None)
    mould(Q, -W / 2 - .02, W / 2 + .02, [(8.2, .0), (8.22, .07), (8.36, .09), (8.42, .28), (8.56, .34), (8.62, .40), (8.70, .40), (8.72, .0)], 'stone', st['trim']); Q.b2((-W / 2, 8.6, -.3), (W / 2, 8.75, .0), 'stone', st['trim'], 0)
    n = int(W / (.24 if not LO else .7)); [Q.lathe([(.045, 0), (.05, .05), (.03, .10), (.055, .28), (.03, .46), (.05, .50), (.045, .55)], 8, 'stone', st['trim'], (-W / 2 + .3 + (W - .6) * i / n, 8.75, -.14)) for i in range(n + 1)]; Q.b2((-W / 2, 9.28, -.27), (W / 2, 9.40, .0), 'stone', st['trim'], .02); [Q.b2((s * (W / 2 - .2) - .2, 8.7, -.42), (s * (W / 2 - .2) + .2, 9.55, .02), 'stone', st['trim'], .03) for s in (-1, 1)]
    for i in range(int(W / 1.4)): x = -W / 2 + .9 + 1.4 * i; Q.lathe([(.18, 0), (.24, .42), (.26, .42), (.24, .40)], 12, 'terr', TER, (x, 8.7, -.75)); clump(Q, (x, 9.0, -.75), 1.15, ('olive', 'maple', 'box', 'olive')[i % 4], 4, i, .08, .25)
    put(M, Q, side, -15.2 if side == 'w' else 15.2, (z0 + z1) / 2)
    for e, sd in ((z1, 'n'), (z0, 's')):  # the two short sides
        E = Mesh('e'); skin(E, -d / 2, d / 2, 0., 5., [(-.75, .75, .75, 3.1)], 'stone', st['trim'], step=3.); upwin(E, 0, .75, 1.5, 2.35, st['frame'], 9, 7 if 'k7' in st else 6, style=2, stone=st['trim']); skin(E, -d / 2, d / 2, 5., 8.7, [(-.7, .7, 5.55, 7.75)], st['mat'], st['tint'], step=3.); upwin(E, 0, 5.55, 1.4, 2.2, st['frame'], 12, 5, stone=st['trim']); mould(E, -d / 2 - .4, d / 2, [(8.2, .0), (8.36, .09), (8.42, .28), (8.62, .40), (8.70, .40), (8.72, .0)], 'stone', st['trim'], False); E.b2((-d / 2, 8.6, -.3), (d / 2, 9.40, .0), 'stone', st['trim'], 0); mould(E, -d / 2, d / 2, [(4.70, .0), (4.74, .14), (4.90, .18), (4.94, .0)], 'stone', st['trim'], False)
        put(M, E, sd, e, (-16.6 if side == 'w' else 16.6))
    T = Mesh('t'); T.quad((0, 8.7, -1.4), W, 2.8, 'stone', [0, 0, W / 2.4, 2.8 / 2.4], (-P2, 0, 0), '#a89f8e'); put(M, T, side, -15.2 if side == 'w' else 15.2, (z0 + z1) / 2)
def main():
    wn, ws, en, es, nend, send, cross, roofs = [Mesh(n) for n in ('wn', 'ws', 'en', 'es', 'nend', 'send', 'cross', 'roofs')]
    # ---- west, north of the crossing. local x runs north (to smaller z)
    lot(wn, 'w', -46, -35, BU1, 6, 3, 1, lambda Q, W: (shopfront(Q, -W / 2, -.0, ('paper', 'paper'), '#33475e', 's_paper', 2.6, door=(-1.0, 1.25), seed=1, awn=None), shopfront(Q, .0, W / 2, ('toys', 'toys'), '#a8452f', 's_kite', 2.8, door=(4.3, 1.25), seed=2, awn=[(.5, 3.6, '#a8452f', CRM)])))
    bayhouse(wn, 'w', -35, -25, {**ST1, 'k7': 1}, 3, lambda Q, W: shopfront(Q, -W / 2, W / 2, ('cafe', 'cafe', 'bakery'), '#2f5a48', 's_fern', 3., sx=2.5, door=(-.4, 1.4), seed=3, awn=[(-4.5, -1.3, '#2f5a48', CRM), (.5, 4.5, '#2f5a48', CRM)], base='stone'))
    Q = Mesh('q'); upper(Q, 10, 3, 5, {**ST1, 'box': None}, 4, y0=8.4); put(wn, Q, 'w', -18., -30)
    lot(wn, 'w', -25, -19, BR1, 6, 2, 5, lambda Q, W: shopfront(Q, -W / 2, W / 2, ('optics', 'optics'), '#d9d2c2', 's_lumen', 3., sx=1.0, door=(-1.6, 1.25), seed=5, trim='#e6e0d2', base='terr', btint='#d8c4a0'))
    # ---- west, south
    lot(ws, 'w', -9, 0, TE1, 5, 3, 7, lambda Q, W: shopfront(Q, -W / 2, W / 2, ('table', 'table', 'wine'), '#4a2f26', 's_common', 3., door=(1.4, 1.35), seed=7, awn=[(-4.1, .6, '#8e3a2c', '#8e3a2c')], base='terr', btint='#d8a884'))
    lot(ws, 'w', 0, 9, WD1, 5, 3, 8, lambda Q, W: shopfront(Q, -W / 2, W / 2, ('gym',), '#1f2224', 's_nolimits', 2.3, sx=-.5, door=(3.1, 1.6), seed=8, base='wood', btint='#b98a58', mods=1.5, lamps=False))
    bayhouse(ws, 'w', 9, 19, BR2, 9, lambda Q, W: shopfront(Q, -W / 2, W / 2, ('grocer', 'grocer', 'wine'), '#51634a', 's_orchard', 3., sx=-3.0, door=(1.0, 1.4), seed=9, awn=[(-4.5, .2, '#51634a', CRM), (1.8, 4.5, '#51634a', CRM)], base='stone', btint='#d9cdb4'))
    Q = Mesh('q'); upper(Q, 10, 3, 5, BR2, 10, y0=8.4); put(ws, Q, 'w', -18., 14)
    lot(ws, 'w', 19, 28, ST1, 6, 3, 11, lambda Q, W: (shopfront(Q, -W / 2, 2.4, ('books', 'books', 'books'), '#27405a', 's_books', 3., door=(-.9, 1.3), seed=11), skin(Q, 2.4, 4.5, 0, 5., [], 'stone', '#e4dccb'), stairs_door(Q, 3.45, 'no21', '#8e3a2c')))
    # ---- east, north. local x runs south
    lot(en, 'e', -46, -40, TE2, 6, 2, 13, lambda Q, W: shopfront(Q, -W / 2, W / 2, ('pharm', 'pharm'), '#3f6f5a', 's_solace', 2.8, door=(-1.7, 1.25), seed=13, base='terr', btint='#e4dccb'))
    def bibi(Q, W): shopfront(Q, -4, -.95, ('glass',), '#26405a', 's_glass', 2.9, door=(-1.9, 1.1), seed=14, base='stone', lamps=False); shopfront(Q, -.95, 4, ('bakery', 'bakery'), '#e4c9a0', None, door=(2.95, 1.15), seed=15, trim='#f1e6cf', fasc='#7a3226', ftint='#7a3226', hatch=(-.55, .85), awn=[(.95, 2.3, '#c8573c', CRM)], base='stone'); pc(Q, (1.5, 4.06, .03), 2.3, 'bibis')
    bayhouse(en, 'e', -40, -32, {**BU1, 'k7': 1, 'box': ('#7a3226', ('fl_cosmos', 'fl_susan'))}, 14, bibi); Q = Mesh('q'); upper(Q, 8, 3, 5, BR1, 15, y0=8.4); put(en, Q, 'e', 18., -36)
    lot(en, 'e', -32, -25.5, ST1, 5, 2, 16, lambda Q, W: shopfront(Q, -W / 2, W / 2, ('beauty', 'beauty'), '#d8b8a4', 's_rejuven8', 1.9, door=(1.9, 1.25), seed=16, trim='#efe3d6', fasc='#3a2f30', base='stone'))
    lot(en, 'e', -25.5, -19, BR2, 6, 2, 17, lambda Q, W: shopfront(Q, -W / 2, W / 2, ('clothes', 'clothes'), '#2b2e30', 's_halcyon', 3., sx=.6, door=(-1.9, 1.3), seed=17, base='stone', btint='#cfc6b2', awn=[(-.9, 2.8, '#2b2e30', '#2b2e30')]))
    # ---- east, south
    lot(es, 'e', -9, -2, BR1, 5, 2, 18, lambda Q, W: shopfront(Q, -W / 2, W / 2, ('tints', 'tints'), '#30363a', 's_dynamic', 2.6, door=(2.1, 1.25), seed=18, base='brick', btint='#c98a6c'))
    bayhouse(es, 'e', -2, 10, TE1, 19, lambda Q, W: shopfront(Q, -W / 2, W / 2, ('tessera', 'tessera', 'clothes', 'tessera'), '#4f4a44', 's_tessera', 3., sx=-2., door=(1.2, 1.5), seed=19, base='terr', btint='#e4c8a4', awn=[(-5.5, -.0, '#d9b45a', CRM)])); Q = Mesh('q'); upper(Q, 12, 4, 5, TE1, 20, y0=8.4); put(es, Q, 'e', 18., 4)
    lot(es, 'e', 10, 19, BU1, 6, 3, 21, lambda Q, W: shopfront(Q, -W / 2, W / 2, ('flowers', 'flowers', 'paper'), '#7a4a5a', 's_mira', 3., sx=2.5, door=(-.2, 1.3), seed=21, trim='#efe0dc', fasc='#5a3444', awn=[(.7, 4.0, '#c9808a', CRM)], base='terr', btint='#dcc394'))
    def home(Q, W): skin(Q, -W / 2, W / 2, 0, 5., [(-3.6, -1.9, 1.0, 3.5), (1.9, 3.6, 1.0, 3.5)], 'stone', '#e9e1d0', step=3.); [upwin(Q, s * 2.75, 1.0, 1.7, 2.5, '#efe9dc', 5 + s, 5 + (s > 0), style=2, stone=PST, box=('#2f5a48', ('fl_cosmos', 'fern', 'fl_aster'))) for s in (-1, 1)]; stairs_door(Q, 0, 'no30', '#27405a'); mould(Q, -W / 2, W / 2, [(4.6, .0), (4.64, .12), (4.84, .16), (4.90, .26), (4.98, .0)], 'stone', PST); Q.b2((-W / 2, 0, 0), (W / 2, .55, .06), 'stone', '#bdb5a4', .01); ivywall(Q, -4.3, -3.4, 1.2, 5.6, 16, 3)
    lot(es, 'e', 19, 28, {**ST1, 'mat': 'brick', 'tint': '#d8a68a'}, 6, 3, 22, home); Q = Mesh('q'); balcony(Q, 0, 8.45, 2.6); balcony(Q, 0, 15.25, 2.6); put(es, Q, 'e', 18., 23.5)
    # ---- the arcade at the north end: twelve metres of cream terracotta, three arches, glass roof behind
    Q = nend; TT = '#eadcc0'; ho = [(-1.9, 1.9, 0, 4.4), (-9.2, -4.2, .8, 6.2), (4.2, 9.2, .8, 6.2), (-16.2, -11.2, .8, 6.2), (11.2, 16.2, .8, 6.2)]; P_ = Mesh('p'); skin(P_, -18, 18, 0, 11.2, ho, 'terr', TT, step=3., rev=.3, bottom=False)
    for i, (a, b, y, y1) in enumerate(ho[1:]):
        c = (a + b) / 2; w = b - a; R_ = w / 2; n = 13 if not LO else 7; room_(P_, c, y, w, 3.2, (8, 6, 10, 8)[i], 20 + i, -1.3, .5, .1, .8); P_.quad((c, 2.3, -.3), w, 3.0, 'glass', [0, 0, 1, 1], ao=1.); P_.quad((c, (4.0 + y1) / 2, -.32), w, y1 - 4.0, 'win', [(8, 6, 10, 8)[i] + .1, 8.62, (8, 6, 10, 8)[i] + .9, 8.95], ao=1.); [P_.b2((a + w * j / 4 - .04, y, -.36), (a + w * j / 4 + .04, y1, -.24), 'gloss', GRN, .006) for j in range(5)]; [P_.b2((a, q, -.36), (b, q + .08, -.22), 'gloss', GRN, .006) for q in (y - .02, 3.75, y1 - .08)]; P_.b2((a - .1, y - .14, -.1), (b + .1, y, .12), 'stone', PST, .02); (g_tessera, g_books, g_beauty, g_clothes)[i](P_, a + .1, b - .1, rr(i)); P_.quad((c, .59, -.8), w, 1.0, 'goods', [0, 0, 1, 1], (-P2, 0, 0), '#b99b74')
        A = np.linspace(np.pi, 0, n); grid(P_, [[(c + q * math.cos(t), y1 - .5 + q * math.sin(t) * .32, z) for t in A] for q, z in ((R_ + .02, .0), (R_ + .02, .14), (R_ + .34, .14), (R_ + .34, .0))], 'stone', PST, (0, 0, 1), ang=30)
    for x in (-10.2, -3.05, 3.05, 10.2, -17.4, 17.4): P_.b2((x - .42, 0, 0), (x + .42, .9, .24), 'stone', PST, .03); P_.b2((x - .36, .9, 0), (x + .36, 7.4, .18), 'terr', TT, .02); LO or [P_.b2((x + q - .03, 1.1, .17), (x + q + .03, 7.2, .205), 'terr', TT, .015) for q in (-.2, 0, .2)]; P_.b2((x - .46, 7.4, 0), (x + .46, 7.7, .30), 'stone', PST, .04)
    mould(P_, -18, 18, [(7.7, .0), (7.72, .24), (8.0, .26), (8.06, .40), (8.2, .44), (8.26, .0)], 'stone', PST); mould(P_, -18, 18, [(10.9, .0), (10.94, .12), (11.1, .16), (11.2, .5), (11.45, .62), (11.55, .64), (11.6, .0)], 'stone', PST); P_.b2((-18, 11.4, -.4), (18, 12., -.04), 'terr', TT, 0); [P_.lathe([(.16, 0), (.22, .1), (.1, .25), (.26, .55), (.22, .85), (.06, .98), (.001, 1.1)], 12, 'stone', PST, (x, 12., -.2)) for x in (-17.4, -10.2, -3.05, 3.05, 10.2, 17.4)]
    sg(P_, (0, 9.55, .04), 7.6, 's_arbour'); [rectf(P_, x - 2.4, x + 2.4, 8.6, 10.6, .1, 0, .05, 'stone', PST) for x in (-7, 7, -13.8, 13.8)]; [P_.lathe([(.7, 0), (.62, .05), (.5, .06), (.4, .02), (.001, .03)], 24, 'terr', c, (x, 9.6, .0), (P2, 0, 0)) for x, c in ((-7, '#c9805a'), (7, '#c9805a'), (-13.8, '#7fa39a'), (13.8, '#7fa39a'))]
    P_.quad((0, 3.75, -.2), 3.8, 1.2, 'win', [6.05, 3.6, 6.95, 3.95], ao=1.); rectf(P_, -1.9, 1.9, 0, 4.4, .12, -.28, -.1, 'metal', BRS); P_.b2((-1.9, 3.0, -.28), (1.9, 3.14, -.06), 'metal', BRS, .01); [P_.b2((x - .05, 0, -.24), (x + .05, 3.0, -.14), 'metal', BRS, .008) for x in (-.95, 0, .95)]; [P_.quad((x, 1.5, -.19), .85, 2.9, 'glass', [0, 0, 1, 1], ao=1.) for x in (-1.42, -.47, .47, 1.42)]; P_.b2((-3., 4.6, 0), (3., 4.75, 1.5), 'gloss', GRN, .02); [P_.strut((s * 2.8, 4.75, 1.4), (s * 2.8, 6.3, .05), .03, .03, 'gloss', IRN) for s in (-1, 1)]; [bulb(P_, (x, 4.56, .9), .05, 'street') for x in np.linspace(-2.6, 2.6, 7)]
    room_(P_, 0, 0, 3.8, 3.0, 8, 33, -3.2, .5, .02, .9); [P_.quad((s * 1.9, 1.5, -1.75), 2.9, 3., 'goods', [0, 0, 1, 1], (0, -s * P2, 0), '#eadfca') for s in (-1, 1)]; P_.quad((0, .01, -1.7), 3.8, 3.2, 'goods', [0, 0, 1, 1], (-P2, 0, 0), '#cfc4ae'); P_.quad((0, 3., -1.7), 3.8, 3.2, 'goods', [0, 0, 1, 1], (P2, 0, 0), '#efe8da')
    put(nend, P_, 'n', -45.9, 0)
    # ---- the south end: the Ferrer Building. Its tower is the east piece; the lobby between the two
    F_ = {**ST1, 'mat': 'buff', 'tint': '#ecd9b2', 'trim': '#e9dfc8', 'box': None, 'win': 1, 'pier': 1, 'spandrel': True}
    def base(Q, W, mirror): skin(Q, -W / 2, W / 2, 0, 5., [(-1.4 + mirror, 1.4 + mirror, .9, 3.9)], 'stone', '#e4dccb', step=3.); upwin(Q, mirror, .9, 2.8, 3., '#3a4a4a', 14, 5, style=1, stone=PST); Q.b2((-W / 2, 0, 0), (W / 2, .62, .08), 'stone', '#8f8a80', .02); mould(Q, -W / 2, W / 2, [(4.5, .0), (4.54, .12), (4.8, .16), (4.88, .34), (5., .36), (5.04, .0)], 'stone', PST); LO or [Q.b2((-W / 2, y - .012, 0), (W / 2, y + .012, .012), 'stone', '#8f8674', 0) for y in ()]
    for s, c in ((-1, -16.5), (1, 16.5)): Q = Mesh('q'); base(Q, 11, -2. if s < 0 else 2.); upper(Q, 11, 3, 6, F_ if s > 0 else BR1, 30 + s); put(send, Q, 's', 27.7, c)
    Q = Mesh('q'); skin(Q, -11, 11, 3.2, 5.6, [], 'stone', '#e4dccb', .0, 0, step=3.); mould(Q, -11, 11, [(3.2, -.05), (3.2, .10), (3.36, .12), (3.42, .0)], 'metal', BRS, False); mould(Q, -11, 11, [(5.0, .0), (5.04, .12), (5.2, .16), (5.28, .40), (5.44, .46), (5.52, .46), (5.56, .0)], 'stone', PST, False); pc(Q, (3.4, 4.22, .03), 5.2, 'ferrer', h=.62); n = int(22 / (.26 if not LO else .8)); [Q.lathe([(.05, 0), (.055, .05), (.03, .10), (.06, .28), (.03, .46), (.05, .50), (.05, .55)], 8, 'stone', PST, (-10.8 + 21.6 * i / n, 5.56, .0)) for i in range(n + 1)]; Q.b2((-11, 6.1, -.14), (11, 6.22, .14), 'stone', PST, .02)
    Q.b2((1.4, 3.16, .0), (5.4, 3.30, 1.7), 'metal', BRS, .02); Q.b2((1.5, 3.24, .1), (5.3, 3.34, 1.62), 'stone', '#e9e1d0', 0); [Q.strut((x, 3.3, 1.6), (x, 4.7, .03), .025, .025, 'metal', BRS) for x in (1.6, 5.2)]; [bulb(Q, (x, 3.14, z), .045, 'street') for x in np.linspace(1.7, 5.1, 6) for z in (.5, 1.2)]
    for i in range(12 if not LO else 7): x = -10 + 20 * i / (11 if not LO else 6); clump(Q, (x, 5.5, -1.2), 2.2 + .5 * (i % 3), ('olive', 'maple', 'box', 'olive', 'fl_cosmos')[i % 5], 5, i, .25, .3)
    put(send, Q, 's', 27.7, 0)
    # ---- the side street: four corner fronts, plainer, then blocks as far as the hills
    CS = {(-1, 1): (TE1, 'cafe', '#8e3a2c'), (-1, -1): (BR1, 'optics', '#33475e'), (1, 1): (BR1, 'tints', '#30363a'), (1, -1): (BR2, 'clothes', '#2b2e30')}
    for (sx, sz), (st, kd, t) in CS.items():
        Q = Mesh('q'); L_ = -5.7 if (sx * sz) > 0 else 5.7; shopfront(Q, -5.7, -.6, (kd,), t, None, seed=40 + sx, lite=True, lamps=False, mods=1.4); skin(Q, -.6, 5.7, 0, 5., [(.3, 2.3, 1., 3.4), (3.3, 5.1, 1., 3.4)], 'stone', PST, step=3.); [upwin(Q, x, 1., w, 2.4, '#3a4a4a', 8, 0, style=2) for x, w in ((1.3, 2.), (4.2, 1.8))]; upper(Q, 11.4, 3, 5 if sz > 0 else 6, {**st, 'box': None}, 50 + sx * 2 + sz); put(cross, Q, 's' if sz > 0 else 'n', -9.1 if sz > 0 else -18.9, sx * 23.7)
        P_ = Mesh('p'); P_.quad((0, 13.3, 0), .7, 26.6, 'brick', [0, 0, .28, 10.6], tint='#a9634c'); pc(P_, (.1, 3.35, .03), .9, 'street0') if sx < 0 else pc(P_, (-.1, 3.35, .03), .9, 'street0'); put(cross, P_, 'n' if sz < 0 else 's', -18.95 if sz < 0 else -9.05, sx * 18.35)
    r = rr(9)
    for sx in (-1, 1):
        for sz in (-1, 1):
            x = 29.5
            for i in range(4): w = r.uniform(8, 13); h = r.uniform(12, 24); st = (BR1, BU1, ST1, TE2, TE1)[int(r.integers(5))]; Q = Mesh('q'); nf = max(2, int((h - 4) / 3.4)); nb = int(w / 2.8); ho = [(-w / 2 + (j + .5) * w / nb - .7, -w / 2 + (j + .5) * w / nb + .7, (0 if f == 0 else 1.) + f * 3.4 + .8, f * 3.4 + 3.) for f in range(nf) for j in range(nb)]; top = nf * 3.4 + 1.; sheet(Q, (-w / 2, 0, 0), (w, 0, 0), (0, top, 0), st['mat'], st['tint'], 8., (), (0, 0)); [Q.quad(((a + b) / 2, (c + d) / 2, .02), b - a, d - c, 'win', (lambda kk, n_: [kk + .33, n_ + .25, kk + .66, n_ + .9])(int(r.integers(6)), int(r.integers(1, 60))), ao=1.) for a, b, c, d in ho]; Q.b2((-w / 2 - .1, top - .1, -.5), (w / 2 + .1, top + .5, .3), 'stone', st['trim'], 0); [Q.quad((s * w / 2, top / 2, -5), 10, top, st['mat'], [0, 0, 4, top / 2.5], (0, s * P2, 0), st['tint']) for s in (-1, 1)]; put(cross, Q, 's' if sz > 0 else 'n', (-9.1 + r.uniform(0, 1.5)) if sz > 0 else (-18.9 - r.uniform(0, 1.5)), sx * (x + w / 2)); x += w + .05
        for i in range(3): clump(cross, (sx * (33 + 9 * i), .1, -9.9 if i % 2 else -18.1), 4.2, ('lime0', 'lime1', 'lime2'), 7, i, .5, .35)
    # ---- over the roofs: more town to the north, tanks, stacks
    for x, z, w, h, st in ((-13, -72, 14, 34, BU1), (6, -80, 16, 42, ST1), (22, -66, 12, 27, BR1), (-30, -64, 12, 30, TE1)):
        Q = Mesh('q'); sheet(Q, (-w / 2, 8, 0), (w, 0, 0), (0, h - 8, 0), st['mat'], st['tint'], 9., (), (0, 0)); nb = int(w / 2.6); [Q.quad((-w / 2 + (j + .5) * w / nb, 9.6 + f * 3.4, .03), 1.4, 1.9, 'win', [k0 + .33, k1 + .25, k0 + .66, k1 + .9], ao=1.) for f in range(int((h - 10) / 3.4)) for j in range(nb) for k0, k1 in [(int(r.integers(6)), int(r.integers(1, 60)))]]; Q.b2((-w / 2 - .4, h - .4, -1), (w / 2 + .4, h + .5, .5), 'stone', st['trim'], 0); [Q.quad((s * w / 2, h / 2 + 4, -6), 12, h - 8, st['mat'], [0, 0, 5, h / 2.5], (0, s * P2, 0), st['tint']) for s in (-1, 1)]; put(roofs, Q, 'n', z, x)
    for x, z, y in ((-22, -38, 26.4), (22, 15, 26.4), (-22.5, 4, 23)):
        [roofs.strut((x + a, y - 1, z + b), (x + a * .8, y + 2.2, z + b * .8), .12, .12, 'wood', '#6b4a34') for a in (-.9, .9) for b in (-.9, .9)]; roofs.lathe([(1.35, 2.2), (1.4, 2.25), (1.38, 4.6), (1.5, 4.62), (.1, 5.7), (.001, 5.72)], 18, 'wood', '#8a6448', (x, y, z)); LO or [roofs.lathe([(1.405, q), (1.42, q + .03), (1.405, q + .06)], 18, 'metal', '#555a5c', (x, y, z), capb=False, capt=False) for q in (2.6, 3.3, 4.0)]
    # the lie of the land beyond: a long card on each side and to the north
    for (cx, cz, yaw, w, u0, u1) in ((-118, -14, P2, 150, .0, .45), (118, -14, -P2, 150, .55, 1.), (0, -150, 0, 200, .3, .8)): roofs.quad((cx, 12, cz), w, w * .5 * .5, 'far', [u0, 0.01, u1, .99], (0, yaw, 0), ao=1.)
    S = [wn, ws, en, es, nend, send, cross, roofs]; [shade(M) for M in S]
    if LO:  # what can never face somebody who walks in the street: backs of frames and mouldings, tops of what is overhead
        for M, d in ((wn, (1, 0)), (ws, (1, 0)), (en, (-1, 0)), (es, (-1, 0)), (nend, (0, 1)), (send, (0, -1)), (cross, (0, 0))):
            for m, L in M.parts.items():
                A_ = M.ao.get(m)
                if m in ('leaf', 'fabric', 'lamp', 'cards', 'gcards', 'sign'): continue
                K_ = []; KA = []
                for i, t in enumerate(L): v = np.asarray(t[0]); n = np.cross(v[1] - v[0], v[2] - v[0]); n = n / (np.linalg.norm(n) + 1e-12); n = n if n @ np.asarray(t[1]).mean(0) >= 0 else -n; (n[0] * d[0] + n[2] * d[1] < -.6 or n[1] > .85 and v[:, 1].min() > 4.6 or n[1] < -.85 and v[:, 1].max() < .6) or (K_.append(t), KA.append(i))
                M.parts[m] = K_
                if A_ is not None: A_ = np.asarray(A_).reshape(-1, 3)[KA]; M.ao[m] = A_
    out('front', S)
main()
