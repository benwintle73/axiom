"""Chapter 11, everything that is not a voice or a tune. Warm rain, and a city that is switched on. Two rules: nothing here is ever late, and what hums can stop.
lane     wet wood and tin, two meters apart
paper    a small room of straw and paper: hardly any room at all
under    concrete, seven meters down, and a hundred and forty rods
street   shop fronts both sides, a hard slap across fourteen meters
car      the inside of a train that is not going anywhere
deck     a bridge: iron below, a river below that, no walls
square   wet stone between towers
mast     no room. Only what is bolted to what you are holding"""
from winter10 import *
R11 = {}; C11DIR = V1.VDIR + '/c11'
def room11(kind, seed=0):
    if (kind, seed) in R11: return R11[kind, seed]
    o = []
    for c in range(2):
        r = rng('tokyo-ir', kind, seed, c); j = lambda a: a * r.uniform(.92, 1.08)
        if kind == 'lane': y = .16 * diffuse(.8, (.5, .5, .46, .4, .3, .2, .1), r, .006) + taps(.8, [(j(.007), .5, 5200), (j(.014), .42, 4300), (j(.027), .28, 3300), (j(.049), .14, 2300)], r)
        if kind == 'paper': y = .16 * diffuse(.4, (.32, .28, .22, .18, .13, .09, .05), r, .004) + taps(.4, [(j(.006), .4, 4200), (j(.013), .26, 3200)], r)
        if kind == 'under': y = .55 * diffuse(2.1, (1.6, 1.7, 1.7, 1.5, 1.2, .8, .4), r, .010) + taps(2.1, [(j(.010), .5, 7000), (j(.024), .44, 6000), (j(.041), .32, 4800), (j(.085), .2, 3400)], r)
        if kind == 'street': y = .14 * diffuse(1.9, (1.5, 1.4, 1.2, 1., .7, .4, .2), r, .03) + taps(1.9, [(j(.042), .42, 5200), (j(.081), .30, 4200), (j(.124), .2, 3300), (j(.21), .10, 2300)], r)
        if kind == 'car': y = .30 * diffuse(.7, (.42, .5, .52, .46, .36, .24, .12), r, .005) + taps(.7, [(j(.008), .5, 6200), (j(.017), .4, 5200), (j(.07), .22, 3200)], r) + modal(N(.7), [96, 171, 263], [.12, .09, .06], [.06, .05, .035], r)
        if kind == 'deck': y = .04 * diffuse(1.6, (1.3, 1.2, .9, .7, .45, .25, .12), r, .09) + taps(1.6, [(j(.012), .22, 2600), (j(.31), .10, 1500), (j(.43), .06, 1100)], r) + modal(N(1.6), [62, 118, 203, 331], [.4, .3, .22, .14], [.0010, .0009, .0007, .0005], r)
        if kind == 'square': y = .16 * diffuse(2.8, (2.4, 2.2, 1.9, 1.6, 1.1, .6, .3), r, .06) + taps(2.8, [(j(.095), .36, 4400), (j(.18), .26, 3500), (j(.29), .18, 2700), (j(.46), .10, 1900)], r)
        if kind == 'mast': y = .02 * diffuse(1.2, (.9, .8, .6, .4, .25, .14, .07), r, .1) + modal(N(1.2), [83, 147, 221, 389, 612], [.5, .42, .3, .2, .12], [.0022, .002, .0015, .0012, .001], r) + taps(1.2, [(j(.006), .2, 3200)], r)
        o.append(finish(hp(y, 45), .12))
    y = np.stack(o, 1); R11[kind, seed] = y / np.sqrt((y ** 2).sum(0).mean()); return R11[kind, seed]
def fin11(x, g=.08, kind='lane', pk=.92, fade=.05, drive=1.08): w = conv(x, room11(kind))[:len(x)]; return finish(norm(clip(norm(x + (w.mean(1) if x.ndim == 1 else w) * g, drive))), fade) * pk
def raw11(k, tail=.05): x = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f'{C11DIR}/{k}.flac', '-af', 'aresample=48000:filter_size=64', '-ac', '1', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).astype(float); return pad(x, len(x) + N(tail))
# ================================================================ rain. What it falls on is the whole sound of it
def drop(kind, r):
    """one drop, landing"""
    if kind == 'tile': n = N(.05); return bp(noise(n, r), 1500, 6500, 1) * env(n, .0003, .0028) * 1.4 + body(n, r, r.uniform(380, 620), .006) * .5
    if kind == 'tin': n = N(.22); f = r.uniform(700, 1500); return modal(n, [f, f * 1.51, f * 2.27, f * 3.4, f * 4.9], [.0022, .002, .0015, .0012, .001], [1, .8, .6, .5, .3], r) * .8 + hp(noise(n, r), 2500) * env(n, .0002, .002)
    if kind == 'cloth': n = N(.09); f = r.uniform(170, 330); return body(n, r, f, .012) * 1.1 + bp(noise(n, r), 900, 3800, 1) * env(n, .0004, .005) * .7
    if kind == 'pool': n = N(.08); f = r.uniform(900, 2600); t = T(n); return np.sin(2 * np.pi * np.cumsum(f * (1 + 9 * t)) / SR) * env(n, .001, .009, .004) + bp(noise(n, r), 1800, 7500, 1) * env(n, .0003, .002) * .5
    if kind == 'leaf': n = N(.07); return bp(noise(n, r), 700, 4200, 1) * env(n, .001, .006)
    if kind == 'glass': n = N(.09); f = r.uniform(1900, 3600); return modal(n, [f, f * 1.7, f * 2.9], [.012, .009, .006], [1, .6, .4], r) * .6 + bp(noise(n, r), 2000, 9000, 1) * env(n, .0002, .002)
    if kind == 'iron': n = N(.3); f = r.uniform(240, 520); return modal(n, [f, f * 1.63, f * 2.7, f * 4.4], [.09, .06, .04, .02], [1, .7, .5, .3], r) * .7 + bp(noise(n, r), 1200, 6000, 1) * env(n, .0003, .003)
    n = N(.06); return bp(noise(n, r), 1100, 7000, 1) * env(n, .0003, .003) + body(n, r, 260, .005) * .3      # stone
def fall11(n, r, kind, rate, g=1., big=.9, k=7, wide_=1.):
    """a surface being rained on: rate drops a second, a few of them near"""
    o = np.zeros((n, 2)); m = max(2, int(rate * n / SR / k))
    for _ in range(k):
        i = r.integers(0, n, m); a = r.lognormal(0, big, m) * .25; p = (r.uniform(-1, 1, m) * wide_ + 1) * np.pi / 4; q = np.zeros((n, 2)); np.add.at(q[:, 0], i, a * np.cos(p)); np.add.at(q[:, 1], i, a * np.sin(p)); o += cconv(q, st(drop(kind, r)))
    return o * g
def hiss11(n, r, lo=900, hi=7000, g=1., cyc=(1, 2, 3, 5)): return wide(n, r, cbp(lo, hi, 1)) * clfo(n, cyc, r, .75, 1)[:, None] * g      # all the drops that are too far away to be drops
def runoff(n, r, lo=260, hi=2600, g=1.):
    """a gutter that has more than it can carry"""
    m = clfo(n, range(7, 60, 5), r, .35, 1)[:, None]; return (cfilt(st(noise(n, r)), cbp(lo, hi, 1)) * m * .35 + fall11(n, r, 'pool', 46, 1.2, .7, 9, .3)) * g
def bed_(o):
    """rain has peaks that a loop cannot afford: round them"""
    q = np.percentile(np.abs(o), 99.3); return norm(np.tanh(o / q * .5), .8)
def low11(n, r, hi=140, g=1.): return wide(n, r, cbp(32, hi, 1)) * clfo(n, (1, 2, 3), r, .6, 1)[:, None] * g
def b_sack11():
    """20 s: rain, heard through a wet sack, by somebody inside it"""
    n = N(20); r = rng('b sack11'); o = cfilt(fall11(n, r, 'cloth', 150, 1.6, .8) + hiss11(n, r, 500, 3000, .3), cbp(60, 900, 1)) + fall11(n, r, 'cloth', 14, .9, .5, 7, .7) * .5; w = np.zeros((n, 2))
    for k in range(9): cadd(w, pan(cloth(N(1.), r, 0, .7, .8), r.uniform(-.7, .7)), r.integers(n), .10)
    return bed_(o + w + low11(n, r, 110, .3))
def b_lane11():
    """24 s: tile above, tin to the left, a gutter, and it is not cold"""
    n = N(24); r = rng('b lane11'); o = hiss11(n, r, 1200, 7500, .34) + fall11(n, r, 'tile', 420, .8) + fall11(n, r, 'stone', 260, .6) + fall11(n, r, 'tin', 26, .34, .8) + fall11(n, r, 'pool', 60, .5) + fall11(n, r, 'leaf', 60, .5); q = runoff(n, r, g=.34); o += np.stack([q[:, 0] * 1.3, q[:, 1] * .5], 1)
    return bed_(o + cconv(o, room11('lane')) * .25 + low11(n, r, 150, .22))
def b_house11():
    """23 s: the same rain, on the other side of paper. A garden the size of a door"""
    n = N(23); r = rng('b house11'); o = cfilt(hiss11(n, r, 500, 5000, .5) + fall11(n, r, 'tile', 260, .8) + fall11(n, r, 'leaf', 120, .8), cbp(120, 1700, 1)); w = fall11(n, r, 'pool', 1.1, .9, .3, 3, .3)
    for k in range(4): cadd(w, pan(creak(k % 3, 160, 420, 1.2), r.uniform(-.9, .9)), N(2.7 + 5.6 * k), .035)
    return bed_(o + cfilt(w, cbp(200, 4200, 1)) * .5 + cconv(w, room11('paper')) * .3 + low11(n, r, 120, .16))
def b_under11():
    """24 s: seven meters down. Water that found a way in, and a transformer"""
    n = N(24); r = rng('b under11'); w = fall11(n, r, 'pool', 1.4, 1., .4, 4, .8) + fall11(n, r, 'iron', .5, .5, .4, 2, .8); h = st(sum(a * np.sin(2 * np.pi * 50 * k * T(n) + k) for k, a in ((1, .6), (2, 1.), (4, .35), (6, .2), (8, .1))))
    return bed_(w * .5 + cconv(w, room11('under')) * .9 + h * .05 + wide(n, r, cbp(50, 260, 1)) * .5 + cfilt(hiss11(n, r, 300, 2000, .3), cbp(100, 700, 1)) * .4)
def b_street11():
    """25 s: a wide street with a great many shutters"""
    n = N(25); r = rng('b street11'); o = hiss11(n, r, 900, 8000, .6) + fall11(n, r, 'stone', 700, .7) + fall11(n, r, 'tin', 70, .34, .8) + fall11(n, r, 'glass', 40, .3) + fall11(n, r, 'pool', 120, .5) + fall11(n, r, 'cloth', 40, .5)
    return bed_(o + cconv(o, room11('street')) * .4 + runoff(n, r, 200, 1800, .3) + low11(n, r, 160, .3))
def b_dark11():
    """26 s: the same street, and nothing else. You had not known that there were so many kinds of rain"""
    n = N(26); r = rng('b dark11'); o = hiss11(n, r, 1000, 6000, .24) + fall11(n, r, 'stone', 230, .6, 1.1) + fall11(n, r, 'tin', 24, .5, 1.) + fall11(n, r, 'pool', 60, .8, 1.) + fall11(n, r, 'cloth', 10, .7) + fall11(n, r, 'iron', 5, .4) + fall11(n, r, 'leaf', 40, .5); q = runoff(n, r, g=.3); return bed_(o + np.stack([q[:, 0] * .5, q[:, 1] * 1.4], 1) + cconv(o, room11('street')) * .4)
def b_bridge11():
    """25 s: rain on iron, wind on the side of it, a river with rain falling in it a long way down"""
    n = N(25); r = rng('b bridge11'); g = clfo(n, (1, 2, 3, 5, 7), r, .3, 1)[:, None]; o = hiss11(n, r, 1000, 8000, .5) * (.5 + .7 * g) + fall11(n, r, 'iron', 90, .5, .9) + fall11(n, r, 'stone', 240, .4) + wide(n, r, cbp(60, 420, 1)) * g ** 2 * .8 + howl(n, r, ((196, -.6), (262, .5)), (1, 2, 3, 5), 8, .04); return bed_(o + cconv(o, room11('deck')) * .5 + cfilt(hiss11(n, r, 200, 1400, .5), cbp(120, 900, 1)) + low11(n, r, 120, .4))
def b_car11():
    """22 s: the same weather with the doors shut"""
    n = N(22); r = rng('b car11'); g = clfo(n, (1, 2, 3, 5), r, .4, 1)[:, None]; o = cfilt(fall11(n, r, 'tin', 320, .8) + hiss11(n, r, 500, 4000, .5) * g, cbp(90, 1500, 1)) + fall11(n, r, 'glass', 36, .3); w = np.zeros((n, 2)); [cadd(w, pan(groan3(k % 3), r.uniform(-.8, .8)), r.integers(n), .05) for k in range(4)]; return bed_(o + w + cconv(o + w, room11('car')) * .4 + low11(n, r, 110, .4) * g)
def b_square11():
    """25 s: wet stone, a great deal of air, something very tall in the wind"""
    n = N(25); r = rng('b square11'); g = clfo(n, (1, 2, 3, 5), r, .4, 1)[:, None]; o = hiss11(n, r, 800, 6500, .5) * (.6 + .5 * g) + fall11(n, r, 'stone', 520, .55) + fall11(n, r, 'pool', 90, .5) + fall11(n, r, 'glass', 14, .3); return bed_(o + cconv(o, room11('square')) * .45 + howl(n, r, ((98, -.2), (147, .3), (233, .5)), (1, 2, 3), 9, .05) + low11(n, r, 130, .4) * g)
def b_mast11():
    """27 s: a hundred and twenty meters up. The rain arrives sideways"""
    n = N(27); r = rng('b mast11'); g = clfo(n, (1, 2, 3, 5, 8, 11), r, .15, 1)[:, None]; o = wide(n, r, cbp(70, 520, 1)) * g ** 1.5 * 1.3 + wide(n, r, cbp(420, 2600, 1)) * g ** 3 * .5 + howl(n, r, ((131, -.5), (185, .3), (262, -.2), (392, .7)), (1, 2, 3, 5, 8), 7, .13) + fall11(n, r, 'iron', 34, .4, 1.) * (.4 + g) + hiss11(n, r, 1500, 9000, .3) * g ** 2; w = np.zeros((n, 2))
    for k in range(6): cadd(w, pan(lp(groan6(N(3.), r, r.uniform(44, 70), r.uniform(50, 90), .1, 2.4, 1., .04), 900, 1), r.uniform(-.7, .7)), r.integers(n), .10)
    return bed_(o + w + cconv(w, room11('mast')) * .4 + low11(n, r, 90, .5) * g)
def b_last11():
    """28 s: nearly no rain, on a great many roofs, from above. No hum anywhere under it"""
    n = N(28); r = rng('b last11'); g = clfo(n, (1, 2, 3), r, .5, 1)[:, None]; return bed_(hiss11(n, r, 500, 3600, .5) * g + wide(n, r, cbp(80, 300, 1)) * g * .4 + fall11(n, r, 'iron', 2.4, .5, .5, 3) + fall11(n, r, 'pool', 1.2, .35, .4, 2))
def b_road11():
    """26 s: clean low sun, wet grass, larks a long way up, no rain at all"""
    n = N(26); r = rng('b road11'); g = clfo(n, (1, 2, 3, 5), r, .4, 1)[:, None]; w = np.zeros((n, 2))
    for k in range(5): cadd(w, pan(lp(lark11(k), 5200, 1), r.uniform(-1, 1)), N(1. + 5 * k + r.uniform(0, 2)), .05)
    return bed_(wide(n, r, cbp(300, 3200, 1)) * g ** 2 * .3 + wide(n, r, cbp(70, 260, 1)) * g * .4 + fall11(n, r, 'leaf', 6, .5, .5, 3) + w)
def b_dawn11():
    """24 s: gray light. It has nearly stopped. Something with wings has an opinion"""
    n = N(24); r = rng('b dawn11'); g = clfo(n, (1, 2, 3), r, .5, 1)[:, None]; w = np.zeros((n, 2)); [cadd(w, pan(lp(crow11(k), 1500, 1), r.uniform(-1, 1)), N(3. + 7 * k), .07) for k in range(3)]; return bed_(hiss11(n, r, 500, 3000, .26) * g + wide(n, r, cbp(70, 360, 1)) * g * .7 + fall11(n, r, 'iron', 1.6, .5, .5, 3) + w)
def lark11(i=0):
    """a lark: it never repeats itself and never stops for breath"""
    r = rng('lark11', i); n = N(3.6); t = T(n); y = np.zeros(n); a = .05
    while a < 3.: d = r.uniform(.03, .10); f = r.uniform(2900, 5600); m = (t > a) & (t < a + d); u = np.clip((t - a) / d, 0, 1); y += np.sin(2 * np.pi * np.cumsum(f * (1 + r.uniform(-.25, .25) * u + .05 * np.sin(2 * np.pi * r.uniform(28, 60) * t))) / SR) * np.sin(np.pi * u) ** .7 * m * r.uniform(.4, 1); a += d + r.uniform(.004, .05)
    return finish(norm(y * np.clip(t / .5, 0, 1) * np.clip((3.3 - t) / .4, 0, 1)), .05) * .9
def crow11(i=0): r = rng('crow11', i); n = N(2.); t = T(n); y = np.zeros(n); [y.__iadd__(peak(sat(saw_(n, 420 * (1 - .16 * np.clip((t - a) / .3, 0, 1)), r) + noise(n, r) * 1.2, 2.), 1250, 7, 1.4) * np.clip((t - a) / .03, 0, 1) * np.clip((a + .32 - t) / .1, 0, 1)) for a in (.02, .62, 1.18)[:2 + i % 2]]; return fin11(bp(y, 500, 4200, 1), .3, 'square', fade=.2)
def saw_(n, f, r): p = np.cumsum(np.broadcast_to(f, n)) / SR + r.uniform(); return 2 * (p % 1) - 1
# ================================================================ what is switched on (loops, mono)
def hum_(n, base, parts, r, wob=.004): return sum(a * np.sin(2 * np.pi * np.round(base * k * n / SR) / (n / SR) * T(n) + r.uniform(0, 6)) for k, a in parts)
def hum11():
    """12 s: a lit city that nobody is using. Fifty in a second"""
    n = N(12); r = rng('hum11'); e = clfo(n, (1, 2, 3), r, .8, 1); y = hum_(n, 50, ((1, .9), (2, 1.), (3, .22), (4, .5), (6, .28), (8, .16), (12, .09), (14, .05), (18, .035)), r) * e; return norm(y + cfilt(st(noise(n, r)), cbp(90, 700, 1))[:, 0] * .10 + cfilt(st(hum_(n, 50, ((40, .1), (46, .1), (62, .08), (70, .05)), r) * clfo(n, (3, 7, 11), r, .1, 1)), cbp(1500, 5000, 1))[:, 0] * .5, .8)
def neon11(): n = N(8); r = rng('neon11'); b = clfo(n, range(20, 90, 9), r, .3, 1); y = hum_(n, 100, ((1, .5), (2, .7), (3, .6), (5, .5), (7, .4), (9, .3), (13, .2), (17, .12), (23, .08)), r) * b; return norm(bp_(y, 180, 5200) + bp_(noise(n, r) * b ** 3, 2500, 8000) * .3, .8)
def bp_(y, lo, hi): return cfilt(st(y), cbp(lo, hi, 1))[:, 0]
def shop11(): n = N(10); r = rng('shop11'); return norm(hum_(n, 50, ((1, .5), (2, .8), (4, .5), (5, .1), (6, .3), (10, .1)), r) + bp_(noise(n, r), 120, 900) * .8 + bp_(noise(n, r), 1200, 5000) * .10 + hum_(n, 118, ((1, .3), (2, .2)), r) * clfo(n, (2, 3), r, .5, 1), .8)      # nine doors of cold tea
def vend11(): n = N(9); r = rng('vend11'); return norm(hum_(n, 50, ((2, .8), (3, .1), (4, .5), (6, .3), (8, .15)), r) * clfo(n, (4, 5), r, .8, 1) + bp_(noise(n, r), 180, 800) * .4, .8)
def clock11():
    """6 s: a wall clock with something to say about each second"""
    n = N(6); r = rng('clock11'); y = np.zeros(n)
    for k in range(6): m = N(.6); q = clack(m, 1650 if k % 2 else 1420, r, .0, .008, 8) + body(m, r, 330, .012) * .6 + modal(m, [610, 1010], [.05, .03], [.35, .2], r); a = N(k * 1.); y[a:a + m] += pad(q, m)[:n - a]
    return norm(y, .8)
def cart11():
    """8 s: a small electric cart that waters a street it is raining on"""
    n = N(8); r = rng('cart11'); y = hum_(n, 84, ((1, .5), (2, .6), (3, .4), (5, .25), (8, .15)), r) * clfo(n, (8, 13), r, .8, 1) + bp_(noise(n, r), 900, 8000) * clfo(n, range(9, 40, 6), r, .6, 1) * .8; w = np.zeros(n); [w.__setitem__(slice(a, a + N(.1)), pad(clack(N(.1), 500, r, 0, .012, 7), N(.1)) * .3) for a in (np.arange(16) * N(.5) + N(.05))]; return norm(y + w, .8)
def bell11():
    """a crossing: two iron cups, one hammer, for as long as it takes. 8 strokes to 3.6 s"""
    n = N(3.6); r = rng('bell11'); y = np.zeros((n, 2))
    for k in range(8): f = 712 if k % 2 == 0 else 668; cadd(y, st(modal(N(1.6), np.array([1, 1.504, 2.01, 2.74, 3.9, 5.2]) * f, [.34, .26, .2, .12, .07, .04], [1, .55, .5, .35, .25, .15], r) + clack(N(1.6), 1900, r, 0, .006, 8) * .5), k * n // 8)
    return norm(bp_(y[:, 0], 420, 6500), .8)
def boiler11(): n = N(9); r = rng('boiler11'); g = clfo(n, range(5, 40, 5), r, .5, 1); return norm(bp_(noise(n, r), 45, 260) * g * 2.2 + bp_(noise(n, r), 300, 1600) * g * .35 + hum_(n, 50, ((2, .2), (4, .1)), r) + bp_(noise(n, r), 2500, 7000) * .06, .8)
def pachi11():
    """12 s: four hundred machines being generous. Steel balls, bells, and a march that no two of them agree about"""
    n = N(12); r = rng('pachi11'); o = fallmono(n, r, lambda: ball(r), 420) * .6; s = (72, 76, 79, 84, 83, 79, 76, 74, 77, 81, 84, 81, 79, 76, 74, 72)
    for v in range(11):
        k0 = (0, 5, 7, 12, -5, 2, 9, 4, -3, 10, 1)[v]; b = n // int(r.integers(60, 100)); m = n // b; g = r.uniform(.05, .13); w = np.zeros((n, 2)); ph = r.integers(16)
        for i in range(m): cadd(w, st(crush(np.sign(np.sin(2 * np.pi * HZ(s[(i + ph) % 16] + k0) * T(N(.11)))) * env(N(.11), .001, .05), 3, 5)), i * n // m)
        o += bp_(w[:, 0], 500, 5200) * g
    for _ in range(26): w = np.zeros((n, 2)); f = r.uniform(1400, 3200); [cadd(w, st(modal(N(.3), [f, f * 2.1], [.06, .03], [1, .4], r)), r.integers(n)) for _ in range(6)]; o += w[:, 0] * .05
    return norm(o + bp_(noise(n, r), 200, 3000) * .5 * clfo(n, (3, 5), r, .7, 1), .8)
def HZ(m): return 440 * 2 ** ((m - 69) / 12)
def ball(r): n = N(.05); f = r.uniform(3200, 6800); return modal(n, [f, f * 1.6], [.008, .005], [1, .5], r) + clack(n, 2400, r, 0, .003, 5) * .4
def fallmono(n, r, make, rate, k=9): o = np.zeros((n, 2)); m = int(rate * n / SR / k); return sum(cconv(np.stack([np.bincount(r.integers(0, n, m), r.lognormal(0, .7, m) * .3, n)] * 2, 1), st(make())) for _ in range(k))[:, 0]
def fish11(): n = N(8); r = rng('fish11'); return norm(hum_(n, 49, ((1, .5), (2, .9), (3, .5), (4, .4), (6, .3), (7, .15), (11, .1)), r) * clfo(n, (8, 9), r, .75, 1) + bp_(noise(n, r), 140, 1100) * .9 + fallmono(n, r, lambda: drop('pool', r), 40) * .5, .8)
def stars11(): n = N(10); r = rng('stars11'); y = hum_(n, 31, ((1, .4), (2, .7), (3, .6), (4, .3), (8, .2), (9, .15)), r) + hum_(n, 247, ((1, .12), (2, .06)), r) * clfo(n, (2, 3), r, .4, 1); w = np.zeros((n, 2)); [cadd(w, st(clack(N(.3), 420, r, 0, .02, 9)), k * n // 20, .5 if k % 4 else .9) for k in range(20)]; return norm(y + w[:, 0] * .7 + bp_(noise(n, r), 300, 1500) * .12, .8)
def wheels11():
    """7 s at the game's full speed: a train that nobody is driving, over the joints. The game slows it"""
    n = N(7); r = rng('wheels11'); y = bp_(noise(n, r), 50, 420) * clfo(n, range(6, 30, 4), r, .7, 1) * 1.6 + bp_(noise(n, r), 900, 4200) * .12; w = np.zeros((n, 2))
    for k in range(4): [cadd(w, st(body(N(.6), r, 74, .06) * 1.6 + clack(N(.6), 240, r, .001, .05, 13) * .8), k * n // 4 + N(a), g) for a, g in ((0, 1.), (.32, .9), (.92, .7), (1.22, .6))]
    return norm(y + w[:, 0] * .8 + hum_(n, 61, ((1, .2), (3, .1)), r), .8)
def weight11():
    """6 s: eleven tons of iron going down past you on a rope, and the drum it turns"""
    n = N(6); r = rng('weight11'); w = np.zeros((n, 2)); [cadd(w, st(clack(N(.25), 310, r, 0, .022, 12) + body(N(.25), r, 96, .03) * .9), k * n // 36, .7 + .3 * (k % 3 == 0)) for k in range(36)]; return norm(w[:, 0] * .8 + hum_(n, 73, ((1, .5), (2, .5), (3, .35), (5, .2), (7, .12)), r) * clfo(n, range(6, 24, 6), r, .7, 1) + bp_(noise(n, r), 200, 1600) * .5, .8)
def brake11(): n = N(5); r = rng('brake11'); g = clfo(n, range(3, 21, 3), r, .5, 1); return norm(bp_(noise(n, r), 700, 3600) * g + hum_(n, 1180, ((1, .25), (1.52, .16), (2.13, .10)), r) * g ** 2 + bp_(noise(n, r), 90, 400) * .8, .8)      # a shoe, on the drum
def lord11():
    """9 s: about a hundred small shutters, and a very large machine breathing through its motors"""
    n = N(9); r = rng('lord11'); y = hum_(n, 27, ((1, .6), (2, 1.), (3, .7), (4, .5), (6, .35), (9, .2), (13, .1)), r) * clfo(n, (1, 2, 3), r, .55, 1); w = np.zeros((n, 2)); [cadd(w, st(clack(N(.06), r.uniform(1700, 3300), r, 0, .004, 6)), r.integers(n), r.uniform(.1, .4)) for _ in range(150)]; return norm(y + w[:, 0] * .8 + bp_(noise(n, r), 60, 240) * .8, .8)
def beam11(): n = N(7); r = rng('beam11'); return norm(hum_(n, 100, ((1, .4), (2, .6), (3, .5), (4, .5), (6, .35), (9, .2)), r) + bp_(noise(n, r), 700, 3600) * .16 * clfo(n, (7, 11, 13), r, .4, 1) + hum_(n, 512, ((1, .08), (3, .04)), r), .8)
def umbr11(): n = N(9); r = rng('umbr11'); return bed_(fallmono(n, r, lambda: drop('cloth', r), 90) + fallmono(n, r, lambda: drop('pool', r), 7) * .4 + bp_(noise(n, r), 250, 1800) * .08)
def tin11(): n = N(11); r = rng('tin11'); return bed_(fallmono(n, r, lambda: drop('tin', r), 30) + bp_(noise(n, r), 1200, 5000) * .05)
def gut11(): n = N(10); r = rng('gut11'); return bed_(runoff(n, r)[:, 0] + bp_(noise(n, r), 300, 1500) * clfo(n, range(9, 70, 6), r, .3, 1) * .3)
def feet11():
    """10 s: people walking who have decided to. No step in it: it is not a march"""
    n = N(10); r = rng('feet11'); o = np.zeros((n, 2)); G = [step4('gravel', i) for i in range(6)] + [step4('grass', i) for i in range(6)]
    for p in range(46):
        a, d, g = r.uniform(-1, 1), r.uniform(.30, 1.), r.integers(17, 22); q = r.integers(n); [cadd(o, pan(lp(G[r.integers(12)], 1200 + 5200 * d, 1), a), q + int((k + r.uniform(-.05, .05)) * n / g), d ** 2 * .3) for k in range(g)]
    return norm(o + wide(n, r, cbp(120, 900, 1)) * .10, .8)
def thou11():
    """12 s: the same, by thousands, from the other side of a field. It is more like weather"""
    n = N(12); r = rng('thou11'); e = clfo(n, range(16, 70, 5), r, .5, 1)[:, None]; return norm(wide(n, r, cbp(160, 1500, 1)) * e + wide(n, r, cbp(45, 150, 1)) * e * .9 + cfilt(np.roll(feet11()[:N(10)].repeat(1, 0), 0)[np.arange(n) % N(10)] * clfo(n, (1, 2), r, .6, 1)[:, None], cbp(200, 2200, 1)) * .25, .8)
# ================================================================ doors, hands, objects
def spill(n, r, at, dur, count, g=1., f=(2200, 7000)): return grains(n, count, r, at, dur, f, .0022, 1.) * g      # rice
def dark_in11(i=0): r = rng('dark11'); n = N(2.6); return fin11(lp(cloth(n, r, .1, .9, 1.4) + cloth(n, r, 1.3, .7, 1.), 1100, 1) + lp(spill(n, r, .2, .8, 260, .8) + spill(n, r, 1.4, .5, 120, .7), 2600, 1) + body(n, r, 70, .06, .05), .03, 'paper', fade=.5)
def sack11(i=0): r = rng('sack11'); n = N(3.6); return fin11(sum(scrape(n, 500, 3600, r, .05 + .11 * k, .09, 60) * .5 for k in range(6)) + cloth(n, r, .7, .6, 1.5) + spill(n, r, .8, 1.3, 900, 1.4) + spill(n, r, 2.1, .8, 90, .9) + body(n, r, 90, .05, .82) * .9 + pad(np.concatenate([np.zeros(N(1.5)), hp(noise(N(1.6), r) * env(N(1.6), .25, .5), 700) * .14]), n), .10, 'lane', fade=.4)
def slide11(kind, i=0):
    """doors here do not swing: they run. store shop auto gate paper lift"""
    r = rng('slide11', kind, i); n = N(dict(store=1.7, auto=2.1, gate=2.2, paper=1.3, lift=2.6, steel=2.2)[kind]); t = T(n)
    if kind == 'paper': return fin11(bp(noise(n, r), 300, 2600, 1) * np.where(t < .62, np.sin(np.pi * np.clip(t / .62, 0, 1)) ** .5, 0) * (.7 + .3 * np.sin(2 * np.pi * 23 * t)) * .8 + clack(n, 620, r, .63, .02, 9) * .8 + body(n, r, 190, .02, .63), .10, 'paper')
    if kind == 'gate': return fin11(rust(n, r, .0, 1.2, (260, 1400), (18, 40), .6) + bp(noise(n, r), 240, 2000, 1) * np.where(t < 1.25, np.sin(np.pi * np.clip(t / 1.25, 0, 1)) ** .5, 0) * .7 + sum(modal(n, [f, f * 1.6, f * 2.7], [.12, .08, .05], [.5, .3, .2], r, a) for a, f in ((.12, 1100), (.4, 1240), (.78, 1050))) * .4 + clack(n, 480, r, 1.27, .035, 11) + body(n, r, 130, .03, 1.27), .12, 'lane', fade=.2)
    if kind == 'lift': return fin11(chime(n, 84, .0, .5) * .5 + chime(n, 79, .22, .7) * .4 + clack(n, 420, r, .5, .04, 11) * .6 + servo(n, r, 190, .5, 1.3, .2, .5) * .4 + bp(noise(n, r), 180, 1800, 1) * gate_(n, .55, 1.8, .2) * .5 + body(n, r, 88, .05, 1.85) * 1.1 + clack(n, 300, r, 1.85, .04, 11) * .5, .16, 'square', fade=.3)
    if kind == 'steel': return fin11(clack(n, 520, r, .0, .04, 12) + rust(n, r, .1, 1.1, (150, 900), (14, 30), .9) + scrape(n, 200, 2200, r, .12, 1.1, 26) * .6 + body(n, r, 70, .08, 1.3) * 1.6 + clack(n, 240, r, 1.3, .08, 14), .3, 'under', fade=.3)
    d = .9 if kind == 'auto' else .7; return fin11(clack(n, 760, r, .0, .015, 8) * .5 + servo(n, r, 260 if kind == 'auto' else 210, .02, d, .15, .5) * .3 + bp(noise(n, r), 400, 3600, 1) * np.where(t < d, np.sin(np.pi * np.clip(t / d, 0, 1)) ** .6, 0) * .5 + body(n, r, 130, .03, d) * .7 + clack(n, 520, r, d, .02, 9) * .4, .10, 'lane', fade=.15)
def shopbell11(i=0):
    """the shop is pleased. Four notes, ours"""
    n = N(3.); y = sum(chime(n, m, a, .42) * g for a, m, g in ((.0, 76, .8), (.24, 83, .8), (.48, 81, .7), (.86, 74, .9), (1.10, 79, .7))); r = rng('shopbell'); return fin11(bp(crush(y, 2, 7), 380, 7000, 1), .14, 'lane', fade=.6)
def shoes11(i=0): r = rng('shoes11'); n = N(3.2); return fin11(cloth(n, r, .0, .4, .8) + scrape(n, 700, 3200, r, .3, .18, 60) * .4 + body(n, r, 150, .025, .62) + clack(n, 700, r, .62, .02, 8) * .5 + cloth(n, r, .8, .4, .8) + body(n, r, 142, .025, 1.32) * .9 + clack(n, 640, r, 1.32, .02, 8) * .4 + scrape(n, 500, 2400, r, 1.7, .16, 50) * .4 + body(n, r, 88, .05, 2.2) * 1.2 + pad(np.concatenate([np.zeros(N(2.2)), creak(1, 180, 420, .8)]), n) * .3, .10, 'paper', fade=.3)
def bowl(n, r, at, f, g=1.): return modal(n, np.array([1, 2.71, 4.8, 7.2]) * f, [.09, .05, .03, .015], [1, .5, .3, .15], r, at) * g
def eat11(i):
    r = rng('eat11', i); n = N(5.2); y = np.zeros(n); q = [.1, 1.2, 1.9, 3., 3.7]
    for k, a in enumerate(q): y += sum(bowl(n, r, a + .16 * j, r.uniform(900, 1100), r.uniform(.2, .5)) + clack(n, 2300, r, a + .16 * j, .004, 6) * .3 for j in range(2 + k % 2))
    return fin11(y + body(n, r, 210, .02, 4.6) * .8 + bowl(n, r, 4.6, 640, .5) + bp(noise(n, r), 400, 2200, 1) * env(n, .08, .10, 2.5) * .3 + cloth(n, r, .0, .4, .5), .10, 'paper', fade=.3)
def photo11(i=0): r = rng('photo11'); n = N(2.4); return fin11(scrape(n, 1500, 6500, r, .05, .22, 90) * .4 + body(n, r, 240, .014, .4) * .5 + clack(n, 1500, r, .42, .006, 6) * .4 + bp(noise(n, r), 1800, 7000, 1) * env(n, .03, .05, .9) * .4 + scrape(n, 1300, 5200, r, 1.2, .16, 90) * .3 + body(n, r, 200, .016, 1.4) * .5, .10, 'paper', fade=.3)
def fork11(f=440, i=0): r = rng('fork11', f); n = N(7.); t = T(n); return fin11((np.sin(2 * np.pi * f * t) + .06 * np.sin(2 * np.pi * f * 6.27 * t) * np.exp(-t / .3)) * np.exp(-t / 2.6) * np.clip(t / .004, 0, 1) + clack(n, 1500, r, 0, .008, 7) * .3 + body(n, r, f / 2, .1) * .3, .05, 'paper', fade=1.5)
def bronze11(i=0): r = rng('bronze11'); n = N(12.); t = T(n); f = 293; return fin11(modal(n, np.array([1, 1.006, 2.71, 2.73, 5.1, 7.9]) * f, [4.6, 4.2, 2.2, 2., .9, .4], [1, .7, .35, .3, .15, .08], r) + body(n, r, 180, .02) * .4, .06, 'paper', fade=3.)
def foil11(i): r = rng('foil11', i); n = N(2.2); c = clfo(n, range(20, 90, 7), r, 0, 1) ** 4; return fin11(bp(noise(n, r), 2600, 11000, 1) * c * gate_(n, .0, .9, .1) * 2 + bp(noise(n, r), 1800, 8000, 1) * clfo(n, range(17, 80, 9), r, 0, 1) ** 5 * gate_(n, 1., 1.5, .05) * 2 + clack(n, 900, r, 1.55, .016, 9) * .9 + body(n, r, 190, .018, 1.55) + servo(n, r, 300, 1.6, .4, .1, .4) * .2, .08, 'lane', fade=.2)
def lever11(i=0):
    """one handle out of a hundred and forty. A rod, a catch, and a long way off something big opens"""
    r = rng('lever11'); n = N(5.); return fin11(clack(n, 760, r, .0, .02, 10) * .8 + rust(n, r, .04, .7, (170, 900), (20, 44), .8) + body(n, r, 92, .06, .85) * 1.8 + clack(n, 330, r, .85, .10, 15) * 1.2 + modal(n, [131, 212, 347, 560], [.7, .5, .3, .2], [.5, .4, .3, .2], r, .85) + clack(n, 200, r, 1.42, .1, 14) * .5 + body(n, r, 54, .16, 1.62) * 2.2 + clack(n, 120, r, 1.62, .2, 15) * .7 + zap(n, r, 1.62, .16, 700) * .3, .5, 'under', fade=1.4)
def hush11(i=0):
    """a railway stopping: motors, then relays, then lamps, away down the line, and then there is nothing to hear"""
    r = rng('hush11'); n = N(7.5); t = T(n); f = 50 * np.exp(-np.maximum(0, t - .2) / 2.4); p = 2 * np.pi * np.cumsum(f) / SR; y = sum(a * np.sin(k * p + k) for k, a in ((2, .6), (4, .4), (6, .3), (10, .16), (16, .08))) * np.exp(-t / 2.2) * np.clip((6.6 - t) / 2, 0, 1); w = sum((clack(n, r.uniform(300, 640), r, a, .03, 11) + body(n, r, 110, .03, a)) * g for a, g in ((.0, 1.), (.38, .8), (.71, .66), (1.1, .5), (1.52, .4), (2., .3), (2.55, .22), (3.2, .15), (3.95, .1), (4.8, .06))); return fin11(y * .7 + w, .6, 'under', fade=1.5)
def heavy11(i=0):
    """four seconds. Every motor in the district is asked for more than there is. The bed of hum sinks in the game; this is what sits on top of it"""
    r = rng('heavy11', i); n = N(4.3); t = T(n); u = np.clip(t / 4, 0, 1); f = 100 * 2 ** (-u ** 1.4 * 3 / 12); p = 2 * np.pi * np.cumsum(f) / SR; fl = np.where(r.uniform(size=n // 960 + 1).repeat(960)[:n] < u ** 2 * .55, .35, 1); fl = lp(np.pad(fl, (0, 0)), 90, 1)
    y = sum(a * np.sin(k * p + k * k) for k, a in ((1, .8), (2, .6), (3, .5), (4, .35), (5, .3), (7, .2), (9, .15), (13, .1))) * (.25 + .75 * u) * fl; return finish(norm(clip(norm(sat(y, 1.4) + bp(noise(n, r), 200, 1600, 1) * u * .4 + zap(n, r, 2.4, 1.7, 160) * .35 + sum(clack(n, r.uniform(700, 1500), r, a, .02, 9) * .4 for a in (.0, 1.3, 2.2, 2.9, 3.4, 3.7)), 1.05))), .02) * .9
def dark11(i=0):
    """it lets go: breakers, near, then street after street, each with its own echo, and after the last one only air"""
    r = rng('dark11b', i); n = N(6.5); o = np.zeros((n + N(3), 2)); hit = lambda f, g: norm(body(N(1.6), r, 52, .12) * 2.4 + clack(N(1.6), f, r, .001, .12, 15) + zap(N(1.6), r, .0, .10, 900) * .35) * g; cadd(o, st(hit(230, 1.)), N(.0))
    for k in range(9): a = .34 + .27 * k + .03 * k ** 1.5; cadd(o, pan(lp(hit(210 - 8 * k, 1.), 5200 / (1 + .6 * k), 1), (-1) ** k * min(.9, .3 + .1 * k)), N(a), .62 * .80 ** k)
    t = T(len(o)); f = 86 * np.exp(-t / .5); o += st(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .6) * .5); return finish(norm(o[:n] + conv(o, room11('square'))[:n] * .5), 1.6) * .92
def boilon11(i=0): r = rng('boilon11'); n = N(3.6); t = T(n); return fin11(clack(n, 480, r, .0, .05, 12) + body(n, r, 110, .04) + sum(zap(n, r, .35 + .22 * k, .05, 700) * .5 for k in range(3)) + body(n, r, 46, .26, 1.02) * 2.4 + bp(noise(n, r), 80, 900, 1) * env(n, .10, .8, 1.02) * 1.6 + rust(n, r, 1.8, .7, (200, 800), (12, 26), .3), .22, 'lane', fade=.8)
def pachion11(i=0): r = rng('pachion11'); n = N(3.4); return fin11(clack(n, 420, r, .0, .06, 13) * 1.2 + body(n, r, 84, .06) * 1.4 + sum(clack(n, 640 + 30 * k, r, .3 + .09 * k, .02, 9) * .4 for k in range(14)) + grains(n, 700, r, .5, 1.6, (3000, 7000), .003, .5) + sum(chime(n, 72 + (k * 7) % 24, .5 + .07 * k, .1) * .16 for k in range(30)), .25, 'street', fade=.5)
def motoron11(k, i=0): r = rng('motoron11', k); n = N(3.8); t = T(n); f0 = (49, 31)[k]; u = np.clip((t - .2) / 2.8, 0, 1) ** .7; p = 2 * np.pi * np.cumsum(f0 * u) / SR; return fin11(clack(n, 380, r, .0, .06, 13) + body(n, r, 70, .08) * 1.6 + zap(n, r, .01, .08, 700) * .4 + sum(a * np.sin(m * p + m) for m, a in ((2, .7), (3, .5), (4, .4), (6, .25), (9, .15))) * u * .8 + bp(noise(n, r), 150, 1400, 1) * u * .3, .3, 'square', fade=.5)
def give11(i=0): r = rng('give11'); n = N(1.6); return fin11(cloth(n, r, .0, .5, 1.) + body(n, r, 170, .02, .5) * .6, .05, 'lane')
# ================================================================ the railway
def pass11(i=0):
    """eleven seconds: eight clean cars at sixty kilometers an hour, on time, with nobody in them. Comes from the left"""
    r = rng('pass11'); n = N(11.5); t = T(n); c = 4.6; d = np.sqrt(9 ** 2 + (17 * np.maximum(np.abs(t - c - .25) - 2.2, 0)) ** 2); g = (9 / d) ** 1.25; pn = np.clip((t - c) / 2.6, -1, 1); y = bp(noise(n, r), 60, 500, 1) * 2.2 + bp(noise(n, r), 600, 4200, 1) * .7 + bp(noise(n, r), 2500, 9000, 1) * .22; v = 1 - .045 * np.tanh((t - c) / 1.4); y += (saw_(n, 312 * v, r) * .12 + saw_(n, 467 * v, r) * .08 + np.sin(2 * np.pi * np.cumsum(1250 * v) / SR) * .05); w = np.zeros(n + N(1))
    for k in range(9): [w.__setitem__(slice(N(a), N(a) + N(.7)), w[N(a):N(a) + N(.7)] + (body(N(.7), r, 82, .05) * 1.8 + clack(N(.7), 260, r, .001, .06, 14)) * .9) for a in (c - 2.3 + .60 * k, c - 2.18 + .60 * k) if 0 < a < 10.5]
    y = (y + w[:n] * 1.) * g; y = lp(y, 7000, 1) * np.clip(g * 1.4, 0, 1) + lp(y, 900, 1) * (1 - np.clip(g * 1.4, 0, 1)); a = (pn + 1) * np.pi / 4; o = np.stack([y * np.cos(a), y * np.sin(a)], 1); return finish(norm(clip(norm(o + conv(o, room11('lane'))[:n] * .3, 1.05))), .8) * .92
def air11(i=0): r = rng('air11', i); n = N(2.6); return fin11(bp(noise(n, r), 900, 9000, 1) * env(n, .01, .5) + bp(noise(n, r), 200, 900, 1) * env(n, .02, .2) * .6 + clack(n, 420, r, .0, .04, 11), .2, 'deck', fade=.5)
def creak8(i=0): r = rng('creak8'); n = N(4.2); return fin11(rust(n, r, .0, .8, (200, 1100), (26, 50), .8) + clack(n, 300, r, .8, .08, 14) + pad(air11(3), n) * .5 + groan6(n, r, 62, 90, 1.2, 2.4, 1.4, .06) + sum(clack(n, 190, r, a, .12, 15) * g + body(n, r, 60, .1, a) * g for a, g in ((2.5, .8), (2.75, .6), (3., .45), (3.25, .35))), .3, 'deck', fade=.6)
def stop8(i=0): r = rng('stop8'); n = N(6.); w = sum((body(n, r, 48 + 2 * k, .16, a) * 2.4 + clack(n, 150 + 12 * k, r, a, .16, 16) + clack(n, 480, r, a + .004, .05, 13) * .5) * g for k, (a, g) in enumerate(((.0, 1.), (.17, .8), (.33, .7), (.50, .55), (.68, .45), (.87, .36), (1.08, .28)))); return fin11(w + rust(n, r, 1.2, 1.8, (90, 500), (6, 16), .5) + sum(glass(n, [2600 + 300 * k, 4100], r, .1 + .2 * k) * .05 for k in range(4)), .4, 'deck', fade=1.6)
def run11(i=0): r = rng('run11'); n = N(2.8); t = T(n); f = 70 + 90 * np.clip(t / .8, 0, 1); return fin11(servo(n, r, 170, .0, 1.1, .8, .3) + scrape(n, 500, 4200, r, .0, 1.2, 60) * .9 + body(n, r, 52, .14, 1.2) * 2.6 + clack(n, 180, r, 1.2, .14, 15) * 1.2 + sum(clack(n, 330, r, .05 + .055 * k, .02, 10) * .5 for k in range(20)), .3, 'mast', fade=.6)      # she gets away from you, and is caught
def squeal11(i): r = rng('squeal11', i); n = N(1.6); t = T(n); f = r.uniform(900, 1150); e = np.sin(np.pi * np.clip(t / 1.3, 0, 1)) ** .5; return fin11(sat(np.sin(2 * np.pi * np.cumsum(f * (1 + .02 * np.sin(2 * np.pi * 9 * t))) / SR) * e + bp(noise(n, r), 700, 3600, 1) * e * 1.4, 1.5) + body(n, r, 90, .05) * .8, .3, 'mast', fade=.3)
# ================================================================ up there
def ride11(i=0):
    """7.4 s: forty people's worth of elevator with two people in it, and the weight that goes the other way"""
    r = rng('ride11'); n = N(7.6); t = T(n); u = np.clip(t / 1.6, 0, 1) * np.clip((6.9 - t) / 1.1, 0, 1); p = 2 * np.pi * np.cumsum(40 + 170 * u) / SR; y = sum(a * np.sin(m * p) for m, a in ((1, .5), (2, .5), (3, .3), (5, .16))) * u * .6 + bp(noise(n, r), 60, 500, 1) * u * 1.4 + bp(noise(n, r), 500, 3000, 1) * u ** 2 * .4 + body(n, r, 52, .16, .1) * 2. + clack(n, 210, r, .1, .1, 14) + body(n, r, 64, .1, 6.95) * 1.6 + clack(n, 300, r, 6.95, .06, 12); return fin11(y + sum(clack(n, 330, r, .9 + .31 * k, .02, 10) * .2 for k in range(17)), .2, 'car', fade=.4)
def ding11(i=0): n = N(2.); r = rng('ding11'); return fin11(chime(n, 88, .0, .6) + clack(n, 1400, r, 0, .01, 7) * .3, .2, 'square', fade=.6)
def raise11(i):
    """one arm lets go of the steel, and that is the warning"""
    r = rng('raise11', i); n = N(1.7); return fin11(clack(n, 190 + 14 * i, r, .0, .10, 15) * 1. + modal(n, [147, 233, 389, 611], [.5, .4, .25, .15], [.8, .6, .4, .3], r) * .8 + servo(n, r, 62 + 5 * i, .05, 1.1, .7, .5) * 1.2 + groan6(n, r, 70, 150 + 12 * i, .05, 1.2, 1.4, .05) + bp(noise(n, r), 200, 1800, 1) * np.clip(T(n) / 1.2, 0, 1) ** 2 * env(n, .001, 9.) * .3, .35, 'mast', fade=.25)
def slam11(i): r = rng('slam11', i); n = N(3.4); return fin11(body(n, r, 40 + 3 * i, .2) * 3.4 + clack(n, 130, r, .001, .2, 16) * 1.2 + clack(n, 520, r, .003, .06, 14) * .6 + modal(n, np.array([83, 147, 221, 389, 612, 940]) * r.uniform(.97, 1.03), [1.3, 1.1, .8, .5, .3, .2], [1, .8, .7, .5, .3, .2], r) * .9 + grains(n, 80, r, .05, .5, (1500, 6000), .004, .4), .35, 'mast', fade=.9, drive=1.2)
def hand11(i): r = rng('hand11b', i); n = N(4.4); return fin11(clack(n, 640, r, .0, .06, 14) + zap(n, r, .0, .6, 2400) * 1. + friedlander(n, .010, 1.1, .002) * 2. + rust(n, r, .3, 1.2, (120, 900), (20, 50), 1.) + groan6(n, r, 170, 60, .4, 1.6, 1.6, .07) + modal(n, [147, 221, 389, 612], [1.2, .8, .5, .3], [.7, .6, .4, .3], r, .02) + sum(clack(n, r.uniform(500, 1500), r, a, .03, 10) * .3 for a in r.uniform(.6, 2.8, 9)), .3, 'mast', fade=1.1, drive=1.2)
def fall11b(i=0):
    """it lets go of the tower. Two seconds of steel, then seven of nothing, then the river, or a street"""
    r = rng('lordfall11'); n = N(9.5); t = T(n); y = groan6(n, r, 120, 44, .0, 2.4, 2., .08) + rust(n, r, .0, 1.9, (90, 700), (24, 60), 1.4) + sum(clack(n, r.uniform(150, 420), r, a, .1, 14) * .8 for a in (.0, .5, .9, 1.4, 1.8)) + pad(np.concatenate([np.zeros(N(1.9)), bp(noise(N(3.6), r), 120, 1500, 1) * env(N(3.6), .3, .8) * .5]), n); far = lp(body(n, r, 34, .5, 5.4) * 3. + clack(n, 90, r, 5.4, .5, 16) * 1.4 + bp(noise(n, r), 60, 900, 1) * env(n, .02, .9, 5.42) * 1.6, 700, 1); return fin11(y + modal(n, [83, 147, 221], [2., 1.6, 1.], [.9, .7, .5], r, 1.9) + far * .9, .35, 'square', fade=2.2, drive=1.15)
def calm11(i=0): r = rng('calm11'); n = N(5.); t = T(n); return fin11(sum(servo(n, r, 74 - 8 * k, .1 + .75 * k, .9, .4, .5) + clack(n, 210, r, 1.0 + .75 * k, .07, 13) * .5 + body(n, r, 60, .08, 1.0 + .75 * k) for k in range(4)) + sum(clack(n, r.uniform(1500, 2800), r, a, .005, 6) * .15 for a in r.uniform(.2, 4., 50)), .3, 'mast', fade=1.)
def gundown11(i=0): r = rng('gundown11'); n = N(2.4); return fin11(cloth(n, r, .0, .4, 1.) + clack(n, 700, r, .62, .03, 11) + clack(n, 1500, r, .66, .015, 8) * .6 + modal(n, [331, 540, 912], [.3, .2, .1], [.4, .3, .2], r, .62) + body(n, r, 120, .03, .62) + scrape(n, 600, 3000, r, .8, .2, 40) * .4 + cloth(n, r, 1.2, .5, .7), .25, 'mast', fade=.3)
def wire11(i): r = rng('wire11', i); n = N(2.6); return fin11(scrape(n, 800, 3800, r, .0, .3, 50) * .6 + sum(clack(n, 1250, r, .45 + .13 * k, .008, 8) * .5 for k in range(4)) + zap(n, r, 1.1, .14, 1300) * 1. + clack(n, 560, r, 1.12, .03, 11) + body(n, r, 110, .05, 1.12) + sum(a * np.sin(2 * np.pi * f * T(n)) for f, a in ((100, .2), (200, .16), (400, .08))) * gate_(n, 1.2, 2.3, .1), .12, 'car', fade=.4)
# ================================================================ machines of theirs, and the board
def see11(i): r = rng('see11', i); n = N(.9); return fin11(chime(n, 81, .0, .10) * .6 + chime(n, 81, .16, .14) * .6 + servo(n, r, 380, .0, .25, .1, .5) * .2, .10, 'lane', fade=.2)      # it has noticed you, politely
def take11(i=0): r = rng('take11'); n = N(1.6); return fin11(cloth(n, r, .0, .4, 1.3) + body(n, r, 150, .03, .12) * 1. + servo(n, r, 240, .08, .5, .1, .5) * .4 + clack(n, 1100, r, .2, .012, 8) * .5 + pad(np.concatenate([np.zeros(N(.5)), umbr11()[:N(1.)] * .5]), n), .08, 'lane', fade=.4)
def where11(i): r = rng('where11', i); n = N(1.4); return fin11(chime(n, 74, .0, .2) * .6 + chime(n, 79, .3, .3) * .55 + servo(n, r, 320, .1, .5, .15, .5) * .25 + servo(n, r, 300, .75, .4, .15, .5) * .2, .3, 'street', fade=.3)
def blind11(i): r = rng('blind11', i); n = N(1.5); t = T(n); return fin11(sum(clack(n, 1900 + 120 * k, r, .06 * k, .006, 7) * .5 for k in range(7)) + servo(n, r, 520, .0, .5, .1, .5) * .3 + servo(n, r, 360, .6, .6, .2, .5) * .3, .3, 'street', fade=.3)
def join11(i=0): r = rng('join11'); n = N(1.5); return fin11(clack(n, 1300, r, .0, .012, 8) * .6 + chime(n, 69, .06, .2) * .6 + chime(n, 74, .22, .3) * .6 + chime(n, 81, .38, .4) * .5, .10, 'lane', fade=.4)
def send11(i): r = rng('send11', i); n = N(.8); return fin11(clack(n, 2100, r, .0, .008, 8) + clack(n, 1700, r, .07, .008, 7) * .7 + chime(n, 79 + 2 * (i % 2), .05, .14) * .5, .04, 'paper', fade=.2)      # one button, and a garage somewhere
def back11(i=0): r = rng('back11'); n = N(1.); return fin11(clack(n, 2100, r, .0, .008, 8) + chime(n, 79, .1, .12) * .45 + chime(n, 72, .24, .2) * .5, .04, 'paper', fade=.3)
def none11(i=0): r = rng('none11'); n = N(.4); return fin11(clack(n, 1900, r, .0, .008, 8) + body(n, r, 170, .014) * .5 + clack(n, 1500, r, .09, .007, 7) * .5, .04, 'paper')
def lost11(i=0): n = N(1.8); return fin11(chime(n, 74, .0, .3) * .6 + chime(n, 67, .2, .5) * .6, .06, 'paper', fade=.7)
def block11(k, i=0):
    """a piece put down on a thick board: his, yours, and the one that ends it"""
    r = rng('block11', k, i); n = N(1.4); f = dict(see=880, his=520, mate=440)[k]; y = clack(n, f * 2.6, r, .0, .006, 9) * .8 + modal(n, np.array([1, 2.6, 4.1]) * f, [.05, .03, .015], [1, .5, .3], r) + body(n, r, f * .4, .03) * 1.2; return fin11(y + (pad(np.concatenate([np.zeros(N(.16)), y[:N(1.)]]), n) * .8 if k == 'mate' else 0), .35, 'square', fade=.4)
def tindown11(i=0): r = rng('tindown11'); n = N(3.2); return fin11(pad(m_fall(1), n) * 1. + sum(servo(n, r, 170 + 40 * k, 1.6 + .4 * k, .4, .5, .5) * .5 for k in range(3)), .15, 'street', fade=.4)
def march11(i=0):
    """boots: two hundred of the same foot. 9.6 s. They come through the gates, and at the end they stop, all at once"""
    r = rng('march11'); n = N(9.6); o = np.zeros((n + N(2), 2))
    for k in range(15): g = .25 + .75 * (k / 14) ** 1.4; q = sum((body(N(.8), r, 62 + r.uniform(-3, 3), .06, r.uniform(0, .024)) * .5 + clack(N(.8), r.uniform(300, 480), r, r.uniform(0, .024), .03, 11) * .22) for _ in range(9)); cadd(o, pan(lp(q, 1200 + 5000 * g, 1), .12 * (-1) ** k), N(.05 + .56 * k), g)
    cadd(o, st(norm(sum(body(N(1.5), r, 58, .09, r.uniform(0, .01)) + clack(N(1.5), 360, r, r.uniform(0, .01), .04, 12) * .4 for _ in range(6)))), N(8.55), 1.5); return finish(norm(clip(norm(o[:n] + conv(o, room11('deck'))[:n] * .3, 1.1))), .6) * .92
def rifles11(up, i=0): r = rng('rifles11', up); n = N(1.8); o = np.zeros((n, 2)); [cadd(o, pan(servo(N(1.), r, r.uniform(280, 330), 0, .3, .2, .5) * .3 + clack(N(1.), r.uniform(900, 1300), r, .3, .014, 9) + body(N(1.), r, 150, .02, .3) * .6, r.uniform(-1, 1)), N(r.uniform(0, .05 if up else .5)), .3) for _ in range(18)]; return finish(norm(clip(norm(o, 1.05))), .3) * .92
def shot11(i=0):
    """one small noise. In a field it is not even loud"""
    r = rng('shot11'); n = N(3.4); y = friedlander(n, .0012, 1.2, .001) * 1.6 + bp(noise(n, r), 900, 9000, 1) * env(n, .00005, .010) * .8 + body(n, r, 130, .02); o = st(y); w = np.zeros((n, 2)); [cadd(w, pan(lp(y, f, 1), p), N(a), g) for a, g, f, p in ((.34, .20, 2200, -.7), (.71, .12, 1400, .6), (1.16, .07, 900, -.3), (1.7, .04, 700, .2))]; return finish(norm(o + w + conv(w, room11('square'))[:n] * .3), 1.2) * .9
def whistle11(i=0):
    """somebody whistling, not well, coming closer. Our tune: nobody else's"""
    r = rng('whistle11'); n = N(10.5); t = T(n); seq = ((74, .5), (77, .25), (79, .75), (77, .5), (74, .5), (72, .5), (74, 1.), (None, .3), (74, .5), (77, .25), (81, .75), (79, .5), (77, .5), (79, 1.1), (None, .3), (81, .5), (79, .25), (77, .5), (74, 1.3)); f = np.zeros(n); g = np.zeros(n); a = .2
    for m, d in seq:
        d *= .92
        if m: i0, i1 = N(a), min(n, N(a + d * .93)); f[i0:] = HZ(m + 12 + r.uniform(-.18, .1)); g[i0:i1] = 1
        a += d
    f[f == 0] = HZ(86); f = np.convolve(np.pad(f, 700, 'edge'), np.hanning(1401) / np.hanning(1401).sum(), 'valid'); g = np.convolve(np.pad(g, 500), np.hanning(1001) / np.hanning(1001).sum(), 'valid') * np.clip(t / 6, .25, 1); v = 1 + .006 * np.sin(2 * np.pi * 5.1 * t) + .003 * np.convolve(r.standard_normal(n), np.ones(900) / 900, 'same') * 30
    y = np.sin(2 * np.pi * np.cumsum(f * v) / SR) * g + bp(noise(n, r), 1500, 6000, 1) * g * .16; return finish(norm(y + conv(y, room11('deck'))[:n].mean(1) * .1), .6) * .85
def handtake11(i=0): r = rng('handtake11'); n = N(1.2); return fin11(cloth(n, r, .0, .4, 1.) + body(n, r, 170, .02, .3) * .5 + bp(noise(n, r), 500, 2400, 1) * env(n, .03, .05, .3) * .3, .02, 'paper', fade=.3)
def puton11(i=0): r = rng('puton11'); n = N(4.2); o = np.zeros((n, 2)); [cadd(o, pan(lp(clack(N(.8), r.uniform(700, 1300), r, 0, .02, 10) + body(N(.8), r, 170, .025), r.uniform(1500, 6000), 1), r.uniform(-1, 1)), N(r.uniform(0, 2.8) ** 1.0), r.uniform(.1, .6)) for _ in range(90)]; return finish(norm(o), .8) * .85      # rifles laid down in grass, a great many
def memory11(on, i=0): r = rng('memory11', on); n = N(4.); t = T(n); y = sum(np.sin(2 * np.pi * f * t + k) * np.exp(-((t - 1.6) / (.7 + .1 * k)) ** 2) * a for k, (f, a) in enumerate(((220, .5), (330, .5), (441, .4), (663, .25), (882, .2)))) + bp(noise(n, r), 600, 4000, 1) * np.exp(-((t - 1.6) / .5) ** 2) * .5; return fin11(y if on else y[::-1], .3, 'under', fade=.8)
def green11(i=0): r = rng('green11'); n = N(12.); o = np.zeros((n, 2)); [cadd(o, pan(lp(relay(k % 4), 4200 / (1 + .35 * k), 1), .5 * (-1) ** k), N(.2 + .5 * k + .02 * k * k), .8 * .84 ** k) for k in range(14)]; return finish(norm(o + conv(o, room11('square'))[:n] * .5), 2.) * .85      # a light changing, and the next one
def city11(i=0):
    """the last of it: everywhere at once, a long breath out. 9 s"""
    r = rng('city11'); n = N(9.); t = T(n); f = 50 * np.exp(-t / 2.8); p = 2 * np.pi * np.cumsum(f) / SR; o = st(sum(a * np.sin(k * p + k) for k, a in ((2, .6), (4, .4), (6, .25), (8, .16), (12, .08))) * np.exp(-t / 2.2)); [cadd(o, pan(lp(body(N(1.4), r, 56, .1) * 2 + clack(N(1.4), r.uniform(150, 260), r, 0, .1, 14), 4000 / (1 + a * 1.2), 1), r.uniform(-1, 1)), N(a), .5 / (1 + a)) for a in np.sort(r.uniform(0, 6., 26))]; return finish(norm(o + conv(o, room11('square'))[:n] * .6), 2.5) * .9
def step11(kind, i):
    r = rng('step11', kind, i); n = N(.42)
    if kind == 'mat': return fin11(lp(body(n, r, 105, .035, .003) * 1.3, 900, 1) + bp(noise(n, r), 500, 2600, 1) * env(n, .012, .03, .02) * .35 + (pad(creak(i % 3, 200, 420, .35), n) * .12 if i % 3 == 0 else 0), .05, 'paper')
    y = pad(step('metal' if kind == 'iron' else 'stone', i), n) if kind != 'iron' else pad(ladder(i), n) * .5 + body(n, r, 120, .02) * .8; return fin11(y * .8 + bp(noise(n, r), 1100, 7500, 1) * (env(n, .002, .022, .004) + .4 * env(n, .012, .05, .06)) * .9 + bubbles(n, 5, r, .02, .2, (1400, 4800), .12), .05, 'mast' if kind == 'iron' else 'lane')
def splash11(i): r = rng('splash11', i); n = N(.7); return fin11(plash(n, r, .003, .9, .03, 700, 7000) + push(n, r, .0, .16, 160, 1100, .3) * .8 + body(n, r, 96, .03) * .8 + drops(n, 14, r, .06, .2, .4), .08, 'lane', fade=.15)
def tail11(gun, kind, i=0): src = (carbine if gun == 'c' else shotgun)(i); L = dict(lane=1.3, street=2.3, deck=2.4, square=3.2, mast=1.8)[kind] * (1.1 if gun == 's' else 1); n = N(L); y = pad(conv(pad(src, n), room11(kind, 7 + i)), n); y = hp(shelf(y, 170, -2, False), 70) * np.minimum(1, T(n) / .010)[:, None]; return finish(norm(comp(y, -20, 2, .004, .2), .8), L * .4)
# ---------------------------------------------------------------- the answers: many mouths, each in its own street
def mada11(i):
    """one of sixty-four. Near ones have a street round them; far ones are mostly street"""
    r = rng('mada11', i); x = raw11(f'mada{i:02d}'); d = i / 63; x = norm(x) * (1 - .25 * d); n = len(x) + N(1.3 + 1.7 * d); y = pad(lp(hp(x, 170 + 160 * d), 7600 * (1 - d) ** 1.4 + 1500, 1), n); w = conv(y, room11('street' if i % 3 else 'square', i % 4))[:n].mean(1); e = np.zeros(n); [e.__setitem__(slice(N(a), None), e[N(a):] + lp(y, 1900 - 700 * d, 1)[:n - N(a)] * g) for a, g in ((r.uniform(.16, .3), .22), (r.uniform(.38, .62), .12))]; return finish(norm(y * (1 - .6 * d) + w * (.25 + .75 * d) + e * (.5 + d)), .9 + .5 * d) * .9
