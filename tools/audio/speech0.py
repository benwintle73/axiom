"""Speaks every line of the prologue (src/core/lines_cold.js) and keeps the best take, dry, in tools/audio/voices/c0/*.flac. The work is speech2.py's; the cast and directions are speech0_cast.py's. Only needed when a line changes.
The voice model speaks American. Where somebody is British the phonemes are changed before it says them (accent below); the family from chapter 1 keeps its own.
usage: python speech0.py DIR_WITH_BOTH_UNPACKED [line or speaker ...]"""
import sys, re, os, numpy as np; import speech2 as S2, speech0_cast as C0; from speech import HERE, SR, trim
S2.CAST.update(C0.CAST); S2.SHAPE.update(C0.SHAPE); S2.L = C0.L; S2.OUT = HERE + '/voices/c0'; S2.TAIL.update(steward=.42, tv=.1, man=.3, boy=.1, mum=.1, grace=.1)
S2.SEC = {k: float(s) for k, s in re.findall(r"(\w+): \['[^']*', '(?:[^'\\]|\\.)*', ([\d.]+)\]", open(HERE + '/../../src/core/lines_cold.js').read())}
NUM = {'204': 'two hundred and four', '40': 'forty', '41': 'forty one', '42': 'forty two', '11': 'eleven', '6': 'six', '8': 'eight'}; S2.LEVEL = lambda s, f=S2.LEVEL: f(re.sub(r'\d+', lambda m: NUM.get(m[0], m[0]), s).lower().replace('alright', 'all right').replace('okay', '').replace('mr', 'mister'))      # the listener writes numbers down as numbers
V = 'aeiouæɑɐəɚɛɜɪɔʊʌ'
def accent(p, how):
    """p: one string of phonemes. gb: no r unless a vowel follows, a real t, o that starts in the middle. wa: long vowels that do not glide, full vowels where English swallows them"""
    p = p.replace('ɾ', 't').replace('ᵻ', 'ɪ').replace('jʊɹ', 'jɔːɹ'); p = re.sub(r'([ɪɛ])ɹ(?!\s*[ˈˌ]?[%s])' % V, r'\1ə', p); p = re.sub(r'ɚ(?=\s*[ˈˌ]?[%s])' % V, 'əɹ', p).replace('ɚ', 'ə'); p = re.sub(r'(?<=[%sː])ɹ(?!\s*[ˈˌ]?[%s])' % (V, V), '', p)
    p = re.sub(r'(?<=[ˈˌ])æ(?=sk|ft|st|f\b|nsə)', 'ɑː', p); p = re.sub(r'ɑː(?=[tpkdbgsʃnl](?!ː))(?!nt|sk|st|ft)', 'ɔ', p)
    p = p.replace('oʊ', 'əʊ' if how == 'gb' else 'o~').replace('ɔː', 'oː'); p = re.sub(r'w([ˈˌ]?)oːd', r'w\1ɔːɹd', p).replace('o~', 'oː')      # today's long o; but 'ward' keeps its r, or the listener hears 'wad', and it is the word the whole last scene is about
    if how == 'gb': return p
    return p.replace('eɪ', 'eː').replace('ʌ', 'ɔ').replace('æ', 'a')
class Mouth(S2.Mouth):
    how = None
    def say(self, t, s, ls, ns, nw):
        if not self.how: return super().say(t, s, ls, ns, nw)
        out = [self.V.phoneme_ids_to_audio(self.V.phonemes_to_ids(list(accent(''.join(q), self.how))), self.C(speaker_id=s, length_scale=ls, noise_scale=ns, noise_w_scale=nw)) for q in self.V.phonemize(t)]; return np.concatenate([np.ravel(o[0] if isinstance(o, tuple) else o) for o in out]).astype(float)
    def line(self, who, parts, sec=None, **k):
        self.how = C0.ACCENT.get(who)
        try: return super().line(who, parts, sec, **k)
        finally: self.how = None
S2.Mouth = Mouth
if __name__ == '__main__': S2.main(sys.argv[1], sys.argv[2:])
