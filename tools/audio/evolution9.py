"""Chapter 9, everything that is not a voice or a tune. One idea, heard all the way down: every room is the one before it with something left out.
ridge    wind that has come over eighty miles of ice, and warm water where there ought not to be any
2038     bulbs, dust, boards: a room where people worked. Its machines have rubber feet, small motors and a cord
corridor one lamp at a time. Nothing in it is in a hurry
week     clean air. Nobody has ever coughed in here
shaft    benches on rails. No sound in it was made to be heard
names    thousands of small tools, and one note
library  nothing, and your own boots in it
upstairs a tap and a hum. Then neither"""
from garden8 import *; import flood as F2
R9 = {}; C9DIR = V1.VDIR + '/c9'
def room9(kind, seed=0):
    if (kind, seed) in R9: return R9[kind, seed]
    o = []
    for c in range(2):
        r = rng('evolution-ir', kind, seed, c); j = lambda a: a * r.uniform(.92, 1.08)
        if kind == 'ridge': y = .03 * diffuse(1.8, (.9, .8, .5, .25, .12, .06, .04), r, .3) + taps(1.8, [(j(.008), .30, 1500), (j(.33), .12, 1100), (j(.81), .07, 600)], r)
        if kind == 'shop': y = .30 * diffuse(1., (.62, .66, .58, .48, .36, .22, .12), r, .007) + taps(1., [(j(.011), .5, 4200), (j(.023), .40, 3400), (j(.041), .28, 2500), (j(.066), .16, 1800)], r)
        if kind == 'tunnel': y = .60 * diffuse(2.6, (1.4, 1.6, 1.7, 1.5, 1., .5, .2), r, .004) + taps(2.6, [(j(.008), .7, 3800), (j(.0135), .6, 3200), (j(.021), .5, 2700), (j(.083), .3, 1700)], r) + modal(N(2.6), [66, 132, 199], [.5, .4, .3], [.020, .015, .010], r)
        if kind == 'cor': f = .0118; y = .40 * diffuse(2.1, (1.2, 1.3, 1.35, 1.2, .9, .5, .25), r, .012) + taps(2.1, [(f * k * r.uniform(.97, 1.03), .55 * .80 ** k, 6200 * .90 ** k + 500) for k in range(1, 14)] + [(j(.33), .16, 1500)], r)
        if kind == 'week': y = .42 * diffuse(2.4, (1.5, 1.6, 1.7, 1.7, 1.5, 1.1, .6), r, .018) + taps(2.4, [(j(.019), .5, 9500), (j(.041), .42, 8500), (j(.104), .3, 6500), (j(.128), .24, 5600)], r)
        if kind == 'shaft': y = .46 * diffuse(4., (3.6, 3.5, 3.1, 2.5, 1.8, 1., .5), r, .05) + taps(4., [(j(.029), .4, 6500), (j(.059), .36, 5200), (j(.117), .34, 4200), (j(.141), .28, 3300), (j(.28), .2, 2200)], r) + modal(N(4.), [87, 131, 203, 311], [.7, .55, .4, .3], [.006, .006, .005, .004], r)
        if kind == 'names': y = .34 * diffuse(1.5, (1.4, 1.2, .9, .6, .5, .55, .5), r, .03) + taps(1.5, [(j(.018), .4, 8000), (j(.036), .34, 8000), (j(.052), .28, 7000), (j(.21), .10, 2600)], r)
        if kind == 'lib': y = .40 * diffuse(4.4, (3.2, 3.4, 3.6, 3.5, 3., 1.9, .9), r, .06) + taps(4.4, [(j(.035), .44, 8800), (j(.070), .36, 7600), (j(.127), .34, 6400), (j(.146), .28, 5600), (j(.262), .2, 4200)], r)
        if kind == 'home': y = .24 * diffuse(.55, (.40, .38, .32, .25, .18, .11, .06), r, .004) + taps(.55, [(j(.006), .56, 4200), (j(.0125), .42, 3300), (j(.022), .28, 2500)], r)
        o.append(finish(hp(y, 45), .15))
    y = np.stack(o, 1); R9[kind, seed] = y / np.sqrt((y ** 2).sum(0).mean()); return R9[kind, seed]
def fin9(x, g=.08, kind='shop', pk=.92, fade=.05, drive=1.08): w = conv(x, room9(kind))[:len(x)]; return finish(norm(clip(norm(x + (w.mean(1) if x.ndim == 1 else w) * g, drive))), fade) * pk
def run(n, r, f0, f1, tau, at=0., h=((1, 1.), (2, .5), (3, .28), (5, .12))):
    """a motor whose power has gone, or come: f0 falls to f1"""
    t = np.maximum(0, T(n) - at); f = f1 + (f0 - f1) * np.exp(-t / tau); p = 2 * np.pi * np.cumsum(f) / SR; return sum(a * np.sin(k * p + k) for k, a in h) * (T(n) >= at)
def rub(n, r, at, f=95): return body(n, r, f, .028, at) * 1.1 + bp(noise(n, r), 500, 2400, 1) * env(n, .003, .012, at) * .55      # a rubber foot
def gate_(n, a, b, ramp=.01): t = T(n); return np.clip((t - a) / ramp, 0, 1) * np.clip((b - t) / ramp, 0, 1)
def loop_(n, f): L = n / SR; return np.round(f * L) / L      # nearest frequency that fits the loop
# ---------------------------------------------------------------- beds
def b_ridge9():
    """27 s: noon, thirty below. Two winds: one you feel, and one that is only the snow going along the ground"""
    n = N(27); r = rng('b ridge9'); g = clfo(n, (1, 2, 3, 5, 8), r, .30, 1)[:, None]; g2 = clfo(n, (2, 3, 7, 11), r, .1, 1)[:, None]
    o = wide(n, r, cbp(40, 190, 1)) * g * .85 + wide(n, r, cbp(230, 900, 1)) * g ** 1.6 * .46 + gust(n, r, 250, 540, (2, 3, 5), .78, .09) * .26 + gust(n, r, 610, 1240, (1, 3, 7), .85, .06) * .08 + wide(n, r, cbp(3400, 9800, 1)) * g2 ** 2 * .10
    for _ in range(60): m = N(r.uniform(.12, .5)); cadd(o, pan(bp(noise(m, r), 3800, 11000, 1) * np.sin(np.pi * np.arange(m) / m) ** 2, r.uniform(-1, 1)), r.integers(n), r.uniform(.02, .08))      # grains on a hood
    return norm(comp(o, -15, 2, .05, .4), .8)
def b_tun9():
    """18 s: warm water to the knee, coming the other way. The pipe has a note and the note is content"""
    n = N(18); r = rng('b tun9'); o = wide(n, r, cbp(70, 340, 1)) * clfo(n, (2, 3, 5), r, .7, 1)[:, None] * .75 + wide(n, r, cbp(420, 2100, 1)) * clfo(n, (3, 5, 8, 13), r, .55, 1)[:, None] * .26 + st(sum(a * np.sin(2 * np.pi * loop_(n, f) * T(n)) for f, a in ((66, .014), (99, .012), (198, .008))) * clfo(n, (1, 2, 3), r, .4, 1))
    for _ in range(230): cadd(o, pan(bubbles(N(.25), 3, r, 0, .16, (260, 1500), 1., (.005, .018)), r.uniform(-1, 1)), r.integers(n), r.uniform(.03, .16))
    w = np.zeros_like(o); [cadd(w, pan(drip(k % 6), r.uniform(-1, 1)), r.integers(n), r.uniform(.05, .20)) for k in range(26)]; return norm(o + w + cconv(o * .25 + w, room9('tunnel')) * .5, .8)
def b_shop9():
    """20 s: six bulbs with a real filament in each, dust, a stove going cold, boards that remember being somewhere else"""
    n = N(20); r = rng('b shop9'); t = T(n); o = np.zeros((n, 2))
    for k in range(6): a = clfo(n, (1, 2, 3, 5), r, .55, 1); y = sum(g * np.sin(2 * np.pi * f * t + r.uniform(0, 6)) for f, g in ((120, .30), (240, .22), (360, .09), (480, .06), (1080 + 120 * k, .018))) * a; o += pan(y, -.9 + .36 * k) * .16
    o += wide(n, r, cbp(60, 260, 1)) * clfo(n, (1, 2, 3), r, .6, 1)[:, None] * .34 + wide(n, r, cbp(900, 3600, 1)) * .018; w = np.zeros_like(o)
    for k in range(5): cadd(w, pan(creak(k % 3, 140 + 30 * (k % 2), 470, 1.3), r.uniform(-.9, .9)), N(1.6 + 3.8 * k + r.uniform(0, 1.2)), r.uniform(.03, .065))
    for k in range(13): f = r.uniform(1500, 3000); cadd(w, pan(modal(N(.4), [f, f * 1.61], [.05, .03], [1, .4], r, 0, .0004), .75), r.integers(n), r.uniform(.02, .06))      # the stove, ticking
    return norm(o + w + cconv(w, room9('shop')) * .4, .8)
def b_cor9():
    """25 s: sixty meters of not much. The air at the far end gets here a little after it left"""
    n = N(25); r = rng('b cor9'); t = T(n); g = clfo(n, (1, 2, 3), r, .5, 1)[:, None]; o = wide(n, r, cbp(48, 170, 1)) * g * .6 + wide(n, r, cbp(230, 460, 1)) * g ** 2 * .16 + gust(n, r, 172, 236, (1, 2, 3), .8, .05) * .07 + st(np.sin(2 * np.pi * 120 * t) * .035 + np.sin(2 * np.pi * 240 * t) * .016)
    w = np.zeros_like(o); [cadd(w, pan(lp(clack(N(.8), r.uniform(240, 520), r, 0, .05, 10) + body(N(.8), r, 72, .06), 900, 1), r.uniform(-.4, .4)), N(a), .10) for a in (3.7, 11.2, 19.9)]; [cadd(w, pan(creak(k, 200, 520, 1.2), r.uniform(-.6, .6)), N(6.4 + 8 * k), .03) for k in range(3)]; return norm(o + w + cconv(w, room9('cor')) * .9, .8)
def b_week9():
    """16 s: filtered air, going from one wall to the other, and nobody to breathe it"""
    n = N(16); r = rng('b week9'); t = T(n); o = wide(n, r, cbp(110, 900, 1)) * .55 + wide(n, r, cbp(1600, 6500, 1)) * .10 + st(sum(a * np.sin(2 * np.pi * loop_(n, f) * t + r.uniform(0, 6)) for f, a in ((117.6, .10), (235.2, .06), (352.8, .025), (705.6, .012)))) * (.85 + .15 * np.sin(2 * np.pi * 2 / 16 * t))[:, None]
    for k in range(16): cadd(o, pan(clack(N(.1), 3100, r, 0, .004, 5), .8 * (-1) ** k), N(k), .03)      # a second, exactly
    return norm(o, .8)
def b_shaft9():
    """22 s: a hole with four floors round it. The wind in it is only what the benches push"""
    n = N(22); r = rng('b shaft9'); g = clfo(n, (2, 3, 5, 9), r, .35, 1)[:, None]; o = wide(n, r, cbp(34, 150, 1)) * g * 1. + wide(n, r, cbp(180, 720, 1)) * np.roll(g, N(1.1), 0) ** 1.5 * .42 + gust(n, r, 140, 330, (2, 3, 5), .7, .08) * .24; w = np.zeros_like(o)
    for k in range(15):      # far below, a bench goes by: it comes, it is under you, it has gone
        m = N(r.uniform(1.2, 2.4)); u = np.arange(m) / m; p0 = r.choice([-1, 1]); y = bp(noise(m, r), 160, 1300, 1) * np.sin(np.pi * u) ** 2; y = y + np.sin(2 * np.pi * np.cumsum(210 + 50 * np.sin(np.pi * u)) / SR) * np.sin(np.pi * u) ** 3 * .10; a = (np.clip(p0 * (2 * u - 1), -1, 1) + 1) * np.pi / 4; cadd(w, np.stack([y * np.cos(a), y * np.sin(a)], 1), r.integers(n), r.uniform(.10, .3)); cadd(w, pan(lp(clack(N(.6), 210, r, 0, .06, 12) + body(N(.6), r, 58, .07), 1300, 1), p0 * .7), r.integers(n), r.uniform(.08, .2))
    return norm(o + w + cconv(w, room9('shaft')) * .7, .8)
def b_names9():
    """20 s: nobody here has a name for this. Each of them does one small thing, once, and they all do it at once: the sum is very nearly rain"""
    n = N(20); r = rng('b names9'); o = np.zeros((n, 2))
    for k in range(5200):
        m = N(r.uniform(.006, .03)); f = np.exp(r.uniform(np.log(1500), np.log(9500))); q = T(m); y = np.sin(2 * np.pi * f * q) * np.exp(-q / r.uniform(.0008, .004)) if k % 3 else bp(noise(m, r), f * .7, min(f * 1.5, 18000), 1) * np.exp(-q / .002) * 2; cadd(o, pan(y, r.uniform(-1, 1)), r.integers(n), r.uniform(.04, 1.) ** 3 * .5)
    for k in range(26): m = N(.7); cadd(o, pan(servo(m, r, r.uniform(900, 2600), .02, r.uniform(.2, .6), .1, .8), r.uniform(-1, 1)), r.integers(n), r.uniform(.01, .05))
    e = clfo(n, (3, 5, 8, 13), r, .55, 1)[:, None]; return norm(o * e + wide(n, r, cbp(50, 160, 1)) * .10 + cconv(o * e, room9('names')) * .16, .8)
def b_lib9():
    """23 s: there is something in it. There has to be, or you would think that you had gone deaf: a light under a floor, and fifty meters of ice"""
    n = N(23); r = rng('b lib9'); t = T(n); o = wide(n, r, cbp(28, 90, 1)) * clfo(n, (1, 2, 3), r, .5, 1)[:, None] * .5 + st(np.sin(2 * np.pi * loop_(n, 100) * t) * .03 + np.sin(2 * np.pi * loop_(n, 200.4) * t) * .018) + wide(n, r, cbp(2400, 7000, 1)) * .006; w = np.zeros_like(o)
    for a, i, g in ((5.2, 0, .11), (16.8, 1, .08)): cadd(w, pan(creak(i, 38, 110, 2.6), -.4 + .9 * i), N(a), g)
    return norm(o + w + cconv(w, room9('lib')) * 1.2, .8)
def b_home9():
    """19 s: two little rooms built by something that had read about them, with a glacier for a roof"""
    n = N(19); r = rng('b home9'); g = clfo(n, (1, 2, 3), r, .6, 1)[:, None]; o = wide(n, r, cbp(36, 130, 1)) * g * .5 + wide(n, r, cbp(200, 520, 1)) * g ** 2 * .05; w = np.zeros_like(o)
    for k, (a, lo, hi, g_) in enumerate(((2.8, 40, 120, .09), (8.9, 170, 460, .035), (13.6, 48, 150, .07), (17., 180, 480, .03))): cadd(w, pan(creak(k % 3, lo, hi, 2.2 if lo < 100 else 1.2), r.uniform(-.8, .8)), N(a), g_)
    return norm(o + w + cconv(w, room9('home')) * .3, .8)
# ---------------------------------------------------------------- loops that stand somewhere
def spring9():
    """10 s: a warm river the width of a door, falling out of a rock into snow"""
    n = N(10); r = rng('spring9'); y = cfilt(noise(n, r), cbp(320, 2600, 1)) * clfo(n, (7, 11, 15, 19), r, .7, 1) * .9 + cfilt(noise(n, r), cbp(2600, 9000, 1)) * clfo(n, (5, 9, 14), r, .5, 1) * .22 + cfilt(noise(n, r), cbp(90, 300, 1)) * .4
    for _ in range(700): m = N(.09); cadd(y, bubbles(m, 1, r, .001, .008, (300, 2600), 1., (.004, .018)), r.integers(n), r.uniform(.05, .4) ** 1.2)
    return norm(y, .8)
def hum9():
    """7 s: an old fridge, a lamp, and the wire between them. You only hear it when it stops"""
    n = N(7); r = rng('hum9'); t = T(n); y = sum(a * np.sin(2 * np.pi * f * t + r.uniform(0, 6)) for f, a in ((60, .30), (120, .5), (180, .20), (240, .24), (360, .13), (48, .12), (96, .08), (480, .08), (720, .04), (960, .02))) * (.9 + .1 * np.sin(2 * np.pi * 3 / 7 * t)) + cfilt(noise(n, r), cbp(300, 1800, 1)) * .10; return norm(y, .8)
def tap9():
    """8 s: a kitchen tap on a steel sink, not turned on very far"""
    n = N(8); r = rng('tap9'); y = cfilt(noise(n, r), cbp(1100, 6800, 1)) * clfo(n, (9, 14, 21, 33), r, .72, 1) * .6 + cfilt(noise(n, r), cbp(240, 1000, 1)) * clfo(n, (5, 9, 16), r, .6, 1) * .35; y = y + cfilt(noise(n, r), lambda f: sum(1 / (1 + ((f - q) / (q * .012)) ** 2) for q in (412, 688, 1130, 1790))) * .9      # the sink
    for _ in range(520): m = N(.07); cadd(y, bubbles(m, 1, r, .001, .006, (900, 4200), 1., (.003, .010)), r.integers(n), r.uniform(.04, .30))
    return norm(y, .8)
def flame9():
    """11 s: one candle. If you can hear this, nothing else in the room is on"""
    n = N(11); r = rng('flame9'); y = cfilt(noise(n, r), cbp(60, 320, 1)) * clfo(n, range(20, 80, 9), r, .3, 1) * .5
    for _ in range(30): m = N(.03); cadd(y, bp(noise(m, r), 1500, 9000) * env(m, .0002, r.uniform(.0005, .002)) * 3, r.integers(n), .04 + .3 * r.uniform() ** 3)
    return norm(y, .8)
def flap(r, f=1450, g=1.): m = N(.09); return (clack(m, f, r, 0, .007, 7) * .8 + body(m, r, 240, .010) * .7 + bp(noise(m, r), 1800, 7000, 1) * env(m, .0004, .004) * .5) * g
def blur9():
    """4 s: the counter in the shaft. Eighteen numbers a second: a card in the spokes of a bicycle"""
    n = N(4); r = rng('blur9'); y = np.zeros(n); [cadd(y, flap(r, 1500 + 70 * (k % 3)), k * n // 72, (1., .7, .84, .62)[k % 4]) for k in range(72)]; return norm(y + cfilt(noise(n, r), cbp(700, 3600, 1)) * .10, .8)
def blank9():
    """6 s: wheels with nothing on their faces, going round because that is what is done. No click: there is no number to stop at"""
    n = N(6); r = rng('blank9'); t = T(n); y = cfilt(noise(n, r), cbp(900, 5200, 1)) * (.6 + .4 * np.sin(2 * np.pi * 31 * t)) * (.8 + .2 * np.sin(2 * np.pi * 2 * t / 6)) * .5 + sum(a * np.sin(2 * np.pi * f * t + r.uniform(0, 6)) for f, a in ((310, .14), (465, .08), (930, .04))); return norm(y, .8)
def slide9():
    """5 s: half a ton of bench going along two rails, because you were behind it"""
    n = N(5); r = rng('slide9'); t = T(n); y = cfilt(noise(n, r), cbp(120, 700, 1)) * clfo(n, (5, 10, 15), r, .7, 1) * 1. + cfilt(noise(n, r), cbp(1500, 5200, 1)) * .16 + sum(a * np.sin(2 * np.pi * f * t + .8 * np.sin(2 * np.pi * 5 * t)) for f, a in ((196, .22), (392, .14), (588, .07), (1176, .03)))
    for k in range(20): cadd(y, clack(N(.2), 520 + 40 * (k % 3), r, 0, .012, 8) * .5 + body(N(.2), r, 88, .02), N(k * .25), .20)
    return norm(y, .8)
def hoist9():
    """4 s: a hoist that has only ever carried parts"""
    n = N(4); r = rng('hoist9'); t = T(n); y = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((98, .3), (196, .32), (294, .24), (588, .12), (784, .08))) * (.85 + .15 * np.sin(2 * np.pi * 7 * t)) + cfilt(noise(n, r), cbp(200, 1700, 1)) * .4
    for k in range(24): cadd(y, clack(N(.2), 700 + 90 * (k % 2), r, 0, .010, 8), k * n // 24, .22)
    return norm(y, .8)
def cord9():
    """6 s: a gray cord as thick as your wrist, being pulled over a floor of glass. Something at the other end of it is paying attention"""
    n = N(6); r = rng('cord9'); e = clfo(n, (5, 8, 13, 21), r, .25, 1); y = cfilt(noise(n, r), cbp(240, 1300, 1)) * e * .9 + cfilt(noise(n, r), cbp(1800, 5200, 1)) * e ** 2 * .22
    for _ in range(46): m = N(.2); cadd(y, body(m, r, r.uniform(110, 190), .02, .004) + bp(noise(m, r), 500, 2400, 1) * env(m, .004, .016) * .5, r.integers(n), r.uniform(.08, .30))
    return norm(y, .8)
def merc9():
    """8 s: standing near it. A servo that corrects itself the way a man shifts his weight, and in the chest an old fan. The left side is a little behind the right"""
    n = N(8); r = rng('merc9'); t = T(n); y = sum(a * np.sin(2 * np.pi * loop_(n, f) * t + 1.2 * np.sin(2 * np.pi * 2 / 8 * t + q)) for f, a, q in ((73, .22, 0), (146.5, .28, 1), (219, .16, 2), (438, .09, 0), (657, .04, 1))) + cfilt(noise(n, r), cbp(350, 1500, 1)) * .34
    for a, g in ((.9, .6), (2.7, .4), (5.1, .55), (6.6, .35)): cadd(y, servo(N(.5), r, r.uniform(260, 340), 0, .34, .3, .5), N(a), g * .5); cadd(y, servo(N(.5), r, 205, 0, .30, .5, .5), N(a + .21), g * .4)
    return norm(y, .8)
def grate9():
    """6 s: the arms of the week, between two jobs"""
    n = N(6); r = rng('armhum9'); t = T(n); y = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((110, .2), (220, .24), (330, .16), (660, .08), (1100, .05))) + cfilt(noise(n, r), cbp(900, 4000, 1)) * .22; [cadd(y, servo(N(.8), r, r.uniform(420, 620), 0, r.uniform(.2, .5), .15, .5), N(a), .35) for a in (.3, 1.4, 2.2, 3.5, 4.1, 5.2)]; return norm(y, .8)
def river9():
    """9 s: the nearest hundred of them. Feet like pencils, and each is carrying something sharp and being careful with it"""
    n = N(9); r = rng('river9'); y = np.zeros(n)
    for _ in range(1500): m = N(.05); f = r.uniform(1400, 5200); cadd(y, modal(m, [f, f * 1.63], [.006, .003], [1, .5], r, 0, .0003), r.integers(n), r.uniform(.05, 1.) ** 2.4)
    for _ in range(40): cadd(y, servo(N(.5), r, r.uniform(700, 1900), 0, r.uniform(.12, .4), .1, .7), r.integers(n), r.uniform(.03, .16))
    for _ in range(26): m = N(.5); f = r.uniform(2800, 5200); cadd(y, modal(m, [f, f * 1.41, f * 2.2], [.10, .06, .03], [1, .5, .3], r, 0, .0005), r.integers(n), r.uniform(.04, .16))      # one blade against another, by accident
    return norm(y + cfilt(noise(n, r), cbp(1800, 7000, 1)) * clfo(n, (4, 7, 11), r, .4, 1) * .07, .8)
# ---------------------------------------------------------------- the ridge and the way in
def bell9(i=0):
    """ding, dong. Two brass bars, a real button, a wooden box behind it. It has never been rung before"""
    r = rng('bell9'); n = N(4.6); y = clack(n, 1900, r, .0, .008, 7) * .35 + body(n, r, 210, .02) * .3
    for a, f, g in ((.03, 659.3, 1.), (.62, 523.3, 1.05)): y = y + modal(n, np.array([1, 2.756, 5.404, 8.93]) * f, [1.25, .55, .2, .08], [1, .42, .22, .08], r, a, .0011) * g + modal(n, [f * 1.003], [1.1], [.3], r, a, .0011) * g + clack(n, 1200, r, a, .008, 6) * .16
    return fin9(y + clack(n, 1700, r, .56, .008, 7) * .25, .10, 'ridge', fade=1.2)
def fdoor9(i):
    """the front door: a brass latch, a rubber seal letting go of the cold, a slab of oak. Shut: the wind stops, as if someone had put a hand over it"""
    r = rng('fdoor9', i); n = N(2.6 if i == 0 else 2.2); t = T(n)
    if i == 0: y = clack(n, 1150, r, .0, .016, 9) * .9 + clack(n, 820, r, .09, .02, 9) * .8 + bp(noise(n, r), 300, 2600, 1) * env(n, .03, .09, .16) * .9 + pad(late(creak(0, 160, 420, 1.2), .26), n) * .22 + bp(noise(n, r), 140, 800, 1) * np.clip((t - .2) / .4, 0, 1) * np.exp(-np.maximum(0, t - .6) / .6) * .6
    else: y = bp(noise(n, r), 140, 900, 1) * np.clip(t / .3, 0, 1) * np.clip((.42 - t) / .08, 0, 1) * .7 + body(n, r, 68, .08, .42) * 2.8 + clack(n, 330, r, .42, .05, 12) * 1. + bp(noise(n, r), 200, 1400, 1) * env(n, .002, .05, .43) * .8 + clack(n, 1050, r, .50, .016, 9) * .7
    return fin9(y, .12, fade=.4)
def leaf9(i):
    """a door from 2038: a knob that wants turning, and hinges that somebody used to oil"""
    r = rng('leaf9', i); n = N(1.9); y = (clack(n, 1500, r, .0, .010, 8) * .5 + scrape(n, 1200, 4200, r, .02, .10, 60) * .4 + clack(n, 900, r, .15, .018, 9) * .9 + pad(late(creak(i % 3, 230, 560, 1.1), .24), n) * .16 + bp(noise(n, r), 160, 900, 1) * env(n, .12, .2, .24) * .35) if i < 2 else body(n, r, 92, .05, .02) * 1.9 + clack(n, 420, r, .02, .04, 11) + clack(n, 1100, r, .06, .014, 8) * .7
    return fin9(y, .14, fade=.3)
def batt9(k, i=0):
    r = rng('batt9', k)
    if k == 'die': n = N(2.2); t = T(n); y = sum((clack(n, r.uniform(2600, 3900), r, a, .004, 5) * .5 + np.sin(2 * np.pi * 2400 * t) * env(n, .001, .012, a) * .06) for a in (.0, .11, .16, .42, .47, .80, 1.34)) + run(n, r, 940, 120, .5, .1) * np.exp(-t / .55) * .05 + clack(n, 1500, r, 1.36, .01, 7) * .5      # it goes in a small way, and then altogether
    if k == 'swap': n = N(3.4); y = cloth(n, r, .0, .5, .9) + cloth(n, r, .35, .4, .6) + sum(scrape(n, 1500, 5200, r, .85 + .17 * j, .13, 110) * .5 for j in range(4)) + clack(n, 1700, r, 1.55, .010, 8) * .6 + scrape(n, 800, 3400, r, 1.7, .22, 40) * .5 + clack(n, 1100, r, 1.98, .016, 9) + body(n, r, 220, .018, 1.98) * .8 + clack(n, 1320, r, 2.12, .012, 8) * .7 + sum(scrape(n, 1500, 5200, r, 2.42 + .16 * j, .12, 110) * .5 for j in range(4)) + clack(n, 1900, r, 3.06, .008, 7) * .5
    if k == 'on': n = N(.7); y = clack(n, 1450, r, .0, .010, 8) + body(n, r, 260, .012) * .5 + clack(n, 2100, r, .035, .007, 7) * .6 + np.sin(2 * np.pi * 3100 * T(n)) * env(n, .001, .05, .04) * .05
    return fin9(y, .10, fade=.15)
def wade9(i):
    """a knee, then the water it moved"""
    r = rng('wade9', i); n = N(1.05); return fin9(F2.push(n, r, .0, .42, 120, 900, .3) * 1.7 + F2.plash(n, r, .05, .5, .03, 700, 4600) + F2.drops(n, 16, r, .16, .4, .7) + bubbles(n, 30, r, .04, .7, (260, 1300), .5, (.006, .018)), .22, 'tunnel', fade=.3)
# ---------------------------------------------------------------- 2038
def clack9(i):
    """one number"""
    r = rng('clack9', i); n = N(.9); y = pad(flap(r, 1180, .5), n) + pad(late(flap(r, 1420), .055), n) + pad(late(flap(r, 980, .35), .11), n) + modal(n, [612, 1490], [.10, .05], [.18, .10], r, .055); return fin9(y, .16, fade=.2)
def stuck9(i): r = rng('stuck9', i); n = N(1.1); return fin9(scrape(n, 900, 3600, r, .0, .12, 40) * .5 + clack(n, 1250, r, .11, .006, 6) * .5 + scrape(n, 700, 2600, r, .3, .1, 40) * .3 + clack(n, 1000, r, .42, .006, 6) * .25, .5, 'lib', fade=.4)
def drop9(i=0):
    """it has been halfway between two numbers since October. It makes up its mind"""
    r = rng('drop9'); n = N(4.2); return fin9(scrape(n, 700, 2600, r, .0, .16, 30) * .35 + pad(late(flap(r, 760, 1.4), .2), n) + body(n, r, 128, .05, .2) * 1.4 + modal(n, [404, 911, 1630], [.35, .2, .1], [.3, .2, .1], r, .2) + pad(late(flap(r, 620, .4), .3), n), .9, 'lib', fade=1.4)
def may9(k, i=0):
    r = rng('may9', k)
    if k == 'wait': n = N(1.7); y = chime(n, 72, .0, .30, a=.012) * .7 + chime(n, 74, .24, .55, a=.012) * .7 + sum(np.sin(2 * np.pi * f * T(n)) * env(n, .02, .5, .24) * a for f, a in ((120, .03),))      # it has asked. It does not go up at the end much: it is not going to push you
    else: n = N(2.6); y = clack(n, 640, r, .0, .025, 10) + body(n, r, 130, .04) * 1.3 + clack(n, 980, r, .14, .015, 8) * .5 + sum(chime(n, m, a, .6, a=.01) * g for m, a, g in ((74, .30, .5), (77, .46, .5), (81, .62, .55), (65, .62, .4)))
    return fin9(sat(peak(y, 1100, 3, 1.), 1.2), .14, fade=.5)
def ax9(i=0): n = N(1.); return fin9(peak(bp(chime(n, 72, .0, .16, a=.008) * .8 + chime(n, 79, .14, .3, a=.008), 200, 5200, 1), 1300, 2.5, 1.), .12, 'week', fade=.3)      # it still knocks
def u_wake9(i):
    """a person-shaped thing from before anybody was afraid of them: it finds its feet the way you would after a nap"""
    r = rng('u wake9', i); n = N(3.2); y = clack(n, 760, r, .0, .02, 9) * .6 + run(n, r, 60, 132, .5, .05) * np.clip(T(n) / .4, 0, 1) * np.clip((3.2 - T(n)) / 1., 0, 1) * .12 + sum(servo(n, r, 230 + 34 * k, .25 + .5 * k, .55, .45, .6) * .42 for k in range(4)) + pad(late(creak(1, 180, 460, 1.1), .5), n) * .18 + rub(n, r, 1.62) * .9 + rub(n, r, 2.12) * 1. + chime(n, 77, 2.5, .18, a=.01) * .28 + cloth(n, r, .3, 1., .25); return fin9(y, .12, fade=.4)
def u_step9(i): r = rng('u step9', i); n = N(.55); return fin9(servo(n, r, r.uniform(250, 290), .0, .20, .4) * .26 + rub(n, r, .12, r.uniform(84, 98)) * 1.1 + servo(n, r, 320, .2, .16, .4) * .14, .10, fade=.12)
def u_hold9(i): r = rng('u hold9', i); n = N(1.2); return fin9(cloth(n, r, .0, .24, 1.2) + body(n, r, 120, .04, .08) * 1.2 + servo(n, r, 190, .06, .45, .6, .5) * .4 + cloth(n, r, .3, .5, .6) + clack(n, 1100, r, .13, .01, 7) * .3, .08, fade=.2)
def u_taut9(i):
    """nine meters of cloth-covered cord, and that was all of it"""
    r = rng('u taut9', i); n = N(1.7); t = T(n); y = bp(noise(n, r), 600, 3000, 1) * np.clip(t / .16, 0, 1) * np.clip((.2 - t) / .03, 0, 1) * .5 + body(n, r, 88, .05, .19) * 1.8 + modal(n, [92, 184, 277, 371, 640], [.30, .24, .18, .12, .06], [.35, .45, .35, .25, .2], r, .19, .003) * (1 + .3 * np.sin(2 * np.pi * 9 * t)) + clack(n, 700, r, .2, .02, 9) * .7 + pad(late(creak(i % 3, 210, 560, .9), .3), n) * .4 + servo(n, r, 210, .22, .8, .9, .3) * .4; return fin9(y, .12, fade=.4)
def u_plug9(i):
    r = rng('u plug9', i); n = N(3.); t = T(n); y = clack(n, 720, r, .0, .02, 10) + body(n, r, 170, .025) * 1.1 + zap(n, r, .004, .07, 1400) * .8 + run(n, r, 214, 24, .55, .03) * np.exp(-t / .6) * .42 + sum(clack(n, r.uniform(500, 900), r, a, .02, 8) * .35 for a in (.5, .82, 1.3)) + rub(n, r, 1.55, 78) * .9 + cloth(n, r, 1.5, .5, .5) + body(n, r, 70, .06, 1.9) * 1. + clack(n, 480, r, 1.9, .04, 10) * .5; return fin9(y, .12, fade=.5)
def u_lie9(i=0):
    """the old one gets up on the bench, straightens its legs, and folds its hands. Nobody told it to"""
    r = rng('u lie9', i); n = N(4.2); y = pad(creak(0, 150, 420, 1.4), n) * .3 + body(n, r, 96, .05, .3) * 1.1 + clack(n, 430, r, .3, .03, 10) * .4 + sum(servo(n, r, 236 - 22 * k, .4 + .62 * k, .6, .5, .6) * .36 for k in range(4)) + body(n, r, 84, .06, 1.5) * 1.1 + body(n, r, 104, .04, 2.2) * .7 + clack(n, 900, r, 2.95, .012, 8) * .4 + clack(n, 860, r, 3.06, .012, 8) * .35 + run(n, r, 130, 30, .5, 3.05) * np.exp(-np.maximum(0, T(n) - 3.05) / .35) * .16 + chime(n, 72, 3.1, .3, a=.02) * .16; return fin9(y, .14, fade=.7)
# ---------------------------------------------------------------- the corridor
def lamp9(i):
    """a bulb the size of a pear: a relay a long way off, then the wire in it, singing for a moment"""
    r = rng('lamp9', i); n = N(1.5); t = T(n); y = clack(n, 520 + 50 * i, r, .0, .03, 10) * .8 + body(n, r, 112, .035) * 1. + modal(n, np.array([2210, 3390, 5120]) * r.uniform(.94, 1.06), [.30, .18, .08], [.12, .08, .05], r, .02, .001) + np.sin(2 * np.pi * 120 * t) * np.clip(t / .05, 0, 1) * np.exp(-t / .5) * .16; return fin9(y, .30, 'cor', fade=.4)
def late9(i=0):
    """it opens when he would have got here"""
    r = rng('late9'); n = N(3.8); t = T(n); y = clack(n, 360, r, .0, .05, 12) * 1. + body(n, r, 76, .06) * 1.6 + servo(n, r, 122, .2, 2.3, .4, .3) * .7 + bp(noise(n, r), 120, 900, 1) * np.clip((t - .2) / .3, 0, 1) * np.clip((2.6 - t) / .3, 0, 1) * .5 + sum(clack(n, 640, r, .3 + .19 * k, .01, 7) * .16 for k in range(12)) + body(n, r, 62, .08, 2.56) * 1.9 + clack(n, 300, r, 2.56, .06, 12) * .8; return fin9(y, .32, 'cor', fade=.7)
def stool9(i): r = rng('stool9', i); n = N(1.7); return fin9(cloth(n, r, .0, .4, 1.) + body(n, r, 104, .035, .22) * .9 + pad(late(creak(i % 3, 260, 640, 1.), .2), n) * .42 + clack(n, 560, r, .24, .02, 9) * .3 + cloth(n, r, .6, .5, .4), .22, 'cor', fade=.3)
def o_ask9(i=0):
    """a rifle coming up to a shoulder, at a speed that you could describe as considerate; and two notes with a space after them"""
    r = rng('o ask9', i); n = N(1.8); return fin9(servo(n, r, 246, .0, .62, .35, .5) * .5 + clack(n, 760, r, .6, .02, 9) * .5 + body(n, r, 130, .025, .6) * .5 + chime(n, 72, .82, .13) * .55 + chime(n, 77, 1.02, .32) * .55, .26, 'cor', fade=.4)
def o_aside9(i=0): r = rng('o aside9', i); n = N(2.1); return fin9(chime(n, 77, .0, .13) * .45 + chime(n, 72, .18, .3) * .45 + servo(n, r, 230, .25, .6, .35, .5) * .45 + clack(n, 520, r, .86, .025, 9) * .5 + rub(n, r, 1.0, 82) * 1. + servo(n, r, 270, 1.05, .3, .4) * .24 + rub(n, r, 1.42, 86) * .9, .26, 'cor', fade=.4)
# ---------------------------------------------------------------- the week
def armmove9(i):
    r = rng('armmove9', i); n = N(1.3); f = r.uniform(300, 380); return fin9(servo(n, r, f, .0, .5, .15, .35) * .8 + servo(n, r, f * 1.5, .12, .36, .12, .4) * .4 + clack(n, 900, r, .52, .02, 9) * .7 + body(n, r, 96, .03, .52) * .9 + steam8(n, r, .55, .10, .35), .22, 'week', fade=.3)
def weld9(i):
    r = rng('weld9', i); n = N(1.4); d = r.uniform(.5, .85); return fin9(zap(n, r, .0, d, 1500, (1400, 11000)) * 1.6 + sat(np.sin(2 * np.pi * 120 * T(n)) + .7 * np.sin(2 * np.pi * 360 * T(n)), 4.) * gate_(n, .0, d) * .16 + clack(n, 1300, r, d + .02, .01, 7) * .4 + sum(clack(n, r.uniform(3000, 6000), r, a, .004, 5) * r.uniform(.05, .2) for a in d + r.exponential(.14, 12) if a < 1.3), .2, 'week', fade=.3)
def armbreak9(i):
    """an elbow the size of a car engine lets go, and the arm finds the floor"""
    r = rng('armbreak9', i); n = N(4.4); t = T(n); y = friedlander(n, .008, 1.1, .001) * 1.6 + clack(n, 300, r, .0, .12, 14) * 1.6 + zap(n, r, .01, .5, 900) * 1.2 + run(n, r, 410, 40, .4, .02) * np.exp(-t / .5) * .35 + rust(n, r, .1, 1.1, (120, 700), g=.9) + body(n, r, 47, .16, 1.24) * 3.2 + clack(n, 150, r, 1.24, .24, 16) * 1.5 + clack(n, 380, r, 1.30, .1, 12) * .7 + clack(n, 240, r, 1.72, .1, 12) * .6 + body(n, r, 60, .08, 1.72) * 1.2 + zap(n, r, 2.3, .2, 500) * .5 + zap(n, r, 3.0, .1, 500) * .3; return fin9(y, .34, 'week', fade=1.2, drive=1.4)
def breaker9(i=0):
    """a breaker twelve feet up. Then the hall, which has never been switched off, finds out what that is like"""
    r = rng('breaker9'); n = N(6.); t = T(n); y = friedlander(n, .006, 1.1, .001) * 1.4 + zap(n, r, .0, .45, 1700, (900, 9000)) * 2. + clack(n, 260, r, .06, .09, 14) * 1.4 + body(n, r, 58, .12, .06) * 2.4 + run(n, r, 236, 18, 1.3, .1) * np.exp(-t / 1.5) * .5 + bp(noise(n, r), 110, 1400, 1) * np.exp(-np.maximum(0, t - .1) / 1.1) * (t > .1) * .5 + sum(clack(n, r.uniform(420, 800), r, a, .03, 10) * .5 for a in (.7, .95, 1.4)) + sum(glass(n, [r.uniform(2400, 5200) for _ in range(2)], r, a, .05, .08) for a in (.2, .34, .5)); return fin9(y, .5, 'week', fade=2., drive=1.3)
def slot9(i=0): r = rng('slot9'); n = N(1.6); return fin9(clack(n, 880, r, .0, .016, 9) * .8 + servo(n, r, 380, .04, .5, .1, .3) * .6 + scrape(n, 600, 3800, r, .05, .5, 90) * .35 + body(n, r, 80, .05, .56) * 1.4 + clack(n, 420, r, .56, .04, 11) * .8, .22, 'week', fade=.4)
def hstart9(i=0): r = rng('hstart9'); n = N(2.2); return fin9(clack(n, 440, r, .0, .05, 12) * 1. + body(n, r, 74, .06) * 1.6 + run(n, r, 20, 98, .5, .15, ((1, .5), (2, .7), (3, .5), (6, .25), (8, .12))) * np.clip((T(n) - .15) / .5, 0, 1) * np.clip((2.2 - T(n)) / .7, 0, 1) * .25 + rust(n, r, .2, .8, (160, 700), g=.35) + cloth(n, r, .1, .6, .6) + clack(n, 900, r, .5, .012, 8) * .4, .24, 'shaft', fade=.6)
def hstop9(i=0): r = rng('hstop9'); n = N(2.6); return fin9(run(n, r, 98, 14, .3, .0) * np.exp(-T(n) / .3) * .5 + body(n, r, 52, .11, .34) * 2.6 + clack(n, 210, r, .34, .09, 14) * 1.2 + clack(n, 620, r, .46, .04, 10) * .6 + rust(n, r, .5, .6, (140, 600), g=.3), .3, 'shaft', fade=.8)
# ---------------------------------------------------------------- nine hundred
def slidego9(i): r = rng('slidego9', i); n = N(1.); return fin9(clack(n, 480 + 60 * i, r, .0, .03, 11) * .9 + body(n, r, 82, .04) * 1.4 + servo(n, r, 300, .02, .5, .15, .3) * .5 + scrape(n, 900, 4200, r, .02, .3, 90) * .3, .24, 'shaft', fade=.25)
def slidestop9(i): r = rng('slidestop9', i); n = N(1.4); return fin9(body(n, r, 60, .08) * 2.2 + clack(n, 290 + 30 * i, r, .0, .07, 13) * 1.1 + clack(n, 760, r, .05, .03, 10) * .5, .3, 'shaft', fade=.4)
def land9(i): r = rng('land9', i); n = N(1.7); return fin9(body(n, r, 56, .08) * 2.4 + clack(n, 250, r, .002, .08, 13) * .9 + modal(n, [146, 239, 371, 520], [.22, .18, .13, .08], [.6, .5, .3, .2], r, .0, .002) + rub(n, r, .06) * .8 + cloth(n, r, .02, .35, .8) + clack(n, 1300, r, .11, .02, 8) * .25, .26, 'shaft', fade=.5)
# ---------------------------------------------------------------- no names
def bright(n, r, at, f=None, g=1.): f = f or r.uniform(2600, 5400); return modal(n, [f, f * 1.42, f * 2.31, f * 3.1], [.16, .10, .05, .03], [1, .5, .3, .15], r, at, .0004) * g
def riv9(k, i=0):
    r = rng('riv9', k, i); feet = lambda n, c, a, b, g: sum(modal(n, [f, f * 1.6], [.006, .003], [1, .5], r, q, .0003) * r.uniform(.2, 1.) for f, q in zip(r.uniform(1500, 4800, c), np.sort(r.uniform(a, b, c)))) * g
    if k == 'in': n = N(3.6); y = feet(n, 170, .0, 1.5, .5) + servo(n, r, 1200, .3, .7, .1) * .12 + feet(n, 26, 1.7, 3., .3) + bright(n, r, .7, g=.15) + bright(n, r, 1.3, g=.10)      # a clearing one person wide, and then they go on as if it had always been there
    if k == 'near': n = N(.9); u = T(n) / .9; y = (feet(n, 34, .0, .8, .8) + bp(noise(n, r), 1800, 7000, 1) * .22 + servo(n, r, r.uniform(1100, 1700), .1, .6, .1) * .2) * np.sin(np.pi * u) ** 1.5 + bright(n, r, .42, g=.10)
    if k == 'bump': n = N(1.1); y = body(n, r, 150, .03) * 1.5 + clack(n, 1500, r, .0, .014, 8) * .7 + cloth(n, r, .0, .25, .8) + bright(n, r, .012, g=.35) + feet(n, 24, .16, .6, .6) + servo(n, r, 1500, .2, .22, .1) * .25
    if k == 'take': n = N(3.4); y = cloth(n, r, .0, .3, 1.) + servo(n, r, 900, .05, .3, .1) * .3 + sum(clack(n, f, r, a, .012, 8) * g + bright(n, r, a, g=.08) for a, f, g in zip(.42 + np.cumsum([0, .21, .13, .19, .09, .11, .17, .08, .07, .13, .06, .16, .10, .08]), (2300, 1500, 1900, 900, 2600, 1300, 2100, 1700, 2500, 1100, 2200, 1600, 2800, 1400), (.9, .7, .7, .9, .5, .7, .6, .5, .5, .8, .5, .6, .4, .7))) + scrape(n, 1800, 7000, r, 1.2, .3, 150) * .4 + scrape(n, 2200, 8000, r, 1.7, .3, 170) * .35 + feet(n, 90, .3, 3., .3)      # nobody has ever taken it apart that fast. Nobody has ever been that sure of it
    if k == 'give': n = N(3.); y = sum(clack(n, f, r, a, .012, 8) * g for a, f, g in ((.0, 1400, .5), (.09, 2100, .5), (.18, 1700, .6), (.27, 2400, .6), (.36, 1200, .8), (.45, 1900, .6), (.54, 910, 1.))) + body(n, r, 150, .02, .54) * .7 + clack(n, 2350, r, .95, .007, 8) * .8 + clack(n, 1500, r, 1.05, .012, 9) * .9 + body(n, r, 130, .03, 1.62) * 1. + cloth(n, r, 1.55, .4, .9) + bright(n, r, .57, 3136, .22) + feet(n, 40, 1.9, 2.9, .4)
    if k == 'mend': n = N(3.8); q = [.25 + .043 * j for j in range(30)] + [1.75 + .036 * j for j in range(34)]; y = sum(clack(n, 2900 + 200 * (j % 2), r, a, .003, 5) * .35 for j, a in enumerate(q)) + bp(noise(n, r), 2400, 8000, 1) * (gate_(n, .22, 1.56) + gate_(n, 1.72, 3.)) * (.5 + .5 * np.sin(2 * np.pi * 23 * T(n))) * .22 + servo(n, r, 1350, .2, 1.4, .1, .3) * .14 + servo(n, r, 1500, 1.7, 1.35, .1, .3) * .14 + cloth(n, r, .0, .3, .8) + cloth(n, r, 3.05, .4, .6) + clack(n, 3400, r, 3.1, .006, 6) * .7      # a row, a row back, and the thread bitten off
    return fin9(y, .14, 'names', fade=min(.5, n / SR * .3))
# ---------------------------------------------------------------- the library
def stepL9(i):
    """your own boots, on glass, in the largest quiet room there has ever been"""
    r = rng('stepL9', i); n = N(1.7); y = clack(n, r.uniform(520, 640), r, .002, .012, 9) * .8 + body(n, r, r.uniform(98, 118), .024, .002) * 1.1 + bp(noise(n, r), 900, 4600, 1) * env(n, .001, .008, .002) * .6 + (clack(n, r.uniform(700, 900), r, .085, .008, 7) * .3 + bp(noise(n, r), 1200, 5200, 1) * env(n, .003, .016, .085) * .4); return fin9(y, .12, 'lib', fade=.6)
def mstep9(foot, i):
    """R: a man's weight in bare metal. L: the same, and heavier, and it does not quite clear the floor. That is his ankle. It wanted to get it right"""
    r = rng('mstep9', foot, i); L = foot == 'L'; n = N(1.6); a = .30 if L else .03; y = servo(n, r, 236 if L else 262, .0, a + .1, .5 if L else .3, .5) * .30 + body(n, r, 60 if L else 74, .07 if L else .05, a) * (2.4 if L else 1.6) + clack(n, r.uniform(380, 430) if L else r.uniform(520, 580), r, a, .035, 11) * (1. if L else .8) + modal(n, [812, 1490, 2230], [.14, .09, .05], [.14, .10, .06], r, a)
    if L: y = y + scrape(n, 700, 4200, r, .02, .27, 46) * .75 + clack(n, 940, r, a + .09, .016, 8) * .4
    return fin9(y, .16, 'lib', fade=.5)
def mtell9(i):
    """a head goes over to one side, and one lamp gets brighter. Half a second: that is how long you have to be somebody else"""
    r = rng('mtell9', i); n = N(.9); t = T(n); u = np.clip(t / .5, 0, 1); f = 880 * 2 ** (u * 5 / 12); y = servo(n, r, 330, .0, .20, .2, .5) * .5 + clack(n, 1500, r, .19, .008, 7) * .4 + np.sin(2 * np.pi * np.cumsum(f) / SR) * u ** 1.4 * np.clip((.56 - t) / .05, 0, 1) * .34 + np.sin(2 * np.pi * np.cumsum(f * 2.003) / SR) * u ** 2 * np.clip((.56 - t) / .05, 0, 1) * .12; return fin9(y, .10, 'lib', fade=.2)
def mguess9(i):
    """of course you did"""
    r = rng('mguess9', i); n = N(1.2); return fin9(clack(n, 620, r, .0, .03, 11) * 1. + body(n, r, 88, .05) * 1.4 + chime(n, 70, .02, .10) * .5 + chime(n, 65, .14, .34) * .6 + servo(n, r, 420, .0, .18, .2) * .4, .14, 'lib', fade=.3)
def mwrong9(i):
    """it had already started. Everything in it has to stop at once, and none of it was built to"""
    r = rng('mwrong9', i); n = N(2.); t = T(n); y = run(n, r, 520, 70, .06, .0) * np.exp(-t / .10) * .7 + body(n, r, 64, .06, .05) * 1.8 + clack(n, 340, r, .05, .06, 13) * 1.1 + scrape(n, 500, 3800, r, .0, .16, 50) * .8 + sum(clack(n, 1500 + 130 * (k % 4), r, .30 + .058 * k + (.05 if k % 5 == 4 else 0), .006, 6) * (.5 - .02 * k) for k in range(16)) + sum(np.sin(2 * np.pi * f * t) * gate_(n, a, a + .05, .004) * .10 for a, f in ((.30, 1245), (.42, 988), (.54, 1245), (.66, 932), (.78, 1109), (.9, 784))); return fin9(y, .14, 'lib', fade=.4)
def mlook9(i):
    """looking you up"""
    r = rng('mlook9', i); n = N(1.7); y = sum(clack(n, r.uniform(1900, 2700), r, a, .004, 5) * r.uniform(.2, .5) for a in np.sort(r.uniform(.0, 1.4, 30))) + sum(np.sin(2 * np.pi * r.choice([932, 1109, 1245, 1397]) * T(n)) * gate_(n, a, a + .035, .004) * .10 for a in np.arange(.04, 1.4, .11)) + servo(n, r, 280, .1, 1.1, .7, .3) * .16; return fin9(y, .14, 'lib', fade=.3)
def mbreak9(i):
    """1 the gun arm. 2 the knee that was right. 3 the plate over what it has instead of a heart. Every one of them something it had copied"""
    r = rng('mbreak9', i); n = N(3.4); t = T(n); f = (330, 250, 180)[i]; y = friedlander(n, .007 + .003 * i, 1.1, .001) * 1.5 + clack(n, f, r, .0, .12, 15) * 1.6 + clack(n, f * 2.7, r, .01, .06, 11) * .7 + body(n, r, 70 - 9 * i, .10) * 2.4 + zap(n, r, .01, .35, 1100) * 1.1 + rust(n, r, .08, .7, (150, 800), g=.9) + run(n, r, 380 - 70 * i, 40, .35, .05) * np.exp(-t / .4) * .35 + sum(clack(n, r.uniform(700, 2300), r, a, .03, 9) * r.uniform(.2, .5) for a in (.42, .61, .78, 1.02, 1.2)) + (body(n, r, 50, .12, 1.) * 2.2 + clack(n, 230, r, 1., .1, 13) if i == 1 else 0) + (modal(n, [142, 287, 431, 690], [1.1, .8, .5, .3], [.7, .5, .3, .2], r, .02, .002) if i == 2 else 0)
    return fin9(y, .34, 'lib', fade=1., drive=1.35)
def mstill9(i=0): r = rng('mstill9'); n = N(3.); t = T(n); return fin9(run(n, r, 146, 73, .5, .0) * np.exp(-t / .9) * .4 + servo(n, r, 210, .0, .7, .4) * .4 + body(n, r, 72, .06, .7) * 1.2 + clack(n, 520, r, .7, .03, 10) * .5 + clack(n, 1300, r, 1.5, .008, 7) * .25 + clack(n, 1300, r, 2.2, .008, 7) * .18, .2, 'lib', fade=.8)
def hands9(i=0): r = rng('hands9'); n = N(2.); return fin9(body(n, r, 170, .025, .0) * 1. + bp(noise(n, r), 700, 3600, 1) * env(n, .002, .02) * .7 + cloth(n, r, .0, .3, .5) + body(n, r, 190, .02, .52) * .8 + bp(noise(n, r), 900, 4200, 1) * env(n, .002, .018, .52) * .6 + modal(n, [221, 540, 1012], [.5, .3, .16], [.16, .10, .06], r, .52, .002) + pad(late(creak(1, 220, 560, .9), .8), n) * .2, .3, 'lib', fade=.6)
def kick9(i): r = rng('kick9', i); n = N(1.1); return fin9(body(n, r, 120, .03, .02) * 1.4 + clack(n, 560 + 60 * i, r, .02, .03, 11) * .8 + modal(n, [287, 702, 1240], [.3, .18, .1], [.2, .12, .08], r, .02, .002) + cloth(n, r, .0, .4, .9), .16, 'lib', fade=.3)      # it does something. It does not help
def throat9(i):
    r = rng('throat9', i); n = N(2.6 if i == 0 else 1.6)
    if i == 0: y = servo(n, r, 190, .0, .30, .4, .4) * .8 + clack(n, 480, r, .28, .04, 11) * 1. + body(n, r, 92, .06, .28) * 1.8 + cloth(n, r, .24, .4, 1.4) + servo(n, r, 130, .5, 1.6, .7, .3) * .6 + rust(n, r, .7, 1.2, (170, 700), g=.35) + bp(noise(n, r), 500, 2100, 1) * env(n, .02, .12, .34) * .5      # the last of your breath, going out
    else: y = servo(n, r, 170, .0, .2, .4) * .5 + cloth(n, r, .1, .4, 1.2) + body(n, r, 70, .07, .5) * 1.8 + clack(n, 700, r, .5, .02, 9) * .4 + cloth(n, r, .5, .5, .9)
    return fin9(y, .2, 'lib', fade=.5)
def call9(i=0):
    """a breath. A person takes one before saying a thing that they have never said"""
    r = rng('call9'); n = N(1.2); t = T(n); e = np.clip(t / .5, 0, 1) ** 1.3 * np.clip((.62 - t) / .05, 0, 1); return fin9((bp(noise(n, r), 700, 2600, 1) + bp(noise(n, r), 2800, 5600, 1) * .5) * e * (.8 + .2 * np.sin(2 * np.pi * 27 * t)) + cloth(n, r, .0, .4, .2), .06, 'lib', fade=.1)
def mstop9(i=0):
    """nothing it has recorded matches. Every motor stops where it is. The fan in the chest goes on a little longer, out of habit"""
    r = rng('mstop9'); n = N(5.2); t = T(n); return fin9(run(n, r, 300, 60, .05, .0) * np.exp(-t / .07) * .8 + clack(n, 430, r, .06, .05, 12) * 1. + body(n, r, 66, .06, .06) * 1.6 + run(n, r, 146, 40, 1.4, .1) * np.exp(-t / 1.3) * .30 + bp(noise(n, r), 350, 1500, 1) * np.exp(-t / 1.6) * .22 + sum(clack(n, 1400, r, a, .006, 6) * g for a, g in ((.9, .4), (1.7, .3), (3., .2))), .3, 'lib', fade=1.4)
def pull9(i=0):
    """a red handle that is two people heavy. It gives a little, it gives all at once, and then a whole floor of light goes home"""
    r = rng('pull9'); n = N(8.); t = T(n); y = rust(n, r, .0, .9, (140, 620), (8, 22), 1.2) + pad(creak(2, 130, 380, 1.2), n) * .3 + clack(n, 190, r, .98, .14, 16) * 1.7 + body(n, r, 46, .16, .98) * 3.2 + zap(n, r, .99, .12, 1300) * .8 + run(n, r, 200, 16, 1.8, 1.02) * np.exp(-np.maximum(0, t - 1.02) / 1.9) * .55 + sum(clack(n, 300 - 14 * k, r, 1.5 + .42 * k, .06, 11) * .7 + body(n, r, 64, .06, 1.5 + .42 * k) * 1. for k in range(7)); return fin9(y, .6, 'lib', fade=2.4, drive=1.25)
def socks9(i=0):
    """twenty steps, in socks, two at a time"""
    r = rng('socks9'); n = N(3.4); y = np.zeros(n); a = .0
    for k in range(12): y = y + (body(n, r, r.uniform(92, 120), .03, a + .01) * 1.1 + bp(noise(n, r), 250, 1500, 1) * env(n, .003, .02, a + .01) * .7) * r.uniform(.7, 1.) + (pad(late(creak(k % 3, 240, 600, .5), a), n) * .10 if k % 4 == 1 else 0); a += r.uniform(.17, .23) if k != 8 else .5
    return fin9(y, .4, 'lib', fade=.6)
def coat9(k, i=0):
    """wooden toggles, wool loops, cold hands"""
    r = rng('coat9', k); tog = lambda n, a, g=1.: cloth(n, r, a, .24, .5 * g) + clack(n, r.uniform(780, 980), r, a + .20, .010, 7) * .5 * g + clack(n, r.uniform(1000, 1200), r, a + .27, .007, 6) * .3 * g
    if k == 'wrong': n = N(2.9); y = cloth(n, r, .0, .7, 1.1) + tog(n, .7) + tog(n, 1.25) + tog(n, 1.8) + cloth(n, r, 2.3, .4, .5)
    if k == 'undo': n = N(1.9); y = sum(cloth(n, r, a, .18, .5) + clack(n, r.uniform(800, 1000), r, a + .1, .009, 7) * .45 for a in (.0, .3, .56)) + cloth(n, r, .95, .6, .9)
    if k == 'right': n = N(3.6); y = cloth(n, r, .0, .5, .8) + sum(tog(n, a, 1.05) for a in (.4, .95, 1.5, 2.05)) + cloth(n, r, 2.55, .7, 1.) + body(n, r, 130, .04, 2.72) * .35      # and a hand laid flat on it, to see that it is shut
    return fin9(lp(y, 6500, 1), .10, 'lib', fade=.4)
# ---------------------------------------------------------------- upstairs
def tapon9(i): r = rng('tapon9', i); n = N(1.3); return fin9(scrape(n, 900, 3400, r, .0, .16, 60) * .5 + pad(creak(i, 700, 1500, .4), n) * .2 + F2.plash(n, r, .16, 1.1, .05, 800, 6500) + bp(noise(n, r), 900, 6000, 1) * np.clip((T(n) - .16) / .1, 0, 1) * np.clip((1.3 - T(n)) / .8, 0, 1) * .5 + modal(n, [412, 688, 1130], [.2, .14, .08], [.3, .2, .1], r, .17, .002), .12, 'home', fade=.5)
def tapoff9(i=0): r = rng('tapoff9'); n = N(2.6); return fin9(bp(noise(n, r), 1000, 6000, 1) * np.clip((.3 - T(n)) / .3, 0, 1) * .5 + pad(creak(0, 700, 1500, .4), n) * .25 + clack(n, 900, r, .3, .012, 8) * .4 + sum(pad(late(drip(k), a), n) * g for k, a, g in ((0, .5, .7), (1, .95, .55), (3, 1.8, .4))), .14, 'home', fade=.4)
def kill9(k, i=0):
    r = rng('kill9', k)
    if k == 'lamp': n = N(3.); sq = lambda a, f: whistle(n, a, .22, lambda u: f * (1 + .25 * u), .12, (1, .5, .3), .6) + scrape(n, 1600, 5200, r, a, .22, 120) * .35; y = sq(.05, 1500) + sq(.42, 1560) + sq(.78, 1480) + clack(n, 1500, r, 1.08, .008, 7) * .5 + sum(modal(n, [2680, 4120], [.10, .05], [.3, .2], r, a, .0006) for a in (1.12, 1.16)) + body(n, r, 220, .02, 1.75) * .4 + modal(n, [1980, 3310], [.08, .05], [.3, .15], r, 1.75, .001)      # glass in a thread, and a hot bulb put down on wood
    if k == 'speaker': n = N(2.); y = clack(n, 1700, r, .0, .008, 7) * .4 + clack(n, 2300, r, .35, .008, 8) * 1. + clack(n, 1250, r, .362, .012, 8) * .6 + body(n, r, 74, .05, .365) * 1.3 + bp(noise(n, r), 300, 2600, 1) * env(n, .001, .03, .365) * .8 + clack(n, 2250, r, .95, .008, 8) * 1. + clack(n, 1220, r, .962, .012, 8) * .6
    if k == 'toaster': n = N(2.6); y = scrape(n, 500, 2600, r, .0, .25, 50) * .5 + clack(n, 720, r, .28, .02, 10) + body(n, r, 170, .025, .28) * .9 + clack(n, 980, r, .8, .03, 11) * .9 + modal(n, [1046, 1570, 2350], [.35, .25, .15], [.4, .25, .15], r, .8, .0008) + sum(modal(n, [1240 + 30 * q], [.05], [.3], r, .82 + .045 * q, .0008) for q in range(6)) + body(n, r, 130, .035, 1.6) * .9 + clack(n, 640, r, 1.6, .03, 10) * .6
    if k == 'fuse': n = N(4.6); t = T(n); y = sum(scrape(n, 700, 3000, r, .05 + .26 * q, .2, 70) * .55 for q in range(3)) + clack(n, 900, r, .92, .014, 9) * 1. + body(n, r, 140, .03, .92) * .9 + sum(a * np.sin(2 * np.pi * np.cumsum(f * (1 - .62 * np.clip((t - .93) / .9, 0, 1) ** 1.5)) / SR) for f, a in ((60, .4), (120, .5), (240, .2))) * np.clip((t - .0) / .05, 0, 1) * np.exp(-np.maximum(0, t - .93) / .32) * .5 + clack(n, 300, r, 1.5, .05, 10) * .3 + body(n, r, 82, .05, 1.5) * .6      # and the hum, which you had stopped hearing, stops
    return fin9(y, .10, 'home', fade=.5)
def candle9(i=0):
    r = rng('candle9', i)
    if i == 0: n = N(2.8); t = T(n); y = scrape(n, 2200, 8000, r, .10, .20, 160) * .9 + bp(noise(n, r), 900, 8500, 1) * env(n, .015, .16, .30) * 1.5 + bp(noise(n, r), 90, 500, 1) * env(n, .03, .3, .32) * 1.2 + sum(clack(n, r.uniform(2500, 6000), r, a, .003, 5) * .15 for a in r.uniform(.4, 2., 9)) + clack(n, 2400, r, .0, .005, 6) * .2
    else: n = N(1.); y = bp(noise(n, r), 400, 2600, 1) * np.sin(np.pi * np.clip(T(n) / .3, 0, 1)) ** 1.5 * .8 + clack(n, 4200, r, .3, .004, 5) * .08
    return fin9(y, .08, 'home', fade=.3)
def click9(i=0):
    """the smallest sound in the chapter, and the only one that matters. A relay, the size of a fingernail, in a chest"""
    r = rng('click9'); n = N(1.4); return fin9(clack(n, 2150, r, .0, .005, 7) * 1. + clack(n, 1180, r, .0012, .010, 8) * .7 + body(n, r, 310, .010) * .5 + modal(n, [412, 873, 1530], [.09, .06, .04], [.22, .16, .08], r, .001), .16, 'home', fade=.4)
def liblight9(i): r = rng('liblight9', i); n = N(3.); t = T(n); return fin9(clack(n, 330 - 20 * i, r, .0, .06, 13) * 1.1 + body(n, r, 58, .09) * 2.2 + np.sin(2 * np.pi * 200.4 * t) * np.clip(t / .1, 0, 1) * np.exp(-t / .7) * .14 + sum(clack(n, r.uniform(2400, 4200), r, a, .006, 6) * .2 for a in (.07, .13, .24)), .6, 'lib', fade=1.1)
def tail9(gun, kind, i=0): src = (carbine if gun == 'c' else shotgun)(i); L = dict(ridge=2.4, shop=1.1, tunnel=2.4, cor=1.9, week=2.3, shaft=3.8, names=1.6, lib=4., home=.8)[kind] * (1.1 if gun == 's' else 1); n = N(L); y = pad(conv(pad(src, n), room9(kind, 7 + i)), n); y = hp(shelf(y, 170, -2, False), 70) * np.minimum(1, T(n) / .010)[:, None]; return finish(norm(comp(y, -20, 2, .004, .2), .8), L * .4)
