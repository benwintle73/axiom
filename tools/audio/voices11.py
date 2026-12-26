"""Chapter 11: the dry takes (tools/audio/voices/c11, made by speak.py and speak_ja.py) put where they are heard. Categories: speech11_cast.py. The rooms of the people beside you are the game's; what is baked in here is what a voice comes out of"""
import voices5 as V5, voices as V1; from tokyo import *; from voices import deess, level; from voices8 import tinny; from voices9 import held9; import speech11_cast as C11
fin_ = lambda y, fade=.3: finish(norm(clip(norm(y, .95))), fade); wet_ = lambda y, kind, n, seed=0: pad(conv(y, room11(kind, seed)).mean(1), n)
def like1(k, who):      # exactly as chapter 1 did it
    V1.WHO[k] = who; keep = V1.VDIR; V1.VDIR = C11DIR
    try: return V1.voice(k)
    finally: V1.VDIR = keep
def voice11(k):
    how = C11.HOW[k]; r = rng('voice11', k)
    if how == 'near': return like1(k, 'kade')
    if how == 'dream': return like1(k, 'echo')
    x = raw11(k)
    if how == 'close': e = follow(x, .006, .07); x = shelf(x, 240, -2.5, False) + bp(noise(len(x), r), 1600, 6800, 1) * e * .10; x = level(deess(x), -27, 3.2); n = len(x) + N(.15); y = pad(x, n); return fin_((lp(y, 3400, 1) if k == 'o_hood' else y) + wet_(y, 'paper', n) * .03, .06)
    if how == 'open': x = level(deess(x), -27, 2.8); n = len(x) + N(.25); y = pad(shelf(x, 220, -1.5, False), n); return fin_(comp(y + wet_(y, 'lane', n) * .03, -20, 2., .004, .1), .1)
    if how == 'room': x = level(deess(x), -27, 2.8); n = len(x) + N(.3); y = pad(shelf(x, 210, -1., False), n); return fin_(comp(y + wet_(y, 'paper', n) * .05, -20, 2., .004, .1), .12)
    if how in ('hand', 'far'):      # a flat orange telephone with a lead seal on it; 'far': somebody shouting at theirs
        x = level(x, -25 if how == 'far' else -26, 3.); n = len(x) + N(.35); y = tinny(pad(x, n), 360, 4600, 1.5 if how == 'far' else 1.2, 2.5); return fin_(y + bp(y, 1700, 1950, 1) * .22 + bp(noise(n, r), 900, 4000, 1) * .010 * np.clip((n / SR - .12 - T(n)) / .06, 0, 1), .12)
    if how == 'speaker':
        x = level(x, -25, 3.); n = len(x) + N(1.3); y = tinny(pad(x, n), 260, 4200, 1.4, 2.5); d = np.zeros(n); [d.__setitem__(slice(N(s), None), d[N(s):] + lp(y, f, 1)[:-N(s)] * g) for s, g, f in ((.14, .22, 2400), (.31, .11, 1500))]; return fin_(y + d + wet_(y, 'square', n) * .07, .6)
    if how == 'hall':      # a recording made one afternoon by a man with a good voice, played in an empty place ever since
        x = level(x, -25, 3.); n = len(x) + N(1.9); t = T(n); y = pad(x, n); y = np.interp(t + .0005 * np.sin(2 * np.pi * .8 * t), t, y); y = tinny(y, 300, 3800, 1.4, 2.5); d = np.zeros(n); m = N(.092); d[m:] += lp(y, 2600, 1)[:-m] * .34; return fin_(y + d + wet_(y, 'under' if k[0] == 'n' else 'street', n) * .16 + bp(noise(n, r), 700, 3200, 1) * .008 * np.clip((n / SR - .4 - t) / .2, 0, 1), .7)
    if how == 'unit': x = level(x, -26, 2.8); n = len(x) + N(.5); y = tinny(pad(x, n), 230, 5600, 1.2, 1.8); return fin_(y + peak(y, 1650, 5, 2) * .25 + wet_(y, 'lane', n) * .05, .2)
    if how == 'lord':      # out of the whole mast at once: a small question, very large
        x = level(x, -24, 3.2); n = len(x) + N(3.2); a = pad(x, n); t = T(n); q = np.interp(t * .5, t, a); w = np.zeros(n)
        import pyworld as pw; f, tt = pw.harvest(np.ascontiguousarray(a), SR, f0_floor=60, f0_ceil=420); sp = pw.cheaptrick(a, f, tt, SR); ap = pw.d4c(a, f, tt, SR); lo = pad(pw.synthesize(f * .5, sp, ap, SR), n); y = a * .55 + lo * .9 + peak(peak(sat(a + lo, 2.), 147, 6, 3), 221, 5, 3) * .35; y = tinny(y, 90, 3600, 1.2, 1.5)
        for s, g, fc in ((.19, .34, 1900), (.41, .24, 1300), (.83, .16, 900)): w[N(s):] += lp(y, fc, 1)[:-N(s)] * g
        return fin_(y + w + wet_(y, 'mast', n) * .2 + wet_(y, 'square', n) * .2, 1.2)
    x = level(x, -25, 3.); n = len(x) + N(.8); a = pad(x, n); t = T(n); y = sat(peak(bp(a * (.74 + .26 * np.sin(2 * np.pi * 52 * t)), 230, 4600, 1), 1250, 5, 1.1) * 1.6, 1.8); return fin_(y + wet_(y, 'lane', n) * .06, .35)      # tin
