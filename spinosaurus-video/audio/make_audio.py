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


# ================================================================ place SFX
def S(x, t, g=1.0, p=0.0):
    put(SFX, x, t, g, p)


# hook
S(s_splash(1.6, 2.0), T('hook_rise', int(N('hook_rise') * 0.1)), 0.5)
S(s_bubbles(3.0, 10), T('hook_rise', 0), 0.6)
S(s_growl(1.1), T('hook_rise', word('hook_rise', 1, 'teeth') - 2), 0.9)
S(s_slap(), T('hook_slap', 18), 1.0)
S(s_splash(0.6), T('hook_slap', 34), 0.4)
for k in range(0, N('hook_q1'), 2):
    S(s_patter(), T('hook_q1', k), 0.6, 0.2 if k % 4 else -0.2)
S(s_whoosh(0.25), T('hook_q1', 0) - 0.12, 0.6)
S(s_whoosh(0.25), T('hook_q2', 0) - 0.12, 0.6)
S(s_bubbles(1.2, 25), T('hook_q2', 0), 0.8)
S(s_slide(500, 150, 1.0), T('hook_q2', 2), 0.5)
S(s_whoosh(0.25), T('hook_q3', 0) - 0.12, 0.6)
nq3 = N('hook_q3')
for f in (int(nq3 * .3), int(nq3 * .55), int(nq3 * .78)):
    S(s_pop(), T('hook_q3', f), 0.9)
S(s_whoosh(0.25), T('hook_q4', 0) - 0.12, 0.6)
S(s_explosion(), T('hook_q4', word('hook_q4', 0, 'blown')), 0.9)

# number cards
for sid in ('n7', 'n6', 'n5', 'n4', 'n3', 'n2', 'n1'):
    S(s_whoosh(0.22), T(sid, 0), 0.7)
    S(s_boom(0.9, 0.8 if sid != 'n1' else 1.5), T(sid, 5), 0.9)

# 7 legs
ft = word('legs_tilt', 0, 'tiny')
for k in range(4):
    S(s_patter(), T('legs_tilt', ft + 4 + k * 5), 0.5)
fl = word('legs_factory', 0, 'ran out') + 4
S(s_whirr(fl / 24 - (fl - 18) / 24 + 0.2, 180), T('legs_factory', fl - 18), 0.7)
S(s_thud(0.8), T('legs_factory', fl), 0.8)
S(s_ding(2093), T('legs_factory', fl + 2), 0.8)
S(s_whirr(0.8, 260), T('legs_factory', fl + 8), 0.5)
nr = N('legs_run')
fc = nr - 48
for k in range(0, fc, 2):
    S(s_patter(), T('legs_run', k), 0.55, -0.3 if k % 4 else 0.3)
for k in range(0, int(nr * 0.45), 6):
    S(s_patter(), T('legs_run', k + 1), 0.35, 0.5)
for k in range(6):
    S(bp(R.standard_normal(ns(0.25)), 300, 2000) * np.hanning(ns(0.25)) * 0.35, T('legs_run', fc + 10 + k * 8))
n_lr = N('legs_river')
for k in range(int(n_lr * .25), n_lr, 8):
    S(s_step(1.5), T('legs_river', k), 0.6)

# 6 swim
fp = word('swim_toe', 0, 'paddle')
S(s_boing(160), T('swim_toe', fp), 0.9)
S(s_pop(), T('swim_toe', word('swim_toe', 0, 'newt')), 0.8)
S(s_ding(2637), T('swim_toe', word('swim_toe', 0, 'newt')) + 0.05, 0.4)
nz_ = N('swim_zoom')
for k in range(0, nz_, 6):
    S(s_splash(0.5, 0.6), T('swim_zoom', k), 0.35, np.sin(k * 0.1) * 0.5)
S(s_whoosh(0.8), T('swim_zoom', int(nz_ * 0.45)), 0.6)
fa = word('swim_tip', 0, 'actually')
ftp = word('swim_tip', 0, 'tip')
for k in range(0, fa, 7):
    S(s_splash(0.4, 0.4), T('swim_tip', k), 0.3)
S(s_scratch(), T('swim_tip', fa) - 0.1, 1.0)
S(s_slide(600, 180, 2.0), T('swim_tip', ftp), 0.45)
S(s_splash(1.2, 1.5), T('swim_tip', ftp + 46), 0.6)
S(s_bubbles(3, 4), T('swim_float', 0), 0.3)
for k in range(5):
    S(s_ding(2093 * (1.122 ** k)), T('swim_pose', 14 + k * 5), 0.25, (k - 2) * 0.3)
fh = lines('swim_pose')[0]['e'] + 14
S(s_slap(), T('swim_pose', fh), 1.0)
S(s_splash(0.6), T('swim_pose', fh + 14), 0.4)

# 5 sink
S(s_pop(), T('sink_pals', word('sink_pals', 0, 'penguin')), 0.8)
S(s_pop(), T('sink_pals', word('sink_pals', 0, 'hippo')), 0.8)
S(s_bubbles(4, 6), T('sink_pals', 0), 0.4)
L1 = lines('sink_dive')
f_land = L1[1]['e'] + 2
S(s_splash(1.0, 1.2), T('sink_dive', 0), 0.5)
S(s_slide(700, 120, (f_land - L1[1]['s']) / 24), T('sink_dive', L1[1]['s']), 0.5)
S(s_thud(1.3), T('sink_dive', f_land), 1.0)
S(s_bubbles(2.5, 18), T('sink_dive', f_land), 0.7)

# 4 sail
S(lp(s_zip(1.2), 5000), T('sail_spine', 2), 0.2)
fw = word('sail_three', 0, 'warm')
fcool = word('sail_three', 0, 'cooling')
fd = word('sail_three', 1, 'display')
S(s_whoosh(0.2), T('sail_three', fw - 3) - 0.1, 0.5)
S(s_brr((fcool - fw) / 24), T('sail_three', fw), 0.6)
S(s_whoosh(0.2), T('sail_three', fcool - 3) - 0.1, 0.5)
S(s_whirr((fd - fcool) / 24, 140), T('sail_three', fcool - 3), 0.6)
S(s_whoosh(0.2), T('sail_three', fd - 3) - 0.1, 0.5)
fg = word('sail_glasses', 0, 'cool')
S(s_whoosh(0.35, False), T('sail_glasses', fg - 10), 0.6)
S(s_ding(1568), T('sail_glasses', fg), 0.5)
S(s_ding(1976), T('sail_glasses', fg) + 0.08, 0.4)
S(s_slide(900, 500, 0.3), T('sail_glasses', word('sail_glasses', 0, 'think')), 0.3)
S(s_wind(Tend('sail_wind') - Tstart('sail_wind')), Tstart('sail_wind'), 0.8)

# 3 neighbours
fcw = word('hood_rival', 0, 'carcharodontosaurus')
for k in range(fcw - 30, fcw + 30, 9):
    S(s_step(2.0), T('hood_rival', k), 0.8)
S(s_ding(3136), T('hood_rival', word('hood_rival', 1, 'shark') + 6), 0.5)
S(s_brr(Tend('hood_queue') - Tstart('hood_queue')), Tstart('hood_queue'), 0.12)
fgf = word('hood_fish', 0, 'fish') + 4
S(s_splash(0.9, 1.4), T('hood_fish', fgf), 0.7)
for k in range(10):
    S(s_splash(0.3, 0.4), T('hood_fish', fgf + 4 + k * 4), 0.3)
S(s_slap(), T('hood_fish', lines('hood_fish')[0]['e'] + 11), 1.0)
S(s_bubbles(lines('hood_snorkel')[1]['s'] / 24, 12), T('hood_snorkel', 0), 0.6)

# 2 redesigns
fa1 = word('redo_morph', 0, 'again')
fa2 = word('redo_morph', 0, 'again', 2)
for f in [fa1, fa2] + [word('redo_morph', 1, w) - 2 for w in ('land', 'swimming', 'wading', 'fours')]:
    S(s_pop(), T('redo_morph', f), 0.9)
    S(s_whoosh(0.2), T('redo_morph', f) - 0.05, 0.3)
fend = lines('redo_update')[0]['e']
for k in range(0, fend, 3):
    S(s_tick(), T('redo_update', k), 0.6)
S(s_ding(2093), T('redo_update', fend + 4), 0.8)
S(s_pop(), T('redo_update', fend + 4), 0.6)
S(s_murmur(Tend('redo_cafe') - Tstart('redo_cafe')), Tstart('redo_cafe'), 1.0)
S(s_murmur(Tend('redo_shake') - Tstart('redo_shake')), Tstart('redo_shake'), 0.8)
S(s_pop(), T('redo_shake', word('redo_shake', 0, 'worked')), 0.7)
put(SFX, s_fanfare(), T('redo_shake', word('redo_shake', 0, 'science')), 1.0)

# 1 bomb
fb = lines('bomb_boom')[0]['e'] - 6
S(lp(R.standard_normal(ns(fb / 24)), 120, 2) * 0.5, Tstart('bomb_boom'), 0.8)
S(s_explosion(), T('bomb_boom', fb), 1.1)
S(s_tink(), T('bomb_dust', lines('bomb_dust')[0]['e'] + 18), 0.9)
S(s_pop(), T('bomb_mop', 4), 0.6)

# ending
for w in ('run', 'float', 'redesigned', 'blown'):
    f = word('end_montage', 0, w) - 3
    S(s_whoosh(0.2), T('end_montage', f) - 0.08, 0.6)
S(s_explosion() * 0.6, T('end_montage', word('end_montage', 0, 'blown') + 5), 0.8)
ftm = word('end_stage', 0, 'mad') - 30
for i in range(9):
    S(s_splat(), T('end_stage', ftm + i * 5 + 14), 0.7, (i % 3 - 1) * 0.4)
S(s_boo(2.5), T('end_stage', ftm), 1.0)
S(s_slap(), T('end_slap', 14), 1.0)
S(s_sad_trombone(), T('end_slap', 24), 0.9)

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


def M(x, t, g=1.0):
    put(MUS, x, t, g)


t_slap = T('hook_slap', 18)
M(epic(0, t_slap, 1), 0.0, 0.8)
for sid in ('hook_q1', 'hook_q2', 'hook_q3', 'hook_q4'):
    M(brass(m2f(60 if sid != 'hook_q4' else 53), 0.18, 0.9, R, 'stab'), Tstart(sid), 0.3)
t_title = Tstart('hook_title')
t_scr = T('swim_tip', word('swim_tip', 0, 'actually')) - 0.1
M(bouncy(t_title, t_scr, 0.9, 1), t_title, 0.8)
t_res = Tstart('swim_float')
t_d0 = T('sail_three', fd - 3)
M(bouncy(t_res, t_d0, 1.0, 2), t_res, 0.8)
M(disco(t_d0, Tend('sail_three')), t_d0, 0.8)
t_b = Tstart('sail_glasses')
t_push = Tstart('redo_push')
M(bouncy(t_b, t_push, 1.0, 3), t_b, 0.8)
t_boom = T('bomb_boom', fb)
M(somber(t_push, t_boom), t_push, 0.7)
t_mop = Tstart('bomb_mop')
M(somber(t_mop - 1.5, Tend('bomb_mop'), 4), t_mop - 1.5, 0.5)
t_mont = Tstart('end_montage')
t_hero = Tstart('end_hero')
M(bouncy(t_mont, t_hero, 1.1, 4), t_mont, 0.8)
t_end_slap = T('end_slap', 14)
M(epic(t_hero, t_end_slap, 6), t_hero, 0.8)

# ================================================================ MIX
voice, vsr = read_wav(os.path.join(ROOT, 'voice', 'voice.wav'))
voice = voice[0]
if vsr != SR:
    voice = signal.resample_poly(voice, SR, vsr)
V = np.zeros(n_total)
V[:len(voice)] = voice[:n_total]
V = hp(V, 70)
V = peq(V, 3000, 2.0, 1.0)
# duck music under speech
spans = [(l['start'], l['speech_end']) for l in TL['lines'] if l['text']]
g = np.ones(n_total)
for a, b in spans:
    g[max(ns(a - 0.1), 0):ns(b + 0.15)] = 0
k = ns(0.12)
g = np.convolve(g, np.ones(k) / k, mode='same')
duck = dbg(-11) + (1 - dbg(-11)) * g
MUS *= duck[None, :]
# normalize
vl = integrated(st(V))
V *= dbg(-17 - vl)
ml = integrated(MUS)
MUS *= dbg(-27 - ml)
sl = integrated(SFX)
SFX *= dbg(-24 - sl)
mix = st(V) + MUS + SFX
il = integrated(mix)
mix *= dbg(-15 - il)
peak = np.max(np.abs(mix))
if peak > 0.95:
    # soft limiter
    mix = np.tanh(mix / 0.95 * 1.0) * 0.95
mix = mix[:, :ns(DUR)]
write_wav(os.path.join(HERE, 'mix.wav'), mix, 24)
write_wav(os.path.join(HERE, 'music.wav'), MUS[:, :ns(DUR)], 16)
write_wav(os.path.join(HERE, 'sfx.wav'), SFX[:, :ns(DUR)], 16)
print('mix', DUR, 'LUFS', round(integrated(mix), 1), 'peak', round(float(np.max(np.abs(mix))), 3))
