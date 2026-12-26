"""Scanned street things from Poly Haven (CC0) for the Unreal streets. props.py DIR name...: glTF at 2k, checked by md5, into DIR/name/"""
import sys, os, json, hashlib, urllib.request as r
from concurrent.futures import ThreadPoolExecutor as T
UA = {'User-Agent': 'asset-fetch/1.0'}; D = sys.argv[1]
def get(u, f, md5):
    if os.path.exists(f) and hashlib.md5(open(f, 'rb').read()).hexdigest() == md5: return
    b = r.urlopen(r.Request(u, headers=UA), timeout=60).read(); assert hashlib.md5(b).hexdigest() == md5, u; os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'wb').write(b)
def one(n):
    try:
        q = json.load(r.urlopen(r.Request('https://api.polyhaven.com/files/' + n, headers=UA), timeout=60))['gltf']['2k']['gltf']; base = f'{D}/{n}/'
        for k, v in q['include'].items():
            assert '..' not in k and not k.startswith('/'), k; get(v['url'], base + k, v['md5'])
        get(q['url'], base + n + '.gltf', q['md5']); J = json.load(open(base + n + '.gltf')); lo, hi = [9e9] * 3, [-9e9] * 3
        for m in J['meshes']:
            for p in m['primitives']: a = J['accessors'][p['attributes']['POSITION']]; lo = [min(x, y) for x, y in zip(lo, a['min'])]; hi = [max(x, y) for x, y in zip(hi, a['max'])]
        return n, 'nodes', len([x for x in J['nodes'] if 'mesh' in x]), 'size', [round(b - a, 2) for a, b in zip(lo, hi)], 'mats', len(J.get('materials', []))
    except Exception as e: return n, 'FAILED', repr(e)[:120]
with T(6) as t: [print(*o) for o in t.map(one, sys.argv[2:])]
print('PROPS DONE')
