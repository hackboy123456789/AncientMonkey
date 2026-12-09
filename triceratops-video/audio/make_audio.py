"""Triceratops: synthesized SFX + original epic documentary score, ducked under the voice -> audio/mix.wav (48 kHz stereo)."""
import json, os, sys
import numpy as np
from scipy import signal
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
    return [dict(text=l['text'], s=round(l['start'] * FPS) - F0(sid), e=round(l['speech_end'] * FPS) - F0(sid)) for l in SHOT[sid]['lines']]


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


def Ts(sid):
    return SHOT[sid]['start']


def Te(sid):
    return SHOT[sid]['end']


R = rng(11)
n_total = ns(DUR) + ns(0.5)
SFX = np.zeros((2, n_total))
MUS = np.zeros((2, n_total))


def put(buf, x, t, g=1.0, p=0.0):
    x = np.asarray(x)
    if x.ndim == 1:
        x = pan(x, p)
    i = ns(t)
    if i >= buf.shape[1] or i < 0:
        return
    m = min(x.shape[1], buf.shape[1] - i)
    buf[:, i:i + m] += x[:, :m] * g


def E(n, tau):
    return np.exp(-np.arange(n) / SR / tau)


# ================================================================ SFX library
def s_thunder(dur=5.0, close=1.0):
    n = ns(dur)
    t = np.arange(n) / SR
    crack = hp(R.standard_normal(n), 900) * E(n, 0.05) * close * (1 - np.exp(-t / 0.004))
    roll = lp(R.standard_normal(n), 260, 2) * (0.6 + 0.4 * smooth_noise(n, R, 6)) * np.exp(-t / (1.6 * dur / 5))
    roll *= 1 - np.exp(-t / 0.15)
    sub = lp(R.standard_normal(n), 70, 2) * np.exp(-t / 1.2) * 3
    y = crack * 0.6 + roll * 3.0 + sub
    return fades(y, 0.001, 0.8) * 0.6


def s_rain(dur):
    n = ns(dur)
    y = bp(R.standard_normal(n), 1500, 9000, 1) * 0.12 + lp(R.standard_normal(n), 600, 1) * 0.15
    drops = np.zeros(n)
    for k in range(int(dur * 60)):
        i = R.integers(0, n - ns(0.02))
        m = ns(0.02)
        drops[i:i + m] += hp(R.standard_normal(m), 2500) * E(m, 0.003) * R.uniform(0.1, 0.4)
    y = y * (0.8 + 0.2 * smooth_noise(n, R, 0.5)) + drops
    return np.stack([y, np.roll(y, ns(0.013)) * 0.95 + bp(R.standard_normal(n), 1500, 9000, 1) * 0.04])


def s_step(size=1.0, vel=1.0):
    n = ns(0.7)
    t = np.arange(n) / SR
    f = (55 / size) * (1 + 0.5 * np.exp(-t / 0.03))
    body = np.sin(phase(f)) * np.exp(-t / (0.12 * size))
    thud = lp(R.standard_normal(n), 400 / size, 2) * np.exp(-t / 0.04) * 1.2
    grit = bp(R.standard_normal(n), 800, 4000, 2) * np.exp(-t / 0.03) * 0.25
    return fades(body * 1.3 + thud + grit, 0.0005, 0.05) * vel * 0.8


def s_roar(dur=2.0, f0=95, rough=1.0, bright=1.0):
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


def s_bellow(dur=1.4):
    return s_roar(dur, 55, 0.6, 0.4)


def s_snort():
    n = ns(0.5)
    t = np.arange(n) / SR
    e = np.sin(np.pi * np.clip(t / 0.5, 0, 1)) ** 0.5 * np.exp(-t / 0.25)
    return bp(R.standard_normal(n), 250, 2500, 2) * e * 0.9


def s_whoosh(dur=0.5, up=True):
    n = ns(dur)
    t = np.arange(n) / SR
    e = np.sin(np.pi * t / dur) ** 2
    nz = R.standard_normal(n)
    out = np.zeros(n)
    f = np.geomspace(300, 3000, n) if up else np.geomspace(3000, 300, n)
    blk = 2048
    for k in range(0, n, blk):
        out[k:k + blk] = bp(nz[k:k + blk + 256], max(f[k] * 0.6, 60), min(f[k] * 1.6, 20000), 1)[:len(out[k:k + blk])]
    return out * e * 0.7


def s_hit(size=1.0):
    """cinematic impact: sub drop + body + crack + tail"""
    n = ns(3.0 * size)
    t = np.arange(n) / SR
    sub = np.sin(phase(35 + 70 * np.exp(-t / 0.08))) * np.exp(-t / (0.7 * size)) * 1.4
    body = lp(R.standard_normal(n), 600, 2) * np.exp(-t / 0.15) * 1.5
    crack = bp(R.standard_normal(n), 1500, 8000, 2) * np.exp(-t / 0.02) * 0.8
    tail = bp(R.standard_normal(n), 200, 3000, 1) * np.exp(-t / (0.9 * size)) * 0.25
    return fades(sub + body + crack + tail, 0.0005, 0.4) * 0.8


def s_clash():
    """horn-on-horn / bone knock + scrape"""
    n = ns(0.9)
    t = np.arange(n) / SR
    knock = modal(0.9, [(310, 1.0, 0.06), (520, 0.7, 0.05), (880, 0.4, 0.03), (1450, 0.3, 0.02)], R)
    scrape = bp(R.standard_normal(n), 600, 3500, 2) * (np.clip((t - 0.05) / 0.05, 0, 1) * np.exp(-t / 0.25)) * 0.4
    thud = lp(R.standard_normal(n), 300, 2) * np.exp(-t / 0.06)
    return fades(knock * 1.2 + scrape + thud, 0.0003, 0.1) * 0.9


def s_crunch():
    n = ns(0.18)
    y = np.zeros(n)
    for k in range(6):
        i = R.integers(0, n - ns(0.02))
        m = ns(0.02)
        y[i:i + m] += bp(R.standard_normal(m), 1200, 6000, 2) * E(m, 0.004) * R.uniform(0.3, 1)
    return y * 0.6


def s_rustle(dur=0.6):
    n = ns(dur)
    t = np.arange(n) / SR
    e = np.sin(np.pi * t / dur) ** 1.5 * (0.6 + 0.4 * smooth_noise(n, R, 20))
    return bp(R.standard_normal(n), 1500, 8000, 2) * e * 0.4


def s_wind(dur, g=1.0):
    n = ns(dur)
    t = np.arange(n) / SR
    e = np.clip(t / 1.0, 0, 1) * np.clip((dur - t) / 1.0, 0, 1)
    y = bp(R.standard_normal(n), 150, 1200, 1) * (0.5 + 0.5 * smooth_noise(n, R, 0.6))
    return np.stack([y, np.roll(y, ns(0.02))]) * e * 0.35 * g


def s_chirp():
    m = ns(0.12)
    tb = np.arange(m) / SR
    f = R.uniform(2500, 4200) * (1 + 0.3 * np.sin(TAU * R.uniform(20, 40) * tb))
    return np.sin(phase(f)) * np.sin(np.pi * tb / 0.12) ** 2 * 0.15


def s_insects(dur):
    n = ns(dur)
    t = np.arange(n) / SR
    y = bp(R.standard_normal(n), 4500, 7000, 2) * (0.5 + 0.5 * np.sin(TAU * 17 * t) ** 2) * 0.05
    return y


def s_tap():
    y = modal(0.25, [(2300, 1.0, 0.03), (3700, 0.6, 0.02), (5200, 0.3, 0.01)], R) * 0.4
    c = s_crunch()
    y[:len(c)] += c * 0.4
    return y


def s_scrape(dur=0.5):
    n = ns(dur)
    t = np.arange(n) / SR
    return bp(R.standard_normal(n), 900, 5000, 2) * np.sin(np.pi * t / dur) * 0.3


def s_room(dur):
    n = ns(dur)
    y = lp(R.standard_normal(n), 300, 2) * 0.12 + bp(R.standard_normal(n), 300, 1500, 2) * (0.4 + 0.6 * smooth_noise(n, R, 3)) * 0.03
    return np.stack([y, np.roll(y, ns(0.03))])


def s_rumble(dur, rise=True):
    n = ns(dur)
    t = np.arange(n) / SR
    e = (t / dur) ** 2 if rise else np.exp(-t / dur)
    y = lp(R.standard_normal(n), 120, 2) * 3 + bp(R.standard_normal(n), 200, 2500, 1) * (t / dur) ** 3 * 0.6
    return y * e * 0.6


def s_explosion():
    n = ns(6.0)
    t = np.arange(n) / SR
    rum = lp(R.standard_normal(n), 150, 4) * np.exp(-t / 1.8) * 6
    mid = lp(R.standard_normal(n), 1500, 2) * np.exp(-t / 0.6) * 1.8
    crack = hp(R.standard_normal(n), 1500) * np.exp(-t / 0.06)
    sub = np.sin(phase(30 + 50 * np.exp(-t / 0.2))) * np.exp(-t / 1.5) * 2
    return fades(rum + mid + crack + sub, 0.001, 1.0) * 0.6


def S(x, t, g=1.0, p=0.0):
    put(SFX, x, t, g, p)


# ================================================================ place SFX
# --- hook: storm
t_title = Ts('hook_title')
S(lp(s_rain(t_title + 1.0), 6000), 0.0, 0.35)
S(s_wind(t_title + 1.0, 1.2), 0.0, 0.8)
n_ = N('hook_storm')
for f in (int(n_ * 0.18), int(n_ * 0.62)):
    S(s_thunder(5.0, 1.0), T('hook_storm', f) + 0.25, 1.0)
for f in range(8, n_, 17):
    S(s_step(1.6, 0.6 + 0.4 * f / n_), T('hook_storm', f), 0.9)
n_ = N('hook_trex')
S(s_thunder(4.0, 0.6), T('hook_trex', 3) + 0.2, 0.7)
S(s_roar(int(n_ * 0.55) / 24 + 0.4, 92), T('hook_trex', int(n_ * 0.25)), 1.3)
n_ = N('hook_charge')
S(s_thunder(5.0, 1.2), T('hook_charge', int(n_ * 0.45)) + 0.05, 1.0)
S(s_snort(), T('hook_charge', int(n_ * 0.5)), 1.0)
S(s_bellow(1.0), T('hook_charge', int(n_ * 0.55)), 0.9)
S(s_whoosh(0.7), t_title - 0.6, 0.9)
S(s_hit(1.4), t_title, 1.2)

# --- looks / size
S(s_wind(Ts('frill_meet') - Ts('look_reveal'), 0.6), Ts('look_reveal'), 0.6)
S(s_insects(Ts('frill_meet') - Ts('look_reveal')), Ts('look_reveal'), 0.6)
for k in range(int((Ts('frill_meet') - Ts('look_reveal')) / 3.1)):
    S(s_chirp(), Ts('look_reveal') + k * 3.1 + R.uniform(0, 1.5), 0.6, R.uniform(-0.7, 0.7))
S(s_whoosh(0.4), Ts('look_reveal') - 0.2, 0.5)
S(s_snort(), T('look_horns', 20), 0.6)
n_ = N('size_walk')
for f in range(0, n_, 7):
    S(s_step(1.3, 0.9 if (f // 7) % 2 == 0 else 0.7), T('size_walk', f), 0.9, -0.2 if (f // 7) % 2 else 0.2)
S(s_whoosh(0.5), Ts('size_skull') - 0.3, 0.5)
S(s_hit(0.7), T('size_skull', word('size_skull', 0, 'ever')), 0.6)

# --- food
for f in range(10, N('food_graze'), 30):
    S(s_rustle(0.5), T('food_graze', f), 0.6)
for f in range(4, N('food_teeth'), 9):
    S(s_crunch(), T('food_teeth', f), 0.8)
    if f % 27 == 4:
        S(s_rustle(0.3), T('food_teeth', f), 0.4)
n_ = N('food_forest')
for f in range(0, n_, 7):
    S(s_step(1.2, 0.5), T('food_forest', f), 0.6)
for f in range(30, n_, 40):
    S(s_rustle(0.7), T('food_forest', f), 0.5, 0.4)

# --- horns & frill
S(s_wind(Te('frill_show') - Ts('frill_meet'), 0.5), Ts('frill_meet'), 0.5)
S(s_snort(), T('frill_meet', 20), 0.7, -0.5)
S(s_bellow(1.2), T('frill_meet', 45), 0.6, 0.5)
n_ = N('frill_lock')
for k, f in enumerate(range(12, n_, 48)):
    S(s_clash(), T('frill_lock', f), 1.0, (k % 2 - 0.5) * 0.4)
    S(s_snort(), T('frill_lock', f + 6), 0.5)
    if k % 2 == 1:
        S(s_bellow(0.9), T('frill_lock', f + 10), 0.5)
for f in range(0, n_, 9):
    S(s_step(1.2, 0.4), T('frill_lock', f), 0.5)
for k in range(5):
    S(s_chirp(), T('frill_show', 20 + k * 35), 0.5, R.uniform(-0.6, 0.6))

# --- vs T. rex
S(s_wind(Ts('trex_fossil') - Ts('trex_appear'), 0.8), Ts('trex_appear'), 0.7)
n_ = N('trex_appear')
for f in range(10, n_, 17):
    S(s_step(1.8, 0.7), T('trex_appear', f), 0.9)
S(s_roar(1.0, 80, 1.2, 0.6), T('trex_appear', n_ - 30), 0.5)
n_ = N('trex_standoff')
S(s_snort(), T('trex_standoff', int(n_ * 0.6)), 0.8)
S(lp(s_whoosh(0.6, False), 1200), T('trex_standoff', int(n_ * 0.58)), 0.4)
S(s_roar(30 / 24 + 1.0, 100), T('trex_standoff', int(n_ * 0.75)), 1.3)
n_ = N('trex_charge')
hit = int(n_ * 0.66)
S(s_roar(24 / 24 + 0.8, 98), T('trex_charge', int(n_ * 0.2)), 1.0, 0.4)
for k, f in enumerate(np.arange(0, n_ * 0.7, 3.5)):
    S(s_step(1.2, 0.6 + 0.4 * f / n_), T('trex_charge', int(f)), 0.9, -0.3 if k % 2 else 0.1)
S(s_bellow(1.0), T('trex_charge', hit - 18), 0.8)
S(s_whoosh(0.5), T('trex_charge', hit) - 0.45, 0.7)
S(s_hit(1.3), T('trex_charge', hit), 1.3)
S(s_clash(), T('trex_charge', hit), 0.9)
S(s_roar(1.4, 130, 1.4, 1.2), T('trex_charge', hit + 4), 1.0, 0.4)
S(s_step(2.0, 1.0), T('trex_charge', hit + 10), 0.9, 0.4)
S(s_room(Te('trex_fossil') - Ts('trex_fossil')), Ts('trex_fossil'), 0.8)
S(s_hit(0.6), T('trex_fossil', word('trex_fossil', 0, 'healed')), 0.4)

# --- facts
S(s_wind(Te('fact_baby') - Ts('fact_baby'), 0.4), Ts('fact_baby'), 0.5)
S(s_insects(Te('fact_baby') - Ts('fact_baby')), Ts('fact_baby'), 0.6)
for f in range(0, N('fact_baby'), 7):
    S(s_step(1.2, 0.35), T('fact_baby', f), 0.5)
for f in range(3, N('fact_baby'), 6):
    S(s_step(0.5, 0.25), T('fact_baby', f), 0.5, 0.3)
n_ = N('fact_last')
f0, f1 = int(n_ * 0.35), int(n_ * 0.92)
S(s_wind(Te('fact_last') - Ts('fact_last'), 0.6), Ts('fact_last'), 0.5)
S(s_rumble((f1 - f0) / 24), T('fact_last', f0), 0.9)
S(s_whoosh((f1 - f0) / 24 * 0.6), T('fact_last', f0 + int((f1 - f0) * 0.4)), 0.4)
S(s_explosion(), T('fact_last', f1), 1.3)

# --- discovery
S(s_wind(Te('disc_dig') - Ts('disc_dig'), 0.5), Ts('disc_dig'), 0.5)
for k, f in enumerate(range(6, N('disc_dig'), 20)):
    S(s_tap() if k % 3 else s_scrape(0.4), T('disc_dig', f), 0.7, 0.2)
S(s_room(Te('disc_museum') - Ts('disc_skull')), Ts('disc_skull'), 0.8)
for f in range(10, N('disc_skull'), 40):
    S(s_scrape(0.25), T('disc_skull', f), 0.25)

# --- ending
S(s_wind(DUR - Ts('end_fact'), 0.6), Ts('end_fact'), 0.6)
S(s_whoosh(0.6), T('end_fact', word('end_fact', 0, 'closer')) - 0.4, 0.5)
S(s_hit(0.9), T('end_fact', word('end_fact', 0, 'stegosaurus')), 0.8)
S(s_bellow(1.6), T('end_hero', 12), 0.6)
t_last = T('end_hero', word('end_hero', 0, 'triceratops', 1))
S(s_whoosh(0.7), t_last - 0.6, 0.6)
S(s_hit(1.6), t_last, 1.0)


# ================================================================ MUSIC
def taiko(vel=1.0, f=62):
    n = ns(1.2)
    t = np.arange(n) / SR
    body = np.sin(phase(f * (1 + 0.6 * np.exp(-t / 0.02)))) * np.exp(-t / 0.28)
    skin = lp(R.standard_normal(n), 900, 2) * np.exp(-t / 0.03) * 0.8
    return fades(body * 1.2 + skin, 0.0003, 0.1) * vel


def tom(vel=0.7, f=110):
    n = ns(0.5)
    t = np.arange(n) / SR
    return (np.sin(phase(f * (1 + 0.4 * np.exp(-t / 0.02)))) * np.exp(-t / 0.15) + lp(R.standard_normal(n), 1500) * np.exp(-t / 0.015) * 0.5) * vel


def strings(freqs, dur, vel=0.5, r=None, att=0.25):
    return pad(freqs, dur, vel, r, att, 0.5, 2600, 9.0)


KEY = 50  # D
PROG = [(0, 'm'), (-4, 'M'), (3, 'M'), (-2, 'M')]  # Dm Bb F C


def triad(root, q):
    return [root, root + (3 if q == 'm' else 4), root + 7]


THEME = [  # per bar (beat, semitone over KEY+12, len)
    [(0, 0, 1.5), (1.5, 2, .5), (2, 3, 1), (3, 7, 1)],
    [(0, 5, 2), (2, 3, 1), (3, 2, 1)],
    [(0, 0, 1.5), (1.5, 3, .5), (2, 7, 1), (3, 10, 1)],
    [(0, 9, 3), (3, 7, 1)],
]


def adventure(dur, bpm=100, inten=1.0, drums=1.0, theme=True, glk=False, seed=0, prog=PROG):
    r = rng(seed)
    beat = 60 / bpm
    bar = 4 * beat
    out = np.zeros((2, ns(dur) + ns(3)))
    nb = int(dur / bar) + 1
    for b in range(nb):
        tb = b * bar
        if tb >= dur:
            break
        root, q = prog[b % len(prog)]
        ch = triad(KEY + root, q)
        put(out, strings([m2f(m) for m in ch] + [m2f(ch[0] - 12)], bar + 0.2, 0.55 * inten, r), tb, 0.8)
        put(out, strings([m2f(ch[0] - 24)], bar + 0.2, 0.6 * inten, r, 0.05), tb, 0.6)
        # ostinato 8ths
        pat = [0, 2, 1, 2, 0, 2, 1, 2]
        for i in range(8):
            t_ = tb + i * beat / 2
            if t_ >= dur:
                break
            m = ch[pat[i]] + 12
            put(out, pluck(m2f(m), 0.6, r, 0.5, 0.6), t_, 0.22 * inten, 0.3 if i % 2 else -0.3)
            put(out, pluck(m2f(ch[0] - 12), 0.6, r, 0.4, 0.4), t_, 0.12 * inten * (i % 2 == 0), 0)
        if drums > 0:
            for i in range(8):
                t_ = tb + i * beat / 2
                if t_ >= dur:
                    break
                if i in (0, 3, 4):
                    put(out, taiko(0.9 if i == 0 else 0.6), t_, 0.5 * drums)
                if i in (6, 7) and b % 2 == 1:
                    put(out, tom(0.7, 140 if i == 6 else 110), t_, 0.35 * drums, 0.2)
                if i % 2 == 1:
                    put(out, brush(0.5, r, 0.2), t_, 0.25 * drums, -0.2)
        if theme and b >= 2:
            for off, semi, ln in THEME[b % 4]:
                t_ = tb + off * beat
                if t_ < dur:
                    put(out, brass(m2f(KEY + 12 + semi), ln * beat * 0.95, 0.65 * inten, r, 'horn'), t_, 0.3 * inten, -0.15)
                    put(out, brass(m2f(KEY + semi), ln * beat * 0.95, 0.55 * inten, r, 'horn'), t_, 0.18 * inten, 0.15)
        if glk and b >= 1:
            for off, semi, ln in THEME[b % 4]:
                t_ = tb + off * beat
                if t_ < dur:
                    put(out, glock(m2f(KEY + 24 + semi), 0.5, r, 1.2), t_, 0.18, -0.3)
    n = ns(dur)
    out = out[:, :n]
    fo = min(ns(0.6), n)
    out[:, n - fo:] *= np.linspace(1, 0, fo)[None, :]
    return out


def drone(dur, notes=(38, 45, 50), vel=0.5, seed=1, pulse=None, pulse_acc=1.0):
    r = rng(seed)
    out = np.zeros((2, ns(dur) + ns(2)))
    put(out, strings([m2f(m) for m in notes], dur, vel, r, 1.5), 0, 1.0)
    put(out, pad([m2f(notes[0] - 12)], dur, vel * 0.8, r, 2.0, 1.0, 300), 0, 1.0)
    if pulse:
        t_ = 0.3
        p = pulse
        while t_ < dur - 0.2:
            put(out, taiko(0.8, 48), t_, 0.35)
            put(out, taiko(0.5, 48), t_ + 0.22, 0.25)
            t_ += p
            p = max(0.35, p * pulse_acc)
    n = ns(dur)
    out = out[:, :n]
    out[:, -ns(0.5):] *= np.linspace(1, 0, ns(0.5))[None, :]
    return out


def stinger(chord, dur=3.0, vel=0.9, seed=2):
    r = rng(seed)
    out = np.zeros((2, ns(dur) + ns(1)))
    for m in chord:
        put(out, brass(m2f(m), dur * 0.7, vel, r, 'horn'), 0, 0.25)
    put(out, strings([m2f(m) for m in chord], dur * 0.8, vel * 0.8, r, 0.02), 0, 0.8)
    put(out, taiko(1.0, 50), 0, 0.8)
    put(out, cymbal(0.6, r, 3.0), 0, 0.25)
    put(out, timpani(m2f(38), 0.9, r), 0, 0.6)
    return out


def build(dur, seed=3):
    r = rng(seed)
    out = np.zeros((2, ns(dur) + ns(1)))
    put(out, strings([m2f(m) for m in (50, 57, 62, 65)], dur, 0.5, r, dur * 0.8), 0, 1.0)
    for s_ in snare_roll(dur * 0.4, dur - 0.05, 0.1, 0.8, r):
        put(out, snare(s_[1], r, 0.2, buzz=True), s_[0], 0.25)
    t_ = 0.0
    k = 0
    while t_ < dur:
        put(out, taiko(0.4 + 0.6 * t_ / dur, 55), t_, 0.4)
        t_ += max(0.18, 0.8 * (1 - t_ / dur))
        k += 1
    return out[:, :ns(dur)]


def finale(dur, seed=4):
    r = rng(seed)
    out = np.zeros((2, ns(dur) + ns(4)))
    chords = [[50, 57, 62, 65], [46, 53, 58, 62], [48, 55, 60, 64], [50, 57, 62, 66, 69]]
    seg = dur / len(chords)
    for i, c in enumerate(chords):
        last = i == len(chords) - 1
        put(out, strings([m2f(m) for m in c] + [m2f(c[0] - 12)], seg + (3.0 if last else 0.3), 0.6 + 0.1 * i, r, 0.3), i * seg, 0.9)
        for m in c[-3:]:
            put(out, brass(m2f(m), seg * (0.95 if not last else 1.6), 0.7 + 0.08 * i, r, 'horn'), i * seg, 0.18)
        put(out, taiko(1.0, 50), i * seg, 0.7)
        put(out, timpani(m2f(38 + (0 if i % 2 == 0 else 7)), 0.8, r), i * seg, 0.6)
        for k in range(1, 4):
            put(out, taiko(0.6), i * seg + k * seg / 4, 0.4)
    put(out, cymbal(0.8, r, 4.0), (len(chords) - 1) * seg, 0.3)
    return out[:, :ns(dur + 3.0)]


def M(x, t, g=1.0):
    put(MUS, x, t, g)


# hook: dark drone with heartbeat, cut before THIS, stinger on title
t_this = T('hook_charge', word('hook_charge', 0, 'this')) - 0.05
M(drone(t_this, (38, 45, 50, 53), 0.5, 1, pulse=0.9, pulse_acc=0.97), 0.0, 0.9)
M(stinger([50, 57, 62, 65, 69], 4.0, 1.0), t_title, 1.0)
# looks -> food_forest: adventure theme
t_a = Ts('look_reveal')
t_food = Ts('food_graze')
M(adventure(t_food - t_a + 0.6, 100, 1.0, 1.0, True, seed=5), t_a, 0.9)
M(adventure(Ts('frill_meet') - t_food + 0.6, 100, 0.75, 0.0, False, glk=True, seed=6), t_food - 0.3, 0.8)
# horns & frill: driving drums for the fight, lighter for display
M(drone(Ts('frill_lock') - Ts('frill_meet') + 0.3, (45, 52, 57), 0.4, 7), Ts('frill_meet'), 0.8)
M(adventure(Ts('frill_show') - Ts('frill_lock') + 0.5, 112, 1.1, 1.4, True, seed=8), Ts('frill_lock'), 0.9)
M(adventure(Ts('trex_appear') - Ts('frill_show') + 0.3, 100, 0.7, 0.3, False, glk=True, seed=9,
            prog=[(-4, 'M'), (3, 'M'), (0, 'm'), (-2, 'M')]), Ts('frill_show'), 0.8)
# T. rex: dark -> tension heartbeat -> action -> mystery
M(drone(Ts('trex_charge') - Ts('trex_appear'), (37, 44, 49, 52), 0.55, 10, pulse=0.75, pulse_acc=0.95), Ts('trex_appear'), 0.9)
M(adventure(Ts('trex_fossil') - Ts('trex_charge') + 0.4, 132, 1.2, 1.6, True, seed=11), Ts('trex_charge'), 1.0)
M(drone(Ts('fact_baby') - Ts('trex_fossil'), (45, 52, 57, 60), 0.35, 12), Ts('trex_fossil'), 0.8)
# facts
M(adventure(Ts('fact_last') - Ts('fact_baby') + 0.4, 104, 0.7, 0.4, False, glk=True, seed=13), Ts('fact_baby'), 0.8)
n_ = N('fact_last')
t_imp = T('fact_last', int(n_ * 0.92))
M(drone(t_imp - Ts('fact_last'), (38, 45, 50, 53), 0.5, 14, pulse=1.0, pulse_acc=0.9), Ts('fact_last'), 0.9)
M(drone(Ts('disc_dig') - t_imp + 0.5, (38, 45, 50), 0.3, 15), t_imp + 0.3, 0.6)
# discovery: curious, light
M(adventure(Ts('end_fact') - Ts('disc_dig') + 0.4, 96, 0.6, 0.0, False, glk=True, seed=16,
            prog=[(0, 'm'), (5, 'm'), (-4, 'M'), (-5, 'M')]), Ts('disc_dig'), 0.8)
# ending: build into finale, stinger on the last word
M(build(Ts('end_hero') - Ts('end_fact'), 17), Ts('end_fact'), 0.8)
M(finale(DUR - Ts('end_hero') - 2.5, 18), Ts('end_hero'), 1.0)

# ================================================================ MIX
voice, vsr = read_wav(os.path.join(ROOT, 'voice', 'voice.wav'))
voice = voice[0]
if vsr != SR:
    voice = signal.resample_poly(voice, SR, vsr)
V = np.zeros(n_total)
V[:len(voice)] = voice[:n_total]
V = hp(V, 70)
V = peq(V, 3000, 2.0, 1.0)
spans = [(l['start'], l['speech_end']) for l in TL['lines'] if l['text']]
g = np.ones(n_total)
for a, b in spans:
    g[max(ns(a - 0.1), 0):ns(b + 0.15)] = 0
k = ns(0.15)
g = np.convolve(g, np.ones(k) / k, mode='same')
MUS *= (dbg(-9) + (1 - dbg(-9)) * g)[None, :]
SFX *= (dbg(-5) + (1 - dbg(-5)) * g)[None, :]
# reverb glue on music
ir = make_ir(2.2, 5)
MUS = 0.8 * MUS + 0.35 * convolve_st(MUS, ir)[:, :MUS.shape[1]]
V *= dbg(-17 - integrated(st(V)))
MUS *= dbg(-25 - integrated(MUS))
SFX *= dbg(-23 - integrated(SFX))
mix = st(V) + MUS + SFX
mix *= dbg(-14 - integrated(mix))
mix = np.tanh(mix / 0.95) * 0.95
mix = mix[:, :ns(DUR)]
write_wav(os.path.join(HERE, 'mix.wav'), mix, 24)
write_wav(os.path.join(HERE, 'music.wav'), MUS[:, :ns(DUR)], 16)
write_wav(os.path.join(HERE, 'sfx.wav'), SFX[:, :ns(DUR)], 16)
print('mix', round(DUR, 2), 'LUFS', round(integrated(mix), 1), 'peak', round(float(np.max(np.abs(mix))), 3))
