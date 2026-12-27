# sudden jumps between neighbour frames that are not cuts: python tools/jumps.py dir
import sys, cv2, numpy as np, re; from concurrent.futures import ThreadPoolExecutor
d = sys.argv[1]; cuts = {0}|{round(float(x)*24) for x in re.findall(r"\['\w+', [\d.]+, ([\d.]+)\]", open('src/timeline.js', encoding='utf8').read())}
rd = lambda f: cv2.GaussianBlur(cv2.resize(cv2.imread(f'{d}/f{f:05d}.jpg', 0), (320, 180), interpolation=cv2.INTER_AREA), (0, 0), 1.2).astype('f4')
with ThreadPoolExecutor(6) as ex: F = list(ex.map(rd, range(1704)))
df = np.array([0]+[np.abs(F[i]-F[i-1]).mean() for i in range(1, 1704)])
# local: worst 20x20 block jump versus its neighbours in time
bl = lambda a: a.reshape(9, 20, 16, 20).mean((1, 3)); B = np.array([np.zeros((9, 16))]+[bl(np.abs(F[i]-F[i-1])) for i in range(1, 1704)])
for i in range(3, 1701):
    if any(abs(i-c) <= 2 for c in cuts): continue
    m = np.median(np.r_[df[i-3:i], df[i+1:i+4]]); r = B[i]/(np.maximum(np.max(np.r_[B[i-2:i], B[i+1:i+3]], 0), 1.5)); k = np.unravel_index(r.argmax(), r.shape)
    if df[i] > 2.2*m+.6 or (r.max() > 2.6 and B[i][k] > 5): print(f'{i/24:.2f} f{i} whole {df[i]:.1f} vs {m:.1f}  block {k} {B[i][k]:.1f} x{r.max():.1f}')
