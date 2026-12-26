"""The Japanese lines of chapter 11 (SPOKEN in lines_uprising.js) and the many small answers, spoken by Kokoro's Japanese voices (Apache 2.0), some mixed or pitched. Writes tools/audio/voices/c11/*.flac, dry.
usage: python speak_ja.py DIR_WITH_KOKORO [line ...]      needs kokoro-onnx, misaki[ja], soundfile, soxr"""
import sys, os, re, numpy as np, soundfile as sf, soxr
from kokoro_onnx import Kokoro; from misaki import ja
HERE = os.path.dirname(os.path.abspath(__file__)); D = sys.argv[1]; ONLY = sys.argv[2:]; SR = 22050; OUT = f'{HERE}/voices/c11'; os.makedirs(OUT, exist_ok=True)
K = Kokoro(f'{D}/kokoro-v1.0.onnx', f'{D}/voices-v1.0.bin'); G = ja.JAG2P(); s = open(f'{HERE}/../../src/core/lines_uprising.js').read(); s = s[s.index('export const SPOKEN'):s.index('export const SIGNS')]; SPOKEN = dict(re.findall(r"(\w+): '([^']*)'", s))
SPOKEN.update(n_last='まもなく、二番線に、やまのて線の最終電車がまいります。', t_moii='もういいかーい？')      # as it is said
# who: (mix, speed, pitch)
V = {'moii': ({'af_heart': .3, 'af_sky': .3, 'jf_nezumi': .4}, .72, 1.13), 'station': ({'jm_kumo': .75, 'am_puck': .25}, .92, 1.05), 'assistant': ({'jf_alpha': .6, 'jm_kumo': .4}, .92, 1.0), 'overlord': ({'jm_kumo': .5, 'jf_tebukuro': .5}, .74, .72), 'echo': ({'af_heart': .3, 'af_sky': .3, 'jf_nezumi': .4}, .84, 1.13), 'haruka': ({'jf_tebukuro': .6, 'jf_nezumi': .4}, .84, 1.03)}
WHO = {'s_train': 'station', 'n_last': 'station', 'n_dinner': 'station', 'n_oyasumi': 'haruka', 't_moii': 'moii', 't_doko': 'overlord', 't_when': 'overlord', 't_mada2': 'overlord'}
def speak(text, mix, speed, pitch):
    ph = G(text); ph = ph[0] if isinstance(ph, tuple) else ph; ph = ''.join(c for c in ph if c in K.tokenizer.vocab); v = sum(np.asarray(K.voices[a]) * w for a, w in mix.items()).astype(np.float32); a, _ = K.create(ph, voice=v, speed=speed / pitch, lang='ja', is_phonemes=True)
    a = soxr.resample(a, 24000 * pitch, SR) if pitch != 1 else soxr.resample(a, 24000, SR); i = np.flatnonzero(np.abs(a) > .012 * np.abs(a).max() + .002); a = a[max(0, i[0] - 440):i[-1] + 1800].copy(); a[:110] *= np.linspace(0, 1, 110); a[-900:] *= np.linspace(1, 0, 900); return a / np.abs(a).max() * .9, ph
# the answers: sixty-four small ones, no two alike. Near ones say all of it; a few only the first word, some draw it out as children do
B = ['jf_alpha', 'jf_gongitsune', 'jf_nezumi', 'jf_tebukuro', 'jm_kumo', 'zf_xiaobei', 'zf_xiaoni', 'zf_xiaoxiao', 'zf_xiaoyi', 'zm_yunxi', 'zm_yunxia', 'zm_yunyang', 'af_alloy', 'am_puck']; SAYS = ['まだだよ。', 'まーだだよ。', 'まだだよー。', 'まだだよ。', 'まだです。', 'まーだだよ！', 'まだだよ。', 'まだ。']
def small(i): r = np.random.default_rng(1100 + i); a, b = B[i % 5], B[(i * 5 + 3) % len(B)]; w = r.uniform(.55, .85); return SAYS[i % 8], ({a: w, b: 1 - w} if a != b else {a: 1.}), r.uniform(.78, 1.), float(np.round([1.0, 1.22, 1.1, .93, 1.3, 1.16, 1.05, .88][(i * 3 + i // 8) % 8] * r.uniform(.98, 1.02), 3))
JOB = {**{k: (t, *V[WHO.get(k, 'assistant')]) for k, t in SPOKEN.items()}, **{f'mada{i:02d}': small(i) for i in range(64)}}
if __name__ == '__main__':
    for k, j in JOB.items():
        if ONLY and k not in ONLY: continue
        x, ph = speak(*j); sf.write(f'{OUT}/{k}.flac', x, SR, subtype='PCM_16'); print(k, f'{len(x) / SR:.2f}s', ph, flush=True)
