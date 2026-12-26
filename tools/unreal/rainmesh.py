"""Empty sheets for the rain: look/rain.py's materials put every one of them in its place. rainmesh.py OUTDIR. UV0 corner (-1..1), UV1 + UV2.x place in the box (0..1), UV2.y chance"""
import sys, json, struct, numpy as np
def glb(f, n, seed):
    r = np.random.default_rng(seed).random((n, 4), 'f4'); c = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]], 'f4'); pos = np.repeat(r[:, None, :3], 4, 1); pos[..., 0] += c[:, 0] * .01; pos[..., 1] += c[:, 1] * .05
    V = [pos.reshape(-1, 3), np.tile(np.array([[0, 0, 1]], 'f4'), (n * 4, 1)), np.tile(c, (n, 1)), np.repeat(r[:, None, :2], 4, 1).reshape(-1, 2), np.repeat(r[:, None, 2:], 4, 1).reshape(-1, 2)]; I = (np.arange(n, dtype='u4')[:, None] * 4 + np.array([0, 1, 2, 0, 2, 3], 'u4')).reshape(-1)
    B = b''; bv = []; ac = []
    for a, t in zip(V + [I], ('VEC3', 'VEC3', 'VEC2', 'VEC2', 'VEC2', 'SCALAR')):
        b = a.tobytes(); bv.append(dict(buffer=0, byteOffset=len(B), byteLength=len(b))); q = dict(bufferView=len(bv) - 1, componentType=5125 if t == 'SCALAR' else 5126, count=len(a), type=t); ac.append(q); B += b
    ac[0].update(min=V[0].min(0).tolist(), max=V[0].max(0).tolist()); at = dict(POSITION=0, NORMAL=1, TEXCOORD_0=2, TEXCOORD_1=3, TEXCOORD_2=4)
    j = json.dumps(dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0, name='rain')], meshes=[dict(name='rain', primitives=[dict(attributes=at, indices=5)])], buffers=[dict(byteLength=len(B))], bufferViews=bv, accessors=ac)).encode(); j += b' ' * (-len(j) % 4)
    open(f, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(B)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(B), b'BIN\0') + B); print(f, n)
for n, k, s in (('rain_near', 9000, 1), ('rain_far', 12000, 2), ('rain_splash', 5000, 3)): glb(f'{sys.argv[1]}/{n}.glb', k, s)
