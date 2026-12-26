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
def grow(*fs, size=1.0):
    """a body part jumps bigger: creak - pop - bounce, each one lower and heavier"""
    for k, f in enumerate(fs): s = size * (1 + .45 * k); A(s_creak(.25), f - 6, .45); A(s_pop(), f, 1.0); A(s_thud(s), f + 1, .65); A(s_boing(330 - 55 * k), f + 1, .38)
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
# ---- key frames: the same words as in film.py / film2.py
way, back, hun, candy, still, wrap = F('h1_ball', 'way'), F('h1_ball', 'back'), F('h1_ball', 'hungry'), F('h1_ball', 'candy'), F('h1_ball', 'still'), F('h1_ball', 'wrapper', 0, True); st0 = back + 8; kick = wrap + 3; land = kick + 22
step, big, dog, cow, bye = [F('h2_grow', w) for w in ('step', 'big', 'dog', 'cow', 'bye')]; pop = big + 9; but, good, lv = S_['h3_legs'], F('h3_legs', 'good'), F('h3_legs', 'leaves')
so, legs, get, lon, sl = [F('h3_legs', w) for w in ('so', 'legs', 'get', 'long', 'slide')]; s1 = sl + 22; sti, sh, neck, L2, tl, eats, whole, tree = [F('h4_neck', w) for w in ('still', 'short', 'neck', 'longer')] + [F('h4_neck', 'long', 1)] + [F('h4_neck', w) for w in ('eats', 'whole', 'tree')]; tre = F('h4_neck', 'tree', 0, True); lnd = max(s1 + 20, sh - 2); chew, cheeks, fo, foe = F('h4_neck', 'chew'), F('h4_neck', 'cheeks'), F('h4_neck', 'forest'), F('h4_neck', 'forest', 0, True); bites = [eats, eats + 7, whole - 1, whole + 6, tree - 2, tree + 4]
hde, sth, he, bi, ou, tth, its, hou = F('h5_bite', 'dinosaur', 0, True), F('h5_bite', 'still'), F('h5_bite', 'he'), F('h5_bite', 'bites'), F('h5_bite', 'ouch'), F('h5_bite', 'tooth'), F('h5_bite', "it's"), F('h5_bite', 'house', 0, True); f1l = max(hde - 2, foe + 34)
hel0, bra, two_, hes, hvy, six, ele, nob, can, nowe = [F('h6_hello', w) for w in ('hello', 'brachiosaurus', 'two', 'houses', 'heavy', 'six', 'elephants', 'nobody', 'candy')] + [F('h6_hello', 'now', 0, True)]; drop = [int(round(six - 2 + i * (ele + 8 - six) / 5)) for i in range(6)]; bang = [two_ - 3, two_ + 5]
h7, mis, so7, gets, bigger, needs, lit, push, pue = [S_['h7_push']] + [F('h7_push', w) for w in ('misses', 'so', 'gets', 'bigger', 'needs', 'little', 'push')] + [F('h7_push', 'push', 0, True)]; gpop = bigger + 2; go = lit - 2; gone = push + 5
# 1 the ball and the hunter
A(s_roll((st0 + 6) / 24, 8, 2), 0, .9); [A(s_patter(), 2 + 13 * k, .32) for k in range(max(1, (st0 - 6) // 13))]; A(s_squeak(1500), 1, .35); [A(s_step(1.6 + .25 * i), 12 + i * 12, .5 + .16 * i) for i in range(5)]; [A(s_thud(1.2 + .2 * i), 12 + i * 12, .35 + .14 * i) for i in range(5)]
A(s_skid(.35), st0 - 4, .5); A(s_poof(), st0 - 3, .4); A(s_squeak(1900), st0 + 3, .45); A(s_vineboom(1.0), st0 + 4, .5); A(s_breath(.5, 500), st0 + 12, .5); A(s_growl(.8), hun - 5, .75); [A(s_sniff(), hun + 10 + 7 * k, .7) for k in range(2)]; [A(s_squeak(1300 + 90 * (k % 2)), hun + 12 + 5 * k, .16) for k in range(4)]
A(s_slurp(.45), candy, 1.0); A(s_squeak(700), candy + 8, .4); A(s_creak(.3), still - 3, .5); A(s_clunk(), still, .8); A(s_bonk(900), still + 1, .5); A(s_squeak(420), still + 6, .5); A(s_creak(.35), still + 9, .5); A(s_tink(), wrap - 3, .5)
A(s_whoosh(.35), kick - 3, .9); A(s_pop(), kick, 1.0); A(s_boing(420), kick, .5); A(s_wee(.55, 900), kick + 2, .30); A(s_roll(.8, 12, 5), kick + 2, .5); A(s_clunk(), land, .9); A(s_thud(.7), land, .7)
# 2 bigger and bigger
[A(s_tink(), land + 6 + 6 * k, .22) for k in range(3)]; A(s_boing(700), step, .35); A(s_inflate(.36, 130), big - 1, .8); A(s_creak(.3), big + 2, .6); A(s_pop(), pop, 1.2); A(s_glass() if 's_glass' in globals() else s_snap(), pop, .55); A(s_vineboom(.8), pop, .5); [A(s_tink(), pop + 6 + 4 * k, .35) for k in range(4)]
grow(dog, size=1.0); A(s_poof(), dog, .6); A(s_inflate(.25, 90), cow - 6, .5); grow(cow, size=2.0); A(s_poof(), cow, .8); A(s_vineboom(1.4), cow, .8); A(s_squeak(260), cow + 3, .6); A(s_boing(260), cow + 6, .5); A(s_step(2.0), cow + 9, .6)
A(s_tink(), bye - 2, .9); A(s_boing(900), bye - 1, .4); A(s_gurgle() if 's_gurgle' in globals() else s_growl(.9), but + 1, .8); A(s_bub(.6, 140), but + 2, .7); A(s_whoosh(.6), good, .5); A(s_leaves(.9), lv - 4, .5)
# 3 legs and slide
A(s_leaves(.6), so - 4, .5); grow(legs, get, lon, size=1.3); [A(s_step(1.6 + .3 * k), f + 3, .6) for k, f in enumerate((legs, get, lon))]; A(s_slide(260, 900, .35), lon - 2, .5); A(s_squeak(820), sl - 14, .35); A(s_squeak(980), sl - 8, .35)
A(s_wee(.95, 560), sl, .75); A(s_slide(1500, 380, .9), sl, .6); A(s_boing(520), s1, .8); A(s_wee(.7, 760), sl + 17, .5, .4); A(s_slide(1400, 420, .9), sl + 17, .4, .4); A(s_whoosh(.4), s1 + 2, .6); A(s_plop() if 's_plop' in globals() else s_pop(), lnd, .9); A(s_squeak(900), lnd + 2, .5); A(s_poof(), sl + 44, .35, .5)
# 4 neck, lunch, cheeks
A(s_creak(.4), sti + 2, .5); A(s_sniff(), sh, .35); grow(neck, L2, size=1.2); A(s_slide(240, 700, .3), neck - 1, .5); A(s_slide(320, 1000, .3), L2 - 1, .5); grow(tl - 6, size=1.5); A(s_slide(400, 1900, .45), tl - 7, .7); A(s_leaves(.5), L2 + 2, .6); A(s_leaves(.4), tl - 2, .7); A(s_boing(210), tl + 2, .7); A(s_wind(1.4), tl + 2, .45); A(s_wee(.5, 700), tl + 3, .4)
for t in bites: A(s_leaves(.25), t, .6); A(s_chomp(1.3), t + 4, .75)
A(s_snap(), tree + 5, .7); A(s_slurp(.5), tree + 5, .8); A(s_pop(), tre + 4, .9); A(s_gulp(1.4), chew, .6); A(s_inflate(.3, 100), cheeks - 2, .6); A(s_pop(), cheeks + 3, .8); A(s_inflate(.35, 80), fo - 3, .7); A(s_boing(260), fo + 3, .6); A(s_leaves(.4), fo + 1, .8); A(s_tink(), foe + 2, .5); A(s_slide(1300, 500, 1.0), foe + 4, .30); A(s_leaves(.8), foe + 6, .3)
# 5 leaf on the nose, lunge, BITE
A(s_tink(), f1l, .7); A(s_growl(.8), hde, .5); A(s_breath(.25, 900), sth - 8, .7); A(s_slurp(.5), sth, .9); A(s_growl(1.0), he - 5, .8); A(s_step(2.0), he + 2, .7); A(s_step(2.2), he + 7, .8); A(s_whoosh(.4), bi - 3, 1.0); A(t_roar(.5, 150), he + 2, .6)
A(s_chomp(2.6), bi + 2, 1.3); A(s_gong(170, 1.0), bi + 3, .8); A(s_bonk(330), bi + 3, 1.2); A(s_thud(2.4), bi + 3, 1.0); A(s_spring(.8, 170), bi + 5, .6); [A(s_tink(), bi + 6 + 3 * k, .35) for k in range(4)]; A(s_ow(560), ou, .5); A(s_pop(), ou + 3, .9); A(s_fallwhistle(.45), ou + 5, .5); A(s_tink(), tth + 2, 1.1); A(s_ding(2093), tth + 2, .5); A(s_tink(), tth + 9, .6); A(s_tink(), tth + 14, .4); A(s_squeak(420), its, .4)
# 6 hello
A(s_whoosh(.5), hel0 - 6, .6); A(t_hit(2.0), bra, .7); A(s_wee(.5, 640), bra + 2, .35); [A(s_fallwhistle(.25), t - 6, .35) for t in bang]; [A(s_clunk(), t, 1.0) for t in bang]; [A(s_thud(1.8 + .5 * k), t, 1.0) for k, t in enumerate(bang)]; A(s_poof(), bang[0], .5); A(s_ding(1568), bang[1] + 3, .5); A(s_slide(400, 1500, .3), hvy - 6, .5)
for k, t in enumerate(drop): A(s_thud(1.5 + .2 * k), t, .8); A(s_boing(420 - 35 * k), t, .35); A(s_step(1.8), t, .6)
A(s_trump(.6), drop[-1] + 3, .8); A(s_trump(.4, 330), drop[2] + 1, .4); A(s_slide(500, 1700, .3), nob - 2, .5); A(s_gulp(1.3), can + 2, .8); A(s_growl(.5), nob + 4, .25)
# 7 the ball, the bigger ball, the push
A(s_plop() if 's_plop' in globals() else s_tink(), h7 + 3, .5); A(s_yawn(.8, 300), mis + 2, .4); A(s_heart(), mis + 12, .6); A(s_riser2() if 's_riser2' in globals() else s_inflate(.45, 90), gets - 2, .7); A(s_pop(), gpop, 1.3); A(t_hit(2.0), gpop, .7); A(s_vineboom(1.3), gpop, .7); A(s_poof(), gpop, .8); A(s_boing(180), gpop + 2, .8); A(s_wee(.6, 480), gpop + 4, .4); A(s_squeak(520), needs, .5); A(s_boing(240), needs + 2, .5)
A(s_creak(.4), go - 6, .5); A(s_growl(.6), go - 4, .4); A(s_roll((gone - go + 14) / 24, 2, 7, 2.2), go, 1.1); A(s_wee(.9, 420), push, .45); A(s_wind(1.2), push, .4); A(s_pop(), gone + 2, .5); A(s_roll(max(.4, (NF - gone - 2) / 24), 12, 8), gone + 2, .9); [A(s_patter(), gone + 4 + 13 * k, .3) for k in range(max(1, (NF - gone - 8) // 13))]
T0_ = tn(n_total); air = lp(R.standard_normal((2, n_total)), 700, 1) * (.8 + .2 * np.sin(TAU * .11 * T0_)); SFX += air / np.sqrt((air ** 2).mean()) * dbg(-46)


# ================================================================ MUSIC: happy walking tune in one key; it thins out for the hunter, climbs with every new size, opens wide for the hello, slows for the lost ball, and ends on the bar it starts with
FT = 53; ST = .20
def stroll(t0, t1, g=.4, up=0, full=True):
    ch = ((0, 4, 7, 12), (-3, 0, 4, 9), (-7, -3, 0, 5), (-5, -1, 2, 7))
    for i in range(int(round(t0 / ST)), int(round(t1 / ST))):
        t = i * ST; c = ch[(i // 8) % 4]
        if i % 2 == 0: M(pluck(m2f(FT + up - 12 + c[0 if i % 4 == 0 else 2]), .5, R, .35, .4), t, g * 1.1)
        if i % 4 == 2: [M(pluck(m2f(FT + up + q), .22, R, .6, .6), t, g * .5) for q in c[1:]]
        if full and i % 8 in (0, 3, 5, 6): M(glock(m2f(FT + up + 24 + c[(i * 3) % 4]), .4, R, .8), t, g * .6)
sec = lambda f: f / 24
stroll(.02, sec(st0), .5); stroll(sec(land), sec(but), .42, 0); stroll(sec(so), sec(sti), .42, 2); stroll(sec(eats - 6), sec(foe), .42, 4); stroll(sec(two_ - 6), sec(h7 - 4), .40, 0); stroll(sec(gpop + 8), sec(NF), .46, 0)
for f0, f1 in ((st0 + 8, kick - 2), (f1l - 4, he - 2)):                                                      # sneaking bass for the hunter
    for i in range(int((f1 - f0) / 6)): M(pluck(m2f(FT - 12 + (0, 6, 3, 1)[i % 4]), .5, R, .35, .4), sec(f0) + i * .25, .50)
    M(pad([m2f(41), m2f(47), m2f(48)], sec(f1 - f0), .5, R, .3, .4, 750), sec(f0), .5)
for f, dur, m0, m1 in ((pop, .5, 50, 66), (cow, .6, 50, 70), (lon, .8, 53, 72), (tl, .9, 53, 77), (bra, 1.0, 48, 72), (gpop, .9, 48, 74)): M(riser(dur, m0, m1), sec(f) - dur * .9, .45); [M(glock(m2f(FT + q), .5, R, .9), sec(f) + .06 + .05 * k, .40) for k, q in enumerate((24, 28, 31))]
for f, c in ((bra, (41, 48, 53, 57, 60)), (bra + 22, (46, 53, 58, 62, 65)), (gpop, (41, 48, 53, 57, 60))): M(pad([m2f(q) for q in c], 1.6, .9, R, .05, .5, 2400), sec(f), .95); M(brass(m2f(c[0]), 1.2, .85, R, 'tuba'), sec(f), .5); [M(glock(m2f(q + 24), .6, R, .9), sec(f) + .09 * k, .35) for k, q in enumerate(c)]
for k, q in enumerate((12, 11, 7, 4, 0)): M(glock(m2f(FT + 12 + q), .8, R, .8), sec(h7 + 2) + .30 * k, .55)     # sad little music box
M(pad([m2f(q) for q in (50, 53, 57)], 2.0, .6, R, .3, .6, 1200), sec(h7), .5)
for f in (land + 4, chew + 6, its + 6):                                                                       # two-note jokes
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
qa, qb = (bi - 2.5) / 24, (bi + 1.8) / 24; hush = 1 - np.clip(np.minimum((t_ - qa) / .05, (qb - t_) / .02), 0, 1) * .97; SFX *= hush[None, :]; MUS *= hush[None, :]          # a tiny hole before the bite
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
