"""Phone copies of the city textures (phones load assets/mobile/). Run after city_textures.py, city_atlas.py or city_ground.py:  /opt/bl/v/bin/python tools/blender/city_mobile.py"""
from pathlib import Path
from PIL import Image
root = Path(__file__).resolve().parents[2] / 'assets'; tot = 0
for f in sorted((root / 'textures').glob('city_*.webp')):
    im = Image.open(f); w, h = im.size; k = .5 if max(w, h) > 512 else 1; o = root / 'mobile/textures' / f.name; o.parent.mkdir(parents=True, exist_ok=True)
    im.resize((round(w * k), round(h * k)), Image.LANCZOS).save(o, quality=84 if 'signs' in f.stem or 'decals' in f.stem else 78, method=6, exact=True); tot += o.stat().st_size
print(f'{tot / 1e6:.2f} MB')
