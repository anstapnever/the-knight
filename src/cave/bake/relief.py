# Stone murals: the depth picture of the film's own models pressed into a wall, then broken by time. -> bin/relief_{a,b}_hi.bin ; x across, y up, z out of the wall
import numpy as np, struct, os
from numba import njit
from scipy.ndimage import gaussian_filter, zoom, maximum_filter
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(os.path.dirname(H), 'bin'); MD = os.path.join(H, '..', '..', '..', 'models')
def rd(n):
    b = open(os.path.join(MD, n+'.bin'), 'rb').read(); v, m = struct.unpack('II', b[:8]); return np.frombuffer(b, 'f4', v*3, 8).reshape(-1, 3).astype('f8'), np.frombuffer(b, 'u4', m, 8+v*32).reshape(-1, 3).astype('i8')
@njit
def rast(P, I, D):
    h, w = D.shape
    for t in range(len(I)):
        a, b, c = P[I[t, 0]], P[I[t, 1]], P[I[t, 2]]; A = (b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(A) < 1e-12: continue
        for y in range(max(0, int(np.ceil(min(a[1], b[1], c[1])))), min(h-1, int(max(a[1], b[1], c[1])))+1):
            for x in range(max(0, int(np.ceil(min(a[0], b[0], c[0])))), min(w-1, int(max(a[0], b[0], c[0])))+1):
                u = ((b[0]-x)*(c[1]-y)-(c[0]-x)*(b[1]-y))/A; v = ((c[0]-x)*(a[1]-y)-(a[0]-x)*(c[1]-y))/A; q = 1-u-v
                if u >= -1e-6 and v >= -1e-6 and q >= -1e-6: D[y, x] = max(D[y, x], u*a[2]+v*b[2]+q*c[2])
def fnoise(sh, cells, seed, oct=4):
    g = np.random.default_rng(seed); r = np.zeros(sh); a = 1.
    for o in range(oct):
        k = cells*2**o; n = g.uniform(-1, 1, (k+3, int(k*sh[1]/sh[0])+3)); z = zoom(n, (sh[0]/(n.shape[0]-2), sh[1]/(n.shape[1]-2)), order=3)[:sh[0], :sh[1]]; r[:z.shape[0], :z.shape[1]] += a*z; a *= .5
    return r
def panel(name, W, HH, items, seed, px=.028, deep=1., arch=None, blk=1., keep=.0):
    w, h = int(W/px), int(HH/px); R = np.zeros((h, w)); S = .028/px
    if arch:  # carved sun behind the dragon
        yy, xx = np.mgrid[0:h, 0:w]*px; dx, dy = xx-W/2, yy-arch[1]; th = np.arctan2(dy, dx); rr = np.hypot(dx, dy); ray = np.clip(np.sin(th*26)*2.2, 0, 1)*np.clip((rr-3.4)/.15, 0, 1)*(1-.5*np.clip((rr-6)/5, 0, 1)); ring = 1.*((rr > 2.75) & (rr < 3.1))+.6*((rr > 2.2) & (rr < 2.4)); R = gaussian_filter(.20*ray+.26*ring, .8)
    for (n, cx, foot, size, yaw, thick, flip) in items:
        P, I = rd(n); c, s = np.cos(yaw), np.sin(yaw); Q = np.stack([P[:, 0]*c+P[:, 2]*s, P[:, 1], -P[:, 0]*s+P[:, 2]*c], 1); Q[:, 0] *= flip; D = np.full((h, w), -9.); lo, hi = Q[:, 2].min(), Q[:, 2].max()
        Q = np.stack([(Q[:, 0]*size+cx+W/2)/px, (foot+Q[:, 1]*size)/px, (Q[:, 2]-lo)/(hi-lo)], 1); rast(Q, I, D); m = D > -1; e = np.where(m, D, 0.)
        # bas-relief: squeeze big depth, keep the small one (local contrast)
        g = gaussian_filter(e, 14*S)/np.maximum(gaussian_filter(m*1., 14*S), 1e-3); loc = np.where(m, e-g, 0); H1 = np.where(m, .34+.55*e+np.clip(loc*2.4, -.30, .45), 0.)*thick*deep; H1 = gaussian_filter(H1, .8); R = np.maximum(R, H1)
    y, x = np.mgrid[0:h, 0:w]*px; ed = np.minimum(np.minimum(x, W-x), np.minimum(y, HH-y))
    fr = .30*((ed < .34)*1.)*(1-.45*((ed > .13) & (ed < .21)))*(0. if arch else 1.); fr = gaussian_filter(fr, 1.2); kn = .10*np.maximum(0, np.sin(x*9)*np.sin(y*9))*((ed > .4) & (ed < .72))*(0. if arch else 1.); R = np.maximum(R, kn); R = np.maximum(R, fr)
    # blocks the wall is laid of, worn joints, each block sits a little differently
    r = np.floor(y/(1.13*blk)); bx = (x/(2.05*blk)+.5*(r % 2)); g = np.random.default_rng(seed); q = g.uniform(-1, 1, (40, 40)); k = q[r.astype(int) % 40, np.floor(bx).astype(int) % 40]; R += .035*k; wob = .02*fnoise((h, w), 9, seed+5); jy = np.abs((y+wob)/(1.13*blk)-np.round((y+wob)/(1.13*blk)))*1.13*blk; jx = np.abs((x+wob)/(2.05*blk)+.5*(r % 2)-np.round((x+wob)/(2.05*blk)+.5*(r % 2)))*2.05*blk; R -= .07*np.exp(-(np.minimum(jx, jy)/.028)**2)
    n1 = fnoise((h, w), 3, seed+1, 6); n2 = fnoise((h, w), 14, seed+2, 4); R += .022*n2+.02*n1
    ck = np.abs(fnoise((h, w), 2, seed+3, 6)); R -= .16*np.exp(-(ck/.022)**2)                                         # long cracks
    er = n1*.5+.35*n2*.5-.9*(1-np.clip(ed/1.0, 0, 1))*.45-.30*np.clip(1.6-y, 0, 9)/1.6 + .55*np.exp(-((x-W/2)/(W*.22))**2-((y-HH*.5)/(HH*.36))**2) + keep; hole = np.clip((-.62-er)/.05, 0, 1); rough = -.30+.12*n2+.10*np.abs(fnoise((h, w), 20, seed+9, 3)); R = R*(1-hole)+rough*hole     # pieces that fell off
    P = np.stack([x-W/2, y, R], -1).reshape(-1, 3).astype('f4'); i = np.arange(h*w).reshape(h, w); a, b, c, d = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel(); I = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]).astype('u4')
    if arch: q = P[I[:, 0]]; I = I[(q[:, 1] < arch[0]) | ((q[:, 0]/(W/2))**2+((q[:, 1]-arch[0])/(HH-arch[0]))**2 < 1)]
    fn = np.cross(P[I[:, 1]]-P[I[:, 0]], P[I[:, 2]]-P[I[:, 0]]); N = np.zeros((len(P), 3))
    for t in range(3):
        for j in range(3): N[:, j] += np.bincount(I[:, t], fn[:, j], len(P))
    N = (N/np.linalg.norm(N, axis=1, keepdims=True)).astype('f4')
    with open(os.path.join(OUT, name+'_hi.bin'), 'wb') as f: f.write(struct.pack('<II', len(P), I.size)); f.write(P.tobytes()); f.write(N.tobytes()); f.write(np.zeros((len(P), 2), '<f4').tobytes()); f.write(I.tobytes())
    import cv2; L = np.array([-.5, .6, .62]); cv2.imwrite(os.path.join(H, '..', '..', '..', 'tmp', 'cave_'+name+'.jpg'), (np.clip((N@L).reshape(h, w)[::-1], 0, 1)*255).astype('u1')); print(name, len(P), len(I))
panel('relief_a', 13.6, 7.3, [('dragon', 0., .75, 10.6, .0, 1.0, 1), ('statue', -4.9, .5, 3.7, .35, .6, 1), ('statue', 4.9, .5, 3.7, -.35, .6, 1)], 3)
panel('relief_b', 4.6, 7.6, [('dead_b', 0., .75, 3.6, .5, .55, 1), ('shield', 0., 4.55, 2.3, .0, .3, 1)], 8)
panel('relief_c', 20.4, 13., [('dragon', 0., .9, 19.0, .0, 1.0, 1)], 21, px=.05, deep=1.9, arch=(6.2, 8.6), blk=1.5, keep=.12)
# heraldic dragon for the banners: silhouette with inner lines
P, I = rd('dragon'); D = np.full((512, 512), -9.); Q = np.stack([P[:, 0]*500+256, P[:, 1]*500+(512-500*P[:, 1].max())/2, P[:, 2]], 1); rast(Q, I, D); m = (D > -8)*1.; z = np.where(m > 0, D, 0); g = gaussian_filter(z, 7)/np.maximum(gaussian_filter(m, 7), 1e-3); ln = np.clip(1-np.maximum(0, (g-z)*m)*28, .15, 1)
import cv2; cv2.imwrite(os.path.join(OUT, 'emblem.png'), (np.clip(gaussian_filter(m*ln, .7), 0, 1)*255).astype('u1')[::-1])
