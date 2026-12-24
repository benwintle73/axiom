# Facade kit of the city: bays 4 m wide, face on z 0 looking to +z, ground floor 5 m, floors 3.4 m. street.js stacks them. run: [LO=1] /opt/bl/v/bin/python tools/blender/city_facade.py
from city_lib import *
W, H, G = 4., 3.4, 5.; ST, ST2, BR, DK, GR = '#f4f0e6', '#dcd6ca', '#6b5238', '#2b2d30', '#8d938f'; HP = np.pi / 2; L = []
def new(n): m = Mesh(n); L.append(m); return m
def r(a, b): return a + (b - a) * rng.random()
def leafy(m, x0, x1, y, z, n=3, hang=True, k=1.):  # planted edge
    n = max(1, n if not LO else (n + 1) // 2)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + .5) / n + r(-.1, .1); w = (x1 - x0) / n * 1.5; t = str(rng.choice(['#ffffff', '#e8f0d0', '#d8e0b8']))
        m.card((x, y - .04, z), w, r(.5, .8) * k, str(rng.choice(['shrub', 'flowers', 'sprig'])), r(-.35, .35), r(-.1, .35), t)
        if hang: m.quad((x, y - .42 * k, z + .16), w, .95 * k, 'leaf', 'trail', (0, 0, 0), t, ao=.8)
def rebar(m, p, d, n=4):
    if LO: n = min(n, 2)
    for i in range(n): a = np.array(p, float) + (r(-.5, .5) * 1.2, 0, 0); b = a + np.array(d, float) * r(.5, 1.1); m.tube([a, (a + b) / 2 + (r(-.1, .1), r(-.05, .1), 0), b + (r(-.2, .2), -r(.05, .3), 0)], .014, 5, 'char', '#a07860')
# ---- upper floors
m = new('f_fin')  # A: deep white fins
m.b2((-2, 0, -.3), (2, .62, -.06), 'stone', ST, .02); m.b2((-2, 3.14, -.3), (2, 3.4, -.1), 'metal', BR, .01); m.b2((-2.2, 0, -.3), (-1.8, 3.4, .46), 'stone', ST, .05); m.win((0, 1.88, -.24), 4, 2.6)
for x in (-.66, .66): m.b2((x - .06, .62, -.24), (x + .06, 3.14, .14), 'metal', BR, .015)
m.b2((-1.8, 1.42, -.24), (1.8, 1.47, -.17), 'metal', BR, 0)
m = new('f_bal')  # B: scalloped balconies, planted
xs = np.linspace(-2, 2, 5 if LO else 13); ed = [(x, .62 + .72 * np.cos(x / 2 * HP) ** .8) for x in xs]; plan = [(-2, .4)] + [(x, -z) for x, z in ed] + [(2, .4)]
m.extrude(plan, .26, 'stone', ST, (0, .13, 0), (-HP, 0, 0), .045)
for (a, za), (b, zb) in zip(ed[:-1], ed[1:]):
    q = np.arctan2(-(zb - za), b - a); w = np.hypot(b - a, zb - za); m.quad(((a + b) / 2, .72, (za + zb) / 2 - .07), w, .86, 'glass', (0, 0, 1, 1), (0, q, 0)); m.cyl((a, 1.17, za - .07), (b, 1.17, zb - .07), .028, 6, 'metal', BR, capb=False, capt=False)
m.b2((-2, .26, -.4), (2, .34, -.3), 'metal', BR, 0); m.b2((-2.14, 0, -.42), (-1.86, 3.4, .3), 'stone', ST, .04); m.win((0, 1.74, -.36), 4, 2.86); m.b2((-2, 3.16, -.42), (2, 3.4, -.2), 'stone', ST2, .01)
for x in (-.95, 0, .95): m.b2((x - .035, .3, -.38), (x + .035, 3.17, -.29), 'metal', DK, 0)
m.b2((.55, .26, .55), (1.75, .62, .95), 'stone', ST2, .03); leafy(m, .5, 1.8, .6, .84, 3)
m = new('f_arch')  # C: arches with bronze frames
w2, sp, R0 = 1.42, 1.72, 1.42; arc = [(w2 * np.cos(t), sp + R0 * .86 * np.sin(t)) for t in np.linspace(np.pi, 0, 7 if LO else 15)]
m.extrude(([(-2, 0), (-w2, 0)] + arc + [(w2, 0), (2, 0), (2, 3.4), (-2, 3.4)])[::-1], .56, 'stone', ST, (0, 0, -.12), b=.025); m.b2((-2, -.09, -.2), (2, .10, .26), 'stone', ST, .03); m.b2((-w2, 0, -.4), (w2, .32, -.08), 'stone', ST2, .02)
m.win((0, 1.62, -.34), 2.9, 3., (1, 1)); m.tube([(x, y, -.26) for x, y in [(-w2 + .04, .3)] + [(p[0] * .97, p[1] - .03) for p in arc] + [(w2 - .04, .3)]], .045, 5, 'metal', BR)
for x in (-.48, .48): m.b2((x - .03, .3, -.31), (x + .03, 2.86, -.22), 'metal', BR, 0)
m.b2((-w2, 1.70, -.31), (w2, 1.77, -.22), 'metal', BR, 0); m.b2((-w2, 1.02, .02), (w2, 1.07, .07), 'metal', BR, 0)
for x in np.arange(-1.3, 1.31, .2 if not LO else .52): m.b2((x - .012, .1, .03), (x + .012, 1.03, .055), 'metal', BR, 0)
m.b2((-.16, 2.86, .1), (.16, 3.3, .24), 'stone', ST, .02)
m = new('f_glass')  # D: curtain wall with sun blades
m.win((0, 1.7, -.03), 4, 3.4); m.b2((-2, 0, -.05), (2, .3, .05), 'metal', '#cfd2cf', .01); m.b2((-2, .98, -.05), (2, 1.03, .03), 'metal', DK, 0)
for x in (-2, -.667, .667): m.b2((x - .04, 0, -.05), (x + .04, 3.4, .09), 'metal', DK if x > -2 else '#cfd2cf', 0)
for y in (2.5, 2.8, 3.1): m.box((0, y, .34), (3.92, .035, .3), 'wood', '#e8c89c', .01, (.35, 0, 0))
for x in (-1.9, 1.9): m.b2((x - .02, 2.35, .02), (x + .02, 3.25, .44), 'metal', DK, 0)
# ---- torn open, fire behind
for k in range(3):
    m = new(f'f_torn{k}'); n = 9; e = lambda a, b: [(x, -r(a, b)) for x in np.linspace(-2, 2, n)]
    m.extrude([(-2, 4.2)] + [(x, -z) for x, z in zip(np.linspace(-2, 2, n), [r(-1.4, .15) for _ in range(n)])] + [(2, 4.2)], .30, 'concrete', '#d8d2c8', (0, .15, 0), (-HP, 0, 0)); rebar(m, (0, .15, -.2), (0, -.25, 1.), 6)
    m.win((0, 1.85, -3.3), 4, 3.1, (1, 1), fire=1); m.b2((-2.1, 0, -3.3), (-1.92, 3.4, -.4 - k * .3), 'concrete', '#b8b2a8', .02); m.b2((1.92, 0, -3.3), (2.1, 3.4, -.9 + k * .25), 'concrete', '#b8b2a8', .02)
    m.box((r(-1, 1), 2.5, -.7), (r(1.2, 2.2), .10, 1.5), 'concrete', '#c8c2b8', .01, (r(.5, .9), r(-.3, .3), r(-.3, .3))); m.box((r(-1, 1), .5, -1.2), (1.3, .5, .7), 'char', '#ffffff', .02, (r(-.3, .3), r(-1, 1), r(-.2, .3)))
    for i in range(3): m.box((r(-1.7, 1.7), .4, r(-1.6, -.2)), (r(.3, .9), r(.15, .5), r(.3, .8)), 'concrete', '#c8c2b8', .02, (r(-.5, .5), r(0, 3), r(-.5, .5)))
    for i in range(3 if not LO else 1): x = r(-1.8, 1.8); m.tube([(x, 3.35, r(-1, -.2)), (x + r(-.1, .1), 2.6, -.1), (x + r(-.2, .2), r(1.4, 2.2), .05)], .012, 4, 'rubber')
    m.box((-1.7 + k * 1.5, 1.4, -.22), (.5, 2.7, .08), 'stone', ST, .01, (r(-.1, .2), r(-.4, .4), r(-.12, .12)))
# ---- roof edges
m = new('p_stone'); m.b2((-2, 0, -.5), (2, .62, .1), 'stone', ST, .04); m.b2((-2, .5, -.6), (2, .66, .3), 'stone', ST, .03)
m = new('p_green'); m.b2((-2, 0, -.8), (2, .55, .06), 'stone', ST, .05); leafy(m, -2, 2, .52, -.2, 4, True, 1.5); m.b2((-2, 1.3, -.7), (2, 1.36, -.64), 'metal', BR, 0)
m = new('p_torn')
for i in range(6): x = -1.7 + i * .68; h = r(.1, 1.5); m.box((x, h / 2, -.3 - r(0, .5)), (.7, h, .3), 'concrete' if i % 2 else 'stone', '#d0cac0', .03, (r(-.15, .15), 0, r(-.12, .12)))
rebar(m, (-.8, .7, -.3), (0, 1.1, .2), 4); rebar(m, (1.0, .6, -.3), (.2, 1.2, .1), 4)
# ---- ground floor, flush with the wall where a player can touch it
def shop(n, glass=True, awn=None, sign=True):
    m = new(n); m.b2((-2.3, 0, -.32), (-1.7, 4.5, 0), 'stone', ST, .025); m.b2((-2.34, 0, -.3), (-1.66, .32, .03), 'stone', ST2, .015); m.b2((-1.7, 0, -.3), (1.7, .44, -.03), 'stone', ST2, .02)
    if glass:
        m.win((0, 2.02, -.10), 3.4, 3.16); m.b2((-1.7, .42, -.14), (1.7, .50, -.02), 'metal', BR, .01)
        for x in (-1.67, -.57, .57, 1.67): m.b2((x - .035, .46, -.14), (x + .035, 3.6, -.03), 'metal', BR, 0)
        m.b2((-1.7, 2.9, -.14), (1.7, 2.96, -.04), 'metal', BR, 0)
    m.b2((-1.7, 3.58, -.3), (1.7, 4.42, -.02), 'metal', DK, .02); m.b2((-2, 4.4, -.4), (2, 4.66, .16), 'stone', ST, .03); m.b2((-2, 4.62, -.4), (2, 5., .34), 'stone', ST, .05); m.b2((-1.7, 3.52, -.05), (1.7, 3.6, .12), 'metal', BR, .01)
    if awn:
        N = 4 if LO else 10; pr = [(0.02 + 1.35 * t, 3.55 - .62 * t - .10 * np.sin(np.pi * t)) for t in np.linspace(0, 1, 5)]
        for i in range(8):
            x0 = -1.72 + i * .43; V = [(x, y, z) for z, y in pr for x in (x0, x0 + .43)]; V += [(x0, pr[-1][1] - .2, pr[-1][0] + .01), (x0 + .43, pr[-1][1] - .2, pr[-1][0] + .01)]; F = [[2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1] for j in range(5)]; m.add(V, F, 'fabric', awn if i % 2 else '#f0ead8'); m.add(V, [f[::-1] for f in F], 'fabric', '#8a8478')
        for x in (-1.7, 1.7): m.cyl((x, 2.95, .02), (x, pr[-1][1], pr[-1][0]), .016, 5, 'metal', DK)
    return m
shop('g_shop'); shop('g_awnR', awn='#8c3a30'); shop('g_awnG', awn='#3f6656')
m = shop('g_door', glass=False); m.parts['stone'] = m.parts['stone']
m.win((0, 3.12, -.12), 3.4, .9, (1, .28), uv0=(0, .7)); m.b2((-1.7, 2.62, -.2), (1.7, 2.74, -.02), 'metal', BR, .01)
for s in (-1, 1): m.win((s * .5, 1.36, -.12), .96, 2.5, (.3, .8), broken=.6); m.b2((s * .98 - .05, 0, -.18), (s * .98 + .05, 2.64, -.03), 'metal', BR, .01); m.cyl((s * .1, .8, -.02), (s * .1, 1.6, -.02), .018, 6, 'chrome'); m.b2((s * 1.35 - .33, .44, -.3), (s * 1.35 + .33, 2.64, -.05), 'wood', '#e8c89c', .01); m.b2((min(s * .02, s * .98), 0, -.16), (max(s * .02, s * .98), .14, -.05), 'metal', BR, 0)
m.b2((-1.7, 0, -.3), (1.7, .03, -.0), 'metal', GR, 0); m.sw((0, 3.50, .06), (2.2, .03, .05), 'warm')
m = shop('g_shut', glass=False)
for i in range(16 if not LO else 5): h = 3.1 / (16 if not LO else 5); m.box((0, .47 + h * (i + .5), -.09), (3.4, h * .96, .07), 'metal', '#a9aeac', .02)
m.quad((-.9, 1.9, -.045), .72, 1.0, 'decal', 'post_robot'); m.quad((.75, 1.8, -.045), .72, 1.0, 'decal', 'post_hill')
# real window displays, 1.1 m deep
def display(n, back):
    m = shop(n, glass=False); m.b2((-1.7, .40, -1.2), (1.7, .46, -.04), 'wood', '#e8c89c', .01); m.b2((-1.7, .4, -1.3), (1.7, 3.6, -1.2), 'paint', back, 0); m.b2((-1.74, .4, -1.3), (-1.68, 3.6, -.05), 'paint', '#e8e2d6', 0); m.b2((1.68, .4, -1.3), (1.74, 3.6, -.05), 'paint', '#e8e2d6', 0); m.b2((-1.7, 3.5, -1.3), (1.7, 3.58, -.05), 'paint', '#e8e2d6', 0); m.sw((0, 3.47, -.5), (2.8, .03, .06), 'warm')
    for x in (-1.67, 0, 1.67): m.b2((x - .035, .46, -.12), (x + .035, 3.6, -.03), 'metal', BR, 0)
    m.pane((-.83, 2.02, -.06), 1.62, 3.1, broken=.72); m.pane((.83, 2.02, -.06), 1.62, 3.1, broken=.35); return m
m = display('g_bday', '#6f97a0')  # a birthday that was going to be today
for y, R in ((.62, .42), (.86, .31), (1.07, .2)): m.lathe([(R, y - .1), (R + .015, y - .08), (R + .01, y + .08), (R - .02, y + .11), (0.001, y + .115)], 24, 'paint', '#f6e3da' if R != .31 else '#e7a9ae', (-.35, 0, -.55), capb=False)
m.lathe([(.5, .46), (.5, .50), (.06, .52)], 20, 'chrome', at=(-.35, 0, -.55))
for i in range(6): t = i * 1.05; m.cyl((-.35 + .13 * np.cos(t), 1.17, -.55 + .13 * np.sin(t)), (-.35 + .13 * np.cos(t), 1.31, -.55 + .13 * np.sin(t)), .012, 5, 'paint', '#e9c257'); m.sw((-.35 + .13 * np.cos(t), 1.33, -.55 + .13 * np.sin(t)), (.018, .035, .018), 'warm')
for x, z, s, c, rb in [(.75, -.55, .5, '#d9a441', '#f0e8dc'), (1.15, -.9, .62, '#54767c', '#e7a9ae'), (.6, -.95, .34, '#b5483c', '#e9c257'), (.86, -.5, .28, '#efe6d6', '#b5483c')]: y = .46 if s != .28 else .96; m.box((x, y + s / 2, z), (s, s, s), 'paint', c, .012, (0, r(-.4, .4), 0)); m.box((x, y + s / 2, z), (s * .16, s + .01, s + .01), 'fabric', rb, 0, (0, 0, 0)); m.box((x, y + s + .03, z), (.16, .06, .05), 'fabric', rb, .02, (0, .6, 0))
for i, (x, y, z, c) in enumerate([(-1.3, 2.5, -.8, '#b5483c'), (-1.0, 2.85, -.6, '#e9c257'), (-1.42, 2.95, -.5, '#e7a9ae'), (1.25, 2.7, -.8, '#54767c'), (.95, 3.0, -.7, '#efe6d6')]):
    pr = [(.17 * np.sin(np.pi * t) ** .8 * (1 - .18 * (1 - t)) + .001, -.21 + .42 * t) for t in np.linspace(.02, 1, 5 if LO else 10)]; m.lathe(pr, 14, 'paint', c, (x, y, z), capb=False, capt=False); m.tube([(x, y - .21, z), (x + .04, y - .9, z), (x * .8, .5, z)], .004, 3, 'fabric', '#f0ead8', caps=False)
for i in range(9): x = -1.5 + i * .375; y = 3.2 - .28 * np.sin(np.pi * (i + .5) / 9); m.add([(x - .12, y, -.25), (x + .12, y, -.25), (x, y - .24, -.25)], [[0, 2, 1], [0, 1, 2]], 'fabric', ['#b5483c', '#e9c257', '#54767c', '#e7a9ae'][i % 4])
m = display('g_flor', '#dfe6da')  # flower shop
for i in range(9 if not LO else 5): x = -1.4 + i * (.35 if not LO else .7); z = -.45 - .45 * (i % 2); y = .46 + .35 * (i % 2); m.b2((x - .16, .46, z - .16), (x + .16, y, z + .16), 'wood', '#d8b080', .01) if i % 2 else 0; m.lathe([(.1, y), (.145, y + .3), (.13, y + .3)], 12, 'metal', '#c8d0cc', (x, 0, z)); [m.card((x, y + .16, z), .55, .62, 'flowers' if i % 3 else 'shrub', q, .12) for q in (0, 1.6)]
for x in (-1.2, -.3, .7, 1.3): m.quad((x, 3.05, -.9), .8, .9, 'leaf', 'trail', ao=.7)
# end piece: a full-height corner pier per building edge
m = new('c_ground'); m.b2((-.35, 0, -.5), (.35, 5., .0), 'stone', ST, .04); m.b2((-.4, 4.62, -.5), (.4, 5., .36), 'stone', ST, .04)
m = new('c_upper'); m.b2((-.35, 0, -.5), (.35, 3.4, .30), 'stone', ST, .05); m.b2((-.36, 3.34, -.5), (.36, 3.42, .33), 'stone', ST2, .01)
# ---- fittings, desktop only: facades.js hangs them on the piers. wall on z 0
if not LO:
    m = new('x_ac'); m.b2((-.42, 0, .10), (.42, .62, .44), 'paint', '#cfd0ca', .025); m.lathe([(.235, 0), (.25, .012), (.25, .03), (.225, .03)], 28, 'rubber', '#777777', (-.10, .31, .436), (HP, 0, 0), capb=False, capt=False); m.lathe([(.001, .004), (.225, .004)], 24, 'rubber', '#333333', (-.10, .31, .437), (HP, 0, 0), capb=False, capt=False)
    for i in range(7): m.lathe([(.03 + i * .031, .018), (.034 + i * .031, .024), (.038 + i * .031, .018)], 24, 'metal', '#9a9d9a', (-.10, .31, .436), (HP, 0, 0), capb=False, capt=False)
    m.cyl((-.10, .31, .44), (-.10, .31, .47), .035, 10, 'metal', '#9a9d9a'); [m.b2((.20, .1 + i * .06, .437), (.38, .125 + i * .06, .448), 'rubber', '#555555', 0) for i in range(8)]
    for x in (-.32, .32): m.strut((x, -.03, 0), (x, -.03, .46), .035, .035, 'metal', GR); m.strut((x, -.36, .01), (x, -.04, .40), .03, .03, 'metal', GR); m.b2((x - .03, -.42, 0), (x + .03, .02, .012), 'metal', GR, 0)
    m.tube([(.43, .42, .30), (.52, .42, .26), (.55, .30, .06), (.55, -.5, .03), (.52, -1.1, .02)], .022, 6, 'rubber', '#c8c4b8'); m.tube([(.43, .30, .28), (.49, .28, .22), (.50, .1, .05), (.50, -.6, .03)], .012, 5, 'rubber', '#777777')
    m = new('x_pipe'); m.cyl((0, 0, .10), (0, 3.4, .10), .055, 12, 'metal', '#59605c', capb=False, capt=False)
    for y in (.35, 2.05): m.lathe([(.056, y - .05), (.066, y - .045), (.066, y + .045), (.056, y + .05)], 12, 'metal', '#59605c', (0, 0, .10), capb=False, capt=False); m.b2((-.10, y - .02, 0), (.10, y + .02, .05), 'metal', '#59605c', .004)
    m = new('x_hop'); m.lathe([(.055, 0), (.06, .06), (.15, .20), (.15, .36), (.135, .36)], 4, 'metal', '#59605c', (0, 0, .14), (0, np.pi / 4, 0), ang=20)
    m = new('x_vent'); m.b2((-.26, -.2, 0), (.26, .2, .035), 'metal', '#8b8e88', .006); [m.box((0, -.15 + i * .06, .04), (.46, .035, .012), 'metal', '#8b8e88', 0, (.6, 0, 0)) for i in range(6)]
    m = new('x_lamp'); m.b2((-.07, -.16, 0), (.07, .16, .03), 'metal', DK, .01); m.tube([(0, .02, .02), (0, .10, .16), (0, .06, .26)], .016, 7, 'metal', DK); m.lathe([(.02, .06), (.13, .0), (.135, -.02), (.12, -.02)], 20, 'metal', DK, (0, 0, .26), capb=False); m.sw((0, -.03, .26), (.10, .05, .10), 'warm', b=.02)
    m = new('x_box'); m.b2((-.20, -.30, 0), (.20, .30, .17), 'paint', '#9ba09a', .015); m.b2((-.17, -.27, .17), (.17, .27, .176), 'paint', '#8d938d', .004); m.cyl((.12, 0, .17), (.12, 0, .19), .018, 8, 'chrome'); [m.tube([(x, .30, .08), (x, .75, .06), (x * 1.4, 1.35, .03)], .014, 6, 'rubber', '#888888') for x in (-.10, 0, .10)]
if __name__ == '__main__':
    for m in L: m.bake(28, 1.4, None)
    write_glb(f'{MODELS}/city_facade.glb.bin', L)
