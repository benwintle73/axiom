"""Chapter 4: the dry takes (tools/audio/voices/c4, made by speech4.py) put where they are heard.
kade, axiom    exactly as in chapters 1 to 3        near   somebody in front of you: the game gives them their place and the radio when they are far away
lost           the line going under the hills: it thins, it drops, and the last word does not arrive          echo   she is nowhere. Close, no room, and the same words again a little late"""
import voices as V1; from country import *; from voices import deess, level, speech_db, ax_in; import speech4_cast as C4
def voice4(k):
    who = C4.WHO[k]; r = rng('voice4', k); how = C4.HOW.get(k, 'near')
    if who in ('kade', 'axiom'):
        V1.WHO[k] = who; keep = V1.VDIR; V1.VDIR = C4DIR
        try: return V1.voice(k)
        finally: V1.VDIR = keep
    keep = MT.C3DIR; MT.C3DIR = C4DIR
    try: x = raw(k)
    finally: MT.C3DIR = keep
    if how == 'echo':
        x = level(x, -28, 3.); lead = .25; n = len(x) + N(lead + 1.9); a = np.zeros(n); a[N(lead):][:len(x)] = x; a = hp(shelf(a, 4200, 3), 160); b = np.zeros(n); d = N(.31); b[d:] = lp(a, 2600, 1)[:-d]; c = np.zeros(n); d = N(.62); c[d:] = lp(a, 1500, 1)[:-d]
        w = conv(pad(a, n), space('small', 91)); w = pad(w.mean(1) if w.ndim > 1 else w, n); return finish(norm(clip(norm(comp(a + b * .20 + c * .10 + w * .03, -20, 2.4, .003, .1), 1.03)), .94), .6)
    x = shelf(x, 200, 2.5, False); x = level(deess(peak(peak(x, 330, -2, 1.), 3000, 2.5, .9)), -26, 3.); n = len(x) + N(.06); x = pad(x, n)
    if how == 'lost':
        n = len(x) + N(.5); x = pad(x, n); t = T(n); u = t / (n / SR); g = clfo(n, range(4, 30), r, 0, 1); drop = np.clip((g - .10 - .62 * np.clip((u - .35) / .6, 0, 1)) / .10, 0, 1) * (u < .93); hiss = bp(noise(n, r), 700, 4600) * (.05 + .16 * u) * np.clip((n / SR - t) / .2, 0, 1); return finish(norm(clip(norm(sat(x * drop * 1.3, 1.3) + hiss * (1.3 - drop) * .5, 1.05)), .94), .04)
    return finish(norm(clip(norm(x, 1.05)), .94), .04)
