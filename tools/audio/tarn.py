"""What chapter 7 is made of: snow, a house with nobody in it, a cellar full of paper and glass, a hut on a hill, and one machine that is trying not to be heard. Same tools as every chapter; the machine's own noises are chapter 3's (stalk3).
Rule: it is a quiet place, so a sound here is never only decoration. If something creaks, something moved."""
from foundry import *
from city import *
R7 = {}; C7DIR = V1.VDIR + '/c7'
def room7(kind, seed=0):
    """moor: snow eats everything, one hill far off. house: plaster, boards, a long passage. vault: concrete, and shelves that break it up. hut: a wooden box two metres high"""
    if (kind, seed) in R7: return R7[kind, seed]
    o = []
    for c in range(2):
        r = rng('tarn-ir', kind, seed, c); j = lambda a: a * r.uniform(.92, 1.08)
        if kind == 'moor': y = .035 * diffuse(1.8, (.9, .8, .5, .25, .12, .06, .04), r, .3) + taps(1.8, [(j(.009), .30, 1500), (j(.74), .10, 700), (j(1.2), .06, 500)], r)
        if kind == 'house': y = .34 * diffuse(.9, (.55, .6, .55, .45, .35, .22, .12), r, .006) + taps(.9, [(j(.008), .6, 4200), (j(.017), .44, 3400), (j(.034), .3, 2500), (j(.058), .18, 1800)], r)
        if kind == 'vault': y = .46 * diffuse(2.4, (1.9, 2., 1.7, 1.2, .8, .45, .2), r, .01) + taps(2.4, [(j(.007), .5, 4600), (j(.016), .4, 3600), (j(.052), .3, 2600), (j(.13), .2, 1700)], r)
        if kind == 'hut': y = .22 * diffuse(.4, (.22, .2, .16, .12, .1, .06, .04), r, .003) + taps(.4, [(j(.005), .6, 4400), (j(.011), .44, 3300), (j(.019), .3, 2400)], r)
        o.append(finish(hp(y, 45), .1))
    y = np.stack(o, 1); R7[kind, seed] = y / np.sqrt((y ** 2).sum(0).mean()); return R7[kind, seed]
def fin7(x, g=.08, kind='house', pk=.92, fade=.05, drive=1.1): w = conv(x, room7(kind))[:len(x)]; return finish(norm(clip(norm(x + (w.mean(1) if x.ndim == 1 else w) * g, drive))), fade) * pk
def packed(n, r, at, dur, g=1., lo=1):
    """snow under a weight. It is not a hiss: thousands of grains giving way one after the other, faster and then slower, and a low squeak when it is cold enough"""
    y = np.zeros(n); u = r.beta(1.6, 2.4, 230) * dur + at
    for a in u: i = int(a * SR); m = r.integers(60, 420); (i + m < n) and y.__setitem__(slice(i, i + m), y[i:i + m] + r.standard_normal(m) * np.exp(-np.arange(m) / (m * .22)) * r.uniform(.15, 1.) ** 2)
    t = T(n); e = np.sin(np.pi * np.clip((t - at) / dur, 0, 1)) ** .8; f = np.cumsum(r.uniform(330, 460) * (1 + .10 * lp(r.standard_normal(n), 16, 1) * 12)) / SR
    return (bp(y, 420 * lo, 5200 * lo, 1) * 2.2 + bp(noise(n, r), 260 * lo, 2100 * lo, 1) * e * .55 + sat(np.sin(2 * np.pi * f), 2.2) * e ** 3 * bp(np.abs(noise(n, r)), 20, 90, 1) * .5) * g
def step7(i):
    """heel, then the ball of the foot, and what falls back into the hole"""
    r = rng('step7', i); n = N(.62); y = packed(n, r, .0, .17, 1.) + packed(n, r, r.uniform(.12, .15), .19, .75) + body(n, r, r.uniform(62, 78), .035, .012) * .7 + bp(noise(n, r), 2600, 8000, 1) * env(n, .05, .06, .30) * .10; return fin7(comp(y, -17, 2.4, .003, .06), .03, 'moor', fade=.12)
def land7(i): r = rng('land7', i); n = N(.9); y = packed(n, r, .0, .3, 1.5, .8) + body(n, r, 56, .07, .004) * 2. + cloth(n, r, .02, .28, .8); return fin7(y, .03, 'moor', fade=.2)
def foot7(i):
    """its foot in the same snow. Longer, lighter, and it is put down with more care than you take"""
    r = rng('foot7', i); n = N(.8); y = packed(n, r, .02, .34, .8, 1.25) + clack(n, r.uniform(1900, 2500), r, .30, .008, 6) * .16 + packed(n, r, .34, .12, .35, 1.4); return fin7(y, .05, 'moor', fade=.15)
def shed7(i=0): r = rng('shed7', i); n = N(1.8); t = T(n); y = bp(noise(n, r), 300, 2600, 1) * np.clip(t / .3, 0, 1) * np.exp(-np.maximum(0, t - .35) / .16) * .5 + packed(n, r, .5, .3, .9, .7) + body(n, r, 58, .05, .55) * 1.1; return fin7(y, .05, 'moor', fade=.4)      # a branch or a roof lets go of what it was holding
# ---------------------------------------------------------------- beds
def gust(n, r, f0, f1, cyc=(1, 2, 3, 5), depth=.8, q=.18):
    """wind with a pitch: a narrow band that wanders with its own strength"""
    g = clfo(n, cyc, r, 1 - depth, 1); o = np.zeros((n, 2)); X = noise(n, r); K = 6
    for k in range(K): f = f0 * (f1 / f0) ** (k / (K - 1)); a = np.clip(1 - np.abs(g * (K - 1) - k), 0, 1); o += pan(cfilt(X, cbp(f * (1 - q), f * (1 + q), 2)) * a * g, .5 * np.sin(k * 2.1))
    return o * 3
def b_moor():
    """26 s: snow falling on snow. There is almost nothing in it, and it is cold"""
    n = N(26); r = rng('b moor'); g = clfo(n, (1, 2, 3, 5), r, .25, 1)[:, None]; o = wide(n, r, cbp(50, 210, 1)) * g * .5 + wide(n, r, cbp(260, 900, 1)) * g ** 1.7 * .30 + wide(n, r, cbp(3800, 9500, 1)) * (.25 + .75 * g ** 2) * .045 + gust(n, r, 340, 620, (1, 2, 3), .8, .10) * .06; return norm(o, .8)
def b_gale():
    """29 s: the whole sky going past at once. Three voices in it, and none of them means it"""
    n = N(29); r = rng('b gale'); g = clfo(n, (1, 2, 3, 5, 8), r, .42, 1)[:, None]; o = wide(n, r, cbp(36, 180, 1)) * g * 1.0 + wide(n, r, cbp(220, 1100, 1)) * g ** 1.5 * .62 + wide(n, r, cbp(1800, 7000, 1)) * g ** 2 * .16 + gust(n, r, 210, 470, (2, 3, 5), .7, .11) * .42 + gust(n, r, 520, 1150, (1, 3, 7), .8, .08) * .16
    for _ in range(26): m = N(r.uniform(.3, .9)); cadd(o, pan(bp(noise(m, r), 2500, 9000, 1) * np.sin(np.pi * np.arange(m) / m) ** 2, r.uniform(-1, 1)), r.integers(n), r.uniform(.05, .16))      # ice, thrown
    return norm(comp(o, -14, 2, .05, .4), .8)
def b_house():
    """27 s: a wooden house in the wind, heard from the passage. The boards take it in turns"""
    n = N(27); r = rng('b house'); g = clfo(n, (1, 2, 3, 5), r, .3, 1)[:, None]; o = wide(n, r, cbp(40, 160, 1)) * g * .8 + wide(n, r, cbp(170, 420, 1)) * g ** 2 * .22 + gust(n, r, 190, 330, (1, 2, 3), .85, .07) * .11
    for k in range(6): cadd(o, pan(creak(k % 3, 160 + 40 * (k % 2), 520, 1.4), r.uniform(-.9, .9)), N(1.8 + 4.3 * k + r.uniform(0, 1.6)), r.uniform(.02, .055))
    for k in range(11): cadd(o, pan(clack(N(.3), r.uniform(260, 700), r, 0, .02, 7), r.uniform(-.9, .9)), r.integers(n), r.uniform(.01, .035))
    return norm(o + cconv(o, room7('house')) * .10, .8)
def b_power():
    """11 s: somebody pays the bill here: a fridge, a transformer, and thirty lamps"""
    n = N(11); r = rng('b power'); t = T(n); o = st(sum(a * np.sin(2 * np.pi * np.round(f * 11) / 11 * t + r.uniform(0, 6)) for f, a in ((60, .5), (120, .40), (180, .12), (240, .10), (360, .05), (47, .26), (94, .10)))) * (.9 + .1 * clfo(n, (1, 2, 3), r, 0, 1))[:, None]; return norm(o + wide(n, r, cbp(400, 2200, 1)) * .05, .8)
def b_vault():
    """25 s: under the house. One fan a long way off, and eleven million sheets of glass keeping still"""
    n = N(25); r = rng('b vault'); t = T(n); o = wide(n, r, cbp(34, 110, 1)) * .8 + wide(n, r, cbp(180, 520, 1)) * clfo(n, (1, 2, 3), r, .6, 1)[:, None] * .14 + st(np.sin(2 * np.pi * 58.4 * t) * .12 + np.sin(2 * np.pi * 87.6 * t) * .05) * clfo(n, (2, 3), r, .5, 1)[:, None]; w = np.zeros_like(o)
    for k in range(16): f = r.uniform(2600, 6800); cadd(w, pan(modal(N(.5), [f, f * 1.47], [.06, .03], [1, .4], r, 0, .0003), r.uniform(-1, 1)), r.integers(n), r.uniform(.008, .035))
    for k in range(3): cadd(w, pan(creak(k, 50, 150, 2.), r.uniform(-.8, .8)), N(4 + 8 * k), .05)
    return norm(o + w + cconv(w, room7('vault')) * .7, .8)
def b_hut():
    """22 s: the same gale from inside a box of planks, and the wires of the mast singing outside"""
    n = N(22); r = rng('b hut'); o = np.zeros((n, 2)); x = b_gale()[:n] if N(29) >= n else b_gale(); e = np.minimum(1, np.minimum(np.arange(n), n - np.arange(n)) / N(1.))[:, None]; x = x * e + np.roll(x, n // 2, 0) * np.sqrt(np.clip(1 - e ** 2, 0, 1)); o = cfilt(x, lambda f: 1 / np.sqrt(1 + (f / 330) ** 4)) * 1.2 + cfilt(x, cbp(900, 2600, 1)) * .10
    for k in range(20): cadd(o, pan(clack(N(.25), r.uniform(180, 420), r, 0, .03, 8), r.uniform(-1, 1)), r.integers(n), r.uniform(.03, .10))
    for k in range(4): cadd(o, pan(creak(k % 3, 150, 460, 1.3), r.uniform(-.8, .8)), N(1.5 + 5 * k), .06)
    return norm(o, .8)
def b_thaw():
    """24 s: the morning. The wind has gone, and you can hear how far away everything is. Something drips"""
    n = N(24); r = rng('b thaw'); g = clfo(n, (1, 2, 3), r, .5, 1)[:, None]; o = wide(n, r, cbp(50, 170, 1)) * g * .30 + wide(n, r, cbp(260, 800, 1)) * g ** 2 * .10
    for k in range(17): cadd(o, pan(lp(drip(k % 6), 5200, 1), r.uniform(-.9, .9)), r.integers(n), r.uniform(.03, .13))
    for a, k, i, p, v in ((3.1, 'raven', 0, -.7, .05), (12.4, 'chickadee', 1, .6, .035), (13.6, 'chickadee', 1, .55, .028), (19.4, 'raven', 1, .8, .03)): cadd(o, pan(lp(bird4(k, i), 3600, 1), p), N(a), v)
    cadd(o, pan(lp(shed7(2), 1500, 1), -.4), N(8.2), .16); return norm(o, .8)
# ---------------------------------------------------------------- loops that stand somewhere
def wheel_run():
    """loop, 9 s: a small water turbine, content"""
    n = N(9); r = rng('wheel run'); t = T(n); y = sum(a * np.sin(2 * np.pi * np.round(f * 9) / 9 * t + .5 * np.sin(2 * np.pi * 3 * t)) for f, a in ((49, .5), (98, .4), (147, .2), (294, .12), (588, .05))) + cfilt(noise(n, r), cbp(200, 1500, 1)) * (.7 + .3 * np.sin(2 * np.pi * 49 / 9 * np.round(9) * t)) * .7
    for _ in range(160): m = N(.09); cadd(y, bubbles(m, 1, r, .001, .008, (300, 1500), 1., (.006, .02)), r.integers(n), r.uniform(.05, .22))
    return norm(y, .8)
def wires():
    """loop, 13 s: four steel ropes and a mast. They have been holding one chord for sixteen years"""
    n = N(13); r = rng('wires'); y = np.zeros(n)
    for f in (92.5, 138.6, 185.4, 277.8, 415., 623.): f = np.round(f * 13) / 13; y += np.sin(2 * np.pi * f * T(n) + .8 * np.sin(2 * np.pi * np.round(5.1 * 13) / 13 * T(n)) + r.uniform(0, 6)) * clfo(n, (1, 2, 3, 5), r, 0, 1) ** 2.2 * (92 / f) ** .5
    return norm(y + cfilt(noise(n, r), cbp(300, 900, 1)) * clfo(n, (1, 2, 5), r, .2, 1) * .3, .8)
def lamp7():
    """loop, 5 s: a fluorescent tube that has been asked to come on"""
    n = N(5); r = rng('lamp7'); t = T(n); return norm(sum(a * np.sign(np.sin(2 * np.pi * f * t)) if k == 0 else a * np.sin(2 * np.pi * f * t + r.uniform(0, 6)) for k, (f, a) in enumerate(((120, .06), (120, .4), (240, .3), (360, .22), (480, .12), (720, .08), (1080, .05)))) + cfilt(noise(n, r), cbp(4000, 9000, 1)) * .05, .8)
def hiss7():
    """loop, 8 s: the inside of a pair of headphones with nobody at the other end"""
    n = N(8); r = rng('hiss7'); y = cfilt(noise(n, r), cbp(500, 3800, 1)) * clfo(n, (2, 3, 7, 11), r, .7, 1) + np.sin(2 * np.pi * 1003 * T(n)) * clfo(n, (1, 2, 5), r, 0, 1) ** 4 * .05
    for _ in range(38): m = N(.02); cadd(y, noise(m, r) * np.exp(-np.arange(m) / 90), r.integers(n), r.uniform(.3, 1.4))
    return norm(y, .8)
def guest7():
    """loop, 10 s: what it sounds like when it is not hiding: a purr with a breath in it that it does not need, a fourth, very soft"""
    n = N(10); r = rng('guest7'); t = T(n); b = .5 + .5 * np.sin(2 * np.pi * .3 * t - 1.2); y = sum(a * np.sin(2 * np.pi * np.round(f * 10) / 10 * t + r.uniform(0, 6)) for f, a in ((87.3, .5), (116.5, .3), (174.6, .22), (233.1, .12), (466.2, .05))) * (.55 + .45 * b) + cfilt(noise(n, r), cbp(500, 1900, 1)) * b ** 2 * .16 + np.sin(2 * np.pi * 27 * t) * cfilt(noise(n, r), cbp(80, 300, 1)) * .3; return norm(y, .8)
def brew():
    """loop, 7 s: coffee, making itself"""
    n = N(7); r = rng('brew'); y = cfilt(noise(n, r), cbp(1500, 6000, 1)) * clfo(n, (3, 5, 8), r, .1, 1) ** 2 * .35 + cfilt(noise(n, r), cbp(120, 500, 1)) * .10
    for _ in range(90): m = N(.12); cadd(y, bubbles(m, 2, r, .001, .03, (260, 1100), 1., (.008, .03)), r.integers(n), r.uniform(.1, .5))
    return norm(y, .8)
# ---------------------------------------------------------------- the hands
def brush7(i): r = rng('brush7', i); n = N(1.5); t = T(n); e = sum(np.exp(-((t - a) / .10) ** 2) for a in (.18, .52, .84)); y = bp(noise(n, r), 900, 5200, 1) * e * .8 + sum(packed(n, r, a, .18, .5, 1.2) for a in (.1, .44, .76)) + cloth(n, r, .02, 1., .5) + scrape(n, 1400, 5200, r, .92, .22, 60) * .35; return fin7(y, .03, 'moor', fade=.25)
def ice7(i): r = rng('ice7', i); n = N(1.7); y = body(n, r, 92, .05) * 1.6 + clack(n, r.uniform(420, 560), r, .0, .05, 12) * 1.1 + glass(n, [r.uniform(1500, 6200) for _ in range(16)], r, .004, .10, .9) + sum(clack(n, r.uniform(1300, 3600), r, a, .012, 7) * r.uniform(.15, .5) for a in .06 + r.exponential(.16, 13) if a < 1.5) + (modal(n, [310, 742, 1290], [.4, .3, .2], [.4, .3, .2], r, .03) if i == 2 else 0); return fin7(y, .08, 'moor', fade=.3)
def wheel7(i=0): r = rng('wheel7'); n = N(5.4); t = T(n); y = rust(n, r, .0, .6, (260, 1100), g=1.) + rust(n, r, .75, .6, (260, 1200), g=1.) + rust(n, r, 1.5, .5, (280, 1300), g=.8) + clack(n, 190, r, 2., .12, 13) + bp(noise(n, r), 180, 2600, 1) * np.clip((t - 1.4) / 1.8, 0, 1) ** 2 * .7 + sum(a * np.sin(2 * np.pi * np.cumsum(f * np.clip((t - 1.8) / 2.6, .02, 1) ** .7) / SR) * np.clip((t - 1.8) / 1.5, 0, 1) for f, a in ((49, .8), (98, .5), (294, .14), (588, .06))); return fin7(y * np.clip((5.4 - t) / .9, 0, 1), .14, 'hut', fade=.6)
def lit7(i=0): r = rng('lit7'); n = N(3.); t = T(n); y = body(n, r, 118, .03) * .9 + clack(n, 620, r, .0, .03, 10) * .6 + sum((clack(n, r.uniform(2300, 4200), r, a, .008, 6) * .5 + bp(noise(n, r), 3000, 9000, 1) * env(n, .001, .03, a) * .3) * g for a, g in ((.12, 1), (.31, .7), (.44, .9), (.72, .6), (1.05, .7), (1.5, .4))) + np.sin(2 * np.pi * 120 * t) * np.clip(t / .5, 0, 1) * np.clip((3 - t) / 1.6, 0, 1) * .16; return fin7(y, .12, fade=.4)
def sag7(i=0):
    """the house running down: the fridge sighs, the lamps go brown, and then the wind is the loudest thing there is"""
    r = rng('sag7'); n = N(4.6); t = T(n); f = 120 * np.exp(-np.maximum(0, t - .2) / 1.3) + 14; y = (np.sin(2 * np.pi * np.cumsum(f) / SR) + .5 * np.sin(4 * np.pi * np.cumsum(f) / SR) + .25 * np.sin(8 * np.pi * np.cumsum(f) / SR)) * env(n, .01, 1.1, .02) * .8 + sum(clack(n, r.uniform(1800, 3600), r, a, .008, 6) * .35 for a in (.05, .22, .3, .61, .9)) + rust(n, r, .5, 1.4, (90, 420), g=.35) + body(n, r, 74, .07, 1.9) * 1. + clack(n, 240, r, 1.9, .08, 11) * .45; return fin7(y, .12, fade=.8)
def say7(i): r = rng('say7', i); n = N(.55); t = T(n); y = clack(n, 900, r, .0, .008, 7) * .8 + body(n, r, 140, .02) * .5 + bp(noise(n, r), 500, 4200, 1) * np.clip(t / .03, 0, 1) * np.clip((.5 - t) / .3, 0, 1) * .5 + np.sin(2 * np.pi * 120 * t) * np.clip((.5 - t) / .4, 0, 1) * .12; return fin7(y, .1, fade=.1)      # a loudspeaker draws breath
def roll7(i=0): r = rng('roll7', i); n = N(4.); t = T(n); m = np.clip(t / .5, 0, 1) * np.clip((2.7 - t) / .2, 0, 1); y = bp(noise(n, r), 50, 420, 1) * m * 1.7 + rust(n, r, .0, 2.5, (120, 620), (10, 26), .9) + sum(clack(n, 300 + 40 * (k % 3), r, .24 + .2 * k, .03, 9) * .3 for k in range(12)) + sum(glass(n, [r.uniform(2400, 7000) for _ in range(4)], r, a, .05, .10) for a in r.uniform(.1, 2.9, 22)) + body(n, r, 48, .12, 2.66) * 2.4 + clack(n, 150, r, 2.66, .16, 15) * 1.2; return fin7(y, .16, 'vault', fade=.7)
def row7(on, i): r = rng('row7', on, i); n = N(1.6 if on else 1.1); y = clack(n, 540, r, .0, .03, 11) + body(n, r, 130, .03) * .9 + (sum((clack(n, r.uniform(2600, 4600), r, a, .007, 6) + bp(noise(n, r), 3500, 9500, 1) * env(n, .001, .02, a) * .5) * g for a, g in ((.10, .6), (.21, .5), (.27, .7), (.46, .5), (.52, .6), (.8, .35))) if on else modal(n, [3100, 4700], [.12, .07], [.12, .08], r, .02)); return fin7(y, .2, 'vault', fade=.3)
def dig7(i): r = rng('dig7', i); n = N(1.4); y = scrape(n, 700, 4600, r, .0, .22, 90) * .7 + packed(n, r, .02, .3, 1.1, .9) + body(n, r, 88, .03, .05) * .8 + bp(noise(n, r), 700, 3800, 1) * env(n, .06, .09, .52) * .5 + packed(n, r, .82, .26, .55, .8) + cloth(n, r, .3, .5, .6); return fin7(y, .03, 'moor', fade=.3)
def shards7(i=0): r = rng('shards7'); n = N(2.8); y = sum((clack(n, r.uniform(900, 3400), r, a, r.uniform(.008, .03), 8) + (glass(n, [r.uniform(2200, 6000) for _ in range(3)], r, a, .04, .2) if k % 3 == 0 else 0)) * r.uniform(.2, .8) for k, a in enumerate(np.sort(r.uniform(.05, 2.2, 21)))) + cloth(n, r, .0, .8, .5) + scrape(n, 600, 3600, r, 1.2, .4, 40) * .4; return fin7(y, .1, 'hut', fade=.4)
def cans7(i=0): r = rng('cans7'); n = N(1.6); y = cloth(n, r, .0, .5, .8) + clack(n, 1300, r, .3, .014, 7) * .5 + clack(n, 700, r, .62, .02, 8) * .5 + lp(noise(n, r), 700) * np.clip((T(n) - .6) / .2, 0, 1) * np.clip((1.5 - T(n)) / .5, 0, 1) * .8; return fin7(y, .02, 'hut', fade=.3)
def plug7(i=0): r = rng('plug7'); n = N(.8); return fin7(clack(n, 760, r, .0, .025, 10) + body(n, r, 160, .025) + zap(n, r, .004, .05, 1300) * .7 + clack(n, 1100, r, .34, .02, 8) * .4 + clack(n, 900, r, .41, .02, 8) * .25, .12, 'hut', fade=.2)
def batt7(i=0): r = rng('batt7'); n = N(1.4); return fin7(clack(n, 1500, r, .0, .012, 8) + clack(n, 1250, r, .16, .012, 8) * .8 + scrape(n, 500, 3000, r, .24, .2, 46) * .6 + body(n, r, 96, .05, .72) * 1.3 + clack(n, 340, r, .72, .05, 11) * .8, .12, 'hut', fade=.3)
def keys7(i): r = rng('keys7', i); n = N(1.); y = sum(modal(n, np.array([2900, 4300, 6100]) * r.uniform(.9, 1.1), [.09, .06, .03], [1, .7, .4], r, a, .0004) * g for a, g in zip(np.sort(r.uniform(.0, .5, 7)), r.uniform(.2, .8, 7))) + (clack(n, 900, r, .55, .02, 9) * .9 if i else 0); return fin7(y, .08, fade=.2)
def chair7(i=0): r = rng('chair7'); n = N(1.6); y = scrape(n, 240, 2600, r, .0, .42, 26) * 1.2 + rust(n, r, .02, .4, (180, 700), g=.7) + clack(n, 380, r, .52, .05, 11) + body(n, r, 104, .05, .52) * 1.2 + clack(n, 520, r, .84, .03, 10) * .6; return fin7(y, .12, fade=.3)
# ---------------------------------------------------------------- round the house
def slam7(i): r = rng('slam7', i); n = N(2.4); y = body(n, r, 54, .13) * 3. + clack(n, 170, r, .002, .14, 16) * 1.3 + clack(n, 420, r, .004, .07, 12) * .8 + sum(clack(n, r.uniform(700, 2600), r, a, .02, 7) * .25 for a in r.uniform(.03, .5, 9)) + modal(n, [88, 143, 211], [.3, .24, .16], [.6, .4, .3], r, .004); return fin7(lp(y, 5200, 1), .22, fade=.5)
def scratch7(i): r = rng('scratch7', i); n = N(2.6); t = T(n); y = scrape(n, 500, 3600, r, .0, 1.5, 34) * (1 + .4 * np.sin(2 * np.pi * 7.3 * t)) + rust(n, r, .1, 1.3, (420, 1500), (24, 60), .5) + sum(clack(n, 640, r, a, .018, 9) * .35 for a in (.21, .43, .66, .88, 1.1, 1.33)); return fin7(lp(y, 2300, 1), .2, fade=.5)      # one finger along the planks. Each gap counts
def roof7(i): r = rng('roof7', i); n = N(1.9); y = body(n, r, r.uniform(58, 68), .09) * 2.2 + lp(packed(n, r, .02, .4, 1.4, .7), 1300, 1) + pad(creak(i % 3, 90, 260, 1.), n) * .8 + clack(n, 210, r, .03, .07, 10) * .4; return fin7(lp(y, 2600, 1), .2, fade=.4)
def wall7(i): r = rng('wall7', i); n = N(.9); y = lp(packed(n, r, .02, .32, 1.2, 1.), 1500, 1) + body(n, r, 82, .03, .02) * .5; return fin7(lp(y, 1700, 1), .10, fade=.2)      # a step in the snow, from inside
def knock7(i=0): r = rng('knock7'); n = N(1.5); return fin7(body(n, r, 128, .035) * 1.5 + clack(n, 440, r, .0, .045, 11) + modal(n, [176, 311], [.12, .08], [.4, .2], r, .002), .26, fade=.4)      # one. It was taught to
def clock7(i=0): r = rng('clock7', i); n = N(3.2); y = sum((clack(n, 1500 if k % 2 else 1900, r, .05 + k * .5, .010, 7) * .7 + body(n, r, 260, .012, .05 + k * .5) * .4) * min(1, .4 + k * .2) for k in range(6)); return fin7(y, .16, fade=.3)
def timer7(i=0): r = rng('timer7'); n = N(3.4); t = T(n); y = clack(n, 820, r, .0, .03, 11) * 1.6 + body(n, r, 150, .03) * 1.4 + clack(n, 1300, r, .05, .012, 8) * .6 + sum(a * np.sin(2 * np.pi * f * t) for f, a in ((120, .3), (240, .16))) * np.clip(t / .3, 0, 1) * np.clip((3.3 - t) / 1., 0, 1) * .4 + bp(noise(n, r), 1200, 5200, 1) * np.clip((t - .7) / 1.2, 0, 1) * np.clip((3.4 - t) / .8, 0, 1) * .4 + bubbles(n, 34, r, .8, 3.2, (260, 900), .5, (.01, .03)); return fin7(y, .1, fade=.5)
def mug7(i): r = rng('mug7', i); n = N(1.); f = r.uniform(1250, 1500); return fin7(modal(n, np.array([1, 2.31, 3.9, 5.7]) * f, [.10, .06, .04, .02], [1, .6, .4, .2], r, .0, .0008) + body(n, r, 210, .02) * .9 + clack(n, 900, r, .28, .02, 8) * .35 + scrape(n, 1500, 5000, r, .02, .12, 60) * .2, .1, fade=.2)
def pour7(i=0):
    """a mug filling up: the note rises as the room in it gets smaller"""
    r = rng('pour7'); n = N(5.8); t = T(n); y = np.zeros(n)
    for s, g in ((.4, 1.), (3.1, .95)):
        u = np.clip((t - s) / 2.1, 0, 1); on = np.clip((t - s) / .05, 0, 1) * np.clip((s + 2.1 - t) / .12, 0, 1); f = 420 + 620 * u ** 1.4; y += (bp(noise(n, r), 380, 3600, 1) * .35 + np.sin(2 * np.pi * np.cumsum(f * (1 + .05 * lp(r.standard_normal(n), 30, 1) * 8)) / SR) * lp(np.abs(noise(n, r)), 40, 1) * 1.6) * on * g; [cadd(y, bubbles(N(.1), 1, r, .001, .01, (500 + 500 * k / 46, 900 + 900 * k / 46), 1., (.006, .02)), N(s + 2. * k / 46), .4 * g) for k in range(46)]
    return fin7(y + pad(late(mug7(1), .05), n) * .3 + pad(late(mug7(2), 5.2), n) * .4, .08, fade=.3)
def unfold7(i=0):
    """8 s. It has practised this: nothing clicks, nothing is dropped. Eight joints and a coat being taken off"""
    r = rng('unfold7'); n = N(8.6); t = T(n); y = np.zeros(n)
    for k in range(8): a = .4 + .82 * k + r.uniform(-.1, .1); cadd(y, servo(N(1.6), r, r.uniform(170, 330), .0, r.uniform(.7, 1.1), .35, .35) * .34 + body(N(1.6), r, 150, .03, 1.1) * .25 + clack(N(1.6), r.uniform(1200, 1700), r, 1.1, .008, 6) * .12, N(a))
    y += bp(noise(n, r), 900, 4200, 1) * clfo(n, (3, 5, 8), r, 0, 1) ** 2 * np.clip(t / 1., 0, 1) * np.clip((8.2 - t) / 2, 0, 1) * .16 + grains(n, 120, r, .1, 1.2, (1800, 8000), .0014, .3) + pad(creak(1, 120, 300, 2.), n) * .3; return fin7(y, .12, fade=.8)
def fell7(i=0): r = rng('fell7'); n = N(3.4); y = pad(sk_fall(4), n) * 1. + body(n, r, 52, .12, .05) * 2.4 + sum(clack(n, r.uniform(260, 700), r, a, .05, 10) * .6 for a in (.05, .12, .22, .4, .9)) + grains(n, 260, r, .1, .5, (1200, 8000), .002, .6); return fin7(y, .16, fade=.6)
def paper7(i): r = rng('paper7', i); n = N(1.8 if i else 1.3); t = T(n); e = clfo(n, range(8, 40, 5), r, 0, 1) ** 3 * np.sin(np.pi * np.clip(t / (n / SR), 0, 1)) ** .6; return fin7(bp(noise(n, r), 1500, 9000, 1) * e * 1.6 + sum(clack(n, r.uniform(2200, 5200), r, a, .004, 5) * r.uniform(.1, .5) for a in r.uniform(.05, 1.1, 16)), .06, fade=.2)
def wool7(i=0): r = rng('wool7'); n = N(2.); return fin7(lp(cloth(n, r, .0, .8, 1.) + cloth(n, r, .7, .9, 1.2), 3600, 1), .05, fade=.3)
def leaf7(i): r = rng('leaf7', i); n = N(1.7); return fin7(clack(n, 760, r, .0, .02, 9) * .8 + clack(n, 1200, r, .07, .012, 7) * .5 + pad(late(creak(i % 3, 210, 640, 1.1), .14), n) * 1.1 + bp(noise(n, r), 200, 1400, 1) * env(n, .2, .3, .1) * .25, .12, fade=.4)
def shut7(i=0): r = rng('shut7'); n = N(1.9); return fin7(body(n, r, 66, .09) * 2.6 + clack(n, 280, r, .0, .09, 14) * 1.3 + clack(n, 980, r, .02, .02, 8) * .6 + sum(clack(n, r.uniform(1300, 3000), r, a, .012, 6) * .2 for a in r.uniform(.04, .4, 8)), .24, fade=.4)
def sniff7(i=0): r = rng('sniff7'); n = N(2.6); t = T(n); y = sum(bp(noise(n, r), 700, 3200, 1) * np.exp(-((t - a) / .16) ** 2) * g for a, g in ((.35, .7), (1.05, 1.))) + servo(n, r, 210, .1, 1.5, .4, .4) * .16; return fin7(y, .08, fade=.4)
def note7(i): r = rng('note7', i); n = N(2.8); y = sum(chime(n, m, a, .34, -.02) * g for a, m, g in (((0, 67, 1), (.24, 75, .7)), ((0, 67, .8), (.2, 74, .8)), ((0, 74, .8), (.3, 72, .6)), ((0, 60, .7), (.34, 67, .8)))[i]); return fin7(y, .1, fade=.6)      # it is pleased, it wonders, it is sorry, it says yes
def tail7(gun, kind, i=0): src = (carbine if gun == 'c' else shotgun)(i); L = dict(moor=2.6, house=1.1, vault=2.2, hut=.8)[kind] * (1.1 if gun == 's' else 1); n = N(L); y = pad(conv(pad(src, n), room7(kind, 7 + i)), n); y = hp(shelf(y, 170, -2, False), 70) * np.minimum(1, T(n) / .010)[:, None]; return finish(norm(comp(y, -20, 2, .004, .2), .8), L * .4)

# ---------------------------------------------------------------- what else is alive up there
def raven_say(i): return fin7(lp(bird4('raven', i), 4200, 1), .10, 'moor', fade=.3)
def raven_up(i):
    """one or two big birds go up off a machine: a claw on metal, wings you can count, slower and further away, and a word about it"""
    r = rng('raven_up', i); n = N(3.4); y = np.zeros(n); y += modal(n, [1480, 2350, 3900], [.02, .014, .008], [1, .6, .4], r, .02, .001) * .25
    for b in range(2):
        at = .05 + b * r.uniform(.18, .32); per = r.uniform(.215, .235); g = (1, .6)[b]
        for k in range(12):
            m = N(.15); q = N(at + k * per); u = np.arange(m) / m; w = (bp(noise(m, r), 160, 1500, 1) * np.sin(np.pi * u) ** 1.6 * 1.4 + bp(noise(m, r), 1400, 4200, 1) * np.exp(-((u - .62) / .16) ** 2) * .55); (q + m < n) and y.__setitem__(slice(q, q + m), y[q:q + m] + w * g * np.exp(-k * per / 1.1)); per *= 1.012
    c = lp(bird4('raven', i), 3800, 1); a = N((.55, 1.05, .8)[i % 3]); m = min(len(c), n - a); y[a:a + m] += c[:m] * .42 / (np.abs(c).max() + 1e-9) * np.abs(y).max(); return fin7(y, .12, 'moor', fade=.5)
def mouse7(i=0):
    r = rng('mouse7'); n = N(1.5); y = np.zeros(n); at = .02
    while at < 1.1: y += modal(n, [r.uniform(2600, 5200), 7100], [.004, .003], [1, .5], r, at, .0004) * (1 - at) * r.uniform(.3, 1); at += r.uniform(.022, .05) + (.12 if .30 < at < .36 else 0)
    return fin7(y, .16, 'house')
def rag7(i):
    r = rng('rag7', i); n = N(1.8); y = np.zeros(n); at = .05
    while at < 1.4: m = N(r.uniform(.03, .07)); q = N(at); y[q:q + m] += bp(noise(m, r), 700, 4200, 1) * np.hanning(m) * r.uniform(.3, 1); at += r.uniform(.05, .13)
    return fin7(y, .05, 'moor', fade=.3)
