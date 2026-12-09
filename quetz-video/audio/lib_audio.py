"""Synthesized SFX + original comedic score, ducked under the voice -> audio/mix.wav (48 kHz stereo)."""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from dsp import *
from instruments import *

FPS = 24
TL = json.load(open(os.path.join(ROOT, 'timeline.json')))
DUR = TL['duration']
SHOT = {s['id']: s for s in TL['shots']}


def F0(sid):
    return round(SHOT[sid]['start'] * FPS)


def N(sid):
    return round(SHOT[sid]['end'] * FPS) - F0(sid)


def lines(sid):
    out = []
    for ln in SHOT[sid]['lines']:
        out.append(dict(text=ln['text'], s=round(ln['start'] * FPS) - F0(sid), e=round(ln['speech_end'] * FPS) - F0(sid)))
    return out


def word(sid, li, w, occ=1):
    ln = lines(sid)[li]
    t = ln['text'].lower()
    idx = -1
    for _ in range(occ):
        idx = t.find(w.lower(), idx + 1)
    if idx < 0:
        return ln['s']
    return int(ln['s'] + (ln['e'] - ln['s']) * idx / max(len(t), 1))


def T(sid, f):
    return (F0(sid) + f) / FPS


def Tend(sid):
    return SHOT[sid]['end']


def Tstart(sid):
    return SHOT[sid]['start']


R = rng(7)
n_total = ns(DUR) + ns(0.5)
SFX = np.zeros((2, n_total))
MUS = np.zeros((2, n_total))


def put(buf, x, t, g=1.0, p=0.0):
    x = np.asarray(x)
    if x.ndim == 1:
        x = pan(x, p)
    i = ns(t)
    if i >= buf.shape[1]:
        return
    m = min(x.shape[1], buf.shape[1] - i)
    if i < 0:
        return
    buf[:, i:i + m] += x[:, :m] * g


def env_exp(n, tau):
    return np.exp(-np.arange(n) / SR / tau)


# ================================================================ SFX library
def s_slap():
    n = ns(0.35)
    t = np.arange(n) / SR
    crack = bp(R.standard_normal(n), 1500, 7000, 2) * np.exp(-t / 0.012)
    body = lp(R.standard_normal(n), 900, 2) * np.exp(-t / 0.04) * 1.4
    thump = np.sin(TAU * 110 * t * (1 - 0.3 * t)) * np.exp(-t / 0.05)
    wet = bp(R.standard_normal(n), 400, 2500, 2) * np.exp(-t / 0.09) * 0.4 * (1 + np.sin(TAU * 30 * t))
    return fades(crack * 1.3 + body + thump * 0.8 + wet, 0.0002, 0.03) * 0.9


def s_whoosh(dur=0.35, up=True):
    n = ns(dur)
    t = np.arange(n) / SR
    e = np.sin(np.pi * t / dur) ** 2
    nz = R.standard_normal(n)
    out = np.zeros(n)
    f = np.linspace(500, 3000, n) if up else np.linspace(3000, 500, n)
    for k in range(0, n, 2048):
        out[k:k + 2048] = bp(nz[k:k + 2048 + 256], max(f[k] * 0.6, 60), f[k] * 1.6, 1)[:len(out[k:k + 2048])]
    return out * e * 0.6


def s_boom(dur=1.2, size=1.0):
    n = ns(dur)
    t = np.arange(n) / SR
    low = np.sin(TAU * (55 * size ** -0.3) * t * (1 - 0.4 * t / dur)) * np.exp(-t / (0.25 * size))
    nz = lp(R.standard_normal(n), 1200 * size ** -0.4, 2) * np.exp(-t / (0.35 * size))
    crack = bp(R.standard_normal(n), 800, 6000, 2) * np.exp(-t / 0.03)
    return fades(low * 1.2 + nz * 1.4 + crack * 0.8, 0.001, 0.2) * 0.8


def s_explosion():
    n = ns(3.5)
    t = np.arange(n) / SR
    rum = lp(R.standard_normal(n), 180, 4) * np.exp(-t / 1.0) * 5
    mid = lp(R.standard_normal(n), 1500, 2) * np.exp(-t / 0.45) * 1.6
    crack = hp(R.standard_normal(n), 1500) * np.exp(-t / 0.05)
    deb = np.zeros(n)
    for k in range(30):
        tk = R.uniform(0.3, 2.5)
        x = bp(R.standard_normal(ns(0.08)), 2000, 7000, 2) * np.exp(-np.arange(ns(0.08)) / SR / 0.02)
        i = ns(tk)
        deb[i:i + len(x)] += x * 0.3 * np.exp(-tk)
    return fades(rum + mid + crack + deb, 0.001, 0.5) * 0.7


def s_pop():
    n = ns(0.12)
    t = np.arange(n) / SR
    f = 600 * np.exp(-t / 0.03) + 300
    return np.sin(phase(f)) * np.exp(-t / 0.03) * 0.7 + bp(R.standard_normal(n), 2000, 6000) * np.exp(-t / 0.004) * 0.3


def s_boing(f0=180):
    n = ns(0.6)
    t = np.arange(n) / SR
    f = f0 * (1 + 0.6 * np.sin(TAU * 12 * t) * np.exp(-t / 0.2)) * (1 + 0.8 * np.exp(-t / 0.05))
    return np.sin(phase(f)) * np.exp(-t / 0.25) * 0.6


def s_ding(f=1568):
    return glock(f, 0.8, R, 1.5) * 0.8 + glock(f * 1.5, 0.5, R, 1.5) * 0.4


def s_scratch():
    n = ns(0.55)
    t = np.arange(n) / SR
    rate = 1 + 1.6 * np.sin(TAU * 3.5 * t) * np.exp(-t / 0.3)
    nz = R.standard_normal(n)
    y = bp(nz, 300, 3000, 2) * (0.5 + 0.5 * np.abs(np.sin(TAU * 7 * t)))
    tone = np.sin(phase(400 * np.abs(rate) + 50)) * 0.5
    return fades((y * 0.6 + tone * 0.6) * np.exp(-t / 0.4), 0.001, 0.05) * 0.8


def s_slide(f0, f1, dur):
    n = ns(dur)
    t = np.arange(n) / SR
    f = f0 * (f1 / f0) ** (t / dur)
    vib = 1 + 0.01 * np.sin(TAU * 6 * t)
    y = np.sin(phase(f * vib)) + 0.2 * np.sin(2 * phase(f * vib))
    return fades(y * 0.35 * (1 - np.exp(-t / 0.03)), 0.02, 0.1)


def s_thud(size=1.0):
    n = ns(0.6)
    t = np.arange(n) / SR
    return (np.sin(TAU * 70 / size * t) * np.exp(-t / 0.12) + lp(R.standard_normal(n), 500, 2) * np.exp(-t / 0.05)) * 0.9


def s_step(size=1.0):
    n = ns(0.25)
    t = np.arange(n) / SR
    return (np.sin(TAU * 90 / size * t) * np.exp(-t / 0.05) * 0.6 + lp(R.standard_normal(n), 1500 / size, 2) * np.exp(-t / 0.02) * 0.5)


def s_patter():
    n = ns(0.06)
    t = np.arange(n) / SR
    return bp(R.standard_normal(n), 300, 2500, 2) * np.exp(-t / 0.015) * 0.5


def s_splash(dur=0.8, big=1.0):
    n = ns(dur)
    t = np.arange(n) / SR
    e = (1 - np.exp(-t / 0.01)) * np.exp(-t / (0.25 * big))
    y = bp(R.standard_normal(n), 400, 8000, 2) * e
    bl = np.zeros(n)
    for k in range(int(12 * big)):
        tk = R.uniform(0.02, dur * 0.8)
        m = ns(0.05)
        tb = np.arange(m) / SR
        fb = R.uniform(500, 1400) * (1 + 3 * tb)
        x = np.sin(phase(fb)) * np.exp(-tb / 0.015)
        i = ns(tk)
        bl[i:i + m] += x[:max(0, min(m, n - i))] * 0.3
    return (y + bl) * 0.7 * big ** 0.5


def s_bubbles(dur=1.5, dens=14):
    n = ns(dur)
    y = np.zeros(n)
    for k in range(int(dens * dur)):
        tk = R.uniform(0, dur - 0.06)
        m = ns(0.04)
        tb = np.arange(m) / SR
        f = R.uniform(300, 900) * (1 + 6 * tb)
        x = np.sin(phase(f)) * np.sin(np.pi * tb / 0.04)
        i = ns(tk)
        y[i:i + m] += x * 0.25
    return y


def s_wind(dur=3.0):
    n = ns(dur)
    t = np.arange(n) / SR
    e = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 0.7
    y = bp(R.standard_normal(n), 200, 1500, 1) * e * (0.6 + 0.4 * smooth_noise(n, R, 1.5))
    return y * 0.7


def s_growl(dur=1.0):
    n = ns(dur)
    t = np.arange(n) / SR
    f = 70 + 15 * smooth_noise(n, R, 8)
    y = np.zeros(n)
    ph = phase(f)
    for k in range(1, 30):
        y += np.sin(k * ph) / k
    y = lp(y, 900, 2) * (0.6 + 0.4 * smooth_noise(n, R, 25))
    y += bp(R.standard_normal(n), 200, 1200, 1) * 0.4
    e = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 0.4
    return y * e * 0.5


def s_whirr(dur=1.0, f=220):
    n = ns(dur)
    t = np.arange(n) / SR
    y = np.sign(np.sin(phase(f * (1 + 0.3 * t / dur)))) * 0.15 + np.sin(phase(f * 2)) * 0.2
    return lp(y, 2500) * fades(np.ones(n), 0.05, 0.1) * 0.5


def s_brr(dur=1.2):
    n = ns(dur)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for k in np.arange(0, dur, 0.045):
        m = ns(0.03)
        i = ns(k)
        x = bp(R.standard_normal(m), 1500, 5000) * np.exp(-np.arange(m) / SR / 0.008)
        y[i:i + m] += x[:max(0, min(m, n - i))]
    return y * 0.5


def s_zip(dur=0.8):
    n = ns(dur)
    t = np.arange(n) / SR
    y = np.zeros(n)
    rate = 40 + 60 * t / dur
    tk = 0
    while tk < dur - 0.01:
        m = ns(0.008)
        i = ns(tk)
        y[i:i + m] += hp(R.standard_normal(m), 3000)[:max(0, min(m, n - i))] * 0.4
        tk += 1 / (40 + 80 * tk / dur)
    return y


def s_tink():
    return glock(2637, 0.6, R, 0.8) * 0.7 + glock(3951, 0.3, R, 0.8) * 0.3


def s_splat():
    n = ns(0.3)
    t = np.arange(n) / SR
    return (lp(R.standard_normal(n), 1200, 2) * np.exp(-t / 0.05) * 1.2 + np.sin(TAU * 120 * t) * np.exp(-t / 0.04)) * 0.7


def s_boo(dur=2.0):
    n = ns(dur)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for v in range(12):
        f = R.uniform(110, 220)
        ph = phase(f * (1 - 0.15 * t / dur) * (1 + 0.01 * smooth_noise(n, R, 5)))
        x = np.zeros(n)
        for k in range(1, 12):
            x += np.sin(k * ph) / k
        x = bp(x, 250, 900, 1)
        on = R.uniform(0, 0.4)
        e = np.clip((t - on) / 0.2, 0, 1) * np.clip((dur - t) / 0.4, 0, 1)
        y += x * e
    return y * 0.12


def s_murmur(dur):
    n = ns(dur)
    return bp(R.standard_normal(n), 250, 1800, 2) * (0.5 + 0.5 * smooth_noise(n, R, 4)) * 0.12


def s_tick():
    n = ns(0.03)
    return hp(R.standard_normal(n), 3000) * np.exp(-np.arange(n) / SR / 0.004) * 0.25


def s_sad_trombone():
    out = np.zeros(ns(3.0))
    notes = [(m2f(58), 0.0, 0.42), (m2f(57), 0.45, 0.42), (m2f(56), 0.9, 0.42), (m2f(55), 1.35, 1.3)]
    for f, t0, d in notes:
        x = brass(f, d, 0.7, R, 'soft', scoop=-30)
        if d > 1:
            n = len(x)
            t = np.arange(n) / SR
            x = brass(f, d, 0.7, R, 'soft', scoop=-30) * (1 + 0.0 * t)
            x = x * (1 + 0.25 * np.sin(TAU * 5.5 * t) * np.clip((t - 0.2) / 0.3, 0, 1))
        i = ns(t0)
        out[i:i + len(x)] += x[:len(out) - i]
    return out * 0.6


def s_fanfare():
    out = np.zeros((2, ns(2.2)))
    seq = [(72, 0, .14), (72, .15, .14), (72, .3, .14), (77, .45, .9)]
    for m, t0, d in seq:
        for mm in (m, m - 5 if m == 77 else m - 12):
            x = brass(m2f(mm), d, 0.85, R, 'stab')
            put(out, x, t0, 0.35, 0.0)
    return out





def E(n, tau):
    return np.exp(-np.arange(n) / SR / tau)


def t_thunder(dur=5.0, close=1.0):
    n = ns(dur)
    t = np.arange(n) / SR
    crack = hp(R.standard_normal(n), 900) * E(n, 0.05) * close * (1 - np.exp(-t / 0.004))
    roll = lp(R.standard_normal(n), 260, 2) * (0.6 + 0.4 * smooth_noise(n, R, 6)) * np.exp(-t / (1.6 * dur / 5))
    roll *= 1 - np.exp(-t / 0.15)
    sub = lp(R.standard_normal(n), 70, 2) * np.exp(-t / 1.2) * 3
    y = crack * 0.6 + roll * 3.0 + sub
    return fades(y, 0.001, 0.8) * 0.6




def t_rain(dur):
    n = ns(dur)
    y = bp(R.standard_normal(n), 1500, 9000, 1) * 0.12 + lp(R.standard_normal(n), 600, 1) * 0.15
    drops = np.zeros(n)
    for k in range(int(dur * 60)):
        i = R.integers(0, n - ns(0.02))
        m = ns(0.02)
        drops[i:i + m] += hp(R.standard_normal(m), 2500) * E(m, 0.003) * R.uniform(0.1, 0.4)
    y = y * (0.8 + 0.2 * smooth_noise(n, R, 0.5)) + drops
    return np.stack([y, np.roll(y, ns(0.013)) * 0.95 + bp(R.standard_normal(n), 1500, 9000, 1) * 0.04])




def t_roar(dur=2.0, f0=95, rough=1.0, bright=1.0):
    """big theropod roar: buzzy glottal source with jitter, sweeping formants, growl AM, breath noise"""
    n = ns(dur)
    t = np.arange(n) / SR
    u = t / dur
    cont = np.clip(u / 0.12, 0, 1) * (1 - np.clip((u - 0.6) / 0.4, 0, 1) ** 1.5)
    f = f0 * (0.8 + 0.45 * np.sin(np.pi * np.clip(u * 1.1, 0, 1))) * (1 + 0.04 * smooth_noise(n, R, 30) * rough)
    ph = phase(f)
    src = np.zeros(n)
    for k in range(1, 60):
        src += np.sin(k * ph + R.uniform(0, TAU)) / k ** 0.9
    am = 1 + 0.5 * rough * np.sin(phase(28 + 10 * smooth_noise(n, R, 3)))
    src *= am
    noise = R.standard_normal(n) * 0.9
    x = src * 0.5 + noise * rough * 0.5
    y = np.zeros(n)
    fm = 1 + 0.25 * np.sin(np.pi * u)
    for fc, q, g in ((380, 3, 1.2), (900, 4, 1.0), (1900, 5, 0.6 * bright), (3200, 6, 0.3 * bright)):
        blk = 4096
        for k in range(0, n, blk):
            seg = x[k:k + blk + 512]
            yy = reson(seg, fc * fm[min(k, n - 1)], q)
            y[k:k + blk] += yy[:len(y[k:k + blk])] * g
    y = lp(y, 5000) + lp(src, 300) * 0.6
    y = np.tanh(y * 1.5 / max(1e-6, np.std(y) * 3)) * cont
    return fades(y, 0.02, 0.2) * 0.8




def t_hit(size=1.0):
    """cinematic impact: sub drop + body + crack + tail"""
    n = ns(3.0 * size)
    t = np.arange(n) / SR
    sub = np.sin(phase(35 + 70 * np.exp(-t / 0.08))) * np.exp(-t / (0.7 * size)) * 1.4
    body = lp(R.standard_normal(n), 600, 2) * np.exp(-t / 0.15) * 1.5
    crack = bp(R.standard_normal(n), 1500, 8000, 2) * np.exp(-t / 0.02) * 0.8
    tail = bp(R.standard_normal(n), 200, 3000, 1) * np.exp(-t / (0.9 * size)) * 0.25
    return fades(sub + body + crack + tail, 0.0005, 0.4) * 0.8




def t_crunch():
    n = ns(0.18)
    y = np.zeros(n)
    for k in range(6):
        i = R.integers(0, n - ns(0.02))
        m = ns(0.02)
        y[i:i + m] += bp(R.standard_normal(m), 1200, 6000, 2) * E(m, 0.004) * R.uniform(0.3, 1)
    return y * 0.6




def t_rustle(dur=0.6):
    n = ns(dur)
    t = np.arange(n) / SR
    e = np.sin(np.pi * t / dur) ** 1.5 * (0.6 + 0.4 * smooth_noise(n, R, 20))
    return bp(R.standard_normal(n), 1500, 8000, 2) * e * 0.4




def t_chirp():
    m = ns(0.12)
    tb = np.arange(m) / SR
    f = R.uniform(2500, 4200) * (1 + 0.3 * np.sin(TAU * R.uniform(20, 40) * tb))
    return np.sin(phase(f)) * np.sin(np.pi * tb / 0.12) ** 2 * 0.15




def t_insects(dur):
    n = ns(dur)
    t = np.arange(n) / SR
    y = bp(R.standard_normal(n), 4500, 7000, 2) * (0.5 + 0.5 * np.sin(TAU * 17 * t) ** 2) * 0.05
    return y




def t_rumble(dur, rise=True):
    n = ns(dur)
    t = np.arange(n) / SR
    e = (t / dur) ** 2 if rise else np.exp(-t / dur)
    y = lp(R.standard_normal(n), 120, 2) * 3 + bp(R.standard_normal(n), 200, 2500, 1) * (t / dur) ** 3 * 0.6
    return y * e * 0.6




# ================================================================ MUSIC

# ================================================================ MUSIC
BPM = 112
BEAT = 60 / BPM
KEY = 65  # F


def chord_notes(root, minor=False):
    return [root, root + (3 if minor else 4), root + 7]


PROG = [(0, False), (5, False), (7, False), (0, False), (9, True), (5, False), (7, False), (0, False)]
MEL = [  # (beat offset in bar, semitone over key, length beats) per bar, 8 bars
    [(0, 12, .5), (.5, 14, .5), (1, 16, 1), (2, 12, .5), (3, 7, 1)],
    [(0, 9, .5), (.5, 12, .5), (1, 17, 1), (2.5, 16, .5), (3, 14, 1)],
    [(0, 14, .5), (.5, 16, .5), (1, 19, 1), (2, 17, .5), (2.5, 16, .5), (3, 14, 1)],
    [(0, 12, 1.5), (2, 7, .5), (2.5, 9, .5), (3, 12, 1)],
    [(0, 16, .5), (.5, 14, .5), (1, 12, 1), (2, 9, 1), (3, 12, 1)],
    [(0, 17, .5), (.5, 16, .5), (1, 14, 1), (2, 12, .5), (3, 9, 1)],
    [(0, 14, .5), (.5, 12, .5), (1, 11, .5), (1.5, 14, .5), (2, 19, 1.5)],
    [(0, 17, .5), (1, 16, .5), (2, 12, 1.5)],
]


def bouncy(t0, t1, intensity=1.0, seed=0):
    """Oompah tuba + pizzicato + glock tune + brush snare, from t0 to t1 (seconds)."""
    out = np.zeros((2, ns(t1 - t0) + ns(3)))
    r = rng(seed)
    bar = 4 * BEAT
    nb = int((t1 - t0) / bar) + 1
    for b in range(nb):
        tb = b * bar
        root, minor = PROG[b % 8]
        cn = chord_notes(KEY + root, minor)
        for beat in range(4):
            tt_ = tb + beat * BEAT
            if tt_ > t1 - t0:
                break
            if beat % 2 == 0:
                bn = KEY - 24 + root + (0 if beat == 0 else 7)
                put(out, brass(m2f(bn), BEAT * 0.55, 0.7, r, 'tuba'), tt_, 0.5 * intensity, -0.1)
            else:
                for m in cn:
                    put(out, pluck(m2f(m - 12), 0.5, r, 0.4, 0.5), tt_, 0.18 * intensity, 0.3)
            put(out, brush(0.5, r, 0.3, beat % 2 == 1), tt_, 0.5 * intensity, 0.2)
            if beat % 2 == 1:
                put(out, snare(0.35, r, 0.25), tt_, 0.18 * intensity, 0.1)
        if b % 16 >= 4:  # tune enters after 4 bars
            for off, semi, ln in MEL[b % 8]:
                t_ = tb + off * BEAT
                if t_ < t1 - t0:
                    put(out, glock(m2f(KEY + semi), 0.6, r, 1.0), t_, 0.22 * intensity, -0.25)
                    put(out, pluck(m2f(KEY + semi), 0.5, r, 0.5, 0.7), t_, 0.18 * intensity, -0.3)
    n = ns(t1 - t0)
    out = out[:, :n]
    fo = min(ns(0.08), n)
    out[:, n - fo:] *= np.linspace(1, 0, fo)[None, :]
    return out


def epic(t0, t1, seed=1, cut=True):
    out = np.zeros((2, ns(t1 - t0) + ns(4)))
    r = rng(seed)
    dur = t1 - t0
    chords = [[53, 60, 65, 69], [51, 58, 63, 67], [49, 56, 61, 65], [48, 55, 60, 64, 67]]
    seg = dur / len(chords)
    for i, c in enumerate(chords):
        put(out, pad([m2f(m) for m in c], seg + 0.3, 0.6 + i * 0.12, r, 0.4, 0.4, 1400 + i * 300), i * seg, 0.9)
        put(out, timpani(m2f(41 + (i % 2) * 7), 0.8, r), i * seg, 0.7)
        for k in range(3):
            put(out, brass(m2f(c[-1] - 12), seg * 0.3, 0.6 + i * 0.1, r, 'horn'), i * seg + k * seg / 3, 0.2)
    for s_ in snare_roll(dur - 1.5, dur - 0.02, 0.2, 0.9, r):
        put(out, snare(s_[1], r, 0.2, buzz=True), s_[0], 0.25)
    n = ns(dur)
    out = out[:, :n]
    if cut:
        out[:, -ns(0.02):] *= np.linspace(1, 0, ns(0.02))[None, :]
    return out


def somber(t0, t1, seed=3):
    dur = t1 - t0
    out = np.zeros((2, ns(dur) + ns(2)))
    r = rng(seed)
    chords = [[50, 57, 62, 65], [46, 53, 58, 62], [48, 55, 60, 63], [45, 52, 57, 61]]
    seg = dur / 4
    for i, c in enumerate(chords):
        put(out, pad([m2f(m) for m in c], seg + 0.5, 0.45, r, 1.2, 1.0, 700), i * seg, 0.8)
    return out[:, :ns(dur)]


def disco(t0, t1, seed=5):
    dur = t1 - t0
    out = np.zeros((2, ns(dur) + ns(1)))
    r = rng(seed)
    b = 60 / 124
    k = 0
    while k * b / 2 < dur:
        t_ = k * b / 2
        if k % 2 == 0:
            n_ = ns(0.3)
            tt2 = np.arange(n_) / SR
            kick = np.sin(phase(50 + 120 * np.exp(-tt2 / 0.03))) * np.exp(-tt2 / 0.15)
            put(out, kick, t_, 0.6)
        else:
            put(out, hp(r.standard_normal(ns(0.06)), 7000) * np.exp(-np.arange(ns(0.06)) / SR / 0.02), t_, 0.25, 0.3)
            put(out, pluck(m2f(41 + (12 if (k // 2) % 2 else 0)), 0.7, r, 0.3, 0.8), t_, 0.35)
        k += 1
    return out[:, :ns(dur)]


