"""Speaks every line of chapter 4 (src/core/lines_country.js) and keeps the best take, dry, in tools/audio/voices/c4/*.flac. The work is speech2.py's; the cast and directions are speech4_cast.py's. Only needed when a line changes.
usage: python speech4.py DIR_WITH_BOTH_UNPACKED [line or speaker ...]"""
import sys, re, os, numpy as np; import speech2 as S2, speech4_cast as C4; from speech import HERE, SR, trim
S2.CAST.update(C4.CAST); S2.SHAPE.update(C4.SHAPE); S2.L = C4.L; S2.OUT = HERE + '/voices/c4'; S2.TAIL.update(echo=.9)
S2.SEC = {k: float(s) for k, s in re.findall(r"(\w+): \['[^']*', '(?:[^'\\]|\\.)*', ([\d.]+)\]", open(HERE + '/../../src/core/lines_country.js').read())}
if __name__ == "__main__": S2.main(sys.argv[1], sys.argv[2:])
