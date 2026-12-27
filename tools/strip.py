# frames of a folder in a sheet: python tools/strip.py dir out.jpg cols f0 f1 step [scale]
import sys, cv2, numpy as np; d, out, c, a, b, s = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:7]); k = float(sys.argv[7]) if len(sys.argv) > 7 else .5; L = []
for f in range(a, b, s):
    m = cv2.imread(f'{d}/f{f:05d}.jpg')
    if m is None: continue
    m = cv2.resize(m, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); cv2.putText(m, f'{f/24:.2f}', (4, 14), 0, .42, (0, 255, 255), 1); L.append(m)
while len(L) % c: L.append(L[0]*0)
cv2.imwrite(out, np.vstack([np.hstack(L[i:i+c]) for i in range(0, len(L), c)]), [1, 88])
