"""numbers for the finished frames: missing, dark, frozen, sudden jumps that are not cuts.  python tools/qa.py frames/final [every]"""
import sys, os, re, math, warnings, numpy as np; warnings.filterwarnings("ignore"); from multiprocessing import Pool; from PIL import Image
def one(f):
    if not os.path.exists(f): return None
    im = Image.open(f); im.draft('RGB', (480, 270)); return np.asarray(im.convert('L').resize((160, 90))).astype('f4')
if __name__ == '__main__':
    D = sys.argv[1]; tl = open('src/timeline.js', encoding='utf8').read(); N = round(float(re.search(r"DUR = ([\d.]+)", tl)[1]) * 24); fs = [f'{D}/f{i:05d}.jpg' for i in range(N)]
    with Pool(6) as p: A = p.map(one, fs, chunksize=16)
    cuts = {0, *[math.ceil(float(x) * 24 - 1e-6) for x in re.findall(r'(\d+\.?\d*)', re.sub(r'//.*', '', tl))]}; miss = [i for i, a in enumerate(A) if a is None]; print('missing', len(miss), miss[:10])
    m = np.array([a.mean() if a is not None else np.nan for a in A]); d = np.array([np.nan] + [np.abs(A[i] - A[i - 1]).mean() if A[i] is not None and A[i - 1] is not None else np.nan for i in range(1, N)])
    print('dark', [i for i in range(N) if m[i] < 25]); print('frozen', [i for i in range(N) if d[i] < .02]); med = [np.nanmedian(d[max(0, i - 6):i + 7]) for i in range(N)]
    print('jumps', [(i, round(i / 24, 2), round(float(d[i]), 1)) for i in range(N) if d[i] > 4 * med[i] + 3 and i not in cuts]); j = np.abs(np.diff(m)); print('flicker', [(i + 1, round(float(j[i]), 1)) for i in range(N - 1) if j[i] > 6 and i + 1 not in cuts])
