"""The prologue: the dry takes (tools/audio/voices/c0, made by speech0.py) put where they are heard.
kade       exactly as in every chapter: he is 46 and an inch away, and all of this was thirty-eight years ago
near       in front of you, dry; the game gives them their place and their room      close   the same, under the breath: more breath, less chest, because somebody is asleep
up         called over an engine or a disaster
ceiling    THE STEWARD: hospital loudspeakers, eight inches of paper cone in a white grille, forty of them on one line. Nothing like AXIOM, who has no loudspeaker, is in both ears at once and never needs to clear its throat: this one has a click, a two-tone bell, a hum and an edge
set        a small television      phone   a handset held away from Grace's ear"""
import voices as V1; from cold import *; from voices import deess, level, speech_db; import speech0_cast as C0
def voice0(k):
    who = C0.WHO[k]; r = rng('voice0', k); how = C0.HOW.get(k, 'near')
    if who == 'kade':
        V1.WHO[k] = who; keep = V1.VDIR; V1.VDIR = C0DIR
        try: return V1.voice(k)
        finally: V1.VDIR = keep
    x = raw0(k)
    if how == 'ceiling':
        x = level(deess(x), -28, 4.); lead = .10; n = len(x) + N(lead + .28); a = np.zeros(n); a[N(lead):][:len(x)] = x; t = T(n); q = bp(sat(peak(peak(a, 800, 1.5, 1.4), 2700, 5, 1.) * 1.1, 1.25), 240, 6800, 2); on = np.clip((t - .02) / .01, 0, 1) * np.clip((n / SR - .05 - t) / .02, 0, 1)
        y = q + (sum(g * np.sin(2 * np.pi * f * t) for f, g in ((100, .3), (200, .6), (400, .3))) * .008 + bp(noise(n, r), 1200, 5200) * .008) * on + clack(n, 1300, r, .02, .010, 7) * .08 + clack(n, 1150, r, n / SR - .06, .008, 7) * .06; return finish(norm(clip(norm(comp(y, -20, 2.5, .003, .08), 1.05))), .02) * .94
    if how == 'set':
        x = level(deess(x), -28, 4.); n = len(x) + N(.05); x = pad(x, n); y = SPK(x); y = y + cfilt(noise(n, r), cbp(900, 6000)) * .006; return finish(norm(clip(norm(comp(y, -20, 3, .003, .08), 1.05))), .03) * .94
    if how == 'phone':
        x = level(x, -30, 5.); lead = .30; n = len(x) + N(lead + .3); a = np.zeros(n); a[N(lead):][:len(x)] = x; t = T(n); q = bp(sat(peak(a, 1500, 5, .9) * 1.5, 2.1), 340, 3300, 3); h = clfo(n, range(2, 14), r, .55, 1.); on = np.clip((t - .05) / .02, 0, 1) * np.clip((n / SR - t) / .1, 0, 1); cr = np.zeros(n)
        for _ in range(int(9 * n / SR)): m = N(r.uniform(.001, .008)); i = r.integers(n - m); cr[i:i + m] += hp(noise(m, r), 900) * np.hanning(m) * r.uniform(.3, 1.2)
        y = q * h + (bp(noise(n, r), 600, 3400) * .035 + np.sin(2 * np.pi * 50 * t) * .004 + cr * .14) * on + clack(n, 1500, r, .04, .010, 8) * .16; return finish(norm(clip(norm(comp(y, -20, 3, .002, .08), 1.05))), .04) * .94
    boy = who == 'boy'; x = shelf(x, 200, 1. if boy else 2.5, False); x = peak(peak(x, 330, -2 if boy else -1.5, 1.), 3000, 2.5 if how != 'up' else 4., .9)
    if how == 'close': e = follow(x, .006, .07); br = bp(noise(len(x), r), 1600, 6800, 1); x = shelf(x, 240, -2.5, False) + br * e * .14      # air where there was voice
    x = level(deess(x), -26, 3. if how != 'up' else 4.); n = len(x) + N(.06); x = pad(x, n); return finish(norm(clip(norm(x + conv(x, space('small', 86))[:n].mean(1) * .018, 1.05))), .04) * .94
def st_bell(i=0):
    """before the Steward speaks: two soft notes going down a third, on a real loudspeaker. Every hospital you were ever small in has it"""
    r = rng('st bell'); n = N(1.3); y = chime(n, 76, .03, .30, a=.006) + chime(n, 72, .30, .42, a=.006); y = bp(sat(y * 1.1, 1.4), 260, 4200, 2) + clack(n, 1300, r, .005, .008, 7) * .05; return finish(norm(y), .3) * .9
