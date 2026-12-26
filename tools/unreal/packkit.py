"""What the preparation of a chapter needs whatever the chapter: a small glb writer, pictures, mean colours. (ch2_prep.py is older and has its own.)"""
import json, math, os, struct, numpy as np
from PIL import Image
def write(path, name, V, N, U, C, T, ex=()): # positions, normals, first uv, colour or None, triangles, more uv sets
    bufs = [(V, 'VEC3', 'POSITION'), (N, 'VEC3', 'NORMAL'), (U, 'VEC2', 'TEXCOORD_0')] + [(e, 'VEC2', f'TEXCOORD_{i + 1}') for i, e in enumerate(ex)] + ([(C, 'VEC4', 'COLOR_0')] if C is not None else []) + [(T, 'SCALAR', None)]; blob = b''; views = []; ac = []; at = {}
    for i, (a, ty, nm) in enumerate(bufs): a = np.asarray(a).astype('<u4').reshape(-1) if nm is None else np.asarray(a).astype('<f4'); views.append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': a.nbytes, 'target': 34962 if nm else 34963}); blob += a.tobytes(); ac.append({'bufferView': i, 'componentType': 5126 if nm else 5125, 'count': len(a), 'type': ty, **({'min': a.min(0).tolist(), 'max': a.max(0).tolist()} if i == 0 else {})}); nm and at.update({nm: i})
    j = json.dumps({'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'mesh': 0, 'name': name}], 'materials': [{'name': name}], 'meshes': [{'name': name, 'primitives': [{'attributes': at, 'indices': len(bufs) - 1, 'material': 0}]}], 'buffers': [{'byteLength': len(blob)}], 'bufferViews': views, 'accessors': ac}).encode(); j += b' ' * (-len(j) % 4)
    open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(blob)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(blob), 0x4E4942) + blob)
class Pictures: # files: name -> what it is used for. own: names that lie in D (painted by the game), all others in A
    def __init__(s, D, A, out, own): s.D, s.A, s.out, s.own, s.files = D, A, out, own, {}
    def add(s, u, ch):
        src = (s.D if u.startswith(s.own) else s.A) + u; n = os.path.splitext(os.path.basename(src))[0]
        if n not in s.files: s.files[n] = ch; im = Image.open(src); im.convert('RGBA' if im.mode in ('RGBA', 'LA', 'P') else 'RGB').save(f'{s.out}{n}.png')
        return n
    def mean(s, n): a = np.asarray(Image.open(f'{s.out}{n}.png').convert('RGB').resize((256, 256)), 'f8') / 255; return [round(float(v), 4) for v in np.where(a < .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4).reshape(-1, 3).mean(0)]
