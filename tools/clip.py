# who is inside whom: python tools/clip.py step [t0 t1]   depth in cm by nearest surface point + its normal
import sys, json, os, time, numpy as np; from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, 'tools'); import shot; from playwright.sync_api import sync_playwright; from scipy.spatial import cKDTree
step = float(sys.argv[1]); t0 = float(sys.argv[2]) if len(sys.argv) > 2 else .02; t1 = float(sys.argv[3]) if len(sys.argv) > 3 else 67.4
SKIP = {frozenset(p) for p in [('knight', 'helmet'), ('dragon', 'head'), ('dragon', 'clawL'), ('dragon', 'clawR'), ('dragon', 'cockpit'), ('box', 'shield')]}
def one(D):
    r = []; O = {k: np.array(v, 'f4').reshape(-1, 6) for k, v in D['out'].items() if len(v)}; T = {}; K = list(O)
    for i, a in enumerate(K):
        for b in K[i+1:]:
            if frozenset((a, b)) in SKIP: continue
            A, B = O[a], O[b]; lo = np.maximum(A[:, :3].min(0), B[:, :3].min(0))-.02; hi = np.minimum(A[:, :3].max(0), B[:, :3].max(0))+.02
            if (lo > hi).any(): continue
            for x, y, nx, ny in ((A, B, a, b), (B, A, b, a)):
                k = ((x[:, :3] > lo) & (x[:, :3] < hi)).all(1)
                if not k.any(): continue
                if ny not in T: T[ny] = cKDTree(O[ny][:, :3])
                P = x[k, :3]; d, j = T[ny].query(P, k=4, workers=1); v = P[:, None]-O[ny][j, :3]; s = (v*O[ny][j, 3:]).sum(2); ins = (s < -.004).all(1) & (d[:, 0] < .35); dep = np.where(ins, -s.max(1), 0)
                if ins.sum() > 3 and dep.max() > .03: q = dep.argmax(); r.append((nx, ny, round(float(dep.max())*100, 1), int(ins.sum()), [round(float(c), 2) for c in P[q]]))
    g = [(k, round(v[0]*100, 1), [round(c, 2) for c in v[1]]) for k, v in D['gr'].items() if v[0] < -.10 and k not in ('dragon',)]; return D['shot'], r, g
with sync_playwright() as p:
    port = shot.serve(); b = p.chromium.launch_persistent_context(f'tmp/chrome/clip{int(t0)}', channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); pg = b.new_page(); pg.on('pageerror', lambda e: print(e)); pg.goto(f'http://127.0.0.1:{port}/page.html?film=film&no=cave,gold,fx&nowarm=1'); pg.wait_for_function('window.READY||window.FAIL', timeout=60000)
    if pg.evaluate('window.FAIL||""'): print(pg.evaluate('window.FAIL')); sys.exit()
    ts = np.arange(t0, t1, step); fu = []
    with ThreadPoolExecutor(5) as ex:
        for t in ts: fu.append((t, ex.submit(one, json.loads(pg.evaluate('t=>JSON.stringify(film.cloud(t,3500))', float(t))))))
        for t, f in fu:
            s, r, g = f.result()
            if r or g: print(f'{t:.2f} {s:7}', '; '.join(f'{a}>{b} {d}cm x{n} @{c}' for a, b, d, n, c in r), ' GROUND ' + str(g) if g else '')
    b.close()
