"""Funny sounds made from scratch (shared by the 3D Shorts)."""
import numpy as np
from scipy import signal
from lib_audio import *


def tn(n):
    return np.arange(n) / SR


# ================================================================ new comedic SFX
def s_squawk(dur=0.7, f0=320):
    n = ns(dur)
    t = tn(n)
    f = f0 * (1 + 0.25 * np.exp(-t / 0.05)) * (1 - 0.3 * t / dur)
    ph = phase(f)
    y = np.zeros(n)
    for k in range(1, 25):
        y += np.sin(k * ph) / k
    y *= 1 + 0.6 * np.sin(TAU * 38 * t)
    y = bp(y, 500, 3200, 2) + bp(R.standard_normal(n), 900, 3000, 2) * 0.15
    e = np.clip(t / 0.02, 0, 1) * np.exp(-t / (dur * 0.5))
    return fades(y * e, 0.002, 0.05) * 0.5


def s_flap(size=1.0):
    n = ns(0.45)
    t = tn(n)
    e = np.clip(t / 0.04, 0, 1) * np.exp(-t / (0.11 * size))
    y = lp(R.standard_normal(n), 380 / size ** 0.3, 2) * e * 2.2
    y += bp(R.standard_normal(n), 900, 4000, 1) * e * 0.12
    return fades(y, 0.002, 0.05) * 0.8


def s_gulp(size=1.0):
    n = ns(0.5)
    t = tn(n)
    f = (260 / size ** 0.4) * np.exp(-t / 0.12) + 70
    y = np.sin(phase(f)) * np.exp(-t / 0.13) * np.clip(t / 0.01, 0, 1)
    y += lp(R.standard_normal(n), 600, 2) * np.exp(-t / 0.05) * 0.4
    n2 = ns(0.12)
    t2 = tn(n2)
    b = np.sin(phase(500 + 900 * t2 / 0.12)) * np.sin(np.pi * t2 / 0.12) * 0.35
    out = np.zeros(n + ns(0.3))
    out[:n] += y
    out[ns(0.28):ns(0.28) + n2] += b
    return out * 0.8


def s_buzzer(dur=0.7):
    n = ns(dur)
    t = tn(n)
    y = np.sign(np.sin(TAU * 110 * t)) * 0.5 + np.sign(np.sin(TAU * 116.5 * t)) * 0.5
    return fades(lp(y, 2200, 2) * 0.3, 0.005, 0.04)


def s_notif():
    out = np.zeros(ns(0.6))
    for f, t0 in ((1318.5, 0.0), (1760, 0.11)):
        x = glock(f, 0.7, R, 0.45)
        put_ = out[ns(t0):ns(t0) + len(x)]
        put_ += x[:len(put_)] * 0.6
    return out


def s_twang():
    n = ns(1.2)
    t = tn(n)
    f = 82 * (1 + 0.06 * np.sin(TAU * 5 * t) * np.clip(t / 0.3, 0, 1)) * (1 + 0.12 * np.clip(t / 0.25, 0, 1))
    ph = phase(f)
    y = np.zeros(n)
    for k in range(1, 18):
        y += np.sin(k * ph) / k ** 1.1 * np.exp(-t * k / 2.5)
    return lp(y, 3000) * np.exp(-t / 0.6) * 0.45


def s_siren(dur=1.8):
    n = ns(dur)
    t = tn(n)
    f = np.where((t // 0.3) % 2 == 0, 760, 980) * (1 + 0.01 * np.sin(TAU * 7 * t))
    f = lp(f.astype(float), 40, 1)
    y = np.sin(phase(f)) + 0.3 * np.sin(2 * phase(f))
    return fades(y * 0.22, 0.03, 0.2)


def s_beep():
    n = ns(0.22)
    t = tn(n)
    return fades(lp(np.sign(np.sin(TAU * 1050 * t)), 3500) * 0.18, 0.004, 0.01)


def s_creak(dur=0.8):
    n = ns(dur)
    t = tn(n)
    rate = 35 + 25 * np.sin(np.pi * t / dur)
    imp = np.zeros(n)
    tk = 0.0
    while tk < dur:
        imp[min(ns(tk), n - 1)] = 1.0
        tk += 1 / (35 + 25 * np.sin(np.pi * tk / dur))
    y = reson(imp, 520, 18) + reson(imp, 1150, 14) * 0.6 + reson(imp, 2300, 10) * 0.3
    return fades(y * np.sin(np.pi * t / dur) * 0.6, 0.01, 0.05)


def s_coo():
    n = ns(1.1)
    t = tn(n)
    f = 420 * (1 + 0.08 * np.sin(np.pi * t / 1.1)) * (1 - 0.06 * t)
    am = np.clip(np.sin(np.pi * np.clip((t - 0.0) / 0.35, 0, 1)), 0, 1) * 0.9
    am += np.clip(np.sin(np.pi * np.clip((t - 0.38) / 0.25, 0, 1)), 0, 1) * 0.6
    am += np.clip(np.sin(np.pi * np.clip((t - 0.65) / 0.4, 0, 1)), 0, 1) * 0.75
    y = np.sin(phase(f)) + 0.25 * np.sin(2 * phase(f)) + lp(R.standard_normal(n), 900) * 0.15
    return lp(y * am, 1400, 2) * 0.35


def s_vineboom(size=1.0):
    n = ns(1.6)
    t = tn(n)
    f = 52 * size ** -0.2 * (1 + 1.4 * np.exp(-t / 0.03))
    y = np.sin(phase(f)) * np.exp(-t / 0.55)
    y += lp(R.standard_normal(n), 300, 2) * np.exp(-t / 0.06) * 1.0
    y = np.tanh(y * 2.5) / 1.1
    return fades(y, 0.001, 0.3) * 0.9


def s_cheer(dur=2.5):
    n = ns(dur)
    t = tn(n)
    e = np.clip(t / 0.25, 0, 1) * np.clip((dur - t) / 0.8, 0, 1)
    y = bp(R.standard_normal(n), 500, 3500, 2) * (0.7 + 0.3 * smooth_noise(n, R, 6)) * 0.5
    for k in range(10):
        f0 = R.uniform(500, 900)
        on = R.uniform(0, dur * 0.6)
        m = ns(R.uniform(0.4, 0.9))
        tt_ = tn(m)
        w = np.sin(phase(f0 * (1 + 0.4 * np.sin(np.pi * tt_ / tt_[-1])))) * np.sin(np.pi * tt_ / tt_[-1]) * 0.12
        i = ns(on)
        y[i:i + m] += w[:max(0, min(m, n - i))]
    for k in range(int(dur * 25)):
        i = ns(R.uniform(0, dur - 0.05))
        x = bp(R.standard_normal(ns(0.03)), 800, 5000) * np.exp(-tn(ns(0.03)) / 0.006) * 0.4
        y[i:i + len(x)] += x
    return y * e


def s_snap():
    n = ns(0.18)
    t = tn(n)
    return (bp(R.standard_normal(n), 1200, 6000, 2) * np.exp(-t / 0.01) * 1.2 + np.sin(TAU * 180 * t) * np.exp(-t / 0.03)) * 0.7


# ================================================================ argento SFX
def s_fart(dur=1.2, f0=70, wet=0.5):
    n = ns(dur)
    t = tn(n)
    f = f0 * (1 + 0.35 * np.sin(TAU * 3.1 * t) + 0.2 * R.standard_normal(n).cumsum() / np.sqrt(n) * 3)
    ph = phase(np.clip(f, 30, 400))
    y = np.sign(np.sin(ph)) * 0.6 + np.sin(ph)
    y = lp(y, 900, 2) + bp(R.standard_normal(n), 200, 1200, 2) * wet * 0.6
    e = np.clip(t / 0.03, 0, 1) * np.clip((dur - t) / 0.15, 0, 1)
    return fades(y * e, 0.005, 0.05) * 0.55


def s_buzz(dur=2.0):
    n = ns(dur)
    t = tn(n)
    f = 210 * (1 + 0.08 * np.sin(TAU * 1.7 * t) + 0.05 * np.sin(TAU * 4.3 * t))
    ph = phase(f)
    y = sum(np.sin(k * ph) / k for k in range(1, 12))
    y = bp(y, 300, 3000, 2) * (0.6 + 0.4 * np.sin(TAU * 0.9 * t) ** 2)
    return fades(y, 0.05, 0.1) * 0.3


# ================================================================ extra SFX (theri)
def s_bleat(dur=0.8, f0=520):
    n = ns(dur)
    t = tn(n)
    f = f0 * (1 + 0.04 * np.sin(TAU * 7 * t)) * (1 - 0.1 * t / dur)
    am = 0.6 + 0.4 * np.sign(np.sin(TAU * 11 * t))
    y = sum(np.sin(k * phase(f)) / k for k in range(1, 10)) * am
    y = bp(y, 400, 3500, 2)
    return fades(y * np.clip(t / 0.03, 0, 1) * np.exp(-t / (dur * 0.6)), 0.005, 0.08) * 0.35


def s_sizzle(dur=1.5):
    n = ns(dur)
    t = tn(n)
    y = bp(R.standard_normal(n), 3000, 9000, 2) * (0.5 + 0.5 * smooth_noise(n, R, 30))
    for k in range(int(dur * 30)):
        i = ns(R.uniform(0, dur - 0.02))
        y[i:i + ns(0.01)] += bp(R.standard_normal(ns(0.01)), 2000, 8000) * 1.5
    return fades(y * 0.18, 0.05, 0.3)


def s_squeak(f0=1400):
    n = ns(0.16)
    t = tn(n)
    f = f0 * (1 + 0.35 * np.sin(np.pi * t / 0.16))
    return fades(np.sin(phase(f)) * np.sin(np.pi * t / 0.16) * 0.25, 0.003, 0.02)


def s_poof():
    n = ns(0.6)
    t = tn(n)
    y = lp(R.standard_normal(n), 1800, 2) * np.clip(t / 0.02, 0, 1) * np.exp(-t / 0.12)
    return fades(y * 0.9, 0.002, 0.1) + np.pad(s_pop(), (0, max(0, n - len(s_pop()))))[:n] * 0.5


def s_rewind(dur=0.6):
    n = ns(dur)
    t = tn(n)
    f = 300 + 2600 * (t / dur) ** 2
    y = np.sign(np.sin(phase(f))) * 0.3 + bp(R.standard_normal(n), 1000, 5000) * 0.2
    return fades(lp(y, 5000) * 0.35, 0.01, 0.05)


def s_fallwhistle(dur=0.55):
    n = ns(dur); t = tn(n)
    f = 2400 - 1500 * (t / dur) ** 1.3
    y = np.sin(phase(f)) * np.clip(t / 0.05, 0, 1) * (0.4 + 0.6 * t / dur)
    return fades(y * 0.55 + s_whoosh(dur, False)[:n] * 0.6, 0.01, 0.02)


def s_dirtrain(dur=0.9):
    n = ns(dur); y = np.zeros(n); rr = np.random.default_rng(4)
    for k in range(60):
        i = int(rr.uniform(0.02, dur - 0.05) * SR * (rr.uniform(0, 1) ** 0.6))
        b = hp(rr.standard_normal(ns(0.012)), 1800, 2) * np.exp(-np.arange(ns(0.012)) / (SR * 0.003))
        y[i:i + len(b)] += b * rr.uniform(0.2, 0.7)
    return fades(y * 0.6, 0.002, 0.2)


def s_skid(dur=0.8, f0=1050):
    """sofa on a forest floor: rubbery squeal over scraping dirt"""
    n = ns(dur); t = tn(n); f = f0 * (1 - .28 * t / dur) * (1 + .03 * np.sin(TAU * 23 * t)); y = np.sin(phase(f)) + .5 * np.sin(2.02 * phase(f))
    return fades(y * .22 + hp(R.standard_normal(n), 900, 1) * .20 * (1 - .5 * t / dur), .03, .15)


def s_engine(dur=1.2, f0=62, f1=190):
    """little go-kart engine revving up"""
    n = ns(dur); t = tn(n) / dur; f = f0 + (f1 - f0) * t ** .7 * (1 + .04 * np.sin(TAU * 9 * t)); p = phase(f); y = signal.sawtooth(p) * (.6 + .4 * np.sin(p / 2)) + .4 * signal.sawtooth(2.01 * p)
    return fades(np.tanh(lp(y, 1900, 2) * 1.6) * .42 * (.5 + .5 * t), .03, .12)


def s_tear(dur=0.35):
    n = ns(dur); t = tn(n); y = hp(R.standard_normal(n), 1500, 2) * (.35 + .65 * (signal.square(TAU * 46 * t * (1 + t)) > 0))
    return fades(y * .5, .004, .08)


def s_sand(dur=2.2):
    """hiss that swells into a rumble"""
    n = ns(dur); t = tn(n) / dur; e = np.clip(t / .45, 0, 1) ** 1.6 * np.clip((1 - t) / .3, 0, 1)
    return fades((hp(R.standard_normal(n), 2200, 1) * .25 + lp(R.standard_normal(n), 170, 2) * 2.2) * e, .05, .2)


def s_brake(dur=0.7):
    n = ns(dur); t = tn(n); f = 1900 - 500 * (t / dur) ** 2 + 25 * np.sin(TAU * 31 * t); return fades((np.sin(phase(f)) + .4 * np.sin(phase(f * 1.5))) * .24 * np.clip(1.2 - t / dur, 0, 1), .02, .15)


def riser(dur, m0=60, m1=84):
    """growing-up slide: he changes, the note climbs"""
    n = ns(dur); t = tn(n) / dur; f = 440 * 2 ** ((m0 + (m1 - m0) * t ** 1.6 - 69) / 12) * (1 + .012 * np.sin(TAU * 7 * t * dur))
    y = np.sin(phase(f)) + .35 * np.sin(2 * phase(f)) + .15 * np.sin(3 * phase(f))
    return fades(y * (.25 + .75 * t) * .30, .04, .03)


def s_quack(f0=215, dur=.30, bend=.18, g=1.0):
    """Duck: buzzy reed through a honking nose, pitch falls, mouth opens then shuts."""
    n = ns(dur); t = tn(n); u = t / dur; f = f0 * (1 + bend * np.exp(-u * 5) - .20 * u ** 2) * (1 + .012 * np.sin(TAU * 60 * t)); ph = phase(f)
    y = sum(np.sin(k * ph + .3 * k) / k ** .55 for k in range(1, 30)); y *= .75 + .25 * np.sin(ph / 2); y += R.standard_normal(n) * .5
    op = np.clip(u / .18, 0, 1) * np.clip((1 - u) / .35, 0, 1); lo = bp(y, 750, 1350, 2); hi = bp(y, 1900, 2900, 2)
    y = lo * (.5 + .7 * op) + hi * (.15 + .9 * op) + lp(y, 450, 2) * .20; return fades(np.tanh(y * .9) * np.clip(u / .05, 0, 1) * np.clip((1 - u) / .22, 0, 1) ** .7 * .75 * g, .003, .03)


def s_zap(dur=.45):
    n = ns(dur); t = tn(n); y = signal.sawtooth(TAU * 120 * t) * (R.standard_normal(n) > .2) + .5 * np.sin(phase(1800 * np.exp(-t / .12) + 200)); return fades(hp(y, 300, 1) * np.exp(-t / .16) * .45, .002, .05)


def s_hum(dur=1.7):
    n = ns(dur); t = tn(n); return fades((np.sin(TAU * 196 * t) + .5 * np.sin(TAU * 294.6 * t) + .3 * np.sin(TAU * 392 * t)) * (.6 + .4 * np.sin(TAU * 7 * t)) * .14, .05, .15)


def s_paper(dur=.22):
    n = ns(dur); t = tn(n); return fades(bp(R.standard_normal(n), 1500, 7500, 2) * (.4 + .6 * np.abs(np.sin(TAU * 27 * t))) * np.sin(np.pi * t / dur) * .7, .004, .04)


def s_shutter():
    y = np.zeros(ns(.35)); a = s_snap(); y[:len(a)] += a * .7; y[ns(.09):ns(.09) + len(a)] += a * .5; n = ns(.25); y[ns(.02):ns(.02) + n] += np.sin(TAU * 5200 * tn(n)) * np.exp(-tn(n) / .05) * .10; return y


def s_croak(f0=95, dur=.32):
    n = ns(dur); t = tn(n); e = np.clip(np.sin(TAU * 22 * t), 0, 1); y = signal.sawtooth(phase(f0 * (1 + .5 * t / dur))); return fades(bp(y, 350, 1700, 2) * e * 1.1 * np.sin(np.pi * t / dur), .005, .05)


def s_chomp(size=1.0):
    n = ns(.6); y = np.zeros(n); a = s_snap(); y[:len(a)] += a * 1.3; b = s_thud(size); m = min(n, len(b)); y[:m] += b[:m]; return y


def under(x, fc=900):
    return lp(x, fc, 2) * 1.5
