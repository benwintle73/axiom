"""The city, one hour into its murder. Loops are built circularly (FFT filters, wrapped grains) so they have no seam; one-shots carry their own distance.
One walking machine step lasts BEAT (.64 s): the marching column and the score keep the same time, which is the point."""
from machines import *
BEAT = .64
def wide(n, r, fn, seed=2): return np.stack([cfilt(noise(n, r), fn) for _ in range(seed)], 1)
def air(name, wet=.4): return space(name, 7) * wet + np.eye(1, len(space(name, 7))).T
# ---------------------------------------------------------------- beds
def city_low():
    """24 s: a whole city burning a long way off. Pressure more than sound, gusts of it, things letting go inside it"""
    n = N(24); r = rng('city low'); o = wide(n, r, lambda f: cbp(45, 260, 1)(f) * (f / 100) ** -.4) * clfo(n, (1, 2, 3, 5), r, .5, 1)[:, None] * 1.5 + wide(n, r, cbp(250, 1100, 1)) * clfo(n, (2, 3, 4, 7), r, .12, .5)[:, None] * .55
    for _ in range(9): m = N(2.2); cadd(o, pan(lp(noise(m, r), r.uniform(120, 260)) * env(m, .02, .4) * 5, r.uniform(-.8, .8)), r.integers(n), r.uniform(.25, .7))
    return norm(o, .8)
def embers():
    """14 s: hot wind pulled along the avenue, paper and embers carried in it"""
    n = N(14); r = rng('embers'); g = clfo(n, (1, 2, 3, 4), r, 0, 1) ** 1.4; o = wide(n, r, cbp(260, 1500, 1)) * (.25 + g)[:, None] + wide(n, r, cbp(2200, 7000, 1)) * (.05 + .22 * g ** 2)[:, None]
    for _ in range(110): m = N(.03); cadd(o, pan(bp(noise(m, r), 2500, 9000) * env(m, .0003, r.uniform(.001, .005)), r.uniform(-1, 1)), r.integers(n), r.uniform(.05, .6) ** 1.5)
    return norm(o, .8)
def fire():
    """10 s, mono, placed in the world: roar that flutters, wood and plastic cracking inside it"""
    n = N(10); r = rng('fire'); fl = clfo(n, range(20, 90, 7), r, .45, 1); y = cfilt(noise(n, r), lambda f: cbp(70, 620, 1)(f) * (f / 200) ** -.35) * fl * 1.7 + cfilt(noise(n, r), cbp(900, 5200, 1)) * fl ** 2 * .4
    for _ in range(210): m = N(.05); k = r.uniform(0, 1) ** 3; cadd(y, bp(noise(m, r), 900 + 2500 * r.uniform(), 9500) * env(m, .0002, r.uniform(.0008, .006)) * 4, r.integers(n), .1 + k)
    for _ in range(9): m = N(.3); cadd(y, clack(m, r.uniform(260, 700), r, 0, .02, 8) * .6 + body(m, r, 120, .03), r.integers(n), r.uniform(.3, .8))
    return norm(y, .85)
def lobby():
    """14 s: weight overhead. Dust running, a cable that still has power, the street through a broken front (that part is city_low, filtered)"""
    n = N(14); r = rng('lobby'); o = wide(n, r, cbp(90, 420, 1)) * clfo(n, (1, 2, 3), r, .5, 1)[:, None] * .6
    for _ in range(26): m = N(1.); cadd(o, pan(grains(m, 34, r, .01, r.uniform(.06, .3), (1800, 8500), .0016, .5), r.uniform(-1, 1)), r.integers(n), r.uniform(.1, .7))
    for _ in range(5): m = N(1.9); y = groan_(m, r); cadd(o, pan(y, r.uniform(-.7, .7)), r.integers(n), r.uniform(.3, .6))
    return norm(cconv(o, air('lobby')), .8)
def groan_(n, r):
    t = T(n); e = np.sin(np.pi * np.clip(t * SR / n, 0, 1)) ** .8; q = np.cumsum(r.uniform(18, 46) * (1 + .5 * np.sin(2 * np.pi * r.uniform(.3, .7) * t))) / SR; k = np.diff(np.floor(q), prepend=0) > 0; x = np.zeros(n); x[k] = r.uniform(.4, 1, k.sum()); f = np.sort(np.exp(r.uniform(np.log(80), np.log(900), 14)))
    return norm(S.fftconvolve(x * e, modal(N(.9), f, .25 * (100 / f) ** .5, (f / 90) ** -.5 * r.uniform(.3, 1, 14), r, 0, .002))[:n], .6)
def arcade():
    """16 s: a shop floor with the power off. A battery sign ticking, one tube trying to light, glass settling. Mostly the size of the room"""
    n = N(16); r = rng('arcade'); o = wide(n, r, cbp(120, 700, 1)) * clfo(n, (1, 2, 3), r, .6, 1)[:, None] * .32
    for k in range(16): m = N(.1); cadd(o, pan(clack(m, 2700, r, 0, .006, 6), .7), N(k), .06)
    for at in (3.3, 3.42, 3.6, 10.1, 10.22): m = N(.16); cadd(o, pan(sat(np.sin(2 * np.pi * 100 * T(m)), 5) * env(m, .001, .05) * .3 + clack(m, 3400, r, 0, .02, 6) * .5, -.6), N(at), .24)
    for _ in range(8): m = N(.6); q = np.exp(r.uniform(np.log(2500), np.log(7500))); cadd(o, pan(modal(m, [q, q * 1.51, q * 2.27], [.07, .04, .02], [1, .5, .3], r), r.uniform(-1, 1)), r.integers(n), r.uniform(.03, .14))
    return norm(cconv(o, air('arcade', .9)), .8)
def metro():
    """16 s: a ticket hall losing power. Transformers sag and recover; the tunnel below breathes through the floor"""
    n = N(16); r = rng('metro'); t = T(n); sag = clfo(n, (1, 2, 3, 5), r, .25, 1); o = wide(n, r, cbp(50, 330, 1)) * clfo(n, (1, 2), r, .5, 1)[:, None] * .9
    h = sum(a * np.sin(2 * np.pi * f * t + r.uniform(0, 6)) for f, a in ((50, .2), (100, .5), (200, .3), (300, .34), (500, .16), (700, .1), (1100, .06))) * sag * .22; o += st(h) * np.array([1, .7]); o += wide(n, r, cbp(900, 3500, 1)) * sag[:, None] ** 2 * .03
    for _ in range(5): m = N(.25); cadd(o, pan(clack(m, r.uniform(700, 1300), r, 0, .03, 9), r.uniform(-.8, .8)), r.integers(n), r.uniform(.05, .16))
    return norm(cconv(o, air('metro', .6)), .8)
def platform():
    """20 s: almost nothing. Tunnel air, very low, and a train cooling"""
    n = N(20); r = rng('platform'); o = wide(n, r, lambda f: cbp(40, 190, 1)(f)) * clfo(n, (1, 2, 3), r, .35, 1)[:, None] + wide(n, r, cbp(300, 900, 2)) * clfo(n, (1, 2), r, .2, 1)[:, None] * .06
    for _ in range(7): m = N(.12); cadd(o, pan(clack(m, r.uniform(1900, 3400), r, 0, .016, 7), r.uniform(.2, 1)), r.integers(n), r.uniform(.03, .1))
    return norm(cconv(o, air('platform', .6)), .8)
def march(sec=15 * BEAT):
    """hundreds of identical feet a kilometre away, exactly together, and that is what is wrong with it. 15 steps"""
    n = N(sec); r = rng('march'); o = np.zeros((n, 2))
    for k in range(15):
        for c in range(26): m = N(.35); lag = abs(r.normal(0, .012)) + c * .0016; cadd(o, pan(body(m, r, r.uniform(70, 105), .045) * 1.6 + bp(noise(m, r), 220, 2100) * env(m, .001, .016) * 1.1 + clack(m, r.uniform(500, 1100), r, 0, .015, 6) * .22, r.uniform(-.7, .7)), N(k * BEAT + lag), r.uniform(.3, 1) * (1. if k % 2 else .86))
    return norm(cfilt(cconv(o, space('avenue', 9) * .9 + np.eye(1, N(2.6)).T * .5), cbp(60, 1300, 1)), .85)
def siren(kind):
    """far emergency vehicles, each with its own habit. The engine lets them run down one after another"""
    sec, f = dict(wail=(9.6, lambda t: 640 + 330 * (.5 - .5 * np.cos(2 * np.pi * t / 4.8)) ** .8), hilo=(7.2, lambda t: np.where((t % 1.2) < .6, 435., 580.)), raid=(12.8, lambda t: 250 + 170 * (.5 - .5 * np.cos(2 * np.pi * t / 12.8)) ** .6))[kind]; n = N(sec); t = T(n); q = f(t); p = np.cumsum(q) / SR; p *= round(p[-1]) / p[-1]; p *= 2 * np.pi; r = rng('siren', kind)
    y = sat(np.sin(p) + .5 * np.sin(2 * p) + .4 * np.sin(3 * p) + .2 * np.sin(5 * p), 1.8) * clfo(n, (1, 2, 3, 5), r, .45, 1); return norm(cfilt(cconv(y, space('avenue', 12) * 1.2 + np.eye(1, N(2.6)).T * .35), cbp(260, 1900, 1)).mean(1), .8)
def caralarm():
    n = N(4.8); y = np.zeros(n); r = rng('car alarm')
    for k in range(8): m = N(.42); t = T(m); f = 820 + 60 * np.sign(np.sin(2 * np.pi * 9 * t)); y0 = sat(np.sin(2 * np.pi * np.cumsum(f) / SR) + .5 * np.sin(6 * np.pi * np.cumsum(f) / SR), 2.5) * np.clip(t / .008, 0, 1) * np.clip((.36 - t) / .02, 0, 1); cadd(y, y0, N(k * .6), 1 if k % 2 else .8)
    return norm(cconv(cfilt(y, cbp(500, 4200, 2)), air('avenue', .22)).mean(1), .8)
def tube():
    n = N(4); r = rng('tube'); t = T(n); y = sum(a * np.sin(2 * np.pi * 100 * k * t + r.uniform(0, 6)) for k, a in ((1, .4), (2, .35), (3, .3), (5, .2), (7, .14), (11, .08))); y = sat(y, 1.5) + cfilt(noise(n, r), cbp(3000, 8000)) * np.abs(np.sin(2 * np.pi * 50 * t)) ** 6 * .5 * clfo(n, (2, 5, 9), r, .1, 1); return norm(y, .7)
def shutterwork():
    """heavy roller shutter on emergency power: a motor that should have been replaced, slats biting the guides"""
    n = N(6); r = rng('shutter'); t = T(n); y = sat(sum(a * np.sin(2 * np.pi * f * t + .3 * np.sin(2 * np.pi * 3 * t) + r.uniform(0, 6)) for f, a in ((50, .3), (100, .5), (150, .4), (300, .25), (735, .2), (1470, .1))), 1.7) * .5 * clfo(n, (6, 9, 13), r, .75, 1) + cfilt(noise(n, r), cbp(260, 2400, 1)) * .35
    for k in range(24): m = N(.3); cadd(y, clack(m, 360 * r.uniform(.85, 1.2), r, 0, .05, 14, .9) * .55 + scrape(m, 1100, 6500, r, .01, .15, 60) * .7 + body(m, r, 95, .03) * .5, N(k * .25) + r.integers(-500, 500), r.uniform(.5, 1))
    return norm(cconv(y, air('arcade', .3)).mean(1), .85)
def liftwork():
    n = N(5); r = rng('lift work'); t = T(n); y = sat(sum(a * np.sin(2 * np.pi * f * t + r.uniform(0, 6)) for f, a in ((42, .4), (84, .5), (126, .3), (252, .22), (608, .2), (1216, .08))), 1.4) * .6 + cfilt(noise(n, r), cbp(140, 1200, 1)) * .4
    for k in range(10): m = N(.12); cadd(y, clack(m, 900, r, 0, .018, 7) * .3, N(k * .5))
    return norm(cconv(y, air('metro', .3)).mean(1), .8)
# ---------------------------------------------------------------- one-shots
def boomfar(i):
    """explosion some streets away: ground first, then the air, then the whole avenue answers"""
    r = rng('boom far', i); n = N(5.2); t = T(n); o = []
    for c in (0, 1): y = sat(sweep(n, 74, 30, .12) * env(n, .015, .5) * 1.4, 1.6) * .9 + lp(noise(n, r), 420, 1) * env(n, .008, .22, .05) * 6 + lp(noise(n, r), 170, 2) * clfo(n, range(5, 30, 3), r, .2, 1) * np.exp(-t / 1.3) * 5; o.append(y)
    y = np.stack(o, 1); w = conv(y, space('avenue', 30 + i))[:n]; return finish(norm(clip(norm(hp(comp(y * .5 + w * .9, -18, 2.5, .005, .3), 34), 1.3))), 1.6) * .94
def collapse(i):
    """a building lets go: floors arriving one after another, then glass, then dust that takes its time"""
    r = rng('collapse', i); n = N(7.5); o = np.zeros((n, 2)); at = .15; gap = .42
    for k in range(13): m = N(1.6); cadd(o, pan(sat(sweep(m, 95, 36, .06) * env(m, .004, .2) * 1.4, 2) + bp(noise(m, r), 90, 1500, 1) * env(m, .002, .12) * 3.4 + clack(m, r.uniform(180, 420), r, 0, .06, 14) * .4, r.uniform(-.6, .6)) if at < 5.7 else np.zeros((2, 2)), N(at), r.uniform(.4, 1) * (1 - k / 18)); at += gap * r.uniform(.6, 1.3); gap *= .87
    for c in (0, 1): o[:, c] += (lp(noise(n, r), 900, 1) * env(n, .9, 1.6) * 2.2 + grains(n, 420, r, .4, 1.4, (900, 6500), .004, .45) + bp(noise(n, r), 600, 4000) * env(n, 1.8, 1.3) * .35)
    w = conv(o, space('avenue', 33 + i))[:n]; return finish(norm(clip(norm(lp(comp(o * .5 + w * .7, -20, 2.5, .005, .3), 3800, 1), 1.3))), 1.8) * .94
def glassfall(i):
    """a window four floors up gives in and comes down in sheets"""
    r = rng('glass fall', i); n = N(3.2); o = np.zeros((n, 2)); o += st(bp(noise(n, r), 1200, 7000) * env(n, .001, .05, .01) * 1.8 + clack(n, 700, r, .01, .03, 12))
    for w0, cnt, sp in ((.55, 90, .16), (.95, 60, .2), (1.4, 26, .3)):
        for _ in range(cnt): m = N(.22); q = np.exp(r.uniform(np.log(1700), np.log(11000))); cadd(o, pan(modal(m, [q, q * 1.47, q * 2.21], [r.uniform(.01, .045), .015, .008], [1, .5, .3], r, 0, .0002) + hp(noise(m, r), 3500) * env(m, .0002, .004) * .8, r.uniform(-.9, .9)), min(n - N(.25), N(w0 + r.exponential(sp))), r.uniform(.05, .6) ** 1.4)
    w = conv(o, space('avenue', 36 + i))[:n]; return finish(norm(clip(norm(o * .8 + w * .35, 1.1))), .5) * .92
def flyover(i):
    """a heavy lifter crossing low between the towers, not one of ours"""
    r = rng('fly', i); n = N(9); t = T(n); c = 4.2; d = np.sqrt(1 + ((t - c) / .95) ** 2); dop = 1 - .11 * (t - c) / .95 / d; o = []
    for ch in (0, 1): p = 2 * np.pi * np.cumsum(dop * (58 if i % 2 else 71)) / SR; y = sat(sum(a * np.sin(k * p + ch * .4 * k) for k, a in ((1, .8), (2, .6), (3, .4), (5, .25), (8, .15))), 1.8) * .55 + bp(noise(n, r), 180, 1700, 1) * 2.2 + bp(noise(n, r), 1500, 5000) / d * 1.2 + np.sin(2 * np.pi * np.cumsum(dop * 1430) / SR) * .06 / d; y = (lp(y, 700) * (1 - 1 / d) + y / d) / d ** 1.15; o.append(y * (.62 + .38 * np.tanh((t - c) * (1 if ch else -1))))
    y = np.stack(o, 1); w = conv(y, space('avenue', 38 + i))[:n]; e = np.clip(t / 1., 0, 1); return finish(norm((y * .8 + w * .4) * e[:, None]), 1.6) * .9
def debris(i): r = rng('debris', i); n = N(1.6); y = grains(n, 150, r, .02, .32, (700, 7000), .004, .6); [y.__iadd__((clack(n, r.uniform(380, 900), r, a, .02, 9) + body(n, r, 140, .02, a)) * g) for a, g in ((.03, .7), (.28, 1.), (.43, .5), (.66, .3))]; return out(y, i, .9, .2, 'hall', .3)
def spark(i): r = rng('spark', i); n = N(.8); y = zap(n, r, .0, .12, 1500) * 2.2 + zap(n, r, .16 + r.uniform(0, .1), .3, 600) * 1.6 + clack(n, 2200, r, 0, .01, 6) * .5 + grains(n, 20, r, .1, .15, (4000, 12000), .0015, .3); return out(y, i, .9, .15, 'hall')
def phone(i=0):
    """somebody's phone, still ringing"""
    n = N(1.7); y = sum(chime(n, m, a, .09) for a, m in ((0, 83), (.12, 88), (.24, 83), (.36, 90), (.72, 83), (.84, 88), (.96, 83), (1.08, 90))); return finish(norm(hp(peak(y, 2600, 5, 1.5), 700)), .1) * .8
def doorchime(i=0): n = N(2.2); y = chime(n, 79, 0, .5) + chime(n, 74, .32, .7); return finish(norm(crush(y, 5, 5) * .3 + y), .3) * .8  # a shop greets whoever is left; the motor cannot open the door
def tunnelmoan(i):
    r = rng('moan', i); n = N(6); t = T(n); f = r.uniform(62, 84); y = sum(a * np.sin(2 * np.pi * np.cumsum(f * k * (1 + .02 * np.sin(2 * np.pi * .23 * t + i))) / SR) for k, a in ((1, .8), (1.5, .35), (2.02, .3), (3.1, .12))) + bp(noise(n, r), f * 2, f * 7) * 1.4; y *= np.sin(np.pi * np.clip(t / 5.4, 0, 1)) ** 2; return finish(norm(conv(y, space('platform', 3 + i))[:n]), 1.) * .85
def cabshut(i=0): r = rng('cab shut'); n = N(1.5); y = chime(n, 76, 0, .12) * .3 + servo(n, r, 420, .02, .95, .2, .4) * .5 + bp(noise(n, r), 300, 3000) * np.where((T(n) > .02) & (T(n) < 1.), .3, 0) + clack(n, 330, r, 1.02, .05, 14, .7) + body(n, r, 72, .08, 1.02) * 2 + bp(noise(n, r), 1500, 7000) * env(n, .01, .12, 1.08) * .8; return out(y, 0, .94, .2, 'cab', .15)
def cabopen(i=0): r = rng('cab open'); n = N(1.7); y = bp(noise(n, r), 1200, 6500) * env(n, .01, .14) * .9 + clack(n, 420, r, .05, .04, 12) * .9 + servo(n, r, 460, .1, .95, .2, .4) * .55 + bp(noise(n, r), 300, 2600) * np.where((T(n) > .1) & (T(n) < 1.05), .28, 0) + clack(n, 300, r, 1.07, .04, 12) * .6 + body(n, r, 80, .06, 1.07) + (chime(n, 74, .1, .3) + chime(n, 79, .3, .5)) * .3; return out(y, 0, .92, .2, 'cab', .2)
def cabrun(sec):
    """the security airlock and flood gate (short) or the service lift (long): sealed air, a scan or a drop, brakes"""
    lift = sec > 5; r = rng('cab run', sec); n = N(sec); t = T(n); e = np.clip(t / .5, 0, 1) * np.clip((sec - .25 - t) / .6, 0, 1); f = 88 * e ** .5 if lift else 100 * np.ones(n); y = sat(sum(a * np.sin(2 * np.pi * np.cumsum(f * k) / SR + k) for k, a in ((.5, .5), (1, .6), (2, .4), (3, .28), (6.9, .16))), 1.5) * e * .6 + bp(noise(n, r), 110, 900, 1) * e * (1.1 if lift else .7)
    if lift:
        for k in range(11): y += clack(n, r.uniform(420, 560), r, .8 + k * .66, .035, 11) * .4 + body(n, r, 90, .03, .8 + k * .66) * .4
        y += scrape(n, 350, 2600, r, sec - 1.5, 1.2, 34) * .8 + clack(n, 260, r, sec - .28, .07, 14) + body(n, r, 60, .1, sec - .28) * 2.2
    else: q = np.clip((t - .2) / 1.25, 0, 1); y += np.sin(2 * np.pi * np.cumsum(420 + 760 * np.sin(np.pi * q)) / SR) * np.sin(np.pi * q) * .13 + clack(n, 700, r, 1.55, .03, 10) * .6 + bp(noise(n, r), 1800, 7000) * env(n, .02, .16, 1.6) * .8
    return out(y, 0, .92, .25, 'cab', .15)
def shutterstart(i=0): r = rng('shutter start'); n = N(1.8); t = T(n); y = clack(n, 420, r, 0, .05, 12) + clack(n, 1300, r, .1, .02, 8) * .5 + sat(np.sin(2 * np.pi * np.cumsum(100 * (1 - np.exp(-np.maximum(0, t - .3) / .35))) / SR), 3) * env(n, .3, 1., .3) * .5 + scrape(n, 300, 3800, r, .55, 1., 40) + body(n, r, 60, .1, .56) * 2 + clack(n, 280, r, .56, .09, 14); return out(y, 0, .95, .2, 'hall', .4)
def shutterup(i=0):
    r = rng('shutter up'); n = N(4.); y = np.zeros(n)
    for k in range(17): a = .1 + k * .16; y += (clack(n, 380 * r.uniform(.85, 1.2), r, a, .045, 14, .9) * .8 + scrape(n, 900, 6500, r, a, .13, 60) * .8 + body(n, r, 92, .03, a)) * r.uniform(.6, 1)
    y += clack(n, 210, r, 2.95, .12, 16) * 1.5 + body(n, r, 54, .12, 2.95) * 3 + grains(n, 60, r, 3., .2, (900, 6000), .004, .4); return out(y, 0, .96, .22, 'hall', .5, 1.5)
def pickgun(i=0): r = rng('pick gun'); n = N(1.); y = cloth(n, r, 0, .3, 1.2) + scrape(n, 600, 4200, r, .02, .16, 60) + clack(n, 760, r, .19, .03, 11) * .8 + body(n, r, 120, .03, .19) + clack(n, 1720, r, .56, .016, 10) * .7 + clack(n, 1130, r, .66, .03, 12) * 1.1 + body(n, r, 176, .02, .66) * .6; return out(y, 0, .94, .12)
def locker(i=0): r = rng('locker'); n = N(1.5); y = clack(n, 900, r, 0, .03, 9) * .8 + scrape(n, 260, 2600, r, .1, .4, 30) * .7 + clack(n, 250, r, .52, .1, 16) * 1.1 + body(n, r, 88, .05, .52) * 1.3 + clack(n, 2100, r, .85, .02, 8) * .5 + clack(n, 1500, r, 1.02, .025, 9) * .6 + chime(n, 86, 1.12, .12) * .22; return out(y, 0, .94, .18)
def liftcall(i=0): r = rng('lift call'); n = N(1.6); y = clack(n, 1500, r, 0, .012, 8) * .8 + chime(n, 72, .06, .35) * .5 + clack(n, 320, r, .5, .06, 12) * .5 + sat(sweep(n, 60, 88, .4) * env(n, .5, .5, .5), 2) * .5; return out(y, 0, .9, .25, 'hall', .4)
def rubblehand(i=0): r = rng('hand'); n = N(3.4); y = grains(n, 170, r, .1, .9, (700, 7500), .005, .55) + scrape(n, 300, 3600, r, .4, .8, 22) * .9 + scrape(n, 400, 4200, r, 1.5, .7, 26) * .8 + body(n, r, 110, .05, 1.35) + clack(n, 620, r, 2.35, .03, 10) * .5 + cloth(n, r, 1.8, .8, .8); return out(y, 0, .9, .2, 'hall', .5)
def blackout(i=0):
    """03:17. District after district lets go: a mains hum that slides off the bottom, breakers walking towards you, one more behind you, and then you can hear how quiet a city can be"""
    r = rng('blackout'); n = N(6.5); t = T(n); o = np.zeros((n, 2)); f = 100 * np.exp(-np.maximum(0, t - .9) / .7) + 18; p = 2 * np.pi * np.cumsum(f) / SR; hum = sat(sum(a * np.sin(k * p + k) for k, a in ((1, .6), (2, .5), (3, .4), (5, .25), (7, .18), (11, .1))), 2) * np.where(t < .9, .8, np.exp(-np.maximum(0, t - .9) / .8)) * np.clip(t / .15, 0, 1); o += st(hum * .5)
    for at, g, x in ((.42, .35, -.8), (.66, .45, .7), (.86, .6, -.5), (1.02, .75, .4), (1.18, .9, -.2), (1.62, 1.5, 0)): m = N(3); q = clack(m, 190, r, 0, .11, 16, .5) * 1.1 + sat(sweep(m, 130, 34, .05) * env(m, .001, .3) * 1.6, 2.2) + bp(noise(m, r), 100, 2400) * env(m, .0008, .05) * 3; cadd(o[:n - 2], pan(q, x)[:n - N(at) - 2], N(at), g * .8)
    w = conv(o, space('avenue', 44))[:n]; return finish(norm(clip(norm(comp(hp(o * .7 + w * .5, 34), -16, 2, .004, .3), 1.3))), 2.) * .96
