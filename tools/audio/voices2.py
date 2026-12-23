"""Chapter 2: the dry takes (tools/audio/voices/c2, made by speech2.py) put where they are heard.
kade, axiom     exactly as in chapter 1: inside the head, and everywhere            juno   the same three takes, once more, from the tape he plays every night
near            somebody standing in front of you: dry, close, nothing added. The game puts them in their place and their room
shout           Pip, thirty metres off in the fog                                    set    Pip on a toy walkie-talkie
house           a loudspeaker the size of a coin, in a porch                         roof   Okoro and Kade in the open, over water"""
import voices as V1
from flood import *; from voices import deess, level, speech_db, ax_in
import speech2_cast as C2
V1.VDIR2 = V1.VDIR + '/c2'
def take2(k): return hp(np.concatenate([np.zeros(N(.02)), np.frombuffer(subprocess_run(f'{V1.VDIR2}/{k}.flac'), '<f4').astype(float), np.zeros(N(.05))]), 60)
def subprocess_run(p): import subprocess; return subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', p, '-af', 'aresample=48000:filter_size=64', '-f', 'f32le', '-ac', '1', '-'], capture_output=True, check=True).stdout
def tape():
    """the call from the end of chapter 1, all three pieces on one worn tape: hiss, a slow wow, the click of the key"""
    r = rng('tape'); n = N(4.9); a = np.zeros(n)
    for k, at in (('radio1', .35), ('radio2', 1.35), ('radio3', 3.0)): x = level(V1.take(k), -28, 4.); a[N(at):][:len(x)] += x[:n - N(at)]
    t = T(n); a = np.interp(t - .002 - .0012 * np.sin(2 * np.pi * .55 * t), t, a); q = bp(sat(peak(a, 1700, 4, .9) * 1.4, 1.8), 330, 3500, 2); e = follow(a, .01, .12); g = clfo(n, range(3, 26), r, 0, 1); drop = np.clip((g - .09) / .1, .42, 1)
    y = q * drop + bp(noise(n, r), 600, 5200) * (.10 + .10 * (1 - g)) * np.clip(t / .04, 0, 1) * np.clip((n / SR - t) / .2, 0, 1) * (1 - .45 * np.clip(e * 3, 0, 1)); y += clack(n, 1500, r, .02, .01, 8) * .35 + clack(n, 1300, r, 4.72, .012, 8) * .35; return finish(norm(clip(norm(comp(bp(y, 300, 4600, 1), -20, 3, .002, .08), 1.05)), .94), .04)
def voice2(k):
    if k == 'f_radio': return tape()
    who = C2.WHO[k]; r = rng('voice2', k)
    if who in ('kade', 'axiom') and not k.startswith('o_'):      # the very same chain as in chapter 1
        V1.WHO[k] = who; keep = V1.VDIR; V1.VDIR = V1.VDIR2
        try: return V1.voice(k)
        finally: V1.VDIR = keep
    x = take2(k); how = C2.HOW.get(k, 'near')
    if who == 'house': x = level(x, -30, 5.); n = len(x) + N(.5); x = pad(x, n); y = bp(sat(peak(peak(x, 1250, 5, 1.6), 2700, 5, 2.) * 1.3, 1.7), 420, 6200, 2); y = wet(y + lp(y, 900) * .2, 'fog', .16); return finish(norm(clip(norm(y, 1.05)), .92), .1)
    x = shelf(x, 200, 1.5 if who in ('lena', 'rana', 'ilse', 'pip') else 2.5, False); x = level(deess(peak(peak(x, 330, -2, 1.), 3000, 2.5, .9)), -26, 3.)
    if how == 'near': n = len(x) + N(.06); y = pad(x, n) + conv(pad(x, n), space('small', 85))[:n].mean(1) * .02
    if how == 'shout': n = len(x) + N(1.1); x = pad(x, n); y = lp(shelf(x, 260, -5, False), 3600, 1) * .9 + conv(x, room2('fog', 4))[:n].mean(1) * .55
    if how == 'cry': n = len(x) + N(.7); x = pad(sat(x * 1.2, 1.5), n); y = lp(shelf(x, 300, -4, False), 4600, 1) + conv(x, room2('fog', 5))[:n].mean(1) * .3
    if how == 'set':
        n = len(x) + N(.26); a = np.zeros(n); a[N(.12):][:len(x)] = x; y = bp(sat(peak(a, 1900, 5, .9) * 1.3, 1.7), 360, 5200, 2); h = bp(noise(n, r), 1200, 5200); t = T(n); y = y + h * .02 * np.clip((n / SR - t) / .05, 0, 1) + clack(n, 2100, r, .01, .008, 8) * .25 + chime(n, 91, .03, .02) * .12 + bp(noise(n, r), 900, 5000) * env(n, .002, .03, n / SR - .1) * .5; y = comp(y, -20, 3, .002, .08)
    if how == 'roof': n = len(x) + N(.6); x = pad(x, n); y = x + conv(hp(x, 180), room2('roof', 6))[:n].mean(1) * .10
    return finish(norm(clip(norm(y, 1.05)), .94), .04)
