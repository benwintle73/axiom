# phone textures of the open country, from the desktop ones: python tools/country_phone.py
import glob, os
from PIL import Image
for f in sorted(glob.glob('assets/hd/textures/mc4_*.webp')):
    im = Image.open(f); n = os.path.basename(f); k = 2; w, h = im.size[0] // k, im.size[1] // k
    if im.mode == 'RGBA': r = im.convert('RGBA').split(); im = Image.merge('RGBA', [c.resize((w, h), Image.LANCZOS) for c in r])
    else: im = im.resize((w, h), Image.LANCZOS)
    im.save('assets/mobile/textures/' + n, quality=88 if '_n' in n else 84, alpha_quality=92, method=6)
