"""Hamster Short: comic SFX on the acted frames + short stings + the voice -> audio/mix.wav (48 kHz stereo, -14 LUFS)."""
import os, sys
import numpy as np
from scipy import signal
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lib_audio import *
from sfxlib import *
P = [s['id'] for s in TL['shots']]
CUT = []


_L = TL['lines']
def F(shot, word, k=0, end=False):
    """Frame of a spoken word (same helper as in blender/film.py): every sound hangs on the words, like the pictures."""
    ws = [w for l in _L if l['shot'] == shot for w in l['words'] if w[0].lower().strip(".,!?'") == word.lower()]; return round(ws[k][2 if end else 1] * 24)
S_ = {l['shot']: round(l['start'] * 24) for l in _L}; NF = round(TL['duration'] * 24)
def A(x, f, g=.5, p=0.0): put(SFX, x, max(0, f / 24), g, p)
def M(x, t, g=1.0): put(MUS, x, max(0, t), g)
def s_stretch(d=.7, size=1.0, seed=0):
    """Skin and flesh that get pulled: slow-fast-slow stick and slip (leather), a few joints that crack, fur that rubs, and low weight under it. Bigger body = lower and slower."""
    r = np.random.default_rng(500 + seed); n = ns(d); t = np.arange(n) / SR; u = t / d; push = np.sin(np.pi * u ** .8) ** 1.2
    imp = np.zeros(n); q = 0.0
    while q < d: imp[min(ns(q), n - 1)] += r.uniform(.4, 1); q += r.uniform(.6, 1.4) / ((26 + 60 * np.sin(np.pi * min(1, q / d))) / size ** .5)
    skin = sum(g * reson(imp, f / size ** .45, k) for f, k, g in ((310, 5, 1), (640, 6, .7), (1180, 7, .35))); skin = norm_(skin * push)
    fur = norm_(bp(r.standard_normal(n), 1800, 6000, 2) * push * (.4 + .6 * np.abs(lp(r.standard_normal(n), 22, 2)) * 12).clip(0, 1.6))
    f0 = np.cumsum(62 / size ** .35 * (1 + .30 * np.sin(np.pi * u))) / SR; low = norm_((np.sin(TAU * f0) + .5 * np.tanh(2 * np.sin(TAU * 2 * f0)) * (1 + .4 * np.sin(TAU * 13 * t))) * push)
    crack = np.zeros(n)
    for c in np.sort(r.uniform(.25, .8, 4)): crack[ns(c * d)] = r.uniform(.5, 1)
    crack = norm_(reson(crack, 900 / size ** .4, 5) + .6 * reson(crack, 1900 / size ** .4, 6))
    return norm_(skin * .75 + low * .9 + fur * .16 + crack * .45)
def s_grunt(d=.45, f0=210, seed=0):
    """The hamster pushes with a closed throat: 'hhnngh'. Lower when he is bigger."""
    r = np.random.default_rng(700 + seed); n = ns(d); t = np.arange(n) / SR; u = t / d; f = f0 * (1 + .22 * np.sin(np.pi * u) - .18 * u) * (1 + .02 * np.sin(TAU * 23 * t) + .012 * lp(r.standard_normal(n), 30, 2) * 20); p = np.cumsum(f) / SR
    src = 2 * (p % 1) - 1 + .25 * r.standard_normal(n) * (1 - (p % 1)); k = (f0 / 210) ** .35
    return norm_((reson(src, 420 * k, 4) + .6 * reson(src, 1050 * k, 7) + .25 * reson(src, 2500 * k, 8)) * np.clip(u / .15, 0, 1) * np.clip((1 - u) / .35, 0, 1))
def s_foot(size=2.0):
    """A heavy foot on soft ground: deep push, then dirt and grass."""
    n = ns(.7); t = np.arange(n) / SR; r = np.random.default_rng(int(size * 100)); f = np.cumsum((95 * np.exp(-t / .035) + 46 / size ** .3)) / SR
    return norm_(np.sin(TAU * f) * np.exp(-t / (.08 + .05 * size)) + .45 * norm_(lp(r.standard_normal(n), 420, 2) * np.exp(-t / .06)) + .16 * norm_(bp(r.standard_normal(n), 900, 4200, 2) * np.exp(-t / .11)))
def s_bloop(f1=480, d=.13):
    """Our own soft 'bloop': the pitch shoots up in 20 ms and stays, like a cork out of water."""
    n = ns(d); t = np.arange(n) / SR; f = f1 * (.22 + .78 * np.clip(t / .020, 0, 1) ** .7) * (1 + .03 * np.exp(-t / .02)); p = TAU * np.cumsum(f) / SR
    return norm_((np.sin(p) + .22 * np.sin(2 * p) + .06 * np.sin(3 * p)) * np.clip(t / .004, 0, 1) * np.exp(-np.clip(t - .022, 0, None) / .040) * np.clip((d - t) / .02, 0, 1))
def s_swoop(d=.42, f0=260, f1=620, f2=150):
    """slide whistle: up, then down"""
    n = ns(d); u = np.arange(n) / n; f = np.interp(u, (0, .42, 1), (f0, f1, f2)); p = TAU * np.cumsum(f) / SR; return norm_((np.sin(p) + .15 * np.sin(3 * p)) * np.sin(np.pi * u ** .8) ** .6)
POPS = np.zeros_like(SFX)          # the growth sound has its own track: the voice does not push it down
def jump(f1, *T, g=1.0, foot=1.6, step=.90):
    """One double bloop per jump, each jump lower than the one before (bigger body), then the feet land."""
    for k, a in enumerate(T):
        p = f1 * step ** k; A(s_whoosh(.16), a - 1, .30 * g); put(POPS, s_bloop(p), (a + 2) / 24, .85 * g, 0); put(POPS, s_bloop(p * .93, .16), (a + 4.8) / 24, 1.0 * g, 0)
        if foot: A(s_foot(foot + .35 * k), a + 8, .55 * g)
def s_slurp(d=.4):
    n = ns(d); t = np.arange(n) / SR; x = R.standard_normal(n); f = 500 + 1500 * (t / d) ** 1.6; out = np.zeros(n); y1 = y2 = 0.0; wob = 1 + .5 * np.sin(TAU * 27 * t)
    for i in range(0, n, 256): fc = f[i]; seg = bp(x[max(0, i - 512):i + 256], fc * .75, fc * 1.35, 2)[-min(256, n - i):]; out[i:i + len(seg)] = seg
    return norm_(out * wob * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .6)
def norm_(x): return x / (np.abs(x).max() + 1e-9) * .8
def s_munch(): n = ns(.11); return norm_(bp(R.standard_normal(n), 500, 2600, 2) * np.exp(-np.arange(n) / SR / .025) * (1 + .8 * np.sign(np.sin(np.arange(n) / SR * TAU * 60))))
def s_bark(f0=90):
    n = ns(.13); t = np.arange(n) / SR; p = TAU * np.cumsum(f0 * (1.3 - 1.6 * t)) / SR; x = np.tanh(2.5 * (np.sin(p) + .6 * np.sin(2 * p) + .4 * np.sin(3 * p + 1))) + .35 * bp(R.standard_normal(n), 300, 1500, 2); return norm_(x * np.sin(np.pi * t / .13) ** .5)
def s_horn(m, d=.3): n = ns(d); t = np.arange(n) / SR; f = m2f(m); x = sum(np.tanh(3 * np.sin(TAU * f * r * t)) for r in (1, 1.26)); return norm_(lp(x, 2600, 2) * np.clip(t / .01, 0, 1) * np.clip((d - t) / .03, 0, 1))
def s_revbeep(): n = ns(.24); t = np.arange(n) / SR; return norm_(np.tanh(2 * np.sin(TAU * 1240 * t)) * np.clip(t / .004, 0, 1) * np.clip((.24 - t) / .01, 0, 1)) * .5
def s_scrub(): n = ns(.17); t = np.arange(n) / SR; return norm_(lp(hp(R.standard_normal(n), 1400, 2), 6000, 2) * np.sin(np.pi * np.clip(t / .17, 0, 1)) ** 1.5)
def s_snip(): n = ns(.16); t = np.arange(n) / SR; return norm_(hp(R.standard_normal(n), 3500, 2) * (np.exp(-t / .012) + .9 * np.exp(-np.abs(t - .075) / .010)) + .3 * np.sin(TAU * 4200 * t) * np.exp(-np.abs(t - .08) / .02))
def s_mower(d, f0, f1):
    n = ns(d); t = np.arange(n) / SR; f = np.interp(t, [0, d * .25, d], [f0 * .5, f0, f1]); p = np.cumsum(f) / SR; x = np.exp(-(p % 1) * 5) * (.7 + .3 * R.standard_normal(n)); return norm_((lp(x - x.mean(), 1800, 2) + .25 * bp(R.standard_normal(n), 900, 4000, 2) * np.exp(-(p % 1) * 3)) * np.clip(t / .05, 0, 1) * np.clip((d - t) / .15, 0, 1))
def s_slab(size=1.0): n = ns(.5); t = np.arange(n) / SR; return norm_(sum(a * np.sin(TAU * f / size * t) * np.exp(-t / tau) for f, a, tau in ((140, 1, .09), (311, .6, .05), (522, .35, .035))) + .9 * bp(R.standard_normal(n), 200, 1800, 2) * np.exp(-t / .035) + .25 * bp(R.standard_normal(n), 300, 1400, 2) * np.exp(-t / .16))
def s_radio(d=1.5): n = ns(d); t = np.arange(n) / SR; f = 900 + 700 * np.sin(TAU * 1.3 * t) + 300 * np.sin(TAU * 3.7 * t); return norm_((.45 * np.sin(TAU * np.cumsum(f) / SR) + .55 * bp(R.standard_normal(n), 700, 3800, 2) * (.4 + .6 * (np.sin(TAU * 2.1 * t) > -.2))) * np.clip(t / .03, 0, 1) * np.clip((d - t) / .1, 0, 1))
def s_celery():
    n = ns(.5); x = np.zeros(n)
    for k in range(26): i = int(abs(R.normal(0, .10)) * SR); m = min(ns(.02), n - i); x[max(0, i):i + m] += bp(R.standard_normal(ns(.02)), 900, 6000, 2)[:m] * np.exp(-np.arange(m) / SR / .004) * R.uniform(.4, 1.4) if i < n - 10 else 0
    return norm_(x)

def s_yawn(d=.9, f0=330):
    n = ns(d); t = np.arange(n) / SR; u = t / d; f = f0 * (1 + .5 * np.sin(np.pi * u) - .45 * u); p = TAU * np.cumsum(f * (1 + .01 * np.sin(TAU * 5 * t))) / SR; x = sum(np.sin(k * p) / k ** 1.3 for k in range(1, 9)); return norm_((bp(x, 400, 1300, 2) + .5 * lp(x, 600, 2) + .10 * bp(R.standard_normal(n), 600, 3000, 2)) * np.sin(np.pi * u ** .7) ** .8)
def s_breath(d=1.4, f=380): n = ns(d); u = np.arange(n) / n; return norm_((bp(R.standard_normal(n), f * .5, f * 1.6, 2) + .8 * lp(R.standard_normal(n), 150, 2)) * np.sin(np.pi * u ** .8) ** 1.4)
def s_snore(d=.7): n = ns(d); t = np.arange(n) / SR; p = (t * (34 + 10 * t)) % 1; return norm_(bp(R.standard_normal(n) * np.exp(-p * 5) + .8 * np.exp(-p * 9), 120, 1100, 2) * np.sin(np.pi * t / d))
def s_whistle(d=.5): n = ns(d); t = np.arange(n) / SR; return norm_(np.sin(TAU * np.cumsum(900 + 500 * np.sin(np.pi * t / d)) / SR) * np.sin(np.pi * t / d) ** 1.5)
def s_gong(f=196, d=1.6): n = ns(d); t = np.arange(n) / SR; return norm_(sum(a * np.sin(TAU * f * r * t + k) * np.exp(-t / tau) for k, (r, a, tau) in enumerate(((1, 1, .7), (1.48, .7, .5), (2.09, .8, .45), (2.93, .6, .3), (4.1, .5, .16), (5.7, .4, .08)))) + .8 * lp(R.standard_normal(n), 900, 2) * np.exp(-t / .02))
def s_bonk(f=520): n = ns(.35); t = np.arange(n) / SR; return norm_(np.sin(TAU * f * t * (1 - .25 * t)) * np.exp(-t / .07) + .6 * np.sin(TAU * f * 2.4 * t) * np.exp(-t / .03) + .5 * lp(R.standard_normal(n), 1500, 2) * np.exp(-t / .008))
def s_garage(d=.35, f0=70): n = ns(d); t = np.arange(n) / SR; p = np.cumsum(f0 * (1 + .25 * t / d)) / SR; return norm_((lp(2 * (p % 1) - 1, 900, 2) + .5 * bp(R.standard_normal(n), 1200, 4500, 2) * ((p * .33) % 1 < .35)) * np.clip(t / .02, 0, 1) * np.clip((d - t) / .03, 0, 1))
def s_clunk(): n = ns(.3); t = np.arange(n) / SR; return norm_(sum(a * np.sin(TAU * f * t) * np.exp(-t / tau) for f, a, tau in ((180, 1, .05), (430, .8, .05), (1130, .5, .04), (1910, .3, .03))) + .8 * bp(R.standard_normal(n), 400, 3500, 2) * np.exp(-t / .012))
def s_inflate(d=.35, f0=120): n = ns(d); t = np.arange(n) / SR; u = t / d; return norm_((np.tanh(2 * np.sin(TAU * np.cumsum(f0 * (1 + 1.4 * u ** 2)) / SR)) * .7 + bp(R.standard_normal(n), 500, 2600, 2)) * np.clip(t / .02, 0, 1) * np.clip((d - t) / .03, 0, 1))
def s_xray(d=1.0): n = ns(d); t = np.arange(n) / SR; return norm_((np.tanh(3 * np.sin(TAU * 100 * t)) * .5 + np.sin(TAU * (600 + 900 * t / d) * t) * .35 + .3 * bp(R.standard_normal(n), 2500, 7000, 2) * (R.random(n) > .5)) * np.clip(t / .05, 0, 1) * np.clip((d - t) / .15, 0, 1))
def s_flutter(d=.5, f=180): n = ns(d); t = np.arange(n) / SR; return norm_(np.tanh(2 * np.sin(TAU * f * t + 3 * np.sin(TAU * 7 * t))) * np.sin(np.pi * t / d))
def s_ow(f=700): n = ns(.32); t = np.arange(n) / SR; return norm_(bp(sum(np.sin(TAU * k * np.cumsum(f * (1.25 - 1.6 * t)) / SR) / k for k in range(1, 6)), 500, 2600, 2) * np.sin(np.pi * np.clip(t / .32, 0, 1)) ** .6)


def s_chime(d=1.3, g=1.0):
    """Airport gong: two soft bells, high then low."""
    n = ns(d); t = np.arange(n) / SR; x = np.zeros(n)
    for f, t0 in ((m2f(79), 0), (m2f(75), .34)):
        q = np.clip(t - t0, 0, None); x += (t >= t0) * sum(a * np.sin(TAU * f * r * q) * np.exp(-q / tau) for r, a, tau in ((1, 1, .55), (2, .35, .30), (3.01, .15, .15), (4.2, .06, .08))) * np.clip(q / .006, 0, 1)
    return norm_(x) * g
def s_honk(f0=290, d=.22):
    """Penguin honk."""
    n = ns(d); t = np.arange(n) / SR; u = t / d; f = f0 * (1 + .35 * np.sin(np.pi * u)); p = TAU * np.cumsum(f * (1 + .03 * np.sin(TAU * 38 * t))) / SR; x = np.tanh(2.2 * sum(np.sin(k * p) / k for k in range(1, 9))); return norm_(bp(x, 500, 3200, 2) * np.sin(np.pi * u) ** .5)
def s_iceb(size=1.0):
    """Ice breaks: many sharp cracks and a low plate."""
    n = ns(.7); t = np.arange(n) / SR; x = lp(R.standard_normal(n), 300 / size, 2) * np.exp(-t / .12) * 2.2
    for k in range(34): i = int(abs(R.normal(0, .13)) * SR); m = ns(.03); x[i:i + m] += (hp(R.standard_normal(m), 1800, 2) * np.exp(-np.arange(m) / SR / .005) * R.uniform(.3, 1.6))[:max(0, min(m, n - i))]
    return norm_(x + .4 * np.sin(TAU * 2100 * t) * np.exp(-t / .04))
def s_water(size=1.0, d=.9):
    n = ns(d); t = np.arange(n) / SR; x = bp(R.standard_normal(n), 250 / size, 5200, 2) * np.clip(t / .015, 0, 1) * np.exp(-t / (.20 * size)); x += 1.2 * lp(R.standard_normal(n), 220, 2) * np.exp(-t / (.12 * size))
    for k in range(18): i = int(R.uniform(.05, d * .7) * SR); m = ns(.06); u = np.arange(m) / SR; f = R.uniform(500, 1500); x[i:i + m] += (.25 * np.sin(TAU * f * (1 + 4 * u) * u) * np.exp(-u / .018))[:max(0, min(m, n - i))]
    return norm_(x)
def s_bub(d=.6, f0=300):
    n = ns(d); x = np.zeros(n)
    for k in range(int(d * 26)): i = int(R.uniform(0, max(.01, d - .07)) * SR); m = ns(.06); u = np.arange(m) / SR; f = f0 * R.uniform(.8, 2.6); x[i:i + m] += np.sin(TAU * f * (1 + 7 * u) * u) * np.exp(-u / .015) * R.uniform(.3, 1)
    return norm_(x)
def s_deep(d=1.6, f=48): n = ns(d); t = np.arange(n) / SR; return norm_((np.sin(TAU * f * t + 2 * np.sin(TAU * .9 * t)) + .5 * np.sin(TAU * f * 1.5 * t) + .7 * lp(R.standard_normal(n), 140, 2)) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .7)
def s_whale(d=1.1, f0=180): n = ns(d); t = np.arange(n) / SR; u = t / d; f = f0 * (1 + .7 * np.sin(np.pi * u) - .35 * u); p = TAU * np.cumsum(f) / SR; return norm_(lp(np.tanh(1.6 * (np.sin(p) + .4 * np.sin(2 * p) + .25 * np.sin(3 * p))), 1500, 2) * np.sin(np.pi * u) ** .8)
def s_kaching(): n = ns(.8); t = np.arange(n) / SR; q = np.clip(t - .09, 0, None); return norm_(.7 * bp(R.standard_normal(n), 900, 5000, 2) * np.exp(-t / .02) + (t > .09) * (sum(np.sin(TAU * f * q) * np.exp(-q / .22) for f in (2093, 2637, 3136, 4186)) * .5 + .5 * hp(R.standard_normal(n), 5000, 2) * np.exp(-q / .04)))
def s_heart(): n = ns(.45); t = np.arange(n) / SR; return norm_(sum(np.sin(TAU * 52 * np.clip(t - a, 0, None)) * np.exp(-np.clip(t - a, 0, None) / .055) * (t >= a) * g_ for a, g_ in ((0, 1), (.17, .7))))
def s_buzz(d=.8, f=95): n = ns(d); t = np.arange(n) / SR; return norm_(bp(np.tanh(4 * np.sin(TAU * f * t)) + .3 * R.standard_normal(n), 90, 2400, 2) * np.clip(t / .02, 0, 1) * np.clip((d - t) / .03, 0, 1))
def s_moth(d=1.0): n = ns(d); t = np.arange(n) / SR; return norm_(bp(R.standard_normal(n), 300, 1600, 2) * (.5 + .5 * np.sin(TAU * 27 * t)) ** 2 * np.sin(np.pi * t / d) ** .5)
def s_flap(size=1.0): n = ns(.34 * size); t = np.arange(n) / SR / size; return norm_(lp(R.standard_normal(n), 700 / size, 2) * np.sin(np.pi * np.clip(t / .34, 0, 1)) ** 2 + .3 * bp(R.standard_normal(n), 900, 2600, 2) * np.exp(-((t - .17) / .04) ** 2))
def s_spring(d=.9, f=210): n = ns(d); t = np.arange(n) / SR; return norm_(np.sin(TAU * f * t + 9 * np.exp(-t / .3) * np.sin(TAU * 17 * t)) * np.exp(-t / .32) + .3 * np.sin(TAU * f * 2.02 * t + 5 * np.sin(TAU * 17 * t)) * np.exp(-t / .2))


def s_roll(d, f0=9, f1=3, size=1.0):
    """Plastic ball that rolls: soft rumble with a click per turn."""
    n = ns(d); t = np.arange(n) / SR; p = np.cumsum(np.interp(t, [0, d], [f0, f1])) / SR; return norm_((bp(R.standard_normal(n), 160 / size, 900 / size, 2) * (.55 + .45 * np.sin(TAU * p)) + .5 * bp(R.standard_normal(n), 1500 / size, 4000 / size, 2) * np.exp(-(p % 1) * 14)) * np.clip(t / .05, 0, 1) * np.clip((d - t) / .12, 0, 1))
def s_leaves(d=.5): n = ns(d); t = np.arange(n) / SR; x = hp(R.standard_normal(n), 2200, 2) * (.35 + .65 * np.abs(lp(R.standard_normal(n), 22, 2)) * 30); return norm_(np.clip(x, -4, 4) * np.sin(np.pi * t / d) ** .6)
def s_sniff(): n = ns(.2); t = np.arange(n) / SR; return norm_(bp(R.standard_normal(n), 700, 2600, 2) * np.sin(np.pi * t / .2) ** 1.6 * (.6 + .4 * np.sin(TAU * 31 * t)))
def s_wee(d=.8, f0=520): n = ns(d); t = np.arange(n) / SR; u = t / d; f = f0 * (1 + .9 * np.sin(np.pi * u * .8)) * (1 + .03 * np.sin(TAU * 9 * t)); p = TAU * np.cumsum(f) / SR; return norm_(bp(sum(np.sin(k * p) / k ** 1.2 for k in range(1, 7)), 500, 3200, 2) * np.sin(np.pi * u) ** .4)
def s_trump(d=.55, f0=250): n = ns(d); t = np.arange(n) / SR; u = t / d; f = f0 * (1 + .8 * np.sin(np.pi * u)); p = TAU * np.cumsum(f * (1 + .02 * np.sin(TAU * 33 * t))) / SR; return norm_(bp(np.tanh(3 * sum(np.sin(k * p) / k for k in range(1, 8))), 400, 3600, 2) * np.sin(np.pi * u) ** .5)
# ---- key frames: the same words as in blender/simple.py
P_ = F; Q = lambda s, *w: [F(s, x) if isinstance(x, str) else F(s, *x) for x in w]; E_ = lambda s, w, k=0: F(s, w, k, True); AL = lambda n_, d_, *a: globals()[n_](*a) if n_ in globals() else d_
back, hun, looks, candy = Q('h1_drop', 'back', 'hungry', 'looks', 'candy'); STOP = E_('h1_drop', 'candy') + 2; but, small, fig, whole, big, too1, big2, pop, hunt, mou, full, pla = [S_['h2_grow']] + Q('h2_grow', 'small', 'fight', 'whole', 'big', ('too', 1), ('big', 1), 'ball', 'hunter', 'mouth', 'full', 'plastic'); ple = E_('h2_grow', 'plastic'); land = max(pop + 15, mou - 1); g2 = pop + 12
b3, needs, lun, good, lv, high, so, legs, grw, lon, sl = [S_['h3_legs']] + Q('h3_legs', 'needs', 'lunches', 'good', 'leaves', 'high', 'so', 'legs', 'grow', 'longer', 'slide'); EA = E_('h3_legs', 'high') + 2; s1 = sl + 16; bland = s1 + 20
b4, still, l1, l2, l3, eats, tre, tal = [S_['h4_neck']] + Q('h4_neck', 'still', ('longer', 0), ('longer', 1), ('longer', 2), 'eats', 'trees', 'tall'); bites = [eats, eats + 8, tre + 1, tal + 1]
lng, hold, chu, hea, sma, sto, che, swa, lea, who, tum, che2 = Q('h5_head', 'long', 'hold', 'chubby', ('head', 0), 'small', 'stops', 'chewing', 'swallows', 'leaves', 'whole', 'tummy', ('chewing', 1)); t5 = tum + 4
b6, lit6, so6, be1, gr0, rst, him, gr1, wei, five, ele, stomp = [S_['h6_belly']] + Q('h6_belly', 'little', 'so', ('tummy', 1), ('grows', 0), 'rest', 'him', ('grows', 1), 'weighs', 'five', 'elephants', 'boom')
b7, com, bck, mor, bit, get, brk, tth = [S_['h7_back']] + Q('h7_back', 'comes', 'back', 'more', 'bite', 'gets', 'broken', 'tooth'); bite = E_('h7_back', 'bite') + 1; tthe = E_('h7_back', 'tooth')
b8, ham, now8, bra = [S_['h8_name']] + Q('h8_name', 'hamster', 'now', 'brachiosaurus'); brae = E_('h8_name', 'brachiosaurus'); b9, tra, all9, lit, bal = [S_['h9_ball']] + Q('h9_ball', 'trade', 'all', 'little', 'ball'); push = E_('h9_ball', 'ball') + 3
# 1 the chase: rolling ball, heavy steps, open jaws
A(s_roll(STOP / 24, 10, 7), 0, 1.0); A(t_roar(.6, 130), 0, .8); [A(s_thud(2.0), 2 + 11 * k, .75) for k in range(STOP // 11)]; [A(s_step(1.8), 2 + 11 * k, .55) for k in range(STOP // 11)]; A(s_squeak(1500), 3, .35)
A(s_breath(.3, 700), hun - 10, .6); A(s_chomp(2.0), hun + 1, 1.2); A(s_squeak(1900), hun + 3, .5); A(s_slurp(.4), looks, .7); A(s_whoosh(.3), candy - 6, .6); A(s_chomp(2.2), candy + 2, 1.2); A(s_clunk(), STOP, 1.0); A(s_bonk(520), STOP, .7); A(s_spring(.5, 240), STOP + 2, .35)
# 2 too small, too big, pop, a mouth full of ball
A(s_growl(.9), but, .7); [A(s_squeak(1500 + 120 * (q % 2)), but + 6 + 6 * q, .22) for q in range(max(1, (whole - but - 6) // 6))]; jump(660, whole, big - 2, big2, g=.85, foot=0); A(s_creak(.4), too1, .5)
A(s_pop(), pop, 1.4); A(s_vineboom(1.1), pop, .7); A(s_poof(), pop, .8); A(s_whoosh(.5), pop + 2, .6); jump(470, g2, g=1.2, foot=2.0)
A(s_clunk(), land, 1.0); A(s_bonk(420), land, .9); A(s_spring(.6, 190), land + 2, .5); [A(s_tink(), land + 8 + 6 * q, .45) for q in range(max(2, (ple - land) // 6))]; A(s_squeak(420), full, .5); A(s_trump(.35, 170), ple + 2, .5)
[A(s_step(1.5), b3 + 4 + 8 * q, .35 - .05 * q) for q in range(5)]; A(s_bub(.7, 130), b3 + 5, .9); A(s_growl(.7), needs, .45); A(s_bub(.6, 110), lun, .8); A(s_whoosh(.7), good, .55); A(s_leaves(1.0), lv - 2, .6)
# 3 legs and slide
A(s_leaves(.6), EA, .5); jump(430, legs, legs + 11, legs + 22, foot=1.6); A(s_wee(.9, 640), sl - 1, .75); A(s_slide(1500, 380, .85), sl - 1, .7); A(s_whoosh(.4), s1, .6); A(s_thud(.8), bland, .8); A(s_squeak(900), bland + 2, .5); A(s_boing(520), bland + 1, .5)
# 4 neck
[(A(s_boing(520), x, .35), A(s_thud(1.6), x + 12, .5)) for x in range(b4 + 3, l1 - 10, 14)]; A(s_creak(.4), still, .5); jump(400, l1, l2, l3, foot=0); A(s_swoop(.55, 280, 760, 170), l3 + 5, .6); A(s_wind(1.2), l3 + 2, .4); A(s_leaves(.5), l3, .6)
for t in bites: A(s_leaves(.25), t - 2, .6); A(s_chomp(1.3), t + 4, .8)
[A(s_munch(), tal + 12 + 8 * q, .6) for q in range(max(1, (lng - tal - 10) // 8))]
# 5 head too heavy, small head, no chewing, all goes down whole
A(s_creak(.6), lng, .7); A(s_creak(.5), hold, .8); A(s_slide(900, 240, .5), chu - 4, .7); A(s_thud(2.0), hea + 2, .9); A(s_boing(150), hea + 3, .6); A(s_inflate(.25, 200), sma - 6, .5); A(s_pop(), sma, 1.1); A(s_boing(520), sma + 1, .7); A(s_ding(1568), sma + 4, .45); A(s_whoosh(.4), sma + 5, .5); [A(s_munch(), t, .7) for t in (che - 12, che - 6)]; A(s_clunk(), che + 1, .6)
A(s_slurp(.5), swa, 1.0); A(s_leaves(.5), swa + 2, .6); A(s_slurp(.45), lea, .9); A(s_pop(), who + 2, .8); A(s_gulp(1.8), who + 4, 1.1); A(s_slide(900, 200, max(.4, (t5 - who - 4) / 24)), who + 6, .45); A(s_plop() if 's_plop' in globals() else s_pop(), t5, .9); A(s_bub(.9, 120), t5 + 2, .9); A(s_bub(.6, 150), che2, .7)
# 6 tummy, then all of him, then the step
A(s_growl(.8), b6 + 2, .5); A(s_bub(.8, 110), lit6 - 6, .8); jump(340, be1, be1 + 13, foot=1.8); A(s_bub(.7, 90), gr0 + 4, .8)
jump(300, rst, rst + 12, rst + 24, g=1.35, foot=2.6, step=.86); A(s_deep(1.0, 38), rst + 32, .7); A(s_leaves(.8), him, .45);
st6 = F('h6_belly', 'step') + 2; A(s_vineboom(1.6), st6, .9); A(s_thud(2.8), st6, 1.1); A(s_whoosh(.5), stomp - 8, .5); A(s_vineboom(2.2), stomp, 1.3); A(s_thud(3.6), stomp, 1.5); A(s_deep(1.2, 44), stomp, .9); A(s_leaves(.7), stomp + 3, .5)
# 7 one more bite
[A(s_step(1.7), b7 + 7 * q, .5 + .05 * q) for q in range(max(1, (bit - b7) // 7))]; A(s_growl(1.0), bck, .7); A(t_roar(.45, 140), mor, .6); A(s_whoosh(.3), bite - 6, .7)
A(s_chomp(2.6), bite, 1.3); A(s_gong(170, 1.0), bite, .8); A(s_bonk(330), bite, 1.2); A(s_thud(2.4), bite, 1.0); A(s_spring(.8, 170), bite + 3, .6); A(s_ow(560), bite + 8, .7); A(s_fallwhistle(.5), get, .5); A(s_tink(), tth + 2, 1.2); A(s_ding(2093), tth + 2, .5); A(s_tink(), tth + 9, .6); A(s_squeak(420), tthe + 4, .5)
# 8 the name: the whole giant and a big hello
[A(s_step(1.2), now8 + 5 * q, .30) for q in range(4)]; A(t_hit(2.2), bra, 1.0); A(s_foot(2.6), bra + 8, .55); A(s_trump(.9, 170), bra + 6, .9); A(s_leaves(.8), bra + 6, .4)
# 9 the little ball
A(s_heart(), tra, .6); A(s_yawn(.8, 260), all9, .4); A(s_tink(), lit + 4, .5); A(s_boing(700), push, .6); A(s_roll(max(.4, (NF - push) / 24), 4, 10), push, 1.0); A(s_squeak(700), push + 3, .4)
T0_ = tn(n_total); air = lp(R.standard_normal((2, n_total)), 700, 1) * (.8 + .2 * np.sin(TAU * .11 * T0_)); SFX += air / np.sqrt((air ** 2).mean()) * dbg(-46)

# ================================================================ MUSIC: hunter bass for the chase, one happy walking tune that climbs one step with each new body part, a stop before the name, a slow music box for the little ball
FT = 53; ST = .20
def stroll(t0, t1, g=.4, up=0, full=True):
    ch = ((0, 4, 7, 12), (-3, 0, 4, 9), (-7, -3, 0, 5), (-5, -1, 2, 7))
    for i in range(int(round(t0 / ST)), int(round(t1 / ST))):
        t = i * ST; c = ch[(i // 8) % 4]
        if i % 2 == 0: M(pluck(m2f(FT + up - 12 + c[0 if i % 4 == 0 else 2]), .5, R, .35, .4), t, g * 1.1)
        if i % 4 == 2: [M(pluck(m2f(FT + up + q), .22, R, .6, .6), t, g * .5) for q in c[1:]]
        if full and i % 8 in (0, 3, 5, 6): M(glock(m2f(FT + up + 24 + c[(i * 3) % 4]), .4, R, .8), t, g * .6)
sec = lambda f: f / 24
def chase(f0, f1, g=.55):
    for i in range(int((f1 - f0) / 24 / .17)): t = sec(f0) + i * .17; M(pluck(m2f(FT - 12 + (0, 0, 6, 0, 3, 0, 1, 0)[i % 8]), .3, R, .5, .4), t, g); (M(brass(m2f(FT - 12 + (0, 1)[i // 8 % 2]), .16, .6, R, 'tuba'), t, g * .6) if i % 4 == 0 else None)
chase(0, STOP, .6); chase(but + 4, whole - 2, .35); stroll(sec(g2 + 6), sec(EA - 2), .42, 0); stroll(sec(so), sec(still - 4), .42, 2); stroll(sec(l1), sec(lng), .42, 4); stroll(sec(sma + 4), sec(b6), .42, 5); stroll(sec(be1), sec(b7 - 6), .44, 7); chase(b7 - 4, bite - 4, .6); stroll(sec(bra + 24), sec(b9 - 2), .46, 7)
for f, dur, m0, m1 in ((pop, .6, 50, 68), (lon, .8, 53, 70), (l3, .9, 53, 74), (sma, .5, 55, 72), (gr1, 1.0, 50, 74), (bra - 6, .9, 53, 77)): M(riser(dur, m0, m1), sec(f) - dur * .9, .45)
for f in (g2, lon, l3, sma + 3, gr1): [M(glock(m2f(FT + q), .5, R, .9), sec(f) + .06 + .05 * k, .40) for k, q in enumerate((24, 28, 31))]
for f, c in ((bra, (41, 48, 53, 57, 60)), (bra + 22, (46, 53, 58, 62, 65))): M(pad([m2f(q + 7) for q in c], 1.6, .9, R, .05, .5, 2400), sec(f), 1.0); M(brass(m2f(c[0] + 7), 1.2, .85, R, 'tuba'), sec(f), .6); [M(glock(m2f(q + 31), .6, R, .9), sec(f) + .09 * k, .35) for k, q in enumerate(c)]
for k, q in enumerate((12, 11, 7, 4, 0, 4)): M(glock(m2f(FT + 12 + q), .8, R, .8), sec(b9) + .30 * k, .55)      # slow music box
M(pad([m2f(q) for q in (50, 53, 57)], 2.0, .6, R, .3, .6, 1200), sec(b9), .5)
for f in (land + 6, bland + 4, tthe + 2):                                                                     # two-note jokes
    for k, q in enumerate((7, 0)): t = sec(f) + .16 * k; M(brass(m2f(FT - 12 + q), .13 + .12 * k, .6, R, 'tuba'), t, .5); M(pluck(m2f(FT + 12 + q), .6, R, .5, .5), t, .5)

# ================================================================ MIX
voice, vsr = read_wav(os.path.join(ROOT, os.environ.get('VOICEWAV', 'voice/voice.wav')))
voice = voice[0]
if vsr != SR:
    voice = signal.resample_poly(voice, SR, vsr)
Vx = np.zeros(n_total)
Vx[:len(voice)] = voice[:n_total]
Vx = hp(Vx, 70)
Vx = peq(Vx, 3000, 2.0, 1.0)
spans = [(l['start'], l['speech_end']) for l in TL['lines'] if l['text']]
g = np.ones(n_total)
for a, b in spans:
    g[max(ns(a - 0.1), 0):ns(b + 0.15)] = 0
k = ns(0.15)
g = np.convolve(g, np.ones(k) / k, mode='same')
MUS *= (dbg(-6) + (1 - dbg(-6)) * g)[None, :]
SFX *= (dbg(-4) + (1 - dbg(-4)) * g)[None, :]
ir = make_ir(1.8, 5)
MUS = 0.8 * MUS + 0.3 * convolve_st(MUS, ir)[:, :MUS.shape[1]]
Vx *= dbg(-17 - integrated(st(Vx)))
MUS *= dbg(-17 - 17 - integrated(MUS))   # tune 17 dB under the voice; single stings may be louder
SFX *= dbg(-23 - integrated(SFX))
LA, LB, LM = [float(q) for q in os.environ.get('LOOPG', '0,4,7').split(',')]; t_ = np.arange(n_total) / SR; _e = np.clip((t_ - DUR + .62) / .2, 0, 1); SFX *= dbg(LA * np.clip((.45 - t_) / .2, 0, 1) + (LB - 4 * np.clip((t_ - DUR + .13) / .03, 0, 1)) * _e)[None, :]; MUS *= dbg(LM * _e)[None, :]      # full sound from the first sample, so the loop has no dip
hush = np.ones(n_total)
for qa, qb in (((bite - 3) / 24, (bite - .4) / 24), ((bra - 7) / 24, (bra - .4) / 24)): hush *= 1 - np.clip(np.minimum((t_ - qa) / .05, (qb - t_) / .02), 0, 1) * .97      # quiet beat before the bite and before the name
SFX *= hush[None, :]; MUS *= hush[None, :]
# effects step back under every spoken word: above 200 Hz the bed stays 7 dB below the voice, the deep boom keeps its punch
from scipy.ndimage import maximum_filter1d, uniform_filter1d
def env(x, w): return np.sqrt(uniform_filter1d(x ** 2, ns(w)) + 1e-12)
lowS = np.stack([lp(c, 200, 2) for c in SFX]); lowM = np.stack([lp(c, 200, 2) for c in MUS]); hiS, hiM = SFX - lowS, MUS - lowM
talk = np.zeros(n_total)
for q in TL['shots']:
    for l in q['lines']:
        for w in l['words']: talk[max(0, ns(w[1] - .03)):ns(w[2] + .02)] = 1
ve = maximum_filter1d(env(Vx, .06), ns(.12)); be = maximum_filter1d(env((hiS + hiM).mean(0), .03), ns(.05)); gb = np.where(talk > 0, np.clip(ve * dbg(-8) / be, .06, 1), 1.0); gb = uniform_filter1d(gb, ns(.035)); gl = uniform_filter1d(np.where(talk > 0, .40, 1.0), ns(.06))
SFX = lowS * gl[None, :] + hiS * gb[None, :]; MUS = lowM * gl[None, :] + hiM * gb[None, :]
SFX = SFX + POPS * .15
mix = st(Vx) + MUS + SFX
mix *= dbg(-14 - integrated(mix))
mix = np.tanh(mix / 0.95) * 0.95
mix = mix[:, :ns(DUR)]
TAG = ''
write_wav(os.path.join(HERE, f'mix{TAG}.wav'), mix, 24)
write_wav(os.path.join(HERE, f'music{TAG}.wav'), MUS[:, :ns(DUR)], 16)
write_wav(os.path.join(HERE, f'sfx{TAG}.wav'), SFX[:, :ns(DUR)], 16)
k_ = dbg(-14 - integrated(st(Vx) + MUS + SFX))
k_ *= min(1, dbg(-1) / (k_ * max(np.abs(Vx).max(), np.abs(MUS).max(), np.abs(SFX).max())))      # stems share one gain, -1 dBFS ceiling
write_wav(os.path.join(HERE, f'stem_sfx{TAG}.wav'), SFX[:, :ns(DUR)] * k_, 24)
write_wav(os.path.join(HERE, f'stem_voice{TAG}.wav'), st(Vx)[:, :ns(DUR)] * k_, 24)
write_wav(os.path.join(HERE, f'stem_music{TAG}.wav'), MUS[:, :ns(DUR)] * k_, 24)
print('voice LUFS', round(integrated(st(Vx)), 1), 'music LUFS', round(integrated(MUS), 1), 'gap dB', round(integrated(st(Vx)) - integrated(MUS), 1))
print('mix', round(DUR, 2), 'LUFS', round(integrated(mix), 1), 'peak', round(float(np.max(np.abs(mix))), 3))
