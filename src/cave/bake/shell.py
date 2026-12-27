# Rock shell of the hall: one signed field (hall, chimney, corridor, carved walls, strata, fractured blocks, stalactites) -> marching cubes.
# python src/cave/bake/shell.py [voxel]   writes src/cave/bin/shell_hi.bin (then lod.py decimates it)
import numpy as np, struct, sys, os, time
from numba import njit, prange
from skimage.measure import marching_cubes
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(os.path.dirname(H), 'bin')
VX = float(sys.argv[1]) if len(sys.argv) > 1 else .16
SUN = np.array([.17, .96, .24]); HC = np.array([.17/.96*13.8, 19., -14+.24/.96*13.8])
X0, X1, Y0, Y1, Z0, Z1 = -23., 23., -1.6, 27.5, -34., 47.
@njit(inline='always')
def h3(i, j, k, s):
    n = (i*374761393 + j*668265263 + k*2147483647 + s*1274126177) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; n = ((n ^ (n >> 15)) * 2246822519) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffffff) / 16777215.
@njit(inline='always')
def ss(a, b, x):
    x = min(1., max(0., (x-a)/(b-a))); return x*x*(3-2*x)
@njit(inline='always')
def ns(x, y, z, s):
    i = int(np.floor(x)); j = int(np.floor(y)); k = int(np.floor(z)); u = x-i; v = y-j; w = z-k; u = u*u*(3-2*u); v = v*v*(3-2*v); w = w*w*(3-2*w); r = 0.
    for a in range(2):
        for b in range(2):
            for c in range(2): r += h3(i+a, j+b, k+c, s)*(u if a else 1-u)*(v if b else 1-v)*(w if c else 1-w)
    return r*2-1
@njit
def facet(x, y, z, s):  # every voronoi block has its own tilted face: chiselled, fractured rock
    i = int(np.floor(x)); j = int(np.floor(y)); k = int(np.floor(z)); bd = 9.; r = 0.; b2 = 9.
    for a in range(-1, 2):
        for b in range(-1, 2):
            for c in range(-1, 2):
                q = h3(i+a, j+b, k+c, s); dx = x-(i+a+q); dy = y-(j+b+h3(i+a, j+b, k+c, s+1)); dz = z-(k+c+h3(i+a, j+b, k+c, s+2)); d = dx*dx+dy*dy+dz*dz
                if d < bd:
                    b2 = bd; bd = d; r = (h3(i+a, j+b, k+c, s+3)*2-1)*.55 + (h3(i+a, j+b, k+c, s+4)*2-1)*dx*1.1 + (h3(i+a, j+b, k+c, s+5)*2-1)*dy*1.1 + (h3(i+a, j+b, k+c, s+6)*2-1)*dz*1.1
                elif d < b2: b2 = d
    e = np.sqrt(b2)-np.sqrt(bd); return r - .35*max(0., 1-e/.10)*.6  # open joints between blocks
@njit(inline='always')
def boxd(x, y, z, bx, by, bz):
    a = abs(x)-bx; b = abs(y)-by; c = abs(z)-bz; return np.sqrt(max(a, 0.)**2+max(b, 0.)**2+max(c, 0.)**2)+min(max(a, max(b, c)), 0.)
@njit(inline='always')
def archd(y, z, hw, hs):  # pointed doorway profile: half width hw, springing height hs, foot at y=0. <0 inside
    if y < hs: return max(abs(z)-hw, -y)
    R = hw*1.9; return np.sqrt((abs(z)+R-hw)**2+(y-hs)**2)-R
@njit(inline='always')
def smin(a, b, k):
    h = max(k-abs(a-b), 0.)/k; return min(a, b)-h*h*k*.25
@njit(parallel=True)
def field(nx, ny, nz, vx, S, G):
    F = np.empty((nx, ny, nz), np.float32); ax_, ay_, az_ = G
    for i in prange(nx):
        x = ax_+i*vx
        for j in range(ny):
            y = ay_+j*vx
            for k in range(nz):
                z = az_+k*vx; X = abs(x)
                # hall: a barrel that closes at both ends
                qx = X/17.6; qy = max(y-5.5, 0.)/13.9; qz = max(abs(z-3.)-19., 0.)/12.6; q = (qx**3+qy**3+qz**3)**(1/3.); D = (q-1)*13.
                if D > 9: F[i, j, k] = 6; continue
                if D < -8.5:
                    F[i, j, k] = -5 if y > 0 else max(-5, -.55-y)
                    if y < 4: continue
                w1 = ns(x*.11, y*.11, z*.11, 1); w2 = ns(x*.27, y*.27, z*.27, 2); wx = x+1.3*w2; wy = y+1.0*w1; wz = z+1.3*ns(x*.25+9, y*.25, z*.25, 3)
                f = 1.9*facet(wx/6.2, wy/5.4, wz/6.2, 11)+.85*facet(wx/2.4+3, wy/2.0, wz/2.4, 21)+.20*facet(x/.8, y/.6, z/.8, 31)
                # strata: tilted beds stick out by different lengths
                sy = (y+.16*z+.10*x+1.2*w1+.35*w2)/2.1; b = np.floor(sy); u = sy-b; pr = h3(int(b), 5, 9, 77); st = pr*(1-ss(.72, .98, u))*ss(0., .10, u); f += .95*(st-.35)*ss(-.05, .45, ns(x*.13, y*.10, z*.13, 5)+.05)
                if y > 13:
                    t0 = (y-HCy)/SY; f *= .15+.85*ss(3.6, 8.5, np.sqrt((x-HCx-SX*t0)**2+(z-HCz-SZ*t0)**2))
                nat = D+f*ss(-8, -1, D)*.9+.25
                # ---- carved part of the side walls
                if y < 13 and X > 10:
                    side = 1. if x > 0 else -1.; er = ns(x*.2, y*.22, z*.2, 41 if side > 0 else 47)*.6+ns(x*.6, y*.6, z*.6, 43)*.3
                    c = X-16.75; c = max(c, -boxd(0., y-10.3, 0., 9., .55, 9.)+0. if False else c)
                    c = max(c, min(X-15.75, .55-abs(y-10.15)))                 # cornice
                    c = max(c, min(X-16.2, .28-abs(y-9.1)))                    # small moulding
                    c = max(c, min(X-15.9, 1.15-y))                             # plinth course
                    for zc in (26., 16., 6., -12.):
                        c = max(c, min(X-15.65, min(1.05-abs(z-zc), 10.-y)))     # pilasters
                        c = max(c, min(X-15.25, min(1.45-abs(z-zc), .55-abs(y-9.3))))
                        c = max(c, min(X-15.25, min(1.45-abs(z-zc), 1.5-y)))
                    for zc in (21., 11.):                                       # niches of the kings
                        a = archd(y-1.15, z-zc, 1.9, 4.2); c = max(c, min(X-16.3, .38-abs(a-.2))) if y > .6 else c; c = min(c, max(a, X-19.6))
                    if side < 0: c = min(c, max(max(abs(z+3.)-6.9, abs(y-5.05)-3.75), X-17.25))   # bed of the big mural
                    js = abs((y/1.05)-np.floor(y/1.05)-.5); jz = z/2.3+.5*(np.floor(y/1.05) % 2); jz = abs(jz-np.floor(jz)-.5); c -= .10*max(ss(.46, .5, js), ss(.475, .5, jz)) # ashlar joints
                    c += .10*w2+.13*facet(x/1.1, y/.9, z/1.1, 51)*.6
                    m = ss(.02, .30, er+.42-.30*ss(8., 12., y)-.8*ss(27.5, 30., z)-.9*ss(-13.5, -16.5, z)) 
                    if side > 0: m *= 1-ss(-9.6, -8.4, z)*ss(3.6, 2.4, z)       # right wall: a natural bay instead of the mural
                    nat = nat*(1-m)+c*m
                if z < -20 and X < 14:                                          # back wall: a flat bed under a great arch
                    e = y-2.4 if y < 2.4 else 0.; ell = X-10.7 if y < 8.6 else (np.sqrt((X/10.7)**2+((y-8.6)/7.3)**2)-1)*8.; w0 = ss(1.6, -.2, ell); nat = max(nat, (-27.3-z)*w0-3*(1-w0)); nat = min(nat, max(ell, -27.3-z)) if y > 1.2 else nat
                if x > 12 and y < 12:                                           # the bay: a side cave
                    bd = np.sqrt(((x-17.5)/5.2)**2+((y-1.5)/6.6)**2+((z+3.)/5.4)**2)-1; nat = min(nat, max(bd*5+.55*f, -5.)) if bd < .5 else nat
                r = nat
                # ---- chimney to the sky
                t = (y-HCy)/SY; cx = HCx+SX*t; cz = HCz+SZ*t; rr = np.sqrt((x-cx)**2+(z-cz)**2); an = np.arctan2(z-cz, x-cx)
                if y > 13 and rr < 8:
                    R = 3.05+.55*np.sin(an*3+1)*.6+.45*ns(np.cos(an)*1.7, np.sin(an)*1.7, y*.45, 61)+.5*ss(19.5, 17.0, y)+.10*(y-19); ch = rr-R+.35*facet(x/1.3, y/.8, z/1.3, 63); r = min(r, ch)
                # ---- corridor behind the gate, opens into a wide mouth
                if z > 30:
                    W = 2.6+6.5*ss(37.5, 43., z); a = archd(y-1.55, x, W, 4.8+3.*ss(38, 43, z)); a += .45*f*ss(35.5, 38., z); r = min(r, max(a, 33.2-z))
                    if y < 2.2: r = max(r, 1.55+.12*w2-.10*max(0., z-38.)-y) if z > 33.2 else r
                # ---- stalactites, pillars of stone
                if y > 9.:
                    for n in range(S.shape[0]):
                        dx = x-S[n, 0]-.25*np.sin(y*.7+n); dz = z-S[n, 2]-.25*np.cos(y*.6+n); d2 = dx*dx+dz*dz
                        if d2 < 9.:
                            tp = S[n, 1]; u = (y-tp)/S[n, 3]
                            if u > -.1: rs = S[n, 4]*max(0., u)**.75*(1+.16*np.sin(y*5.+2*ns(y*1.1, n*3.1, 0., 5)))+.04; e = np.sqrt(d2)*(1+.12*np.sin(3*np.arctan2(dz, dx)+n))-rs; r = -smin(-r, e, .7)
                r = max(r, -.55-y) if z < 33.2 else r
                F[i, j, k] = max(-6., min(6., r))
    return F
SX, SY, SZ = SUN; HCx, HCy, HCz = HC
def main():
    t = time.time(); g = np.random.default_rng(12); S = []
    while len(S) < 64:
        x, z = g.uniform(-15.5, 15.5), g.uniform(-25, 31)
        if np.hypot(x-HCx, z-HCz) < 5: continue
        top = 5.5+13.9*max(0, 1-(abs(x)/17.6)**3-(max(abs(z-3)-19, 0)/12.6)**3)**(1/3)
        if top < 9.5: continue
        L = g.uniform(1.4, 3.2) if g.random() < .7 else g.uniform(3.5, 6.); L = min(L, top-10.4 if abs(x) < 10 else top-8)
        if L < .8: continue
        S.append((x, top-L, z, L+1.2, L*g.uniform(.13, .24)+.12))
        for _ in range(g.integers(0, 3)):
            a = g.uniform(0, 6.28); L2 = L*g.uniform(.3, .7); S.append((x+np.cos(a)*1., top-L2, z+np.sin(a)*1., L2+1, L2*.2+.1))
    S = np.array(S); nx, ny, nz = int((X1-X0)/VX), int((Y1-Y0)/VX), int((Z1-Z0)/VX); print(nx, ny, nz, len(S), flush=True)
    F = field(nx, ny, nz, VX, S, (X0, Y0, Z0)); print('field', time.time()-t, flush=True)
    F[0], F[-1], F[:, :, 0], F[:, -1] = 6, 6, 6, 6
    V, I, N, _ = marching_cubes(F, 0., spacing=(VX,)*3, gradient_direction='ascent'); V = V+np.array([X0, Y0, Z0]); print('mc', len(V), len(I), time.time()-t, flush=True)
    keep = ~((V[I][:, :, 1] < -.42).all(1)) & ~((V[I][:, :, 2] > Z1-.6).all(1)); I = I[keep]
    # inner room only: keep the piece connected with the hall, drop closed bubbles in the rock
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    c = connected_components(coo_matrix((np.ones(len(I)*2), (np.r_[I[:, 0], I[:, 1]], np.r_[I[:, 1], I[:, 2]])), shape=(len(V),)*2), directed=False)[1]; big = np.bincount(c[I[:, 0]]); ok = big[c[I[:, 0]]] > 4000; I = I[ok]
    u, inv = np.unique(I.ravel(), return_inverse=True); V, N, I = V[u].astype('f4'), N[u].astype('f4'), inv.reshape(-1, 3).astype('u4')
    a, b, c = V[I[:, 0]], V[I[:, 1]], V[I[:, 2]]; fn = np.cross(b-a, c-a); inward = np.sign((fn*(np.array([0, 8, 3])-a)).sum(1).sum()); print('facing', inward)
    if inward < 0: I = I[:, ::-1]
    fn = np.cross(V[I[:, 1]]-V[I[:, 0]], V[I[:, 2]]-V[I[:, 0]]); 
    if (N[I[:, 0]]*fn).sum() < 0: N = -N
    with open(os.path.join(OUT, 'shell_hi.bin'), 'wb') as f: f.write(struct.pack('<II', len(V), I.size)); f.write(V.tobytes()); f.write(N.tobytes()); f.write(np.zeros((len(V), 2), '<f4').tobytes()); f.write(np.ascontiguousarray(I).astype('<u4').tobytes())
    print('shell', len(V), len(I), time.time()-t)
main()
