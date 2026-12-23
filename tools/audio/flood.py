"""Chapter 2, Alder Reach: 25 cm of still water, thick fog, six months of nobody. The idea is a silence you listen to, so every sound here is small, near its place and ends.
water     laps, drips, wading; everything that moves outdoors has to move it, and that is how you hear it coming
wading    a Sentinel: slow, two feet, a motor in each step. A Hunter: four quick light ones. A person: soft, uneven, close
clicker   made of a garage door opener: two tones that beat against each other until they agree
turned    the same machines in a major key, with the edge taken off
Button    one small rotor with a squeak in it, and a language of five feelings made from Echo's four notes
There are no birds. There is one, once, in the last second. All of it is synthesised."""
from city import *
SP = {}
def room2(kind, seed=0):
    """rooms of chapter 2"""
    if (kind, seed) in SP: return SP[kind, seed]
    o = []
    for c in range(2):
        r = rng('reach-ir', kind, seed, c); j = lambda a: a * r.uniform(.93, 1.07)
        if kind == 'tunnel': y = .7 * diffuse(2.9, (2.7, 2.7, 2.6, 2.3, 1.7, .95, .4), r, .03) + taps(2.9, [(j(.0262) * k, .62 * .84 ** k, 7500 * .88 ** k + 500) for k in range(1, 15)], r) * .9      # concrete, nine metres wide, open at one end
        if kind == 'fog': y = .30 * diffuse(1.5, (1.3, 1.2, 1., .7, .4, .2, .1), r, .11) + taps(1.5, [(j(.069), .55, 1900), (j(.094), .45, 1600), (j(.171), .32, 1100), (j(.29), .2, 750), (j(.46), .1, 520)], r) * 1.5      # timber fronts on both sides, and air that gives nothing back above 2 kHz
        if kind == 'home': y = .7 * diffuse(.5, (.55, .46, .36, .29, .24, .2, .14), r, .002) + taps(.5, [(j(.0088), .7, 7000), (j(.0131), .6, 6000), (j(.0197), .45, 5000), (j(.027), .3, 4200)], r)      # plasterboard, carpet, somebody's coats
        if kind == 'school': y = .75 * diffuse(1.7, (1.3, 1.35, 1.4, 1.35, 1.1, .75, .4), r, .012) + taps(1.7, [(j(.0112), .6, 9000), (j(.0213), .5, 8000), (j(.046), .45, 6500), (j(.081), .33, 5000), (j(.128), .22, 4000)], r)
        if kind == 'roof': y = .16 * diffuse(1.7, (1.6, 1.5, 1.2, .8, .4, .2, .1), r, .2) + taps(1.7, [(j(.078), .5, 2600), (j(.41), .22, 900), (j(.63), .15, 650), (j(.97), .08, 480)], r) * 1.5      # the gym wall behind you, and drowned streets a long way down
        if kind == 'cab': y = space('cab', 3)[:, c]
        o.append(finish(hp(y, 45), .06))
    y = np.stack(o, 1); SP[kind, seed] = y = y / np.sqrt((y ** 2).sum(0).mean()); return y
def wet(x, kind='fog', g=.2, k=0): w = conv(x, room2(kind, k))[:len(x)]; return x + (w.mean(1) if x.ndim == 1 else w) * g
def fin2(x, kind='fog', g=.18, pk=.92, fade=.05, drive=1.1, k=0): return finish(norm(clip(norm(wet(x, kind, g, k), drive))), fade) * pk
def gl(m): return 440 * 2 ** ((m - 69) / 12)
# ---------------------------------------------------------------- water
def push(n, r, at, dur, lo=130, hi=900, skew=.35):
    """a body of water moved aside: a soft swell of low noise with small cavities closing in it"""
    t = (T(n) - at) / dur; e = np.where((t > 0) & (t < 1), np.clip(t / skew, 0, 1) ** 1.4 * np.clip((1 - t) / (1 - skew), 0, 1) ** 1.6, 0); return bp(noise(n, r), lo, hi, 1) * e * (.55 + .45 * np.abs(lp(r.standard_normal(n), 24, 1)) * 7) * 2.2 + bubbles(n, int(16 * dur / .3) + 4, r, at + dur * .15, at + dur * .9, (260, 1300), .5, (.006, .02))
def plash(n, r, at, g=1., tau=.03, lo=900, hi=7500): return bp(noise(n, r), lo, hi, 1) * (env(n, .0016, tau, at) + .3 * env(n, .012, tau * 3, at)) * 2.2 * g + bubbles(n, int(34 * g) + 8, r, at + .004, at + .22, (1100, 5200), .55 * g, (.0016, .006), .06)
def drops(n, count, r, t0, spread, g=1.): return bubbles(n, count, r, t0, n / SR - .03, (1300, 5600), g, (.0018, .006), spread)
def step_wet(i, run=False):
    """a boot into shin-deep water: the hole it makes closing, a short splash, then the water it carries out again"""
    r = rng('step wet', i, run); n = N(.52); k = 1.5 if run else 1.; y = push(n, r, .0, .15 / k ** .3, 150, 1000, .22) * 1.1 + plash(n, r, .012, .75 * k, .022 * k) + body(n, r, r.uniform(72, 90), .034, .03) * .85 + push(n, r, .13, .24, 240, 1700, .5) * .7 * k + drops(n, int(14 * k), r, .17, .11, .5 * k)
    f = r.uniform(230, 340); y += np.sin(2 * np.pi * np.cumsum(f * (1 + 1.3 * np.clip((T(n) - .045) / .06, 0, 1))) / SR) * env(n, .004, .018, .045) * .55; return finish(norm(clip(norm(comp(y, -16, 2.2, .003, .06)), .95)), .06) * .9      # 'gloop'
def step_roof(i):
    r = rng('step roof', i); n = N(.42); y = np.zeros(n)      # bitumen and grit over a big empty hall: a scuff with a drum under it
    for at, g in ((.002, 1.), (r.uniform(.06, .09), .5)): y += body(n, r, r.uniform(58, 70), .05, at) * 1.7 * g + bp(noise(n, r), 260, 2300, 1) * env(n, .0016, .015, at) * 1.4 * g + grains(n, 34, r, at + .003, .04, (1700, 7000), .0018, .26 * g) + scrape(n, 1300, 6000, r, at, .06, 80) * .4 * g
    return fin2(comp(y, -16, 2.5, .002, .05), 'roof', .06)
def splash_land(i): r = rng('splash land', i); n = N(1.); y = push(n, r, 0, .3, 90, 800, .15) * 2.2 + plash(n, r, .008, 1.6, .05, 700, 8000) + body(n, r, 60, .07, .01) * 1.6 + drops(n, 44, r, .16, .2, .7) + push(n, r, .3, .5, 160, 900, .4) * .6; return fin2(y, k=0, g=.12)
def case_water(i): r = rng('case water', i); n = N(.3); y = np.zeros(n); f = r.uniform(900, 1700); t = np.maximum(0, T(n) - .01); y += np.sin(2 * np.pi * f * (t + 5 * t * t)) * env(n, .0006, .012, .01) + plash(n, r, .002, .25, .008, 2500, 9000) + drops(n, 4, r, .06, .05, .4); return finish(norm(y), .05) * .85
def imp_water(i): r = rng('imp water', i); n = N(.75); y = hp(noise(n, r) * env(n, .00006, .003), 1500) * 2 + bp(noise(n, r), 300, 2600, 1) * env(n, .0008, .03) * 3 + plash(n, r, .012, 1.3, .05, 1000, 8500) + body(n, r, 130, .03) + drops(n, 40, r, .12, .15, .8); return fin2(y, g=.1, drive=1.4)
def m_sink(i):
    """a machine goes down in the water: the slap of it, then air leaving the chest"""
    r = rng('m sink', i); n = N(2.6); y = np.zeros(n)
    for at, g in ((.30, 1.), (.5 + r.uniform(0, .08), .7)): y += (push(n, r, at, .5, 80, 700, .1) * 2.4 + plash(n, r, at, 2., .08, 500, 7000) + body(n, r, 62, .09, at) * 1.6) * g
    y += drops(n, 90, r, .55, .3, .8) + bubbles(n, 46, r, .9, 2.4, (190, 620), .8, (.012, .03)) * np.exp(-np.maximum(0, T(n) - .9) / .7) + push(n, r, .9, 1.2, 140, 700, .2) * .5; y += bp(noise(n, r), 2600, 7000) * env(n, .15, .5, .5) * .18; return fin2(y, g=.25, fade=.3)
def drip(i):
    """one drop off a gutter. The pitch is the bubble it traps"""
    r = rng('drip', i); n = N(.5); t = np.maximum(0, T(n) - .004); f = r.uniform(620, 1500); y = np.sin(2 * np.pi * f * (t + r.uniform(1.2, 3.4) * t * t)) * env(n, .0008, r.uniform(.014, .03), .004) + hp(noise(n, r), 3000) * env(n, .0002, .002) * .35; i % 3 == 0 and y.__iadd__(np.sin(2 * np.pi * f * 1.34 * np.maximum(0, t - .09)) * env(n, .001, .014, .094) * .4); return finish(norm(wet(y, 'fog', .5)), .08) * .85
def fish(i): r = rng('fish', i); n = N(1.1); y = plash(n, r, .01, .5, .02, 900, 5000) + push(n, r, .02, .16, 240, 1500, .3) * .9 + plash(n, r, .19, .3, .015) + drops(n, 16, r, .2, .14, .6) + push(n, r, .4, .5, 200, 700, .4) * .3; return fin2(y, g=.35, fade=.2)
def knock(i):
    """an empty rowing boat nudging its letter box"""
    r = rng('knock', i); n = N(1.5); b = r.uniform(150, 190); y = np.zeros(n)
    for at, g in ((.02, 1.), (.41 + r.uniform(0, .12), .45)): y += modal(n, [b, b * 1.58, b * 2.44, b * 3.9, b * 5.6], [.09, .07, .045, .025, .014], [1, .7, .45, .25, .12], r, at, .0022) * g + body(n, r, 105, .03, at) * .5 * g + push(n, r, at + .04, .4, 180, 800, .4) * .4 * g
    return fin2(y, g=.4, fade=.2)
def creak(i, lo=90, hi=300, sec=1.9):
    """old timber taking up the damp"""
    r = rng('creak', i, lo); n = N(sec); t = T(n) / sec; q = np.cumsum(np.interp(t, [0, .3, .62, 1], [26, 44, 30, 20]) * r.uniform(.8, 1.3)) / SR; k = np.diff(np.floor(q), prepend=0) > 0; x = np.zeros(n); x[k] = r.uniform(.5, 1, k.sum()) * np.sin(np.pi * t[k]) ** .8; f = np.sort(np.exp(r.uniform(np.log(lo * 1.6), np.log(hi * 9), 12))); return finish(norm(wet(S.fftconvolve(x, modal(N(.4), f, .05 * (300 / f) ** .5, r.uniform(.3, 1, 12), r, 0, .0012))[:n], 'home', .25)), .2) * .85
def gate(i):
    """a garden gate nobody shut: two notes, up and back, and the latch that does not catch"""
    r = rng('gate', i); n = N(3.4); t = T(n); o = np.zeros(n)
    for a, d, f0, f1, g in ((.05, 1.15, 610, 830, 1.), (1.62, .95, 760, 540, .75)):
        x = np.clip((t - a) / d, 0, 1); w = np.sin(np.pi * x) ** .7 * ((t > a) & (t < a + d)); f = (f0 + (f1 - f0) * x ** 1.3) * (1 + .02 * lp(r.standard_normal(n), 9, 1) * 18); p = 2 * np.pi * np.cumsum(f) / SR; rough = .5 + .5 * np.abs(np.sin(p / 16 + .6 * np.sin(p / 61))) ** 3; o += (np.sin(p) + .6 * np.sin(2 * p + .7) + .4 * np.sin(3.01 * p) + .22 * np.sin(5.02 * p)) * w * rough * g
    o = o * .5 + (clack(n, 1150, r, 2.66, .022, 9, .8) + body(n, r, 170, .02, 2.66) * .7) * .6 + clack(n, 1300, r, 2.79, .015, 8) * .2 + push(n, r, .3, 1.1, 170, 700, .5) * .35; return fin2(o, g=.45, fade=.3)
CH = (67, 72, 74, 75, 79, 82)
def chimes(i):
    """the wind chime on the Haddads' porch: six glass rods, tuned by accident to the notes Echo asks its question with"""
    r = rng('chimes', i); n = N(5.); y = np.zeros(n); at = .02
    for k in range((3, 5, 2, 6)[i]):
        m = N(3.2); f = gl(CH[r.integers(6)] + 12) * r.uniform(.997, 1.003); s = modal(m, [f, f * 2.756, f * 5.404, f * 1.004], [1.1, .4, .14, .9], [1, .34, .12, .5], r, 0, .0004) + clack(m, 4200, r, 0, .004, 5) * .05; q = min(m, n - N(at)); y[N(at):N(at) + q] += s[:q] * r.uniform(.35, 1); at += r.exponential(.34) + .07
    return fin2(y, g=.35, fade=1.2, drive=1.)
def bird(i=0):
    """the first bird in six months: three clear notes and a small run up. A robin that has decided something"""
    r = rng('bird'); n = N(1.25); y = np.zeros(n)
    for a, d, f0, f1, v in ((.02, .13, 3450, 3300, .8), (.19, .15, 4150, 4300, .95), (.40, .10, 3650, 3950, .85), (.53, .055, 4500, 5000, .8), (.60, .055, 4850, 5350, .85), (.67, .24, 5250, 4350, 1.)):
        t = T(n) - a; x = np.clip(t / d, 0, 1); e = np.sin(np.pi * x) ** .55 * ((t > 0) & (t < d)); f = f0 + (f1 - f0) * x + 90 * np.sin(2 * np.pi * 26 * t); p = 2 * np.pi * np.cumsum(f) / SR; y += (np.sin(p) + .12 * np.sin(2 * p)) * e * v
    return finish(norm(wet(y, 'roof', .22) + wet(y, 'fog', .3) * .3), .2) * .85
# ---------------------------------------------------------------- beds
def water():
    """16 s: a drowned street that is nearly still. Laps against timber every few seconds, in different places, never twice the same"""
    n = N(16); r = rng('water'); o = wide(n, r, cbp(120, 520, 1)) * clfo(n, (1, 2, 3), r, .35, 1)[:, None] * .10
    for _ in range(15): d = r.uniform(.5, 1.2); m = N(d + .3); cadd(o, pan(push(m, r, .02, d, r.uniform(160, 260), r.uniform(700, 1500), r.uniform(.3, .55)), r.uniform(-1, 1)), r.integers(n), r.uniform(.15, .75) ** 1.3)
    for _ in range(26): m = N(.12); cadd(o, pan(bubbles(m, 1, r, .002, .01, (420, 1700), 1., (.007, .02)), r.uniform(-1, 1)), r.integers(n), r.uniform(.05, .3))
    return norm(cconv(o, room2('fog') * .5 + np.eye(1, N(1.5)).T), .8)
def fogair():
    """18 s: air with weight in it. No wind to speak of: a slow pressure, and now and then a colder breath along the eaves"""
    n = N(18); r = rng('fog air'); g = clfo(n, (1, 2, 3, 5), r, 0, 1) ** 2; o = wide(n, r, lambda f: cbp(70, 330, 1)(f) * (f / 120) ** -.3) * clfo(n, (1, 2, 3), r, .5, 1)[:, None]
    for c in (0, 1): w = cfilt(noise(n, r), cbp(520, 760, 2)) * g + cfilt(noise(n, r), cbp(1050, 1300, 2)) * g ** 2 * .35; o[:, c] += w * .30
    return norm(o, .8)
def tunnelbed():
    """16 s: a road tunnel with the sea in its drains. The tube over the camp is dying, the mouth breathes"""
    n = N(16); r = rng('tunnel bed'); o = wide(n, r, lambda f: cbp(55, 240, 1)(f)) * clfo(n, (1, 2, 3), r, .4, 1)[:, None] * .8
    for _ in range(13): m = N(.5); f = r.uniform(700, 1500); t = T(m); cadd(o, pan(np.sin(2 * np.pi * f * (t + 2.4 * t * t)) * env(m, .0008, .024), r.uniform(-.9, .9)), r.integers(n), r.uniform(.05, .32))
    for _ in range(4): m = N(1.4); cadd(o, pan(push(m, r, .05, 1.2, 150, 600, .4), r.uniform(-1, 1)), r.integers(n), .22)
    return norm(cconv(o, room2('tunnel') * .7 + np.eye(1, N(2.9)).T * .5), .8)
def homebed():
    """16 s: inside, dry. An oil lamp, a house that ticks as it warms, the water under the floor"""
    n = N(16); r = rng('home bed'); o = wide(n, r, cbp(90, 380, 1)) * .22 + wide(n, r, cbp(2600, 6500, 1)) * clfo(n, range(3, 19, 3), r, .4, 1)[:, None] * .035
    for _ in range(9): m = N(1.); cadd(o, pan(lp(push(m, r, .03, .8, 120, 420, .4), 480), r.uniform(-1, 1)), r.integers(n), .45)
    for _ in range(12): m = N(.12); b = r.uniform(420, 1100); cadd(o, pan(modal(m, [b, b * 1.7, b * 2.8], [.014, .009, .005], [1, .6, .3], r, 0, .0006), r.uniform(-1, 1)), r.integers(n), r.uniform(.04, .22))
    for k in range(16): m = N(.06); cadd(o, pan(clack(m, 2300 if k % 2 else 1900, r, 0, .005, 6) * .6 + body(m, r, 300, .006) * .4, .55), N(k), .10)      # somebody has kept the clock wound
    return norm(cconv(o, room2('home') * .4 + np.eye(1, N(.5)).T), .8)
def schoolbed():
    """16 s: a hall with cots in it. A small generator behind a door, lanterns, canvas"""
    n = N(16); r = rng('school bed'); t = T(n); o = st(sat(sum(a * np.sin(2 * np.pi * f * t + r.uniform(0, 6)) for f, a in ((37.5, .4), (75, .5), (112.5, .3), (150, .3), (225, .14))), 1.5) * clfo(n, range(90, 200, 17), r, .8, 1)) * np.array([.18, .10]) + wide(n, r, cbp(110, 600, 1)) * .22
    for _ in range(7): m = N(.7); cadd(o, pan(cloth(m, r, .02, r.uniform(.25, .6), .7), r.uniform(-1, 1)), r.integers(n), r.uniform(.08, .3))
    for _ in range(5): m = N(.3); cadd(o, pan(modal(m, [r.uniform(300, 520), r.uniform(700, 1100)], [.05, .03], [1, .5], r, 0, .001), r.uniform(-1, 1)), r.integers(n), r.uniform(.04, .12))
    return norm(cconv(o, room2('school') * .6 + np.eye(1, N(1.7)).T * .7), .8)
def roofbed():
    """18 s: eight metres up. More sky, a loose halyard tapping its pole, water a long way down"""
    n = N(18); r = rng('roof bed'); g = clfo(n, (1, 2, 3, 4), r, 0, 1) ** 1.6; o = wide(n, r, lambda f: cbp(80, 420, 1)(f) * (f / 150) ** -.3) * (.35 + .65 * g)[:, None]
    for c in (0, 1): o[:, c] += (cfilt(noise(n, r), cbp(600, 1100, 2)) * g * .3 + cfilt(noise(n, r), cbp(1800, 3600, 1)) * g ** 2 * .07)
    for _ in range(12): m = N(1.5); cadd(o, pan(lp(push(m, r, .05, 1.2, 140, 420, .45), 420), r.uniform(-1, 1)), r.integers(n), .3)
    at = 0.
    while at < 17: m = N(.7); f = 1480 * r.uniform(.99, 1.01); cadd(o, pan(modal(m, [f, f * 2.31, f * 3.9], [.16, .08, .04], [1, .4, .2], r, 0, .0006), -.65), N(at), .05 + .08 * g[N(at)]); at += r.uniform(.5, 2.6)
    return norm(cconv(o, room2('roof') * .4 + np.eye(1, N(1.7)).T), .8)
# ---------------------------------------------------------------- the machines, in water
def sn_wade(i):
    """a Sentinel's step in the flood: motor, a slow heavy push, the foot finding the road, water running off its knee"""
    r = rng('sn wade', i); n = N(1.05); y = servo(n, r, r.uniform(500, 580), .0, .24, .2) * .40 + push(n, r, .04, .42, 110, 850, .45) * 1.7 + body(n, r, 66, .06, .30) * 1.7 + clack(n, r.uniform(520, 640), r, .30, .024, 9, .6) * .5 + plash(n, r, .28, .55, .035, 600, 5200) + servo(n, r, r.uniform(680, 780), .42, .2, .2) * .26 + push(n, r, .45, .4, 200, 1300, .3) * .7 + drops(n, 18, r, .5, .17, .6); return fin2(y, g=.12, k=0)
def hn_wade(i):
    """a Hunter's paw in the flood: thin, sharp and quick. Four of them make a run you can count"""
    r = rng('hn wade', i); n = N(.34); y = plash(n, r, .004, 1.1, .014, 1400, 9000) + push(n, r, 0, .09, 320, 1900, .2) * 1.1 + sum(clack(n, r.uniform(1900, 3000), r, .012 + .007 * k, .008, 6) * .22 for k in range(3)) + body(n, r, 140, .014, .014) * .5 + drops(n, 14, r, .05, .06, .8); return fin2(y, g=.12, fade=.04)
def hn_climb(i):
    """claws on brick, coming up. It gets quicker, and then there is one on the parapet"""
    r = rng('hn climb', i); n = N(2.6); y = np.zeros(n); at = .04; gap = .30; g = .35
    while at < 2.0: y += (scrape(n, 1500, 9000, r, at, .10, 170) * .9 + clack(n, r.uniform(1500, 3400), r, at, .012, 8, 1.) + grains(n, 22, r, at + .02, .07, (1200, 6500), .003, .35)) * g; at += gap * r.uniform(.8, 1.2); gap *= .87; gap = max(gap, .1); g = min(1., g + .07)
    y += (body(n, r, 90, .06, 2.1) * 2 + clack(n, 900, r, 2.1, .03, 11) + scrape(n, 900, 7000, r, 2.1, .2, 90)) * 1.1; return fin2(y, 'roof', .2, fade=.2)
def sn_hail(i):
    """what a Sentinel says when it thinks nobody is there: two soft tones, 'is anybody here?', once every few seconds. Polite, and coming this way"""
    r = rng('sn hail', i); n = N(1.7); a, b = ((76, 72), (76, 71), (74, 71))[i]; y = chime(n, a, .0, .22) + chime(n, b, .30, .42) + chime(n, b + 12, .30, .12) * .25 + clack(n, 2600, r, 0, .004, 6) * .12 + clack(n, 2300, r, .3, .004, 6) * .1; return fin2(peak(y, 1400, 4, 1.), g=.4, fade=.3)
def haul(sec=6.):
    """the carrier: something the size of a bus holding itself up in the fog. Three slow blades and a turbine that never changes its mind"""
    n = N(sec); r = rng('haul'); t = T(n); am = .55 + .45 * np.abs(np.sin(np.pi * 13 * t)) ** 1.6; y = sat(sum(a * np.sin(2 * np.pi * round(f * sec) / sec * t + r.uniform(0, 6)) for f, a in ((39, .55), (78, .6), (117, .45), (156, .4), (234, .28), (351, .16))), 2.2) * am * .7 + cfilt(noise(n, r), cbp(110, 900, 1)) * am * 1.5 + cfilt(noise(n, r), cbp(1200, 3600, 1)) * am ** 2 * .35 + sum(np.sin(2 * np.pi * f * t) * a for f, a in ((612, .07), (618, .06), (1224, .03))); return norm(y, .8)
def winch(i=0):
    """let down on a line: a drum paying out, a clamp opening, two feet on a roof"""
    r = rng('winch'); n = N(2.6); y = servo(n, r, 260, .02, 1.75, .5, .25) * .8 + scrape(n, 900, 5200, r, .05, 1.7, 60) * .5
    for k in range(12): y += clack(n, r.uniform(1300, 1700), r, .1 + k * .135, .012, 8) * .28
    y += clack(n, 520, r, 1.86, .05, 13, .9) + body(n, r, 52, .12, 1.93) * 3 + bp(noise(n, r), 120, 1400) * env(n, .001, .05, 1.93) * 3 + clack(n, 380, r, 1.95, .06, 13, .6) + servo(n, r, 540, 2.05, .3, .2) * .4; return fin2(y, 'roof', .22, fade=.25, drive=1.3)
def pin(i):
    """somebody held down: a weight on them, a motor leaning, water thrown about by hands that cannot get a grip"""
    r = rng('pin', i); n = N(1.7); y = servo(n, r, 310, .0, 1.4, .8, .3) * .55 + np.zeros(n)
    for k in range(5): at = .05 + k * .27 + r.uniform(0, .09); y += (plash(n, r, at, .8, .03, 700, 6500) + push(n, r, at, .22, 180, 1100, .25) + cloth(n, r, at, .2, .7)) * r.uniform(.5, 1)
    return fin2(y + lp(sat(np.sin(2 * np.pi * 47 * T(n)) + np.sin(2 * np.pi * 94 * T(n)), 3), 420) * .22 * np.sin(np.pi * T(n) / 1.7), g=.1, fade=.15)
# ---------------------------------------------------------------- the clicker, and what it does to them
def hk_start(i=0): r = rng('hk start'); n = N(.22); return finish(norm(clack(n, 2300, r, .001, .008, 8) + body(n, r, 260, .008) * .5 + clack(n, 3300, r, .052, .006, 7) * .6 + chime(n, 79, .06, .04, a=.002) * .25), .04) * .8
HOLD = 1.3
def hk_climb(i=0):
    """the lock: a garage remote sending its code over and over. Two tones an uneven step apart, beating; as the lock closes they climb, the beating slows, and at 1.3 s they are one note"""
    n = N(HOLD); t = T(n); x = t / HOLD; f = 392 * 2 ** (x ** 1.2); d = 1 + .075 * (1 - x) ** 1.4; p, q = (2 * np.pi * np.cumsum(v) / SR for v in (f, f * d)); r = rng('hk climb'); code = np.array([1, 0, 1, 1, 0, 1, 0, 0, 1, 1, 1, 0, 1, 0, 1, 1]); k = (t / .0125).astype(int); g = lp(code[k % 16] * 1., 260, 1) * (1 - .45 * x) + .45 * x
    y = (np.sin(p) + .35 * np.sin(2 * p) + np.sin(q) * .9 + .3 * np.sin(2 * q) + .2 * np.sin(3 * p) * (1 - x)) * (.35 + .65 * g) * (.45 + .55 * x) + bp(noise(n, r), 2200, 6500) * g * .12 * (1 - x); return finish(norm(y * np.clip(t / .015, 0, 1)), .012) * .85
def hk_turn(i):
    """it changes its mind. The note the clicker found opens into a major chord, and the motors that were braced let go"""
    r = rng('hk turn', i); n = N(2.3); y = sum(chime(n, m, a, tau) * g for m, a, tau, g in ((79, 0, .5, .8), (67, .0, .7, .7), (71, .09, .7, .6), (74, .18, .8, .6), (83, .30, .9, .45))) + servo(n, r, 620, .02, .55, .3, .4) * .28 * np.exp(-T(n) / .3) + body(n, r, 120, .05) * 1.2 + clack(n, 1500, r, .0, .014, 9) * .5 + sat(sweep(n, 90, 196, .2), 1.4) * env(n, .12, .5) * .3; return fin2(y, g=.22, fade=.4)
def hk_slip(i=0):
    """the white collar: the tone meets it, skates round it and falls off"""
    r = rng('hk slip'); n = N(1.1); t = T(n); f = 784 * np.exp(-np.maximum(0, t - .05) / .22) + 150; p = 2 * np.pi * np.cumsum(f * (1 + .05 * np.sin(2 * np.pi * 17 * t))) / SR; y = (np.sin(p) + .4 * np.sin(2.03 * p)) * env(n, .003, .2) * .8 + modal(n, [1730, 2590, 3970, 5210], [.34, .26, .16, .1], [.6, .5, .35, .2], r, .035, .0003) * .7 + clack(n, 2900, r, .034, .01, 8) * .6 + scrape(n, 2500, 9000, r, .05, .25, 210) * .35; return finish(norm(y), .15) * .9
def hk_ready(i=0): r = rng('hk ready'); n = N(.75); return finish(norm(clack(n, 2300, r, .001, .008, 8) * .5 + chime(n, 72, .05, .09) * .7 + chime(n, 79, .15, .22) + clack(n, 3100, r, .15, .005, 6) * .25), .1) * .8
def hk_none(i=0): r = rng('hk none'); n = N(.3); return finish(norm(clack(n, 1500, r, .001, .012, 8) + body(n, r, 190, .012) * .7 + clack(n, 1350, r, .13, .010, 8) * .7 + chime(n, 55, .135, .05) * .35), .04) * .8
def hk_cook(i=0):
    """'they cook themselves': the last three seconds of a borrowed mind"""
    r = rng('hk cook'); n = N(3.1); t = T(n); x = t / 3.1; y = zap(n, r, 0, 3.05, 500, (1200, 8000)) * 1.3 * x ** 1.5 + bp(noise(n, r), 2500, 8000) * x ** 2 * .3 + sum(np.sin(2 * np.pi * np.cumsum(gl(m) * (1 + .05 * x ** 3 + .012 * x * np.sin(2 * np.pi * (6 + 9 * x) * t))) / SR) for m in (67, 74)) * .22 * (.4 + .6 * x); return fin2(y * np.clip(t / .3, 0, 1), g=.12, fade=.03)
def hk_end(i):
    """burnt out: a fuse, the chord sagging out of tune, and hot metal in cold water"""
    r = rng('hk end', i); n = N(2.7); t = T(n); y = zap(n, r, 0, .35, 1200) * 2.2 + clack(n, 900, r, .002, .04, 11) * .9 + body(n, r, 76, .09) * 1.8; b = np.exp(-t / .6); y += sum(np.sin(2 * np.pi * np.cumsum(gl(m) * (.35 + .65 * b)) / SR) for m in (67, 71, 74)) * env(n, .004, .4) * .3 + bp(noise(n, r), 2200, 9000) * env(n, .12, .55, .45) * 1. + bubbles(n, 40, r, .6, 2.3, (400, 1500), .5, (.006, .018)) * np.exp(-np.maximum(0, t - .6) / .6); return fin2(y, g=.22, fade=.4)
def tn_voice(kind, i):
    """turned: the same instruments, warm. A sixth that rises instead of a fourth that falls; the Hunter's ratchet slowed until it purrs"""
    r = rng('tn', kind, i); n = N(dict(sentinel=1., hunter=1.5, scout=.8)[kind]); t = T(n)
    if kind == 'sentinel': a = (67, 69, 64)[i % 3]; y = chime(n, a, 0, .22) + chime(n, a + 9 if i < 2 else a + 7, .17, .4) + chime(n, a - 12, 0, .35) * .5; y = lp(y, 2600, 1)
    if kind == 'hunter': q = np.cumsum(27 * (1 + .1 * np.sin(2 * np.pi * 1.4 * t + i))) / SR; k = np.diff(np.floor(q), prepend=0) > 0; e = np.zeros(n); e[k] = 1; y = S.fftconvolve(e, modal(N(.1), [118, 236, 392, 588], [.02, .018, .012, .008], [1, .9, .6, .3], r, 0, .001))[:n] * np.sin(np.pi * np.clip(t / 1.45, 0, 1)) ** .8 + (np.sin(2 * np.pi * np.cumsum(98 * (1 + .06 * np.sin(2 * np.pi * .7 * t))) / SR) + .5 * np.sin(2 * np.pi * 196 * t)) * np.sin(np.pi * np.clip(t / 1.45, 0, 1)) * .35
    if kind == 'scout': y = sum(chime(n, m, k * .085, .1) for k, m in enumerate(((79, 83, 86), (83, 86, 91), (79, 86, 83))[i % 3])); y = lp(y, 4200, 1)
    return fin2(y, g=.3, fade=.12)
def tn_mark(i=0): r = rng('tn mark'); n = N(1.1); y = sum(chime(n, m, k * .05, .25) for k, m in enumerate((86, 91, 95))) * .7 + bp(noise(n, r), 3000, 7000) * env(n, .05, .12) * .2; return fin2(y, g=.35, fade=.2)
# ---------------------------------------------------------------- Button
def bt_fly(sec=4.):
    """one small rotor, an octave above the others, with a bearing that squeaks once a turn of the head. A repair you can hear"""
    n = N(sec); r = rng('bt fly'); t = T(n); p = 2 * np.pi * 330 * t + .9 * np.sin(2 * np.pi * 5 / sec * 1 * t) + .5 * np.sin(2 * np.pi * 12 / sec * t); y = (np.sin(p) + .45 * np.sin(2 * p + 1) + .22 * np.sin(3 * p)) * (.8 + .2 * np.sin(2 * np.pi * 44 / sec * t)) * .16 * (.45 + .55 * clfo(n, (3, 5, 7), r, 0, 1)) + cfilt(noise(n, r), cbp(900, 5200)) * (.55 + .45 * np.sin(2 * np.pi * 27 * t)) * .42      # mostly air: he is always at your shoulder, and a held note there would be a headache
    for k in range(5): m = N(.09); f = 2350 + 260 * (k % 2); q = T(m); cadd(y, np.sin(2 * np.pi * (f * q + 1500 * q * q)) * np.sin(np.pi * q / .09) ** 2, N(k * sec / 5) + r.integers(0, 2400), .10)
    return norm(y, .7)
def say_(n, pts, vow=1., trem=0., rate=11., br=.05, r=None):
    """Button's mouth: one gliding tone through two moving formants. pts: (time, note, loudness 0..1, openness 0..1)"""
    t = T(n); a = np.array(pts, float); m, g, o = (np.interp(t, a[:, 0], a[:, k]) for k in (1, 2, 3)); w = np.hanning(N(.018)); w /= w.sum(); m, g, o = (np.convolve(np.pad(v, len(w) // 2, 'edge'), w, 'same')[len(w) // 2:][:n] for v in (m, g, o)); f = gl(m) * (1 + trem * .03 * np.sin(2 * np.pi * rate * t)); p = 2 * np.pi * np.cumsum(f) / SR; y = np.zeros(n)
    f1, f2 = 420 + 620 * o * vow, 1250 + 1500 * o
    for k in range(1, 9): h = f * k; y += np.sin(k * p + .3 * k) * (np.exp(-((h - f1) / 330) ** 2) + .75 * np.exp(-((h - f2) / 520) ** 2) + .10) / k ** .35 * (h < 12000)
    return (y + bp(noise(n, r), 2500, 6000) * br) * g * (1 - trem * .45 * (.5 + .5 * np.sin(2 * np.pi * rate * t)))
def button(kind, i=0):
    """curious: a question, up a sixth, like Echo's. yes: a nod. scared: small, falling, shaking. proud: three steps up and a hum. brave: all four notes, the first two in a voice that shakes, the last two in one that does not. home: the same four, from far off, answered"""
    r = rng('button', kind, i); e = []; v = lambda a: a + (i % 3 - 1) * (1.5 if kind in ('curious', 'yes') else 1)
    if kind == 'curious': n = N(.95); a = v(74); P = [(0, a, 0, .1), (.05, a, .8, .2), (.16, a - .5, .6, .3), (.22, a, .15, .2), (.30, a + 3, .7, .4), (.50, a + 8.5, 1., .9), (.62, a + 9, .7, .7), (.72, a + 10, 0, .4)] if i != 1 else [(0, a, 0, .2), (.05, a + 2, .8, .5), (.13, a, 0, .3), (.20, a + 1, .8, .4), (.28, a, 0, .3), (.38, a, .7, .2), (.6, a + 9, 1., .9), (.75, a + 10, 0, .5)]; y = say_(n, P, r=r)
    if kind == 'yes': n = N(.42); a = v(79); y = say_(n, [(0, a - 4, 0, .1), (.03, a - 3, .9, .4), (.09, a + 2, 1, .8), (.2, a + 2, 0, .3)], r=r)
    if kind == 'scared': n = N(1.05); a = v(82); y = say_(n, [(0, a, 0, .3), (.03, a + 1, 1, .5), (.18, a - 3, .5, .2), (.22, a - 1, .9, .4), (.40, a - 5, .4, .15), (.45, a - 3, .8, .3), (.85, a - 10, 0, .05)], .6, 1., 13, .12, r)
    if kind == 'proud': n = N(1.5); a = v(72); y = say_(n, [(0, a, 0, .3), (.03, a, .8, .5), (.12, a, .5, .3), (.15, a + 4, .85, .5), (.25, a + 4, .5, .3), (.28, a + 7, .9, .7), (.40, a + 7, .4, .4), (.46, a + 12, 1, 1), (.80, a + 12, .8, .8), (1.3, a + 11.6, 0, .2)], 1.1, .22, 6, .04, r)
    if kind == 'brave':
        n = N(3.6); P = [(0, 67, 0, .2)]; [P.extend([(a, m - 1.2, 0, .2), (a + .06, m, g, o), (a + d, m, g * .85, o), (a + d + .12, m, 0, .3)]) for a, d, m, g, o in ((.05, .42, 67, .65, .35), (.78, .42, 75, .75, .5), (1.52, .5, 74, .95, .7), (2.26, .95, 69, 1., .8))]; y = say_(n, P, 1.1, .8, 12, .06, r); z = say_(n, P, 1.1, .0, 6, .04, r); x = np.clip((T(n) - 1.2) / .5, 0, 1); y = y * (1 - x) + z * x
    if kind == 'home': n = N(4.); P = [(0, 67, 0, .2)]; [P.extend([(a, m - .8, 0, .2), (a + .05, m, g, o), (a + d, m, g * .85, o), (a + d + .12, m, 0, .3)]) for a, d, m, g, o in ((.05, .36, 67, .7, .4), (.6, .36, 75, .8, .6), (1.15, .36, 74, .9, .7), (1.7, .4, 69, .9, .7), (2.35, .9, 72, 1., 1.))]; y = say_(n, P, 1.1, .1, 6, .04, r); return fin2(y, 'fog', .7, fade=.4)
    return fin2(y, g=.16, fade=.08)
# ---------------------------------------------------------------- the house, the boat, the lamp, hands and doors
def house(kind, i=0):
    """the Brandts' house, a very pleased appliance"""
    r = rng('house', kind); ding = lambda n, m, a, tau=.22: chime(n, m, a, tau) + chime(n, m + 12, a, tau * .5) * .35 + chime(n, m + 19, a, tau * .3) * .12
    if kind == 'in': n = N(1.3); return finish(norm(wet(sum(ding(n, m, a) for m, a in ((72, 0), (76, .13), (79, .26), (77, .39), (84, .52))), 'home', .2)), .2) * .8
    if kind == 'tick': n = N(.7); return finish(norm(wet(ding(n, 76, 0, .1) + ding(n, 79, .09, .16), 'fog', .25)), .1) * .8
    if kind == 'open': n = N(3.6); y = sum((clack(n, 520 * r.uniform(.9, 1.1), r, a, .04, 13) + body(n, r, 90, .04, a) * 1.2) for a in (.02, .19, .33, .45, .56)) * .9 + servo(n, r, 380, .7, 1.2, .3, .3) * .6 + scrape(n, 400, 3800, r, .75, 1.1, 50) * .6 + clack(n, 300, r, 1.96, .06, 13) + body(n, r, 72, .07, 1.96) * 1.6 + sum(ding(n, m, a, .4) for m, a in ((79, 2.1), (76, 2.27), (72, 2.44), (84, 2.7))) * .45; return fin2(y, g=.25, fade=.4)
def housework(sec=6.):
    """loop: every shutter and bolt in the building going round. Loud enough to be heard three gardens away, and it is"""
    n = N(sec); r = rng('house work'); t = T(n); y = sat(sum(a * np.sin(2 * np.pi * f * t + .25 * np.sin(2 * np.pi * 2 / sec * 3 * t) + r.uniform(0, 6)) for f, a in ((50, .3), (100, .45), (200, .3), (450, .2), (900, .1))), 1.6) * .45 * clfo(n, (6, 9, 13), r, .7, 1) + cfilt(noise(n, r), cbp(300, 2600, 1)) * .25
    for k in range(24): m = N(.25); cadd(y, clack(m, 480 * r.uniform(.8, 1.3), r, 0, .03, 12, .9) * .5 + body(m, r, 110, .03) * .4 + scrape(m, 1300, 6000, r, .01, .12, 70) * .5, N(k * sec / 24) + r.integers(-400, 400), r.uniform(.4, 1))
    return norm(cconv(y, room2('fog') * .3 + np.eye(1, N(1.5)).T).mean(1), .85)
def bell(i):
    """a hand bell on the boat, brass, old. The first thing for six months that means somebody is coming"""
    r = rng('boat bell'); n = N(4.6); f = 587.3; o = np.zeros(n)
    for at, g in ((.01, 1.), (.62, .8)) if i == 0 else ((.01, .9),): o += modal(n, [f * .5, f, f * 1.19, f * 1.5, f * 2, f * 2.74, f * 4.07], [2.2, 1.7, 1.3, 1., .8, .45, .2], [.35, 1, .55, .5, .6, .4, .25], r, at, .0006) * g + clack(n, 2900, r, at, .006, 7) * .12 * g
    return fin2(o, g=.6, fade=1.4, drive=1.)
def pole(i): r = rng('pole', i); n = N(2.1); y = plash(n, r, .02, .5, .025, 700, 5000) + push(n, r, .02, .2, 170, 900, .3) + body(n, r, 88, .05, .26) * .8 + push(n, r, .32, 1.2, 130, 760, .35) * 1.5; c = creak(i + 7, 130, 260, 1.1); y[N(.4):N(.4) + len(c)] += c * .30; return fin2(y + drops(n, 30, r, 1.2, .25, .7), g=.4, fade=.3)
def lap(i): r = rng('lap', i); n = N(1.6); y = push(n, r, .02, .8, 180, 1100, .3) * 1.2 + push(n, r, .55, .7, 200, 900, .4) * .7 + bubbles(n, 14, r, .1, 1.2, (350, 1200), .5, (.008, .02)); return fin2(y, g=.35, fade=.3)
def bump(i=0): r = rng('bump'); n = N(2.); y = pad(knock(1), n) * .9 + body(n, r, 70, .09, .02) * 2 + clack(n, 420, r, .05, .06, 12) * .35 + push(n, r, .1, 1., 120, 900, .2) * 1.3; c = creak(3, 110, 240, 1.2); y[N(.5):N(.5) + len(c)] += c * .35; return fin2(y, g=.3, fade=.3)
def rung(i): r = rng('rung', i); n = N(.6); f = r.uniform(300, 360); y = modal(n, [f, f * 2.4, f * 4.1, f * 6.6], [.12, .08, .05, .03], [1, .6, .4, .2], r, .004, .0012) + body(n, r, 100, .03, .004) + cloth(n, r, .05, .25, .5); return fin2(y, 'roof', .15)
def lift(i): r = rng('lift', i); n = N(1.); y = cloth(n, r, 0, .5, 1.4) + cloth(n, r, .35, .4, .8) + body(n, r, 84, .05, .42) * 1.1 + bp(noise(n, r), 420, 1900, 1) * np.exp(-((T(n) - .3) / .09) ** 2) * .9; return finish(norm(y), .1) * .85      # an effort, a coat, a weight taken
def lamp_out(i=0):
    """the last lamp: the switch of a relay, the filament ringing for a second, and what the quiet is like after"""
    r = rng('lamp out'); n = N(3.2); t = T(n); y = clack(n, 1700, r, .02, .02, 9) + body(n, r, 130, .04, .02) * 1.2 + modal(n, [2093, 3136, 4710], [.5, .35, .2], [.4, .25, .12], r, .03, .0008) + (np.sin(2 * np.pi * np.cumsum(100 * np.exp(-t / .5) + 20) / SR) + .5 * np.sin(2 * np.pi * np.cumsum(200 * np.exp(-t / .5) + 40) / SR)) * env(n, .003, .4, .02) * .6; return fin2(y, g=.5, fade=.8)
def cabdoor(up): return cabopen() if up else cabshut()
def stairs(sec=4.6):
    """behind a shut door, eleven people and one of them carried, all going up. The cab hides the join"""
    r = rng('stairs'); n = N(sec); y = lp(noise(n, r), 260, 1) * .5
    for k in range(17): at = .15 + k * .235 + r.uniform(-.04, .04); y += (body(n, r, r.uniform(78, 100), .05, at) * 1.3 + modal(n, [r.uniform(190, 240), r.uniform(420, 520)], [.06, .04], [.7, .4], r, at, .001) + cloth(n, r, at, .15, .3) + bp(noise(n, r), 300, 2600, 1) * env(n, .001, .015, at)) * (.6 + .4 * (k % 2)) * np.interp(k, [0, 3, 13, 16], [.6, 1, 1, .7])
    return fin2(y, 'cab', .5, fade=.4)
def schooldoor(i=0): r = rng('school door'); n = N(2.); y = clack(n, 460, r, .02, .05, 12) + body(n, r, 90, .05, .02) * 1.3; c = creak(5, 150, 420, 1.3); y[N(.15):N(.15) + len(c)] += c * .7; return fin2(y + clack(n, 330, r, 1.6, .06, 12) * .8 + body(n, r, 74, .07, 1.6), 'school', .35, fade=.3)
def pick_click(i=0): r = rng('pick click'); n = N(1.3); y = cloth(n, r, 0, .3, .6) + clack(n, 1900, r, .28, .012, 8) * .8 + body(n, r, 240, .012, .28) * .5 + clack(n, 2300, r, .62, .008, 8) + clack(n, 3200, r, .68, .006, 7) * .6 + chime(n, 79, .72, .16) * .4; return finish(norm(wet(y, 'fog', .15)), .15) * .9
def getup(i=0):
    """the tunnel, morning: a blanket, a boot, a strap, a rifle, the first step"""
    r = rng('get up'); n = N(3.6); y = cloth(n, r, .1, .9, 1.1) + cloth(n, r, 1.2, .5, .9) + body(n, r, 92, .04, 1.15) + scrape(n, 500, 4200, r, 1.2, .18, 50) * .5 + clack(n, 1300, r, 1.9, .02, 9) * .6 + clack(n, 820, r, 2.12, .03, 10) * .6 + pad(np.concatenate([np.zeros(N(2.8)), step('stone', 3)]), n) * 1. + cloth(n, r, 2.5, .5, .5); return finish(norm(wet(y, 'tunnel', .4)), .5) * .85
def tail2(gun, kind, i=0):
    """shots in fog do not roll away. They stop, a little late, against the houses"""
    src = (carbine if gun == 'c' else shotgun)(i); n = N((1.35 if kind == 'fog' else 1.7) * (1.15 if gun == 's' else 1)); y = pad(conv(src, room2(kind, 3 + i)), n); r = rng('tail2', gun, kind, i); f = np.stack([lp(noise(n, r) * env(n, .10, .30 if kind == 'fog' else .5), 620) for _ in (0, 1)], 1); y += f * np.sqrt((y ** 2).mean() / (f ** 2).mean()) * .5; y = hp(lp(shelf(y, 160, -4, False), 4200, 1), 85) * np.minimum(1, T(n) / .012)[:, None]; return finish(norm(comp(y, -20, 2, .004, .2), .8), .4)
