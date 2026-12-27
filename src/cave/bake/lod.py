# shell and relief_* need their _hi.bin first: run shell.py and relief.py (the _hi files are deleted after use)
# blender -b --factory-startup -P src/cave/bake/lod.py -- [name ...]   lighter copies of the models for the set. Mesh preparation only.
import sys, os, struct, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); K = os.path.dirname(os.path.dirname(os.path.dirname(H))); sys.path.insert(0, os.path.join(K, 'tools')); import prep
OUT = os.path.join(os.path.dirname(H), 'bin'); prep.OUT = OUT
class OneChunk:  # prep.py cuts big meshes into chunks and the seams between them open up as pinholes: one piece here
    ceil = staticmethod(lambda x: 1)
prep.math = OneChunk
def rd(p):
    b = open(p, 'rb').read(); v, m = struct.unpack('II', b[:8]); f = lambda o, k: np.frombuffer(b, 'f4', v*k, 8+o*v*4).reshape(-1, k); return f(0, 3), f(3, 3), f(6, 2), np.frombuffer(b, 'u4', m, 8+v*32).reshape(-1, 3)
M = lambda n: os.path.join(K, 'models', n+'.bin'); B = lambda n: os.path.join(OUT, n+'.bin')
def cut(I, P, a, b): y = P[I][:, :, 1]; return I[((y > a) & (y < b)).all(1)]
J = dict(shell=(B('shell_hi'), 500000), relief_a=(B('relief_a_hi'), 72000), relief_c=(B('relief_c_hi'), 90000), relief_b=(B('relief_b_hi'), 32000), rock=(M('rock'), 14000), column=(M('column'), 50000), statue=(M('statue'), 90000), gate=(M('gate'), 135000), brazier=(M('brazier'), 45000), helm_b=(M('helm_b'), 14000), helm_c=(M('helm_c'), 14000), shield=(M('shield'), 12000), sword=(M('sword'), 9000), rock_lo=(M('rock'), 8200), statue_lo=(M('statue'), 40000), statue_cut=(M('statue'), 30000, -1, .66), drum=(M('column'), 14000, .30, .52), drum2=(M('column'), 16000, .52, .80), stump=(M('column'), 30000, -1, .47), cap=(M('column'), 30000, .755, 2))
for n in (sys.argv[sys.argv.index('--')+1:] or J):
    j = J[n]; P, N, T, I = rd(j[0])
    if len(j) > 2:
        I = cut(I, P, j[2], j[3]); u, inv = np.unique(I.ravel(), return_inverse=True); P, T, I = P[u], T[u], inv.reshape(-1, 3).astype('u4')
    prep.write(n, *prep.decimate(n, P, T, I, j[1]))
