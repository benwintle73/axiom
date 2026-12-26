"""The sounds of a city that is still alive: people behind windows, machines at work, wind, small animals, a war some way off, mains power giving up. Shared by the chapters: assets/audio/life.
usage: python alive.py say DIR_WITH_THE_MODELS [line ...]    then    python alive.py build"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); DRY = HERE + '/voices/life'; OUT = HERE + '/../../assets/audio/life'
# behind glass, never on the screen as a subtitle: you are not meant to be hearing it. {name: (voice, words, (acting, temperature, pauses, speed))}
SAID = {'radio1': ('tv', 'This is an emergency message. Stay indoors. Lock your doors. Keep away from the windows.', (.35, .6, 1.2, 1)), 'radio2': ('tv', 'Do not approach service units. Do not ask them for help. Stay indoors, and wait.', (.35, .6, 1.2, 1)),
        'woman1': ('woman', 'Get away from the window.', (.75, .8, .8, 1)), 'woman2': ('woman', "Don't look. Don't let it see you.", (.8, .8, .8, 1)), 'man1': ('man', 'Turn it off. Turn it off!', (.8, .8, .6, 1)), 'man2': ('man', 'Somebody is down there.', (.7, .8, .8, 1)),
        'child1': ('kid', 'Is it gone?', (.7, .8, .8, 1)), 'child2': ('kid', "Mom? There's a man in the street.", (.7, .8, .9, 1)), 'old1': ('oldman', 'Stay back. Stay quiet.', (.6, .75, .9, 1))}
if __name__ == '__main__' and sys.argv[1] == 'say':
    only = sys.argv[3:]; d = sys.argv[2]; sys.argv = ['speak.py', d, '1']; sys.path.insert(0, HERE); import speak as P, soundfile as sf, soxr; os.makedirs(DRY, exist_ok=True)
    for k, (who, t, how) in SAID.items():
        if only and k not in only: continue
        P.HOW[who] = how; x, r, h = P.take(who, t); sf.write(f'{DRY}/{k}.flac', soxr.resample(x, 24000, P.SR), P.SR); print(k, round(len(x) / 24000, 2), round(r, 2), h, flush=True)
if __name__ == '__main__' and sys.argv[1] == 'build':
    sys.path.insert(0, HERE); import soundfile as sf, soxr, build as B, numpy as np; from voices import *; from city import *
    def said(k):   # a room with a carpet, then a closed window. What gets through is the low half of a voice and a little of its edge
        x, sr = sf.read(f'{DRY}/{k}.flac'); x = soxr.resample(x, sr, SR); x = level(x, -28, 4.); n = len(x) + N(.5); x = pad(x, n)
        if k[:5] == 'radio': r = rng('life', k); x = bp(sat(x * 1.6, 2.2), 420, 3000, 2) + bp(noise(n, r), 900, 3000) * .02
        x = x * .6 + conv(x, space('small', 60))[:n].mean(1) * .5; y = lp(x, 620, 2) + bp(x, 700, 2100, 1) * .24; return finish(norm(clip(norm(y, .97)), .94), .08)
    def curtain(i): # rings along a rail, the cloth after them
        r = rng('curtain', i); n = N(1.); d = .34 + .06 * i; y = bp(noise(n, r), 300, 3600, 1) * env(n, .05, d * .5) * 1.1
        for k in range(16): a = .02 + d * (k / 16) ** .8 + r.uniform(0, .012); y += clack(n, r.uniform(2300, 3600), r, a, .006, 6) * r.uniform(.12, .35)
        return out(lp(y, 2600, 1), i, .9, .1, 'small', .1)
    def switch(i): r = rng('switch', i); n = N(.25); return out(clack(n, 1900, r, 0, .008, 7) * .8 + clack(n, 2600, r, .03, .006, 6) * .5, i, .9, .08, 'small')
    def heave(i): # slats taken by force: a groan through the guides, climbing
        r = rng('heave', i); n = N(1.7); t = T(n); f = 150 + 60 * np.clip(t / 1.1, 0, 1); g = sat(np.sin(2 * np.pi * np.cumsum(f * (1 + .03 * np.sin(2 * np.pi * 23 * t))) / SR) + .5 * np.sin(2 * np.pi * np.cumsum(f * 2.7) / SR), 2.5) * env(n, .12, .5) * .35; y = g + scrape(n, 420, 5200, r, .02, 1.05, 42) * .9 + servo(n, r, 310, .0, 1.1, .3, .4) * .3
        for k in range(8): y += clack(n, 420 * r.uniform(.8, 1.25), r, .08 + k * .13 + r.uniform(0, .04), .04, 12, .9) * .5
        return out(y, i, .94, .2, 'avenue', .3)
    def slip(i): # it gets away and lands on its own bar
        r = rng('slip', i); n = N(1.9); y = scrape(n, 700, 6500, r, 0, .24, 70) * .8
        for a, g in ((.24, 1.), (.39, .4), (.47, .2)): y += (clack(n, 240, r, a, .10, 16) * 1.4 + clack(n, 640, r, a, .05, 14) + body(n, r, 70, .09, a) * 2.4 + grains(n, 40, r, a, .10, (900, 6500), .005, .4)) * g
        return out(y, i, .96, .25, 'avenue', .5, 1.5)
    def scan(i): # a sheet of light has no sound; the thing that makes it does
        r = rng('scan', i); n = N(2.5); t = T(n); u = np.clip(t / 2.3, 0, 1); q = u if i % 2 == 0 else 1 - u; e = np.sin(np.pi * u) ** .5; f = 520 + 240 * q; y = np.sin(2 * np.pi * np.cumsum(f) / SR) * .22 + np.sin(2 * np.pi * np.cumsum(f * 1.503) / SR) * .10 + bp(noise(n, r), 2400, 6800) * (.10 + .07 * np.sign(np.sin(2 * np.pi * 31 * t))); return out(y * e + clack(n, 3100, r, .01, .006, 6) * .25, i, .8, .12, 'avenue')
    def farstep(i): # something heavy puts one foot down, a long way inside the building
        r = rng('farstep', i); n = N(3.4); y = body(n, r, 41, .16) * 3 + body(n, r, 64, .07, .012) * 1.2 + lp(noise(n, r), 240, 2) * env(n, .004, .12) * 3 + clack(n, 190, r, .05, .10, 12) * .25; w = conv(lp(y, 520, 1), space('metro', 90 + i))[:n].mean(1); y = lp(y, 380, 2) * .7 + w * 1.5 + grains(n, 26, r, .5, .5, (1200, 5200), .003, .035); return finish(norm(clip(norm(y, 1.2)), .94), 1.)
    def rats(i): # claws, many, light, and one voice
        r = rng('rats', i); n = N(1.5); y = np.zeros(n); at = .0
        while at < 1.3: m = r.uniform(.4, 1); y += clack(n, r.uniform(3200, 6200), r, at, .003, 5) * .35 * m * np.sin(np.pi * min(1, at / 1.3 + .1)); at += r.exponential(.019)
        for a in (r.uniform(.15, .4), r.uniform(.6, 1.)): m = N(.09); f = r.uniform(4200, 5600); s = np.sin(2 * np.pi * np.cumsum(f + 900 * np.sin(np.pi * np.arange(m) / m)) / SR) * np.hanning(m); q = N(a); y[q:q + m] += s * .30
        return out(y, i, .85, .14, 'metro')
    def pigeons(i): # a dozen pairs of wings at once, thinning as they climb
        r = rng('pigeons', i); n = N(2.6); y = np.zeros(n)
        for b in range(11):
            at = r.uniform(0, .22); per = r.uniform(.082, .105); g = r.uniform(.4, 1)
            for k in range(int(1.9 / per)): m = N(.055); q = N(at + k * per); w = bp(noise(m, r), 500, 3400, 1) * np.hanning(m) + np.pad(hp(noise(N(.006), r), 1500) * np.hanning(N(.006)), (0, m - N(.006))) * .8; (q + m < n) and y.__setitem__(slice(q, q + m), y[q:q + m] + w * g * np.exp(-k * per / .75))
        return out(y, i, .92, .22, 'avenue', .3)
    def rattle(i): # a loose sheet of metal in a gust
        r = rng('rattle', i); n = N(2.4); t = T(n); y = np.zeros(n); at = .05
        while at < 2.: g = np.sin(np.pi * at / 2.05) ** 1.5; y += (clack(n, r.uniform(240, 330), r, at, .05, 14) + clack(n, 900, r, at, .02, 9) * .5) * g * r.uniform(.3, 1); at += r.uniform(.05, .16) / (.5 + g)
        return out(y + bp(noise(n, r), 180, 900, 1) * np.sin(np.pi * np.clip(t / 2.3, 0, 1)) ** 2 * .9, i, .9, .2, 'avenue', .3)
    def flap(i): # wet canvas
        r = rng('flap', i); n = N(1.6); y = np.zeros(n)
        for k in range(r.integers(5, 8)): a = .04 + k * r.uniform(.15, .19); (a < 1.3) and y.__iadd__((bp(noise(n, r), 120, 1500, 1) * env(n, .006, .035, a) * 2.4 + body(n, r, 105, .025, a) * .7) * r.uniform(.4, 1))
        return out(y, i, .9, .15, 'avenue', .2)
    def creak(i): # a hanging sign on two rings
        r = rng('creak', i); n = N(1.8); t = T(n); y = np.zeros(n)
        for a, d in ((.05, .5), (.85, .6)): u = np.clip((t - a) / d, 0, 1); f = r.uniform(620, 760) + 180 * np.sin(np.pi * u); y += sat(np.sin(2 * np.pi * np.cumsum(f * (1 + .015 * np.sign(np.sin(2 * np.pi * 47 * t)))) / SR), 3) * np.sin(np.pi * u) ** 1.4 * .5 + bp(noise(n, r), 1200, 3600) * np.sin(np.pi * u) * .12
        return out(lp(y, 3200, 1), i, .85, .22, 'avenue', .2)
    def gunfar(i): # streets away: the crack is gone, the thump and its echo are left
        r = rng('gunfar', i); n = N(3.2); y = np.zeros(n); at = .02; per = (.092, .11, .075, .13)[i % 4]
        for b in range(r.integers(2, 4)):
            for k in range(r.integers(3, 9)): (at < 2.) and y.__iadd__((lp(noise(n, r), 620, 2) * env(n, .003, .028, at) * 3 + body(n, r, 88, .03, at)) * r.uniform(.7, 1)); at += per
            at += r.uniform(.18, .5)
        w = np.stack([conv(y, space('avenue', 50 + i))[:n].mean(1), conv(y, space('plaza', 51 + i))[:n].mean(1)], 1); return finish(norm(clip(norm(lp(st(y) * .5 + w * .9, 1500, 1) if False else st(lp(y, 1500, 1)) * .5 + w * .9, 1.2))), .8) * .92
    def powerfar(i): r = rng('powerfar', i); n = N(3.); y = body(n, r, 47, .2) * 2.2 + lp(noise(n, r), 300, 2) * env(n, .01, .3) * 3 + sat(sweep(n, 120, 34, .8) * env(n, .01, .8), 2) * .5; w = conv(y, space('avenue', 56 + i))[:n]; return finish(norm(st(y) * .5 + w * .9), 1.) * .9
    def above(i): # a shell on the street, heard from the tunnel under it: the blow comes through the ground, then the tiles tick and grit runs down
        r = rng('above', i); n = N(4.); y = body(n, r, 36, .24) * 3 + body(n, r, 58, .10, .02) * 1.4 + lp(noise(n, r), 170, 2) * env(n, .012, .4) * 4 + sat(sweep(n, 70, 26, .9) * env(n, .015, .5), 2) * .7; g = grains(n, 44, r, .35, 1.5, (1400, 6200), .002, .02); w = conv(lp(y, 420, 1) + g * .5, space('metro', 97 + i))[:n]; return finish(norm(st(lp(y, 300, 2)) * .7 + w * 1.2 + st(g) * .16), 1.) * .92
    def lampdie(i): # a tube that cannot hold its arc: mains hum, stutter, tick of the starter
        r = rng('lampdie', i); n = N(1.3); t = T(n); g = np.zeros(n); at = 0
        while at < 1.1: d = r.uniform(.015, .09); g[N(at):N(at + d)] = r.uniform(.5, 1); at += d + r.uniform(.02, .16)
        g = lp(g, 900, 1); y = sat(sum(a * np.sin(2 * np.pi * 120 * k * t) for k, a in ((1, .5), (2, .5), (3, .4), (5, .3), (9, .2), (15, .1))), 2) * g * .5 + hp(noise(n, r), 3000) * g * .3
        for a in np.flatnonzero(np.diff((g > .25).astype(int)) == 1)[:9] / SR: y += clack(n, 3400, r, a, .005, 6) * .3
        return out(y, i, .85, .14, 'hall')
    B.OUT = os.path.abspath(OUT); os.makedirs(B.OUT, exist_ok=True); B.SHEETS.clear(); v = lambda f, k: (lambda: [f(i) for i in range(k)])
    B.SHEETS['life'] = (1, 72, 36, {**{'lf_' + k: (-20, (lambda k: lambda: [said(k)])(k)) for k in SAID}, 'lf_curtain': (-24, v(curtain, 3)), 'lf_switch': (-28, v(switch, 2)), 'lf_heave': (-18, v(heave, 3)), 'lf_slip': (-15, v(slip, 3)), 'lf_scan': (-27, v(scan, 2)), 'lf_farstep': (-19, v(farstep, 2)), 'lf_rats': (-27, v(rats, 3)), 'lf_pigeons': (-20, v(pigeons, 2)), 'lf_rattle': (-23, v(rattle, 3)), 'lf_flap': (-25, v(flap, 3)), 'lf_creak': (-28, v(creak, 3)), 'lf_lamp': (-26, v(lampdie, 3))})
    B.SHEETS['lifewide'] = (2, 48, 24, {'lf_gunfar': (-25, v(gunfar, 4)), 'lf_powerfar': (-22, v(powerfar, 2)), 'lf_above': (-21, v(above, 3))}); B.build(sys.argv[2:] or list(B.SHEETS))
