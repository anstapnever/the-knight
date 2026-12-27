# own skeletons and weights for the Tripo meshes: python tools/rig.py knight|dragon|dragon_head|claw|cockpit
# -> models/<n>.rig.json {bones:[{n,p,o:[x,y,z]}]} , models/<n>.skin.bin = u8 idx[nv*4], f32 w[nv*4]
import sys, json, numpy as np, cv2, time
from scipy.sparse import coo_matrix, diags
from scipy.sparse.csgraph import dijkstra
sys.path.insert(0, 'tools'); from ortho import load
A = lambda *a: np.array(a, float)
def ss(a, b, x): x = np.clip((x-a)/(b-a), 0, 1); return x*x*(3-2*x)
def poly(P, pts):                       # closest point on a polyline: distance, arc length
    pts = np.array(pts, float); best = np.full(len(P), 1e9); S = np.zeros(len(P)); L = 0
    for a, b in zip(pts[:-1], pts[1:]):
        d = b-a; l = np.linalg.norm(d); u = np.clip((P-a)@d/l**2, 0, 1); q = np.linalg.norm(P-a-u[:, None]*d, axis=1); k = q < best; best[k] = q[k]; S[k] = L+u[k]*l; L += l
    return best, S
def arc(pts): pts = np.array(pts, float); return np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
def cutw(S, cuts, widths):              # bones split at arc lengths -> weights (n, len(cuts)+1)
    c = np.stack([np.ones_like(S)]+[ss(a-w, a+w, S) for a, w in zip(cuts, widths)]+[np.zeros_like(S)], 1); return np.clip(c[:, :-1]-c[:, 1:], 0, 1)
class Mesh:
    def __init__(s, name):
        s.name = name; s.P, s.N, s.UV, I = load(name); q = np.round(s.P*2e5).astype(np.int64); _, f, inv = np.unique(q, axis=0, return_index=True, return_inverse=True); s.inv = inv.ravel(); s.U = s.P[f].astype(float); T = s.inv[I]; e = np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); e = e[e[:, 0] != e[:, 1]]; e = np.unique(np.sort(e, 1), axis=0)
        n = len(s.U); w = np.linalg.norm(s.U[e[:, 0]]-s.U[e[:, 1]], axis=1)+1e-7; g = coo_matrix((w, (e[:, 0], e[:, 1])), (n, n)); s.G = (g+g.T).tocsr(); a = (s.G > 0).astype(np.float32); s.S = diags(1/np.maximum(np.asarray(a.sum(1)).ravel(), 1)).astype(np.float32)@a
        im = cv2.imread(f'models/{name}_c.jpg'); h, w2 = im.shape[:2]; uv = s.UV[f]; s.C = im[np.clip((uv[:, 1] % 1*h).astype(int), 0, h-1), np.clip((uv[:, 0] % 1*w2).astype(int), 0, w2-1)][:, ::-1].astype(float); print(name, 'verts', len(s.P), 'welded', n)
    def spread(s, lab):                 # geodesic Voronoi: unlabeled (-1) vertices take the label of the nearest labeled one along the surface; islands by plain distance
        src = np.where(lab >= 0)[0]; bd = np.asarray((s.G[src][:, np.where(lab < 0)[0]] > 0).sum(1)).ravel() > 0; sr = src[bd]
        G = s.G.tocsr().copy(); d, _, near = dijkstra(G, indices=sr, min_only=True, return_predecessors=True) if len(sr) else (np.full(len(lab), np.inf), None, None); out = lab.copy(); k = (lab < 0) & np.isfinite(d); out[k] = lab[near[k]]
        if (out < 0).any():
            from scipy.spatial import cKDTree
            q = np.where(out < 0)[0]; o = np.where(out >= 0)[0]; out[q] = out[o[cKDTree(s.U[o]).query(s.U[q])[1]]]; print('  islands', len(q))
        return out
    def smooth(s, W, n):
        W = W.astype(np.float32)
        for _ in range(n): W = .3*W+.7*(s.S@W)
        return W
    def save(s, bones, W):
        W = np.asarray(W, float); W = np.pad(W, ((0, 0), (0, max(0, 4-W.shape[1])))); o = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, o, 1); w /= w.sum(1, keepdims=True); lost = 1-np.take_along_axis(W, o, 1).sum(1)/W.sum(1); print('  bones', len(bones), 'lost max %.3f' % lost.max())
        open(f'models/{s.name}.skin.bin', 'wb').write(o[s.inv].astype('u1').tobytes()+w[s.inv].astype('f4').tobytes()); json.dump({'bones': [{'n': n, 'p': p, 'o': [round(float(v), 5) for v in q]} for n, p, q in bones]}, open(f'models/{s.name}.rig.json', 'w'))
        np.random.seed(3); col = np.random.rand(W.shape[1], 3)*200+55; return (W[s.inv]/W.sum(1)[s.inv, None])@col
    def one(s, lab, n): return np.eye(n, dtype=np.float32)[lab]

def knight():
    m = Mesh('knight'); U = m.U; x, y, z = U.T; ax = np.abs(x); sg = np.where(x >= 0, 1., -1.); Q = np.c_[ax, y, z]; red = (m.C[:, 0] > 1.35*m.C[:, 2]) & (m.C[:, 0] > 1.25*m.C[:, 1])
    arm = [(.175, .86, -.035), (.268, .695, -.03), (.357, .545, 0), (.385, .49, 0), (.395, .42, 0)]; leg = [(.105, .45, -.02), (.122, .275, -.01), (.145, .075, -.045), (.15, .02, .10)]
    da, sa = poly(Q, arm); dl, sl = poly(Q, leg); r = np.hypot(x, z+.03)
    lab = np.full(len(U), -1)           # 0 torso 1 arm 2 leg 3 skirt plate 4 cloth
    lab[(ax < .12) & (y > .585) & (y < .84)] = 0; lab[(ax < .16) & (y > .60) & (y < .74)] = 0; lab[(r < .108) & (y > .84)] = 0; lab[(y > .46) & (y < .585) & (ax < .085)] = 0
    lab[(ax > .20) & (y > .60) & (y < .82)] = 1; lab[(ax > .235)] = 1; lab[(ax > .165) & (y > .82)] = 1; lab[(ax > .118) & (y > .85) & (r > .112)] = 1; lab[y < .33] = 2; lab[(y < .40) & (dl < .06)] = 2
    fa = (y > .40) & (y < .57) & (ax < .215) & (dl > .072) & (ax > .085); lab[fa] = 3; lab[red & (y < .56) & (y > .28) & (ax < .09)] = 4; lab[red & (y < .43) & (y > .30) & (np.abs(z) > .085)] = 4
    lab = m.spread(lab); M = m.smooth(m.one(lab, 5), 5); left = x >= 0; W = np.zeros((len(U), 22), np.float32)
    B = [('pelvis', -1, (0, .52, -.02)), ('chest', 0, (0, .60, -.02)), ('neck', 1, (0, .93, -.03)), ('clothF', 0, (0, .56, .10)), ('clothB', 0, (0, .56, -.13)), ('tassetL', 0, (.10, .56, -.02)), ('tassetR', 0, (-.10, .56, -.02))]
    for s, q in (('L', 1), ('R', -1)):
        k = len(B); P = lambda i: (arm[i][0]*q, *arm[i][1:]); B += [('pauldron'+s, 1, P(0)), ('upper'+s, 1, P(0)), ('couter'+s, k+1, P(1)), ('fore'+s, k+1, P(1)), ('hand'+s, k+3, P(2)), ('fing'+s, k+4, P(3))]
    for s, q in (('L', 1), ('R', -1)):
        k = len(B); P = lambda i: (leg[i][0]*q, *leg[i][1:]); B += [('thigh'+s, 0, P(0)), ('poleyn'+s, k, P(1)), ('shin'+s, k, P(1)), ('foot'+s, k+2, P(2))]
    W = np.zeros((len(U), len(B)), np.float32); up = ss(.573, .597, y); W[:, 0] += M[:, 0]*(1-up); W[:, 1] += M[:, 0]*up; f = z > -.02; W[:, 3] += M[:, 4]*f; W[:, 4] += M[:, 4]*~f; W[:, 5] += M[:, 3]*left; W[:, 6] += M[:, 3]*~left
    wa = cutw(sa, [.088, .160, .226, .350, .432], [.007, .006, .006, .012, .02]); wl = cutw(sl, [.118, .236, .372], [.008, .008, .010])
    for sd, k in ((left, 7), (~left, 13)): W[:, k:k+6] += M[:, [1]]*wa*sd[:, None]
    for sd, k in ((left, 19), (~left, 23)): W[:, k:k+4] += M[:, [2]]*wl*sd[:, None]
    return m, m.save(B, W)

def dragon():
    m = Mesh('dragon'); U = m.U; x, y, z = U.T; n = len(U)
    tail = [(-.215, .055, -.37), (-.175, .068, -.335), (-.14, .083, -.30), (-.105, .10, -.265), (-.075, .12, -.225), (-.05, .137, -.18), (-.03, .152, -.12), (-.020, .165, -.06), (-.012, .172, 0)]
    body = tail+[(-.006, .168, .10), (-.003, .165, .19), (0, .172, .255), (-.002, .205, .273), (-.003, .24, .272), (-.003, .275, .265), (-.003, .305, .258), (-.003, .330, .270), (0, .312, .37)]
    fl = [(.055, .15, .225), (.064, .10, .205), (.062, .035, .222), (.062, .008, .275)]; hl = [(.045, .155, .045), (.066, .09, .062), (.068, .065, -.005), (.068, .022, .005), (.068, .005, .065)]; fr = [(-.062, .15, .225), (-.072, .10, .205), (-.072, .035, .222), (-.072, .008, .275)]; hr = [(-.055, .155, .045), (-.072, .09, .062), (-.074, .065, -.005), (-.074, .022, .005), (-.074, .005, .065)]
    # legs: refine x from the mesh itself
    for L in (fl, hl, fr, hr):
        s = 1 if L[0][0] > 0 else -1
        for i, (a, b, c) in enumerate(L):
            k = (np.abs(y-b) < .012) & (np.abs(z-c) < .02) & (x*s > .02) & (x*s < .12)
            if i and k.sum() > 20: L[i] = (float((x[k].min()+x[k].max())/2), b, c)
        print('  leg', [tuple(round(v, 3) for v in p) for p in L])
    JL = A(.074, .392, .225); JR = A(-.108, .388, .245); RL = A(.040, .215, .165); RR = A(-.055, .215, .165)
    TL = [A(.50, .295, .185), A(.42, .30, .055), A(.315, .28, -.048), A(.18, .265, -.065), A(.082, .25, 0)]; TR = [A(-.50, .205, .15), A(-.395, .275, .035), A(-.29, .235, -.055), A(-.183, .235, -.05), A(-.108, .225, .02)]
    db, sb = poly(U, body); ab = arc(body); rb = np.interp(sb, [0, ab[4], ab[8], ab[9], ab[11], ab[13], ab[15], ab[17]], [.010, .024, .045, .062, .062, .040, .036, .036]); D = [db/rb]
    for J, R, T in ((JL, RL, TL), (JR, RR, TR)):
        d = poly(U, [R, J])[0]/.016
        for t in T: d = np.minimum(d, poly(U, [J, t])[0]/.02)
        D.append(d)
    for L in (fl, fr, hl, hr): D.append(poly(U, L)[0]/.026)
    D = np.stack(D, 1); o = np.sort(D, 1); lab = np.where((o[:, 0] < 1.0) & (o[:, 1] > 1.6*o[:, 0]), D.argmin(1), -1)
    lab[(np.abs(x+.0) > .115) & (y > .2)] = -1; lab[(x > .115) & (y > .2)] = 1; lab[(x < -.145) & (y > .2)] = 2; lab[(y < .07) & (z > -.03) & (x > .01)] = np.where(z[(y < .07) & (z > -.03) & (x > .01)] > .13, 3, 5); q = (y < .07) & (z > -.03) & (x < -.01); lab[q] = np.where(z[q] > .13, 4, 6)
    lab = m.spread(lab); print('  chains', np.bincount(lab)); M = m.smooth(m.one(lab, 7), 60)
    B = [('hips', -1, body[8]), ('spine', 0, body[9]), ('chest', 1, body[10])]; iB = {'hips': 0, 'spine': 1, 'chest': 2}
    def add(nm, p, q): B.append((nm, p, q)); return len(B)-1
    nk = [add('neck0', 2, body[11])]
    for i in range(1, 5): nk.append(add(f'neck{i}', nk[-1], body[11+i]))
    hd = add('head', nk[-1], body[16]); jw = add('jaw', hd, (0, .322, .297)); tl = []; p = 0
    for i in range(8): p = add(f'tail{i}', p, body[8-i]) if i else add('tail0', 0, body[7]); tl.append(p) if i < 8 else 0
    # tail: tail0 starts at body[7], tail i at body[7-i]
    for i in range(8): B[tl[i]] = (f'tail{i}', 0 if i == 0 else tl[i-1], body[7-i])
    order = tl[::-1]+[0, 1, 2]+nk+[hd]; cuts = [ab[i] for i in range(1, 8)]+[ab[7]+.03, ab[9]-.03, ab[10]-.03]+[ab[11], ab[12], ab[13], ab[14], ab[15], ab[16]]
    # bones between cuts: tail7..tail0, hips, spine, chest, neck0..4, head
    wd = [.016]*7+[.035, .035, .03]+[.018]*5+[.012]; Wb = cutw(sb, cuts, wd); assert Wb.shape[1] == len(order), (Wb.shape, len(order))
    W = np.zeros((n, 80), np.float32)
    for j, b in enumerate(order): W[:, b] += M[:, 0]*Wb[:, j]
    # jaw: below the mouth line, in front of the hinge
    a = np.degrees(np.arctan2(y-.322, z-.297)); jf = ss(-12.3, -15.7, a)*ss(.284, .304, z)*ss(.262, .275, y)*(lab == 0); jf = m.smooth(jf[:, None], 4)[:, 0]; W[:, jw] = jf*W[:, hd]; W[:, hd] *= 1-jf
    for c, (s, J, R, T) in enumerate((('L', JL, RL, TL), ('R', JR, RR, TR))):
        wa = add('wing'+s, 2, R); wh = add('wrist'+s, wa, J); F = []
        for i, t in enumerate(T): f = add(f'f{i}{s}', wh, J); F.append((f, add(f'g{i}{s}', f, J+(t-J)*.5)))
        dirs = [t-J for t in T]+[R-J]; nrm = np.cross(dirs[0], dirs[3]); nrm /= np.linalg.norm(nrm); e1 = dirs[0]/np.linalg.norm(dirs[0]); e1 = e1-nrm*(e1@nrm); e1 /= np.linalg.norm(e1); e2 = np.cross(nrm, e1); an = lambda v: np.unwrap(np.r_[0, np.arctan2(v@e2, v@e1)])[1:]
        th = np.degrees([np.arctan2(v@e2, v@e1) % (2*np.pi) for v in dirs]); th[0] = 0; print('  wing', s, th.round(0)); v = U-J; t = np.degrees(np.arctan2(v@e2, v@e1)); t = np.where(t < -60, t+360, t); rr = np.linalg.norm(v, axis=1); ln = np.array([np.linalg.norm(q) for q in dirs])
        w6 = np.zeros((n, 6), np.float32); tt = np.clip(t, th[0], th[5])
        for i in range(5): k = (tt >= th[i]) & (tt <= th[i+1]+1e-6); u = (tt[k]-th[i])/(th[i+1]-th[i]); w6[k, i] = 1-u; w6[k, i+1] = u
        near = ss(.05, .02, rr)[:, None]; e = np.zeros(6); e[5] = 0; darm = poly(U, [R, J])[0]; q = ss(.024, .013, darm)[:, None]; w6 = w6*(1-q); w6[:, 5] += q[:, 0]
        out = ss(.36, .64, rr/(w6@ln+1e-6)); w6 = w6/w6.sum(1, keepdims=True)
        for i in range(5): W[:, F[i][0]] += M[:, 1+c]*w6[:, i]*(1-out); W[:, F[i][1]] += M[:, 1+c]*w6[:, i]*out
        W[:, wa] += M[:, 1+c]*w6[:, 5]
        sp = np.maximum(ss(th[0]-4, th[0]-16, t), ss(th[5]+10, th[5]+24, t))*ss(.16, .12, rr)*ss(.010, .022, rr); sp = m.smooth(sp[:, None], 3)[:, 0]*(M[:, 1+c] > .5); print('  spike', s, (sp > .5).sum(), rr[sp > .5].max() if (sp > .5).any() else 0); W *= (1-sp)[:, None]; W[:, wh] += sp
    for c, (nm, L, par) in enumerate((('foreL', fl, 2), ('foreR', fr, 2), ('hindL', hl, 0), ('hindR', hr, 0))):
        d, s = poly(U, L); a = arc(L); p = par; ids = []
        for i in range(len(L)-1): p = add(f'{nm}{i}', p, L[i]); ids.append(p)
        w = cutw(s, a[1:-1], [.014]*(len(a)-2)); W[:, ids] += M[:, [3+c]]*w
    return m, m.save(B, W[:, :len(B)])

def dragon_head():
    m = Mesh('dragon_head'); x, y, z = m.U.T; B = [('head', -1, (0, .55, -.10)), ('jaw', 0, (0, .50, .13)), ('neck', 0, (0, .50, -.17)), ('base', 2, (0, .28, -.20)), ('end', 3, (0, .06, -.16))]
    t = (y-.0)*.9-(z+.2)*(-.25); d = A(0, .24, .02); d /= np.linalg.norm(d); s = (m.U-A(0, .10, -.18))@d; wn = ss(.12, .30, s); wh = ss(.36, .50, s+np.clip(z, 0, 1)*2.2)
    a = np.degrees(np.arctan2(y-.50, z-.13)); j = ss(-2, -16, a)*ss(-.02, .20, z+.35*(.42-y)*(y < .42)); j = np.where((z < .13) & (y > .47), 0, j); j = m.smooth(j[:, None], 40)[:, 0]
    wh = np.maximum(wh, j); W = np.c_[wh*(1-j), j, wn*(1-wh), (1-wn)*(1-wh), 0*x]; return m, m.save(B, m.smooth(W, 10))

def claw():
    m = Mesh('claw'); U = m.U; x, y, z = U.T; idx = [(-.0, .34, .19), (.015, .19, .25), (.04, .09, .265), (.065, 0, .25)]; th = [(.05, .41, .11), (.125, .32, .12), (.165, .21, .125)]
    B = [('hand', -1, (-.06, .50, .09)), ('arm', 0, (-.06, .50, .09)), ('i0', 0, idx[0]), ('i1', 2, idx[1]), ('t0', 0, th[0]), ('t1', 4, th[1]), ('end', 1, (-.02, .97, -.16))]
    di, si = poly(U, idx); dt, st = poly(U, th); lab = np.full(len(U), -1); lab[(y > .45)] = 0; lab[(x < -.05) & (y > .05)] = 0; lab[(di < .035) & (y < .24) & (x > -.03)] = 1; lab[(dt < .05) & (x > .085)] = 2; lab = m.spread(lab); M = m.smooth(m.one(lab, 3), 60); W = np.zeros((len(U), 7)); h = ss(.56, .44, y+(z-.09)*.4); W[:, 1] = M[:, 0]*(1-h); W[:, 0] = M[:, 0]*h
    a = arc(idx)[1]; k = ss(a-.03, a+.03, si); W[:, 2] = M[:, 1]*(1-k); W[:, 3] = M[:, 1]*k; a = arc(th)[1]; k = ss(a-.02, a+.02, st); W[:, 4] = M[:, 2]*(1-k); W[:, 5] = M[:, 2]*k; return m, m.save(B, W)

def cockpit():
    m = Mesh('cockpit'); x, y, z = m.U.T; ax = np.abs(x); lab = np.full(len(x), 0); d = (z > .135+np.clip(.285-ax, 0, 1)*3) & (ax > .262) & (y > .14) & (y < .72); d &= ~((ax < .305) & (z < .172) & (y > .345) & (y < .515)); lab[d & (x > 0)] = 1; lab[d & (x < 0)] = 2; print('  doors', np.bincount(lab))
    b = bytearray(open('models/cockpit.bin', 'rb').read()); nv, ni = np.frombuffer(bytes(b[:8]), 'u4'); I = np.frombuffer(bytes(b[8+nv*32:]), 'u4').reshape(-1, 3); l = lab[m.inv][I]; k = (l == l[:, :1]).all(1); print('  cut', (~k).sum()); open('models/cockpit.bin', 'wb').write(np.array([nv, k.sum()*3], 'u4').tobytes()+bytes(b[8:8+nv*32])+I[k].astype('u4').tobytes()); return m, m.save([('body', -1, (0, .45, 0)), ('doorL', 0, (.262, .43, .128)), ('doorR', 0, (-.262, .43, .128))], m.one(lab, 3))
def helmet():
    m = Mesh('helmet'); U = m.U; x, y, z = U.T; pl = [(0, .74, .08), (0, .90, 0), (0, .92, -.16), (0, .82, -.32), (0, .55, -.39), (0, .20, -.42)]; Q = np.c_[0*x, y, z]; d, s = poly(Q, pl); red = (m.C[:, 0] > 1.5*m.C[:, 2]) & (m.C[:, 0] > 1.6*m.C[:, 1]); lab = np.full(len(x), -1); lab[(y < .70) & (z > -.18)] = 0; lab[(y > .80) | (z < -.24)] = 1; lab[red & (y > .72)] = 1; lab = m.spread(lab); M = m.smooth(m.one(lab, 2), 3); a = arc(pl); w = cutw(s, [a[2], a[3], a[4]], [.09, .09, .10])
    return m, m.save([('shell', -1, (0, .4, .1)), ('p0', 0, pl[0]), ('p1', 1, pl[2]), ('p2', 2, pl[3]), ('p3', 3, pl[4])], np.c_[M[:, 0], M[:, [1]]*w])
if __name__ == '__main__':
    from ortho import draw
    for n in sys.argv[1:]:
        t = time.time(); m, col = globals()[n](); v = {'dragon': ('top', 'sidel', 'front')}.get(n, ('front', 'side')); cv2.imwrite(f'tmp/w_{n}.jpg', np.hstack([draw(n, q, .1, None, 900, col*1.2) for q in v])); print('  %.1f s' % (time.time()-t))
