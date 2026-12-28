"""Fox Short: comic SFX on the acted frames + short stings + the voice -> audio/mix.wav (48 kHz stereo, -14 LUFS)."""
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
    """He pushes with a closed throat: 'hhnngh'. Lower when he is bigger."""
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
# ---- key frames: the same words as in blender/foxfilm.py
q_ = lambda s, *w: [F(s, x) if isinstance(x, str) else F(s, *x) for x in w]
crun1, fif, mil, this1, fox1, just1, fnd, out1 = q_('f1_drop', 'run', 'fifty', 'million', 'this', 'fox', 'just', 'found', 'out'); SNAP = 10; SNAP2 = this1 - 19; SNM = (SNAP + SNAP2) // 2; b2 = S_['f2_claws']; ever, clw, badw, climb, so2, get2, sharp, need, now2, up2, tree2, croc2, only, look2_ = q_('f2_claws', 'forever', 'claws', 'bad', 'climbing', 'so', 'get', 'sharp', 'needles', 'now', 'up', 'tree', 'crocodile', 'only', 'look')
b3 = S_['f3_small']; heavy, bran, bends, those, teeth, so3, body, small, now3, tiny, bran2, jumps, back3 = q_('f3_small', 'heavy', 'branch', 'bends', 'those', 'teeth', 'so', 'body', 'small', 'now', 'tiny', ('branch', 1), 'jumps', 'back')
b4 = S_['f4_legs']; long4, shake, thin, so4, legs4, short, now4, tum, hug = q_('f4_legs', 'long', 'shake', 'thin', 'so', ('legs', 1), 'short', 'now', 'tummy', 'hug')
b5 = S_['f5_tail']; runs5, tips, so5, extra5, long5, now5, runs6, road = q_('f5_tail', 'runs', 'tips', 'so', 'extra', 'long', 'now', ('runs', 1), 'road'); over5 = F('f5_tail', 'over', 0, True)
b6 = S_['f6_feet']; lunch, ground, only6, way6, so6, back6, feet6, extra6, bendy, now6, run6, down6, head6, squir = q_('f6_feet', 'lunch', 'ground', 'only', 'way', 'so', 'back', 'feet', 'extra', 'bendy', 'now', 'run', 'down', 'head', 'squirrel')
b7 = S_['f7_back']; croc7, comes, mouth, open7, little, runs7, around, tree7, and7, big7, bite7, wood = q_('f7_back', 'crocodile', 'comes', 'mouth', 'open', 'little', 'runs', 'around', 'tree', 'and', 'big', 'bite', 'wood'); woode = F('f7_back', 'wood', 0, True)
b8 = S_['f8_name']; mia, so8, g1, g2, g3, gpa = q_('f8_name', 'miacis', 'so', 'great', ('great', 1), ('great', 2), 'grandpa'); gpae = F('f8_name', 'grandpa', 0, True)
b9 = S_['f9_end']; much, later, anim9, him9, dogs, bears, foxes = q_('f9_end', 'much', 'later', 'animals', 'him', 'dogs', 'bears', 'foxes')
EB = b7 - 5; SP = .125
HIT1 = clw - 2
BITE = bite7 + 3; LEAP9 = anim9 - 6; LAND9 = LEAP9 + 11
def s_yelp(f=760, d=.26):
    """Small fox yelp: up fast, then down."""
    n = ns(d); t = np.arange(n) / SR; u = t / d; ff = f * (1 + .55 * np.sin(np.pi * u ** .6) - .25 * u); p = TAU * np.cumsum(ff * (1 + .02 * np.sin(TAU * 31 * t))) / SR; r = np.random.default_rng(int(f)); return norm_(bp(sum(np.sin(k * p) / k ** 1.1 for k in range(1, 8)) + .12 * r.standard_normal(n), 500, 4200, 2) * np.sin(np.pi * u ** .6) ** .6)
def s_jaw(size=2.4):
    """Big jaws shut: teeth clack, hollow mouth, low push."""
    n = ns(.45); t = np.arange(n) / SR; r = np.random.default_rng(77); return norm_(.9 * bp(r.standard_normal(n), 1200, 5200, 2) * np.exp(-t / .010) + .8 * sum(a * np.sin(TAU * f * t) * np.exp(-t / q) for f, a, q in ((620, 1, .022), (980, .7, .016), (260, .9, .05))) + 1.1 * np.sin(TAU * np.cumsum(120 * np.exp(-t / .05) + 48) / SR) * np.exp(-t / .11))
def run_(f0, f1, step, size, g):
    """Running feet: two beats close together, then a gap (gallop)."""
    f = f0; k = 0
    while f < f1: A(s_foot(size) if size > 1 else s_step(size), f, g * (1 if k % 2 == 0 else .7), .15 * (-1) ** k); f += step * (.38 if k % 2 == 0 else .62) * 2; k += 1
POP1 = lambda f, a, b, g=1.0: (A(s_whoosh(.16), f - 4, .35 * g), put(POPS, s_bloop(a), (f + 1) / 24, .9 * g, 0), put(POPS, s_bloop(b, .16), (f + 3.6) / 24, 1.05 * g, 0), A(s_ding(1568), f + 5, .32 * g))
# 1 the hook: she runs in roaring, snap at 0.4 s, hair flies, gallop, second snap, the look back
A(t_roar(.42, 120), 0, 1.0); A(s_yelp(820), 2, .8); A(s_whoosh(.16), SNAP - 5, .7); A(s_jaw(2.6), SNAP, 1.7); A(s_vineboom(1.3), SNAP, .8); A(s_yelp(980, .20), SNAP + 3, .7)
run_(0, HIT1 - 9, 5.5, 2.4, .62); run_(1, HIT1 - 9, 3.4, .8, .30)
A(s_whoosh(.16), SNM - 5, .6); A(s_jaw(2.1), SNM, 1.2); A(s_yelp(1040, .16), SNM + 3, .5); A(s_whoosh(.16), SNAP2 - 5, .6); A(s_jaw(2.3), SNAP2, 1.4); A(s_yelp(900, .22), SNAP2 + 3, .6); A(s_leaves(.3), SNM + 1, .5); A(s_leaves(.3), SNAP2 + 1, .5); A(t_roar(.75, 112), SNAP2 + 7, 1.0); A(s_vineboom(1.0), SNM, .6); A(s_vineboom(1.1), SNAP2, .7); A(s_breath(.35, 800), this1 - 6, .7); A(s_squeak(1500), this1 + 3, .4); A(s_bonk(520), fnd, .55); A(s_yelp(1080, .42), out1 + 2, .8)
# 2 trunk, he slides down, needles, up
A(s_whoosh(.35), HIT1 - 8, .6); A(s_thud(1.6), HIT1, 1.0); A(s_leaves(.4), HIT1 + 1, .45); A(s_scrub(), badw - 2, .7); A(s_slide(900, 260, .7), badw + 4, .7); A(s_squeak(1500), climb, .35)
A(s_snip(), sharp, .9); [A(s_tink(), sharp + 3 * k, .55) for k in range(4)]; POP1(sharp - 1, 620, 700, .8)
[A(s_step(.7), now2 + 3 * k, .40) for k in range(max(2, (tree2 - now2) // 3))]; A(s_jaw(2.0), croc2 + 4, .9); A(t_roar(.7, 105), only, .7); A(s_thud(1.8), look2_ + 6, .5)
# 3 the branch bends, he shrinks, the branch throws him
A(s_creak(.9), bran, 1.0); A(s_creak(.7), bends + 4, 1.0); A(t_roar(.8, 100), those, .75); A(s_breath(.6, 420), so3, .5)
POP1(small, 520, 780, 1.25); A(s_boing(700), small + 5, .5); A(s_boing(420), jumps, 1.1); A(s_spring(.8, 230), jumps + 1, .8); A(s_leaves(.7), jumps + 1, .7); A(s_jaw(2.4), jumps + 3, 1.2); A(s_ow(330), jumps + 8, .7); A(s_wee(.6, 700), jumps + 3, .7); A(s_thud(.8), jumps + 22, .7)
# 4 shaking legs, short legs, hug
[A(s_tink(), shake + 3 * k, .22) for k in range(max(3, (so4 - shake) // 3))]; A(s_creak(.5), thin, .5); POP1(short, 700, 560, 1.1); A(s_squeak(700), short + 5, .45); A(s_flap(.8), hug - 2, .5); A(s_whistle(.4), hug + 8, .35)
# 5 tips over, long tail, road
[A(s_step(.6), runs5 + 3 * k, .34) for k in range(4)]; A(s_swoop(.45, 640, 720, 200), tips, .8); A(s_bonk(440), over5 - 4, .9); A(s_spring(.5, 260), over5 - 2, .4)
A(s_zip(.45), extra5 - 2, .9); POP1(long5, 600, 820, 1.15); [A(s_step(.6), runs6 + 2.6 * k, .36) for k in range(max(4, int((road + 8 - runs6) / 2.6)))]
# 6 lunch, stuck, bendy feet, head first
A(s_chirp() if 's_chirp' in globals() else t_chirp(), lunch, .5); A(s_scrub(), only6 + 8, .6); A(s_squeak(1300), way6 + 2, .4); A(s_creak(.45), back6 + 2, .6); [A(s_celery(), x, .45) for x in (feet6,)]; POP1(bendy, 560, 760, 1.15); A(s_boing(620), bendy + 5, .45)
A(s_whoosh(.4), now6, .55); [A(s_step(.6), run6 + 3 * k, .38) for k in range(max(4, (b7 - run6) // 3))]; A(s_whoosh(.35), EB - 6, .55)
# 7 she comes, round the tree, a bite of wood
run_(croc7, BITE - 6, 6, 2.6, .60); A(t_roar(.9, 98), mouth - 4, 1.0); A(s_yelp(1150, .3), little - 4, .6); [A(s_step(.6), runs7 + 2.4 * k, .36) for k in range(max(4, int((and7 - runs7) / 2.4)))]; A(s_whoosh(.5), around, .6); A(t_roar(.5, 125), big7 - 4, .7)
A(s_jaw(3.0), BITE, 1.5); A(s_celery(), BITE + 1, 1.0); A(s_bonk(250), BITE, 1.0); A(s_vineboom(1.4), BITE, .8); A(s_spring(.7, 160), BITE + 5, .6); A(s_ow(300), woode + 2, .6)
# 8 the name, the beard
A(t_hit(1.8), mia, .9); A(s_ding(2093), mia + 4, .45); [put(POPS, s_bloop(x), (g_ + 1) / 24, .75, 0) for g_, x in ((g1, 420), (g2, 380), (g3, 340))]; A(s_poof(), gpa - 1, .8); A(s_scrub(), gpa + 6, .3); A(s_sniff(), gpae + 2, .7); A(s_breath(.3, 900), gpae + 5, .8); A(s_poof(), gpae + 7, .6)
# 9 off the nose, run, three faces, big again, the roar that starts the film
A(s_whoosh(.3), LEAP9, .6); A(s_yelp(1000, .25), LEAP9 + 2, .5); A(s_thud(.9), LAND9, .6); A(s_celery(), LAND9 + 4, .8); run_(LAND9 + 8, NF, 5.5, 2.4, .55); run_(LAND9 + 2, NF, 3.4, .8, .30)
A(s_flap(.9), dogs, .6); A(s_growl(.35), bears, .6); POP1(foxes, 620, 440, 1.3); A(t_roar(.6, 118), NF - 15, .8)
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
chase(0, HIT1 - 2, .62); stroll(sec(sharp), sec(tree2 + 10), .42, 0); chase(croc2, b3 + 6, .34); stroll(sec(b3 + 6), sec(bran - 2), .38, 0); chase(bends, small - 6, .42); stroll(sec(small + 4), sec(shake - 4), .42, 2); stroll(sec(short + 2), sec(tips), .42, 4); stroll(sec(long5), sec(only6), .42, 5); stroll(sec(bendy), sec(b7 - 6), .44, 7); chase(b7 - 4, BITE - 6, .62); stroll(sec(mia + 24), sec(gpae), .40, 7); chase(LAND9, NF, .62)
for f, dur, m0, m1 in ((sharp, .5, 55, 72), (small, .7, 50, 70), (short, .6, 53, 72), (long5, .8, 53, 74), (bendy, .7, 53, 75), (mia - 6, .7, 53, 77), (foxes, .5, 55, 74)): M(riser(dur, m0, m1), sec(f) - dur * .9, .45)
for f in (sharp + 3, small + 4, short + 3, long5 + 3, bendy + 3): [M(glock(m2f(FT + q), .5, R, .9), sec(f) + .06 + .05 * k, .40) for k, q in enumerate((24, 28, 31))]
for f, c in ((mia, (41, 48, 53, 57, 60)),): M(pad([m2f(q + 7) for q in c], 1.6, .9, R, .05, .5, 2400), sec(f), 1.0); M(brass(m2f(c[0] + 7), 1.2, .85, R, 'tuba'), sec(f), .6); [M(glock(m2f(q + 31), .6, R, .9), sec(f) + .09 * k, .35) for k, q in enumerate(c)]
for f in (over5 + 2, woode + 4):                                                                     # two-note jokes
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
LA, LB, LM = [float(q) for q in os.environ.get('LOOPG', '0,7,9').split(',')]; t_ = np.arange(n_total) / SR; _e = np.clip((t_ - DUR + .62) / .2, 0, 1); SFX *= dbg(LA * np.clip((.45 - t_) / .2, 0, 1) + (LB - 4 * np.clip((t_ - DUR + .13) / .03, 0, 1)) * _e)[None, :]; MUS *= dbg(LM * _e)[None, :]      # full sound from the first sample, so the loop has no dip
hush = np.ones(n_total)
for qa, qb in (((BITE - 3) / 24, (BITE - .4) / 24), ((mia - 7) / 24, (mia - .4) / 24)): hush *= 1 - np.clip(np.minimum((t_ - qa) / .05, (qb - t_) / .02), 0, 1) * .97      # quiet beat before the bite and before the name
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
e_ = ns(.5); mix[:, -e_:] *= np.linspace(1, dbg(-2.8), e_)                             # the end meets the start: same level at the loop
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
