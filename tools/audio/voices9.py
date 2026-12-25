"""Chapter 9: the dry takes (tools/audio/voices/c9, made by speak.py) put where they are heard.
One voice goes through four machines. a38: a cone the size of a saucer in a wooden box, valves, all the time in the world. a53: a good intercom. a54: a wall. a99: no loudspeaker that you could point at, and no room left between the words.
chest: out of a metal ribcage, four feet away. He put it there himself, from old recordings, and there is no bottom to it. dream: the way that she sounded in the first minute of the first night"""
import voices5 as V5, voices as V1; from evolution9 import *; from voices import deess, level; from voices8 import tinny; import speech9_cast as C9
SLOW = {'t_coat': .86, 'x_none': .90, 'e1_wait': .84, 'y_wait': .90, 'h_12': .88, 'z_thank': .88, 'v_one': .92, 'e1_may': .95, 'e1_yes': .95}      # said with more time than the take had
def rd9(k):
    keep = MT.C3DIR; MT.C3DIR = C9DIR
    try: return faster(raw(k), SLOW[k]) if k in SLOW else raw(k)
    finally: MT.C3DIR = keep
def like1(k, who):      # exactly as chapter 1 did it
    V1.WHO[k] = who; keep = V1.VDIR; V1.VDIR = C9DIR; t0 = V1.take; V1.take = lambda q: faster(t0(q), SLOW[q]) if q in SLOW else t0(q)
    try: return V1.voice(k)
    finally: V1.VDIR = keep; V1.take = t0
def tight(x, gap, thr=-38):
    """no silence inside a line is longer than gap seconds"""
    e = todb(follow(x / np.abs(x).max(), .002, .03)) > thr; w = N(.01); q = [e[i:i + w].any() for i in range(0, len(x), w)]; a = next(i for i, v in enumerate(q) if v); b = len(q) - next(i for i, v in enumerate(q[::-1]) if v); out = []; i = a
    while i < b:
        j = i
        while j < b and q[j] == q[i]: j += 1
        s = x[i * w:j * w]
        if not q[i] and j - i > gap / .01: m = int(gap / .01) * w // 2; f = np.linspace(1, 0, m); s = np.concatenate((s[:m] * f, s[-m:] * f[::-1]))
        out.append(s); i = j
    return np.concatenate([np.zeros(N(.02))] + out + [np.zeros(N(.03))])
def faster(x, k):
    """quicker without being higher, or slower without being lower"""
    import subprocess; return np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-f', 'f32le', '-ar', '48000', '-ac', '1', '-i', '-', '-af', f'atempo={k}', '-f', 'f32le', '-'], input=x.astype('<f4').tobytes(), capture_output=True, check=True).stdout, '<f4').astype(float)
def fin_(y, fade=.3): return finish(norm(clip(norm(y, .95))), fade)
def wet_(y, kind, n, seed=0): return pad(conv(y, room9(kind, seed)).mean(1), n)
def voice9(k):
    how = C9.HOW[k]; r = rng('voice9', k)
    if how == 'near': return like1(k, 'kade')
    if how == 'dream': return like1(k, 'echo')
    x = rd9(k)
    if how == 'close':      # air where there was voice
        e = follow(x, .006, .07); x = shelf(x, 240, -2.5, False) + bp(noise(len(x), r), 1600, 6800, 1) * e * .12; x = level(deess(x), -27, 3.2); n = len(x) + N(.2); y = pad(x, n); return fin_(y + wet_(y, 'home', n) * .025, .06)
    if how == 'call':       # as loud as he has got, and the room says it back to him
        x = level(sat(norm(peak(x, 2400, 3, .9)) * .9, 1.3), -26, 3.2); n = len(x) + N(.9); y = pad(x, n); return fin_(comp(y + wet_(y, 'lib', n) * .20, -20, 2., .004, .15), .7)      # and the hall itself does the rest
    if how == 'open':       # somebody beside you: a glass hall, or a room with a bed in it
        lib = k[:2] == 'j_' or k[0] == 't'; x = level(deess(x), -27, 2.6); n = len(x) + N(.6 if lib else .4); y = pad(shelf(x, 210, -1., False), n); return fin_(comp(y + wet_(y, 'lib' if lib else 'home', n) * (.055 if lib else .05), -20, 2., .004, .1), .4 if lib else .12)
    if how == 'door':       # a brass plate with holes in it, beside a bell
        x = level(x, -25, 3.); n = len(x) + N(.8); y = tinny(pad(x, n), 230, 5200, 1.3, 2.5); return fin_(y + wet_(y, 'ridge', n) * .05, .4)
    if how == 'speaker':
        x = level(x, -25, 3.); n = len(x) + N(1.2); y = tinny(pad(x, n), 170, 6200, 1.2, 1.5); return fin_(y + wet_(y, 'week', n) * .07, .5)
    if how == 'a38':        # it speaks as if somebody might be asleep in the next room
        x = level(x, -26, 2.8); lead = .30; n = len(x) + N(lead + .9); a = np.zeros(n); a[N(lead):][:len(x)] = x; t = T(n); a = np.interp(t + .00045 * np.sin(2 * np.pi * .9 * t) + .0001 * np.sin(2 * np.pi * 6.3 * t), t, a); y = tinny(peak(a, 420, 3.5, .9), 210, 4000, 1.7, 2.); g = np.clip(t / .12, 0, 1) * np.clip((n / SR - t) / .35, 0, 1)
        y = y + (sum(q * np.sin(2 * np.pi * f * t) for f, q in ((120, .010), (240, .007), (360, .004))) + bp(noise(n, r), 400, 3600, 1) * .010) * g; return fin_(y + clack(n, 900, r, .03, .010, 7) * .05 + wet_(y, 'shop', n) * .07, .3)
    if how == 'a53':
        x = level(x, -26, 3.); n = len(x) + N(1.1); y = tinny(pad(x, n), 180, 5400, 1.25, 1.5); return fin_(y + wet_(y, 'cor', n) * .10, .5)
    if how == 'a54':
        x = level(faster(tight(x, .22), 1.05), -26, 3.); n = len(x) + N(.9); y = peak(bp(pad(x, n), 120, 9000, 1), 3200, 1.5, 1.); return fin_(y + wet_(y, 'week', n) * .06, .4)
    if how == 'a99':        # clean, and quick, and all of it the same height
        x = level(faster(tight(x, .05), 1.16), -30, 5.); n = len(x) + N(.5); y = hp(pad(x, n), 150); d = np.zeros(n); m = N(.004); d[m:] = y[:-m]; return fin_(y + d * .25 + wet_(y, 'shaft', n) * .035, .2)
    if how == 'chest':
        said = C9.SAID[k] == 'MERCER'; x = level(x, -25, 3.4); n = len(x) + N(.8); a = pad(x, n); y = tinny(a, 330 if said else 250, 3300 if said else 4300, 1.7 if said else 1.35, 3.); y = y + (bp(y, 480, 540, 1) * .9 + bp(y, 1130, 1230, 1) * .6 + bp(y, 1910, 2040, 1) * .35) * (.55 if said else .28)      # the ribs
        if said: t = T(n); y = np.interp(t + .0009 * np.sin(2 * np.pi * .7 * t), t, y) + bp(noise(n, r), 700, 3200, 1) * .016 * np.clip(t / .03, 0, 1) * np.clip((len(x) / SR + .05 - t) / .02, 0, 1)      # a recording: it starts, and it stops
        return fin_(y + wet_(y, 'lib' if said else 'home', n) * (.05 if said else .045), .3)
    if how == 'old':
        x = level(x, -25, 3.); n = len(x) + N(.9); y = tinny(pad(x, n), 290, 3900, 1.8, 3.5); y = y * (1 + .08 * np.sin(2 * np.pi * 47 * T(n))) + crush(y, 3, 7) * .16; return fin_(y + wet_(y, 'cor' if k[0] == 'y' else 'shop', n) * .09, .4)
    x = level(x, -27, 3.); n = len(x) + N(.7); y = pad(peak(shelf(deess(x), 3800, 2.5), 240, 1.5, 1.), n); d = np.zeros(n); m = N(.021); d[m:] = lp(y, 2300, 1)[:-m]; return fin_(comp(y + d * .16 + wet_(y, 'home', n) * .05, -20, 2., .004, .1), .25)      # wire: one thin double, that keeps time
def held9(x, target, top=.88):
    """no syllable goes over full scale once the line is as loud as the table wants it: turned down ahead of the peak, never cut off"""
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    for _ in range(3): cap = top * db(V1.speech_db(x) - target); g = np.minimum(1, cap / (maximum_filter1d(np.abs(x), N(.012)) + 1e-9)); x = x * uniform_filter1d(g, N(.006))
    return x
