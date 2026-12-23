"""Speaks every line of chapter 2 (src/core/lines_fallen.js) and keeps the best take, dry, in tools/audio/voices/c2/*.flac. Same tools and same voice model as speech.py; only needed when a line changes.
usage: python speech2.py DIR_WITH_BOTH_UNPACKED [line ...]
Cast and directions: speech2_cast.py"""
import sys, os, re, json, difflib, warnings, numpy as np
warnings.filterwarnings('ignore'); import speech as S0; from speech import trim, SR, HERE
OUT = HERE + '/voices/c2'; from speech2_cast import CAST, SHAPE, L
SEC = {k: float(s) for k, s in re.findall(r"(\w+): \['[^']*', '(?:[^'\\]|\\.)*', ([\d.]+)\]", open(HERE + '/../../src/core/lines_fallen.js').read())}
TAIL = dict(axiom=.45, house=.2, kade=.05)      # how much of the seconds on screen the room round a voice needs
LEVEL = S0.LEVEL
def shape(x, who, marks):
    """marks: [(from sample, to sample, semitones)] of the phrases"""
    k, keep, warp, br, trem = SHAPE.get(who, (1, 1, 1, 0, 0))
    if who not in SHAPE and all(abs(m[2]) < .1 for m in marks): return x
    import pyworld as pw; x = np.ascontiguousarray(x, float); f, t = pw.harvest(x, SR, f0_floor=65, f0_ceil=500); f = pw.stonemask(x, f, t, SR); sp = pw.cheaptrick(x, f, t, SR); ap = pw.d4c(x, f, t, SR); v = f > 0
    if not v.any(): return x
    m = np.median(np.log(f[v])); g = np.zeros_like(f); s = np.zeros_like(f)
    for a, b, q in marks: s[(t * SR >= a) & (t * SR < b)] = q
    w = np.hanning(9); w /= w.sum(); s = np.convolve(np.pad(s, 4, 'edge'), w, 'valid'); r = np.random.default_rng(len(x)); wob = np.sin(2 * np.pi * 5.2 * t + 1.3 * np.sin(2 * np.pi * .7 * t)) * trem + np.convolve(r.standard_normal(len(t)), np.ones(5) / 5, 'same') * trem * .6
    g[v] = np.exp(m + (np.log(f[v]) - m) * keep) * k * 2 ** ((s[v] + wob[v]) / 12); b = np.minimum(np.arange(sp.shape[1]) / warp, sp.shape[1] - 1); q = np.arange(sp.shape[1]); sp = np.exp(np.stack([np.interp(b, q, z) for z in np.log(sp)])).copy(order='C'); ap = np.stack([np.interp(b, q, z) for z in ap]); hz = q / (sp.shape[1] - 1) * SR / 2; ap = np.clip(ap + br * np.clip((hz - 900) / 3000, 0, 1), 1e-3, 1 - 1e-6).copy(order='C'); y = pw.synthesize(g, sp, ap, SR); return y / np.abs(y).max() * .9
class Mouth:
    def __init__(self, root, th=2):
        import onnxruntime as ort, sherpa_onnx as so; from piper_tts import PiperVoice, SynthesisConfig; self.C = SynthesisConfig
        v = f'{root}/vits-piper-en_US-libritts-high/en_US-libritts-high.onnx'; self.V = PiperVoice.load(v); o = ort.SessionOptions(); o.intra_op_num_threads = th; self.V.session = ort.InferenceSession(v, o, providers=['CPUExecutionProvider']); d = f'{root}/sherpa-onnx-whisper-base.en/base.en-'; self.R = so.OfflineRecognizer.from_whisper(encoder=d + 'encoder.int8.onnx', decoder=d + 'decoder.int8.onnx', tokens=d + 'tokens.txt', num_threads=th, language='en', task='transcribe')
    def say(self, t, s, ls, ns, nw): return np.concatenate([c.audio_float_array for c in self.V.synthesize(t, self.C(speaker_id=s, length_scale=ls, noise_scale=ns, noise_w_scale=nw))]).astype(float)
    def hear(self, x, sr=SR): s = self.R.create_stream(); s.accept_waveform(sr, np.concatenate([np.zeros(sr // 5), x, np.zeros(sr // 3)]).astype(np.float32)); self.R.decode_stream(s); return s.result.text.strip()
    def line(self, who, parts, sec=None, takes=int(os.environ.get('TAKES', 5))):
        sid, pace, ns, nw = CAST[who]; P = [p if not isinstance(p, str) else (p,) for p in parts]; text = ' '.join(p[0] for p in P if isinstance(p, tuple)); best = None; k = 1.
        for take in range(takes):
            y = []; marks = []; at = 0
            for p in P:
                if not isinstance(p, tuple): z = np.zeros(int(p * k * SR))
                else:
                    t, m, g, st = (p + (1., 0., 0.)[len(p) - 1:])[:4]; z = trim(self.say(t, sid, pace * m * k, ns, nw)); n = min(110, len(z) // 4); z[:n] *= np.linspace(0, 1, n); z[-n * 4:] *= np.linspace(1, 0, n * 4); z = z / (np.sqrt(np.sort(z ** 2)[-len(z) // 4:].mean()) + 1e-9) * .16 * 10 ** (g / 20); marks.append((at, at + len(z), st))
                y.append(z); at += len(z)
            x = np.concatenate(y); room = (sec - TAIL.get(who, .08)) * SR if sec else 1e9; over = len(x) / room; h = self.hear(x); miss = lambda h: 1 - difflib.SequenceMatcher(None, LEVEL(text), LEVEL(h), autojunk=False).ratio(); e = miss(h); e = (e + miss(self.hear(np.tanh(x / np.abs(x).max() * 2.5) * .5 + np.random.default_rng(take).standard_normal(len(x)) * .006))) / 2      # once clean, once squeezed and with hiss: a take has to survive the fog
            q = round(e, 3) + max(0, over - 1) * 1.5
            if best is None or q < best[0]: best = (q, x, h, marks, e)
            if q < .012: break
            if over > 1.: k = max(.82, k / over * .985)      # talk a little faster next time
        x = shape(best[1], who, best[3]); return x / np.abs(x).max() * .9, best[2], best[4]
def main(root, only):
    import soundfile as sf; M = Mouth(root); os.makedirs(OUT, exist_ok=True)
    for k, (who, parts) in L.items():
        if only and k not in only and who not in only: continue
        x, h, e = M.line(who, parts, SEC.get(k)); sf.write(f'{OUT}/{k}.flac', x, SR, subtype='PCM_16'); s = SEC.get(k, 0); print(f'{k:12s} {who:9s} {len(x) / SR:.2f}s of {s:.1f} {"OVER" if s and len(x) / SR > s - TAIL.get(who, .08) + .05 else ""} err {e:.3f} {h if e > .01 else ""}', flush=True)
if __name__ == '__main__': main(sys.argv[1], sys.argv[2:])
