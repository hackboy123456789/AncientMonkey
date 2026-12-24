"""Goat Short: comic SFX on the acted frames + short stings + the voice -> audio/mix.wav (48 kHz stereo, -14 LUFS)."""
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

# 1 tail
for f, g in ((2, .9), (13, .8), (27, 1.0), (36, .8)): A(s_slurp(.32 if f != 27 else .5), 1, f, g)
for k in range(3): A(s_munch(), 1, 7 + 7 * k, .45)
A(s_tink(), 1, 6, .3); A(s_boing(300), 1, 30, .4); A(s_pop(), 1, 31, .5); A(s_twang(), 1, 40, .4)
A(s_whoosh(.8), 1, 50, .7); A(s_creak(.5), 1, 60, .35); A(s_scratch(), 1, 74, .5); A(t_rumble(1.0), 1, 80, .9); A(s_growl(1.1), 1, 95, .95); A(s_vineboom(1.4), 1, 96, .9); A(s_gulp(1.0), 1, 105, .6); A(s_bleat(.25, 560), 1, 108, .3)
# 2 bite
A(s_growl(1.1), 2, 4, .8); A(s_creak(.5), 2, 14, .4); A(s_chomp(2.2), 2, 32, 1.1); A(s_thud(2.2), 2, 32, .9); A(s_vineboom(1.2), 2, 33, .6)
A(s_creak(.45), 2, 44, .7); A(s_creak(.3), 2, 50, .6); A(s_snap(), 2, 55, 1.1); A(t_crunch(), 2, 55, 1.0); A(s_thud(1.4), 2, 56, .8); A(s_patter(), 2, 59, .5); A(s_munch(), 2, 66, .7); A(s_munch(), 2, 74, .6); A(s_thud(1.0), 2, 74, .5)
A(s_wind(1.4), 2, 78, .55); A(s_ding(2093), 2, 92, .7); A(s_tink(), 2, 94, .5); A(s_bleat(.22, 600), 2, 100, .3)
A(s_whoosh(.4), 2, 113, .5); A(s_pop(), 2, 117, .9); A(s_ding(880), 2, 117, .5)
for k in range(1, 5): A(s_tick(), 2, 117 + 24 * k * .5, .6)
for k in range(9): A(s_bark(82 + 14 * (k % 2)), 2, 143 + 2.75 * k, .75)
# 3 horns
A(s_munch(), 3, 3, .3); grow(3, 13, 22, 38, size=.65); A(s_ding(1568), 3, 15, .4); A(s_ding(2093), 3, 40, .45); A(s_pop(), 3, 45, 1.0); A(s_ding(2637), 3, 46, .5); A(s_boing(420), 3, 46, .35)
A(s_creak(.8), 3, 60, .55); A(s_creak(.6), 3, 76, .5); A(s_slide(1100, 260, .55), 3, 86, .6); A(s_thud(1.8), 3, 99, 1.1); A(s_dirtrain(.6), 3, 100, .6); A(s_twang(), 3, 100, 1.0); A(s_boing(150), 3, 101, .6); A(s_twang(), 3, 108, .4)
for k in range(6): A(s_squeak(900 + 180 * (k % 2)), 3, 113 + 4.2 * k, .25)
A(s_bleat(.35, 470), 3, 134, .35)
# 4 forklift
A(s_creak(.5), 4, 5, .45); grow(4, 17, 35, 46, size=.9); A(s_pop(), 4, 58, .9); A(s_vineboom(1.2), 4, 58, .6); A(s_creak(.6), 4, 62, .8); A(s_creak(.4), 4, 70, .7); A(s_thud(2.4), 4, 78, 1.2); A(s_vineboom(1.6), 4, 78, .7); A(s_whoosh(.5), 4, 78, .9)
for k, m in enumerate((63, 67, 60)): A(s_horn(m, .28), 4, 80 + 5 * k, .6, .4 * (k - 1))
A(s_slide(500, 1500, .45), 4, 79, .35); A(s_engine(1.4, 48, 62), 4, 96, .55)
for k in range(3): A(s_revbeep(), 4, 97 + 12 * k, .75)
# 5 mower
A(s_munch(), 5, 9, .4); A(s_munch(), 5, 12, .45); A(s_tink(), 5, 20, .5); A(s_gulp(.6), 5, 26, .5); A(s_squeak(700), 5, 31, .3)
A(s_creak(.3), 5, 46, .5)
for k in range(17): A(s_pop(), 5, 48 + 1.85 * k, .50 + .02 * k, .5 * (-1) ** k); A(s_tick(), 5, 48.6 + 1.85 * k, .4)
for f in (86.5, 93.5): A(s_snip(), 5, f, .95)
A(s_creak(.2), 5, 103, .5); A(s_slap(), 5, 108, 1.0); A(s_pop(), 5, 108, .8); A(s_boing(280), 5, 109, .5)
for f in (117, 123): A(s_snap(), 5, f, .8)
A(s_mower(.35, 60, 60), 5, 125, .5); A(s_mower(2.0, 85, 118), 5, 131, .85); A(s_boing(230), 5, 157, .4)
for k in range(5): A(t_rustle(.4), 5, 131 + 8 * k, .5)
# 6 frill
A(s_step(2.0), 6, 7, .7); A(s_step(2.2), 6, 21, .8); A(t_rumble(1.5), 6, 6, .8); A(s_growl(.9), 6, 26, .85); A(s_munch(), 6, 4, .35)
for k, f in enumerate((52, 60, 68)): A(s_slab(1 + .25 * k), 6, f, 1.0); A(s_boing(260 - 40 * k), 6, f + 1, .25)
A(s_slab(1.8), 6, 77, 1.1); A(s_ding(392), 6, 77, .8); A(s_bark(150), 6, 79, .8); A(s_whoosh(.3), 6, 80, .5)
for k in range(3): A(s_tink(), 6, 85 + 3 * k, .35)
A(s_radio(1.5), 6, 100, .6); 
for k in range(4): A(s_beep(), 6, 103 + 8 * k, .22)
A(s_squeak(600), 6, 140, .3); A(s_squeak(760), 6, 149, .3); A(t_insects(.8), 6, 139, .5); A(s_tick(), 6, 158, .8); A(s_growl(.7), 6, 159, .6); A(t_rumble(.9), 6, 154, .9)
# 7 crunch
A(t_rain(1.0), 7, 0, .01); A(t_rumble(1.5), 7, 0, .9); A(s_growl(1.2), 7, 8, .9); A(s_creak(.4), 7, 24, .4); A(s_celery(), 7, 38, 1.5); A(s_chomp(1.8), 7, 38, 1.1); A(s_snap(), 7, 39, 1.0); A(s_vineboom(1.6), 7, 39, .8); A(s_patter(), 7, 44, .6); A(s_bleat(.35, 640), 7, 56, .5)
for k in range(5): A(s_squeak(1500 + 200 * (k % 2)), 7, 63 + 4.6 * k, .28)
A(s_tick(), 7, 78, .5); A(s_shutter(), 7, 87, 1.0); [A(s_scrub(), 7, f, .5) for f in (88, 93, 103, 107, 119, 124, 129, 134)]; A(s_dirtrain(.6), 7, 96, .9); A(s_pop(), 7, 97, .7); A(s_dirtrain(.7), 7, 111, 1.0); A(s_thud(1.6), 7, 111, .8); A(s_pop(), 7, 112, .9); A(s_tink(), 7, 114, .3); A(s_whoosh(.4), 7, 132, .4); A(s_ding(1318), 7, 146, .6); A(s_pop(), 7, 146, .7)
A(t_thunder(1.5, 1.0), 7, 163, .55)
for k, f in enumerate((174, 186, 198, 210)): A(s_thud(1.7 + .2 * k), 7, f, 1.1); A(t_rumble(.5), 7, f, .6); A(s_dirtrain(.35), 7, f + 1, .4); A(s_tink(), 7, f + 2, .35)
A(s_tink(), 7, 212, .5); A(s_gulp(1.2), 7, 216, .7); A(t_thunder(1.2, 1.0), 7, 196, .4); A(t_hit(1.8), 7, 231, 1.1); A(t_thunder(2.0, 1.0), 7, 231, .7); A(s_thud(2.4), 7, 231, 1.0); A(s_whoosh(.6), 7, 238, .5); A(t_thunder(1.0, 1.0), 7, 250, .35)
# 8 oven, meh, rock
A(s_ding(2093), 8, 0, 1.0); A(s_ding(2093), 8, 4, .9); A(s_tick(), 8, 10, .5); A(s_tick(), 8, 15, .5); A(s_scratch(), 8, 21, .5); A(s_bark(170), 8, 23, .7); A(s_skid(.4), 8, 29, .4)
for k in range(9): A(s_step(1.6), 8, 32 + 2.1 * k, .85 - .06 * k)
A(s_whoosh(.6), 8, 33, .6); A(s_whoosh(1.5), 8, 57, .8); A(s_wind(1.8), 8, 55, .9); A(t_rustle(1.2), 8, 62, .7); A(s_creak(.8), 8, 68, .4)
A(s_bleat(.30, 610), 8, 105, .9); A(s_squeak(1500), 8, 117, .25); A(t_chirp(), 8, 119, .35)
A(s_slide(2200, 420, 2.3), 8, 129, .55); A(t_rumble(2.3), 8, 128, 1.0); A(s_growl(1.2), 8, 152, .4); A(s_whoosh(.9), 8, 160, .7); A(s_slurp(.35), 8, 184, .6); A(s_gulp(1.0), 8, 191, .15); A(s_creak(.25), 8, 194, .2); A(s_whoosh(.4), 8, 198, .8); A(s_slurp(.25), 8, 202, .8)
# camera cuts
for d, f in ((1, 46), (2, 39), (2, 78), (3, 53), (3, 111), (4, 32), (5, 43), (5, 130), (6, 40), (6, 99), (7, 61), (7, 224), (8, 30), (8, 51), (8, 127), (8, 183)): A(s_whoosh(.22, d % 2 == 0), d, f - 3, .32)
# scene changes: the sound of the thing that hides the cut
def rustle(d, f, g=.55): A(s_whoosh(.45), d, f - 7, .5); A(s_patter(), d, f - 5, g); A(s_dirtrain(.35), d, f - 3, g * .5)
A(s_whoosh(.5), 1, 112, .7); A(s_thud(2.2), 1, 119, 1.2); rustle(2, 178, 1.0); A(s_whoosh(.5), 2, 174, .7)
A(s_brake(.5), 3, 138, .45); A(s_engine(1.1, 60, 120), 3, 128, .8); A(s_horn(65, .12), 3, 127, .3); A(s_horn(65, .2), 4, 2, .4); rustle(4, 122, .6)
A(s_step(2.0), 5, 168, .7); A(s_whoosh(.6), 5, 169, .8); A(s_tink(), 5, 173, .4); A(s_whoosh(.5), 6, 166, .9); A(s_whoosh(.5, False), 7, 1, .7); rustle(7, 268, 1.1); A(s_whoosh(.5), 7, 263, .8)
for d, f in ((3, 45), (4, 84), (5, 72), (6, 61), (7, 231), (7, 247)): A(s_pop(), d, f, .8)
T0 = at(2, 117)                                                                                           # the clock ticks all the way, louder for the last seven seconds
for k in range(1, 41): put(SFX, s_tick(), T0 + k, .16 if k < 33 else .30 + .09 * (k - 33), .3)
S0 = tn(n_total); air = lp(R.standard_normal((2, n_total)), 700, 1) * (.8 + .2 * np.sin(TAU * .11 * S0)); SFX += air / np.sqrt((air ** 2).mean()) * dbg(-47)
put(SFX, t_insects(DUR), 0, .07)

# ================================================================ MUSIC: stings only (climb into every change, da-dum after jokes, scary swell on the river)
FT = 53
for d, f, dur, m0, m1 in ((3, 13, .4, 55, 70), (3, 38, .6, 60, 82), (4, 58, .8, 48, 67), (5, 108, .45, 58, 80), (6, 68, .8, 52, 74), (7, 231, .9, 45, 69)):
    t = at(d, f); M(riser(dur, m0, m1), t - dur * .9, .55)
    if d < 7:
        for k, q in enumerate((24, 28, 31)): M(glock(m2f(FT + q), .5, R, .9), t + .06 + .05 * k, .40)
M(brass(m2f(29), 1.4, .95, R, 'tuba'), at(7, 231), .9); M(brass(m2f(36), 1.4, .85, R, 'tuba'), at(7, 231), .7); M(brass(m2f(48), 1.2, .8, R, 'horn') if False else brass(m2f(41), 1.2, .8, R, 'tuba'), at(7, 231), .6); M(pad([m2f(41), m2f(48), m2f(53), m2f(56)], 1.9, .7, R, .08, .8, 1100), at(7, 230), .9)      # he is a Triceratops: big low chord
M(pad([m2f(38), m2f(39), m2f(45)], 1.5, .6, R, 1.1, .2, 800), at(8, 54), .9); M(riser(1.5, 38, 62), at(8, 56), .55)                                                         # drum up the bleat ... and nothing
for d, f, dur in ((1, 80, 1.5), (2, 1, 1.3), (6, 4, 1.5), (6, 141, 1.4), (7, 2, 1.4), (7, 164, 2.4)): M(pad([m2f(41), m2f(47), m2f(48)], dur, .5, R, .35, .4, 750), at(d, f), .65)
for k in range(4): M(timpani(m2f(41 - (k % 2)), .8, R, 1.0), at(7, (174, 186, 198, 210)[k]), .6)
M(pad([m2f(q) for q in (53, 57, 60, 64)], 2.6, .5, R, .3, .8, 1600), at(7, 88), .55)
for k, q in enumerate((29, 33, 36, 31)): M(glock(m2f(FT + q), .4, R, 1.2), at(7, 92) + .3 * k, .3)
M(pad([m2f(q) for q in (41, 44, 48, 51)], 2.4, .7, R, 1.0, .3, 1000), at(8, 128), .9); M(riser(2.0, 40, 68), at(8, 136), .6)
for i, (d, f) in enumerate(((2, 101), (3, 122), (4, 109), (5, 150), (6, 124), (7, 80), (8, 113))):
    lo = (0, -5) if i % 2 else (7, 0)
    for k, q in enumerate(lo): t = at(d, f) + .16 * k; M(brass(m2f(FT - 12 + q), .13 + .12 * k, .6, R, 'tuba'), t, .55); M(pluck(m2f(FT + 12 + q), .6, R, .5, .5), t, .5)
for k, q in enumerate((24, 28, 31, 36)): M(glock(m2f(FT + q), .5, R, 1.0), at(1, 30) + .06 * k, .4)
for i in range(16):                                                                                        # sneaky plucks while the promise is made
    M(pluck(m2f(FT - 12 + (0, 7, 3, 7)[i % 4]), .5, R, .35, .4), at(2, 84) + i * .25, .30)

# ================================================================ MIX
voice, vsr = read_wav(os.path.join(ROOT, 'voice', 'voice.wav'))
voice = voice[0]
if vsr != SR:
    voice = signal.resample_poly(voice, SR, vsr)
Vx = np.zeros(n_total)
Vx[:len(voice)] = voice[:n_total]
Vx = hp(Vx, 70)
Vx = peq(Vx, 3000, 2.0, 1.0)
def word_gain(a, b, db):                                                                                # lift or fade one spoken word
    q = np.clip(np.minimum((np.arange(n_total) / SR - a) / .015, (b - np.arange(n_total) / SR) / .03), 0, 1); return dbg(db * q)
Vx = Vx * word_gain(24.08, 24.20, 4.5) * word_gain(40.64, 41.12, -45)                                   # clear 'But', short tail on 'Crunch'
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
qa, qb = at(8, 93), at(8, 104.6); hush = 1 - np.clip(np.minimum((t_ - qa) / .06, (qb - t_) / .02), 0, 1) * .95; SFX *= hush[None, :]; MUS *= hush[None, :]          # dead silence before the meh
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
