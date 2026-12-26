"""Scanned surfaces from Poly Haven (CC0) for look/scan.py. scans.py DIR name...: colour, normal, AO/roughness/metal and height at 2k, checked by md5; writes DIR/means.json (average colour, linear)"""
import sys, os, io, json, hashlib, urllib.request as r
UA = {'User-Agent': 'asset-fetch/1.0'}; D = sys.argv[1]; os.makedirs(D, exist_ok=True); F = D + '/means.json'; M = json.load(open(F)) if os.path.exists(F) else {}
for n in sys.argv[2:]:
    q = json.load(r.urlopen(r.Request('https://api.polyhaven.com/files/' + n, headers=UA), timeout=60)); size = {}
    for k, s in (('Diffuse', 'diff'), ('nor_gl', 'nor'), ('arm', 'arm'), ('Displacement', 'disp')):
        e = q[k]['2k']['jpg' if 'jpg' in q[k]['2k'] else 'png']; f = f"{D}/{n}_{s}.{e['url'].rsplit('.', 1)[1]}"
        if not (os.path.exists(f) and hashlib.md5(open(f, 'rb').read()).hexdigest() == e['md5']):
            b = r.urlopen(r.Request(e['url'], headers=UA), timeout=90).read(); assert hashlib.md5(b).hexdigest() == e['md5'], f; open(f, 'wb').write(b)
        size[s] = os.path.getsize(f)
    try:
        import numpy as np; from PIL import Image; a = np.asarray(Image.open(f"{D}/{n}_diff.jpg").convert('RGB').resize((256, 256)), float) / 255; M[n] = [round(float(v), 4) for v in np.where(a < .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4).reshape(-1, 3).mean(0)]
    except ImportError: pass
    print(n, size, M.get(n))
json.dump(M, open(F, 'w')); print('SCANS DONE')
