# measured drawings of a prepped mesh: python tools/ortho.py name out.jpg view[,view] [step]   view: front side top back ; optional crop x0:x1:y0:y1:z0:z1 as 5th arg
import sys, numpy as np, cv2
def load(name):
    b = open(f'models/{name}.bin', 'rb').read(); nv, ni = np.frombuffer(b, 'u4', 2); o = 8
    P = np.frombuffer(b, 'f4', nv*3, o).reshape(-1, 3); o += nv*12; N = np.frombuffer(b, 'f4', nv*3, o).reshape(-1, 3); o += nv*12; UV = np.frombuffer(b, 'f4', nv*2, o).reshape(-1, 2); o += nv*8; I = np.frombuffer(b, 'u4', ni, o).reshape(-1, 3); return P, N, UV, I
def draw(name, view, step, crop=None, S=1000, col=None):
    P, N, UV, I = load(name); im = cv2.imread(f'models/{name}_c.jpg'); h, w = im.shape[:2]
    C = im[np.clip((UV[:, 1] % 1*h).astype(int), 0, h-1), np.clip((UV[:, 0] % 1*w).astype(int), 0, w-1)].astype(float) if col is None else col
    if crop: k = np.all([(P[:, i] >= crop[2*i]) & (P[:, i] <= crop[2*i+1]) for i in range(3)], 0); P, N, C = P[k], N[k], C[k]
    ax = {'front': (0, 1, 2, 1, 1), 'back': (0, 1, 2, -1, -1), 'side': (2, 1, 0, 1, 1), 'sidel': (2, 1, 0, -1, -1), 'top': (0, 2, 1, 1, 1)}[view]; u, v, d, su, sd = ax
    if view == 'side': su = -1   # seen from +x: z grows to the left
    if view == 'sidel': su = 1
    a, b, z = P[:, u]*su, P[:, v]*(1 if view != 'top' else -1), P[:, d]*sd
    r = max(np.ptp(a), np.ptp(b))*1.04; ca, cb = (a.max()+a.min())/2, (b.max()+b.min())/2; X = ((a-ca)/r+.5)*S; Y = (.5-(b-cb)/r)*S
    sh = np.clip(.35+.75*np.clip(N[:, d]*sd, 0, 1), 0, 1.2); o = np.argsort(z); img = np.full((S, S, 3), 40, np.uint8); c = np.clip((C*.75+60)*sh[:, None], 0, 255).astype(np.uint8)[o]
    for dx in (0, 1):
        for dy in (0, 1): img[np.clip(Y[o].astype(int)+dy, 0, S-1), np.clip(X[o].astype(int)+dx, 0, S-1)] = c
    n = 'xyz'
    for k in np.arange(np.floor((ca-r/2)/step)*step, ca+r/2, step):
        x = int(((k-ca)/r+.5)*S)
        if 0 <= x < S: cv2.line(img, (x, 0), (x, S), (0, 200, 255) if abs(k) < 1e-6 else (120, 120, 120), 1); cv2.putText(img, f'{k*su:.2f}'.replace('0.', '.'), (x+2, 12), 0, .4, (255, 255, 0), 1)
    for k in np.arange(np.floor((cb-r/2)/step)*step, cb+r/2, step):
        y = int((.5-(k-cb)/r)*S)
        if 0 <= y < S: cv2.line(img, (0, y), (S, y), (0, 200, 255) if abs(k) < 1e-6 else (120, 120, 120), 1); cv2.putText(img, f'{k*(1 if view != "top" else -1):.2f}'.replace('0.', '.'), (2, y-3), 0, .4, (0, 255, 0), 1)
    cv2.putText(img, f'{name} {view} hor={n[u]} ver={n[v]}', (300, S-10), 0, .6, (255, 255, 255), 1); return img
if __name__ == '__main__':
    n, out, vs = sys.argv[1:4]; step = float(sys.argv[4]) if len(sys.argv) > 4 else .1; cr = [float(x) for x in sys.argv[5].split(':')] if len(sys.argv) > 5 else None
    cv2.imwrite(out, np.hstack([draw(n, v, step, cr) for v in vs.split(',')]))
