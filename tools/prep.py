# Offline mesh prep only (weld + collapse decimation). Rendering, rig and animation are three.js.
#   python tools/prep.py name [...]          full mesh, no Blender
#   blender -b --factory-startup -P tools/prep.py -- name [...]   decimated
# writes models/<name>.bin (u32 nv, u32 ni, f32 pos*3, f32 nrm*3, f32 uv*2, u32 idx) and models/<name>_{c,n,r}.jpg
import sys, os, json, struct, math, time
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC = os.path.join(ROOT, 'glb'); OUT = os.path.join(ROOT, 'models')
BUD = dict(dragon=700000, statue=160000, column=110000, gate=170000, rock=90000, brazier=110000, goldpile=200000, chest=120000, goblet=60000, dead_a=200000, dead_b=200000, helm_b=140000, helm_c=140000, sword=60000, shield=160000)
def read(path):
    d = open(path, 'rb').read(); off = 12; js = bn = None
    while off < len(d):
        n, t = struct.unpack_from('<I4s', d, off)
        if t == b'JSON': js = json.loads(d[off + 8:off + 8 + n])
        else: bn = d[off + 8:off + 8 + n]
        off += 8 + n
    V = js['bufferViews']
    def acc(i):
        a = js['accessors'][i]; v = V[a['bufferView']]; dt = {5126: np.float32, 5125: np.uint32, 5123: np.uint16}[a['componentType']]; nc = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}[a['type']]
        r = np.frombuffer(bn, dt, a['count'] * nc, v.get('byteOffset', 0) + a.get('byteOffset', 0)); return r.reshape(-1, nc) if nc > 1 else r
    p = js['meshes'][0]['primitives'][0]; at = p['attributes']; assert len(js['meshes'][0]['primitives']) == 1
    im = [bn[V[i['bufferView']].get('byteOffset', 0):][:V[i['bufferView']]['byteLength']] for i in js['images']]; tx = [t['source'] for t in js['textures']]; m = js['materials'][0]; pb = m['pbrMetallicRoughness']
    tex = {'c': im[tx[pb['baseColorTexture']['index']]], 'r': im[tx[pb['metallicRoughnessTexture']['index']]], 'n': im[tx[m['normalTexture']['index']]]}
    return acc(at['POSITION']).astype(np.float32), acc(at['NORMAL']).astype(np.float32) if 'NORMAL' in at else None, acc(at['TEXCOORD_0']).astype(np.float32), acc(p['indices']).astype(np.uint32).reshape(-1, 3), tex
def weld(P, I):
    q = np.round(P / (np.abs(P).max() * 1e-6)).astype(np.int64); _, f, inv = np.unique(q, axis=0, return_index=True, return_inverse=True); return f, inv.reshape(-1).astype(np.uint32)
def smooth(P, I):
    a, b, c = P[I[:, 0]], P[I[:, 1]], P[I[:, 2]]; fn = np.cross(b - a, c - a); N = np.zeros_like(P, np.float64)
    for k in range(3):
        for j in range(3): N[:, j] += np.bincount(I[:, k], fn[:, j], len(P))
    return (N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)).astype(np.float32)
os.makedirs(OUT, exist_ok=True)
def write(name, P, N, T, I):
    with open(os.path.join(OUT, name + '.bin'), 'wb') as f: f.write(struct.pack('<II', len(P), I.size)); f.write(P.astype('<f4').tobytes()); f.write(N.astype('<f4').tobytes()); f.write(T.astype('<f4').tobytes()); f.write(I.astype('<u4').tobytes())
    print(name, 'v', len(P), 't', len(I), 'box', P.min(0).round(3), P.max(0).round(3), flush=True)
def decimate(name, P, T, I, budget):
    import bpy
    f, inv = weld(P, I); uvc = T[I]; P = P[f]; I = inv[I]; g = (I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2]); _, u = np.unique(np.sort(I, 1), axis=0, return_index=True); k = np.zeros(len(I), bool); k[u] = True; k &= g; I = I[k]; uvc = uvc[k]
    ratio = min(1, budget / len(I)); ax = int(np.argmax(P.max(0) - P.min(0))); order = np.argsort(P[I].sum(1)[:, ax], kind='stable'); outP, outU, outI, base = [], [], [], 0
    for sel in np.array_split(order, max(1, math.ceil(len(I) / 400000))):
        used, iv = np.unique(I[sel].ravel(), return_inverse=True); me = bpy.data.meshes.new('m'); me.vertices.add(len(used)); me.vertices.foreach_set('co', P[used].ravel()); n = len(sel); me.loops.add(n * 3); me.loops.foreach_set('vertex_index', iv.astype(np.int32).ravel()); me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(0, n * 3, 3, dtype=np.int32))
        ul = me.uv_layers.new(name='u'); ul.data.foreach_set('uv', np.ascontiguousarray(uvc[sel]).ravel()); me.update(calc_edges=True); ob = bpy.data.objects.new('o', me); bpy.context.scene.collection.objects.link(ob)
        md = ob.modifiers.new('d', 'DECIMATE'); md.ratio = ratio; md.use_collapse_triangulate = True; dg = bpy.context.evaluated_depsgraph_get(); nm = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        co = np.empty(len(nm.vertices) * 3, np.float32); nm.vertices.foreach_get('co', co); li = np.empty(len(nm.loops), np.int32); nm.loops.foreach_get('vertex_index', li); uv = np.empty(len(nm.loops) * 2, np.float32); nm.uv_layers[0].data.foreach_get('uv', uv)
        outP.append(co.reshape(-1, 3)); outU.append(uv.reshape(-1, 2)); outI.append(li.astype(np.uint32) + base); base += len(nm.vertices); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); bpy.data.meshes.remove(nm)
    P = np.concatenate(outP); U = np.concatenate(outU); L = np.concatenate(outI); f, inv = weld(P, None); P = P[f]; L = inv[L]; I = L.reshape(-1, 3); N = smooth(P, I)
    key = np.empty(len(L), dtype=[('v', 'u4'), ('a', 'i4'), ('b', 'i4')]); key['v'] = L; key['a'] = np.round(U[:, 0] * 32768); key['b'] = np.round(U[:, 1] * 32768); _, f, inv = np.unique(key, return_index=True, return_inverse=True)
    return P[L[f]], N[L[f]], U[f], inv.reshape(-1, 3).astype(np.uint32)
if __name__ == '__main__':
    bl = '--' in sys.argv; names = sys.argv[sys.argv.index('--') + 1:] if bl else sys.argv[1:]
    for name in names:
        t0 = time.time(); P, N, T, I, tex = read(os.path.join(SRC, f'{name}.glb'))
        for k, b in tex.items(): open(os.path.join(OUT, f'{name}_{k}.src.jpg'), 'wb').write(b)
        if bl: P, N, T, I = decimate(name, P, T, I, BUD[name])
        elif N is None: f, inv = weld(P, I); N = smooth(P[f], inv[I])[inv]
        write(name, P, N, T, I); print(name, round(time.time() - t0, 1), 's', flush=True)
