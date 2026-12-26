# The street of chapter 13 as it always is: walls, windows, shop fronts, ground, wires, what closes it at both ends. Run as said in wh_kit.py
from wh_plan import *
S = []; q0 = rg(5)
def begin(n): M = Mesh(n); S.append(M); return M
def on(M, a, b, y0, y1, d0, d1, mat, tint, bev=.006): return M.b2((a, y0, d0), (b, y1, d1), mat, tint, bev)
def pane_(M, a, b, y0, y1, d, k, tint='#ffffff'): M.quad(((a + b) / 2, (y0 + y1) / 2, d), b - a, y1 - y0, 'pane', PN(k), (0, 0, 0), tint)
def sash(M, b, a0, a1, y0, y1, seed, plain=False):
    t, D = b['trim'], -.15; k = int(rg(seed * 7 + len(b['id'])).integers(8)); arch = b.get('arch') and not plain; stone = '#cfc6b4'; ym = (y0 + y1) / 2; pane_(M, a0, a1, y0, ym, D + .035, k) if hi else None; pane_(M, a0, a1, ym if hi else y0, y1, D, k) if hi else pane_(M, a0, a1, y0, y1, D, k)
    fr = lambda p, q, r_, s, d0, d1: on(M, p, q, r_, s, d0, d1, 'wood', t, .004)
    [fr(p, p + .055, y0, y1, D - .02, D + .06) for p in (a0, a1 - .055)]; fr(a0, a1, y1 - .06, y1, D - .02, D + .06); fr(a0, a1, y0, y0 + .07, D - .02, D + .06); fr(a0 + .05, a1 - .05, ym - .025, ym + .025, D - .01, D + .055)
    if hi: fr((a0 + a1) / 2 - .012, (a0 + a1) / 2 + .012, y0, y1, D, D + .045)
    wood = b['mat'] == 'clap'
    if wood: [fr(p, q, r_, s, -.01, .035) for p, q, r_, s in ((a0 - .11, a0, y0 - .02, y1 + .02), (a1, a1 + .11, y0 - .02, y1 + .02), (a0 - .14, a1 + .14, y1, y1 + .14))]; fr(a0 - .16, a1 + .16, y1 + .14, y1 + .18, -.01, .075); fr(a0 - .15, a1 + .15, y0 - .07, y0, -.12, .08)
    else:
        on(M, a0 - .10, a1 + .10, y0 - .10, y0, -.13, .075, 'stone', stone, .01)
        if arch:  # a flat arch of bricks set on end, with a key
            n = 11 if hi else 1; [M.box(((a0 + a1) / 2 + s * (a1 - a0) * .56, y1 + .13, .005), ((a1 - a0) / n * 1.02, .26, .05), b['mat'], '#e8b8a4', 0, rot=(0, 0, -s * .34)) for s in (np.linspace(-1, 1, n) if n > 1 else [0])] if hi else on(M, a0 - .08, a1 + .08, y1, y1 + .26, -.02, .03, b['mat'], '#e8b8a4', 0); on(M, (a0 + a1) / 2 - .09, (a0 + a1) / 2 + .09, y1 - .01, y1 + .31, -.02, .06, 'stone', stone, .01)
        else: on(M, a0 - .12, a1 + .12, y1, y1 + .20, -.02, .028, 'stone', stone, .008)
def cornice(M, b):
    W, h, t, c = b['W'], b['h'], b['trim'], b['corn']; L = lambda y0, y1, d, m='paint', col=t, b_=.01: on(M, 0, W, y0, y1, -.02, d, m, col, b_)
    if c == 'brick': m, k = b['mat'], b['tint']; L(h - .62, h - .54, .05, m, k, 0); L(h - .30, h - .18, .10, m, k, 0); L(h - .18, h - .04, .15, m, k, 0); L(h - .04, h + .05, .19, 'stone', '#b9b0a0'); hi and [on(M, x, x + .11, h - .54, h - .30, -.02, .085, m, k, 0) for x in np.arange(.1, W - .1, .24)]
    elif c == 'stone': L(h - .72, h - .60, .07, 'stone', '#c8bfae'); L(h - .30, h - .16, .16, 'stone', '#c8bfae'); L(h - .16, h + .02, .28, 'stone', '#cfc6b4', .03); hi and [on(M, x, x + .09, h - .42, h - .30, -.02, .13, 'stone', '#c8bfae', 0) for x in np.arange(.08, W - .1, .19)]
    else:
        L(h - .74, h - .67, .06); L(h - .22, h - .12, .34); L(h - .12, h + .02, .44, b_=.02); L(h + .02, h + .05, .47)
        for x in np.linspace(.22, W - .22, max(3, int(W / (.85 if hi else 1.9)))): M.extrude([(0, 0), (.09, .02), (.13, .14), (.24, .26), (.31, .44), (0, .44)], .11, 'paint', t, (x, h - .67, 0), (0, -P2, 0)); hi and M.box((x, h - .64, .06), (.13, .05, .13), 'paint', t, .01)
        hi and [on(M, x + .16, x + .70, h - .60, h - .28, 0, .018, 'paint', t, .012) for x in np.linspace(.22, W - .22, max(3, int(W / .85)))[:-1]]
def goods(M, b, x0, x1, seed):  # what stands in a shop window: floor at .62, .85 m deep
    r = rg(seed + 31); k, y, W = b['shop'], .63, x1 - x0; at_ = lambda n: [(x0 + W * (i + .5) / n + r.normal(0, .03)) for i in range(n)]; Z = lambda: r.uniform(-.62, -.22)
    if k == 'hard':
        for i, x in enumerate(at_(4)): scan1(M, ('wooden_bucket_02', 'metal_jerrycan', 'wooden_bucket_02', 'vintage_oil_lamp')[i], (x, y, -.4), (0, r.uniform(0, 6), 0), 1. if i != 3 else 1.2, 260)
        [M.lathe([(.085, 0), (.09, .01), (.09, .13), (.085, .14), (.02, .145)], 12, 'metal', ('#a8aca8', '#8a3a2a', '#3a5a78')[i % 3], (x, y + .14 * (i % 2), -.72 + .03 * (i % 3))) for i, x in enumerate(at_(9))]; [M.tube([(x + .12 * np.cos(a), 2.0 + .16 * np.sin(a), -.75 + .004 * a) for a in np.linspace(0, 19, 40 if hi else 9)], .012, 5, 'cloth', '#b49a68') for x in at_(3)]; [(M.cyl((x, 1.5, -.80), (x, 2.5, -.80), .015, 6, 'wood', '#a8804e'), M.box((x, 1.42, -.80), (.18, .26, .012), 'metal', '#5a6064', .004)) for x in at_(5)[::2]]
    elif k == 'book': [(M.quad((x0 + W / 2, y0 + .16, -.80), W * .94, .30, 'cards', CD['spines'], (0, 0, 0)), M.b2((x0 + .03, y0 - .02, -.86), (x1 - .03, y0 + .01, -.6), 'wood', '#7a5a3c', 0)) for y0 in (1.0, 1.4, 1.8, 2.2)]; [[M.box((x, y + .02 + .036 * j, z_), (.17, .034, .24), 'paint', ('#7a2a24', '#2c4660', '#46603c', '#b49248', '#d8ccb0')[int(r.integers(5))], .003, rot=(0, a + r.normal(0, .12), 0)) for j in range(int(r.integers(2, 7)))] for x in at_(6) for z_, a in ((Z(), r.uniform(0, 1)),)]
    elif k == 'pharm':
        for i, x in enumerate(at_(3)): M.lathe([(.07, 0), (.10, .02), (.05, .10), (.13, .24), (.15, .42), (.10, .58), (.04, .64), (.05, .70), (.02, .82), (.001, .86)], 18, 'glassy', ('#2c7a5c', '#a8442c', '#2c5a94')[i % 3], (x, y, -.38))
        [M.b2((x0 + .03, y0 - .02, -.86), (x1 - .03, y0, -.6), 'wood', '#e4e0d2', 0) for y0 in (1.25, 1.65, 2.05)]; [M.lathe([(.035, 0), (.035, .12), (.018, .15), (.02, .19), (.001, .195)], 8, 'glassy', ('#6a4a22', '#e8e4d8', '#355a4a')[int(r.integers(3))], (x, y0, -.72)) for y0 in (1.25, 1.65, 2.05) for x in at_(14 if hi else 5)]
    elif k == 'shoe': [boots(M, x, -.34 - .3 * (i % 2), .2 + r.normal(0, .3), 1.1, ('#4a2c1c', '#241a16', '#7a4a28')[i % 3], y + .26 * (i % 2)) for i, x in enumerate(at_(6))]; [M.b2((x0 + .1, y, -.85), (x1 - .1, y + .25, -.5), 'wood', '#7a5a3e', .01)]; M.lathe([(.06, 0), (.04, .1), (.04, .4), (.001, .42)], 10, 'metal', '#3a3c3e', (x0 + W / 2, y, -.3))
    elif k == 'laun': [[M.box((x, y + .03 + .055 * j, -.4), (.30, .05, .24), 'cloth', ('#e8e6de', '#c8d4da', '#e6d8c4', '#a8b8c0')[int(r.integers(4))], .016) for j in range(int(r.integers(3, 8)))] for x in at_(4)]; M.cyl((x0 + .1, 2.35, -.7), (x1 - .1, 2.35, -.7), .012, 6, 'metal', '#8a8e90'); [M.b2((x - .24, 1.35, -.73), (x + .24, 2.28, -.66), 'cloth', ('#e8e6de', '#8fa8b8', '#d8c8a8')[i % 3], .03) for i, x in enumerate(at_(4))]
    elif k == 'cafe': [(M.lathe([(.17, 0), (.03, .02), (.025, .55), (.30, .57), (.30, .60)], 16, 'wood', '#6a4630', (x, y - .5, -.75)), cups(M, x, y + .1, -.75, 2)) for x in at_(2)]; [plant(M, x, y, -.28, .42, 3 if hi else 1, 3) if 0 else M.lathe([(.07, 0), (.10, .16), (.09, .16)], 12, 'paint', '#b0603c', (x, y, -.26)) for x in at_(3)]; M.b2((x0, 1.62, -.10), (x1, 1.64, -.08), 'metal', '#b08c4a', 0); [M.b2((x0 + W * i / 14, .95, -.095 - .02 * (i % 2)), (x0 + W * (i + 1) / 14, 1.62, -.085 - .02 * (i % 2)), 'cloth', '#e6dcc4', 0) for i in range(14 if hi else 0)]
    elif k == 'groc': [M.b2((x0 + .02, .95 + .35 * j, -.86 + .22 * (1 - j)), (x1 - .02, .97 + .35 * j, -.4 + .1 * (1 - j)), 'wood', '#a88858', 0) for j in range(3)]; [M.lathe([(.001, 0), (.04, .015), (.05, .05), (.03, .085), (.001, .08)], 7, 'paint', c, (x + r.normal(0, .02), .97 + .35 * j, -.52 - .1 * (i % 3) + .1 * (1 - j))) for j, c in enumerate(('#a83426', '#c8a038', '#6a8a3a')) for i, x in enumerate(at_(24 if hi else 8))]
    elif k == 'bake':
        for y0, n in ((.68, 5), (1.16, 6), (1.64, 6), (2.12, 5)):
            y0 > .7 and M.b2((x0 + .05, y0 - .03, -.80), (x1 - .05, y0 - .005, -.38), 'wood', '#c09a68', .004)
            for i, x in enumerate(at_(n)):
                if (i + int(y0 * 9)) % 4 == 0: scan2(M, 'croissant', (x, y0, -.55), (0, r.uniform(0, 6), 0), 1.7, 160)
                elif i % 3 == 1: M.lathe([(.001, 0), (.13, .01), (.155, .06), (.11, .115), (.001, .135)], 14, 'paint', ('#b87838', '#a86428')[i % 2], (x, y0, -.55)); hi and [M.box((x + o, y0 + .125, -.55), (.02, .012, .20), 'paint', '#e6c898', .004, rot=(0, .4, 0)) for o in (-.05, .02, .08)]
                else: [M.lathe([(.001, 0), (.05, .03), (.06, .20), (.05, .40), (.001, .43)], 9, 'paint', '#c08a48', (x + .09 * q, y0 + .06, -.72), (P2, .1, 0)) for q in (-1, 0, 1)]
def shopwin(M, b, x0, x1, seed):
    t = b['trim']; y0, y1, yt = .58, 2.62, 3.10; D = -.9; b['shop'] == 'plain' and pane_(M, x0 + .05, x1 - .05, y0, y1, -.5, seed % 8)
    on(M, x0, x1, 0, y0, -.12, -.03, 'wood', t); n = max(1, round((x1 - x0) / 1.1)); [on(M, x0 + .08 + (x1 - x0) * i / n, x0 - .08 + (x1 - x0) * (i + 1) / n, .10, y0 - .08, -.03, -.008, 'wood', t, .012) for i in range(n)] if hi else None; on(M, x0 - .02, x1 + .02, y0 - .02, y0 + .05, -.14, .04, 'wood', t, .012)
    dk = '#54493c'; sheet(M, (x0, y0, D), (x1 - x0, 0, 0), (0, y1 - y0 + .4, 0), 'wood', dk, 3); sheet(M, (x0, y0 + .04, -.1), (x1 - x0, 0, 0), (0, 0, D + .1), 'wood', '#8a7456', 3); sheet(M, (x0, y0, -.1), (0, 0, D + .1), (0, 2.5, 0), 'wood', dk, 3); sheet(M, (x1, y0, D), (0, 0, -D - .1), (0, 2.5, 0), 'wood', dk, 3); sheet(M, (x0, 3.1, D), (x1 - x0, 0, 0), (0, 0, -D - .1), 'plas', '#6a6458', 3)
    M.quad(((x0 + x1) / 2, (y0 + yt) / 2, -.075), x1 - x0, yt - y0, 'glass', [0, 0, 1, 1]); m = max(1, round((x1 - x0) / 1.7)); [on(M, x0 + (x1 - x0) * i / m - .03, x0 + (x1 - x0) * i / m + .03, y0, yt, -.12, -.02, 'wood', t, .008) for i in range(m + 1)]; on(M, x0, x1, y1 - .03, y1 + .03, -.12, -.03, 'wood', t, .006); hi and [on(M, x - .011, x + .011, y1, yt, -.09, -.05, 'wood', t, 0) for x in np.linspace(x0, x1, int((x1 - x0) / .34) + 1)[1:-1]]
    goods(M, b, x0 + .1, x1 - .1, seed)
def leaf_door(M, x0, x1, h, d, t, glass=True, knob=1):  # a door of stiles and panels
    on(M, x0, x1, 0, h, d - .045, d, 'wood', t, .005); a, c = x0 + .13, x1 - .13
    if glass: M.b2((a, 1.0, d - .002), (c, h - .15, d + .004), 'glassy', '#141a1c', 0); [on(M, p, q, r_, s, d, d + .018, 'wood', t, .004) for p, q, r_, s in ((a - .03, a, .97, h - .12), (c, c + .03, .97, h - .12), (a, c, .97, 1.0), (a, c, h - .15, h - .12))]; on(M, a, c, .16, .84, d, d + .014, 'wood', t, .012)
    else: [on(M, p, q, r_, s, d, d + .014, 'wood', t, .012) for p, q in ((a, (a + c) / 2 - .04), ((a + c) / 2 + .04, c)) for r_, s in ((.16, .82), (.98, h - .16))] if hi else on(M, a, c, .16, h - .16, d, d + .012, 'wood', t, 0)
    kx = x1 - .07 if knob > 0 else x0 + .07; M.lathe([(.012, 0), (.012, .03), (.028, .045), (.026, .065), (.001, .072)], 10, 'metal', '#c8a860', (kx, 1.02, d), (P2, 0, 0)); on(M, kx - .025, kx + .025, .92, 1.12, d, d + .004, 'metal', '#b89a58', 0)
def build(b):
    M = Mesh('q'); W, h, m, t = b['W'], b['h'], b['mat'], b['trim']; L = parts(b); win = windows(b); holes = [(p, q, y0, y1) for p, q, y0, y1 in win]; r = rg(len(b['id']) + int(h * 10)); brick = m != 'clap'
    gl = [(c, p, q) for c, p, q in L if c != 'P']; holes += [(p, q, 0, 3.10) if c in 'WD' else (p + .15, q - .15, 0, 2.75) if c == 'S' else (p, q, 0, 3.0) if c == 'G' else ((p + q) / 2 - .8, (p + q) / 2 + .8, .95, 2.75) for c, p, q in gl]
    wall(M, 'n', 0, 0, W, h, holes, m, b['tint'], 0, .16, 2.2); sheet(M, (0, h, -.3), (0, 0, 0) if 0 else (W, 0, 0), (0, .001, .0) if 0 else (0, -.7, 0), m, b['tint'], 9) if 0 else M.b2((0, h, -.32), (W, h + .04, .02), 'stone', '#a8a090', 0)
    shop = any(c == 'W' for c, *_ in L)
    for c, p, q in L:
        if c == 'P':
            (on(M, p + .03, q - .03, 0, TOP - .1, -.02, .09, m if brick else 'wood', b['tint'] if brick else t, .008), on(M, p, q, 0, .34, -.02, .12, 'stone', '#a8a092', .012), on(M, p, q, TOP - .42, TOP - .30, -.02, .12, 'stone' if brick else 'wood', '#c8bfae' if brick else t, .01))
        elif c == 'W': shopwin(M, b, p, q, int(p * 7) + len(b['id']))
        elif c == 'D':
            d = -.95; sheet(M, (p, 0, d - .07), (q - p, 0, 0), (0, 3.1, 0), 'dark', '#1a1816', 9); [sheet(M, *a, 'wood', t, 3) for a in (((p, 0, 0), (0, 0, d), (0, 3.1, 0)), ((q, 0, d), (0, 0, -d), (0, 3.1, 0)), ((p, 3.1, d), (q - p, 0, 0), (0, 0, -d)))]; on(M, p, q, 2.45, 3.1, d - .06, d, 'wood', t, .01); M.b2((p + .1, 2.55, d), (q - .1, 3.0, d + .006), 'glassy', '#1a2022', 0); [on(M, a, a + .14, 0, 2.45, d - .06, d + .01, 'wood', t, .008) for a in (p, q - .14)]; leaf_door(M, p + .16, q - .16, 2.42, d - .01, t); M.quad(((p + q) / 2, .008, d / 2), q - p, -d, 'cards', CD['stain0'], (-P2, 0, 0)); sheet(M, (p, .004, 0), (q - p, 0, 0), (0, 0, d), 'tile', '#d8d2c2', 2)
        elif c == 'S':
            a, e = p + .15, q - .15; sheet(M, (a, 0, -.40), (e - a, 0, 0), (0, 2.75, 0), 'dark', '#1a1816', 9); sheet(M, (a, 2.75, -.36), (e - a, 0, 0), (0, 0, .36), 'wood', t, 3); [sheet(M, *z_, 'wood', t, 3) for z_ in (((a, 0, 0), (0, 0, -.36), (0, 2.75, 0)), ((e, 0, -.36), (0, 0, .36), (0, 2.75, 0)))]; M.b2((a + .05, 2.28, -.36), (e - .05, 2.70, -.35), 'glassy', '#20282a', 0); on(M, a, e, 2.20, 2.28, -.38, -.30, 'wood', t); leaf_door(M, a + .06, e - .06, 2.2, -.33, '#3c4a42' if t[1] in 'def' else t, False, 1 if int(p) % 2 else -1); [on(M, a + s, a + s + .06, 0, 2.75, -.38, -.30, 'wood', t, .005) for s in (0, e - a - .06)]
            on(M, a - .16, a, 0, 2.95, -.02, .07, 'stone' if brick else 'wood', '#c8bfae' if brick else t); on(M, e, e + .16, 0, 2.95, -.02, .07, 'stone' if brick else 'wood', '#c8bfae' if brick else t); on(M, a - .22, e + .22, 2.95, 3.16, -.02, .16, 'stone' if brick else 'wood', '#c8bfae' if brick else t, .02); b.get('stoop') and M.b2((a - .1, 0, -.02), (e + .1, .10, .42), 'stone', '#b8b0a0', .015)
        elif c == 'G':
            n = 4; sheet(M, (p, 0, -.30), (q - p, 0, 0), (0, 3., 0), 'dark', '#141312', 9); [(on(M, p + .04 + (q - p - .08) * i / n + .01, p + .04 + (q - p - .08) * (i + 1) / n - .01, .02, 2.94, -.28, -.22, 'wood', t, .006), M.b2((p + .16 + (q - p - .08) * i / n, 1.95, -.222), (p - .08 + (q - p - .08) * (i + 1) / n, 2.75, -.21), 'glassy', '#1a2022', 0), hi and [M.strut((p + .12 + (q - p - .08) * i / n, y0, -.20), (p - .04 + (q - p - .08) * (i + 1) / n, y1, -.20), .09, .03, 'wood', t) for y0, y1 in ((.2, 1.7),)]) for i in range(n)]; [M.b2((x - .02, y, -.21), (x + .02, y + .3, -.18), 'metal', '#2a2c2e', 0) for x in (p + .3, q - .3) for y in (.3, 2.4)]; on(M, p - .1, q + .1, 3.0, 3.26, -.05, .06, 'stone', '#c0b6a4', .01); [M.lathe([(.16, 0), (.10, .25), (.001, .3)], 10, 'stone', '#8a8478', (x, 0, .1)) for x in (p, q)]
        elif c == 'B': sash(M, b, (p + q) / 2 - .8, (p + q) / 2 + .8, .95, 2.75, int(p * 9), True)
    [sash(M, b, *w, i) for i, w in enumerate(win)]; cornice(M, b); M.b2((.03, 0, -1.22), (W - .03, h - .02, -1.14), 'dark', '#1a1816', 0)  # nothing shines through a house
    if shop:  # board over the shop with its moulding; the sign itself belongs to the morning
        x0, x1 = min(p for c, p, q in L if c in 'WD') - .5, max(q for c, p, q in L if c in 'WD') + .5; x0, x1 = max(0, x0), min(W, x1); on(M, x0, x1, 3.10, 3.86, -.10, .10, 'wood', t, .01); on(M, x0 - .02, x1 + .02, 3.86, 3.96, -.02, .20, 'wood', t, .015); on(M, x0, x1, 3.96, 4.0, -.02, .26, 'metal', '#8a8e88', 0); on(M, x0, x1, 3.08, 3.14, -.02, .13, 'wood', t, .01)
    elif brick: on(M, 0, W, 3.56, 3.76, -.02, .06, 'stone', '#c8bfae', .01)
    if brick and not b.get('corner'): on(M, 0, W, 0, .42, -.02, .035, 'stone', '#9c9486', .01) if not shop and 'G' not in b['floor'] else None
    if b['id'] == 'cafe': hang(M, W - .5, 'cup')
    if b['id'] == 'groc': hang(M, .4, 'apple')
    if b['id'] == 'book': pass
    if b.get('esc'): [escape(M, b, x) for x in ([W * .5 - 1.6] if b['esc'] == 1 else [1.3, W - 4.6])]
    dn = W - .10; M.cyl((dn, .2, .12), (dn, h - .75, .12), .045, 8, 'metal', '#5c605c'); [on(M, dn - .07, dn + .07, y, y + .04, 0, .17, 'metal', '#4a4e4a', 0) for y in np.arange(.6, h - 1, 2.)]; hi and M.tube([(dn, .22, .12), (dn, .10, .14), (dn, .05, .24)], .045, 8, 'metal', '#5c605c')
    r.random() < .9 and lampb(M, W * .5 if not shop else .28, 3.35 if not shop else 4.35)
    if m != 'clap': drips(M, 'n', 0, .3, W - .3, h - .8, 1.6, 4, len(b['id']) * 3 + int(W), 'drip0', 1.3); 
    return M
def hang(M, x, what):  # no word: the thing itself, in iron and paint
    M.tube([(x, 4.35, 0), (x, 4.38, 1.05)], .016, 6, 'dark', '#2a2c2c'); M.tube([(x, 3.9, .02), (x, 4.1, .35), (x, 4.36, .62)], .011, 5, 'dark', '#2a2c2c'); [M.cyl((x, 4.0, z), (x, 4.36, z), .005, 4, 'dark', '#2a2c2c') for z in (.38, .82)]
    if what == 'cup': M.box((x, 3.68, .60), (.05, .62, .72), 'wood', '#2f4a40', .02); [(M.box((x + s * .03, 3.64, .58), (.012, .24, .30), 'paint', '#efe6d0', .005), M.tube([(x + s * .034, 3.72, .73), (x + s * .034, 3.70, .83), (x + s * .034, 3.60, .82), (x + s * .034, 3.57, .73)], .016, 6, 'paint', '#efe6d0'), M.box((x + s * .03, 3.50, .58), (.012, .03, .46), 'paint', '#efe6d0', .005)) for s in (-1, 1)]
    else: M.lathe([(.001, -.24), (.14, -.22), (.27, 0), (.24, .16), (.10, .2), (.02, .15)], 18, 'paint', '#a83428', (x, 3.72, .60)); M.cyl((x, 3.86, .60), (x, 4.0, .60), .014, 6, 'dark', '#3a2a1c'); M.box((x, 3.96, .69), (.02, .07, .16), 'paint', '#4c7a34', .008, rot=(.3, 0, 0))
def lampb(M, x, y): M.tube([(x, y + .15, 0), (x, y + .42, .18), (x, y + .40, .48), (x, y + .24, .58)], .018, 6, 'dark', '#23302a'); M.lathe([(.20, 0), (.17, .04), (.06, .12), (.04, .2)], 14, 'metal', '#2c4a3c', (x, y + .06, .58)); M.lathe([(.001, -.10), (.055, -.07), (.065, 0)], 10, 'paint', '#efe8d4', (x, y + .07, .58)); on(M, x - .06, x + .06, y + .05, y + .27, 0, .02, 'metal', '#23302a', 0)
def escape(M, b, x):  # iron balconies and steep stairs between them
    t = '#2b302e'; u = b['up']; st = (b['h'] - .95 - TOP) / u; Y = [TOP + st * j + st * .14 for j in range(u)]; w, d = 3.3, 1.0
    for j, y in enumerate(Y):
        [M.strut((x, y, z), (x + w, y, z), .04, .07, 'metal', t) for z in (.04, d)]; [M.b2((x + .02, y + .02, z), (x + w - .02, y + .035, z + .035), 'metal', t, 0) for z in np.linspace(.08, d - .06, 9 if hi else 3)]; [M.strut((x + a, y - .45, .02), (x + a, y - .02, d - .05), .035, .035, 'metal', t) for a in (.1, w - .1)]
        [M.strut(p, q, .03, .03, 'metal', t) for yy in (y + .95, y + .5) for p, q in (((x, yy, .02), (x, yy, d)), ((x, yy, d), (x + w, yy, d)), ((x + w, yy, d), (x + w, yy, .02)))]; [M.cyl((a, y, d), (a, y + .95, d), .009 if a not in (x, x + w) else .016, 5, 'metal', t) for a in np.linspace(x, x + w, 23 if hi else 4)]; hi and [M.cyl((a, y, z), (a, y + .95, z), .009, 5, 'metal', t) for a in (x, x + w) for z in np.linspace(.1, d - .1, 6)]
        if j: y0 = Y[j - 1]; [M.strut((x + .55 + q, y0 + .04, .30), (x + 2.6 + q * 0, y + .02, .30), .012, .16, 'metal', t) for q in (0,)]; M.strut((x + .55, y0 + .04, .78), (x + 2.6, y + .02, .78), .012, .16, 'metal', t); [M.b2((x + .55 + 2.05 * k - .08, y0 + .04 + (y - y0) * k, .30), (x + .55 + 2.05 * k + .08, y0 + .06 + (y - y0) * k, .78), 'metal', t, 0) for k in np.linspace(.08, .95, 9 if hi else 4)]
    y = Y[0]; [M.strut((x + a, 2.7, d + .05), (x + a, y + 1.0, d + .05), .02, .04, 'metal', t) for a in (.5, .92)]; [M.cyl((x + .5, q, d + .05), (x + .92, q, d + .05), .010, 5, 'metal', t) for q in np.arange(2.8, y + .9, .3)]; hi and [M.quad((x + a, y - .7, .012), .5, 1.1, 'cards', CD['rust0'], (0, 0, 0)) for a in (.3, w - .3)]
W0 = {k: begin('st_' + k) for k in 'smn'}
for b in H_ + [BAK]:
    Q = build(b); Q.bake(20 if hi else 8, 1.3, 0., .36); M = W0[chunk(b)]
    if not hasattr(M, 'ao'): M.ao = {}
    n0 = {m: len(q) for m, q in M.parts.items()}; put(M, Q, b)
    # flanks and roof, seen where a house stands higher than its neighbour or on a corner
    s, zz = b['side'], sorted((b['z0'], b['z1'])); R_ = Mesh('r')
    if s != 's':
        x0, x1 = (SX + 12, SX + 18) if s == 'e' else (SX - 18, SX - 12); u = -.02
        for z, o in ((zz[0], -1), (zz[1], 1)): (sheet(R_, (x0, 0, z + o * u * 0), (x1 - x0, 0, 0), (0, b['h'], 0), b['mat'], b['tint'], 3) if o > 0 else sheet(R_, (x1, 0, z), (x0 - x1, 0, 0), (0, b['h'], 0), b['mat'], b['tint'], 3))
        sheet(R_, (x0, b['h'] - .3, zz[1]), (x1 - x0, 0, 0), (0, 0, zz[0] - zz[1]), 'tar', '#5a5854', 4); xb = SX + 18 if s == 'e' else SX - 18; hi and [R_.b2((xb - .6 * np.sign(xb - SX) - .3, b['h'] - .3, z - .45), (xb - .6 * np.sign(xb - SX) + .3, b['h'] + 1.0, z + .45), b['mat'], b['tint'], .01) for z in ((zz[0] + zz[1]) / 2,)]
    else: [sheet(R_, *a, b['mat'], b['tint'], 3) for a in (((SX - 6, 0, 6), (0, 0, -6), (0, 6.4, 0)) if 0 else ((SX - 6, 0, 0), (0, 0, 6), (0, 6.4, 0)), ((SX + 6, 0, 6), (0, 0, -6), (0, 6.4, 0)))]
    M.merge(R_)
    print(b['id'], sum(map(len, Q.parts.values())))
# ---- the filler houses beside the hall and the arches, plain brick; the walls of the side street
M = W0['n']
for s, z0, z1, h in (('e', -78, -76, 7), ('e', -94, -92, 7), ('w', -104, -102, 7), ('w', -120, -116, 8)): pl = SX + (12 if s == 'e' else -12); wall(M, s, pl, z0, z1, h, [], 'brickb', '#e8d4c8', 0, .1, 2.); onwall(M, s, pl, z0, z1, h - .2, h + .04, -.3, .1, 'stone', '#b8b0a0', .01); onwall(M, s, pl, z0, z1, 0, .4, 0, .05, 'stone', '#9c9486', .01); x0, x1 = sorted((pl, pl + (6 if s == 'e' else -6))); sheet(M, (x0, h - .1, z1), (x1 - x0, 0, 0), (0, 0, z0 - z1), 'tar', '#5a5854', 4)
M = W0['m']; r = rg(8)
for sg in (1, -1):
    for z, sd in ((-31, 'n'), (-38, 's')):
        a0, a1 = sorted((SX + sg * 18, SX + sg * 30)); pl = z; tint = '#e6d2c4' if sg > 0 else '#f0e4d8'; H = [(a0 + 1.4 + 2.6 * i, a0 + 2.5 + 2.6 * i, y, y + 1.6) for i in range(4) for y in (1.1, 4.6)]; Q = Mesh('q')
        wall(Q, 'n', 0, 0, 12, 8, [(p - a0, q - a0, c, d) for p, q, c, d in H], 'brickb' if sg > 0 else 'brickp', tint, 0, .16, 2.4); fake = dict(id='x' + sd, mat='brick', trim='#d8d0be'); [sash(Q, fake, p - a0, q - a0, c, d, i) for i, (p, q, c, d) in enumerate(H)]; Q.b2((0, 7.7, -.3), (12, 8.04, .14), 'stone', '#b8b0a0', .01); Q.b2((0, 0, -.02), (12, .4, .05), 'stone', '#9c9486', .01)
        M.merge(Q, (a1, 0, z) if sd == 's' and 0 else (a0 if sd == 's' else a1, 0, z) if 0 else ((a1, 0, z) if sd == 'n' else (a0, 0, z)), np.pi if sd == 'n' else 0)
# corner houses show shop windows' worth of brick to the crossing: a painted wall, long faded, is left to the mornings
# ---- the ground: road with a hollow at the kerb, broad walks of slabs, a bed of old brick under the trees
G_ = begin('st_floor'); Zs, Zn = 4., -121.; KX = 6.2
def strip(x0, x1, z0, z1, f, mat, tint, sx, sz, F=G_):
    X, Z = np.linspace(x0, x1, sx + 1), np.linspace(z1, z0, max(1, int((z1 - z0) / (sz * (2.2 if LO else 1)))) + 1); V = [(x, f(x), z) for z in Z for x in X]; n = sx + 1; Tm = TILE[mat]; Fc = [[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for j in range(len(Z) - 1) for i in range(sx)]; F.add(np.array(V), Fc, mat, tint, uv=[[(V[v][0] / Tm, -V[v][2] / Tm) for v in f_] for f_ in Fc])
dip = lambda x: -.075 * SMO((abs(x - SX) - 2.2) / (KX - 2.2)); SMO = lambda t: (lambda k: k * k * (3 - 2 * k))(np.clip(t, 0, 1))
for a, c in ((SX - KX, SX - 1.1), (SX + 1.1, SX + KX)): strip(a, c, -118.8, -4.2, dip, 'fasph', '#ffffff', 6 if hi else 3, 2.5)
strip(SX - 1.1, SX + 1.1, -118.8, -4.2, lambda x: 0., 'fwood' if 0 else 'fconc', '#8a6a54', 1, 3.)
for s in (-1, 1):
    a, c = sorted((SX + s * (KX + .16), SX + s * 13.)); strip(a, c, -121, 0.2, lambda x: 0., 'fwalk', '#e8e2d6', 3 if hi else 2, 2.); a, c = sorted((SX + s * 13., SX + s * 34)); strip(a, c, -38.2, -30.8, lambda x: -.02, 'fasph', '#ffffff', 5, 2.)
strip(SX - KX, SX + KX, -4.2, .2, lambda x: 0., 'fwalk', '#e8e2d6', 3, 2.); strip(SX - KX, SX + KX, -121, -118.8, lambda x: 0., 'fwalk', '#e8e2d6', 3, 2.)
M = W0['s']; K_ = {'s': (-4.2, -32), 'm': (-37, -78), 'n': (-78, -118.8)}
for c, (z0, z1) in K_.items():
    M = W0[c]
    for s in (-1, 1):
        for i, z in enumerate(np.arange(z1, z0 - .1, 2.4)): e = min(z + 2.39, z0); M.b2((SX + s * (KX + .08) - .09, -.12, z), (SX + s * (KX + .08) + .09, .006, e), 'stone', ('#c4bcae', '#b8b0a2', '#ccc4b4')[i % 3], .012)
    for s in (-1, 1): [M.b2((SX + s * 1.1 - .06, -.02, z), (SX + s * 1.1 + .06, .018, min(z + 1.19, z0)), 'brickb', '#e0b8a4', .008) for z in np.arange(z1, z0 - .1, 1.2 if hi else 6)]
M = W0['s']; M.b2((SX - KX, -.12, -4.28), (SX + KX, .006, -4.12), 'stone', '#c4bcae', .01); W0['n'].b2((SX - KX, -.12, -118.88), (SX + KX, .006, -118.72), 'stone', '#c4bcae', .01)
C_ = begin('st_marks'); dn = lambda x, z, w, d, k, yaw=0, y=.012, t='#ffffff': C_.quad((x, y, z), w, d, 'cards', CD[k], (-P2, yaw, 0), t)
M = W0['m']  # the crossing: broad stripes, worn by a year of feet
for s in (-1, 1):
    for i in range(8): x = SX + s * (1.5 + .60 * i); C_.quad((x, dip(x) + .014, -34.5), .34, 3.4, 'cards', [CD['pic0'][0] + .012, CD['pic0'][3] - .012, CD['pic0'][0] + .014, CD['pic0'][3] - .010], (-P2, 0, 0), '#cfcac0')
for z in (-12.5, -30, -41, -58, -75, -96, -113):  # drains and covers
    for s in (-1, 1): x = SX + s * (KX - .28); y = dip(x) + .012; q = W0['s' if z > -34 else 'm' if z > -78 else 'n']; q.b2((x - .22, y - .03, z - .32), (x + .22, y, z + .32), 'dark', '#0c0d0e', 0); [q.b2((x - .21, y - .01, z - .29 + .083 * i), (x + .21, y + .012, z - .25 + .083 * i), 'metal', '#3c4042', .004) for i in range(8 if hi else 3)]
for x, z in ((SX - 3.4, -21), (SX + 3.6, -49), (SX - 3.2, -90), (SX + 3.4, -109)): q = W0['s' if z > -34 else 'm' if z > -78 else 'n']; y = dip(x) + .004; q.lathe([(.36, 0), (.36, .012), (.33, .014), (.001, .014)], 24, 'metal', '#50545a', (x, y, z)); hi and [q.lathe([(.022, 0), (.018, .006), (.001, .007)], 6, 'metal', '#5c6064', (x + a * .07, y + .013, z + c * .07)) for a in range(-4, 5) for c in range(-4, 5) if a * a + c * c < 18]
[dn(SX + r.uniform(-5, 5), z, r.uniform(.6, 1.4), r.uniform(.6, 1.4), ('oil', 'stain0', 'stain1')[i % 3], r.uniform(0, 6), .016) for i, z in enumerate(np.linspace(-6, -116, 26 if hi else 8)) if 0 or True]
[dn(SX + s * r.uniform(7.2, 11.4), z, r.uniform(.5, 1.6), r.uniform(.5, 1.6), ('stain0', 'stain1')[i % 2], r.uniform(0, 6), .009) for s in (-1, 1) for i, z in enumerate(np.linspace(-3, -117, 34 if hi else 10))]
# iron grids round the trees; earth in them
for x, z in LIMES:
    q = W0['s' if z > -34 else 'm' if z > -78 else 'n']; q.b2((x - .8, -.03, z - .8), (x + .8, .012, z + .8), 'dark', '#2a2018', 0); [[q.strut((x + a * R1, .02, z + c * R1), (x + a2 * R1, .02, z + c2 * R1), .05, .022, 'metal', '#33383a') for (a, c), (a2, c2) in zip(Pp, Pp[1:] + Pp[:1])] for R1 in ((.79, .62, .45) if hi else (.79,)) for Pp in ([(-1, -1), (1, -1), (1, 1), (-1, 1)],)]; hi and [q.strut((x + a * .42, .02, z + c * .42), (x + a * .79, .02, z + c * .79), .03, .02, 'metal', '#33383a') for a in (-1, -.5, 0, .5, 1) for c in (-1, -.5, 0, .5, 1) if max(abs(a), abs(c)) == 1]
# ---- hydrants and mailboxes against the walls
for x, z, yaw in ((SX + 11.55, -13.7, -P2), (SX - 11.55, -37.6 - 1.2, P2), (SX + 11.55, -76.8, -P2), (SX - 11.55, -103, P2)): scan1(W0['s' if z > -34 else 'm' if z > -78 else 'n'], 'fire_hydrant', (x, 0, z), (0, yaw, 0), 1., 1500, tint='#ffffff')
def mail(M, x, z, yaw):
    Q = Mesh('m'); t = '#2c4a6e'; Q.b2((-.26, .22, -.22), (.26, .98, .22), 'metal', t, .012); Q.extrude([(.22 * np.cos(a), .22 * np.sin(a)) for a in np.linspace(0, np.pi, 13 if hi else 6)], .52, 'metal', t, (0, .98, 0), (0, P2, 0)); [Q.b2((a - .025, 0, c - .025), (a + .025, .24, c + .025), 'metal', t, 0) for a in (-.22, .22) for c in (-.18, .18)]; Q.box((0, 1.07, .205), (.38, .10, .03), 'metal', '#23405e', .008, rot=(-.42, 0, 0)); Q.b2((-.12, .55, .22), (.12, .78, .226), 'paint', '#e8e4d8', .002); Q.lathe([(.02, 0), (.02, .012), (.001, .014)], 10, 'metal', '#b8a060', (.2, .5, .22), (P2, 0, 0)); M.merge(Q, (x, 0, z), yaw)
mail(W0['s'], SX - 11.62, -23.6, P2); mail(W0['m'], SX + 11.62, -64.0, -P2); mail(W0['n'], SX + 11.62, -107.6, -P2)
# ---- wires over the street, from bracket to bracket; poles stand in the yards behind
w = begin('st_wires'); T_ = '#1c1e20'
for z, z2, y, y2 in ((-6, -9, 7.0, 6.4), (-20, -19, 6.9, 7.6), (-29, -30, 7.1, 8.0), (-41, -43, 6.2, 7.8), (-55, -58, 7.4, 6.9), (-70, -72, 6.6, 8.6), (-84.5, -83, 8.6, 5.7), (-99, -98, 6.4, 6.9), (-111, -112, 5.7, 8.2)): w.hang((SX - 12, y, z), (SX + 12, y2, z2), .55, .011, 14 if hi else 7, mat='dark', tint=T_)
for s in (-1, 1):
    P = [(SX + s * 18.9, 0, z) for z in (1.5, -28, -48, -72, -98, -119)]
    for i, (x, _, z) in enumerate(P):
        w.cyl((x, 0, z), (x, 11.8, z), .15, 9, 'wood', '#6a5644', r2=.10); [w.b2((x - 1.1, y, z - .05), (x + 1.1, y + .11, z + .05), 'wood', '#6a5644', .005) for y in (10.6, 11.2)]; [w.lathe([(.03, 0), (.045, .04), (.025, .08), (.035, .11), (.001, .13)], 8, 'glassy', '#4a7a6a', (x + a, y + .11, z)) for a in (-.95, -.45, .45, .95) for y in (10.6, 11.2)]; i % 2 == 1 and (w.lathe([(.001, 0), (.22, .02), (.24, .1), (.24, .8), (.20, .86), (.001, .88)], 12, 'metal', '#7c8486', (x - s * .38, 9.2, z)))
        if i: [w.hang((x + a, y + .23, P[i - 1][2]), (x + a, y + .23, z), .5, .012, 8 if hi else 4, mat='dark', tint=T_) for a in (-.95, -.45, .45, .95) for y in ((10.6, 11.2) if hi else (11.2,))]
# ---- both ends and what lies behind: yards with a fence beside the bakery, a rail over the water in the north, wooded hills
E_ = begin('st_ends'); r = rg(21)
for s in (-1, 1):
    x0, x1 = sorted((SX + s * 6, SX + s * 12.2)); E_.b2((x0, 0, .45), (x1, .55, .75), 'brickb', '#e8d0c4', .01); E_.b2((x0, .55, .40), (x1, .63, .80), 'stone', '#b8b0a0', .012); [E_.b2((x, .63, .57), (x + .09, 1.55 + .05 * (i % 2 == 0), .60), 'wood', '#dcd6c6', .006) for i, x in enumerate(np.arange(x0 + .1, x1 - .1, .16 if hi else .4))]; [E_.b2((x0, y, .60), (x1, y + .08, .64), 'wood', '#dcd6c6', 0) for y in (.8, 1.3)]
    s_ = SX + s * 18.4
    for z in (-32.2, -34.5, -36.8): E_.b2((s_ - .3, 0, z - .8), (s_ + .3, .5, z + .8), 'wood', '#7a6048', .015); E_.b2((s_ - .25, .46, z - .75), (s_ + .25, .49, z + .75), 'dark', '#2a2018', 0); [E_.quad((s_ + r.normal(0, .08), .72, z + a), .62, .56, 'leafc', LC((13, 15, 14)[i % 3]), (0, r.uniform(0, 6), 0)) for i, a in enumerate(np.linspace(-.6, .6, 7 if hi else 3))]
z = -120.45; [E_.b2((x - .16, 0, z - .16), (x + .16, 1.12, z + .16), 'stone', '#b4ac9c', .02) for x in np.arange(SX - 12, SX + 12.1, 3)]; [E_.cyl((SX - 12, y, z), (SX + 12, y, z), .03, 8, 'metal', '#3a4a44') for y in (.35, .70, 1.0)]; E_.b2((SX - 14, -3, z - .5), (SX + 14, 0, z + .2), 'stone', '#9c9486', 0)
out13('street', S, bake=[], rays=0) if 0 else None
B_ = begin('st_back')  # hills and firs: colour only, the haze does the rest
def ridge(cx, cz, R0, h, a0, a1, tint, n, seed, base=-3.):
    q = rg(seed); A = np.linspace(a0, a1, n); hh = h * (.55 + .45 * np.sin(A * 3.1 + seed) * np.sin(A * 1.3 + 2)) + h * .12 * q.normal(0, 1, n) * .4; P = [(cx + np.sin(a) * R0, cz - np.cos(a) * R0) for a in A]; V = [(x, base, z) for x, z in P] + [(x * .93 + cx * .07, base + (u - base) * .62, z * .93 + cz * .07) if 0 else (x, base + (u - base) * .6, z) for (x, z), u in zip(P, hh)] + [(x, u, z) for (x, z), u in zip(P, hh)]; F = [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)] + [[n + i, n + i + 1, 2 * n + i + 1, 2 * n + i] for i in range(n - 1)]; B_.add(np.array(V), F, 'back', tint)
    for i in range(int(n * (5 if hi else 2))):  # the saw of firs along the top
        k = q.integers(n - 1); t = q.random(); x, z = (P[k][j] * (1 - t) + P[k + 1][j] * t for j in (0, 1)); u = hh[k] * (1 - t) + hh[k + 1] * t; w_ = h * q.uniform(.03, .055) + .5; H = w_ * q.uniform(2.4, 3.8); d = np.array([np.cos(A[k]), 0, np.sin(A[k])]); y = u - H * q.uniform(.15, .5); p = np.array([x, y, z]); B_.add(np.array([p - d * w_, p + d * w_, p + (0, H, 0)]), [[0, 1, 2]], 'back', tint)
ridge(SX, -40, 330, 58, -np.pi, np.pi, '#5f6e70', 90, 3); ridge(SX, -40, 190, 26, -2.75, -.55, '#47564a', 50, 5); ridge(SX, -40, 190, 24, .55, 2.75, '#47564a', 50, 9); ridge(SX, -40, 120, 17, 2.1, 4.2, '#3d4c36', 60, 12)
B_.add(np.array([(SX - 320, -2.6, -124), (SX + 320, -2.6, -124), (SX + 320, -2.6, -366), (SX - 320, -2.6, -366)]), [[0, 1, 2, 3]], 'back', '#8c9ca2')
for i in range(26 if hi else 14):  # roofs of the town behind the fronts
    s = 1 if i % 2 else -1; x, z = SX + s * r.uniform(27, 62), r.uniform(-118, 28); h, w_, d = r.uniform(5, 8.4), r.uniform(4, 7), r.uniform(4, 6)
    if -42 < z < -27: z += 18
    if (s > 0 and x - w_ < 239 and z + d > -93 and z - d < -77) or (s < 0 and x + w_ > 183 and z + d > -117 and z - d < -103): continue  # the two rooms
    t = ('#a89c8a', '#8a6a5a', '#9aa2a0', '#b0a488', '#7c8478')[int(r.integers(5))]; B_.b2((x - w_, -1, z - d), (x + w_, h - 1.6, z + d), 'back', t, 0); V = np.array([(x - w_ - .3, h - 1.8, z - d - .3), (x + w_ + .3, h - 1.8, z - d - .3), (x + w_ + .3, h - 1.8, z + d + .3), (x - w_ - .3, h - 1.8, z + d + .3), (x - w_ - .3, h + 1.4, z), (x + w_ + .3, h + 1.4, z)]); B_.add(V, [[3, 2, 5, 4], [1, 0, 4, 5], [0, 3, 4], [2, 1, 5]], 'back', '#54504c')
B_.add(np.array([(SX - 320, -.32, 300), (SX + 320, -.32, 300), (SX + 320, -.32, -124), (SX - 320, -.32, -124)]), [[0, 1, 2, 3]], 'back', '#5c5f48')  # yards and meadows; the trees on them are set by art_street.js
for M in S:
    if M.name in ('st_ends',): M.bake(16 if hi else 6, 1.2, 0., .4)
aofloor(G_, [M for M in S if M.name in ('st_s', 'st_m', 'st_n', 'st_ends')], 16 if hi else 6, 1.2, .45)
out13('street', S, bake=[])
