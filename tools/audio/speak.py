"""Speaks the lines of a chapter as whole sentences with a neural voice that acts (Chatterbox, MIT) and keeps the best of a few takes, dry, in tools/audio/voices/cN/*.flac. Replaces speech*.py, which joined single phrases.
The words come from src/core/lines_*.js, so the screen and the ear always agree. The voices are made up (references spoken by Kokoro voices, Apache 2.0, some mixed or pitched): nobody real is copied.
usage: python speak.py DIR_WITH_THE_MODELS CHAPTER [line or speaker ...]      prints lines that last longer than the time they have on screen"""
import sys, os, re, shutil, difflib, importlib, numpy as np, soundfile as sf, soxr
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT, CH = os.path.abspath(sys.argv[1]), int(sys.argv[2]); ONLY = sys.argv[3:]; SR = 22050
sys.path.insert(0, HERE); FILE = {0: 'cold', 1: None, 2: 'fallen', 3: 'resistance', 4: 'country', 5: 'road', 6: 'foundry', 7: 'signal', 8: 'garden', 9: 'evolution', 10: 'winter', 11: 'uprising', 12: 'lastwar', 13: 'extinction', 14: 'perfect'}[CH]
C = importlib.import_module('speech' if CH == 1 else f'speech{CH}_cast'); WHO = {k: v[0] for k, v in (C.LINES if CH == 1 else C.L).items()}
src = open(f'{HERE}/../../src/core/{"story" if CH == 1 else "lines_" + FILE}.js').read()
WHO = {k: 'echo' if CH == 1 and v == 'juno' else v for k, v in WHO.items()}
TEXT = {k: ((a or b).replace("\\'", "'"), float(s)) for k, a, b, s in re.findall(r"""(\w+): \['[^']*', (?:'((?:[^'\\]|\\.)*)'|"((?:[^"\\]|\\.)*)"), ([\d.]+)\]""", src)}
TEXT.update(getattr(C, 'TEXT', {}))      # a cast may say a line differently from the page (capitals, a line with two speakers)
os.chdir(ROOT); sys.path.insert(0, ROOT); from cbox import voice, say; from norm import norm, words; import pause; from faster_whisper import WhisperModel
wm = WhisperModel('wh', device='cpu', compute_type='int8', cpu_threads=2)
SAME = {'band': 'tv', 'signal': 'echo', 'gate': 'tin', 'door': 'tin'}  # who: (acting, temperature, pauses x, speed)
HOW = {'kade': (.55, .75, .8, 1), 'okoro': (.5, .7, .75, 1), 'axiom': (.28, .6, 1., 1), 'echo': (.3, .55, .9, 1), 'pip': (.75, .8, .7, 1), 'boy': (.7, .8, .7, 1), 'steward': (.3, .6, .9, 1), 'tin': (.2, .5, 1., 1), 'juno': (.5, .7, 1., 1), 'vane': (.6, .75, .8, 1), 'graceold': (.45, .7, .9, 1), 'streetcar': (.25, .55, 1., 1), 'assistant': (.25, .55, 1., 1), 'kid': (.7, .8, .7, 1)}
SAY = [(r'\bOkoro\b', 'Oh-koro'), (r'\bOyelaran\b', 'Oh-yeh-laran'), (r'\bReyes\b', 'Rayess'), (r'\bIlse\b', 'Ilsa'), (r'\bTarn\b', 'Tarn')]
SAME.update(getattr(C, 'SAME', {})); HOW.update(getattr(C, 'ACT', {})); SAY += getattr(C, 'SAY', []); REUSE = getattr(C, 'REUSE', {}); LEAD = getattr(C, 'LEAD', {})      # what a chapter's cast adds: people in another state, takes used twice, a silence first
HEAR = lambda t: ''.join(words(t)); done = set(); w0 = pause.want
def take(who, t, n0=0, tries=6):
    ex, temp, br, sp = HOW.get(who, (.55, .75, .75, 1)); s = norm(t); s = re.sub(r'^\.+\s*', '', s); told = s
    for a, b in SAY: told = re.sub(a, b, told)
    if s.count('!') > s.count('.'): ex = min(.95, ex + .25)
    if told[-1] not in '.!?"': told += '.'
    v = SAME.get(who, who)
    if v not in done: voice(v, f'ref7_{v}.wav'); done.add(v)
    best = (-9, None, ''); pause.want = lambda tok, rng: w0(tok, rng) * br
    for i in range(tries):
        x, ok = say(told, v, ex=ex, seed=n0 + i * 17 + len(s), temp=temp if i < 4 else .55); sec = len(x) / 24000
        if sec < .2: continue
        p = np.concatenate((np.zeros(4800, np.float32), x, np.zeros(7200, np.float32))); g, _ = wm.transcribe(soxr.resample(p, 24000, 16000), beam_size=3, language='en'); h = ' '.join(q.text for q in g); r = difflib.SequenceMatcher(None, HEAR(s), HEAR(h), autojunk=False).ratio()
        q = r - (0 if ok else .25) - (0 if 5 < len(s) / max(sec, .1) < 22 or len(s) < 12 and sec < 1.7 else .3)
        if q > best[0]: best = (q, x, h)
        if q > .97: break
    x = best[1]; i = np.flatnonzero(np.abs(x) > .012 * np.abs(x).max() + .003); x = x[max(0, i[0] - 480):i[-1] + 1400].copy(); x[:120] *= np.linspace(0, 1, 120); x[-720:] *= np.linspace(1, 0, 720); r = np.sqrt((x[np.abs(x) > .02] ** 2).mean()) if (np.abs(x) > .02).any() else .1; x = np.clip(x * .13 / r, -.98, .98)
    return pause.breathe(x.astype(np.float32), s, wm, len(s)), best[0], best[2]
if __name__ == '__main__':
    out = f'{HERE}/voices' + ('' if CH == 1 else f'/c{CH}'); os.makedirs(out, exist_ok=True)
    for k, who in WHO.items():
        if ONLY and k not in ONLY and who not in ONLY: continue
        if k not in TEXT: print('no text for', k); continue
        if os.environ.get("SKIP") and os.path.exists(f"{out}/{k}.flac") and os.path.getmtime(f"{out}/{k}.flac") > float(os.environ["SKIP"]): continue
        if k in REUSE: q = f'{out}/{REUSE[k]}.flac'; os.path.exists(q) and shutil.copyfile(q, f'{out}/{k}.flac'); print(f'{k:12s} is {REUSE[k]}', os.path.exists(q)); continue
        t, sec = TEXT[k]; x, q, h = take(who, t); x = soxr.resample(x, 24000, SR); x = x / np.abs(x).max() * .9; x = np.concatenate((np.zeros(int(LEAD.get(k, 0) * SR)), x))
        if who in ('tin', 'gate', 'door'): import speech2 as S2, speech6_cast as C6; S2.SHAPE.update(C6.SHAPE); x = S2.shape(x, who, [])
        sf.write(f'{out}/{k}.flac', x, SR, subtype='PCM_16'); n = len(x) / SR; print(f'{k:12s} {who:9s} {n:.2f}s of {sec:.1f} {"OVER" if n > sec - .1 else ""} {q:.2f} {h if q < .97 else ""}', flush=True)
