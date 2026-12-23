"""Chapter 3: the dry takes (tools/audio/voices/c3, made by speech3.py) put where they are heard.
kade, axiom    exactly as in chapters 1 and 2                 signal   the daughter on the bad line, as at the end of chapter 1
near           somebody in front of you, dry: the game gives them their place, their room, and the radio when they are far away
loud           the same, called across a hall                 pa       Reyes through the station's own loudspeakers: iron horns that have not spoken for two months"""
import voices as V1; from metro import *; from voices import deess, level, speech_db, ax_in; import speech3_cast as C3
def voice3(k):
    who = C3.WHO[k]; r = rng('voice3', k); how = C3.HOW.get(k, 'near')
    if who in ('kade', 'axiom'):
        V1.WHO[k] = who; keep = V1.VDIR; V1.VDIR = C3DIR
        try: return V1.voice(k)
        finally: V1.VDIR = keep
    x = raw(k)
    if how == 'signal':
        x = level(x, -28, 4.); lead = .5; n = len(x) + N(lead + .42); a = np.zeros(n); a[N(lead):][:len(x)] = x; t = T(n); s = .55; q = bp(sat(peak(a, 1700, 4, .9) * 1.4, 1.9), 330, 3500, 2); e = follow(a, .01, .12); g = clfo(n, range(3, 26), r, 0, 1); drop = np.clip((g - .16 * s) / .1, .34, 1); st_ = bp(noise(n, r), 600, 5200) * (.10 + .20 * s * (1 - g)) * np.clip(t / .04, 0, 1) * np.clip((n / SR - t) / .25, 0, 1); cr = np.zeros(n)
        for _ in range(int(26 * s * n / SR)): m = N(r.uniform(.002, .02)); i = r.integers(n - m); cr[i:i + m] += hp(noise(m, r), 900) * np.hanning(m) * r.uniform(.3, 1.4)
        y = q * drop + (st_ + cr * .5) * (1 - .45 * np.clip(e * 3, 0, 1)); return finish(norm(clip(norm(comp(bp(y, 300, 4600, 1), -20, 3, .002, .08), 1.05)), .94), .04)
    x = shelf(x, 200, 1.5 if who in ('lena', 'pip') else 2.5, False)
    if how == 'pa':
        x = level(deess(x), -30, 5.); lead = .22; n = len(x) + N(lead + .5); a = np.zeros(n); a[N(lead):][:len(x)] = x; t = T(n); q = bp(sat(peak(peak(peak(a, 820, 4, 1.8), 1650, 6, 1.4), 2900, 5, 1.8) * 1.5, 2.), 340, 5600, 2); q = q + np.interp(t - .0034, t, q) * .35; on = np.clip((t - .03) / .01, 0, 1) * np.clip((n / SR - .06 - t) / .02, 0, 1); hum = sum(g * np.sin(2 * np.pi * f * t) for f, g in ((100, .5), (300, 1), (500, .5), (700, .35))) * .012 + bp(noise(n, r), 900, 4800) * .02
        y = q + hum * on + (clack(n, 900, r, .03, .02, 9) + body(n, r, 240, .02, .03)) * .22 + clack(n, 1000, r, n / SR - .08, .012, 8) * .16; return finish(norm(clip(norm(comp(y, -20, 3, .002, .08), 1.08)), .94), .02)
    x = level(deess(peak(peak(x, 330, -2, 1.), 3000, 2.5 if how == 'near' else 4., .9)), -26, 3. if how == 'near' else 4.); n = len(x) + N(.06 if how == 'near' else .3); x = pad(x, n)
    return finish(norm(clip(norm(x + conv(x, space('small', 85) if how == 'near' else room3('home', 8))[:n].mean(1) * (.02 if how == 'near' else .045), 1.05)), .94), .04)
