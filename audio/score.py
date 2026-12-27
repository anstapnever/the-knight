"""Music of THE KNIGHT. One tune in many costumes: gold theme on glass (6.4 s) = danger horns = heroic climb = music box = canon = waltz.
   head: 3 5 | 8 7 | 6 4 | 5 #4 5      F# A | D C# | B G | A G# A   (long-short, three in a bar)
Every cue has its own beat <-> film time anchors, so the accents sit on the picture. cut = (time, fade, how fast the hall is choked)."""
import re, math
import numpy as np
from tl import T, SH
import synth as Y, inst as I
from synth import SR, db, seed, fade, sstep, hp, lp, conv
from snd import level, add

PC = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
def midi(s): m = re.match(r'([A-G])([#b]?)(-?\d)', s); return PC[m[1]] + {'#': 1, 'b': -1, '': 0}[m[2]] + 12 * (int(m[3]) + 1)
def seq(b, s, v=.7, art='', leg=1., cres=0., tr=0):
    """'C5/1 G4/1.5~s r/.5' = note/beats~articulation"""
    out = []; w = s.split(); b0 = b; tot = sum(float(x.split('/')[1].split('~')[0]) for x in w)
    for x in w:
        x, a = (x.split('~') + [art])[:2]; n, d = x.split('/'); d = float(d)
        if n != 'r': out.append((b, d * leg, midi(n) + tr, v * (1 + cres * (b - b0) / tot), a))
        b += d
    return out
LEAD = dict(violins=.026, violas=.028, celli=.028, basses=.03, solo=.02, horn=.018, acc=.02, flute=.012, clar=.008, bsn=.007, oo=.05, ah=.03, tbn=.013, tpt=.010, oca=.010)
VN, VA, VC, CB = dict(players=9, width=.42, pan=-.34), dict(players=6, width=.3, pan=.16), dict(players=5, width=.28, pan=.36), dict(players=3, width=.2, pan=.42)
# channel: gain dB, place on the stage (x, y m), hall send dB, low cut Hz
CH = dict(vln=(-13.5, (-4, 4), -7, 170), low=(-14.5, (3, 5), -8, 42), wind=(-15., (-.5, 6), -7, 60), horn=(-15., (-3, 9), -3, 70), brass=(-15.5, (3.5, 9), -4, 45), choir=(-15., (0, 11), 0, 70), acc=(-17.5, (2.5, 3.5), -8, 120),
          pizz=(4.5, (1, 3.5), -8, 40), harp=(-4.5, (-3.5, 6), -5, 60), keys=(-8., (-2, 5), -4, 200), box=(-9., (-.4, 2), -11, 160), glass=(-11., (0, 5), 0, 200), perc=(-9.5, (1, 8), -6, 32))
DEF = dict(pizz='pizz', harp='harp', celesta='keys', glock='keys', xylo='keys', mbox='box')
class Cue:
    def __init__(s, name, anchors, target, cut=None, after=2.6): s.name, s.b, s.t, s.target, s.cut, s.after = name, [a for a, _ in anchors], [t for _, t in anchors], target, cut, after; s.L, s.H = [], []
    def B(s, b):
        k = 1 if b < s.b[0] else -1 if b > s.b[-1] else 0
        if k == 1: return s.t[0] + (b - s.b[0]) * (s.t[1] - s.t[0]) / (s.b[1] - s.b[0])
        if k == -1: return s.t[-1] + (b - s.b[-1]) * (s.t[-1] - s.t[-2]) / (s.b[-1] - s.b[-2])
        return float(np.interp(b, s.b, s.t))
    def line(s, ch, inst, notes, players=1, width=.4, pan=0., dyn=None, key=0, hum=.003):
        r = seed('hum', s.name, ch, inst, key, notes[0][0]); nt = []; dy = None
        for b, d, m, v, a in notes: t = s.B(b) + (r.normal(0, hum) if b % 3 else 0) - (LEAD[inst] if 's' not in a else 0); nt.append((max(t, .0), max(.045, s.B(b + d) - s.B(b)), m, float(np.clip(v * r.uniform(.95, 1.05), 0, 1.15)), a))
        if dyn: x = [s.B(b) for b, _ in dyn]; y = [g for _, g in dyn]; dy = lambda t: np.interp(t, x, y)
        s.L.append((ch, inst, nt, players, width, pan, dy, key))
    def chord(s, ch, inst, b, d, ms, v, players=1, width=.4, pan=0., dyn=None, art=''):
        w = ms.split()
        for i, m in enumerate(w): s.line(ch, inst, [(b, d, midi(m), v, art)], players, width, pan + .10 * (i - (len(w) - 1) / 2), dyn, (b, i))
    def hit(s, kind, b, m=60, v=.6, pan=0., hum=.002, d=None): m = midi(m) if isinstance(m, str) else m; t = s.B(b) + (seed('hh', s.name, kind, b, m).normal(0, hum) if b % 1 else 0); s.H.append((DEF.get(kind, 'glass' if kind == 'glass' else 'perc'), kind, max(0, t), m, v, pan, d))
    def hits(s, kind, b, q, v=.6, pan=0., cres=0., tr=0):
        for b_, d, m, v_, a in seq(b, q, v, cres=cres, tr=tr): s.hit(kind, b_, m, v_, pan, d=s.B(b_ + d) - s.B(b_))
    def swell(s, b0, b1, v): s.H.append(('perc', 'swell', s.B(b0), 5, v, 0, s.B(b1) - s.B(b0)))
    def vn(s, n, **k): s.line('vln', 'violins', n, **{**VN, **k})
    def va(s, n, **k): s.line('low', 'violas', n, **{**VA, **k})
    def vc(s, n, **k): s.line('low', 'celli', n, **{**VC, **k})
    def cb(s, n, **k): s.line('low', 'basses', n, **{**CB, **k})
def rep(b, step, notes, v, art='s', tr=0, acc=3):
    """a running figure, one note per step, every acc-th one stronger"""
    return [(b + i * step, step * .8, midi(m) + tr, v * (1.18 if i % acc == 0 else .86), art) for i, m in enumerate(notes.split())]

# ------------------------------------------------------------------ cues
def danger(name, an, target, cut, big=False):
    c = Cue(name, an, target, cut); n = an[-1][0]
    fig = 'D3 D3 Eb3 D3 D3 F3 D3 D3 Ab3 D3 D3 F3 Eb3 Eb3 A3 Eb3 Eb3 F3 D3 D3'
    f = ' '.join(fig.split()[:int(n * 2)]); c.vc(rep(0, .5, f, .95)); c.va(rep(0, .5, f, .85), key=1); c.cb(rep(0, .5, f, .95, tr=-12))
    c.line('horn', 'horn', seq(0, 'F4/2 A4/1 D5/2 C#5/1 Bb4/2 G4/1', 1.05), 4, .16, -.25); c.line('brass', 'tpt', seq(3, 'D5/2 C#5/1 Bb4/2 G4/1', .8), 2, .1, .15)
    for b, d, q in ((0, 2.7, 'D2 A2 D3'), (3, 2.7, 'Eb2 Bb2 Eb3 A3'), (6, 2.8, 'D2 Ab2 D3 F3')): c.chord('brass', 'tbn', b, d, q, 1.05, 2, .2, .2, ((b, 1.05), (b + .5, .7), (b + d, 1.)))
    for b, v in ((0, 1.), (1.5, .55), (2, .6), (3, 1.), (4.5, .55), (5, .65), (6, 1.), (7, .6), (7.5, .7), (8, .85), (8.5, .8), (9, .9)):
        if b < n - .3: c.hit('taiko', b, 60, v, -.12 if b % 2 else .1)
    c.hit('timp', 0, 'D2', 1.); c.hit('timp', 3, 'Eb2', .9); c.hit('timp', 6, 'D2', .9)
    c.vn([(0, n - .3, midi('D5'), .55, 't')], dyn=((0, .5), (n, 1.))); c.vn([(0, 3, midi('Eb5'), .5, 't'), (3, n - 3.3, midi('F#5'), .5, 't')], key=1, dyn=((0, .5), (n, 1.)))
    if big: c.chord('choir', 'ah', 3, n - 3, 'D3 A3 D4 F4 Ab4', .72, 5, .6); c.swell(0, 3, .7); c.hit('gong', 3, 60, .9)
    else: c.hit('gong', 0, 60, .6)
    return c
def awe():
    a = 2.6; c = Cue('awe', ((0, 0), (1, 1)), -19.5, (T['DROP'] + .02, .30, .5)); w = SH['wide'][0]
    c.chord('choir', 'oo', 3.05, 1.75, 'D3 A3', .85, 6, .7, 0, ((3., .2), (3.9, 1.), (4.9, .55))); c.chord('choir', 'oo', 3.4, 1.4, 'D4 F4', .65, 5, .7, 0, ((3.4, .2), (4.1, 1.), (4.9, .5)))
    c.chord('choir', 'oo', 4.75, 1.65, 'Bb2 F3 D4 E4', .62, 5, .7, 0, ((4.7, .7), (5.6, .7), (6.4, 1.))); c.hit('taiko', T['HEADOUT'], 60, .5); c.cb([(3.05, 1.7, midi('D2'), .35, '')])
    for t, m in ((T['PEEK'], 'D3'), (T['PEEK'] + .27, 'F3'), (T['PEEK'] + .54, 'E3')): c.hit('pizz', t, m, .62, .1)
    c.chord('choir', 'oo', w, 2.4, 'D3 A3 E4 F#4 A4', .72, 6, .75, 0, ((w, .5), (w + .9, 1.), (w + 2.5, .8))); c.cb([(w, 2.4, midi('D2'), .5, '')]); c.vc([(w, 2.4, midi('A2'), .45, '')])
    for i, m in enumerate('A5 F#5 E5'.split()): c.vn([(w, 2.4, midi(m), .24, 't')], key=i)
    for i, m in enumerate('D3 A3 D4 E4 F#4 A4 D5 E5 F#5 A5'.split()): c.hit('harp', w - .02 + i * .055, m, .36 + .02 * i)
    for t, d, m in ((w + .12, .62, 'F#5'), (w + .72, .30, 'A5'), (w + 1.02, .62, 'D6'), (w + 1.62, .28, 'C#6'), (w + 1.90, .55, 'B5')): c.hit('glass', t - .05, m, .95, 0, d=d); c.hit('celesta', t, m, .55); c.hit('celesta', t, midi(m) - 12, .3)
    return c
def womp():
    c = Cue('womp', ((0, 9.86), (1, 10.02)), -23, None, 1.); c.line('wind', 'bsn', [(0, .9, midi('D3'), .6, ''), (1, .9, midi('Db3'), .6, ''), (2, 1.6, midi('C3'), .62, 'p')], pan=.05, hum=0); c.hit('pizz', 2, 'C2', .5); return c
def run():
    c = Cue('run', ((0, T['RUN2']), (6, T['TAILHIT']), (9, T['UP2']), (15, T['CLANG'])), -12.4, (T['CLANG'] - .004, .010, .10), .6)
    A = 'D3 D3 A3 D3 F3 D3 D3 D3 Bb3 D3 A3 F3'; c.vc(rep(0, .5, A, .9)); c.va(rep(0, .5, A, .75, tr=12), key=1); c.cb(rep(0, 1, 'D2 D2 D2 Bb1 Bb1 A1', .9)); Bq = 'Eb3 Eb3 Bb3 Eb3 G3 Eb3 C3 C3 G3 C3 A3 C#4'; c.vc(rep(9, .5, Bq, 1.)); c.va(rep(9, .5, Bq, .9, tr=12), key=1); c.cb(rep(9, 1, 'Eb2 Eb2 Eb2 C2 C2 A1', 1.))
    c.line('horn', 'horn', seq(0, 'F4/2 A4/1 D5/2 C5/1 Bb4/.6', .95), 4, .16, -.25); c.line('horn', 'horn', seq(9, 'G4/2 Bb4/1 Eb5/2 E5/.96', 1.05), 4, .16, -.25, key=1); c.line('brass', 'tpt', seq(9, 'G4/2 Bb4/1 Eb5/2 E5/.96', .95), 2, .1, .15)
    for b, d, q in ((0, .5, 'D3 A3'), (3, .5, 'Bb2 F3'), (6, .6, 'D3 F3 Ab3 B3'), (9, .5, 'Eb3 Bb3'), (12, .5, 'C3 G3'), (14, .96, 'A2 E3 G3 C#4')): c.chord('brass', 'tbn', b, d, q, 1., 2, .2, .2)
    for bar in range(5):
        b = bar * 3
        if bar == 2: P = ((0, 1.), (1.5, .5), (2, .6), (2.5, .7))
        else: P = ((0, 1.), (1, .5), (1.5, .75), (2, .5), (2.5, .6))
        for q, v in P: c.hit('taiko', b + q, 60, v * (.9 + .03 * bar), .12 if q % 1 else -.1)
        for q in range(6): c.hit('tek' if q in (1, 4) else 'rim', b + q * .5, 60, (.5 if q % 3 == 0 else .3), .3)
    c.hit('timp', 0, 'D2', .8); c.hit('timp', 6, 'D2', .9); c.hit('timp', 9, 'Eb2', .9)
    for i in range(8): c.hit('timp', 13 + i * .25, 'A2', .4 + .06 * i)
    c.swell(11, 15, .7); c.vn(seq(9, 'G5/2 Bb5/1 Eb6/2 E6/.96', .75, 't')); return c
def stinger():
    c = Cue('stinger', ((0, T['PUPIL']), (1, T['PUPIL'] + .2)), -22, None, .8); [c.hit('pizz', 0, m, .75) for m in ('D2', 'A2', 'Eb3')]; c.hit('timp', 0, 'D2', .3); c.line('brass', 'tbn', [(0, .5, midi('Eb3'), .3, '')], 1); c.hit('pizz', 1, 'D3', .4); return c
def climb():
    c = Cue('climb', ((0, T['CLIMB']), (6, T['SLIDE']), (12, T['SLIDE2']), (18, SH['climb2'][1])), -10.8, (SH['climb2'][1], .06, 1.4)); up = ((0, .72), (6, .85), (12, .95), (18, 1.05))
    mel = 'F#4/2 A4/1 D5/2 C#5/1 G4/2 Bb4/1 Eb5/2 D5/1 A4/2 C5/1 F5/2 E5/1'; c.line('horn', 'horn', seq(0, mel, 1.1), 5, .2, -.25, up); c.vn(seq(0, mel, .68, tr=12), dyn=up); c.line('brass', 'tpt', seq(6, ' '.join(mel.split()[4:]), .85), 3, .12, .12, up); c.vn(seq(0, mel, .6), key=1, dyn=up)
    H = ((0, 'D3 A3 F#3', 'D2'), (3, 'B2 F#3 D4', 'B1'), (6, 'Eb3 Bb3 G3', 'Eb2'), (9, 'C3 G3 Eb4', 'C2'), (12, 'F3 C4 A3', 'F2'), (15, 'D3 A3 F4', 'D2'), (17, 'A2 G3 C#4', 'A1'))
    for (b, q, lo), (e, *_) in zip(H, H[1:] + ((18, '', ''),)):
        c.chord('brass', 'tbn', b, (e - b) * .92, q, .85, 2, .2, .2, up); w = q.split(); f = [w[0], w[1], w[2], w[1], w[0], w[1]] * 2; k = int((e - b) * 2); c.vc(rep(b, .5, ' '.join(f[:k]), .9), key=b); c.va(rep(b, .5, ' '.join(f[:k]), .8, tr=12), key=b + 50); c.cb([(b + j, .9, midi(lo), .9, '') for j in range(int(e - b))], key=b); c.hit('timp', b, lo if midi(lo) >= 36 else midi(lo) + 12, .75)
    for b in range(18):
        for q, v in ((0, 1. if b % 3 == 0 else .55), (.5, .4 if b % 3 == 0 else .6)): c.hit('taiko', b + q, 60, v * (.7 + .3 * b / 18), .1 if q else -.1)
        if b % 3: c.hit('tamb', b, 60, .35, .3)
    for i in range(8): c.hit('timp', 16 + i * .25, 'A2', .35 + .07 * i)
    c.swell(3.5, 6, .5); c.swell(9.5, 12, .65); c.swell(14.5, 18, .8); c.chord('choir', 'ah', 12, 5.9, 'A3 C4 F4', .75, 5, .7, 0, up); c.chord('choir', 'ah', 15, 2.9, 'D4 A4', .6, 5, .7, 0, up)
    return c
def reach():
    h = T['HOOK']; c = Cue('reach', ((0, 0), (1, 1)), -23, (h - .002, .008, .07), .5); a = SH['reach'][0]
    c.vn([(a - .02, h - a + .1, midi('A5'), .55, '')], dyn=((a, .5), (24.6, .32), (25.6, .55), (h, 1.05))); c.hit('glass', 24.02, 'F#5', .5, 0, d=.75); c.hit('glass', 24.86, 'A5', .5, 0, d=.6); c.hit('glass', T['ALMOST'] - .05, 'C#6', .7, 0, d=.9)
    for t, v in ((23.86, .30), (24.06, .2), (24.72, .30), (24.92, .2), (25.48, .34), (25.65, .24), (26.05, .42), (26.19, .32)): c.hit('timp', t, 'D2', v)
    c.vc([(T['SHADOW'], h - T['SHADOW'] + .05, midi('Eb3'), .7, 't')], dyn=((T['SHADOW'], .2), (h, 1.1))); c.cb([(T['SHADOW'], h - T['SHADOW'] + .05, midi('D2'), .7, 't')], dyn=((T['SHADOW'], .2), (h, 1.1))); return c
def reveal():
    a = T['WAVE1']; c = Cue('reveal', ((0, a), (3, a + .75), (6, a + 1.5), (9, a + 2.25), (12, a + 3.05)), -20.5, None, 2.); c.hits('mbox', 0, 'F#5/2 A5/1 D6/2 C#6/1 B5/2 G5/1 A5/3', .75); c.hits('pizz', 0, 'D3/3 B2/3 G2/3', .42, .2); c.hit('pizz', 9, 'A2', .36, .2)
    for b, q in ((2, 'F#4 A4'), (5, 'D4 F#4'), (8, 'D4 B3')): [c.hit('pizz', b, m, .24, -.15) for m in q.split()]
    return c
def aww():
    t = T['PUPILBIG']; c = Cue('aww', ((0, t), (1, t + 1)), -24, (41.75, .35, .6), 2.); c.chord('choir', 'oo', 0, 1.35, 'G3 D4 F#4 B4', .5, 5, .7, 0, ((0, .3), (.6, 1.), (1.4, .5)))
    for i, m in enumerate('G3 D4 F#4 B4 D5 F#5'.split()): c.hit('harp', i * .06, m, .4)
    c.hit('mbox', .42, 'A5', .5); c.vn([(0, 1.3, midi('F#5'), .2, '')]); return c
def doors():
    a, b = T['DOORS0'], T['DOORS1']; c = Cue('doors', ((0, a), (6, b)), -17.5, (b - .002, .010, .25), .6); d = ((0, .25), (4, .7), (6, 1.05))
    c.vc([(0, 6, midi('A2'), .8, 't')], dyn=d); c.cb([(0, 6, midi('A1'), .8, 't')], dyn=d); c.va(seq(0, 'C#4/2 D4/1 E4/1 F4/1 G4/1', .8, 't'), dyn=d); c.vn(seq(0, 'G4/2 A4/1 Bb4/1 C#5/1 E5/1', .8, 't'), dyn=d); c.line('horn', 'horn', seq(0, 'A3/3 C#4/1 E4/1 G4/1', .9), 4, .16, -.25, d); c.chord('brass', 'tbn', 3, 3, 'A2 E3 G3', .8, 2, .2, .2, d)
    for i in range(16): c.hit('timp', 2 + i * .25, 'A2', .2 + .045 * i)
    c.swell(1, 6, .7); return c
def answer():
    a = T['WAVE2']; c = Cue('answer', ((0, a), (3, a + .68), (6, a + 1.36), (9, 47.02)), -18.5, None, 1.6); c.hits('mbox', -3.1, 'F#5/1 A5/.6 D6/1.4', .7)
    c.line('wind', 'bsn', seq(0, 'F#3/2 A3/1 D4/2 C#4/1 B3/2 G3/1 A3/1.6', .75, leg=.9), pan=.12); c.line('wind', 'oca', seq(0, 'F#4/2 A4/1 D5/2 C#5/1 B4/2 G4/1 A4/1.6', .28, leg=.9), pan=.05)
    for b, m, q in ((0, 'D2', 'F#4 A4'), (3, 'B2', 'D4 F#4'), (6, 'G2', 'B3 D4')): c.hit('pizz', b, m, .55, .25); [c.hit('pizz', b + j, x, .28, -.1) for j in (1, 2) for x in q.split()]
    c.hit('pizz', 9, 'A2', .5, .25); return c
def two():
    a = T['LOOK']; c = Cue('two', ((0, a), (1, a + .19)), -21, None, 1.6); c.hit('mbox', 0, 'A5', .7, -.3); c.hit('mbox', 1, 'B5', .75, -.3); c.line('wind', 'bsn', [(3.7, .8, midi('C#4'), .6, ''), (4.7, 1.9, midi('D4'), .62, '')], pan=.3, hum=0); return c
LOOP = 'F#5/2 A5/1 D6/2 C#6/1 B5/2 G5/1 A5/2 E5/1'
def canon():
    O = T['OPEN']; e = SH['all'][1]; z = O[-1]; an = [(3 * i, t) for i, t in enumerate(O)] + [(18, z + .55), (21, z + 1.16), (24, e)]; c = Cue('canon', an, -14.3, None, 1.2)
    def loop(k, tr=0, v=.7): q = ' '.join([LOOP] * 3).split()[:2 * (8 - k)]; n = seq(3 * k, ' '.join(q), v, tr=tr, leg=.88); return [(b, d, m, x * (1.2 if b < 3 * k + 3 else .85 + .02 * (b - 3 * k)), a) for b, d, m, x, a in n]
    for b, d, m, v, a in loop(0): c.hit('mbox', b, m, v, -.2)
    c.line('wind', 'bsn', loop(1, -24, .85), pan=.15); c.line('wind', 'clar', loop(2, -12, .72), pan=-.1); c.line('wind', 'flute', loop(3, 0, .72), pan=-.2); c.line('acc', 'acc', loop(4, -12, .75), pan=.3); c.line('acc', 'acc', loop(4, 0, .5), pan=.3, key=1); c.vn(loop(5, 0, .72)); c.va(loop(5, -12, .65))
    for b, d, m, v, a in loop(5): c.hit('glock', b, m + 12, .28, -.2)
    c.line('horn', 'horn', [(15, 2.9, midi('D4'), .5, ''), (18, 2.9, midi('F#4'), .6, ''), (21, 2.9, midi('A4'), .75, '')], 3, .14, -.25)
    for k in range(1, 8): c.hit('pizz', 3 * k, 'D3' if k < 5 else 'D2', .8 + .04 * k, .3); c.hit('pizz', 3 * k + 2, 'A2', .65 + .04 * k, .3)
    for k in range(3, 8): c.hit('tamb', 3 * k + 1, 60, .45); c.hit('shaker', 3 * k + 2, 60, .5); c.hit('frame', 3 * k, 60, .8 + .05 * (k - 3))
    c.vc([(21, 2, midi('D3'), .6, ''), (23, .95, midi('A2'), .7, '')]); c.swell(19, 24, .5)
    for i, m in enumerate('A3 C#4 E4 G4 A4 C#5 E5 G5 A5 C#6 E6'.split()): c.hit('harp', 22 + i * .18, m, .4 + .025 * i)
    return c
def waltz():
    a = SH['tea'][0]; c = Cue('waltz', ((0, a), (3, T['POUR0']), (9, T['POUR1']), (13, T['CLINK']), (18, 60.), (19, T['CLANGFAR'])), -12.8, (T['CLANGFAR'] - .002, .012, .09), .5)
    mel = 'F#5/2 A5/1 D6/2 C#6/1 B5/2 G5/1 A5/1 G#5/1 A5/1 E5/2 G5/1 C#6/2 B5/1 A5/1 F#5/1 E5/1'; c.vn(seq(0, mel, .66), players=12); c.vn(seq(0, mel, .42, tr=-12), key=1); c.line('wind', 'clar', seq(0, mel, .75, tr=-12, leg=.92), pan=-.1); c.line('acc', 'acc', seq(0, mel, .62, tr=-12, leg=.95), pan=.3)
    for b, d, m, v, x in seq(0, mel, .3): c.hit('glock', b, m, v, -.2)
    c.vc(seq(0, 'A3/3 B3/2 A3/1 G3/2 B3/1 A3/1 B3/1 C#4/1 B3/2 G3/1 E3/2 G3/1 F#3/2', .72)); c.line('horn', 'horn', seq(0, 'F#4/3 F#4/3 G4/3 E4/3 G4/3 G4/3 F#4/2', .5), 3, .14, -.25); c.line('horn', 'horn', seq(0, 'D4/3 D4/3 D4/3 C#4/3 B3/3 C#4/3 D4/2', .5), 2, .14, -.25, key=1)
    H = (('D2', 'F#4 A4 D4'), ('B2', 'D4 F#4 B3'), ('G2', 'D4 G4 B3'), ('A2', 'C#4 E4 A3'), ('E2', 'B3 E4 G4'), ('A2', 'C#4 G4 E4'), ('A2', 'D4 F#4 A3'))
    for k, (lo, q) in enumerate(H):
        b = 3 * k; c.hit('pizz', b, lo, .9, .3); c.line('brass', 'tbn', [(b, .8, midi(lo), .75, '')], 1, 0, .25, key=k); c.hit('frame', b, 60, 1.); c.hit('timp', b, midi(lo) if k in (0, 2, 3) else 45, .22)
        for j in (1, 2):
            for i, m in enumerate(q.split()): c.hit('pizz', b + j, m, .62, -.05); c.line('acc', 'acc', [(b + j, .42, midi(m), .6, '')], pan=.3, key=(b + j, i))
            c.hit('tamb', b + j, 60, .55 if j == 1 else .45, .3); c.hit('shaker', b + j + .5, 60, .35)
        for i, m in enumerate((q.split() + [q.split()[0]] * 3)[:6]): c.hit('harp', b + .5 * i, midi(m) + (12 if i > 2 else 0), .36)
    c.line('wind', 'flute', seq(9, 'E6/.5 D6/.5 C#6/.5 B5/.5 C#6/.5 E6/.5 G6/2 E6/1 A5/.5 B5/.5 C#6/.5 D6/.5 E6/1 F#6/1.2', .5), pan=-.2); c.line('wind', 'bsn', seq(3, 'B2/1 D3/1 F#3/1 G3/1 D3/1 B2/1 A2/1 E3/1 C#3/1', .5, leg=.6), pan=.12); c.hit('triangle', 0, 60, .3); c.hit('triangle', 12, 60, .25)
    for i in range(6): c.hit('mbox', 6 + i * .5, 'D6 B5 G5 D6 B5 G5'.split()[i], .3, -.1)
    return c
def panic():
    c = Cue('panic', ((0, T['SHUT'][0]), (8, T['FLOP']), (16, T['HATCH']), (20, T['EYESON'])), -13.6, (T['EYESON'] + .50, .05, .3), 1.); A = 'F5/1 A5/1 D6/1 C#6/1 Bb5/1 G5/1 A5/1 G#5/1'; Bq = 'r/1 Ab5/1 C6/1 F6/1 E6/1 Db6/1 Bb5/1 C6/1'
    for b, q in ((0, A), (8, Bq)):
        c.hits('xylo', b, q, .7, -.1, .3); c.hits('pizz', b, q, .85, -.2, .3, -12); c.line('wind', 'clar', seq(b, q, .7, leg=.55, tr=-12), pan=-.1); c.line('wind', 'bsn', seq(b, q, .8, leg=.5, tr=-24), pan=.15); c.vn(seq(b, q, .8, 's'))
        for i in range(8): c.hit('tek' if i % 2 else 'frame', b + i, 60, .6, 0); c.hit('pizz', b + i, ('D3', 'A2')[i % 2] if b == 0 else ('F3', 'C3')[i % 2], .6, .3)
    for b, q in ((8, 'D2 Ab2 D3 G#3'), (16, 'Eb2 A2 Eb3 A3')): c.chord('brass', 'tbn', b, .8, q, 1., 2, .2, .2); c.hit('timp', b, q.split()[0], 1.); c.hit('taiko', b, 60, .9)
    c.vn([(16, 3.95, midi('Eb5'), .8, 't')], key=5, dyn=((16, .4), (20, 1.1))); c.vn([(16, 3.95, midi('D5'), .8, 't')], key=6, dyn=((16, .4), (20, 1.1))); c.va([(16, 3.95, midi('A4'), .8, 't')], dyn=((16, .4), (20, 1.1)))
    c.chord('brass', 'tbn', 20, 5.0, 'D2 A2 Eb3', .95, 2, .2, .2, ((20, 1.), (22, .6), (25, .8))); c.hit('taiko', 20, 60, .9); c.hit('timp', 20, 'D2', .8); c.chord('choir', 'oo', 20, 5., 'D3 Eb3 A3', .6, 5, .6); return c
def hit():
    t = T['TITLE']; c = Cue('hit', ((0, t), (1, t + 1)), -11.2, (68.75, .55, .8), 2.); c.hit('taiko', 0, 60, 1.1, -.2); c.hit('taiko', 0, 56, 1.1, .2); c.hit('gong', 0, 60, .9); c.hit('timp', 0, 'D2', 1.); dy = ((0, 1.1), (.12, .75), (.9, .25)); c.chord('brass', 'tbn', 0, .85, 'D2 A2 D3 A3', 1.1, 2, .24, .15, dy); c.chord('choir', 'ah', 0, .9, 'D3 A3 D4 F4 A4', .9, 5, .7, 0, dy)
    c.vc([(0, .9, midi('D3'), 1., '')], dyn=dy); c.cb([(0, .9, midi('D2'), 1., '')], dyn=dy); c.line('horn', 'horn', [(0, .85, midi('D4'), 1., '')], 4, .2, -.25, dy); c.vn([(0, .85, midi('D5'), .8, '')], dyn=dy); c.vn([(0, .85, midi('A4'), .8, '')], key=1, dyn=dy); return c
def coda():
    a = 70.42 - 1.44; c = Cue('coda', ((0, a), (12, 70.42)), -19.5, None, .6); c.hits('mbox', 0, 'F#5/2 A5/1 D6/2 C#6/1 B5/2 G5/1 A5/1 G#5/1 A5/1 D6/3', .75); c.hits('pizz', 0, 'D3/3 B2/3 G2/3 A2/3 D3/1', .55, .2); c.line('wind', 'bsn', seq(9, 'A2/1 G#2/1 A2/1 D3/.9', .5, leg=.6), pan=.15); c.hit('pizz', 12, 'D2', .5, .2); [c.hit('pizz', 12, m, .35) for m in ('F#4', 'A4')]; return c

def cues():
    d = T['FIRE1'] / 10; F = T['FIRE2']; e = SH['pov'][1]
    return [danger('danger', ((0, 0), (10, T['FIRE1'])), -14.6, (T['FIRE1'] - .02, .22, .9)), awe(), womp(), run(), stinger(), climb(), reach(), reveal(), aww(), doors(), answer(), two(), canon(), waltz(), panic(), danger('danger2', ((0, SH['pov'][0]), (3, F), (9, e)), -13.6, (e - .003, .010, .08), True), hit(), coda()]

# ------------------------------------------------------------------ performance
def play(kind, m, v, pan, d, i):
    r = seed('hit', kind, m, round(v, 3), i)
    return dict(pizz=lambda: Y.pizz(m, v, pan=pan * .6), harp=lambda: Y.harp(m, v, -.2), celesta=lambda: Y.celesta(m, v, -.1), glock=lambda: Y.glock(m, v, pan), xylo=lambda: Y.xylo(m, v, pan), timp=lambda: Y.timp(m, v), frame=lambda: Y.frame(v, 'dum', -.1, r), tek=lambda: Y.frame(v, 'tek', -.05, r), shaker=lambda: Y.shaker(v, .35, r), tamb=lambda: Y.tamb(v, .28, r),
                triangle=lambda: Y.triangle(v), mbox=lambda: I.mbox(m, v, pan), glass=lambda: I.glass(m, d, v, pan), taiko=lambda: I.taiko(v, 68. * (.82 if m < 60 else 1) * r.uniform(.985, 1.015), pan, r), rim=lambda: I.rim(v, pan, r), gong=lambda: I.gong(v), swell=lambda: Y.cymbal(d + 1.4, lambda t: np.where(t < d, (t / d) ** 2.2, np.exp(-(t - d) / .33)), 5) * v)[kind]()
def render(name):
    """-> start time, stereo music of this cue with its hall, at its target level, already cut"""
    c = [x for x in cues() if x.name == name][0]; t0 = max(0, min([n[2][0][0] for n in c.L] + [h[2] for h in c.H]) - .2); t1 = max([n[2][-1][0] + n[2][-1][1] for n in c.L] + [h[2] + (h[6] or 0) for h in c.H]) + c.after; n = int((t1 - t0) * SR); chan = {}
    off = lambda t: int(round((t - t0) * SR))
    for ch, ins, nt, pl, wd, pan, dyn, key in c.L:
        a, x = Y.phrase(ins, nt, pl, wd, pan, dyn, (name, ch, str(key))); b = chan.setdefault(ch, np.zeros((n, 2))); i = off(a); j = max(0, -i); i = max(0, i); m = min(len(x) - j, n - i)
        if j: x = x.copy(); x[j:j + 96] *= np.linspace(0, 1, 96)[:, None]
        b[i:i + m] += x[j:j + m]
    for i, (ch, kind, t, m, v, pan, d) in enumerate(c.H): add(chan.setdefault(ch, np.zeros((n, 2))), play(kind, m, v * seed('v', name, i).uniform(.95, 1.05), pan, d, i), max(0, t - t0 - .0008))
    stage = (24, 34, 12); _, tail = Y.room(stage, (0, 5), rt=(1.9, 1.8, 1.2), seedv=1, tail=.60, pre=.018); mus = np.zeros((n, 2)); send = np.zeros((n, 2)); rep_ = {}
    for ch, x in chan.items():
        g, pos, sd, lc = CH[ch]; x = hp(x, lc) * db(g); E, _ = Y.room(stage, pos, rt=(.5, .5, .5), seedv=2, er=.75); y = x + conv(x, E[:int(.14 * SR)]) * .7; mus += y; send += x * db(sd); rep_[ch] = round(level(y, .4), 1)
    wet = conv(send, tail); t = t0 + np.arange(n) / SR
    if c.cut: q, f, ch_ = c.cut; mus *= (1 - sstep(t, q, q + f))[:, None]; wet *= (1 - sstep(t, q, q + ch_))[:, None]
    y = mus + wet; g = c.target - level(y, .4); nt = len([1 for l in c.L for _ in l[2]]) + len(c.H); return t0, fade(y * db(g), .0005, .2).astype(np.float32), {k: round(v + g, 1) for k, v in rep_.items()}, nt
