"""Numbers and pictures for the mix:  python audio/check.py [tag] [panel numbers]  -> report, tmp/snd_<tag>_*.png"""
import os, sys, wave, json
os.environ['OMP_NUM_THREADS'] = '2'
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import numpy as np
import synth as Y
from synth import SR, bp, hp
from tl import T, SHOTS, DUR
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
OUT = os.path.join(H, '..', 'tmp'); tag = sys.argv[1] if len(sys.argv) > 1 else 'a'
def rd(p):
    w = wave.open(os.path.join(H, p)); assert (w.getframerate(), w.getnchannels(), w.getsampwidth()) == (48000, 2, 3); b = np.frombuffer(w.readframes(w.getnframes()), np.uint8).reshape(-1, 3); x = np.zeros((len(b), 4), np.uint8); x[:, 1:] = b; return x.view('<i4').reshape(-1, 2) / 2 ** 31
X = dict(mix=rd('knight.wav'), **{n: rd('stems/' + n + '.wav') for n in ('music', 'fx', 'foley', 'ambience')}); mix = X['mix']; L = lambda x: 10 * np.log10(np.maximum((x ** 2).mean(), 1e-14))
print('samples %d (%s)  LUFS %.2f  TP %.2f  DC %.1e  L-R %.2f dB  corr %.2f  mono loss %.2f dB  stem sum error %.1e' % (len(mix), len(mix) == int(DUR * SR), Y.lufs(mix), 20 * np.log10(Y.truepeak(mix).max()), np.abs(mix.mean(0)).max(), L(mix[:, 0]) - L(mix[:, 1]), np.corrcoef(mix.T)[0, 1], L(mix.mean(1)) - (L(mix[:, 0]) + L(mix[:, 1])) / 2, np.abs(sum(X[k] for k in X if k != 'mix') - mix).max()))
m = hp(mix.mean(1), 200, 4); ph = np.stack([m, m], 1); bands = [(25, 90), (90, 250), (250, 700), (700, 2000), (2000, 5000), (5000, 14000)]; M = .4
def mom(x): return -.691 + 10 * np.log10(Y.loud_blocks(x, .4, .05) + 1e-12)
mo = {k: mom(v) for k, v in X.items()}; mo['phone'] = mom(ph)
print('%-8s mean  | loudest .4 s: mix music   fx  foley amb phone |  L-R  corr | bands dB below total %s' % ('shot', bands))
for n, a, b in SHOTS:
    i = slice(int(a * SR), int(b * SR)); y = mix[i]; j = slice(int(a / .05), max(int(a / .05) + 1, int((b - .4) / .05))); F = (np.abs(np.fft.rfft(y, axis=0)) ** 2).sum(1); f = np.fft.rfftfreq(len(y), 1 / SR)
    print('%-8s %5.1f | ' % (n, -.691 + 10 * np.log10(2 * (Y.kweight(y) ** 2).mean() + 1e-12)) + ' '.join('%6.1f' % mo[k][j].max() for k in ('mix', 'music', 'fx', 'foley', 'ambience', 'phone')) + ' | %5.1f %.2f | ' % (L(y[:, 0]) - L(y[:, 1]), np.corrcoef(y.T)[0, 1]) + ' '.join('%5.1f' % (10 * np.log10(F[(f >= lo) & (f < hi)].sum() / F.sum() + 1e-9)) for lo, hi in bands))
def onset(x, t, w=.06):
    m = x.sum(1); best = (-9, 0); m = np.pad(m, (SR, SR)); 
    for lo, hi in ((60, 400), (400, 1500), (1500, 4000), (4000, 9000)):
        y = bp(m[int((t - .2 + 1) * SR):int((t + .3 + 1) * SR)], lo, hi, 1); h = 48; c = np.cumsum(np.r_[0, y ** 2]); k = np.arange(480, len(y) - 480, h); pre = (c[k] - c[k - 480]) + 1e-10; post = (c[k + 192] - c[k]) * 2.5 + 1e-10; g = 10 * np.log10(post / pre) + np.minimum(0, 10 * np.log10(post / post.max()) + 14); tt = k / SR - .2; q = np.where(np.abs(tt) < w, g, -99); j = int(np.argmax(q))
        if q[j] > best[0]: best = (q[j], tt[j])
    return best
cues = json.load(open(os.path.join(H, 'cues.json'))); soft = ('breath', 'whoosh', 'purr', 'inhales', 'shadow', 'murmur', 'swing', 'hm?', 'hydraulic', 'pours', 'turns', 'plume', 'opens it', 'pupil opens', 'peeks', 'slips', 'squeaks', 'creaks', 'servo', 'sags', 'helmet resonates', 'dragged', 'fire on', 'coins rattle'); E = X['fx'] + X['foley'] + X['ambience']; bad = 0
for t, n, at in cues:
    if any(s in n for s in soft) or t < .1: continue
    r, q = onset(E, t), onset(mix, t); fl = '' if abs(r[1]) <= .02 else '  <-- effect off'; bad += bool(fl)
    if fl or '-v' in sys.argv: print('  %6.2f %-28s effects %+4.0f ms (%4.1f dB)   mix %+4.0f ms (%4.1f dB)%s' % (t, n, r[1] * 1e3, r[0], q[1] * 1e3, q[0], fl))
slow_ = [(t, n, a) for t, n, a in cues if a > 20]; print('own attack time of every placed sound (dry): %d of %d speak within 20 ms; the slow ones: %s' % (len(cues) - len(slow_), len(cues), slow_)); print('hard events in the full mix (masking counts), off by more than 20 ms: %d' % bad)
def peak_at(x, a, b, lo, hi): y = bp(x[int(a * SR):int(b * SR)].sum(1), lo, hi, 1); e = np.convolve(y ** 2, np.hanning(2400), 'same'); return a + e.argmax() / SR
print('tail whoosh peak %.3f (TAILHIT %.2f)' % (peak_at(X['fx'], 11.7, 13., 250, 1200), T['TAILHIT']))
for n, x in X.items():
    d = np.abs(np.diff(x, 2, axis=0)).max(1); loc = Y.uniform_filter1d(d, 960) + 2e-5; k = np.flatnonzero(d / loc > 32); k = k[np.r_[True, np.diff(k) > 2400]] if len(k) else k; print('isolated jumps', n, len(k), np.round(k[:14] / SR, 3))
print('quiet comedy on a phone (loudest .1 s, 200 Hz high-passed mono): ' + '  '.join('%s %.0f' % (n, max(-.691 + 10 * np.log10(Y.loud_blocks(ph[int(t * SR):int((t + .35) * SR)], .1, .02) + 1e-12))) for n, t in (('visor', 5.75), ('tick', 16.35), ('stinger', 17.2), ('legs', 26.7), ('squeak', 33.), ('blink', 36.), ('lever', 36.62), ('box', 37.), ('hm', 40.3), ('look', 47.6), ('spoon', 60.8), ('spoon end', 61.9), ('last clink', 70.42))))
def spec(ax, x, a, b, fmax=14000):
    y = x[int(a * SR):int(b * SR)].sum(1) / 2; ax.specgram(y + 1e-9, NFFT=2048, Fs=SR, noverlap=1536, cmap='magma', vmin=-140, vmax=-45, xextent=(a, b)); ax.set_yscale('symlog', linthresh=200, linscale=.3); ax.set_ylim(30, fmax); ax.set_yticks([50, 100, 200, 400, 800, 1600, 3200, 6400, 12800]); ax.set_yticklabels(['50', '100', '200', '400', '800', '1.6k', '3.2k', '6.4k', '12.8k'], fontsize=6)
fig, ax = plt.subplots(5, 1, figsize=(24, 17))
for a, (n, x) in zip(ax, X.items()): spec(a, x, 0, DUR); a.set_ylabel(n); a.set_xticks(range(0, 72)); a.tick_params(axis='x', labelsize=6); [a.axvline(t, color='w', lw=.4, alpha=.5) for _, t, _ in SHOTS]
plt.tight_layout(); plt.savefig(os.path.join(OUT, 'snd_%s_all.png' % tag), dpi=75); plt.close()
fig, ax = plt.subplots(1, 1, figsize=(24, 7))
for (n, z), c in zip(mo.items(), ('k', 'b', 'r', 'g', '.7', 'orange')): ax.plot(np.arange(len(z)) * .05 + .2, z, c, lw=1.8 if n == 'mix' else 1, label=n)
ax.set_ylim(-60, -5); ax.set_xticks(range(0, 72)); ax.grid(alpha=.3); ax.legend(); [ax.axvline(t, color='k', lw=.4) or ax.text(t, -7, n, fontsize=7) for n, t, _ in SHOTS]; plt.tight_layout(); plt.savefig(os.path.join(OUT, 'snd_%s_loud.png' % tag), dpi=70); plt.close()
P = ((0, 9), (8.5, 18), (17.5, 27), (26, 36), (35, 44.5), (44, 54.5), (53.5, 63), (62, 71))
for i, (a, b) in enumerate(P):
    if len(sys.argv) > 2 and str(i) in sys.argv[2]:
        fig, ax = plt.subplots(2, 1, figsize=(20, 12)); spec(ax[0], X['music'], a, b); spec(ax[1], E, a, b); [x.set_xticks(np.arange(a, b + .1, .5)) for x in ax]; [x.axvline(t, color='c', lw=.4) for x in ax for v in T.values() for t in np.atleast_1d(v) if a < t < b]; plt.tight_layout(); plt.savefig(os.path.join(OUT, 'snd_%s_%d.png' % (tag, i)), dpi=75); plt.close()
