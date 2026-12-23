"""Puts the dry takes (tools/audio/voices, made by speech.py) into their characters.
echo: close, clean, a small even shimmer. kade: a hand's width from the ear, tired. axiom: everywhere at once, warm. band: a frightened controller through a cheap handset. juno: coming apart in static, less each time."""
import subprocess, os
from score import *
VDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'voices')
WHO = {**dict.fromkeys('echo1 echo2 echo3 echo4'.split(), 'echo'), **dict.fromkeys('zero1 zero2 called shutter plaza plaza2 lift reaperDown'.split(), 'axiom'), **dict.fromkeys('street column'.split(), 'band'), **dict.fromkeys('radio1 radio2 radio3'.split(), 'juno'), **dict.fromkeys('wake first scouts arcade emp hunters hesitate way metro reaper liftHere quiet'.split(), 'kade')}
def take(k): x = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f'{VDIR}/{k}.flac', '-af', 'aresample=48000:filter_size=64', '-f', 'f32le', '-ac', '1', '-'], capture_output=True, check=True).stdout, '<f4').astype(float); return hp(np.concatenate([np.zeros(N(.02)), x, np.zeros(N(.05))]), 60)
def deess(x, thr=-26, f=5200): h = hp(x, f); return x - h * (1 - db(-np.maximum(0, todb(follow(h, .001, .03)) - thr) * .7))
def level(x, thr=-24, ratio=3.): x = norm(x, .9); return norm(comp(comp(x, thr, ratio, .004, .12), -12, 4, .001, .05), .9)
def speech_db(x):
    """gated loudness of the talking, not of the pauses"""
    y = kweight(x) if x.ndim == 1 else kweight(x).mean(1); w = N(.05); p = np.array([(y[i:i + w] ** 2).mean() for i in range(0, len(y) - w, w)]); p = p[p > p.max() * .01]; return -.691 + 10 * np.log10(p.mean() + 1e-12)
def voice(k):
    who = WHO[k]; r = rng('voice', k); x = take(k)
    if who == 'echo':
        x = level(deess(peak(shelf(x, 220, -3, False), 3000, 2, 1.)), -26, 2.6); n = len(x) + N(1.1); x = pad(x, n); t = T(n); d = np.interp(t - .013 - .0009 * np.sin(2 * np.pi * .5 * t), t, x); w = conv(hp(x, 300), space('metro', 81))[:n].mean(1); y = x + d * .16 + w * .07   # the double never drifts: the same hand draws both
    if who == 'kade':
        x = peak(peak(shelf(x, 190, 3.5, False), 320, -2.5, 1.), 2600, 3, .9); x = level(deess(sat(norm(x) * .9, 1.25)), -28, 3.6); n = len(x) + N(.12); y = pad(x, n) + conv(pad(x, n), space('small', 82))[:n].mean(1) * .035
    if who == 'axiom':
        x = level(deess(peak(shelf(x, 230, 2, False), 3400, 2, 1.)), -26, 3.); n = len(x) + N(.9); x = pad(x, n); t = T(n); o = []
        for c, (dl, f) in enumerate(((.0121, .23), (.0164, .31))): o.append(x + np.interp(t - dl - .0011 * np.sin(2 * np.pi * f * t), t, x) * .22)
        w = conv(hp(lp(x, 5200), 260), space('plaza', 83))[:n]; y = np.stack(o, 1) + w * .11
    if who == 'band':
        x = level(x, -30, 6.); n = len(x) + N(.05); x = pad(x, n); q = bp(sat(peak(x, 1500, 5, .9) * 1.6, 2.4), 360, 3300, 3); h = clfo(n, range(2, 14), r, .3, 1.); y = q * (1 - .22 * (1 - h)) + bp(noise(n, r), 700, 3600) * .055 * (1.4 - h) + np.sin(2 * np.pi * 400 * T(n)) * .006; y = comp(y, -20, 4, .002, .08)
    if who == 'juno':
        s = {'radio1': 1., 'radio2': .75, 'radio3': .42}[k]; x = level(x, -28, 4.); lead = .55; n = len(x) + N(lead + .7); a = np.zeros(n); a[N(lead):][:len(x)] = x; t = T(n); q = bp(sat(peak(a, 1700, 4, .9) * 1.4, 1.9), 330, 3500, 2)
        e = follow(a, .01, .12); g = clfo(n, range(3, 26), r, 0, 1); drop = np.clip((g - .16 * s) / .1, .30, 1); st_ = bp(noise(n, r), 600, 5200) * (.10 + .20 * s * (1 - g)) * np.clip(t / .04, 0, 1) * np.clip((n / SR - t) / .25, 0, 1); cr = np.zeros(n)     # fading never takes a whole word: words are why she called
        for _ in range(int(26 * s * n / SR)): m = N(r.uniform(.002, .02)); i = r.integers(n - m); cr[i:i + m] += hp(noise(m, r), 900) * np.hanning(m) * r.uniform(.3, 1.4)
        wh = np.sin(2 * np.pi * np.cumsum(900 + 700 * lp(r.standard_normal(n), 1.2, 1) * 60) / SR) * .02 * s; y = q * drop + (st_ + cr * .5 + wh) * (1 - .45 * np.clip(e * 3, 0, 1)); y = comp(bp(y, 300, 4600, 1), -20, 3, .002, .08)
    return finish(norm(clip(norm(y, 1.05)), .94), .04)
def ax_in(i=0): n = N(.8); y = chime(n, 72, 0, .16) * .8 + chime(n, 79, .14, .3); w = conv(y, space('plaza', 84))[:n]; return finish(norm(st(y) + w * .3), .2) * .85
