# light copies of heap props for the hoard: blender -b --factory-startup -P src/gold/lod.py   (mesh prep only)
import sys, os, struct
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(H)); sys.path.insert(0, os.path.join(R, 'tools'))
import prep
prep.OUT = H
for name, bud in dict(goldpile=36000, chest=26000, goblet=7000, sword=6000, shield=14000, helm_b=16000, helm_c=16000, statue=26000).items():
    if os.path.exists(os.path.join(H, name + '.bin')): continue
    b = open(os.path.join(R, 'models', name + '.bin'), 'rb').read(); n, m = struct.unpack_from('<II', b); f = np.frombuffer(b, '<f4', n * 8, 8); I = np.frombuffer(b, '<u4', m, 8 + n * 32).reshape(-1, 3)
    P, N, T, I = prep.decimate(name, f[:n * 3].reshape(-1, 3).copy(), f[n * 6:].reshape(-1, 2).copy(), I.copy(), bud); prep.write(name, P, N, T, I)
