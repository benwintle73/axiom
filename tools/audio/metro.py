"""Chapter 3, under the city: the sound of size. A small dry lamp-circle of noise around you, and then the room answers, four seconds later, from sixty metres away. Everything here is made to be thrown into a long room, so it is short, hard and dry; the engine's convolvers do the rest.
stalker   never an instrument, only evidence: a pad that takes hold of the ceiling, grit, a tick of metal cooling. It is heard when it is loose, not when it is there
power     each switch is a chain: iron, relay, relay, relay, lamp, lamp, lamp. A lit room hums a warm A flat; a dark one has only air in it
works     turbines from standstill: loops played at the speed of the shaft, so three thumps a second become a note
home      people heard as people are heard through a wall: tune and rhythm, no words
defence   three ways in, three materials: rails and ballast (west), an iron grille and claws (north), stone steps and the street (stairs)"""
import os, subprocess; from flood import *; import voices as V1
C3DIR = V1.VDIR + '/c3'; RM = {}
def raw(k, tail=.05): x = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f'{C3DIR}/{k}.flac', '-af', 'aresample=48000:filter_size=64', '-f', 'f32le', '-ac', '1', '-'], capture_output=True, check=True).stdout, '<f4').astype(float); return hp(np.concatenate([np.zeros(N(.02)), x, np.zeros(N(tail))]), 60)
def room3(kind, seed=0):
    """rooms of chapter 3"""
    if (kind, seed) in RM: return RM[kind, seed]
    o = []
    for c in range(2):
        r = rng('metro-ir', kind, seed, c); j = lambda a: a * r.uniform(.94, 1.06)
        if kind == 'drain': y = .7 * diffuse(2.6, (2.1, 2.3, 2.4, 2.1, 1.5, .85, .4), r, .02) + taps(2.6, [(j(.0292) * k, .6 * .8 ** k, 8000 * .86 ** k + 500) for k in range(1, 9)] + [(j(.082), .4, 5000), (j(.165), .22, 3000)], r) * .9      # wet concrete, five metres high, standing water for a floor
        if kind == 'brick': y = .55 * diffuse(2.3, (2., 1.9, 1.7, 1.35, .95, .55, .25), r, .012) + taps(2.3, [(j(.0145), .6, 8000), (j(.031), .55, 6500), (j(.064), .4, 4800), (j(.097), .3, 3800), (j(.18), .26, 2600), (j(.36), .2, 1700), (j(.71), .12, 1100)], r) * 1.1      # sooty brick eats the top; both ends give it back
        if kind == 'train': y = .6 * diffuse(.6, (.55, .45, .38, .32, .27, .2, .13), r, .0008) + taps(.6, [(j(.0088), .8, 9000), (j(.0121), .6, 8000), (j(.0177), .5, 7000), (j(.06), .25, 3000)], r) + modal(N(.6), [86, 131, 197, 274, 391], [.16, .14, .11, .08, .06], [.03, .03, .024, .018, .012], r)
        if kind == 'works': y = .6 * diffuse(3.4, (3.3, 3.2, 3., 2.5, 1.8, 1.05, .5), r, .035) + taps(3.4, [(j(.053), .6, 7000), (j(.105), .5, 5600), (j(.158), .36, 4200), (j(.21), .3, 3300), (j(.42), .16, 2000)], r) * 1.2 + modal(N(3.4), [143, 211, 318, 467, 702], [.7, .6, .5, .4, .3], [.012, .012, .010, .008, .005], r)      # iron inside stone: the casings sing a little after everything
        if kind == 'station': y = .62 * diffuse(5.4, (5.2, 5.4, 5.2, 4.5, 3.3, 1.8, .75), r, .07) + taps(5.4, [(j(.047), .5, 8500), (j(.088), .42, 7500), (j(.142), .34, 6200), (j(.21), .32, 5000), (j(.33), .36, 3800), (j(.52), .22, 2600), (j(.84), .13, 1800)], r) * 1.25      # sixty metres of tile and stone and nobody in it
        if kind == 'home': y = .6 * diffuse(2.3, (2.5, 2.2, 1.8, 1.4, 1., .62, .3), r, .03) + taps(2.3, [(j(.023), .5, 6500), (j(.047), .42, 5500), (j(.088), .3, 4500), (j(.15), .22, 3400)], r)      # the same vault with washing in it, and beds, and two hundred coats
        if kind == 'cab': y = space('cab', 3)[:, c]
        o.append(finish(hp(y, 45), .06))
    y = np.stack(o, 1); RM[kind, seed] = y / np.sqrt((y ** 2).sum(0).mean()); return RM[kind, seed]
def inr(x, kind='brick', g=.12, k=0): w = conv(x, room3(kind, k))[:len(x)]; return x + (w.mean(1) if x.ndim == 1 else w) * g
def fin3(x, g=.10, kind='brick', pk=.92, fade=.05, drive=1.12): return finish(norm(clip(norm(inr(x, kind, g), drive))), fade) * pk
def rust(n, r, at, dur, f=(140, 900), rate=(14, 40), g=1.):
    """iron that does not want to: stick-slip through a plate"""
    m = N(dur); return np.concatenate([np.zeros(N(at)), groan_(m, r) * g, np.zeros(n)])[:n] if N(at) < n else np.zeros(n)
def tone(n, f, at, a, tau, r, h=((1, 1.), (2, .4), (3, .2))): return sum(g * np.sin(2 * np.pi * f * k * T(n) + r.uniform(0, 6)) for k, g in h) * env(n, a, tau, at)
# ---------------------------------------------------------------- the Stalker
def sk_step(i):
    """a pad taking hold overhead: contact, a dry finger of metal, and the grip letting go again. Nothing electric in it, or you would know where to look"""
    r = rng('sk step', i); n = N(.46); y = body(n, r, r.uniform(135, 165), .024, .02) * .8 + clack(n, r.uniform(1150, 1450), r, .02, .011, 7, .7) * .55 + clack(n, r.uniform(2700, 3300), r, .034, .006, 6) * .32 + bp(noise(n, r), 900, 5200, 1) * env(n, .0008, .007, .021) * .8 + bp(noise(n, r), 1800, 7000) * env(n, .012, .009, .17) * .30 + clack(n, 1900, r, .19, .005, 5) * .16
    return fin3(y + grains(n, 34, r, .04, .12, (2200, 9500), .0012, .34), .05, 'brick')
def sk_tick(i): r = rng('sk tick', i); n = N(.6); f = r.uniform(2300, 3900); y = sum(modal(n, [f * q, f * q * 1.58, f * q * 2.4], [.05, .03, .015], [1, .45, .2], r, a, .00025) * g for a, g, q in ((.004, 1., 1.), *(((r.uniform(.09, .24), .5, .94),) if i % 2 else ()))); return fin3(y + bp(noise(n, r), 2500, 9000) * env(n, .0002, .0018, .004) * .5, .05)
def dust(i):
    """what it knocks loose, arriving: a hiss of fines and then the crumbs, on stone"""
    r = rng('dust', i); n = N(1.7); y = bp(noise(n, r), 3200, 10500, 1) * env(n, .12, .32) * .16 * (.6 + .4 * np.abs(lp(r.standard_normal(n), 30, 1)) * 8) + grains(n, 190, r, .02, .30, (1700, 9500), .0014, .5)
    for _ in range(7): a = .04 + r.exponential(.25); g = r.uniform(.2, .7); y += sum(clack(n, r.uniform(1500, 3200), r, a + q, .006, 5) * g * k for q, k in ((0, 1), (r.uniform(.07, .12), .45), (r.uniform(.16, .2), .2)) if a + q < 1.5)
    return fin3(y, .05, fade=.3)
def sk_drop(i):
    """it lets go: four grips at once, and then the air it is coming through. No voice, no motor. The gap before it lands is yours"""
    r = rng('sk drop', i); n = N(.95); t = T(n); y = sum(clack(n, r.uniform(1000, 1500), r, .004 + k * .013, .016, 9) for k in range(4)) * .7 + body(n, r, 120, .03, .01) * 1.1 + zap(n, r, .0, .05, 1500, (2500, 9000)) * .7; e = np.clip((t - .03) / .42, 0, 1) ** 2.2 * np.clip((.62 - t) / .16, 0, 1); f = noise(n, r)
    y += (bp(f, 300, 1100, 1) * (1 - np.clip(t / .5, 0, 1)) + bp(f, 900, 4200, 1) * np.clip(t / .5, 0, 1)) * e * 2.6 + grains(n, 40, r, .02, .2, (2500, 9500), .0012, .3); return fin3(y, .1, 'works', fade=.2)
def sk_land(i): r = rng('sk land', i); n = N(.8); y = body(n, r, 66, .07, .0) * 2.2 + sat(sweep(n, 150, 52, .03) * env(n, .001, .09), 2) * .8 + sum(clack(n, r.uniform(620, 980), r, .002 + .016 * k, .024, 10, .8) * .6 for k in range(3)) + scrape(n, 700, 5200, r, .05, .16, 60) * .7 + servo(n, r, 1250, .12, .2, .5) * .25 + grains(n, 60, r, .02, .15, (1500, 8000), .0016, .4); return fin3(y, .08, fade=.2)
def sk_show(i):
    """the cloak tears: something in front of you stops being the wall behind it"""
    r = rng('sk show', i); n = N(1.05); t = T(n); f = 6200 * np.exp(-t / .16) + 520; g = np.sin(2 * np.pi * np.cumsum(f) / SR) + .5 * np.sin(2 * np.pi * np.cumsum(f * 1.503) / SR) + .3 * np.sin(2 * np.pi * np.cumsum(f * 2.02) / SR); y = g * env(n, .004, .20) * .42 * (.55 + .45 * np.sign(np.sin(2 * np.pi * np.cumsum(38 + 60 * np.exp(-t / .1)) / SR))) + zap(n, r, .0, .36, 1300, (1800, 10000)) * 1.3 + tone(n, 116.5, .02, .02, .28, r) * .35 + tone(n, 123.5, .02, .03, .24, r) * .3; return fin3(y, .12, 'works', fade=.25)
def sk_hide(i): x = sk_show(i + 5)[:N(.62)][::-1]; return finish(lp(x, 5200, 1) * np.clip(T(len(x)) / .3, 0, 1), .03) * .8
def sk_strike(i):
    """one blow: a spring let off, a blade the length of an arm, and it rings after"""
    r = rng('sk strike', i); n = N(.85); t = T(n); e = np.exp(-((t - .13) / .055) ** 2); f = noise(n, r); y = clack(n, 1700, r, .003, .02, 9) * .8 + servo(n, r, 1900, .0, .1, .5) * .4 + (bp(f, 500, 2200, 1) + bp(f, 2200, 8000, 1) * 1.1) * e * 3.4 + modal(n, [2140, 3370, 4910, 7230], [.16, .12, .08, .04], [.5, .4, .3, .2], r, .15, .001) * .5 + scrape(n, 1800, 9000, r, .15, .12, 90) * .5; return fin3(y, .1, 'works', fade=.2)
def sk_foot(i): r = rng('sk foot', i); n = N(.36); y = body(n, r, 96, .035, .008) * 1.2 + clack(n, r.uniform(820, 1050), r, .008, .014, 8, .8) * .6 + clack(n, r.uniform(2300, 2900), r, .03, .007, 6) * .3 + scrape(n, 1200, 6500, r, .05, .07, 80) * .3; return fin3(y, .05)
def sk_fall(i):
    """what falls down is only a machine: thin legs, a casing, and a light going out"""
    r = rng('sk fall', i); n = N(1.7); t = T(n); y = body(n, r, 70, .06, .05) * 1.9 + sum((clack(n, r.uniform(480, 1500), r, a, r.uniform(.02, .05), 11) * .8 + body(n, r, 130, .02, a) * .6) * g for a, g in ((.05, 1.), (.17, .8), (.26, .9), (.41, .5), (.55, .55), (.83, .3))) + scrape(n, 500, 4800, r, .2, .5, 36) * .6 + zap(n, r, .08, .4, 500) * 1.1; f = 900 * np.exp(-np.maximum(0, t - .3) / .35) + 90; y += np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .05, .4, .3) * .28 + chime(n, 63, .92, .22, -.06) * .28 + grains(n, 80, r, .1, .3, (1500, 8000), .0016, .35); return fin3(y, .12, 'works', fade=.4)
def sk_roof(i):
    """heard from inside the carriage: a drum with somebody on it, and every loose panel answering"""
    r = rng('sk roof', i); n = N(.62); y = body(n, r, 84, .06, .006) * 1.7 + modal(n, np.array([128, 196, 287, 431, 655, 903]) * r.uniform(.97, 1.03), [.15, .12, .1, .07, .05, .03], [.9, 1, .8, .6, .4, .25], r, .006, .002) * .75 + clack(n, 1300, r, .006, .01, 7) * .3 + scrape(n, 900, 5200, r, .07, .09, 70) * .5 + sum(clack(n, r.uniform(1900, 3600), r, a, .005, 5) * .14 for a in r.uniform(.04, .3, 5)); return fin3(y, .3, 'train', fade=.12)
def sk_off(i=0): r = rng('sk off'); n = N(1.9); y = pad(sk_roof(9), n) * 1.3 + modal(n, [71, 128, 196, 287, 431], [.5, .4, .3, .2, .12], [1, .9, .7, .5, .3], r, .01, .003) * .8 + pad(np.concatenate([np.zeros(N(.62)), sk_land(7)]), n) * .5 + rust(n, r, .1, 1.1, g=.4) + pad(np.concatenate([np.zeros(N(.3)), dust(9)]), n) * .22; return fin3(y, .25, 'train', fade=.5)
# ---------------------------------------------------------------- Line 4
def groan3(i): r = rng('carriage', i); n = N(1.6); y = rust(n, r, 0, 1.4, g=1.) + pad(modal(N(.7), [212, 340, 587], [.2, .14, .08], [.3, .2, .12], r, .3), n) * .5; return fin3(y, .2, 'train', fade=.3)
def pebble(i):
    """a piece of the wall that has been waiting six months"""
    r = rng('pebble', i); n = N(1.1); y = np.zeros(n); a, g, d = .01, 1., r.uniform(.15, .22)
    while a < .85: y += clack(n, r.uniform(1300, 2200), r, a, .009, 6) * g * .8 + body(n, r, 230, .012, a) * g * .5; a += d; d *= .72; g *= .62; d = max(d, .02)
    return fin3(y + grains(n, 24, r, .02, .2, (2000, 8000), .0012, .25), .1)
# ---------------------------------------------------------------- power
def breaker(i):
    """a hand on an oil breaker from 1962: the spring winds, the arm goes home, and the busbar behind it finds out"""
    r = rng('breaker', i); n = N(2.2); t = T(n); y = sum(clack(n, 940 + 40 * k, r, .01 + k * .052, .012, 8) * .4 for k in range(5)) + scrape(n, 260, 2400, r, .0, .3, 26) * .5; a = .36
    y += clack(n, 236, r, a, .11, 16, .8) * 1.3 + body(n, r, 54, .1, a) * 3 + np.concatenate([np.zeros(N(a)), sat(sweep(n - N(a), 140, 40, .04) * env(n - N(a), .001, .16), 2.2)]) + zap(n, r, a, .22, 1700, (1200, 9000)) * 1.5; h = sat(sum(g * np.sin(2 * np.pi * f * t) for f, g in ((50, .5), (100, 1), (200, .5), (300, .4), (500, .2))), 1.8) * np.clip((t - a) / .03, 0, 1) * (np.exp(-np.maximum(0, t - a) / .16) * 1.1 + .28 * np.exp(-np.maximum(0, t - a - .1) / .7)); return fin3(y + h * .5 + clack(n, 610, r, .62, .03, 9) * .4, .22, 'works', .95, .5, 1.25)
def knife(i):
    """the platform switch: a brass blade as long as a forearm, and then the contactors behind the tile, going away from you"""
    r = rng('knife', i); n = N(2.6); a = .16; y = scrape(n, 500, 4200, r, .0, .16, 44) * .7 + clack(n, 480, r, a, .06, 14) * 1.1 + clack(n, 1350, r, a + .004, .04, 9) * .6 + body(n, r, 76, .06, a) * 2.2 + zap(n, r, a - .02, .12, 1600) * 1.3; dry = np.zeros((n, 2)); dry += st(y)
    for k, (d, g) in enumerate(((.52, .85), (.80, .62), (1.02, .44), (1.20, .32))): dry += pan(lp(clack(n, 330 + 20 * k, r, d, .05, 13) + body(n, r, 84, .05, d) * 1.8, 5200 * .7 ** k, 1), (-1) ** k * .15 * k) * g
    w = conv(dry, room3('station'))[:n]; return finish(norm(clip(norm(clip(norm(dry + w * .4), 1.7)), 1.2)), .9).mean(1) * .94
def relay(i): r = rng('relay', i); n = N(.34); return fin3(clack(n, r.uniform(540, 700), r, .002, .022, 11) + body(n, r, 150, .024, .002) * 1.1 + clack(n, 1500, r, .011, .009, 7) * .45 + sat(np.sin(2 * np.pi * 100 * T(n)), 3) * env(n, .002, .03, .004) * .25, .06)
def lamp_on(i):
    """a round lamp waking: tink of the glass, two tries, and then it holds its note"""
    r = rng('lamp on', i); n = N(1.7); t = T(n); f = r.uniform(3100, 4300); d = r.uniform(.07, .16); h = sum(g * np.sin(2 * np.pi * 100 * k * t + r.uniform(0, 6)) for k, g in ((1, .5), (2, .6), (3, .3), (4, .24), (6, .12), (9, .06))); e = np.where((t < .03) | (t > d) & (t < d + .04), 1.2, 0) + np.clip((t - d - .1) / .05, 0, 1) * (.55 + .9 * np.exp(-np.maximum(0, t - d - .1) / .22)) * np.clip((1.6 - t) / .8, 0, 1)
    y = modal(n, [f, f * 1.51, f * 2.3], [.10, .06, .03], [1, .5, .25], r, .002, .0002) * .5 + modal(n, [f * .97, f * 1.49], [.12, .07], [.6, .3], r, d + .1) * .4 + lp(sat(h, 1.6), 2600, 1) * lp(e, 120, 1) * .42 + bp(noise(n, r), 2500, 9000) * e * .05 + clack(n, 2100, r, d, .006, 6) * .3; return fin3(y, .07, fade=.3)
def cut(i=0):
    """somebody else throws the switch: the contactor opens under load, and a third of the station slides off its note"""
    r = rng('pw cut'); n = N(3.); t = T(n); f = 100 * np.exp(-np.maximum(0, t - .06) / .5) + 16; p = 2 * np.pi * np.cumsum(f) / SR; h = sat(sum(g * np.sin(k * p) for k, g in ((1, .7), (2, .5), (3, .4), (5, .2), (8, .1))), 2) * np.exp(-np.maximum(0, t - .06) / .55); y = clack(n, 260, r, .0, .09, 15) * 1.2 + body(n, r, 58, .09, .0) * 2.6 + zap(n, r, .0, .42, 1700, (1400, 9500)) * 1.7 + h * .7
    for k in range(9): y += modal(n, [r.uniform(2600, 5200)], [.04], [1], r, .5 + r.uniform(0, 1.7)) * .12
    return fin3(y, .3, 'station', .95, .9, 1.25)
def moon():
    """loop, 4 s: a lit lamp from close by. Older and rounder than the tubes of the first chapter"""
    n = N(4); r = rng('moon'); t = T(n); y = sum(a * np.sin(2 * np.pi * 100 * k * t + r.uniform(0, 6)) for k, a in ((1, .7), (2, .5), (3, .22), (4, .2), (6, .09), (8, .05))); return norm(sat(y, 1.2) * clfo(n, (1, 2, 3), r, .86, 1) + cfilt(noise(n, r), cbp(2500, 7000)) * np.abs(np.sin(2 * np.pi * 50 * t)) ** 4 * .16, .7)
def humbed():
    """loop, 6 s: a hall with current in it. Forty lamps that do not quite agree, so it moves; every one of them far enough away to be kind"""
    n = N(6); r = rng('hum bed'); t = T(n); o = np.zeros((n, 2))
    for k in range(14): d = r.integers(-5, 6) / 6; o += pan(sum(a * np.sin(2 * np.pi * (100 * q + d * (1 if q < 3 else 2)) * t + r.uniform(0, 6)) for q, a in ((1, .6), (2, .55), (3, .2), (4, .22), (6, .08))), r.uniform(-1, 1)) / 14 * r.uniform(.5, 1)
    return norm(cconv(o, room3('home')) * .5 + o * .5 + wide(n, r, cbp(120, 900, 1)) * .05, .7)
# ---------------------------------------------------------------- the power station
def turb_low():
    """loop, 6 s at full speed: shaft 25 turns a second, two blows a turn, water behind it. Slowed to a twentieth it is a single blade going past, and that is how it starts"""
    n = N(6); r = rng('turb low'); t = T(n); y = np.zeros(n); g = r.uniform(.75, 1.1, 6)
    for k in range(300): m = N(.05); cadd(y, sat(np.sin(2 * np.pi * 62 * T(m) * (1 + .4 * np.exp(-T(m) / .006))) * env(m, .002, .012) * 1.4, 1.6) + bp(noise(m, r), 180, 1500, 1) * env(m, .001, .006) * .7, N(k * .02), g[k % 6] * (1. if k % 2 else .8))
    y += sum(a * np.sin(2 * np.pi * f * t + r.uniform(0, 6)) for f, a in ((25, .3), (50, .5), (100, .34), (150, .18), (200, .12))) * clfo(n, (1, 2, 3), r, .8, 1) + cfilt(noise(n, r), cbp(90, 700, 1)) * clfo(n, (2, 3, 5), r, .7, 1) * .9; return norm(y, .85)
def turb_high():
    """loop, 6 s at full speed: the gears and the air. It arrives late and then it is what you hear"""
    n = N(6); r = rng('turb high'); t = T(n); y = sum(a * np.sin(2 * np.pi * f * t + .8 * np.sin(2 * np.pi * 25 * t) * (f > 1000) + r.uniform(0, 6)) for f, a in ((425, .5), (850, .55), (1275, .22), (1700, .28), (2550, .10), (3400, .06))) * clfo(n, (2, 3, 7), r, .75, 1) + cfilt(noise(n, r), cbp(700, 4200, 1)) * (.7 + .3 * np.sin(2 * np.pi * 50 * t)) * .7; return norm(y, .8)
def tb_move(i=0):
    """nothing in this hall has moved since September. The gate opens, the river leans on it, the iron says no, and then it says yes"""
    r = rng('tb move'); n = N(6.4); t = T(n); y = clack(n, 420, r, .0, .05, 13) + body(n, r, 70, .06, .0) * 1.6 + sum(clack(n, 720, r, .4 + k * .2, .016, 8) * .3 for k in range(6)); y += bp(noise(n, r), 110, 900, 1) * np.clip((t - .7) / 1.6, 0, 1) * np.clip((6.3 - t) / 2.4, 0, 1) * 1.8 + rust(n, r, 1.5, 1.5, g=1.4) + rust(n, r, 3., 2., g=1.) + sum((body(n, r, 48, .12, a) * 2.2 + clack(n, 190, r, a, .12, 14, .6) * .6) * g for a, g in ((2.75, .7), (3.75, .9), (4.5, 1.), (5.1, .9), (5.6, .7))); return fin3(y, .25, 'works', .95, 1.2, 1.2)
def tb_catch(i=0): r = rng('tb catch'); n = N(3.); y = clack(n, 330, r, .0, .08, 14) + body(n, r, 62, .08) * 2 + rust(n, r, .05, 1.2, g=.8) + bp(noise(n, r), 1400, 7000, 1) * env(n, .05, .5, .2) * 1.1 + clack(n, 900, r, .9, .02, 9) * .5 + clack(n, 760, r, 1.12, .03, 9) * .6; return fin3(y, .22, 'works', .94, .9)
def tb_sync(i=0):
    """in step at last: the generator is let onto the bars, the hall takes the load, and every needle in the room moves"""
    r = rng('tb sync'); n = N(3.6); t = T(n); y = clack(n, 200, r, .0, .14, 16) * 1.4 + body(n, r, 46, .16) * 3.4 + zap(n, r, .0, .16, 1700) * 1.4 + sat(sum(g * np.sin(2 * np.pi * f * t) for f, g in ((50, .8), (100, 1), (200, .5), (300, .35), (400, .3))), 1.6) * np.clip(t / .02, 0, 1) * np.exp(-t / .9) * .6; y += sum((clack(n, 340 + 30 * k, r, a, .05, 12) + body(n, r, 90, .04, a)) * g for k, (a, g) in enumerate(((.34, .7), (.55, .6), (.74, .5), (.91, .42)))) + sum(modal(n, [r.uniform(1900, 3600)], [.09], [1], r, r.uniform(.2, 1.4)) * .13 for _ in range(9)); return fin3(y, .3, 'works', .96, 1.2, 1.3)
def lock_run(i=0):
    """the pressure lock, five seconds: sealed, a hiss that climbs as the air evens out, your ears, and the far side knocking"""
    r = rng('lock run'); n = N(4.7); t = T(n); e = np.clip(t / .25, 0, 1) * np.clip((4.3 - t) / 1.6, 0, 1); f = noise(n, r); y = (bp(f, 700, 2600, 1) * (1 - np.clip(t / 4, 0, 1)) + bp(f, 2400, 8000, 1) * np.clip(t / 4, 0, 1)) * e * 1.2 + clack(n, 520, r, .0, .04, 11) * .8 + tone(n, 58, .2, .8, 1.4, r) * .5 + rust(n, r, 1.3, 1.2, g=.35) + sum((clack(n, 300, r, a, .06, 12) + body(n, r, 80, .05, a) * 1.4) * g for a, g in ((2.2, .4), (3.5, .7), (4.05, .9))); y = np.where(t < 2.9, lp(y, 1500, 1) * np.clip((t - .8) / 1.5, 0, 1) * np.clip((2.9 - t) / .06, 0, 1) + y * (1 - np.clip((t - .8) / 1.5, 0, 1) * np.clip((2.9 - t) / .06, 0, 1) * .75), y) + clack(n, 1700, r, 2.9, .003, 4) * .25; return fin3(y, .2, 'cab', .92, .3)
# ---------------------------------------------------------------- the station
def ck(i):
    """a four-faced clock with a two-metre pendulum. Tick is brass, tock is wood"""
    r = rng('clock', i // 2, i % 2); n = N(.4); f = 1480 if i % 2 == 0 else 1120; return fin3(clack(n, f, r, .002, .018, 8, .8) * .8 + clack(n, f * 2.1, r, .004, .006, 6) * .3 + body(n, r, 230 if i % 2 == 0 else 185, .02, .002) * .8 + clack(n, 2900, r, .06, .004, 5) * .12, .06)
def ck_start(i=0):
    """somebody left it wound. A ratchet, a held breath, and four faces begin at the same moment"""
    r = rng('clock start'); n = N(3.4); y = sum(clack(n, 1250 + 25 * k, r, .02 + .09 * k + .002 * k * k, .012, 8) * (.35 + .03 * k) for k in range(12)) + rust(n, r, 1.0, .9, g=.4) + clack(n, 420, r, 2.0, .06, 13) * .9 + body(n, r, 88, .06, 2.) * 1.4 + modal(n, [523, 1244, 1568, 2349], [.8, .5, .35, .2], [.2, .3, .2, .1], r, 2.02) * .4; return fin3(y, .25, 'station', fade=.8)
def murmur(x, r, cut=1900):
    """what a wall leaves of a sentence. Syllables are cut out and put back in another order, so there is nothing to understand and nothing to caption"""
    e = lp(np.abs(x), 14, 2); d = [0]
    for k in range(1, len(x) // N(.05)):
        a = k * N(.05); (a - d[-1] > N(.13)) and e[a] < e[max(0, a - N(.05)):a + N(.05)].max() * .55 and d.append(a)
    d.append(len(x)); P = [x[a:b] for a, b in zip(d, d[1:]) if b - a > N(.06)]; r.shuffle(P); y = np.zeros(sum(len(p) for p in P) + N(.1)); at = 0
    for p in P: m = min(N(.02), len(p) // 3); p = p.copy(); p[:m] *= np.linspace(0, 1, m); p[-m:] *= np.linspace(1, 0, m); y[at:at + len(p)] += p; at += len(p) - m
    return lp(lp(shelf(y, 250, 2, False), cut, 1), cut * 1.6, 2)
CR = {}
def crowd(k):
    if k not in CR: CR[k] = norm(raw('_' + k), .9)
    return CR[k]
def mm(i): r = rng("mm", i); y = murmur(crowd("m%d" % (i % 8 + 1)), r, 1500); y = y[:N(2.4)] * np.clip((N(2.4) - np.arange(min(len(y), N(2.4)))) / N(.4), 0, 1); return fin3(y, .3, 'home', fade=.2)
def panic(i=0): r = rng('panic'); n = N(4.2); y = sum(pad(np.concatenate([np.zeros(N(a)), shelf(murmur(crowd('q%d' % (k + 1)), r, 3200), 700, 5) * g]), n) for k, (a, g) in enumerate(((0, 1.), (.5, .9), (.25, .8), (1.3, .9), (1.9, .8)))) + sum(pad(np.concatenate([np.zeros(N(a)), step('tile', k)]), n) * .5 for k, a in enumerate(np.sort(r.uniform(.2, 2.6, 11)))) + clack(n, 900, r, .9, .05, 11) * .4; return fin3(y, .45, 'home', fade=.9)
def child(i=0): x = crowd('child'); x = shelf(peak(x, 3000, 2, .9), 300, -3, False); return fin3(np.concatenate([x, np.zeros(N(.9))]), .3, 'home', fade=.3)
def laugh(i):
    """two children behind a curtain, being quiet"""
    r = rng('laugh', i); n = N(1.6); x = crowd('child'); s = x[N(.04):N(.36)] * np.hanning(N(.32)); y = np.zeros(n + N(1)); at = .03
    for k in range(7 + i % 2): p = 1.35 - .05 * k + r.uniform(-.06, .06); q = np.interp(np.arange(0, len(s) - 2, p * 1.9), np.arange(len(s)), s); e = np.minimum(1, np.arange(len(q)) / N(.012)); y[N(at):][:len(q)] += (q * e + bp(noise(len(q), r), 1500, 6000) * np.hanning(len(q)) * .25) * (1 - .09 * k); at += r.uniform(.12, .17)
    return fin3(y[:n], .3, 'home', fade=.3)
def kettle(i=0):
    """an enamel kettle on a coil: it grumbles, it makes up its mind, somebody takes it off"""
    r = rng('kettle'); n = N(6.9); t = T(n); k = np.clip(t / 3.7, 0, 1); off = np.clip((5.4 - t) / .35, 0, 1); y = bp(noise(n, r), 240, 1300, 1) * k * clfo(n, range(30, 90, 7), r, .5, 1) * .8 * off + bubbles(n, 260, r, .2, 5.3, (280, 1100), .5, (.004, .014)) * k; w = np.clip((t - 2.7) / 1.9, 0, 1) ** 1.6 * off; f = 1560 + 620 * w + 14 * np.sin(2 * np.pi * 6.3 * t); p = 2 * np.pi * np.cumsum(f) / SR; y += (np.sin(p) + .35 * np.sin(2 * p) + .2 * np.sin(1.26 * p) + bp(noise(n, r), 1500, 5200) * .8) * w * .42 + clack(n, 1250, r, 5.5, .04, 10) * .4 + body(n, r, 190, .03, 5.5) * .4; q = np.clip((t - 5.9) / .15, 0, 1) * np.clip((6.8 - t) / .3, 0, 1); y += bp(noise(n, r), 600, 3800, 1) * q * .35 + bubbles(n, 50, r, 5.9, 6.7, (700, 1900), .35, (.003, .01)); return fin3(y, .18, 'home', fade=.3)
def crock(i): r = rng('crockery', i); n = N(.9); y = sum(modal(n, np.array([1, 1.62, 2.4, 3.3]) * r.uniform(1500, 2900), [.07, .05, .03, .02], [1, .6, .35, .2], r, a, .0003) * g + body(n, r, 300, .012, a) * g * .4 for a, g in ((.01, 1.), (r.uniform(.12, .3), .6), (r.uniform(.4, .55), .4))[:2 + i % 2]); return fin3(y, .2, 'home', fade=.2)
def hammer(i): r = rng('hammer', i); n = N(1.9); y = sum((clack(n, 760 * r.uniform(.98, 1.02), r, .02 + k * .36 + r.uniform(0, .02), .06, 12) + body(n, r, 180, .02, .02 + k * .36) * .8) * (.6 + .15 * k) for k in range(3 + i % 2)); return fin3(y, .3, 'home', fade=.4)
def pen(i): r = rng('pen', i); n = N(1.8); y = sum(bp(noise(n, r), 1600, 6500, 1) * np.where((T(n) > a) & (T(n) < a + d), np.sin(np.pi * np.clip((T(n) - a) / d, 0, 1)) ** .6, 0) * (.5 + .5 * np.abs(lp(r.standard_normal(n), 60, 1)) * 6) * g for a, d, g in ((.02, .09, 1), (.14, .12, .8), (.3, .06, .9), (.4, .16, 1.), (.66, .08, .7), (.78, .11, .9), (.96, .07, .8), (1.1, .2, 1.), (1.42, .05, .7))) + clack(n, 2400, r, 1.55, .006, 5) * .2; return fin3(y, .06)
# ---------------------------------------------------------------- the bench, scrap, and choosing
def card(i): r = rng('card', i); n = N(.22); y = scrape(n, 1200, 6000, r, .0, .045, 110) * .6 + clack(n, r.uniform(1500, 1750), r, .045, .010, 8) * .8 + body(n, r, 300, .012, .045) * .5; return fin3(y, .03, pk=.9)
def poor(i=0): r = rng('poor'); n = N(.62); y = sum(modal(n, np.array([610, 980, 1630, 2550]), [.05, .04, .03, .02], [.8, 1, .6, .3], r, a, .0008) * g + clack(n, 2600, r, a + .015, .006, 5) * g * .4 for a, g in ((.0, 1.), (.13, .8), (.21, .4), (.33, .6))); return fin3(y, .05, pk=.9)      # one screw in an empty tin
def scrap(i): r = rng('scrap', i); n = N(.6); y = cloth(n, r, 0, .16, .7) + sum(clack(n, r.uniform(1100, 3000), r, a, r.uniform(.012, .035), 8) * g for a, g in zip(np.sort(r.uniform(.02, .26, 6)), r.uniform(.3, 1, 6))) + body(n, r, 170, .03, .08) * .5; return fin3(y, .05)
def scrapdrop(i): r = rng('scrap drop', i); n = N(.9); y = sum((clack(n, r.uniform(700, 1900), r, a, r.uniform(.02, .05), 9) + body(n, r, 190, .015, a) * .4) * g for a, g in ((.01, 1.), (.13, .6), (.21, .7), (.34, .35), (.47, .25), (.55, .15))); return fin3(y, .1, fade=.2)
def cache(i=0): r = rng('cache'); n = N(1.1); y = clack(n, 1700, r, .0, .012, 8) * .7 + scrape(n, 380, 3000, r, .05, .25, 34) * .7 + modal(n, [330, 540, 880, 1420], [.12, .09, .06, .04], [1, .8, .5, .3], r, .32, .001) * .6 + pad(np.concatenate([np.zeros(N(.42)), scrap(8)]), n) * .9; return fin3(y, .08, fade=.2)
def made(i=0):
    """a quarter of an hour at the bench in two seconds and a half: file, ratchet, two blows, and it closes with the right click"""
    r = rng('made'); n = N(2.7); y = scrape(n, 1500, 7500, r, .0, .2, 150) * .8 + scrape(n, 1300, 7000, r, .28, .22, 150) * .9 + sum(clack(n, 1900, r, .64 + .045 * k, .006, 7) * .35 for k in range(7)) + sum(clack(n, 720, r, a, .07, 12) * g + body(n, r, 150, .025, a) * g for a, g in ((1.12, .8), (1.42, 1.))) + clack(n, 1150, r, 1.86, .028, 11) + clack(n, 2300, r, 1.88, .012, 8) * .6 + body(n, r, 240, .02, 1.86) * .7 + (chime(n, 67, 1.9, .3) + chime(n, 75, 1.98, .4)) * .14; return fin3(y, .14, 'home', fade=.5)
# ---------------------------------------------------------------- building, and what is built
def bd_bar(i): r = rng('bd bar', i); n = N(1.9); y = scrape(n, 240, 2800, r, .0, .45, 28) * .9 + sum((clack(n, f, r, a, .09, 14) + body(n, r, 78, .05, a) * 1.8) * g for f, a, g in ((330, .48, .9), (270, .86, 1.), (410, 1.12, .6))) + bp(noise(n, r), 150, 1400, 1) * env(n, .004, .06, .88) * 1.6 + clack(n, 1250, r, 1.42, .025, 10) * .6; return fin3(y, .12, fade=.4)
def bd_turret(i=0): r = rng('bd turret'); n = N(2.4); y = sum((clack(n, 640 + 90 * k, r, .02 + .15 * k, .03, 10) + body(n, r, 110, .03, .02 + .15 * k)) * .7 for k in range(3)) + scrape(n, 900, 5200, r, .5, .1, 90) * .6 + clack(n, 980, r, .66, .03, 11) + body(n, r, 130, .03, .66) * .8 + servo(n, r, 640, 1., .42, .3) * .7 + servo(n, r, 820, 1.5, .3, .3) * .6 + clack(n, 1500, r, 1.82, .012, 8) * .5 + (chime(n, 74, 1.9, .10) + chime(n, 81, 2.02, .16)) * .3; return fin3(y, .12, fade=.3)      # it still says hello like the thing it was taken from; a sixth up, so it is on our side
def bd_who(i=0): r = rng('bd who'); n = N(1.5); y = pad(step('tile', 2), n) * .9 + pad(np.concatenate([np.zeros(N(.34)), step('tile', 4)]), n) + cloth(n, r, .5, .4, .9) + body(n, r, 130, .03, .72) * .8 + clack(n, 1500, r, .98, .014, 9) * .7 + clack(n, 1050, r, 1.1, .024, 11) + body(n, r, 180, .02, 1.1) * .5; return fin3(y, .1, fade=.2)
def tr_fire(i):
    """a captured gun on a new master: shorter and lower than a Sentinel's, all bolt"""
    r = rng('tr fire', i); n = N(.36); c, g = blast(n, r, .0006, .85, .0026, 270, 84, .007, .020, .8, .012, .5, .010, (1100, 3800)); y = c + g.mean(1) if g.ndim == 2 else c + g; y = y + clack(n, 620, r, .004, .02, 10) * .5 + clack(n, 1400, r, .038, .012, 8) * .4 + body(n, r, 92, .03) * .6; return fin3(transient(y, .6), .05, 'home', .95, .08, 1.35)
def rifle(i, big=False):
    """people's guns: slower, warmer, and never two alike"""
    r = rng('rifle', i, big); n = N(1.0 if big else .7); c, g = blast(n, r, .0011 if big else .0008, .9, .0045 if big else .0034, 260 if big else 330, 58 if big else 82, .012, .055 if big else .032, .8, .024, .9, .034 if big else .020, (800, 4600)); y = c + (g.mean(1) if g.ndim == 2 else g) + (sat(sweep(n, 120, 46, .05) * env(n, .001, .12), 2) * .5 if big else 0) + clack(n, 1250, r, .16 if big else .09, .016, 9) * .16; return fin3(transient(y, .6), .10, 'home', .95, .2, 1.4)
def tr_lock(i): r = rng('tr lock', i); n = N(.42); y = servo(n, r, 1050 + 120 * i, .0, .16, .3) * .7 + clack(n, 1700, r, .17, .009, 7) * .6 + chime(n, 81, .2, .05) * .45 + chime(n, 81, .28, .06) * .45; return fin3(y, .06)
def tr_sweep(i): r = rng('tr sweep', i); n = N(1.3); y = servo(n, r, 430, .0, 1.05, .35, .35) * .6 + clack(n, 1200, r, 1.08, .01, 7) * .35; return fin3(y, .08)
def tr_hit(i): r = rng('tr hit', i); n = N(.6); y = clack(n, r.uniform(460, 640), r, .001, .05, 13) + body(n, r, 120, .03) * .9 + zap(n, r, .0, .12, 700) * .7 + clack(n, 1900, r, .05, .01, 6) * .3; return fin3(y, .08)
def tr_break(i=0): r = rng('tr break'); n = N(2.3); t = T(n); f = 760 * np.exp(-np.maximum(0, t - .2) / .5) + 60; y = body(n, r, 60, .1) * 2.6 + clack(n, 350, r, .0, .09, 15) + zap(n, r, .0, .9, 1000) * 2 + sat(np.sin(2 * np.pi * np.cumsum(f) / SR) + .4 * np.sin(4 * np.pi * np.cumsum(f) / SR), 1.4) * env(n, .02, .5, .15) * .5 + clack(n, 520, r, .74, .06, 13) * .8 + body(n, r, 95, .05, .74) * 1.2 + (chime(n, 81, 1.1, .1) + chime(n, 74, 1.28, .3, -.05)) * .3 + grains(n, 70, r, .1, .3, (1500, 9000), .0016, .4); return fin3(y, .14, fade=.6)
def bar_hit(i): r = rng('bar hit', i); n = N(.9); y = body(n, r, 64, .07) * 2.2 + clack(n, r.uniform(230, 330), r, .001, .11, 16, .8) * 1. + rust(n, r, .05, .4, g=.35) + sum(clack(n, r.uniform(900, 2000), r, a, .015, 7) * .22 for a in r.uniform(.05, .35, 4)) + grains(n, 30, r, .03, .15, (1200, 6500), .0016, .35); return fin3(y, .1, fade=.2, drive=1.25)
def bar_break(i=0):
    """the thing you built, all of it, going over"""
    r = rng('bar break'); n = N(3.); y = rust(n, r, .0, .5, g=.9) + body(n, r, 48, .14, .3) * 3.4 + clack(n, 190, r, .3, .16, 18) * 1.4 + sum((clack(n, r.uniform(220, 900), r, a, r.uniform(.05, .12), 14) + body(n, r, 80, .05, a) * 1.3) * g for a, g in ((.44, .9), (.58, .7), (.8, .9), (.97, .5), (1.2, .55), (1.5, .3), (1.74, .22))) + scrape(n, 260, 3200, r, .5, .9, 30) * .8 + bp(noise(n, r), 110, 1300, 1) * env(n, .01, .24, .3) * 1.8 + grains(n, 200, r, .35, .5, (900, 7000), .002, .45); return fin3(y, .16, fade=.9, drive=1.3)
def bag_hit(i): r = rng('bag hit', i); n = N(.45); y = body(n, r, 105, .035) * 1.6 + bp(noise(n, r), 350, 2600, 1) * env(n, .0008, .028) * 1.6 + grains(n, 60, r, .02, .09, (2500, 9000), .0012, .4); return fin3(y, .05)
def pp_down(i): r = rng('pp down', i); n = N(1.4); y = pad(bodyfall(0), n) * 1. + clack(n, 780, r, .26, .05, 12) * .7 + clack(n, 1150, r, .38, .03, 10) * .5 + scrape(n, 600, 4200, r, .42, .22, 60) * .4 + cloth(n, r, .5, .4, .8); return fin3(y, .1, fade=.3)
def pp_up(i=0): r = rng('pp up'); n = N(1.5); y = body(n, r, 210, .016, .02) * .6 + cloth(n, r, .02, .55, 1.3) + scrape(n, 500, 3600, r, .35, .2, 40) * .4 + pad(np.concatenate([np.zeros(N(.62)), step('tile', 1)]), n) * .9 + pad(np.concatenate([np.zeros(N(.86)), step('tile', 5)]), n) * .8 + clack(n, 1300, r, 1.12, .02, 9) * .5; return fin3(y, .08, fade=.2)
# ---------------------------------------------------------------- they come
def stbell(i):
    """the station bell: bronze, the size of a man, a G with a B flat inside it. It has rung for trains"""
    r = rng('stbell', i); n = N(6.2); f = 196.; q = np.array([.5, 1, 1.19, 1.5, 2., 2.51, 2.67, 3.02, 4.03, 5.4, 6.8]); k = np.array([5.2, 3.6, 3., 1.8, 2.4, 1.2, 1., .9, .6, .35, .2]); a = np.array([.6, .8, .75, .35, 1., .45, .4, .4, .35, .25, .18]); y = modal(n, f * 2 * q, k, a, r, .002, .0012) + modal(n, f * 2 * q * 1.0021, k, a * .5, r, .002, .0012) + clack(n, 1500, r, .002, .02, 9) * .5 + body(n, r, 130, .03, .002); return fin3(y, .1, 'home', fade=2.2)
def alarm(i=0):
    """a line-clear bell in the signal box that has not moved for half a year, going by itself; under it, both rails begin to sing"""
    r = rng('alarm'); n = N(4.6); t = T(n); y = np.zeros(n)
    for a in np.concatenate([np.arange(.05, 1.1, .071), np.arange(1.6, 3.1, .071)]): y += modal(n, [1310, 2170, 3480, 4900], [.12, .08, .05, .03], [1, .7, .5, .3], r, a + r.uniform(0, .006), .0003) * r.uniform(.6, .9)
    y = y * .5 + sum(a * np.sin(2 * np.pi * f * t + 2 * np.sin(2 * np.pi * 3.1 * t)) for f, a in ((612, .3), (917, .24), (1388, .14))) * np.clip((t - .6) / 2.6, 0, 1) ** 1.5 * np.clip((4.5 - t) / .8, 0, 1) * (.5 + .5 * np.abs(lp(r.standard_normal(n), 12, 1)) * 9) * .5 + bp(noise(n, r), 60, 240, 1) * np.clip(t / 3, 0, 1) ** 2 * np.clip((4.5 - t) / 1., 0, 1) * 2.4; return fin3(y, .25, 'station', fade=.9)
def feet(n, r, times, make, g0=.25, g1=1.): y = np.zeros(n + N(1)); [y.__setitem__(slice(N(a), N(a) + len(q)), y[N(a):N(a) + len(q)] + q * (g0 + (g1 - g0) * k / max(1, len(times) - 1)) * r.uniform(.7, 1.1)) for k, a in enumerate(times) for q in (make(k),)]; return y[:n]
def come(way):
    """west     a running tunnel: rails that ring before anything is there, wind pushed out ahead, many feet on ballast in step
    north    the same tunnel with an iron grille across it: claws, then the grille
    stairs   boots of iron coming down stone, forty steps, and the street door letting the weather in"""
    r = rng('come', way); n = N(5.); t = T(n); u = np.clip(t / 4.2, 0, 1); fade = np.clip((4.9 - t) / 1., 0, 1); tr = lambda x: pad(conv(x, room3('brick', 4))[:n].mean(1) * .5 + x * .5, n)
    if way == 'west': y = sum(a * np.sin(2 * np.pi * f * t + 1.5 * np.sin(2 * np.pi * 2.3 * t)) for f, a in ((734, .3), (1101, .22), (1652, .12))) * np.sin(np.pi * np.clip(t / 3.4, 0, 1)) * (.4 + .6 * np.abs(lp(r.standard_normal(n), 14, 1)) * 9) * .3 + bp(noise(n, r), 70, 420, 1) * u ** 1.5 * 1.8 + feet(n, r, np.arange(.7, 4.6, .32), lambda k: pad(body(N(.4), r, 72, .05) * 1.4 + bp(noise(N(.4), r), 700, 4200, 1) * env(N(.4), .004, .035) * 1.1 + grains(N(.4), 26, r, .01, .06, (900, 5200), .002, .5), N(.4)))
    if way == 'north': y = feet(n, r, np.sort(np.concatenate([np.arange(.2, 3.2, .098), np.arange(.25, 3.2, .131)])), lambda k: hn_claw(int(r.integers(8))) * .55, .12, .9) + bp(noise(n, r), 90, 500, 1) * u * .9; y += sum((modal(n, [97, 163, 231, 342, 520, 811, 1240], [.7, .6, .5, .4, .3, .2, .12], [1, 1, .9, .7, .5, .4, .3], r, a, .002) * 1.1 + body(n, r, 58, .1, a) * 1.8) * g for a, g in ((3.2, .8), (3.62, .7), (4.05, 1.))) + rust(n, r, 4.0, .9, g=.8)
    if way == 'stairs': w = wide(n, r, cbp(300, 2600, 1)).mean(1) * clfo(n, (2, 3, 5, 7), r, .3, 1); y = clack(n, 260, r, .02, .1, 15) + body(n, r, 60, .08, .02) * 1.8 + w * np.clip(t / .15, 0, 1) * .5 + feet(n, r, np.sort(np.concatenate([np.arange(.8, 4.5, .27), np.arange(1.9, 4.5, .29)])), lambda k: pad(clack(N(.35), 560 + 50 * (k % 3), r, 0, .03, 10) * .7 + body(N(.35), r, 92, .04) * 1.3 + bp(noise(N(.35), r), 600, 5200, 1) * env(N(.35), .0006, .012) * .9, N(.35)), .2, 1.) * 1.1
    y = tr(y); y = lp(y, 900, 1) * (1 - u) + y * u; return finish(norm(clip(norm(y * fade), 1.12)), .5) * .94
# ---------------------------------------------------------------- they stop
def halt(i=0):
    """every machine in the building puts its foot down once, together, and every motor lets go"""
    r = rng('halt'); n = N(1.5); t = T(n); o = np.zeros((n, 2))
    for k in range(16): m = N(.4); a = .01 + abs(r.normal(0, .004)); o[N(a):N(a) + m] += pan(body(m, r, r.uniform(68, 88), .06) * 1.5 + clack(m, r.uniform(520, 860), r, 0, .022, 9) * .5 + bp(noise(m, r), 300, 3000, 1) * env(m, .0008, .012), r.uniform(-.9, .9)) * r.uniform(.4, 1)
    f = 620 * np.exp(-t / .16) + 70; o += st(np.sin(2 * np.pi * np.cumsum(f) / SR) + .4 * np.sin(2 * np.pi * np.cumsum(f * 1.34) / SR)) * (env(n, .004, .14) * .5)[:, None]; return finish(norm(clip(norm(o), 1.1)), .3) * .94
def turn(i):
    """a head going from one person to the next. Forty-one of these, and nothing else"""
    r = rng('turn', i); n = N(.24); f = r.uniform(1350, 1750); return fin3(servo(n, r, f, .004, .105, .25, .8) * .8 + clack(n, 2300, r, .112, .006, 6) * .42 + body(n, r, 320, .008, .112) * .3, .03, pk=.9)
def leave(i=0):
    """feet going away, in step, in no hurry. 12 steps, the last ones more tunnel than foot"""
    r = rng('leave', i); n = N(8.8); o = np.zeros(n)
    for k in range(12):
        q = k / 11; m = N(.5); s = np.zeros(m)
        for c in range(9): a = abs(r.normal(0, .009)); s += pad(np.concatenate([np.zeros(N(a)), body(N(.3), r, r.uniform(66, 90), .05) * 1.5 + clack(N(.3), r.uniform(560, 900), r, 0, .02, 8) * .4 + bp(noise(N(.3), r), 400, 3200, 1) * env(N(.3), .001, .014)]), m) * r.uniform(.4, 1)
        s = lp(s, 7000 * (1 - q) ** 1.6 + 420, 1); o[N(.1 + k * .64):][:m] += s * (1 - .8 * q)
    w = conv(o, room3('brick', 6))[:n].mean(1); u = np.clip(T(n) / 8, 0, 1); return finish(norm(o * (1 - .7 * u) + w * (.25 + .5 * u)), 1.5) * .9
# ---------------------------------------------------------------- beds. All loops, all circular
def b_drain():
    """11 s: black water in a concrete box, four boats against one another, the lamp on its hook"""
    n = N(11); r = rng('b drain'); o = wide(n, r, cbp(60, 320, 1)) * clfo(n, (1, 2, 3), r, .5, 1)[:, None] * .22
    for k in range(6): cadd(o, pan(lap(k % 3) * .8, r.uniform(-.8, .8)), N(k * 1.8 + r.uniform(0, .8)), r.uniform(.12, .34))
    for k in range(3): cadd(o, pan(knock(k % 3), r.uniform(-.7, .7)), N(1 + k * 3.4 + r.uniform(0, .9)), r.uniform(.06, .16))
    for k in range(8): cadd(o, pan(drip(k % 6), r.uniform(-1, 1)), r.integers(n), r.uniform(.05, .16))
    return norm(o * .5 + cconv(o, room3('drain')) * .55, .8)
def b_brick():
    """14 s: a mile of brick breathing. The air goes one way for seven seconds and then the other; a trickle down the left-hand wall"""
    n = N(14); r = rng('b brick'); t = np.arange(n) / n; e = np.sin(2 * np.pi * t) ** 2; o = wide(n, r, cbp(55, 260, 1)) * (.35 + .65 * e)[:, None] * .7 + wide(n, r, cbp(190, 620, 3)) * (e ** 2)[:, None] * .16; f = 73.4; o += st(sum(a * np.sin(2 * np.pi * np.round(f * q * 14) / 14 * T(n) + p) for q, a, p in ((1, .5, 0), (1.5, .2, 1), (2.01, .12, 2))) * e ** 2 * .10); w = np.zeros(n); q = bubbles(n, 700, r, 0, n / SR - .1, (700, 3200), .4, (.002, .008)); w += q + cfilt(noise(n, r), cbp(1400, 5200, 1)) * .05; o += pan(w, -.75) * .10
    for k in range(9): cadd(o, pan(drip(k % 6), r.uniform(-1, 1)), r.integers(n), r.uniform(.03, .12))
    return norm(o * .45 + cconv(o, room3('brick')) * .6, .8)
def b_train():
    """8 s: inside the carriage. The tunnel is on the other side of the glass, and the seats still give when nobody sits down"""
    n = N(8); r = rng('b train'); o = wide(n, r, cbp(50, 210, 1)) * clfo(n, (1, 2), r, .5, 1)[:, None] * .7
    for k in range(3): cadd(o, pan(groan_(N(1.6), r), r.uniform(-.7, .7)), r.integers(n), r.uniform(.05, .13))
    for k in range(9): m = N(.3); cadd(o, pan(clack(m, r.uniform(1500, 3000), r, 0, .02, 7), r.uniform(-1, 1)), r.integers(n), r.uniform(.02, .06))
    return norm(o * .5 + cconv(o, room3('train')) * .6, .8)
def b_works():
    """11 s: the hall with nothing running. The river is still under the floor, pushing at a shut door"""
    n = N(11); r = rng('b works'); o = wide(n, r, cbp(45, 190, 1)) * clfo(n, (1, 2, 3, 5), r, .55, 1)[:, None] * 1.1 + wide(n, r, cbp(260, 1100, 1)) * clfo(n, (2, 3, 7), r, .3, 1)[:, None] * .10
    for k in range(3): cadd(o, pan(groan_(N(2.2), r), r.uniform(-.8, .8)), N(1.2 + k * 3.5), r.uniform(.08, .16))
    for k in range(8): cadd(o, pan(drip(k % 6), r.uniform(-1, 1)), r.integers(n), r.uniform(.05, .13))
    for k in range(6): m = N(.6); f = r.uniform(1400, 2600); cadd(o, pan(modal(m, [f, f * 1.6], [.09, .05], [1, .4], r), r.uniform(-1, 1)), r.integers(n), r.uniform(.03, .08))
    return norm(o * .45 + cconv(o, room3('works')) * .6, .8)
def b_dark():
    """15 s: the Terminus with nobody in it. You hear the size before you see it: one drop, and how long it takes to be over"""
    n = N(15); r = rng('b dark'); o = wide(n, r, cbp(34, 130, 1)) * clfo(n, (1, 2, 3), r, .4, 1)[:, None] * .8 + wide(n, r, cbp(150, 480, 2)) * clfo(n, (1, 3), r, .15, 1)[:, None] * .10; w = np.zeros((n, 2))
    for k, a in enumerate((1.2, 4.9, 7.1, 11.8, 13.6)): cadd(w, pan(drip(k % 6), (-1) ** k * r.uniform(.3, 1)), N(a), r.uniform(.25, .5))
    for a in (9.4, 9.63): m = N(.4); cadd(w, pan(clack(m, 520, r, 0, .05, 11), .7), N(a), .10)
    return norm(o * .5 + w * .12 + cconv(o * .25 + w, room3('station')) * .55, .8)
def b_home():
    """17 s: supper time. Eleven conversations, one spoon, somebody sweeping. You could not repeat a word of it and you know exactly where you are"""
    n = N(17); r = rng('b home'); o = np.zeros((n, 2)); at = 0.
    for k in range(19): q = murmur(crowd('m%d' % (k % 8 + 1)), rng('b home m', k), r.uniform(700, 1700)); m = N(r.uniform(1.6, 3.6)); q = q[:m] * np.sin(np.pi * np.clip(np.arange(min(m, len(q))) / min(m, len(q)), 0, 1)) ** .3; cadd(o, pan(q, r.uniform(-1, 1)), N((k * 17 / 19 + r.uniform(-.5, .5)) % 17), r.uniform(.25, .8))
    for k in range(6): cadd(o, pan(crock(k % 3), r.uniform(-1, 1)), r.integers(n), r.uniform(.03, .10))
    for k in range(9): m = N(.42); cadd(o, pan(bp(noise(m, r), 1200, 5200, 1) * np.sin(np.pi * T(m) / .42) ** 1.4, -.6), N(8.4 + .74 * k), .05)
    o += wide(n, r, cbp(80, 420, 1)) * .03; return norm(o * .28 + cconv(o, room3('home')) * .5, .8)
def tail3(gun, kind, i=0):
    """one round let go in each room. In the station it is still leaving when you have reloaded"""
    src = (carbine if gun == 'c' else shotgun)(i); L = dict(line=1.7, works=2.3, station=3.4, train=.8)[kind] * (1.12 if gun == 's' else 1); n = N(L); y = pad(conv(pad(src, n), room3({'line': 'brick'}.get(kind, kind), 7 + i)), n); y = hp(shelf(y, 170, -3, False), 80) * np.minimum(1, T(n) / .010)[:, None]; return finish(norm(comp(y, -20, 2, .004, .2), .8), L * .4)
