# contact sheet: python tools/sheet.py out.jpg cols t1,t2,.. [w h n q]   (renders in one page, one after another)
import sys, subprocess, os, glob, cv2, numpy as np
out, cols, ts = sys.argv[1], int(sys.argv[2]), sys.argv[3]; w, h, n = (sys.argv[4:7]+['640', '360', '10'][len(sys.argv[4:7]):]); q = sys.argv[7] if len(sys.argv) > 7 else ''
base = out[:-4]+'_f'; [os.remove(f) for f in glob.glob(base+'*.jpg')]
r = subprocess.run([sys.executable, 'tools/shot.py', 'film', ts, base, w, h, n, q], capture_output=True, text=True, encoding='utf8', errors='replace'); print('\n'.join(l[:400] for l in (r.stdout+r.stderr).splitlines() if '.jpg' not in l)[:3500])
fs = sorted(glob.glob(base+'*.jpg'), key=lambda f: int(f[len(base):-4])); T = [float(x) for x in ts.split(',')]; im = [cv2.imread(f) for f in fs]
for i, m in enumerate(im): cv2.putText(m, f'{T[i]:.2f}', (6, 20), 0, .6, (0, 255, 255), 2)
while len(im) % cols: im.append(np.zeros_like(im[0]))
cv2.imwrite(out, np.vstack([np.hstack(im[i:i+cols]) for i in range(0, len(im), cols)]), [1, 88]); print(out, len(fs))
