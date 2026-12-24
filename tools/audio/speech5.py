"""Speaks every line of chapter 5 (src/core/lines_road.js) and keeps the best take, dry, in tools/audio/voices/c5/*.flac. The work is speech2.py's; the cast and directions are speech5_cast.py's. Only needed when a line changes.
usage: python speech5.py DIR_WITH_BOTH_UNPACKED [line or speaker ...]"""
import sys, re, os, numpy as np; import speech2 as S2, speech5_cast as C5; from speech import HERE, SR, trim
S2.CAST.update(C5.CAST); S2.SHAPE.update(C5.SHAPE); S2.L = C5.L; S2.OUT = HERE + '/voices/c5'; S2.TAIL.update(echo=.9)
S2.SEC = {k: float(s) for k, s in re.findall(r"(\w+): \['[^']*', '(?:[^'\\]|\\.)*', ([\d.]+)\]", open(HERE + '/../../src/core/lines_road.js').read())}
if __name__ == "__main__": S2.main(sys.argv[1], sys.argv[2:])
