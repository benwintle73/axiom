"""Chapter 5: the dry takes (tools/audio/voices/c5, made by speech5.py) put where they are heard: people on a moving train talk up. radio and echo as before."""
import voices as V1; from road import *; from voices import deess, level, speech_db, ax_in; import speech5_cast as C5
def voice5(k):
    who = C5.WHO[k]; how = C5.HOW.get(k, 'near')
    if who in ('kade', 'axiom'):
        V1.WHO[k] = who; keep = V1.VDIR; V1.VDIR = C5DIR
        try: return V1.voice(k)
        finally: V1.VDIR = keep
    keep = MT.C3DIR; MT.C3DIR = C5DIR
    try: x = raw(k)
    finally: MT.C3DIR = keep
    if how == 'echo':
        x = level(x, -28, 3.); lead = .25; n = len(x) + N(lead + 1.9); a = np.zeros(n); a[N(lead):][:len(x)] = x; a = hp(shelf(a, 4200, 3), 160); b = np.zeros(n); d = N(.31); b[d:] = lp(a, 2600, 1)[:-d]; c = np.zeros(n); d = N(.62); c[d:] = lp(a, 1500, 1)[:-d]
        w = conv(pad(a, n), space('small', 91)); w = pad(w.mean(1) if w.ndim > 1 else w, n); return finish(norm(clip(norm(comp(a + b * .20 + c * .10 + w * .03, -20, 2.4, .003, .1), 1.03)), .94), .6)
    x = shelf(x, 200, 2.5, False); x = level(deess(peak(peak(x, 330, -2, 1.), 3000, 2.5, .9)), -26, 3.); n = len(x) + N(.06); return finish(norm(clip(norm(pad(x, n), 1.05)), .94), .04)
