"""Quetzalcoatlus: comedic SFX + original score, ducked under the voice -> audio/mix.wav (48 kHz stereo)."""
import os, sys
import numpy as np
from scipy import signal
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lib_audio import *
import lib_audio as LA

WORDS = {}
for s in TL['shots']:
    WORDS[s['id']] = [(w[0].lower().strip('.,!?'), w[1]) for l in s['lines'] for w in l.get('words', [])]


def W(sid, w, occ=1):
    n = 0
    for x, t in WORDS[sid]:
        if x.startswith(w.lower()):
            n += 1
            if n == occ:
                return t
    raise KeyError((sid, w, occ))


def S(x, t, g=1.0, p=0.0):
    put(SFX, x, t, g, p)


def M(x, t, g=1.0):
    put(MUS, x, t, g)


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


# ================================================================ SFX placement
sh = Tstart
# ---- HOOK
S(s_wind(sh('hook_fail') + 0.5) * 0.8, 0.0, 0.6)
S(s_whoosh(0.8), T('hook_cliff', 60), 0.8)
S(s_flap(1.4), T('hook_cliff', 70), 1.0)
S(s_squawk(0.9, 280), T('hook_cliff', 82), 0.6, 0.2)
for f in (8, 32):
    S(s_flap(1.3), T('hook_cliff2', f), 0.8)
S(s_whoosh(1.2, False), T('hook_cliff2', 45), 0.7)
S(s_scratch(), W('hook_fail', 'yeah') - 0.12, 1.1)
ff = round(W('hook_fail', 'about') * 24) - F0('hook_fail') - 6
S(s_whoosh(0.3), T('hook_fail', ff + 4), 0.6)
S(s_thud(1.3), T('hook_fail', ff + 16), 1.2)
S(s_splat(), T('hook_fail', ff + 16), 0.9)
S(t_crunch(), T('hook_fail', ff + 17), 0.5)
S(t_insects(3.0), T('hook_fail', ff + 30), 0.8)
S(s_flap(0.6), T('hook_fail', ff + 46), 0.4)
S(s_vineboom(), W('hook_title', 'quetzalcoatlus') - 0.05, 0.9)
S(s_slide(300, 140, 0.7), W('hook_title', 'sucked'), 0.6)

# ---- INTRO
n_ = N('intro_name')
for k, f in enumerate(range(0, n_ - 30, 8)):
    S(s_step(0.9), T('intro_name', f), 0.35, 0.3 if k % 2 else -0.3)
for k in range(3):
    S(s_pop(), W('intro_name', 'nobody', 1) + 0.1 + k * 0.12, 0.5)
S(s_buzzer(0.4), W('intro_name', 'nobody', 2) + 0.35, 0.45)
S(s_scratch(), W('intro_name', 'hey') - 0.15, 0.8)
S(s_vineboom(0.8), W('intro_name', 'you'), 0.7)
S(s_twang(), W('intro_texas', 'texas', 1), 0.9)
S(s_ding(1046), W('intro_texas', 'student') + 0.3, 0.5)
S(s_twang(), W('intro_texas', 'texas', 2), 1.0)
S(s_boing(150), W('intro_texas', 'texas', 2) + 0.3, 0.5)
S(s_buzzer(0.6), W('intro_notdino', 'not') + 0.1, 0.55)
for k in range(4):
    S(s_notif(), W('intro_notdino', 'chat') + 0.1 + k * 0.45, 0.6, 0.5)
S(s_pop(), W('intro_size', 'giraffe'), 0.6)
S(s_slide(900, 300, 0.6), W('intro_size', 'head'), 0.5)
S(s_whoosh(0.9), W('intro_size', 'wings') - 0.2, 0.9)
S(s_flap(1.4), W('intro_size', 'wings') + 0.5, 0.9)
S(s_whirr(2.8, 95), W('intro_size', 'airplane') - 0.3, 0.5)
S(s_ding(), W('intro_size', 'face'), 0.6)
S(s_ding(1318), W('intro_weight', 'kilos'), 0.5)
S(s_wind(2.0) * 1.8, W('intro_weight', 'hollow') - 0.2, 0.9)
S(s_slide(400, 1100, 0.5), W('intro_weight', 'hollow') + 0.3, 0.5)
S(s_thud(0.7), W('intro_weight', 'hollow') + 1.0, 0.6)
fp = round(W('intro_weight', 'pool') * 24) - F0('intro_weight')
for k, f in enumerate(range(fp - 10, N('intro_weight'), 16)):
    S(s_boing(200 + k * 15), T('intro_weight', f), 0.45)

# ---- FLYING
fv = round(W('fly_takeoff', 'launched') * 24) - F0('fly_takeoff') - 6
S(s_creak(0.6), T('fly_takeoff', fv + 2), 0.4)
S(s_whoosh(0.5), T('fly_takeoff', fv + 12), 0.8)
S(s_thud(1.1), T('fly_takeoff', fv + 16), 0.8)
for k in range(5):
    S(s_flap(1.3), T('fly_takeoff', fv + 26 + 20 * k), 0.9 - k * 0.12)
for w_ in ('every', 'single', 'time'):
    S(s_vineboom(0.9), W('fly_takeoff', w_), 0.55)
S(s_fanfare(), W('fly_lunch', 'olympic') - 0.05, 0.9)
S(s_cheer(2.5), W('fly_lunch', 'vault'), 0.7)
for k in range(3):
    S(s_flap(1.2), T('fly_lunch', 30 + 20 * k), 0.7)
S(s_ding(2093), W('fly_lunch', 'lunch') + 0.15, 0.7)
S(s_ding(2093), W('fly_lunch', 'lunch') + 0.45, 0.5)
for s_ in snare_roll(0.0, Tend('fly_fail') - Tstart('fly_fail') - 0.1, 0.2, 0.8, R):
    S(snare(s_[1], R, 0.2, buzz=True), Tstart('fly_fail') + s_[0], 0.35)
S(s_whoosh(0.4), T('fly_fail', 24), 0.6)
S(s_thud(1.4), Tstart('fly_fail2') - 0.02, 1.2)
S(s_splat(), Tstart('fly_fail2') - 0.02, 0.8)
S(t_insects(2.0), Tstart('fly_fail2') + 0.2, 0.9)
S(s_boo(1.6) * 0.6, W('fly_fail2', 'saw') + 0.2, 0.6)
S(s_wind(N('fly_soar') / 24 + 1), Tstart('fly_soar'), 0.6)
S(s_squawk(1.0, 260), W('fly_soar', 'glorious') + 0.2, 0.4, -0.3)
S(s_slide(700, 500, 0.5), W('fly_soar', 'judging'), 0.35)
S(s_tink(), W('fly_soar', 'below') + 0.3, 0.4)
ft = round(W('fly_land', 'touchdown') * 24) - F0('fly_land') + 4
S(s_whoosh(1.2, False), T('fly_land', ft - 34), 0.7)
for k in range(3):
    S(s_flap(1.5), T('fly_land', ft - 20 + 7 * k), 0.9)
S(s_thud(1.5), T('fly_land', ft + 1), 1.2)
S(s_splat(), T('fly_land', ft + 3), 0.8)
for k in range(4):
    S(s_thud(0.8), T('fly_land', ft + 8 + 5 * k), 0.6 - 0.1 * k, (k % 2 - 0.5) * 0.4)
S(t_crunch(), T('fly_land', ft + 12), 0.5)
S(s_siren(1.8), W('fly_land', 'emergency') + 0.4, 0.45)

# ---- FOOD
n_ = N('food_walk')
fu = round(W('food_walk', 'umbrella') * 24) - F0('food_walk') - 24
for k, f in enumerate(range(0, fu, 8)):
    S(s_step(0.8), T('food_walk', f), 0.3, 0.3 if k % 2 else -0.3)
S(s_splash(0.8, 1.2), W('food_walk', 'pelican') + 0.2, 0.4)
S(s_buzzer(0.5), W('food_walk', 'nope'), 0.6)
S(s_whoosh(0.3), W('food_walk', 'umbrella') - 0.1, 0.6)
S(s_pop(), W('food_walk', 'umbrella') + 0.25, 0.7)
for f in range(5, N('food_hunt'), 26):
    S(t_rustle(0.5), T('food_hunt', f), 0.5, (f % 3 - 1) * 0.4)
for f in range(0, N('food_hunt'), 12):
    S(s_tick(), T('food_hunt', f), 0.5)
S(s_vineboom(1.1), W('food_hunt', 'nightmare'), 0.45)
for w_, occ, sz in (('gulp', 1, 1.0), ('gulp', 2, 0.85), ('gulp', 3, 1.3)):
    S(s_gulp(sz), W('food_gulp', w_, occ) - 0.02, 0.9)
S(s_snap(), W('food_gulp', 'baby') + 0.25, 0.8)
S(s_snap(), W('food_gulp', 'lizard') + 0.1, 0.8)
S(s_sad_trombone(), W('food_gulp', 'gulp', 3) + 0.6, 0.35)
S(s_creak(1.2), W('food_neck', 'stiff') + 0.1, 0.6)
S(s_creak(0.8), W('food_neck', 'bend') + 0.1, 0.5)
t0 = W('food_neck', 'turning') - 0.15
for k in range(5):
    tb = t0 + k * (Tend('food_neck') - t0) / 5
    S(s_beep(), tb + 0.1, 0.5)
    S(s_beep(), tb + 0.45, 0.5)
    S(s_step(0.7), tb + 0.3, 0.3)

# ---- PREDATORS
S(t_insects(Tend('pred_baby') - Tstart('pred_baby')), Tstart('pred_baby'), 0.5)
S(s_ding(2093), W('pred_baby', 'snack') + 0.1, 0.5)
for k in range(3):
    S(s_growl(1.1), W('pred_baby', 'everything') + 0.3 + k * 0.5, 0.5, (k - 1) * 0.6)
    S(t_rustle(0.5), W('pred_baby', 'everything') + k * 0.4, 0.6, (k - 1) * 0.6)
fpp = round(W('pred_adult', 'predators') * 24) - F0('pred_adult')
for k, f in enumerate(range(0, fpp + 20, 11)):
    S(s_step(1.0), T('pred_adult', f), 0.35)
S(s_growl(1.0), T('pred_adult', fpp + 10), 0.5)
S(s_squawk(1.2, 220), T('pred_adult', fpp + 30), 0.9)
S(s_whoosh(0.5), T('pred_adult', fpp + 28), 0.6)
S(s_slide(900, 250, 0.8), T('pred_adult', fpp + 52), 0.5)
for f in range(fpp + 56, N('pred_adult'), 7):
    S(s_patter(), T('pred_adult', f), 0.6)
for f in range(0, 64, 15):
    S(t_hit(1.4), T('pred_trex', f), 0.4)
    S(s_step(2.0), T('pred_trex', f), 0.7)
fr = round(W('pred_trex', 'picky') * 24) - F0('pred_trex') - 8
S(t_roar(1.5, 92), T('pred_trex', fr + 2), 1.1)
fn = round(W('pred_trex', 'running') * 24) - F0('pred_trex') - 10
for f in range(fn + 10, N('pred_trex'), 3):
    S(s_patter(), T('pred_trex', f), 0.7, 0.2)
for f in range(fn + 20, N('pred_trex'), 11):
    S(s_step(2.0), T('pred_trex', f), 0.6)
S(s_boing(260), W('pred_trex', 'hands') + 0.2, 0.4)
for f in range(0, 74, 10):
    S(s_step(2.0), T('pred_vault', f), 0.6)
for f in range(0, 30, 3):
    S(s_patter(), T('pred_vault', f), 0.6)
S(s_whoosh(0.5), T('pred_vault', 46), 0.8)
S(s_thud(1.0), T('pred_vault', 50), 0.6)
for k in range(4):
    S(s_flap(1.3), T('pred_vault', 58 + 20 * k), 0.9)
S(s_snap(), T('pred_vault', 76), 1.4)
S(t_roar(1.4, 95), T('pred_vault', 114), 0.9)
S(s_ding(1568), W('pred_vault', 'pressure', 2) + 0.4, 0.5)
dur_ = Tend('pred_storm') - Tstart('pred_storm')
S(lp(t_rain(dur_ + 0.5), 6000), Tstart('pred_storm'), 0.45)
S(s_wind(dur_ + 0.5) * 2.0, Tstart('pred_storm'), 0.9)
for f in (12, round(W('pred_storm', 'glider') * 24) - F0('pred_storm') + 4, round(W('pred_storm', 'kidnapping') * 24) - F0('pred_storm') + 2):
    S(t_thunder(4.0, 1.0), T('pred_storm', f) + 0.1, 0.9)
for f in range(0, 140, 12):
    S(s_flap(1.0), T('pred_storm', f), 0.5)
S(s_slide(500, 1600, 1.0), W('pred_storm', 'kidnapping') + 0.3, 0.6)
S(s_whoosh(1.3), W('pred_storm', 'kidnapping'), 1.0)

# ---- ENDING
S(t_rumble(W('end_asteroid', 'hit') - W('end_asteroid', 'sixty') + 0.2, True), W('end_asteroid', 'sixty'), 0.9)
S(s_explosion(), W('end_asteroid', 'hit') - 0.05, 1.3)
S(s_vineboom(1.3), W('end_asteroid', 'hit') - 0.05, 0.6)
for k, tc in enumerate((0.3, 2.0, 3.4, 5.0)):
    S(s_coo(), Tstart('end_birds') + tc, 0.6, -0.2)
S(s_vineboom(), W('end_birds', 'birds') - 0.03, 0.8)
S(s_vineboom(1.2), W('end_birds', 'pigeons') - 0.03, 0.9)
S(s_coo(), W('end_birds', 'pigeons') + 0.7, 0.7)
S(s_coo(), W('end_final', 'pigeon') + 0.4, 0.7)
S(s_scratch(), W('end_final', 'replaced') - 0.15, 0.6)
S(s_vineboom(), W('end_final', 'pigeon') - 0.03, 0.8)
S(s_wind(Tend('end_outro') - Tstart('end_outro') + 0.5), Tstart('end_outro'), 0.5)
S(s_squawk(1.1, 250), W('end_outro', 'legend', 1) + 0.4, 0.35)
S(s_coo(), W('end_outro', 'legend', 2) + 0.7, 0.5)

# ================================================================ MUSIC
t_scr = W('hook_fail', 'yeah') - 0.12
M(epic(0, t_scr, 1), 0.0, 0.85)
t_ti = W('hook_title', 'quetzalcoatlus') - 0.05
M(s_fanfare(), t_ti, 0.7)
M(bouncy(t_ti, Tstart('fly_fail'), 0.9, 1), t_ti, 0.75)
M(somber(Tstart('fly_soar') - 0.2, Tstart('fly_land') + 0.3, 3) * 1.2, Tstart('fly_soar') - 0.2, 0.8)
M(epic(Tstart('fly_soar'), Tstart('fly_land'), 21, cut=False) * 0.6, Tstart('fly_soar'), 0.6)
M(bouncy(Tstart('fly_land'), Tstart('pred_baby'), 0.85, 2), Tstart('fly_land'), 0.75)
M(somber(Tstart('pred_baby'), Tstart('pred_trex'), 5), Tstart('pred_baby'), 0.85)
M(epic(Tstart('pred_trex'), Tstart('end_asteroid'), 7, cut=False), Tstart('pred_trex'), 0.85)
M(somber(Tstart('end_asteroid'), W('end_asteroid', 'hit'), 9), Tstart('end_asteroid'), 0.9)
M(bouncy(W('end_birds', 'birds') - 0.05, Tstart('end_outro'), 0.6, 4), W('end_birds', 'birds') - 0.05, 0.6)
M(epic(Tstart('end_outro') - 0.3, DUR, 11, cut=False), Tstart('end_outro') - 0.3, 0.8)
# fade the very end
fo = ns(2.0)
MUS[:, ns(DUR) - fo:ns(DUR)] *= np.linspace(1, 0, fo)[None, :]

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
MUS *= (dbg(-9) + (1 - dbg(-9)) * g)[None, :]
SFX *= (dbg(-4) + (1 - dbg(-4)) * g)[None, :]
ir = make_ir(1.8, 5)
MUS = 0.8 * MUS + 0.3 * convolve_st(MUS, ir)[:, :MUS.shape[1]]
Vx *= dbg(-17 - integrated(st(Vx)))
MUS *= dbg(-25 - integrated(MUS))
SFX *= dbg(-22 - integrated(SFX))
mix = st(Vx) + MUS + SFX
mix *= dbg(-14 - integrated(mix))
mix = np.tanh(mix / 0.95) * 0.95
mix = mix[:, :ns(DUR)]
write_wav(os.path.join(HERE, 'mix.wav'), mix, 24)
write_wav(os.path.join(HERE, 'music.wav'), MUS[:, :ns(DUR)], 16)
write_wav(os.path.join(HERE, 'sfx.wav'), SFX[:, :ns(DUR)], 16)
print('mix', round(DUR, 2), 'LUFS', round(integrated(mix), 1), 'peak', round(float(np.max(np.abs(mix))), 3))
