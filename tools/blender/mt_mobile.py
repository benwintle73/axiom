"""Phone copies of the Terminus textures. Run after mt_tex.py or mt_sky.py:  /opt/bl/v/bin/python tools/blender/mt_mobile.py"""
from pathlib import Path
from PIL import Image
root = Path(__file__).resolve().parents[2] / 'assets'; tot = 0
for f in sorted((root / 'textures').glob('mt_*.webp')):
    im = Image.open(f); w, h = im.size; k = .5 if max(w, h) >= 512 else 1; o = root / 'mobile/textures' / f.name; o.parent.mkdir(parents=True, exist_ok=True)
    im.resize((round(w * k), round(h * k)), Image.LANCZOS).save(o, quality=82 if 'cards' in f.stem or 'names' in f.stem else 66, method=6, exact=True); tot += o.stat().st_size
print(f'{tot / 1e6:.2f} MB')
