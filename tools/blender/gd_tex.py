# Textures of chapter 8: photographed sets (Poly Haven, CC0) made paler, so that a model's tint decides.  PH=folder /opt/bl/v/bin/python tools/blender/gd_tex.py
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sg_tex as Q; from sg_tex import *
save_ = Image.Image.save
def ph8(src, name, **k):
    def sv(im, p, *a, **q): return save_(im, p.replace('/sg_', '/gd_') if isinstance(p, str) else p, *a, **q)
    Image.Image.save = sv
    try: Q.ph(src, name, **k)
    finally: Image.Image.save = save_
ph8('cobblestone_square', 'cobble', gain=.26, sat=.75, nk=1.15); ph8('herringbone_brick', 'herring', gain=.17, sat=.85, nk=1.2); ph8('large_sandstone_blocks_01', 'slab', gain=.42, sat=.55, nk=1.); ph8('white_stucco', 'stucco', gain=.62, sat=.3, nk=1.6); ph8('roof_slates_02', 'shake', gain=.24, sat=.7, nk=1.3)
