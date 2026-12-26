"""Chapter 12, everything that is not a voice or a tune. Salt water, wet stone, and one very large thing that is careful where it puts its feet.
deck     a wooden boat on a flat sea: nothing comes back
hold     ribs, sacks and people
beach    shingle under a wall forty meters high: everything comes back once, late
high     a steel deck a long way up, with no sides
ridge    bare rock and wind
cut      a passage in concrete, four meters wide
lobby    white, hard, and very clean"""
from tokyo import *
R12 = {}; C12DIR = V1.VDIR + '/c12'
def room12(kind, seed=0):
    if (kind, seed) in R12: return R12[kind, seed]
    o = []
    for c in range(2):
        r = rng('skerrow-ir', kind, seed, c); j = lambda a: a * r.uniform(.92, 1.08)
        if kind == 'deck': y = .03 * diffuse(.7, (.5, .45, .4, .3, .2, .12, .06), r, .02) + taps(.7, [(j(.009), .3, 3200), (j(.021), .14, 2300)], r)
        if kind == 'hold': y = .22 * diffuse(.6, (.42, .4, .34, .26, .18, .12, .06), r, .004) + taps(.6, [(j(.007), .46, 3600), (j(.015), .34, 2900)], r)
        if kind == 'beach': y = .07 * diffuse(2.8, (2.2, 2., 1.6, 1.1, .7, .35, .15), r, .22) + taps(2.8, [(j(.255), .34, 2800), (j(.31), .20, 2200), (j(.52), .08, 1400)], r)
        if kind == 'high': y = .02 * diffuse(1.4, (1.1, 1., .7, .5, .3, .15, .07), r, .12) + modal(N(1.4), [71, 132, 208], [.4, .3, .2], [.0012, .001, .0008], r) + taps(1.4, [(j(.011), .2, 2800), (j(.62), .05, 1100)], r)
        if kind == 'ridge': y = .05 * diffuse(1.9, (1.5, 1.4, 1.1, .8, .5, .25, .1), r, .10) + taps(1.9, [(j(.06), .16, 2600), (j(.19), .10, 1800), (j(.41), .06, 1200)], r)
        if kind == 'cut': y = .32 * diffuse(1.7, (1.3, 1.4, 1.3, 1.1, .9, .55, .28), r, .006) + taps(1.7, [(j(.012), .5, 6000), (j(.025), .42, 5000), (j(.05), .3, 4000)], r)
        if kind == 'lobby': y = .42 * diffuse(2.3, (1.4, 1.7, 1.9, 1.9, 1.7, 1.2, .7), r, .012) + taps(2.3, [(j(.029), .4, 8000), (j(.052), .3, 7000)], r)
        o.append(finish(hp(y, 45), .12))
    y = np.stack(o, 1); R12[kind, seed] = y / np.sqrt((y ** 2).sum(0).mean()); return R12[kind, seed]
def fin12(x, g=.08, kind='beach', pk=.92, fade=.05, drive=1.08): w = conv(x, room12(kind))[:len(x)]; return finish(norm(clip(norm(x + (w.mean(1) if x.ndim == 1 else w) * g, drive))), fade) * pk
def raw12(k): return np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f'{C12DIR}/{k}.flac', '-af', 'aresample=48000:filter_size=64', '-ac', '1', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).astype(np.float64)
# ================================================================ water and wind (stereo loops)
def surf12(n, r, waves, lo, hi, g=1.):
    """waves arriving: a rise, a break, and the stones it takes back with it"""
    o = np.zeros((n, 2))
    for k in range(waves):
        a = int((k + r.uniform(-.2, .2)) * n / waves) % n; L = N(r.uniform(5.5, 7.5)); t = T(L); x = np.stack([noise(L, r) for _ in 'ab'], 1); q = r.uniform(.6, 1.) * g; e = np.clip(t / 2.2, 0, 1) ** 2.2 * np.exp(-np.clip(t - 2.2, 0, None) / 1.1)
        b = np.clip((t - 2.4) / .5, 0, 1) * np.exp(-np.clip(t - 2.9, 0, None) / 1.2); y = bp(x[:, 0], lo, hi, 1) * e; z = bp(x[:, 1], lo, hi, 1) * e; m = bp(x[:, 0] + x[:, 1], 1800, 6500, 1) * b * .35 * (.4 + .6 * np.abs(lp(noise(L, r), 24, 1)) * 14).clip(0, 1.6); p = r.uniform(-.6, .6); cadd(o, (np.stack([y, z], 1) + pan(m, p)) * q, a)
    return o
def wind12(n, r, lo, hi, g=1., cyc=(1, 2, 3, 5)): return wide(n, r, cbp(lo, hi, 1)) * clfo(n, cyc, r, .3, 1)[:, None] * g
def slap(r, big=1.): n = N(.9); return plash(n, r, .01, .6, .06, 300, 2600) * .7 + push(n, r, .0, .3, 90, 600, .3) * big + body(n, r, 84, .05) * .5 + drops(n, 8, r, .1, .4, .3)
def lots(n, r, make, count, g=(.3, 1.), w=.9): o = np.zeros((n, 2)); [cadd(o, pan(make(), r.uniform(-w, w)), int(r.integers(0, n)), r.uniform(*g)) for _ in range(count)]; return o
def creak(r): n = N(r.uniform(.7, 1.5)); return rust(n, r, .02, n / SR - .1, (180, 900), (9, 22), .7) + body(n, r, 130, .04, n / SR * .5) * .3
def b_boat12():
    """24 s: a black sea with nothing wrong with it, wood, rope, and somebody's halyard"""
    r = rng('b_boat12'); n = N(24); return bed_(low11(n, r, 160, .5) + wind12(n, r, 200, 1100, .16) + lots(n, r, lambda: slap(r), 22, (.2, .7)) * .9 + lots(n, r, lambda: creak(r), 8, (.1, .3)) + lots(n, r, lambda: clack(N(.5), 1700, r, 0, .05, 18), 10, (.02, .07)))
def b_hold12():
    """22 s: the same sea on the other side of two inches of oak"""
    r = rng('b_hold12'); n = N(22); return bed_(low11(n, r, 200, .9) + lots(n, r, lambda: lp(slap(r, 1.6), 480, 1), 18, (.3, .9)) + lots(n, r, lambda: creak(r), 13, (.15, .5)) + wide(n, r, cbp(120, 500, 1)) * .06)
def b_sea12():
    """23 s: standing in it to the chest, in the dark"""
    r = rng('b_sea12'); n = N(23); return bed_(surf12(n, r, 5, 90, 900, 1.) + low11(n, r, 180, .5) + lots(n, r, lambda: slap(r, 1.3), 26, (.3, .9)) + wind12(n, r, 260, 1500, .12))
def b_under12():
    """16 s: under it. Pebbles rolling, your own blood, and a war that has gone a long way off"""
    r = rng('b_under12'); n = N(16); return bed_(low11(n, r, 240, 1.2) + wide(n, r, cbp(120, 420, 1)) * clfo(n, (2, 3, 5), r, .4, 1)[:, None] * .4 + lots(n, r, lambda: lp(clack(N(.2), r.uniform(700, 1500), r, 0, .008, 9), 1300, 1), 90, (.04, .14)))
def b_beach12():
    """26 s: shingle: every wave takes a few thousand stones back with it"""
    r = rng('b_beach12'); n = N(26); return bed_(surf12(n, r, 4, 110, 1500, 1.1) + wind12(n, r, 180, 1100, .22) + low11(n, r, 130, .4))
def b_high12():
    """27 s: forty-eight meters up. It is only the sea that is making that noise, and the wind, and a great many drains"""
    r = rng('b_high12'); n = N(27); return bed_(wind12(n, r, 140, 900, .8) + wind12(n, r, 600, 2400, .12, (2, 5, 7)) + lp_(surf12(n, r, 5, 80, 500, .6)) + low11(n, r, 90, .8) + lots(n, r, lambda: clack(N(.6), 620, r, 0, .06, 20), 7, (.02, .06)))
def lp_(x): return cfilt(x, cbp(30, 420, 1))
def b_ridge12():
    """25 s: rock, and wind with nothing to stop it"""
    r = rng('b_ridge12'); n = N(25); return bed_(wind12(n, r, 160, 1300, .9, (1, 3, 5, 7)) + wind12(n, r, 900, 3800, .12, (2, 3, 7)) + low11(n, r, 90, .5))
def b_lee12():
    """24 s: behind the pump house. The same wind, going over"""
    r = rng('b_lee12'); n = N(24); return bed_(wind12(n, r, 90, 420, .8) + wind12(n, r, 800, 2200, .05, (2, 3, 7)) + low11(n, r, 80, .5) + lots(n, r, lambda: grains(N(.5), 9, r, .02, .3, (1800, 4200), .003, 1.) * .4, 9, (.1, .3)))
def b_cut12():
    """22 s: concrete on both sides, and behind it water going round a very hot thing"""
    r = rng('b_cut12'); n = N(22); return bed_(low11(n, r, 150, .9) + wide(n, r, cbp(180, 700, 1)) * clfo(n, (1, 2, 5), r, .7, 1)[:, None] * .5 + wind12(n, r, 700, 2400, .07) + st(hum_(n, 50, ((1, .10), (2, .08), (3, .03)), r)))
def b_lobby12():
    """20 s: clean air, moved very slowly by something that hopes it is not disturbing you"""
    r = rng('b_lobby12'); n = N(20); return bed_(wide(n, r, cbp(90, 600, 1)) * .5 + wide(n, r, cbp(2000, 6000, 1)) * .03 + st(hum_(n, 60, ((1, .10), (2, .07), (4, .02)), r)))
def gunshot(r, d): n = N(1.8); f = 2600 / (1 + 2.4 * d); return lp(bp(noise(n, r), 180, 2600, 1) * env(n, .002, .05 + .05 * d) + body(n, r, 70 + 40 * r.random(), .07) * 1.2 + bp(noise(n, r), 90, 700, 1) * env(n, .02, .35) * .4, f, 1)
def warbed(name, sec, bursts, booms, d, screams=0):
    r = rng(name); n = N(sec); o = np.zeros((n, 2))
    for _ in range(bursts):
        a, p, g, gap = int(r.integers(0, n)), r.uniform(-.95, .95), r.uniform(.2, .8), r.uniform(.08, .16)
        for k in range(int(r.integers(2, 9))): cadd(o, pan(gunshot(r, d), p), (a + N(k * gap * r.uniform(.95, 1.05))) % n, g)
    for _ in range(booms): m = N(3.); cadd(o, pan(lp(friedlander(m, .012, 1., .002) + body(m, r, 38, .2) * 2. + bp(noise(m, r), 60, 700, 1) * env(m, .03, .7) * .7, 1600 / (1 + d), 1), r.uniform(-.9, .9)), int(r.integers(0, n)), r.uniform(.5, 1.))
    return bed_(o + cconv(o, room12('beach')) * .25 + low11(n, r, 90, .12))
def w_near12(): return warbed('w_near12', 21, 18, 4, .15)
def w_far12(): return warbed('w_far12', 27, 13, 7, 1.9)
def w_gate12(): return warbed('w_gate12', 19, 30, 1, .1)
# ================================================================ mono loops
def fire12(): n = N(9); r = rng('fire12'); g = clfo(n, range(5, 40, 5), r, .5, 1); return norm(bp_(noise(n, r), 60, 420) * g * 1.8 + bp_(noise(n, r), 500, 2400) * g * .3 + fallmono(n, r, lambda: clack(N(.05), r.uniform(1400, 4200), r, 0, .003, 6), 16) * 1.4, .8)
def lamp12(): n = N(8); r = rng('lamp12'); return norm(hum_(n, 100, ((1, .5), (2, .6), (3, .5), (5, .3), (8, .15)), r) + bp_(noise(n, r), 900, 4200) * .2 * clfo(n, range(20, 90, 9), r, .3, 1) + hum_(n, 27, ((1, .3), (2, .3), (5, .2)), r), .8)
def hull12():
    """12 s: what you feel through your boots: seven hundred tons, thinking"""
    n = N(12); r = rng('hull12'); return norm(hum_(n, 27, ((1, .8), (2, .8), (3, .5), (4, .3), (6, .15)), r) * clfo(n, (2, 3), r, .65, 1) + hum_(n, 61, ((1, .25), (2, .15)), r) * clfo(n, (3, 5), r, .4, 1) + bp_(noise(n, r), 60, 320) * .5 * clfo(n, (2, 5), r, .5, 1), .8)
def terns12():
    """14 s: nineteen of them, in a coat, all with something to say about it"""
    n = N(14); r = rng('terns12'); o = np.zeros(n + N(1)); [o.__setitem__(slice(a, a + N(.5)), o[a:a + N(.5)] + tern_(N(.5), r, r.uniform(.5, .9)) * r.uniform(.2, .8)) for a in r.integers(0, n, 34)]; y = o[:n]; y[:N(1)] += o[n:]; return norm(y + bp_(noise(n, r), 900, 3000) * .03 * clfo(n, range(9, 40, 5), r, .2, 1), .8)
def tern_(n, r, g=1.):
    t = T(n); f0 = r.uniform(2700, 3500); f = f0 * (1 + .10 * np.sin(np.pi * np.clip(t / .16, 0, 1)) - .16 * np.clip(t / .22, 0, 1)); y = np.sin(2 * np.pi * np.cumsum(f) / SR + 1.6 * np.sin(2 * np.pi * r.uniform(95, 150) * t)); return bp(sat(y * 1.4 + noise(n, r) * .25, 1.5), 1800, 7800, 1) * np.clip(t / .008, 0, 1) * np.clip((r.uniform(.12, .24) - t) / .05, 0, 1) * g
def truck12(): n = N(8); r = rng('truck12'); p = clfo(n, (112,), r, .55, 1); return norm(hum_(n, 28, ((1, .5), (2, .9), (3, .7), (4, .5), (6, .35), (9, .2), (13, .1)), r) * p + bp_(noise(n, r), 120, 900) * .4 * p + bp_(noise(n, r), 900, 3000) * .06, .8)
def lean12():
    """9 s: a wall being asked, slowly and with great politeness, to lie down"""
    n = N(9); r = rng('lean12'); g = clfo(n, range(6, 50, 5), r, .25, 1); return norm(bp_(noise(n, r), 45, 220) * g * 2.6 + bp_(noise(n, r), 220, 1100) * g ** 3 * 1.3 + fallmono(n, r, lambda: clack(N(.08), r.uniform(300, 1300), r, 0, .012, 8), 22) * 1.1 + hum_(n, 71, ((1, .35), (1.49, .25), (2.31, .18)), r) * g ** 2, .8)
def motor12():
    """8 s: four very small motors, and a lever they were never meant for"""
    n = N(8); r = rng('motor12'); v = clfo(n, (3, 5, 7), r, .82, 1); return norm(hum_(n, 310, ((1, .7), (2, .5), (3, .35), (5, .15)), r) * v + hum_(n, 317, ((1, .4), (2, .3)), r) + bp_(noise(n, r), 900, 4200) * .12 * v, .8)
def oars12(): n = N(4.2 * 2); return b_seaish(n)
def b_seaish(n): r = rng('oars12'); return norm(bp_(noise(n, r), 140, 900) * clfo(n, (4, 5, 9), r, .4, 1) + fallmono(n, r, lambda: clack(N(.05), r.uniform(900, 2600), r, 0, .006, 6), 9) * .5, .8)
# ================================================================ the boat
def match12(i=0): r = rng('match12'); n = N(2.6); t = T(n); return fin12(scrape(n, 1800, 7000, r, .02, .10, 90) * .8 + bp(noise(n, r), 1200, 9000, 1) * env(n, .02, .16, .13) * 1.6 + bp(noise(n, r), 200, 1600, 1) * env(n, .08, .7, .2) * .5 * (.7 + .3 * np.sin(2 * np.pi * 11 * t)), .05, 'deck', fade=.5)
def candle12(i=0): r = rng('candle12'); n = N(1.8); return fin12(bp(noise(n, r), 1500, 6000, 1) * env(n, .04, .1, .02) * .6 + bp(noise(n, r), 120, 700, 1) * env(n, .15, .5, .1) * .7 + sum(clack(n, 2600, r, .3 + .17 * k, .003, 6) * .3 for k in range(4)), .04, 'deck', fade=.5)
def ladder12(i=0): r = rng('ladder12'); n = N(2.6); return fin12(sum((body(n, r, 120 + 20 * r.random(), .035, .05 + .34 * k) + clack(n, 420 + 60 * k, r, .05 + .34 * k, .02, 9) * .4 + rust(n, r, .1 + .34 * k, .14, (300, 900), (20, 40), .2)) * (.9 ** k) for k in range(6)) + cloth(n, r, .2, 1.4, .4), .2, 'hold', fade=.2)
def cell12(i=0): r = rng('cell12'); n = N(2.6); return fin12(clack(n, 1900, r, .05, .012, 8) + scrape(n, 900, 4200, r, .3, .14, 70) * .4 + clack(n, 1200, r, .9, .016, 9) * 1.1 + clack(n, 2300, r, 1.14, .008, 8) * .6 + servo(n, r, 420, 1.4, .8, .25, .4) * .4 + chime(n, 88, 1.7, .2) * .3, .10, 'hold', fade=.3)
def step12(kind, i):
    r = rng('step12', kind, i); n = N(.5)
    if kind == 'shingle': return fin12(grains(n, 60, r, .0, .14, (900, 4200), .004, 1.) * 1.1 + sum(clack(n, r.uniform(700, 1900), r, r.uniform(0, .12), .010, 9) * r.uniform(.2, .6) for _ in range(9)) + push(n, r, .0, .10, 180, 900, .3) * .6 + body(n, r, 82, .025) * .5, .04, 'ridge', fade=.1)
    if kind == 'rock': return fin12(clack(n, r.uniform(900, 1300), r, .004, .010, 6) * .7 + body(n, r, 105, .02) * .9 + grains(n, 16, r, .02, .12, (1800, 5200), .003, 1.) * .5 + scrape(n, 900, 3600, r, .02, .05, 60) * .3, .06, 'ridge', fade=.1)
    return fin12(plash(n, r, .003, .7, .05, 240, 2600) + push(n, r, .0, .26, 100, 700, .3) * 1.2 + drops(n, 6, r, .1, .25, .3), .04, 'deck', fade=.15)
# ================================================================ the sea, the beach
def head12(under, i=0):
    r = rng('head12', under); n = N(1.6); t = T(n)
    if under: return fin12(lp(plash(n, r, .0, 1., .09, 200, 3000) + push(n, r, .0, .5, 70, 500, .3) * 1.6, 3000, 1) * np.clip(1 - t / .4, .25, 1) + bp(noise(n, r), 120, 700, 1) * env(n, .05, .5) * (.6 + .4 * np.sin(2 * np.pi * 13 * t)), .03, 'hold', fade=.4)
    return fin12(plash(n, r, .0, 1., .08, 500, 5200) + drops(n, 20, r, .08, .8, .5) + bp(noise(n, r), 700, 3200, 1) * env(n, .10, .16, .25) * .7, .04, 'deck', fade=.3)      # and a breath
def boom_(n, r, at=0., f=40): return pad(np.concatenate([np.zeros(N(at)), friedlander(n, .012, 1.4, .002)]), n) * 1.4 + body(n, r, f, .24, at) * 2.4 + bp(noise(n, r), 60, 900, 1) * env(n, .02, .7, at) * .8
def lost12(i=0):
    """it is hit, there is a white light in it, and then the sea puts itself back"""
    r = rng('lost12'); n = N(8.5); y = boom_(n, r) + boom_(n, r, .22, 34) * .8 + bp(noise(n, r), 300, 3800, 1) * env(n, .01, .3) * .9 + sum(clack(n, r.uniform(260, 1100), r, r.uniform(.2, 2.6), .05, 9) * r.uniform(.2, .6) for _ in range(26)) + push(n, r, 1.4, 1.8, 80, 900, .4) * 1.4 + drops(n, 60, r, .9, 3., .8) + bp(noise(n, r), 120, 900, 1) * env(n, .6, 1.6, 2.4) * .5; return fin12(wideify(y, r), .25, 'beach', fade=1.6)
def wideify(y, r): d = N(.011); o = np.stack([y, np.concatenate([np.zeros(d), y[:-d]])], 1); return o * .9 + st(y) * .2
def wshot12(i): r = rng('wshot12', i); n = N(2.8); return fin12(friedlander(n, .004, 1.6, .0008) * 1.5 + bp(noise(n, r), 700, 7000, 1) * env(n, .0005, .03) + body(n, r, 58, .08) * 1.6 + bp(noise(n, r), 180, 1400, 1) * env(n, .01, .22) * .5 + pad(np.concatenate([np.zeros(N(.03)), plash(N(1.6), r, .0, .8, .07, 400, 5000)]), n) * .7 + drops(n, 14, r, .2, .8, .5), .35, 'beach', fade=.8)
def volley12(i):
    """the wall, at something its own size"""
    r = rng('volley12', i); n = N(6.); y = sum(boom_(n, r, .16 * k + r.uniform(0, .05), 36 + 4 * k) * (1 - .12 * k) for k in range(4)); return fin12(wideify(lp(y, 2600, 1), r), .5, 'beach', fade=1.6)
def struck12(i): r = rng('struck12', i); n = N(5.); return fin12(boom_(n, r, 0, 32) + modal(n, np.array([61, 97, 158, 243, 391, 640]) * (1 + .03 * i), [1.5, 1.2, .8, .5, .3, .15], [1, .7, .5, .35, .2, .1], r) * .9 + rust(n, r, .5, 1.6, (90, 600), (12, 30), .7) + sum(clack(n, r.uniform(500, 1800), r, r.uniform(.2, 2.), .04, 14) * r.uniform(.1, .4) for _ in range(14)), .12, 'high', fade=1.)
def lhit12(i): r = rng('lhit12', i); n = N(1.2); return fin12(modal(n, [430 + 40 * i, 910, 1630], [.12, .08, .05], [1, .6, .4], r) + clack(n, 1900, r, 0, .01, 7) * .8 + grains(n, 20, r, .02, .2, (3500, 9000), .004, 1.) * .5, .2, 'beach', fade=.3)
def lout12(i): r = rng('lout12', i); n = N(4.2); return fin12(friedlander(n, .003, 1.2, .0006) + grains(n, 260, r, .0, 1.1, (2600, 9500), .010, 1.) * 1.2 + zap(n, r, .02, .5, 1100) * .8 + lp(servo(n, r, 300, .1, 1.4, .02, .4), 1800, 1) * .4 + body(n, r, 70, .1) + sum(clack(n, r.uniform(1500, 4500), r, r.uniform(1., 2.6), .02, 12) * .3 for _ in range(12)), .3, 'beach', fade=1.)
def cable12(i=0): r = rng('cable12'); n = N(4.); return fin12(scrape(n, 500, 3400, r, .0, .4, 50) * .7 + clack(n, 700, r, .5, .04, 12) * 1.2 + zap(n, r, .52, .7, 1300) * 1.6 + friedlander(n, .003, .8, .001) * .3 + sum(clack(n, 380, r, 1.2 + .3 * k, .08, 13) * (.9 - .2 * k) + body(n, r, 60, .08, 1.2 + .3 * k) for k in range(3)), .3, 'beach', fade=.8)
def oar12(i): r = rng('oar12', i); n = N(1.9); return fin12(rust(n, r, .0, .5, (260, 900), (14, 30), .45) + body(n, r, 140, .03, .02) * .5 + plash(n, r, .28, .7, .08, 240, 2600) + push(n, r, .3, .5, 110, 900, .3) * .7 + drops(n, 14, r, .9, .6, .5) + (clack(n, 500, r, .95, .03, 9) * .5 if i % 3 == 2 else 0), .05, 'deck', fade=.3)
def boatin12(i=0): r = rng('boatin12'); n = N(2.8); return fin12(slap_(n, r, .0) + body(n, r, 110, .05, .3) + clack(n, 360, r, .3, .05, 9) * .6 + rust(n, r, .6, .8, (180, 700), (10, 24), .5) + slap_(n, r, 1.1) * .7 + cloth(n, r, .2, .8, .6), .06, 'deck', fade=.4)
def slap_(n, r, at): return plash(n, r, at + .01, .6, .06, 300, 2600) + push(n, r, at, .3, 90, 600, .3)
# ================================================================ the Titan
def lift12(i):
    """a foot the size of a house leaves the water, and takes care about it"""
    r = rng('lift12', i); n = N(3.2); return fin12(push(n, r, .0, 1.2, 60, 700, .5) * 1.4 + bp(noise(n, r), 500, 4200, 1) * env(n, .5, .9, .2) * .5 + drops(n, 90, r, .5, 2., .9) + groan6(n, r, 34, 46, .1, 1.6, 1.4, .05) * .9 + servo(n, r, 58, .1, 1.7, .3, .5) * .7, .12, 'high', fade=.8)
def stomp12(i):
    """and comes down. Then for most of a second there is nothing else"""
    r = rng('stomp12', i); n = N(5.6); t = T(n); y = body(n, r, 27 + i, .34) * 3.4 + body(n, r, 49, .16, .012) * 1.6 + push(n, r, .0, .8, 50, 900, .06) * 1.6 + plash(n, r, .02, 1., .24, 160, 2600) + bp(noise(n, r), 220, 2600, 1) * env(n, .35, 1.1, .25) * .7 + drops(n, 110, r, .9, 2.4, .9) + modal(n, [53, 88, 141, 236], [1.1, .8, .5, .3], [.8, .5, .3, .15], r) * .6 + rust(n, r, .7, 1.4, (70, 420), (8, 20), .5); return fin12(wideify(y, r), .22, 'beach', fade=1.4)
def lean_go12(i): r = rng('lean_go12', i); n = N(4.); return fin12(body(n, r, 33, .3) * 2.2 + scrape(n, 90, 900, r, .05, 1.4, 34) * 1.2 + groan6(n, r, 41, 58, .3, 2.6, 1.5, .06) + sum(clack(n, r.uniform(200, 700), r, r.uniform(.1, 2.6), .05, 10) * r.uniform(.2, .5) for _ in range(16)), .2, 'beach', fade=.9)
def crack12(i): r = rng('crack12', i); n = N(6.); return fin12(friedlander(n, .006, 1.4, .001) * 1.3 + body(n, r, 36, .3) * 2.6 + sum(friedlander_at(n, r.uniform(.05, 1.), .004, r.uniform(.2, .6)) for _ in range(7)) + bp(noise(n, r), 90, 1400, 1) * env(n, .02, .9) * .7 + rocks_(n, r, 40, .4, 3.), .3, 'beach', fade=1.4)
def friedlander_at(n, at, d, g): return pad(np.concatenate([np.zeros(N(at)), friedlander(n, d, 1.2, .001)]), n) * g
def rocks_(n, r, k, a, b): return sum((body(n, r, r.uniform(50, 160), r.uniform(.03, .09), x) + clack(n, r.uniform(240, 900), r, x, .04, 9) * .5) * r.uniform(.2, .9) for x in a + (b - a) * r.random(k) ** 1.6)
def wall12(i=0):
    """forty-four meters of wall, and the gate in it. It takes its time, and then it does not"""
    r = rng('wall12'); n = N(13.5); y = groan6(n, r, 30, 70, .0, 3., 2., .08) * 1.4 + bp(noise(n, r), 50, 600, 1) * env(n, 2.4, 2.2) * 1.6 + rocks_(n, r, 46, .2, 3.) + boom_(n, r, 3.0, 26) * 2.2 + boom_(n, r, 3.35, 31) * 1.8 + boom_(n, r, 4.1, 36) * 1.2 + modal(n, [44, 71, 118, 187, 296, 470], [3., 2.4, 1.8, 1.2, .7, .4], [1, .8, .6, .4, .25, .15], r, 3.4) * .9 + rocks_(n, r, 120, 3., 9.) * .8 + bp(noise(n, r), 120, 2600, 1) * env(n, .4, 2.4, 3.1) * .9 + push(n, r, 4.4, 2.4, 60, 900, .4) * 1.4 + drops(n, 160, r, 5., 5., .7); return fin12(wideify(y, r), .3, 'beach', fade=3.)
def moss12(i=0): r = rng('moss12'); n = N(3.6); return fin12(groan6(n, r, 38, 52, .0, 2.4, 1.4, .06) + push(n, r, .3, 1.8, 70, 500, .5) * .9 + servo(n, r, 64, .1, 2.2, .4, .5) * .6 + sum(clack(n, 240, r, 2.5 + .2 * k, .08, 12) * .5 for k in range(2)), .15, 'high', fade=.7)
def some12(i=0): r = rng('some12'); n = N(3.); return fin12(sum(servo(n, r, 88 - 16 * k, .0 + .3 * k, .5, .05, .5) for k in range(3)) + clack(n, 180, r, .9, .14, 14) + body(n, r, 40, .2, .9) * 1.2 + drops(n, 60, r, .3, 2.4, .8), .15, 'high', fade=.6)      # it has stopped, all of it, over somebody's head
def clear12(i=0): r = rng('clear12'); n = N(1.8); return fin12(servo(n, r, 62, .0, .9, .3, .5) + clack(n, 220, r, .06, .08, 12) + push(n, r, .1, .9, 70, 500, .4) * .5, .12, 'high', fade=.5)
def many(n, r, k, a, b, g=1.): y = np.zeros(n); return sum((pad(np.concatenate([np.zeros(N(x)), tern_(N(.4), r)]), n) * r.uniform(.3, .9) for x in r.uniform(a, b, k)), y) * g
def flap(n, r, at, k, rate=9., g=1.): return sum(bp(noise(n, r), 500, 3600, 1) * env(n, .012, .03, at + j / rate * r.uniform(.92, 1.08)) * g * (.9 ** j) for j in range(k))
def ttake12(i): r = rng('ttake12', i); n = N(2.4); return fin12(cloth(n, r, .0, .8, .9) + many(n, r, 7, .05, 1.8, .8) + flap(n, r, .1, 5, 14, .5) + grains(n, 40, r, .1, .7, (1500, 5200), .003, 1.) * .3, .05, 'high', fade=.4)
def tbite12(i=0): r = rng('tbite12'); n = N(1.4); return fin12(many(n, r, 3, .0, .2, 1.2) + clack(n, 2400, r, .16, .004, 6) + flap(n, r, .2, 6, 15, .8) + cloth(n, r, .1, .3, .8), .04, 'high', fade=.3)
def tslide12(i=0): r = rng('tslide12'); n = N(2.8); return fin12(cloth(n, r, .0, 1.1, 1.3) + scrape(n, 500, 2800, r, .0, .9, 44) * .5 + many(n, r, 22, .05, 2.2, .9) + flap(n, r, .3, 12, 11, .5), .05, 'high', fade=.4)
def tfly12(i=0):
    """she drops, and then she does not"""
    r = rng('tfly12'); n = N(6.); g = np.exp(-T(n) / 2.4); return fin12(many(n, r, 1, .0, .02, 1.) + flap(n, r, .25, 4, 13, .9) + flap(n, r, 1., 20, 6.5, .8) + sum(pad(np.concatenate([np.zeros(N(x)), tern_(N(.4), r)]), n) for x in (1.5, 2.4, 2.62, 3.9)) * g, .08, 'high', fade=1.4)
# ================================================================ up the ridge
def tinask12(i): r = rng('tinask12', i); n = N(1.6); return fin12(chime(n, 69, .0, .22) * .6 + chime(n, 74, .26, .4) * .55 + servo(n, r, 200, .0, .5, .15, .5) * .2, .1, 'ridge', fade=.5)
def tinsit12(i): r = rng('tinsit12', i); n = N(2.4); return fin12(servo(n, r, 210, .0, .9, .02, .5) * .5 + body(n, r, 76, .06, .8) * 1.4 + clack(n, 420, r, .8, .05, 12) * .7 + clack(n, 700, r, 1.02, .03, 11) * .5 + chime(n, 74, 1.1, .3) * .4 + chime(n, 69, 1.34, .5) * .4 + grains(n, 24, r, .8, .3, (1600, 4800), .003, 1.) * .4, .1, 'ridge', fade=.6)
def tinno12(i=0): r = rng('tinno12'); n = N(1.5); return fin12(chime(n, 74, .0, .2) * .5 + chime(n, 75, .22, .5) * .6 + servo(n, r, 340, .3, .5, .2, .5) * .4 + clack(n, 1200, r, .8, .014, 9) * .8, .1, 'ridge', fade=.4)
def tindn12(i=0): r = rng('tindn12'); n = N(3.); return fin12(pad(m_fall(1), n) + sum(clack(n, 500 + 90 * k, r, .8 + .3 * k, .05, 13) * .4 for k in range(3)), .12, 'ridge', fade=.4)
def tinup12(i=0): r = rng('tinup12'); n = N(2.6); return fin12(servo(n, r, 130, .0, 1.5, .4, .6) * .7 + scrape(n, 400, 2400, r, .1, .5, 40) * .5 + sum(clack(n, 520, r, .5 + .5 * k, .05, 13) * .6 + body(n, r, 84, .05, .5 + .5 * k) for k in range(3)), .1, 'ridge', fade=.4)
def rifle12(i): r = rng('rifle12', i); n = N(1.6); return fin12(friedlander(n, .0018, 1.2, .0006) * 1.3 + bp(noise(n, r), 700, 7000, 1) * env(n, .0004, .02) + body(n, r, 96, .035) + bp(noise(n, r), 200, 1600, 1) * env(n, .006, .12) * .4, .3, 'ridge', fade=.5)
def crossed12(i): r = rng('crossed12', i); n = N(1.2); return fin12(modal(n, [510, 1180, 2140], [.09, .06, .03], [1, .7, .4], r) + clack(n, 1500, r, 0, .012, 8) + zap(n, r, .02, .16, 2000) * .5, .15, 'ridge', fade=.3)
# ================================================================ sixteen inches
def panel12(i=0): r = rng('panel12'); n = N(2.8); return fin12(sum(clack(n, 1700, r, .02 + .12 * k, .01, 8) * .5 for k in range(3)) + rust(n, r, .4, .5, (400, 1500), (24, 50), .9) + modal(n, [212, 347, 588, 930], [.5, .35, .2, .1], [1, .7, .4, .2], r, 1.) + scrape(n, 600, 3600, r, 1.2, .4, 50) * .5 + bp(noise(n, r), 120, 900, 1) * env(n, .2, .8, .9) * .5, .25, 'cut', fade=.5)
def ductin12(i=0): r = rng('ductin12'); n = N(9.); t = T(n); g = np.exp(-t / 3.4); y = (servo(n, r, 330, .1, 7., .2, .3) * .4 + sum(clack(n, r.uniform(700, 1300), r, x, .02, 10) * r.uniform(.2, .5) for x in np.arange(.4, 8., .46) + r.uniform(-.1, .1, 17)) + scrape(n, 900, 3200, r, .3, 5., 12) * .15) * g; return fin12(y + bp(y, 260, 900, 1) * (1 - g) * 2.4, .5, 'cut', fade=1.6)
def mdie12(i=0): r = rng('mdie12'); n = N(3.4); t = T(n); f = 310 * np.exp(-t / 1.3); y = sat(np.sin(2 * np.pi * np.cumsum(f) / SR) + .5 * np.sin(4 * np.pi * np.cumsum(f) / SR), 1.4) * np.clip(1 - t / 2.4, 0, 1); return fin12(y * .8 + zap(n, r, .0, .4, 2600) + sum(zap(n, r, x, .06, 1700) for x in (.7, 1.0, 1.7)) * .7 + clack(n, 1400, r, 2.3, .02, 10) * .6, .4, 'cut', fade=.7)
def dsea12(i=0):
    """it comes back down the pipe"""
    r = rng('dsea12'); n = N(8.); y = bp(noise(n, r), 50, 420, 1) * env(n, 1.5, .8) * 1.8 + modal(n, [57, 89, 143, 231], [1.6, 1.2, .8, .4], [1, .8, .5, .3], r, 1.5) * 1.2 + boom_(n, r, 1.5, 38) * 1.3 + bp(noise(n, r), 160, 4200, 1) * env(n, .06, 1.5, 1.5) * 1.5 + plash(n, r, 1.6, 1., .4, 200, 4200) + drops(n, 120, r, 2.4, 4.6, .9) + bp(noise(n, r), 300, 1800, 1) * env(n, .8, 1.8, 3.) * .4; return fin12(wideify(y, r), .3, 'cut', fade=2.)
def door12(i=0):
    """a door that opens because it would rather that than cook. 9 s"""
    r = rng('door12'); n = N(9.5); return fin12(clack(n, 170, r, .0, .2, 16) * 1.3 + body(n, r, 42, .2) * 2. + bp(noise(n, r), 300, 3800, 1) * env(n, .5, 1.6, .2) * .6 + groan6(n, r, 48, 66, .7, 6.2, 1.5, .05) * 1.2 + scrape(n, 80, 700, r, .7, 6., 26) * 1.1 + bp(noise(n, r), 90, 900, 1) * env(n, 1.4, 3., 1.) * .7 + clack(n, 140, r, 7.4, .3, 16) * 1.4 + body(n, r, 38, .26, 7.4) * 2.2, .3, 'cut', fade=1.4)
def wool12(i=0): r = rng('wool12'); n = N(3.4); return fin12(slap_(n, r, .1) * .7 + drops(n, 26, r, .5, 2.4, .7) + push(n, r, 1.3, .9, 90, 500, .4) * .4, .3, 'cut', fade=.8)
def blink12(i): r = rng('blink12', i); n = N(.7); return fin12(chime(n, 90 - 2 * (i % 2), .0, .14) * .5 + clack(n, 2600, r, .0, .004, 7) * .3, .2, 'cut', fade=.3)
# ================================================================ no sound at all
def hush12(i=0):
    """7 s: everything there is, drawn back through a white wall"""
    r = rng('hush12'); n = N(7.5); o = np.stack([bp(noise(n, r), 60, 2400, 1) for _ in 'ab'], 1) * (np.exp(-T(n) / 1.7) * np.clip(T(n) / .25, 0, 1))[:, None]; o = np.stack([lp(o[:, c], 1500, 1) for c in (0, 1)], 1); return finish(norm(o + st(body(n, r, 41, .5) * .8)), 3.) * .8
def tail12(gun, kind, i=0): src = (carbine if gun == 'c' else shotgun)(i); L = dict(deck=.9, beach=3., ridge=2.1, cut=1.9, lobby=2.4)[kind] * (1.1 if gun == 's' else 1); n = N(L); y = pad(conv(pad(src, n), room12(kind, 7 + i)).mean(1), n); return finish(norm(clip(norm(y, 1.05))), min(1.2, L * .5)) * .95
