"""Score of the prologue, 'The Cold Week'. Same key, same beat (.64 s). This is where the tune comes from.
Mum hums four notes to him so that he will count his steps by them: G, E flat, D, A. Thirty-eight years later a machine will ask the world a question with them (ECHO), and the world will answer (A C D G). Here it is only a lullaby, played on a toy piano that has two dead keys, in the wrong rooms.
SEED      in three, not in four, because it is for rocking: G . E flat | D . . | A . .       It is not finished anywhere in the chapter until the light comes
layers    ward  almost nothing      halls  the porters' own fifth, and time passing      seen  the same fifth, kinder and faster, which is worse      oven  heat      crank  the engine's rhythm before there is an engine
          a1 a2 a3  the asking: a held breath, then the breath under it, then what is under that. They only ever add. Each question also raises the floor a semitone (ask0)
One-shots: open0 (15.8 s, over black), after0 (43.5 s, morning, and then the title), and the small signs."""
from score3 import *; from cold import *
WARD = room0('ward', 5); LONG = room0('corridor', 5)
def m0(x, wet=.4, pk=.85, ir=None, **k): return master(x + cconv(x, WARD if ir is None else ir) * wet * .7 + cconv(x, HALL) * wet * .6, pk, **k)
def toy(m, r, vel=1., sec=2.6):
    """a toy piano: steel rods, a wooden box, plastic keys. Somebody left it in a children's ward. The upper partials are never where they should be"""
    n = N(sec); f = HZ(m); t = T(n); y = sum(a * np.exp(-t / k) * np.sin(2 * np.pi * f * q * t + r.uniform(0, 6)) for q, a, k in ((1, 1., .85), (2.005, .34, .5), (3.93, .22 * vel, .22), (6.61, .13 * vel, .10), (9.4, .06 * vel, .05)) if f * q < 12000); y *= 1 - np.exp(-t / .0015); return (y + clack(n, 1900, r, 0, .006, 6) * .05 * vel + body(n, r, 210, .016) * .12) * vel * .8
def hum(m, sec, r, g=1.):
    """a woman humming with her mouth shut, not for an audience: breath first, pitch found from below, a tremble that is mostly tiredness"""
    n = N(sec); t = T(n); f = HZ(m) * 2 ** ((-.7 * np.exp(-t / .07) + .13 * np.sin(2 * np.pi * 4.7 * t + 1) * np.clip(t / .7, 0, 1) + .05 * lp(r.standard_normal(n), 3, 1) * 40) / 12); p = 2 * np.pi * np.cumsum(f) / SR; e = swell(n, .14, min(.5, sec * .4)); x = sum(np.sin(k * p) / k ** 1.7 for k in range(1, 9)); x = peak(peak(lp(x, 1500, 1), 290, 7, 1.4), 1050, -5, 1.2) + bp(noise(n, r), 900, 2600, 1) * .05; return x * e * g
SEED = ((0, 67), (2, 75), (3, 74), (6, 69)); REST = ((9, 69), (11, 72), (12, 74), (15, 67))
def ward0():
    """16 bars, 41 s. A chord that is hardly there; the toy piano has the first two notes, and later the third"""
    r = rng('ward0'); o = np.zeros((L16, 2)); w = np.zeros((L16, 2)); [cadd(o, bowed(m, 5.2 * BAR, r, 4.2, 5., g), N(b * BAR)) for b, m, g in ((0, 48, .34), (0, 55, .26), (4, 44, .32), (4, 60, .18), (8, 41, .36), (8, 56, .20), (12, 43, .32), (12, 58, .20))]
    for b, m, v in ((1.5, 67, .5), (2.5, 75, .42), (6.5, 67, .42), (7.5, 75, .38), (8, 74, .42), (11.5, 67, .3), (14, 69, .36)): cadd(w, pan(toy(m, r, v), .3), N(b * BAR) + r.integers(0, 1500), .5)
    return m0(o * .7 + w * .5 + cconv(w, WARD) * .4, .34, .8)
def halls():
    """8 bars. The dark, with something polite in it. The low fifth is the porters' motors, C and G, bowed; one wooden tick each time a wheel meets a seam; high up, a note that has seen you first"""
    r = rng('halls'); o = np.zeros((L8, 2)); w = np.zeros((L8, 2)); [cadd(o, bowed(m, 4.6 * BAR, r, 3.2, 3.8, g), N(b * BAR)) for b, m, g in ((0, 36, .52), (0, 43, .36), (4, 36, .52), (4, 42, .34))]
    for b in range(8): [cadd(w, pan(body(N(.4), r, 128, .03) + clack(N(.4), 760, r, 0, .012, 7, .6) * .22, p), G4(b * 16 + s) + N(.018), g) for s, p, g in ((0, -.5, .5), (3, -.35, .32), *(((10, .5, .24),) if b % 2 else ()))]
    [cadd(o, bowed(m, 2.6 * BAR, r, 2.6, 2.6, .09), N(b * BAR)) for b, m in ((1, 79), (3.2, 78), (5.4, 79))]; cadd(w, pan(toy(67, r, .3), -.7), N(3.5 * BAR), .3); cadd(w, pan(toy(75, r, .26), -.6), N(7.5 * BAR), .3); return m0(o * .75 + w, .42, .84, LONG)
def seen():
    """8 bars, comes with a porter that is coming. Nothing in it is angry. The two notes it says to you, over and over, on plucked strings, in a hurry to help"""
    r = rng('seen'); o = np.zeros((L8, 2)); w = np.zeros((L8, 2)); R = (36, 36, 37, 37, 39, 39, 37, 37)
    for b in range(8):
        for s in range(16):
            m = (67, 75)[s % 2] - 12 + R[b] - 36; n = N(.4); a = (1, .5, .72, .55)[s % 4]; cadd(w, pan(lp(saw(HZ(m), n, r) + saw(HZ(m), n, r, .006), 900 + 1500 * a) * env(n, .002, .045), .35 * (-1) ** s), G4(b * 16 + s), .34 * a)
            if s in (0, 3, 6, 10, 12): cadd(o, beat2(r, 50, .14), G4(b * 16 + s), .8 if s == 0 else .5)
        n = N(BAR + .4); cadd(o, strings(R[b] + 12, BAR + .4, r, 1100, 5) * swell(n, .3, .5)[:, None], N(b * BAR), .5); cadd(o, strings(R[b] + 43, BAR + .4, r, 3400, 3) * (swell(n, .8, .5) * (.4 + .6 * np.abs(np.sin(np.pi * T(n) / (BEAT / 4))) ** 1.4))[:, None], N(b * BAR), .16)
    return m0(o + w, .24, .88, LONG, thr=-15, ratio=2.6)
def oven0():
    """8 bars. Heat has no edges. Two bowed notes a quarter-tone apart that beat slower and slower, and iron growing"""
    r = rng('oven0'); o = np.zeros((L8, 2)); w = np.zeros((L8, 2)); t = T(N(4.5 * BAR))
    for b, ms in ((0, (36, 48.0)), (4, (34, 46.0))):
        for m in ms: cadd(o, bowed(m, 4.5 * BAR, r, 2.8, 3.4, .42), N(b * BAR)); cadd(o, bowed(m + .35, 4.5 * BAR, r, 3.4, 3., .22), N(b * BAR))
        cadd(o, bowed(63 if b == 0 else 61, 3.6 * BAR, r, 3., 3., .12), N((b + .6) * BAR))
    for b, s, f, p in ((0, 6, 540, .6), (1, 11, 410, -.5), (2, 14, 620, .2), (3, 5, 470, -.7), (4, 9, 560, .5), (5, 12, 390, -.3), (6, 7, 640, .7), (7, 10, 450, -.6)): cadd(w, pan(modal(N(1.6), np.array([1, 2.3, 3.9]) * f, [.5, .3, .16], [1, .5, .3], r, 0, .002), p), G4(b * 16 + s), .13)
    for b in range(0, 8, 2): cadd(o, boom(r, 38, .5, .2), N(b * BAR), .40)
    return m0(o * .8 + w, .4, .84)
def crank0():
    """8 bars. He has only the handle and his own weight. The rhythm is an engine's, played by someone who has never heard one: three and a gap. It wants a fourth beat all the way through and does not get it"""
    r = rng('crank0'); o = np.zeros((L8, 2)); w = np.zeros((L8, 2)); R = (36, 36, 39, 39, 41, 41, 43, 43)
    for b in range(8):
        for h in (0, 8):
            for k, s in enumerate((0, 2, 4)): cadd(o, boom(r, 48 + 2 * (b // 2), .13, .7), G4(b * 16 + h + s), .7 + .1 * k); cadd(w, pan(iron(r, 260 + 20 * b, .10), .4 * (-1) ** k), G4(b * 16 + h + s), .16 + .02 * b)
        for s in range(16): n = N(.26); cadd(o, strings(R[b] + 12 + (0, 0, 7, 0)[s % 4], .26, r, 1500 + 240 * b, 4) * env(n, .005, .07)[:, None], G4(b * 16 + s), .62 if s % 4 == 0 else .36)
        cadd(o, strings(R[b] + 24, BAR + .4, r, 1800 + 260 * b, 5) * swell(N(BAR + .4), .5, .4)[:, None], N(b * BAR), .22)
    return m0(o + w, .2, .9, thr=-14, ratio=2.8)
def a1():
    """4 bars. The asking. A held octave on glass and the pump's three beats: everybody is breathing in"""
    n = L8 // 2; r = rng('a1'); o = np.zeros((n, 2)); [cadd(o, bowed(m, 2.6 * BAR, r, 2., 2.4, g), N(b * BAR)) for b in (0, 2) for m, g in ((48, .36), (60, .22), (67, .10))]; [cadd(o, beat2(r, 47, .2), N((b * 4 + q) * BEAT), g) for b in range(4) for q, g in ((0, .8), (.5, .45))]; return m0(o, .34, .82)
def a2():
    """4 bars on top. Low strings that lean on the semitone and are taken off it again"""
    n = L8 // 2; r = rng('a2'); o = np.zeros((n, 2))
    for b in range(4): [cadd(o, strings(m, BAR + .8, r, 1300, 6) * swell(N(BAR + .8), 1.2, .9)[:, None], N(b * BAR), g) for m, g in ((36, .5), (43, .34), ((44, 43, 42, 43)[b], .30))]; [cadd(o, pan(clack(N(.3), 1500, r, 0, .012, 7) * .5 + body(N(.3), r, 210, .016) * .6, .4 * (-1) ** q), N((b * 4 + q) * BEAT), .34) for q in range(4)]
    return m0(o, .3, .84)
def a3():
    """4 bars on top of both. The lullaby's first interval, high, in tremolo, never let down; a drum that has lost count"""
    n = L8 // 2; r = rng('a3'); o = np.zeros((n, 2)); tr = lambda k: (.35 + .65 * np.abs(np.sin(np.pi * T(k) / (BEAT / 4))) ** 1.3)
    for b in range(4): k = N(BAR + .4); [cadd(o, strings(m, BAR + .4, r, 4200, 4) * (swell(k, .7, .5) * tr(k))[:, None], N(b * BAR), g) for m, g in ((67, .34), (75, .30), (79 + b % 2, .16))]; [cadd(o, boom(r, 44, .2, .7), G4(b * 16 + s), g) for s, g in ((0, .7), (3, .4), (6, .55), (11, .45), (14, .5))]; cadd(o, brass(36, BAR, r, .5, .8, 700), N(b * BAR), .20)
    return m0(o, .26, .88, thr=-15, ratio=2.6)
# ---------------------------------------------------------------- one-shots
def play0(o, n, wet=.6, fade=2., ride=None): return play3(o, n, wet, fade, ride)
def open0(i=0):
    """People ask me when it started. 15.8 s: a fridge, humming, in the key of the whole game; it is the first instrument. Somebody hums over it, very near, four notes. The fridge stops"""
    r, n, o = new('open0', 15.8); t = T(n); f = 65.41; e = np.clip(t / 2.2, 0, 1) * np.clip((9.1 - t) / .05, 0, 1); fr = f * np.where(t < 9.05, 1, 1); h = lp(sat(sum(a * np.sin(2 * np.pi * np.cumsum(fr * k) / SR + k) for k, a in ((1, .5), (2, .7), (3, .3), (4, .24), (6, .14), (8, .06))), 1.5), 1300, 1) * (1 + .12 * np.sin(2 * np.pi * .8 * t)); cadd(o, pan(h * e, -.2), 0, .13)
    s = clack(N(1.6), 240, r, 0, .07, 13) + body(N(1.6), r, 70, .1) * 1.6; cadd(o, pan(s, -.2), N(9.05), .16); cadd(o, pan(sum(modal(N(1.4), [q], [.05], [1.], r, a, .0006) for q, a in ((1900, .1), (2300, .5), (1500, 1.))), -.2), N(9.3), .04)      # it shudders, it stops, it ticks
    for k, (at, m) in enumerate(((4.1, 67), (5.38, 75), (6.02, 74), (7.3, 69))): cadd(o, pan(hum(m - 12, (1.2, .62, 1.2, 1.7)[k], r), .12), N(at), .30)
    ch(o, (36, 43), 9.6, 7., r, .26, 2.2, 3.4); cadd(o, bowed(75, 5.5, r, 2.4, 2.6, .07), N(10.2)); [cadd(o, pan(toy(m, r, v), .25), N(a), .34) for a, m, v in ((10.6, 67, .5), (11.88, 75, .42))]; return play0(o, n, .5, 1.5, ((0, 0), (11.8, 0), (12.6, -4), (15.8, -4)))
def after0(i=0):
    """Eight minutes to seven. 43.5 s, on the times of dawn() in mission_cold.js. The lullaby, whole, for the only time: hummed, then on the ward's piano with the chords it always wanted, and it does come home. Then he says 'I helped', and the last chord turns out to have been somebody else's: the four notes again, on glass, exactly even, with no breath in them. That is Echo's voice, thirty-eight years early, and the title"""
    r, n, o = new('after0', 43.5); u = .64 * .94; a = .7
    for at, m, d in ((0, 67, 1.1), (2, 75, .55), (3, 74, 1.5), (6, 69, 1.7)): cadd(o, pan(hum(m - 12, d, r), .1), N(a + at * u), .22)
    a = 9.0; C = ((0, (39, 51, 58, 67)), (3, (34, 46, 58, 65)), (6, (29, 41, 57, 60)), (9, (36, 48, 57, 64)), (12, (34, 46, 53, 62)), (15, (39, 46, 55, 63)))
    for at, c in C: [cadd(o, bowed(m, 3 * u + (3.8 if at == 15 else 1.4), r, .8, 1.6, (.30, .24, .20, .16)[k]), N(a + at * u - .25)) for k, m in enumerate(c)]
    for at, m in SEED + REST: cadd(o, pan(felt(m, r, .62), -.12), N(a + at * u), .40); cadd(o, pan(toy(m, r, .4), .25), N(a + at * u) + r.integers(0, 700), .16)
    ch(o, (32, 44), 21.2, 7.8, r, .28, 2., 3.2); ch(o, (60, 63), 21.8, 6.6, r, .12, 2.2, 2.8); cadd(o, damp(63, r, .4), N(23.8), .34); ch(o, (36, 43), 28.4, 6.4, r, .26, 1.8, 2.6); cadd(o, damp(62, r, .36), N(31.6), .32)      # 'they told me to take it out'
    b = 37.; cadd(o, boom(r, 34, 1., .8), N(b), .7); [cadd(o, strings(m, 5.6, r, 1500, 6) * swell(N(5.6), .06, 4.)[:, None], N(b), .22) for m in (36, 43, 48, 55)]; [(cadd(o, pan(glassy(m, 3.6, r, 1.5), (-.2, .2)[k % 2]), N(b + .02 + k * 1.0), .42), cadd(o, glassy(m - 12, 3.4, r, 1.2), N(b + .02 + k * 1.0), .10)) for k, m in enumerate(ECHO)]
    return play0(o, n, .65, 1.6, ((0, 1), (6, 0), (9.2, -2), (18, -2), (36.4, -4), (37, 4), (43.5, 4)))
def stage0(i=0): r, n, o = new('stage0', 4.4); cadd(o, pan(toy(67, r, .6), .2), 0, .4); cadd(o, pan(toy(75, r, .5), .2), N(2 * BEAT), .36); ch(o, (36, 55), 0, 4.2, r, .24, .8, 2.6); return play0(o, n, .8, 1.4)
def dark_st(i=0): r, n, o = new('dark st', 7.2); ch(o, (36, 37), 1.2, 6., r, .22, 2.4, 2.8); ch(o, (79,), 2.2, 4.6, r, .06, 2., 2.2); cadd(o, pan(toy(67, r, .4), -.4), N(3.4), .3); return play0(o, n, .9, 2.2)
def ask0(i):
    """it asks. A page turned, a fifth in the lowest strings one semitone higher each time, and a small bright bell with the question mark in it"""
    r, n, o = new(('ask0', i), 3.4); m = 36 + i; cadd(o, boom(r, 40 + i, .4, .4), 0, .55 + .06 * i); [cadd(o, strings(z, 3.2, r, 900 + 260 * i, 6) * swell(N(3.2), .25, 2.2)[:, None], 0, g) for z, g in ((m, .34), (m + 7, .24), (m + 13, .05 + .035 * i))]; [cadd(o, st(chime(N(1.6), q, 0, d)), N(a), .10) for q, a, d in ((79 + i, .02, .2), (86 + i, .16, .5))]; return play0(o, n, .6, 1.2)
def window0(i=0):
    """1.6 s, and the game plays it faster as the time gets shorter: a glass filling. When it is full it is too late"""
    r = rng('window0'); n = N(1.6); t = T(n); u = t / 1.6; f = 392 * 2 ** (u * 7 / 12); p = 2 * np.pi * np.cumsum(f) / SR; y = (np.sin(p) + .4 * np.sin(2 * p) + .2 * np.sin(3 * p)) * (.25 + .75 * u) * np.clip(t / .02, 0, 1) * np.clip((1.6 - t) / .02, 0, 1) * (.7 + .3 * np.sin(2 * np.pi * np.cumsum(5 + 11 * u) / SR)); return finish(norm(st(y) + bp(noise(n, r), 1800, 6000)[:, None] * u[:, None] ** 2 * .10), .015) * .9
def held0(i):
    """it was told to wait, and it waits. The rising thing stops; a fifth opens under it, and each time it is one note nearer to the tune"""
    r, n, o = new(('held0', i), 3.0 if i < 4 else 8.4); m = (67, 75, 74, 69, 67)[i]; cadd(o, body(N(.4), r, 88, .06), 0, .5); cadd(o, pan(felt(m, r, .9), 0), 0, .5); cadd(o, pan(toy(m + 12, r, .5), .2), 0, .22); [cadd(o, bowed(q, 2.8 if i < 4 else 7.8, r, .3, 1.8 if i < 4 else 5., .20), 0) for q in ((36, 48, 55), (32, 44, 60), (34, 46, 62), (29, 45, 60), (36, 43, 48, 52, 60, 67))[i]]
    if i == 4: [cadd(o, pan(damp(q, r, .5), -.1), N(1.28 + .96 * k), .40) for k, q in enumerate((75, 74, 69))]
    return play0(o, n, .7, 1.2 if i < 4 else 2.8)
def miss0(i=0): r, n, o = new('miss0', 3.6); cadd(o, boom(r, 33, .8, 1.3), 0, 1.); [cadd(o, brass(m, 2.6, r, .02, 2.2, 1200), 0, .30) for m in (36, 37, 43)]; [cadd(o, strings(m, 1.8, r, 5200, 5) * swell(N(1.8), .01, 1.5)[:, None], 0, .22) for m in (79, 80)]; return play0(o, n, .5, 1.4)
def taken0(i=0):
    """a music box that thinks this is going well"""
    r, n, o = new('taken0', 3.6); ch(o, (36, 42), 0, 3.2, r, .34, .05, 2.4); [cadd(o, pan(toy(m, r, .6), .1 * (-1) ** k), N(.1 + k * .2), .36) for k, m in enumerate((60, 64, 67, 72, 71))]; cadd(o, boom(r, 38, .5, .8), 0, .6); return play0(o, n, .7, 1.5)
def alive0(i=0):
    """it is going. For four seconds the crank tune has its fourth beat, and all the strings there are"""
    r, n, o = new('alive0', 6.2)
    for k in range(8): cadd(o, boom(r, 50, .16, 1.), N(.16 * 2 * k), .7 - .05 * k); cadd(o, pan(iron(r, 330, .14), .4 * (-1) ** k), N(.32 * k), .20 - .016 * k)
    [cadd(o, strings(m, 5.6, r, 2600, 6) * swell(N(5.6), .3, 3.6)[:, None], 0, g) for m, g in ((36, .34), (43, .26), (52, .26), (60, .24), (67, .22), (76, .12))]; [cadd(o, strings(m + 12, 1.4, r, 3800, 6) * swell(N(1.4), .05, .8)[:, None], N(.64 * k), .20) for k, m in enumerate((67, 72, 74, 79))]; return play0(o, n, .6, 2.4)
def death0(i=0): return taken0()
