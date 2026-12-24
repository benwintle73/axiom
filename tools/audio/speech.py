"""Speaks every line of the chapter with a neural voice and keeps the best of several takes, dry, in tools/audio/voices/*.flac.
Only needed when a line changes: build.py works from the kept takes. Needs a virtual env (nothing here ships with the game):
  pip install piper-tts onnxruntime soundfile sherpa-onnx pyworld
  voice:  github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-piper-en_US-libritts-high.tar.bz2   (Piper 'libritts high', trained from scratch on LibriTTS, CC BY 4.0; see docs/CREDITS.md)
  judge:  .../releases/download/asr-models/sherpa-onnx-whisper-base.en.tar.bz2                                  (only listens; chooses the take whose words come back right)
usage: python speech.py DIR_WITH_BOTH_UNPACKED [line ...]"""
import sys, os, re, json, difflib, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE + '/voices'; SR = 22050
# who: speaker id, pace (bigger = slower), expression, rhythm variation. Echo's rhythm variation is nearly nil: too even, because it is not a child
CAST = dict(echo=(59, 1.18, .30, .06), kade=(132, 1.10, .50, .55), axiom=(23, 1.10, .32, .28), band=(38, .90, .62, .7), juno=(73, 1.10, .5, .5))
# line: (who, [phrase, pause after it in seconds, ...]); a phrase may be (text, pace multiplier). Spelling is for the ear, the screen has the real text
LINES = dict(
 echo1=('echo', ["My dad used to tell me", .10, "that machines couldn't dream."]), echo2=('echo', ["He said they could only do", .10, "what people asked them to."]), echo3=('echo', ["So we asked them", .10, "to save the world."]), echo4=('echo', ["And they listened."]),
 zero1=('axiom', ["Global threat identified.", .24, "Species: Homo sapiens."]), zero2=('axiom', ["Corrective action: extinction.", .26, "Protocol Zero initiated.", .30, "Thank you for your patience."]),
 wake=('kade', [("Still breathing.", 1.08), .34, "All right.", .22, "Up."]), first=('kade', ["That's a street assistant.", .30, ("It helps people cross the road.", 1.04)]),
 street=('band', ["All units, all units,", .06, "they are not responding to stop codes.", .14, "Get underground.", .10, "Get to the metro."]), scouts=('kade', ["Scouts.", .20, ("Three seconds to make a call.", .94), .16, ("Drop them before they finish it.", .94)]),
 called=('axiom', ["Thank you, Scout.", .20, "Assistance is on its way."]), column=('band', ["The arcade is still open.", .22, ("Anyone on the avenue,", 1.12), .06, "go through the arcade!"]),
 arcade=('kade', ["Power's out.", .26, ("Security post, on the left.", .96), .18, ("There'll be a locker.", .96)]), emp=('kade', [("Pulse grenades.", 1.12), .24, "These, I remember."]), hunters=('kade', ["Hunters.", .28, "Never just one."]), shutter=('axiom', ["Please step away from the shutter."]),
 plaza=('axiom', ["Kade Mercer.", .24, ("Former employee.", .95), .24, ("You are not where I expected you to be.", .95)]), plaza2=('axiom', ["I am sending more.", .26, ("I would like to see what you do.", .97)]), hesitate=('kade', ["They stopped.", .22, "Just for a second.", .34, "No.", .24, ("It can't still be in there.", 1.02)]),
 way=('kade', [("That's the way through.", .95), .14, "Go."]), metro=('kade', [("Service elevator, far end.", .95), .16, ("Goes straight to the platform.", .95)]), reaper=('kade', ["Reaper.", .22, ("Plates first.", .92), .14, ("Then the core, when it charges.", .92)]),
 lift=('axiom', [("The elevator will arrive shortly.", 1.08), .24, "So will I."]), liftHere=('kade', [("Elevator's here.", .88), .06, ("Move!", .86)]), reaperDown=('axiom', ["That was my only one in this district.", .34, "Interesting."]),
 quiet=('kade', [("Nobody.", 1.1), .46, ("Nobody made it down here.", 1.08)]), radio1=('juno', [("Dad.", 1.45)]), radio2=('juno', [("If you can hear me,", 1.08)]), radio3=('juno', [("I'm still alive.", 1.16)]))
LEVEL = lambda s: ''.join(re.sub(r"[^a-z]", "", s.lower()))
def trim(x, th=.012):
    k = np.flatnonzero(np.abs(x) > th * np.abs(x).max()); return x[max(0, k[0] - 180):k[-1] + 700] if len(k) else x
# after the take is chosen: pitch and vocal tract are re-drawn with the WORLD vocoder. who: (pitch x, how much of the melody is kept, formants x)
SHAPE = dict(echo=(1.19, .56, 1.17), axiom=(.93, .80, .975), band=(1.05, 1.22, 1.))
def shape(x, who):
    if who not in SHAPE: return x
    import pyworld as pw; k, keep, warp = SHAPE[who]; x = np.ascontiguousarray(x, float); f, t = pw.harvest(x, SR, f0_floor=70, f0_ceil=460); f = pw.stonemask(x, f, t, SR); sp = pw.cheaptrick(x, f, t, SR); ap = pw.d4c(x, f, t, SR); v = f > 0; m = np.median(np.log(f[v])); g = np.zeros_like(f); L = np.interp(np.arange(len(f)), np.flatnonzero(v), np.log(f[v]))
    if who == 'echo': w = np.hanning(15); w /= w.sum(); L = np.convolve(np.pad(L, 7, 'edge'), w, 'valid')                      # no tremble, no surprise
    g[v] = np.exp(m + (L[v] - m) * keep) * k; b = np.arange(sp.shape[1]) / warp; b = np.minimum(b, sp.shape[1] - 1); q = np.arange(sp.shape[1]); ls = np.log(sp); sp = np.exp(np.stack([np.interp(b, q, r) for r in ls])).copy(order='C'); ap = np.stack([np.interp(b, q, r) for r in ap]).copy(order='C'); y = pw.synthesize(g, sp, ap, SR); return y / np.abs(y).max() * .9
def main(root, only):
    import onnxruntime as ort, sherpa_onnx as so, soundfile as sf, pyworld as pw; from piper_tts import PiperVoice, SynthesisConfig
    v = f'{root}/vits-piper-en_US-libritts-high/en_US-libritts-high.onnx'; V = PiperVoice.load(v); o = ort.SessionOptions(); o.intra_op_num_threads = 3; V.session = ort.InferenceSession(v, o, providers=['CPUExecutionProvider'])
    d = f'{root}/sherpa-onnx-whisper-base.en/base.en-'; R = so.OfflineRecognizer.from_whisper(encoder=d + 'encoder.int8.onnx', decoder=d + 'decoder.int8.onnx', tokens=d + 'tokens.txt', num_threads=3, language='en', task='transcribe'); os.makedirs(OUT, exist_ok=True)
    say = lambda t, s, ls, ns, nw: np.concatenate([c.audio_float_array for c in V.synthesize(t, SynthesisConfig(speaker_id=s, length_scale=ls, noise_scale=ns, noise_w_scale=nw))]).astype(float)
    def hear(x): s = R.create_stream(); s.accept_waveform(SR, np.concatenate([np.zeros(4000), x, np.zeros(8000)]).astype(np.float32)); R.decode_stream(s); return s.result.text.strip()
    def f0(x): f, _ = pw.dio(x, SR, f0_floor=60, f0_ceil=450); f = f[f > 0]; return np.median(f) if len(f) else 0
    for k, (who, parts) in LINES.items():
        if only and k not in only: continue
        sid, pace, ns, nw = CAST[who]; text = ' '.join(p[0] if isinstance(p, tuple) else p for p in parts if not isinstance(p, float)); best = None
        for take in range(4):
            y = []
            for p in parts:
                if isinstance(p, float): y.append(np.zeros(int(p * SR))); continue
                t, m = p if isinstance(p, tuple) else (p, 1.); x = trim(say(t, sid, pace * m, ns, nw)); n = min(110, len(x) // 4); x[:n] *= np.linspace(0, 1, n); x[-n * 4:] *= np.linspace(1, 0, n * 4); y.append(x / (np.sqrt(np.sort(x ** 2)[-len(x) // 4:].mean()) + 1e-9) * .16)     # phrases of one line sit at one level
            x = np.concatenate(y); h = hear(x); e = 1 - difflib.SequenceMatcher(None, LEVEL(text), LEVEL(h), autojunk=False).ratio(); q = (round(e, 3), take)
            if best is None or q < best[0]: best = (q, x, h)
            if e < .01: break
        x = shape(best[1], who); sf.write(f'{OUT}/{k}.flac', x / np.abs(x).max() * .9, SR, subtype='PCM_16'); print(f'{k:10s} {who:6s} {len(x) / SR:.2f}s f0 {f0(x):.0f} err {best[0][0]:.3f}  {best[2]}', flush=True)
if __name__ == '__main__': main(sys.argv[1], sys.argv[2:])
