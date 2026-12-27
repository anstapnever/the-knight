"""Where every effect of THE KNIGHT sits. One function per scene; P(bus, t, sound, loudness, pan, wet) places a sound so that its
loudest moment has the given K-weighted level (LUFS scale), wet = send to the cave in dB. Buses: fx (fire, dragon, machine), fol (people, coins, tea), amb."""
import math
import numpy as np
from tl import T, SH, DUR
import synth as Y, snd as S, ud_lib as U
from synth import SR, tv, seed, bp, lp, hp, pts, sstep, fade, nrm, pan2, slow, modal, db

class Pad:
    def __init__(s, name, a, b): s.name, s.a, s.n = name, a, int((b - a) * SR); s.B = {}; s.cues = []; s.cap = []
    def __call__(s, bus, t, x, L, pan=0., wet=-11., cue=None, win=None):
        x = pan2(x, pan) if x.ndim == 1 else (x if not pan else np.stack([x[:, 0] * min(1, 1 - pan), x[:, 1] * min(1, 1 + pan)], 1))
        x = x * db(L - S.level(x, win or (.05 if len(x) < .6 * SR else .3))); pk = np.abs(x).max()
        if pk > .95: x = x * (.95 / pk); s.cap.append((round(float(t), 2), round(20 * math.log10(pk / .95), 1), cue))
        for k, g in ((bus, 1.), (bus + '_w', db(wet))):
            if k not in s.B: s.B[k] = np.zeros((s.n, 2))
            i = int(round((t - s.a) * SR)); j = max(0, -i); i = max(0, i); m = min(len(x) - j, s.n - i)
            if m > 0: s.B[k][i:i + m] += x[j:j + m] * g
        if cue:                                        # when does it speak: first moment within 14 dB of the loudest 4 ms of its first quarter second
            q = hp(x.mean(1)[:SR // 4], 120) ** 2; q = np.convolve(q, np.ones(96) / 96)[95:]; s.cues.append((round(float(t), 3), cue, round(float(np.argmax(q > q.max() * .04)) / SR * 1000, 1)))
R = lambda *a: seed('kn', *a)
def crunch(P, t, L, pan=0., k=0, size=1.):
    r = R('cr', k, round(t, 3)); P('fol', t - .004, S.coins(.10 * size, (900, 500, 150), r, (1400, 3600), (.006, .03), .03, width=.2, pan=pan, tail=.25), L, 0, -14)
def steps(P, tt, L, pan=(0, 0), coins=-4., f=1., cue='step'):
    for i, t in enumerate(tt):
        r = R('st', round(t, 3)); p = np.interp(i, (0, max(1, len(tt) - 1)), pan); P('fol', t, S.step(r, 1., f * (1.0 if i % 2 else .93)), L + r.uniform(-1, 1), p, -12, cue)
        if coins is not None: crunch(P, t + .012, L + coins, p, i)

def hook(P):
    r = R('hook'); F1 = T['FIRE1']; d = F1 + .32; k = F1 / d
    f = S.fire(d, ((0, 1), (.04, .94), (.25, 1), (.5, .93), (.72, .98), (k - .12, .62), (k, .16), (1, 0)), r); P('fx', 0, f, -10.6, 0, -8, 'fire on the shield', .4)
    m = f.mean(1) * np.linspace(.5, 1.3, len(f)); P('fx', 0, S.plate_ring(m, [138, 211, 318, 447, 610, 832, 1190], .09, r), -18.5, .1, -14, win=.4)
    P('fol', 0, S.coins(2.0, (620, 520, 760, 420, 560, 200), r, (1200, 3200), pan=-.1), -19, 0, -14, 'dragged over the coins', .3)
    for a, L_, g in ((.10, .62, -21), (.88, .5, -22), (1.5, .55, -24)): P('fol', a, S.scrape(r, L_, f=310), g, -.15, -14)
    t = .06
    while t < 2.1: P('fol', t, S.plate(r, r.uniform(380, 900), 1., .03), -24 + r.uniform(-3, 2) - 4 * (t > 1.6), r.uniform(-.3, .3), -14); t += r.uniform(.05, .15)
    P('fx', F1 - .15, S.crackle(1.7, np.linspace(46, 0, int(1.7 * SR)), r), -30, 0, -10)
def head(P):
    r = R('head'); H = T['HEADOUT']
    for t, f, g in ((2.42, 2150, -30), (2.71, 1720, -31), (3.02, 2420, -33), (3.55, 1890, -33), (4.21, 2280, -35)): P('fol', t, S.goblet(r, f, 1., .035), g, .12, -10)     # iron cools
    P('fx', H, S.thud(r, 48, .16, 1., 240), -20, .1, -5, 'giant weight shifts'); P('fx', H - .1, S.breath(r, 1.75, v=1., peak=.32), -20.5, .05, -7, 'giant breath out', .3)
    P('fx', H + .05, U.creak(r, 1.3, 13, 24, (120, 190, 300, 460, 700)), -30, .2, -7)
    t = 3.62
    while t < 4.55: P('fol', t, S.plate(r, r.uniform(520, 980), 1., .018), -31 + 1.5 * math.sin(t * 9), r.uniform(-.2, .2), -13); t += .062 + r.uniform(-.008, .008)      # he trembles
def helm(P):
    r = R('helm'); P('fol', T['PEEK'], S.squeak(r, .34, 300, 430, .7, modes=(520, 830, 1300, 1900)), -26, -.05, -14, 'peeks over the shield'); P('fol', T['PEEK'] + .36, S.plate(r, 700, 1., .02), -29, 0, -14)
    P('fol', T['VISOR'], S.visor(r, 710), -24, .45, -3, 'dead helmet shuts (easter egg)'); P('fol', T['VISOR'] + .33, S.plate(r, 820, 1., .02), -32, -.05, -12)
    P('fx', 6.55, S.breath(r, 2.0, True, peak=.6), -29, -.1, -4); P('fol', 7.25, S.coins(.9, (30, 60, 25, 8), r, lively=.2, mass=.2, width=.3, pan=.3), -33, 0, -4)
def puddle(P):
    r = R('pud'); D, Z = T['DROP'], T['HISS']; P('fol', D, S.scrape(r, .22, ((0, .3), (.5, 1), (1, 0)), 380), -25, 0, -14, 'shield slips off')
    P('fol', Z, S.plate(r, 285, 1., .11, .8, hollow=.8), -15.5, 0, -12, 'shield in the puddle'); P('fx', Z, U.splash(r, 1.0, .5), -18, 0, -14); P('fx', Z + .008, S.sizzle(r, 1.35), -14.5, 0, -14, 'hiss', .3)
    for t, s, g in ((10.02, 1.25, -23), (10.24, .8, -27)): P('fx', t, U.plop(r, s), g, .05, -13)
def run(P):
    r = R('run'); t0, th = T['TAIL0'], T['TAILHIT']; st = [T['RUN2'] + .27 * i for i in range(6)]; steps(P, st, -17.5, (-.45, .05), cue='run step')
    d = 1.45; P('fx', t0, S.whoosh(r, d, (th - t0) / d, (110, 620, 170), 1.2, .75, 2.2), -12.5, 0, -9, 'tail whoosh (peak at TAILHIT)', .15)
    P('fx', t0, S.whoosh(R('w2'), d, (th - t0) / d, (60, 190, 80), 1.2, .6, 2.), -17, 0, -9)
    P('fol', t0 - .1, S.coins(th - t0 + .1, (60, 260, 900, 2400), r, (1200, 3400), width=.4, pan=-.3, tail=.2), -17, 0, -12)
    P('fol', th - .012, S.coins(1.15, (5200, 2600, 1500, 700, 260, 90, 30), R('swp'), (1150, 3400), lively=.12, width=.6, pan=.15, mass=.8), -12, 0, -10, 'coins fly', .15); P('fx', th, S.thud(r, 58, .12, 1., 420), -14, .1, -9)
    for i, t in enumerate((0, .10, .21, .30, .43, .55, .66)): P('fol', T['ROLL'] + t, S.plate(r, (300, 520, 380, 640, 330, 470, 700)[i], 1., .05, hollow=.5), -17.5 - i * .5, .1 + .04 * i, -12, 'roll' if i == 0 else None)
    P('fol', T['ROLL'], S.mail(r, .75, (300, 700, 500, 100)), -27, .1, -14)
    s2 = [T['UP2'] + .255 * i for i in range(5)]; steps(P, s2, -17, (.1, .25), cue='run step'); P('fol', T['UP2'] + .02, S.mail(r, .3, (700, 300)), -27, .1)
    n = T['CLANG'] - T['SWING']; P('fol', T['SWING'], S.whoosh(r, n + .06, n / (n + .06), (300, 1900, 900), .9, .2, 2.6), -17, 0, -14, 'sword swing', .08)
def sword(P):
    r = R('sw'); C, V = T['CLANG'], T['VIB']; P('fol', C, S.clang(r), -7.5, .05, -8, 'CLANG'); P('fol', C, S.crackle(.35, np.linspace(160, 0, int(.35 * SR)), r), -22, .1, -14)
    b, a = S.boing(r, 16.6 - V + .05); P('fol', V, b, -10.5, 0, -15, 'boi-oi-oing', .15)
    for i, t in enumerate(a):                          # the armour rattles once per wag
        g = -18.5 - 9.5 * t
        for q in range(3): P('fol', V + t + q * .013 + r.uniform(0, .004), S.plate(r, (430, 690, 960)[q] * r.uniform(.95, 1.05), 1., .02), g - q, r.uniform(-.35, .35), -14, 'armour rattle' if i + q == 0 else None)
    P('fol', V, S.mail(r, 1.2, (900, 700, 400, 160, 40)), -25, 0, -14)
    P('fx', T['EYEMOVE'], U.creak(r, .42, 16, 30, (150, 240, 390, 600, 900)), -25, 0, -9, 'eye turns'); P('fx', T['EYEMOVE'], S.scrape(r, .4, ((0, 0), (.4, 1), (1, 0)), 190), -31, 0, -9)
    P('fx', T['PUPIL'], S.latch(r, 260, 1., .5), -25, 0, -10, 'pupil narrows'); P('fol', 17.62, S.squeak(r, .26, 640, 390, .5), -29, .05, -13, 'bent sword sags')
def climb(P):
    r = R('cl'); a, b, c, e = T['CLIMB'], T['SLIDE'], T['SLIDE2'], SH['climb2'][1]
    tt = list(np.arange(a + .06, b - .05, .245)) + list(np.arange(b + .22, c - .05, .225)) + list(np.arange(c + .3, e - .1, .21)); steps(P, [float(x) for x in tt], -18.5, (-.2, .1), -1.5, 1.05, 'climb step')
    for t, d, rate, L_, p, q in ((b, 1.7, (900, 3400, 3000, 1900, 900, 300, 80), -13, .25, 0), (c, 2.2, (1500, 5200, 5000, 3600, 1900, 800, 250, 60), -11.5, -.15, 1)):
        P('fol', t - .004, S.coins(d, rate, R('sl', q), (1050, 3200), lively=.08, width=.65, pan=p, mass=1., tail=.5), L_ - 1.5, 0, -9, 'coin landslide', .3); P('fx', t, lp(R('lr', q).standard_normal((int(d * SR), 2)), 90, 3) * S.curve(int(d * SR), (0, 0), (.08, 1), (.4, .7), (1, 0))[:, None], -24, 0, -9)
        for k in range(5): P('fol', t + .09 + .13 * k, S.plate(r, r.uniform(320, 760), 1., .04, hollow=.4), -20 - k, p * .5, -12)
    P('fol', 22.5, S.coin(r, 2050, 1., 5, roll=.5), -27, .4, -10)
def reach(P):
    r = R('re'); P('fol', 23.42, S.coins(1.4, (420, 180, 70, 30, 12, 4), r, lively=.2, mass=.4, pan=-.1), -26, 0, -9)
    for t, d, f0, f1, g in ((T['REACH'], .30, 330, 420, -28), (24.42, .22, 360, 470, -29), (24.95, .20, 400, 520, -29.5)): P('fol', t, S.squeak(r, d, f0, f1, .8, modes=(560, 900, 1400, 2100)), g, .08, -13, 'glove creaks')
    for i, t in enumerate((25.27, 25.44, 25.6)): P('fol', t, S.plate(r, 980 + 90 * i, 1., .013), -29.5, .1, -13, 'finger ticks' if i == 0 else None)
    P('fx', T['SHADOW'], S.breath(r, .9, True, peak=.75), -25, 0, -7, 'shadow'); P('fx', T['SHADOW'] + .05, U.creak(r, .6, 11, 17, (95, 150, 230, 350, 560)), -28, 0, -7)
    H = T['HOOK']; P('fol', H, S.plate(r, 470, 1., .10, .9, 1., .6), -11.5, 0, -10, 'claw hooks him'); P('fol', H + .035, S.plate(r, 1210, 1., .035), -17, .1, -12); P('fol', H + .02, S.whoosh(r, .42, .22, (420, 1300, 2300), .8, 0, 1.2), -18, 0, -12); P('fol', H, S.mail(r, .5, (900, 500, 100)), -23, 0, -12)
def lift(P):
    r = R('li'); L0 = T['LEGS']; tt, dt = [], .150
    t = L0
    while t < 28.15: tt.append(t); t += dt * r.uniform(.94, 1.06)
    tt += [28.36, 28.62]                               # he gives up
    for i, t in enumerate(tt):
        f = (560, 760)[i % 2] * r.uniform(.95, 1.06); late = i >= len(tt) - 2; P('fol', t, S.squeak(r, .20 if late else .105, f, f * (.8 if late else 1.45), .45), -19.5 - 4 * late, (-.28, .28)[i % 2], -13, 'legs squeak' if i == 0 else None)
        P('fol', t + .05, S.plate(r, (520, 640)[i % 2], 1., .02), -25 - 3 * late, (.2, -.2)[i % 2], -13)
    for t in (26.95, 27.75, 28.5): P('fol', t, U.creak(r, .5, 17, 26, (260, 410, 640, 930, 1400)), -28, 0, -10)
def roar(P):
    r = R('ro'); a, b = T['ROAR0'], T['ROAR1']; P('fx', a - .74, S.breath(r, .76, True, peak=.80), -17.5, 0, -8, 'dragon inhales', .15)
    x = S.roar(r, b - a + .35, b - a); P('fx', a, x, -8.6, 0, -8, 'ROAR', .4); P('fol', a + .02, S.plate_ring(hp(x.mean(1), 260), [408, 655, 1030, 1475, 2210], .035, r), -17.5, .05, -13, 'helmet resonates', .4)
    P('fol', a + .05, S.coins(b - a, (700, 2300, 2600, 2200, 2500, 1700, 800), r, (1300, 3900), lively=.05, width=.8, mass=.25), -19, 0, -11, 'coins rattle', .4); P('fol', a + .06, U.flutter(r, b - a + .1, [11, 17, 18, 14, 7], [.6, 1, 1, .9, .3], 160, 2200, .3), -18, .1, -14, 'plume and cape', .3)
    t = a + .1
    while t < b: P('fol', t, S.plate(r, r.uniform(420, 1100), 1., .02), -20 + r.uniform(-2, 1), r.uniform(-.3, .3), -13); t += r.uniform(.04, .09)
    P('fol', b, S.coins(1.0, (500, 160, 60, 20, 6), r, lively=.25, mass=.2, width=.7), -25, 0, -8); P('fol', 32.14, S.coin(r, 2280, 1., 3, roll=.55, ring=.2), -24, .35, -11, 'last coin whirls')
def lid(P):
    r = R('lid'); a, b = T['LID0'], T['LID1']; P('fol', a - .22, S.plate(r, 820, 1., .03), -24, 0, -12, 'claw touches the helmet')
    for i, (u, w, f0, f1) in enumerate(((0, .33, 330, 420), (.36, .33, 390, 500), (.72, .43, 460, 780))): t = a + (b - a) / 1.2 * u; P('fol', t, S.squeak(r, w, f0, f1, .9, .05, (430, 760, 1240, 1900)), -20 + i, 0, -13, 'lid squeaks' if i == 0 else None); P('fol', t, S.scrape(r, w, f=360), -29, 0, -13)
    P('fol', b, S.pop(r, 330), -12.5, 0, -12, 'POP'); P('fol', b + .006, S.goblet(r, 498, 1., .16), -22, 0, -10); P('fol', b + .03, S.whoosh(r, .5, .3, (260, 700, 1200), .8), -27, 0, -11); P('fol', b + .55, S.plate(r, 610, 1., .05, hollow=.6), -29, .3, -7)
def blink(P, t, pan, L=-26): r = R('bl', t); P('fol', t, U.tick(r, 980, 1., 1.6), L, pan, -16, 'blink'); P('fol', t + .115, U.tick(r, 1250, 1., 1.3), L - 2, pan, -16)
def reveal(P):
    r = R('rev'); blink(P, T['BLINK1'], 0); P('fol', 36.62, S.lever(r), -24, -.12, -15, 'lever'); a, b = T['WAVE1'], T['WAVE1E']; k = 6; w = (b - a) / k
    for i in range(k): up = i % 2 == 0; P('fol', a + i * w, S.servo(r, w * .86, 190 if up else 268, 285 if up else 178), -25.5, .12, -15, 'servo wave' if i == 0 else None); P('fol', a + i * w + .02, S.squeak(r, .15, 520 if up else 700, 720 if up else 500, .6), -31, .3, -12)
    P('fol', b, S.lever(r), -26, -.12, -15)
def eye2(P):
    r = R('ey2'); P('fx', 39.62, S.purr(r, 1.8, ((0, 20), (.35, 22), (.6, 31), (1, 25))), -21.5, 0, -10, 'purr', .3)
    P('fx', T['PUPILBIG'] - .14, S.hum(r, .82, ((0, 78), (.35, 74), (.6, 96), (1, 158)), (270, 640, 1900)), -18, 0, -11, 'hm?', .15); P('fx', T['PUPILBIG'], S.whoosh(r, .42, .3, (300, 800, 1500), .7), -26, 0, -10, 'pupil opens')
def chest(P):
    r = R('ch'); C, Z, a, b = T['CLICK'], T['STEAM'], T['DOORS0'], T['DOORS1']; P('fx', C, S.latch(r, 330), -13.5, 0, -10, 'click')
    P('fx', Z, S.steam(r, .9, 900, 7500, .02, .25), -15.5, -.55, -10, 'steam', .15); P('fx', Z + .13, S.steam(r, .8, 1100, 8000, .02, .22), -16.5, .55, -10)
    P('fx', a, S.hydra(r, b - a), -14.5, 0, -9, 'hydraulic doors', .3); P('fx', b, S.latch(r, 150, 1., 1.6), -12, -.25, -8, 'doors stop'); P('fx', b + .028, S.latch(r, 171, 1., 1.4), -14, .25, -8); P('fx', b + .06, S.steam(r, .55, 1300, 7000, .015, .13), -21, 0, -10)
    P('fol', b + .1, S.coins(.8, (120, 90, 40, 10), r, lively=.2, mass=.2), -28, 0, -9)
    for i in range(10): P('fol', b + .35 + .28 * i, U.tick(r, 1300 if i % 2 else 1050, 1., .7), -34, .25, -16)         # gauges
    for i in range(4): t = T['WAVE2'] + .3 * i; P('fol', t, S.squeak(r, .13, 640 if i % 2 else 860, 880 if i % 2 else 620, .3, modes=(700, 1100, 1600, 2300)), -27, 0, -15, 'second mascot waves' if i == 0 else None)
    blink(P, T['LOOK'], -.35, -27); blink(P, T['LOOK'] + .42, .35, -27)
def all_(P):
    r = R('all'); F = (587, 440, 740, 494, 659, 880); W = (-.55, .5, -.25, .65, -.7, .3)
    for i, t in enumerate(T['OPEN']): P('fol', t, S.visor(R('v', i), F[i], False), -12.5, W[i], -10, 'helmet %d opens' % (i + 1)); P('fol', t + .32, S.mumble(R('mu', i), .55, (330, 260, 390, 290, 350, 440)[i], 5.5), -26, W[i], -12)
    for i in range(5): P('fol', 52.55 + .27 * i, S.plate(r, r.uniform(500, 900), 1., .03), -26, r.uniform(-.6, .6), -11)
    P('fol', 53.0, S.coins(.9, (100, 200, 80, 20), r, lively=.1, mass=.4), -26, 0, -10)
def tea(P):
    r = R('tea'); a, b = T['POUR0'], T['POUR1']; P('fol', a - .28, S.plate(r, 540, 1., .03, hollow=.7), -25, .1, -12); P('fol', a, S.pour(r, b - a), -18.5, .1, -15, 'tea pours', .3)
    for t, f in ((57.10, 1500), (57.34, 1720)): P('fol', t, U.drop(r, f), -25, .1, -14)
    C = T['CLINK']; P('fol', C, S.goblet(r, 1390, 1., .34), -13.5, -.1, -12, 'CLINK'); P('fol', C + .003, S.goblet(r, 1822, 1., .26), -16, .14, -12); P('fol', C + .055, S.goblet(r, 1392, .5, .2), -23, 0, -12)
    for i, (t, d, f, p) in enumerate(((54.15, 1.6, 300, -.5), (55.0, 1.5, 392, .55), (56.3, 1.9, 262, -.2), (57.1, 1.1, 350, .7), (58.75, 1.5, 420, -.65), (59.0, 1.3, 285, .35))): P('fol', t, S.mumble(R('ta', i), d, f), -26, p, -13, 'murmur' if i == 0 else None, .3)
    P('fol', 58.98, S.sip(r), -25, .15, -15, 'sip'); P('fol', 59.62, S.spoon(r, 1900), -28, -.4, -13); P('fol', 54.45, S.goblet(r, 1610, 1., .1), -28, .5, -12)
def freeze(P):
    r = R('fr'); C = T['CLANGFAR']; x = hp(S.step(r, 1., .9, .8, .7), 70); P('fol', C, x, -13, 0, -3, 'far armoured step'); P('fol', C, S.plate(r, 348, 1., .20, 1.3, 1., .5), -11.5, 0, -2, 'CLANG at the entrance'); P('fol', C + .11, S.plate(r, 415, 1., .10), -19, .05, -3)
    P('fol', T['FREEZE'] + .02, S.plate(r, 620, 1., .02), -26, -.5, -11, 'freeze'); P('fol', T['FREEZE'] + .05, S.plate(r, 760, 1., .02), -27, .55, -11)
    t, dt = 60.80, .155                                # one spoon has not noticed
    for i in range(9): P('fol', t, S.spoon(r, (2080, 1840)[i % 2] * r.uniform(.99, 1.01)), -23 - .45 * i, .3, -14, 'lonely spoon' if i == 0 else None); t += dt; dt *= 1.12 if i < 5 else 1.32
def scram(P):
    r = R('sc'); a = SH['scram1'][0]
    for t, f, p in ((a + .02, 1500, .3), (a + .19, 1750, -.4), (a + .52, 1330, .5)): P('fol', t, S.coin(r, f, 1., 3, ring=.10), -21, p, -12, 'cups dropped' if t < a + .1 else None)
    for i in range(16): t = a + .03 + .062 * i; P('fol', t, U.felt(r) if i % 2 else S.plate(r, r.uniform(600, 1000), 1., .015), -24, .7 * math.sin(i * 1.3), -13)
    for i, t in enumerate(T['SHUT']): P('fol', t, S.visor(R('sh', i), (610, 760, 540, 830, 690)[i]), -11.5, (-.55, .5, -.2, .65, -.7)[i], -10, 'helmet %d slams' % (i + 1))
    F = T['FLOP']
    for t, L_, p, k in ((F, -10, -.35, 14), (F + .17, -12.5, .45, 11), (F + .36, -14.5, .05, 9)): P('fol', t, S.heap(R('hp', p), 1.0, k), L_, p, -10, 'armours flop' if t == F else None)
    P('fol', F + .02, S.coins(.8, (2200, 1100, 400, 120, 30), r, mass=.7, lively=.1), -17, 0, -11); H = T['HATCH']
    P('fx', H - .33, S.hydra(r, .34), -17, 0, -11); P('fx', H, S.latch(r, 170, 1., 1.6), -10.5, 0, -9, 'hatch shuts'); P('fx', H + .05, S.steam(r, .3, 1200, 7000, .01, .08), -20, 0, -12)
    E = T['EYESON']; n = int(.62 * SR); t = np.arange(n) / SR; q = 2 * np.pi * np.cumsum(55 * (1 + .9 * sstep(t, 0, .45))) / SR; bz = lp(sum(np.sin(h * q) / h ** .8 for h in range(1, 18)), 1900) * np.minimum(t / .004, 1) * (.35 + .65 * np.exp(-t / .08) + .5 * sstep(t, .1, .5)) * (1 - sstep(t, .5, .62))
    P('fx', E, S.ignite(r, .8, 62), -14, 0, -9, 'eyes light up'); P('fx', E, nrm(fade(bz, .001, .05)), -18, 0, -10); P('fol', 65.2, S.coin(r, 1900, 1., 2, ring=.12), -29, .4, -9)
def pov(P):
    r = R('pov'); F = T['FIRE2']; e = SH['pov'][1]; P('fx', F - .66, S.breath(r, .68, True, peak=.85), -16.5, 0, -9, 'dragon inhales', .15); P('fx', F, S.ignite(r, 1.0, 58), -11, 0, -9)
    d = e - F; f = S.fire(d, ((0, .35), (.06, .8), (.2, 1), (1, 1.06)), r, 1.1); P('fx', F, f, -9.4, 0, -8, 'fire swallows everything', .4); P('fx', F, S.plate_ring(f.mean(1), [180, 262, 395, 560, 790, 1120], .06, r), -20, 0, -14, win=.4)
    for i in range(7): P('fol', F + .12 + .15 * i, S.plate(r, r.uniform(420, 900), 1., .025), -20, r.uniform(-.4, .4), -13)
def title(P):
    r = R('ti'); P('fol', 70.42, S.goblet(r, 1390, 1., .13), -19, -.08, -13, 'last cup clink'); P('fol', 70.422, S.goblet(r, 1822, 1., .10), -21.5, .12, -13); P('fx', T['TITLE'], S.latch(r, 95, 1., 2.), -15, 0, -5, 'title hit')
def ambience(P):
    e = SH['pov'][1]; d = e - 1.6; r = R('amb'); a = U.pinkair(r, d, 1500); t = np.arange(len(a)) / SR + 1.6
    a = a * np.interp(t, (1.6, 3, 5, 14.9, 15, 17, 18, 34.5, 35, 39, 41, 60.3, 60.6, 62.5, 65.5, 67.4), (0, 1, .8, .8, .8, 1, .7, .7, .55, .55, .8, .7, 1, .7, 1, 1))[:, None]; P('amb', 1.6, a, -43, 0, -14, win=.4)
    w = U.wind(r, d, (.4, 1, .5, .9, .4, .3, .8, .5), 180, 620); P('amb', 1.6, w, -46, .2, -12, win=.4)
    for p, L_ in ((-.7, -40), (.75, -42)):              # braziers: one take, laid end to end with long fades
        q = 20.; k = S.fire(q, ((0, 1), (.5, .8), (1, 1)), R('br', p), .7, .22, .35).mean(1); m = int(2 * SR); k[:m] *= np.linspace(0, 1, m) ** .5; k[-m:] *= np.linspace(1, 0, m) ** .5; x = np.zeros(int(d * SR))
        for i in range(4): j = int(i * (q - 2) * SR); y = k[:len(x) - j]; x[j:j + len(y)] += y
        P('amb', 1.6, fade(hp(x, 120), .3, .1), L_, p, -14, win=.4)
    for i, t in enumerate((3.4, 4.45, 6.9, 8.3, 16.9, 24.1, 25.05, 28.95, 32.8, 35.42, 41.75, 48.55, 61.95, 65.35)): P('amb', t, U.drop(r, r.uniform(1100, 1900)), -31 if t in (35.42, 61.95) else -37, (-.6, .5, -.2, .7)[i % 4], 0, 'drip in the silence' if t == 35.42 else None)

SCENES = dict(hook=(hook, 0, 5), head=(head, 2, 6), helm=(helm, 4.5, 10), puddle=(puddle, 8.5, 12), run=(run, 10, 16), sword=(sword, 14.5, 19), climb=(climb, 17.5, 25.5), reach=(reach, 23, 28.5), lift=(lift, 26, 30.5), roar=(roar, 28.5, 35), lid=(lid, 32.5, 36.5),
              reveal=(reveal, 35.5, 40), eye2=(eye2, 39, 43), chest=(chest, 41.5, 49.5), all_=(all_, 49, 55), tea=(tea, 53.5, 62), freeze=(freeze, 60, 64), scram=(scram, 62, 67.5), pov=(pov, 65, 68), title=(title, 67.5, 71.5), ambience=(ambience, 1, 69))
def render(name):
    fn, a, b = SCENES[name]; P = Pad(name, a, b); fn(P); return a, {k: v.astype(np.float32) for k, v in P.B.items()}, P.cues, P.cap
