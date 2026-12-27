"""THE KNIGHT, soundtrack.   python audio/mix.py   -> audio/knight.wav (48 kHz, 24 bit, stereo, exactly 71 s) and audio/stems/*.wav
Every cue and scene is rendered once and kept in audio/cache until its code or src/timeline.js changes. 4 worker processes, below normal priority."""
import os, sys, time, hashlib, pickle, inspect, json, wave
for k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMBA_NUM_THREADS'): os.environ[k] = '1'
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
LUFS, CEIL = -17., -1.6
STEMS = dict(music=0., fx=0., foley=0., ambience=0.)     # faders, dB

def low():
    if os.name == 'nt': import ctypes; k = ctypes.windll.kernel32; k.GetCurrentProcess.restype = ctypes.c_void_p; k.SetPriorityClass(ctypes.c_void_p(k.GetCurrentProcess()), 0x4000)
def src(*n): return b''.join(open(os.path.join(HERE, x), 'rb').read() for x in n)
def job(a):
    kind, name = a; import foley, score, tl; t0 = time.time()
    if kind == 'mus': c = [x for x in score.cues() if x.name == name][0]; core = inspect.getsource(score); k = repr((c.L and [(l[:6], l[7], None if l[6] is None else np.round(l[6](np.arange(0, 71, .1)), 4).tolist()) for l in c.L], c.H, c.target, c.cut, c.after, score.CH)).encode() + core[core.index('# ------------------------------------------------------------------ performance'):].encode() + src('synth.py', 'inst.py')
    else: fn = foley.SCENES[name]; k = (inspect.getsource(fn[0]) + inspect.getsource(foley.Pad) + inspect.getsource(foley.steps) + inspect.getsource(foley.crunch) + inspect.getsource(foley.blink) + repr((fn[1:], tl.T, tl.SHOTS))).encode() + src('snd.py', 'ud_lib.py', 'synth.py')
    p = os.path.join(HERE, 'cache', kind + '_' + name + '_' + hashlib.sha1(k).hexdigest()[:14] + '.pkl')
    if os.path.exists(p): return a, p, 0.
    r = (score if kind == 'mus' else foley).render(name)
    with open(p + str(os.getpid()), 'wb') as f: pickle.dump(r, f)
    os.replace(p + str(os.getpid()), p); return a, p, time.time() - t0
def write(p, x):
    r = np.random.default_rng(1); q = np.clip(np.round(x * 8388607 + r.uniform(-.5, .5, x.shape) + r.uniform(-.5, .5, x.shape)), -8388608, 8388607); q[x == 0] = 0; b = q.astype('<i4').reshape(-1, 1).view(np.uint8).reshape(-1, 4)[:, :3].tobytes()
    with wave.open(p, 'wb') as w: w.setnchannels(2); w.setsampwidth(3); w.setframerate(48000); w.writeframes(b)
def main():
    from concurrent.futures import ProcessPoolExecutor
    import synth as Y, score, foley; from synth import SR, db, sstep, hp, conv; from tl import DUR, SH
    T0 = time.time(); low(); os.makedirs(os.path.join(HERE, 'cache'), exist_ok=True); os.makedirs(os.path.join(HERE, 'stems'), exist_ok=True); N = int(round(DUR * SR)); tt = np.arange(N) / SR
    jobs = [('fx', n) for n in foley.SCENES] + [('mus', c.name) for c in score.cues()]
    with ProcessPoolExecutor(4, initializer=low) as ex: res = list(ex.map(job, jobs))
    print('parts %.1fs, new: %s' % (time.time() - T0, ' '.join('%s %.0fs' % (a[1], s) for a, _, s in res if s)))
    B = {k: np.zeros((N, 2)) for k in ('music', 'fx', 'fol', 'amb', 'fx_w', 'fol_w', 'amb_w')}; cues = []; keep = set()
    def add(b, x, t): i = int(round(t * SR)); m = min(len(x), N - i); b[i:i + m] += x[:m] if m > 0 else 0
    for (kind, name), p, _ in res:
        keep.add(os.path.basename(p)); os.utime(p); r = pickle.load(open(p, 'rb'))
        if kind == 'mus':
            add(B['music'], r[1], r[0])
            if '-v' in sys.argv: print('  music %-8s %3d notes  ' % (name, r[3]) + '  '.join('%s %.1f' % q for q in r[2].items()))
        else:
            for k, v in r[1].items(): add(B[k], v, r[0])
            cues += r[2]
            if '-v' in sys.argv and r[3]: print('  peak-capped in %s: %s' % (name, r[3]))
    tm = [('load', time.time() - T0)]
    # ---- the cave: early reflections close to the camera, 3 s of tail from the hall
    E, tail = Y.room((44, 70, 24), (0, 8), rt=(3.3, 2.9, 1.25), seedv=21, tail=1., pre=.028, er=.8, air=8000); E2, _ = Y.room((9, 13, 6), (0, 2.5), rt=(.5, .5, .4), seedv=22, er=.42); E2 = E2[:int(.07 * SR)]; hall = E + tail; st = {'music': B['music']}
    for k, n in (('fx', 'fx'), ('fol', 'foley'), ('amb', 'ambience')): st[n] = B[k] + (conv(B[k], E2) * .8 if k != 'amb' else 0) + conv(B[k + '_w'], hall)
    tm.append(('cave', time.time() - T0)); e = SH['pov'][1]; black = 1 - .93 * sstep(tt, e, e + .07) * (1 - sstep(tt, e + .19, e + .2))         # the picture goes black: so does the sound, except a breath of the cave
    st['fx'] *= black[:, None]; st['foley'] *= black[:, None]; st['ambience'] *= (1 - sstep(tt, e - .02, e + .05))[:, None]
    end = sstep(tt, 0, .0012) * (1 - sstep(tt, DUR - .36, DUR - .004)); st = {k: hp(st[k], 25) * end[:, None] * db(STEMS[k]) for k in STEMS}
    mix = sum(st.values()); g = db(LUFS - Y.lufs(mix)); tp = Y.truepeak(mix)
    for _ in range(6):
        y, gr = Y.limiter(mix * g, CEIL, tp=tp * g); d = LUFS - Y.lufs(y)
        if abs(d) < .02: break
        g *= db(d)
    pk = Y.truepeak(y).max(); y = y * min(1, db(CEIL) / pk); q = -20 * np.log10(np.maximum(gr, 1e-6)); sec = [q[i * SR:(i + 1) * SR].max() for i in range(int(DUR))]
    print('LUFS %.2f  TP %.2f  gain %.1f dB  limiter: ' % (Y.lufs(y), min(CEIL, 20 * np.log10(pk)), 20 * np.log10(g)) + ' '.join('%ds %.1f' % (i, x) for i, x in enumerate(sec) if x > .8))
    tm.append(('master', time.time() - T0))
    for k, x in st.items(): write(os.path.join(HERE, 'stems', k + '.wav'), x * g * gr[:, None])
    write(os.path.join(HERE, 'knight.wav'), y); json.dump(sorted(cues), open(os.path.join(HERE, 'cues.json'), 'w'), indent=0)
    for f in os.listdir(os.path.join(HERE, 'cache')):
        if f not in keep: os.remove(os.path.join(HERE, 'cache', f))
    print('steps: '+' '.join('%s %.0fs' % x for x in tm)); print('total %.1fs' % (time.time() - T0))
if __name__ == '__main__': main()
