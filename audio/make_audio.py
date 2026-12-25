"""Turtle Short: comic SFX on the acted frames + short stings + the voice -> audio/mix.wav (48 kHz stereo, -14 LUFS)."""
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

# 1 cave: steps, yawn, pillow, drop, one huge breath
A(s_breath(1.6, 300), 1, 0, .8); A(s_patter(), 1, 1, .45); A(s_tink(), 1, 3, .5); A(s_wind(1.6), 1, 0, .5)
for k in range(8): A(s_step(.7), 1, 3 + 6.2 * k, .5, .3 * (-1) ** k)
A(s_yawn(.85), 1, 24, .75); A(s_whoosh(.3), 1, 50, .5); A(s_poof(), 1, 60, 1.0); A(s_thud(.7), 1, 60, .6); A(s_squeak(900), 1, 68, .3); A(s_snore(.5), 1, 76, .5)
A(s_fallwhistle(.28), 1, 88, .5); A(s_splat(), 1, 95, .9); A(s_pop(), 1, 95, .7); A(s_scratch(), 1, 108, .5); A(s_breath(1.2, 240), 1, 109, 1.2); A(t_rumble(1.0), 1, 110, 1.0); A(s_vineboom(1.5), 1, 113, .9); A(s_gulp(1.0), 1, 125, .6)
# 2 three tries
A(s_growl(.5), 2, 2, .6); A(s_chomp(2.2), 2, 13, 1.1); A(s_clunk(), 2, 14, 1.0); A(s_pop(), 2, 16, 1.0); A(s_fallwhistle(.5), 2, 17, .6); A(s_thud(1.4), 2, 29, 1.0); A(s_whirr(.9, 300), 2, 30, .55)
A(s_whirr(.7, 200), 2, 37, .6); A(s_whoosh(.25), 2, 50, .5); A(s_thud(1.0), 2, 55, .9); A(s_clunk(), 2, 61, .45); A(s_clunk(), 2, 66, .45)
A(s_zap(.3), 2, 72, .55); A(s_xray(1.05), 2, 74, .40); A(s_ding(988), 2, 77, .4); A(s_vineboom(.9), 2, 85, .6); A(s_squeak(1200), 2, 87, .3)
A(s_pop(), 2, 102, .9); A(s_pop(), 2, 112, .9); A(s_squeak(700), 2, 118, .35); A(s_creak(.3), 2, 122, .6); A(s_pop(), 2, 125, .9); A(s_boing(260), 2, 126, .5)
for k in range(4): A(s_squeak(900 + 150 * (k % 2)), 2, 129 + 4 * k, .25)
A(s_ding(2637), 2, 156, .45); A(s_whoosh(.35), 2, 164, .5); A(s_snap(), 2, 172, 1.2); A(s_thud(2.0), 2, 172, 1.0); A(s_patter(), 2, 174, .4); A(s_tink(), 2, 201, .4); A(s_boing(480), 2, 207, .3)
# 3 plates and eyelids
for k in range(4): A(s_creak(.25), 3, 1 + 7.5 * k, .35, .4 * (-1) ** k)
A(s_growl(.6), 3, 8, .4); A(s_breath(.35, 900), 3, 14, .4)
for k, f in enumerate((41, 46, 51, 56, 61)): A(s_pop(), 3, f, .75 + .06 * k); A(s_clunk(), 3, f + .6, .55); A(s_ding(m2f(76 + 2 * k)), 3, f, .25)
A(s_garage(.24), 3, 70, .75); A(s_clunk(), 3, 76, .95); A(s_garage(.24, 80), 3, 80, .75); A(s_clunk(), 3, 86, .95)
A(s_garage(.3, 78), 3, 95, .5); A(s_flutter(.75, 210), 3, 101, .40, -.4); A(s_garage(.2, 85), 3, 114, .6); A(s_clunk(), 3, 119, 1.0); A(s_bonk(1100), 3, 120, .7); A(s_slide(1300, 500, .5), 3, 124, .35)
# 4 the growth
for k in range(3): A(s_munch(), 4, 12 + 8 * k, .55)
A(s_squeak(500), 4, 22, .25); A(s_gulp(.8), 4, 29, .4)
for k, f in enumerate((41, 49, 58, 67, 76)): z = .8 + .4 * k; A(s_creak(.2), 4, f - 5, .4); A(s_pop(), 4, f, 1.0); A(s_boing(330 - 45 * k), 4, f + 1, .4); A(s_thud(z), 4, f, .6 + .1 * k)
A(s_thud(2.6), 4, 76, 1.1); A(t_rumble(.6), 4, 76, .8); A(s_dirtrain(.6), 4, 77, .5); A(s_vineboom(1.3), 4, 77, .7)
A(s_fallwhistle(.35), 4, 84, .6); A(s_clunk(), 4, 92, 1.1); A(s_thud(1.8), 4, 92, 1.0); [A(s_tick(), 4, 95 + 1.5 * k, .35) for k in range(8)]; A(s_creak(.3), 4, 102, .5); A(s_ding(1760), 4, 109, .5); A(s_breath(.6, 1500), 4, 106, .3)
for k in range(5): A(s_step(2.0 + .1 * k), 4, 122 + 4 * k, .4 + .13 * k)
A(s_thud(2.0), 4, 143, 1.2); A(s_boing(150), 4, 143, .8); A(s_whoosh(.5), 4, 144, .9); A(s_ow(560), 4, 146, .5)
# 5 the belly
A(s_dirtrain(.4), 5, 8, .5); A(s_pop(), 5, 16, .9); A(s_patter(), 5, 17, .4); A(s_growl(.5), 5, 24, .5); A(s_creak(.4), 5, 38, .5); A(s_whoosh(.35), 5, 43, .7); A(s_boing(210), 5, 48, .5); [A(s_squeak(600 + 90 * (k % 2)), 5, 51 + 4.5 * k, .28) for k in range(4)]
for f, z, h in ((75, .9, .5), (81, 1.8, .9), (101, 2.6, 1.2)): A(s_inflate(.26, 110), 5, f - 5, .75); A(s_thud(z), 5, f, h); A(s_dirtrain(.35), 5, f + 1, .4)
A(s_squeak(380), 5, 82, .8); A(s_splat(), 5, 81, .7); A(s_vineboom(1.4), 5, 101, .8); A(s_ow(820), 5, 103, .6); [A(s_slap(), 5, 87 + 4 * k, .18) for k in range(3)]
A(s_zip(.35), 5, 115, .8); A(s_ding(1175), 5, 125, .4); A(s_zip(.18), 5, 138, .7); A(s_whoosh(.25), 5, 143, .6); A(s_slap(), 5, 149, 1.1); A(s_thud(.8), 5, 149, .6); A(s_breath(.4, 1000), 5, 155, .6)
A(s_creak(.8), 5, 176, .6); A(s_creak(.6), 5, 192, .8); A(s_snore(.55), 5, 171, .35); A(s_snore(.55), 5, 193, .35); A(s_snap(), 5, 208, 1.3); A(t_crunch(), 5, 208, .9); A(s_whoosh(.4), 5, 209, .7); A(s_thud(2.0), 5, 217, .8)
# 6 the hammer
for f in (4, 9, 14): A(s_bonk(760), 6, f, .55); A(s_clunk(), 6, f, .3)
A(s_whoosh(.3), 6, 25, .6); A(s_squeak(1700), 6, 33, .9); A(s_boing(620), 6, 34, .25)
[A(s_bark(150 + 20 * (k % 2)), 6, 38 + 3 * k, .45) for k in range(3)]
for k in range(7): A(s_clunk(), 6, 64 + 3 * k, .85); A(s_snap(), 6, 64 + 3 * k, .4); A(s_ding(m2f(72 + 2 * k)), 6, 64 + 3 * k, .25)
A(s_ding(1318), 6, 84, .6)
for k, f in enumerate((102, 110, 117)): A(s_inflate(.2, 90 - 8 * k), 6, f - 5, .6); A(s_pop(), 6, f, .9); A(s_boing(260 - 60 * k), 6, f, .4)
A(s_thud(2.6), 6, 121, 1.2); A(s_gong(130, 1.2), 6, 121, .6); A(s_vineboom(1.4), 6, 121, .7); A(s_dirtrain(.5), 6, 122, .5)
A(s_yawn(.85, 260), 6, 139, .8); A(s_poof(), 6, 163, 1.0); A(s_thud(1.2), 6, 163, .5); A(s_snore(.5), 6, 168, .4)
# 7 the shins: charge, dead silence, gong
A(t_thunder(1.2, 1.0), 7, 2, .7); A(t_roar(.9), 7, 4, .7)
for k in range(5): A(s_step(2.4), 7, 1 + 5 * k, .7 + .12 * k)
A(s_creak(.25), 7, 12, .4)
A(s_whoosh(.16), 7, 42.5, .9); A(s_gong(165, 1.8), 7, 45.6, 1.4); A(s_thud(2.4), 7, 45.6, 1.3); A(s_clunk(), 7, 45.6, 1.0); A(s_vineboom(1.8), 7, 46, .7)
A(s_ow(1050), 7, 57, .55); A(t_roar(.8, 190), 7, 62, .75); [A(s_step(1.7), 7, 66 + 7.5 * k, .6) for k in range(4)]; [A(s_squeak(1500 - 80 * k), 7, 64 + 5 * k, .25) for k in range(6)]; A(s_pop(), 7, 83, .7); A(s_boing(350), 7, 83, .3)
A(s_xray(1.4), 7, 95, .30); A(s_slide(180, 60, .9), 7, 95, .5); A(s_whoosh(.5), 7, 106, .8); A(s_thud(2.4), 7, 117, 1.2); A(s_snap(), 7, 117.5, 1.2); A(t_crunch(), 7, 118, .9); A(s_gong(110, 1.0), 7, 117, .5)
A(t_thunder(2.0, 1.0), 7, 160, .6); A(s_thud(2.4), 7, 143, .9); A(t_hit(1.8), 7, 142, .45); A(s_breath(.6, 700), 7, 149, .5); [A(s_squeak(1100), 7, 152 + 7 * k, .18, .6) for k in range(3)]; [A(s_step(1.2), 7, 153 + 7 * k, .25, .6) for k in range(3)]
# 8 the neighbor
A(s_poof(), 8, 12, 1.0); A(s_thud(1.4), 8, 12, .6); A(t_chirp(), 8, 8, .35); A(t_chirp(), 8, 22, .35); A(s_flutter(.7, 90), 8, 16, .15); A(s_snore(.65), 8, 25, .6); A(s_whistle(.4), 8, 41, .25); A(s_whoosh(.25), 8, 52, .6)
A(s_gong(233, 1.0), 8, 57, 1.2); A(s_bonk(), 8, 57, 1.2); A(s_thud(1.6), 8, 57, .9); A(s_poof(), 8, 58, .7); A(s_boing(240), 8, 58, .5); A(s_scratch(), 8, 57, .5); A(s_squeak(1000), 8, 70, .4); A(s_squeak(1300), 8, 72, .35)
for k, f in enumerate((90, 97, 104)): A(s_whoosh(.2), 8, f - 5, .5); A(s_gong((233, 196, 261)[k], .7), 8, f, .9); A(s_bonk((520, 440, 590)[k]), 8, f, 1.0)
A(t_insects(1.6), 8, 113, .6); [A(s_step(1.2), 8, 114 + 7.5 * k, .4) for k in range(5)]; A(s_wind(1.4), 8, 114, .5); A(s_breath(1.5, 260), 8, 121, .8); A(s_creak(.4), 8, 137, .25)
A(s_yawn(.55), 8, 159, .6); [A(s_step(.8), 8, 151 + 6 * k, .45) for k in range(4)]; A(s_breath(.9, 280), 8, 162, .8); A(s_tink(), 8, 169, .4)
for d, f in ((3, 18), (5, 20)): A(s_snap(), d, f, .6); A(s_thud(.6), d, f, .5)                                # the red cross on the score card
# camera cuts
for d, f in ((1, 50), (1, 88), (2, 36), (2, 100), (2, 146), (2, 187), (3, 32), (3, 66), (4, 33), (4, 121), (5, 34), (5, 169), (6, 47), (6, 93), (6, 131), (7, 134), (8, 74), (8, 113)): A(s_whoosh(.22, d % 2 == 0), d, f - 3, .30)
# scene changes: the sound of the thing that hides the cut
A(s_whoosh(.4), 1, 126, .8); A(s_chomp(2.6), 1, 132, 1.2); A(s_thud(2.4), 1, 133, .9)
A(s_whirr(.6, 160), 2, 213, .8); A(s_clunk(), 2, 219, .9); A(s_garage(.42, 58), 3, 131, 1.0); A(s_thud(1.8), 3, 138, 1.0); A(s_clunk(), 3, 138, .9); A(s_garage(.3, 74), 4, 1, .7)
A(s_whoosh(.5), 4, 150, 1.0); A(t_roar(.5, 170), 4, 149, .5); A(s_thud(2.4), 4, 156, 1.1)
A(s_whoosh(.5), 5, 217, .8); A(t_rustle(.6), 5, 217, .9); A(s_whoosh(.45), 6, 172, 1.0); A(s_thud(2.0), 6, 178, .9); A(s_creak(.5), 7, 168, .8); A(s_whoosh(.5), 7, 173, .9); A(s_thud(2.6), 7, 179, 1.2); A(s_dirtrain(.5), 7, 180, .7)
S0 = tn(n_total); air = lp(R.standard_normal((2, n_total)), 700, 1) * (.8 + .2 * np.sin(TAU * .11 * S0)); SFX += air / np.sqrt((air ** 2).mean()) * dbg(-47)
put(SFX, t_insects(DUR), 0, .07)

# ================================================================ MUSIC: a lazy lullaby that every blow interrupts, stings on the changes
FT = 53
def lull(t0, t1, g=.4, step=.36, oct_=24):
    for i, t in enumerate(np.arange(t0, t1, step)): q = (0, 7, 4, 7, 2, 7, 5, 4)[i % 8]; M(glock(m2f(FT + oct_ + q), .6, R, .8), t, g); (i % 4 == 0) and M(pluck(m2f(FT - 12 + (0, 5)[(i // 4) % 2]), .9, R, .3, .4), t, g)
lull(0, at(1, 92), .42); lull(at(6, 134), at(6, 176), .32); lull(at(8, 6), at(8, 55), .42); lull(at(8, 116), DUR, .34)
for d, f, dur, m0, m1 in ((3, 41, .4, 55, 70), (4, 41, .4, 52, 68), (4, 76, .8, 48, 70), (5, 101, .5, 55, 74), (6, 64, .5, 58, 76), (6, 117, .8, 48, 72), (7, 144, .8, 45, 69)):
    t = at(d, f); M(riser(dur, m0, m1), t - dur * .9, .55)
    if d < 7:
        for k, q in enumerate((24, 28, 31)): M(glock(m2f(FT + q), .5, R, .9), t + .06 + .05 * k, .40)
M(brass(m2f(29), 1.4, .95, R, 'tuba'), at(7, 144), .45); M(brass(m2f(36), 1.4, .85, R, 'tuba'), at(7, 144), .35); M(brass(m2f(41), 1.2, .8, R, 'tuba'), at(7, 160), .6); M(pad([m2f(41), m2f(48), m2f(53), m2f(56)], 1.6, .7, R, .08, .6, 1100), at(7, 143), .9)
for d, f, dur in ((1, 109, 1.0), (2, 0, .6), (2, 150, 1.0), (4, 122, .9), (5, 34, 1.4), (6, 2, 1.0), (7, 1, 1.0), (7, 95, 1.0)): M(pad([m2f(41), m2f(47), m2f(48)], dur, .5, R, .3, .4, 750), at(d, f), .65)
for k in range(5): M(timpani(m2f(41 - (k % 2)), .7, R, 1.0), at(7, 1 + 5 * k), .55)
for i, (d, f) in enumerate(((2, 60), (2, 136), (3, 126), (4, 112), (5, 156), (6, 37), (7, 86), (8, 70), (8, 109))):
    lo = (0, -5) if i % 2 else (7, 0)
    for k, q in enumerate(lo): t = at(d, f) + .16 * k; M(brass(m2f(FT - 12 + q), .13 + .12 * k, .6, R, 'tuba'), t, .55); M(pluck(m2f(FT + 12 + q), .6, R, .5, .5), t, .5)
for d, f0, f1 in ((2, 187, 216), (3, 2, 30), (4, 2, 30), (5, 115, 145), (5, 176, 206)):
    for i in range(int((f1 - f0) / 6)): M(pluck(m2f(FT - 12 + (0, 7, 3, 7)[i % 4]), .5, R, .35, .4), at(d, f0) + i * .25, .30)

# ================================================================ MIX
voice, vsr = read_wav(os.path.join(ROOT, 'voice', 'voice.wav'))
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
t_ = np.arange(n_total) / SR; _e = np.clip((t_ - DUR + .62) / .2, 0, 1); SFX *= dbg(9 * np.clip((.45 - t_) / .2, 0, 1) + 7 * _e)[None, :]; MUS *= dbg(8 * _e)[None, :]      # full sound from the first sample, so the loop has no dip
qa, qb = at(7, 27), at(7, 42); hush = 1 - np.clip(np.minimum((t_ - qa) / .05, (qb - t_) / .02), 0, 1) * .97; SFX *= hush[None, :]; MUS *= hush[None, :]          # dead silence before the blow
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
