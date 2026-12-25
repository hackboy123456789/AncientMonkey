"""Penguin Short: comic SFX on the acted frames + short stings + the voice -> audio/mix.wav (48 kHz stereo, -14 LUFS)."""
import os, sys
import numpy as np
from scipy import signal
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lib_audio import *
from sfxlib import *
P = [s['id'] for s in TL['shots']]
CUT = []


def at(d, f): return SHOT[P[d - 1]]['start'] + f / 24
def A(x, d, f, g=.5, p=0.0): put(SFX, x, max(0, at(d, f)), g, p)
def M(x, t, g=1.0): put(MUS, x, max(0, t), g)
def grow(d, *fs, size=1.0, wet=False):
    """a body part jumps bigger: creak - pop - bounce, each one lower and heavier"""
    for k, f in enumerate(fs):
        s = size * (1 + .45 * k); w = under if wet else (lambda x, fc=0: x); A(w(s_creak(.25), 1500), d, f - 6, .45); A(s_pop(), d, f, 1.0); A(w(s_thud(s), 1200), d, f + 1, .65); A(s_boing(330 - 55 * k), d, f + 1, .38)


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

# 1 the ice: airport chime, flap, belly flop, CHOMP
A(s_chime(), 1, 0, 1.0); A(s_wind(2.2), 1, 0, .35); A(s_thud(.4), 1, 2, .3); A(s_squeak(1500), 1, 15, .35); A(s_squeak(1700), 1, 18, .3); A(s_deep(1.3, 44), 1, 17, .7); A(s_bub(.5, 170), 1, 19, .5); A(s_vineboom(1.0), 1, 27, .32); A(s_squeak(260), 1, 37, .35); A(s_honk(330, .16), 1, 41, .5); A(s_flutter(.35, 60), 1, 43, .15); A(s_ding(2093), 1, 48, .4)
for k in range(8): A(s_slap(), 1, 59 + 3.1 * k, .35, .4 * (-1) ** k)
for k in range(9): A(s_flap(.5), 1, 59 + 2.7 * k, .45)
A(s_slide(300, 900, .3), 1, 84, .5); [A(s_flap(.4), 1, 85 + 1.5 * k, .5) for k in range(6)]; A(s_honk(420, .25), 1, 88, .5); A(s_splat(), 1, 95, 1.1); A(s_thud(.9), 1, 95, .9); A(s_poof(), 1, 96, .5); A(s_squeak(520), 1, 99, .7); A(s_squeak(420), 1, 104, .5)
A(s_step(.6), 1, 113, .4); A(s_deep(1.0), 1, 117, .9); A(s_bub(.6, 160), 1, 119, .5); A(s_water(1.0, .6), 1, 125, .5); A(s_chomp(2.6), 1, 135, 1.3); A(s_iceb(1.5), 1, 137, 1.3); A(s_thud(2.4), 1, 137, 1.1); A(s_water(1.6), 1, 138, .8); A(s_bub(.5, 260), 1, 147, .4); A(s_creak(.3), 1, 145, .3); A(s_vineboom(1.2), 1, 156, .9)
# 2 the mosasaur
A(s_deep(2.4), 2, 0, 1.1); A(s_bub(2.0, 220), 2, 0, .45); [A(under(s_munch(), 1800), 2, 3 + 5 * k, .8) for k in range(6)]; A(under(s_iceb(.8), 1600), 2, 5, .6); A(s_whale(1.0, 170), 2, 26, .55); A(under(s_mower(1.0, 60, 48), 900), 2, 28, .7); A(under(s_horn(60, .3), 1500), 2, 44, .8); A(s_bub(.5, 200), 2, 50, .5)
A(s_water(1.8, 1.0), 2, 64, .8); A(s_deep(1.2, 42), 2, 64, .7); A(s_squeak(1300), 2, 68, .4); A(s_patter(), 2, 76, .30); A(s_tink(), 2, 81, .4); A(s_honk(520, .12), 2, 84, .3); A(s_squeak(300), 2, 93, .5); A(s_growl(.5), 2, 94, .4); A(s_gulp(1.0), 2, 103, .7)
A(s_creak(.4), 2, 122, .4); A(s_whale(.5, 260), 2, 130, .25); A(s_chomp(1.0), 2, 141, .9); A(s_iceb(.6), 2, 142, .8); [A(s_munch(), 2, 146 + 3.5 * k, .55) for k in range(4)]
# 3 the bones
[A(s_step(.5), 3, 1 + 2.5 * k, .3) for k in range(4)]; A(s_breath(.25, 1100), 3, 8, .5); A(s_boing(400), 3, 13, .4); A(s_fallwhistle(.3), 3, 16, .4); A(s_water(1.1, .8), 3, 24, 1.1); A(s_pop(), 3, 24, .6)
A(s_bub(1.6, 260), 3, 32, .7); A(s_deep(2.4), 3, 32, .8); A(s_zap(.3), 3, 40, .5); A(s_xray(1.2), 3, 42, .32); A(s_clunk(), 3, 44, 1.0); A(s_slide(700, 160, 1.1), 3, 46, .4); A(under(s_thud(2.4), 1500), 3, 74, 1.4); A(s_clunk(), 3, 74, .8); A(s_gong(110, .8), 3, 74, .5); A(s_bub(.8, 200), 3, 76, .4); A(s_deep(2.0), 3, 80, .6)
A(s_xray(1.2), 3, 90, .22)
for k, f in enumerate((94, 99, 104, 109, 114)): A(s_pop(), 3, f, .95); A(s_ding(m2f(72 + (0, 4, 7, 12, 16)[k])), 3, f, .45); A(s_bub(.25, 420), 3, f, .3)
A(s_slide(260, 1500, .42), 3, 115, .6); A(s_bub(.6, 420), 3, 114, .7)
A(s_water(1.2, .8), 3, 127, 1.0); A(s_snap(), 3, 127, .7); A(s_pop(), 3, 128, 1.0); A(s_inflate(.28, 150), 3, 133, .8); A(s_squeak(700), 3, 138, .6); A(s_squeak(840), 3, 142, .5); A(s_boing(520), 3, 139, .35); A(s_creak(.25), 3, 148, .4); A(s_squeak(620), 3, 156, .5)
# 4 the ring finger
A(s_squeak(560), 4, 2, .5); [A(s_flap(.45), 4, 13 + 3.7 * k, .55) for k in range(5)]; [A(s_squeak(880 + 60 * (k % 2)), 4, 14 + 3.7 * k, .25) for k in range(5)]; A(s_breath(.35, 900), 4, 30, .5); A(s_whirr(.5, 260), 4, 38, .3)
A(s_poof(), 4, 54, .5); A(s_snap(), 4, 54, .5); [A(s_pop(), 4, 61 + 5 * k, .8) for k in range(3)]; [A(s_ding(m2f(72 + 2 * k)), 4, 61 + 5 * k, .35) for k in range(3)]; A(s_pop(), 4, 82, 1.0); A(s_slide(220, 1700, .65), 4, 84, .75); A(s_garage(.55, 90), 4, 85, .5); A(s_flap(1.4), 4, 95, .8)
A(s_snap(), 4, 102, .6); A(s_flap(1.2), 4, 104, .8); A(s_whoosh(.35), 4, 110, .8); A(s_flap(1.3), 4, 111, 1.0); A(s_poof(), 4, 113, .6); A(s_wind(.8), 4, 112, .4); A(s_thud(.5), 4, 121, .5)
A(s_slide(900, 1900, .4), 4, 131, .35); A(s_tink(), 4, 140, .9); A(s_kaching(), 4, 141, 1.0); A(s_ding(2637), 4, 140, .5); A(s_gulp(.8), 4, 164, .6); [A(s_tink(), 4, 148 + 7 * k, .22) for k in range(3)]
# 5 the growth
A(s_deep(1.0, 45), 5, 2, .7); A(s_water(1.4, .7), 5, 3, .5); A(s_growl(.7), 5, 14, .5); A(s_slurp(.45), 5, 23, .9); A(s_drip() if 's_drip' in globals() else s_tink(), 5, 34, .4); A(s_growl(.6), 5, 36, .55); A(s_patter(), 5, 33, .3)
A(s_inflate(.3, 100), 5, 49, .5); grow(5, 57, size=.9); A(s_poof(), 5, 57, .6); A(s_vineboom(.8), 5, 57, .5); [A(s_tick(), 5, 62 + 2 * k, .4) for k in range(5)]; A(s_inflate(.35, 80), 5, 68, .7); grow(5, 77, size=2.0); A(s_poof(), 5, 77, .8); A(s_vineboom(1.5), 5, 77, .9); [A(s_tick(), 5, 80 + 1.3 * k, .5) for k in range(9)]
[A(s_munch(), 5, 95 + 3 * k, .5, .4) for k in range(3)]; A(s_pop(), 5, 105, .7); A(s_gulp(1.4), 5, 108, .8); A(s_squeak(1000), 5, 112, .3)
A(s_fallwhistle(.5), 5, 122, .6); A(s_thud(2.6), 5, 138, 1.3); A(s_clunk(), 5, 138, 1.2); A(s_glass() if 's_glass' in globals() else s_tink(), 5, 138, .5); A(s_boing(300), 5, 139, .9); A(s_slide(300, 1300, .25), 5, 139, .5); [A(s_tink(), 5, 142 + 2.5 * k, .45) for k in range(5)]; A(s_honk(240, .3), 5, 142, .5); A(s_buzz(.35, 60), 5, 146, .25)
A(s_creak(.5), 5, 158, .6); A(s_clunk(), 5, 170, 1.0); A(s_buzz(1.0, 100), 5, 171, .35); A(s_tink(), 5, 173, .4); A(s_moth(1.1), 5, 172, .55); A(s_bonk(1500), 5, 188, .25); A(s_clunk(), 5, 194, 1.1)
# 6 the vault
A(s_chomp(2.6), 6, 7, 1.3); A(s_iceb(1.6), 6, 9, 1.3); A(s_thud(2.4), 6, 9, 1.0); A(s_water(1.6), 6, 10, .8); A(s_honk(200, .25), 6, 12, .5); A(s_deep(2.0, 40), 6, 18, 1.0); A(t_thunder(1.6, 1.0), 6, 34, .35); [A(s_squeak(420 + 60 * (k % 2)), 6, 25 + 9 * k, .25) for k in range(3)]
A(s_creak(.5), 6, 62, .6); A(s_step(2.0), 6, 75, .6); A(s_step(2.2), 6, 83, .8); A(s_creak(.4), 6, 86, .4); A(s_heart(), 6, 86, 1.0)
A(s_slap(), 6, 114, 1.0); A(s_thud(2.2), 6, 115, 1.0); A(s_iceb(.7), 6, 115, .7); A(s_creak(.25), 6, 116, .5); A(t_hit(1.8), 6, 120, .9); A(s_water(2.4, 1.4), 6, 120, 1.4); A(s_iceb(1.8), 6, 120, 1.2); A(s_thud(2.8), 6, 120, 1.2); A(s_whoosh(.5), 6, 121, 1.2); A(t_roar(.8, 150), 6, 121, .8); A(s_snap(), 6, 127, 1.4); A(s_chomp(2.8), 6, 125.6, 1.3); A(s_clunk(), 6, 127, .9); A(s_flap(1.8), 6, 131, 1.2); A(s_flap(1.8), 6, 141, 1.0)
A(s_deep(1.4, 60), 6, 146, .5); [A(s_flap(1.9), 6, 150 + 18 * k, 1.0) for k in range(2)]; A(s_chomp(1.2), 6, 157, .5); A(s_chomp(1.0), 6, 171, .4); A(s_wind(1.6), 6, 148, .8); A(s_breath(.5, 900), 6, 168, .6)
# 7 hello
A(s_fallwhistle(.4), 7, 2, .5); A(s_water(2.4, 1.3), 7, 13, 1.3); A(s_thud(2.4), 7, 13, .9); A(s_clunk(), 7, 14, .9); A(s_pop(), 7, 16, .9); A(s_boing(330), 7, 17, .5); [A(s_flap(.4), 7, 18 + 3 * k, .4, .5 * (-1) ** k) for k in range(5)]; A(s_bub(.6, 220), 7, 24, .5); A(s_squeak(900), 7, 29, .5); A(s_ding(1568), 7, 32, .5); A(s_growl(.5), 7, 35, .4)
A(s_wind(4.6), 7, 46, .9); A(s_whoosh(.45), 7, 47, 1.0); A(t_hit(2.0), 7, 55, .65); A(s_flap(2.0), 7, 55, 1.1); A(s_thud(2.4), 7, 55, .6); [A(s_flap(1.9), 7, 72 + 31 * k, .8) for k in range(3)]; A(s_whoosh(.5), 7, 92, .6); A(s_whoosh(.4), 7, 122, .5); A(s_boing(480), 7, 134, .35); A(s_ding(2093), 7, 145, .45)
# 8 landing
A(s_wind(4.0), 8, 0, .7); A(s_chime(), 8, 1, .55); A(s_tink(), 8, 12, .5); A(s_slurp(.35), 8, 28, .45); A(s_breath(.7, 500), 8, 36, .5); A(s_squeak(1200), 8, 82, .5); A(s_scratch(), 8, 83, .8); [A(s_tink(), 8, 84 + 2.2 * k, .25) for k in range(4)]; A(s_slide(1500, 500, .3), 8, 86, .45); A(s_tink(), 8, 88, .5); A(s_gulp(1.2), 8, 91, .8)
A(s_fallwhistle(.62), 8, 95, 1.1); [A(s_flap(.5), 8, 97 + 2 * k, .5) for k in range(6)]
for k, f in enumerate((109, 116, 123)): A(s_water(.9, .5), 8, f, .9); A(s_slap(), 8, f, .9); A(s_boing(300 + 70 * k), 8, f, .7); A(s_honk(420 + 60 * k, .12), 8, f + 1, .5)
A(s_thud(2.0), 8, 130, 1.3); A(s_iceb(.8), 8, 130, .9); A(s_spring(1.1, 190), 8, 130, 1.0); A(s_poof(), 8, 131, .5); A(s_whoosh(.3), 8, 133, .5); A(s_squeak(900), 8, 141, .40); A(s_squeak(700), 8, 149, .35)
A(s_honk(360, .10), 8, 151, .30); [A(s_step(.6), 8, 165 + 3.4 * k, .5) for k in range(5)]; [A(s_clunk(), 8, 166 + 7 * k, .2) for k in range(2)]; A(s_flutter(.2, 60), 8, 184, .15); A(s_step(1.2), 8, 181, .6); A(s_chime(), 8, 180, .7)
# camera cuts
for d, f in ((1, 58), (1, 112), (2, 60), (2, 118), (3, 32), (3, 90), (4, 55), (4, 101), (4, 130), (5, 48), (5, 95), (5, 121), (5, 157), (6, 58), (6, 146), (8, 43), (8, 95)): A(s_whoosh(.22, d % 2 == 0), d, f - 3, .30)
# scene changes: the sound of the thing that hides the cut
A(s_water(1.4, 1.0), 1, 155, 1.0); A(s_bub(.8, 240), 2, 0, .8); A(s_whoosh(.6), 2, 152, 1.0); A(s_deep(1.0, 50), 2, 150, 1.0); A(s_squeak(300), 3, 164, .6); A(s_whoosh(.4), 3, 165, .7); A(s_garage(.5, 75), 4, 169, .9); A(s_flap(1.6), 4, 172, .9); A(s_whoosh(.5), 5, 194, .9); A(s_water(2.0, 1.2), 6, 178, 1.2); A(s_flap(2.2), 7, 149, 1.2); A(s_whoosh(.5), 7, 149, .8)
S0 = tn(n_total); air = lp(R.standard_normal((2, n_total)), 700, 1) * (.8 + .2 * np.sin(TAU * .11 * S0)); SFX += air / np.sqrt((air ** 2).mean()) * dbg(-46)

# ================================================================ MUSIC: elevator bossa for the passenger; it stops when somebody bites, storms before the jump, soars above the clouds
FT = 53
def bossa(t0, t1, g=.4, step=.21, up=0):
    ch = ((0, 4, 7, 11), (-3, 0, 4, 7), (2, 5, 9, 12), (-5, -1, 2, 5))
    for i, t in enumerate(np.arange(t0, t1, step)):
        c = ch[(i // 8) % 4]
        if i % 8 in (0, 3, 6): [M(pluck(m2f(FT + up + q), .45, R, .55, .5), t, g * .55) for q in c]
        if i % 4 == 0: M(pluck(m2f(FT + up - 12 + c[0]), .7, R, .3, .4), t, g * 1.2)
        if i % 8 in (2, 5, 7): M(glock(m2f(FT + up + 24 + c[(i * 5) % 4]), .5, R, .8), t, g * .7)
bossa(.05, at(1, 94), .5); bossa(at(3, 136), at(4, 82), .36); bossa(at(8, 2), at(8, 82), .46, up=2); bossa(at(8, 158), DUR, .42)
for d, f, dur, m0, m1 in ((1, 137, .5, 40, 58), (3, 114, .9, 55, 74), (4, 98, .7, 55, 74), (5, 57, .5, 50, 66), (5, 77, .7, 48, 72), (6, 120, .32, 45, 69), (7, 56, .9, 48, 74)):
    t = at(d, f); M(riser(dur, m0, m1), t - dur * .9, .5)
    if (d, f) not in ((1, 137), (6, 120)): [M(glock(m2f(FT + q), .5, R, .9), t + .06 + .05 * k, .40) for k, q in enumerate((24, 28, 31))]
for d, f, dur in ((1, 112, 1.0), (2, 0, 2.2), (2, 60, 1.8), (2, 120, 1.0), (3, 40, 1.8), (5, 0, 1.8), (6, 0, 2.2), (6, 58, 1.2)): M(pad([m2f(41), m2f(47), m2f(48)], dur, .5, R, .3, .4, 750), at(d, f), .62)
for k in range(6): M(timpani(m2f(41 - (k % 2)), .7, R, 1.0), at(6, 20 + 8 * k), .40 + .04 * k)
M(brass(m2f(29), 1.0, .95, R, 'tuba'), at(6, 120), .5); M(brass(m2f(41), .9, .9, R, 'tuba'), at(6, 120), .5)
[M(timpani(m2f(41), .6, R, 1.0), at(6, 120 + 6 * k), .6) for k in range(5)]
for (d, f), c in (((7, 56), (41, 48, 53, 57, 60)), ((7, 92), (46, 53, 58, 62, 65)), ((7, 124), (48, 55, 60, 64, 67))): M(pad([m2f(q) for q in c], 1.7, .9, R, .05, .5, 2400), at(d, f), .95); M(brass(m2f(c[0]), 1.3, .85, R, 'tuba'), at(d, f), .5); [M(glock(m2f(q + 24), .6, R, .9), at(d, f) + .09 * k, .35) for k, q in enumerate(c)]
for i, (d, f) in enumerate(((3, 80), (4, 148), (5, 114), (5, 150), (5, 184), (7, 36), (8, 138))):
    lo = (0, -5) if i % 2 else (7, 0)
    for k, q in enumerate(lo): t = at(d, f) + .16 * k; M(brass(m2f(FT - 12 + q), .13 + .12 * k, .6, R, 'tuba'), t, .55); M(pluck(m2f(FT + 12 + q), .6, R, .5, .5), t, .5)
for d, f0, f1 in ((2, 4, 58), (5, 2, 46), (5, 96, 118), (5, 160, 192)):
    for i in range(int((f1 - f0) / 6)): M(pluck(m2f(FT - 12 + (0, 7, 3, 7)[i % 4]), .5, R, .35, .4), at(d, f0) + i * .25, .32)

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
LA, LB, LM = [float(q) for q in os.environ.get('LOOPG', '0,13,16').split(',')]; t_ = np.arange(n_total) / SR; _e = np.clip((t_ - DUR + .62) / .2, 0, 1); SFX *= dbg(LA * np.clip((.45 - t_) / .2, 0, 1) + (LB - 4 * np.clip((t_ - DUR + .13) / .03, 0, 1)) * _e)[None, :]; MUS *= dbg(LM * _e)[None, :]      # full sound from the first sample, so the loop has no dip
qa, qb = at(6, 96), at(6, 111); hush = 1 - np.clip(np.minimum((t_ - qa) / .05, (qb - t_) / .02), 0, 1) * .97; SFX *= hush[None, :]; MUS *= hush[None, :]          # dead silence before the blow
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
