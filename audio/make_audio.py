"""Duck Short: comic SFX on the acted frames + short stings + the voice -> audio/mix.wav (48 kHz stereo, -14 LUFS)."""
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


# 1 pond
for k in range(6): A(s_step(.5), 1, 1 + 3.6 * k, .55)
A(s_quack(235, .20), 1, 9, .42); A(s_quack(255, .16), 1, 14, .36); A(s_whoosh(.4), 1, 21, .7); A(s_flap(.8), 1, 25, .45); A(s_flap(.8), 1, 30, .45)
A(s_splash(.9, 1.1), 1, 35, .95); A(s_boing(230), 1, 36, .4); A(s_bubbles(.6), 1, 42, .3); A(s_quack(205, .26), 1, 45, .4)
A(s_scratch(), 1, 52, .5); A(s_growl(.7), 1, 68, .45); A(s_whoosh(.6, False), 1, 76, .9); A(s_vineboom(1.5), 1, 89, 1.0); A(s_dirtrain(.7), 1, 90, .5); A(s_quack(300, .20, .5), 1, 91, .5); A(s_splash(.5, .5), 1, 99, .5)
# 2 the river has teeth
A(s_splash(.5, .35), 2, 3, .35); A(s_splash(.5, .35), 2, 15, .3); A(s_quack(225, .18), 2, 10, .35); A(s_bubbles(.7), 2, 22, .5)
A(t_rumble(.5), 2, 30, .8); A(s_splash(1.3, 2.0), 2, 36, 1.0); A(t_roar(.9, 80, 1.2), 2, 40, .75); A(s_quack(330, .22, .5), 2, 47, .55); A(s_vineboom(1.2), 2, 55, .75)
for k in range(5): A(s_tink(), 2, 58 + 3 * k, .25)
A(s_hum(1.85), 2, 75, .7); A(s_ding(1046), 2, 76, .45); A(s_whoosh(.3), 2, 91, .5); A(s_ding(1318), 2, 99, .45); A(s_whirr(.3), 2, 117, .4)
A(s_gulp(1.0), 2, 124, .75); A(s_squeak(1500), 2, 129, .35); A(s_boing(300), 2, 137, .45); A(s_flap(.8), 2, 139, .5); A(s_flap(.8), 2, 143, .5); A(s_quack(320, .18, .5), 2, 141, .5); A(s_chomp(1.7), 2, 146.5, 1.0); A(s_splash(.5, .7), 2, 147, .5)
# 3 snout
A(s_splash(1.0, 1.4), 3, 9, .8); A(s_whoosh(.8), 3, 14, .7); A(s_vineboom(1.1), 3, 26, .7); A(s_quack(240, .2, .4), 3, 28, .35); A(s_splash(1.3, 1.9), 3, 44, .95)
A(s_patter(), 3, 60, .4); A(s_snap(), 3, 68, .7); A(s_creak(.45), 3, 71, .55); A(s_twang(), 3, 80, .65); A(s_whoosh(.16), 3, 84, .6); A(s_slap(), 3, 88, 1.0); A(s_quack(270, .24, .4), 3, 90, .55)
grow(3, 108, 113, size=.6); A(s_creak(.25), 3, 115, .5); A(s_whoosh(.3), 3, 117, .6); A(s_pop(), 3, 119, 1.0); A(s_boing(260), 3, 120, .5); A(s_creak(.3), 3, 127, .5); A(s_pop(), 3, 132, 1.0); A(s_thud(1.3), 3, 133, .8); A(s_ding(2093), 3, 140, .4)
A(s_whoosh(.25), 3, 147, .6)
for k in range(6): A(s_pop(), 3, 161 + 1.6 * k, .75); A(s_tick(), 3, 161.5 + 1.6 * k, .5)
A(s_chomp(.8), 3, 184, .7); A(s_whoosh(.2), 3, 192, .4); A(s_slide(900, 260, .4), 3, 198, .45); A(s_thud(1.6), 3, 207, 1.0); A(s_dirtrain(.5), 3, 208, .5); A(s_boing(170), 3, 208, .5)
for k in range(3): A(s_squeak(1200 + 160 * (k % 2)), 3, 211 + 3 * k, .25)
# 4 bones
A(s_squeak(700), 4, 6, .5); A(s_splash(.5, .7), 4, 11, .7); A(s_bubbles(.5), 4, 14, .5); A(s_pop(), 4, 25, .9); A(s_splash(.7, .9), 4, 26, .75); A(s_squeak(1700), 4, 31, .45); A(s_squeak(1500), 4, 34, .35)
A(under(s_whoosh(1.1)), 4, 46, .9); A(s_bubbles(1.3), 4, 42, .55); A(under(s_growl(.7), 600), 4, 57, .4); A(under(s_chomp(.5)), 4, 60, .4); A(under(s_chomp(.5)), 4, 67, .4)
A(s_zap(), 4, 78, .8); A(s_hum(1.7), 4, 79, .75); grow(4, 88, 96, 106, size=1.0); A(s_ding(1568), 4, 80, .4); A(s_zap(.3), 4, 119, .55)
A(s_slide(1100, 180, 1.1), 4, 124, .55); A(s_bubbles(1.0), 4, 126, .6); A(s_vineboom(1.6), 4, 150, .8); [A(under(pluck(m2f(q), 1.6, R, .9, .5), 1800), 4, 150 + .25 * k, .55) for k, q in enumerate((33, 34, 39, 45, 46, 51, 58))]; A(under(s_dirtrain(.7)), 4, 151, .7); A(s_ding(659), 4, 155, .3); A(s_pop(), 4, 162, .55)
# 5 tail
for k in range(4): A(under(s_step(1.2)), 5, 1 + 5 * k, .7)
A(s_thud(1.5), 5, 18, 1.0); A(s_ding(523), 5, 18.5, .5); A(s_boing(200), 5, 19, .4)
for k in range(4): A(s_tink(), 5, 21 + 2.6 * k, .3)
grow(5, 42, 56, 64, size=.7); A(s_bubbles(.9), 5, 43, .5)
for k in range(3): A(under(s_whoosh(.18)), 5, 67 + 4 * k, .7)
A(s_engine(1.0), 5, 75, .75); A(s_splash(.9, .9), 5, 77, .6); A(s_pop(), 5, 85, .9); A(s_ding(1760), 5, 86, .4); A(brass(m2f(46), .55, .8, R, 'tuba'), 5, 88, .55)
# 6 sail
A(s_splash(.5, .3), 6, 4, .3); A(s_scratch(), 6, 18, .3); grow(6, 40, 56, 66, size=.8); A(s_splash(.5, .5), 6, 40, .4); A(s_splash(.5, .6), 6, 56, .45); A(s_splash(.6, .8), 6, 66, .55); A(s_twang(), 6, 68, .4)
for k in range(5): A(s_step(.7), 6, 87 + 5.2 * k, .5)
A(s_croak(90), 6, 95, .55); A(s_croak(120), 6, 103, .5); A(s_whoosh(.25), 6, 114, .6); A(s_boing(320), 6, 119, .4)
for f in (122, 127, 133): A(s_shutter(), 6, f, .75)
A(s_ding(2637), 6, 131, .5); A(s_thud(.8), 6, 138, .6); A(s_thud(.9), 6, 142, .6); A(s_croak(70, .4), 6, 134, .5)
# 7 quack
A(t_rain(4.7), 7, 0, .22); A(t_rain(4.7), 7, 112, .20); A(t_rain(2.4), 7, 222, .16); A(t_rumble(.8), 7, 0, .8); A(s_splash(1.2, 1.6), 7, 5, .85); A(s_growl(1.0), 7, 12, .7); A(t_thunder(1.6, 1.0), 7, 26, .6); A(s_gulp(1.0), 7, 33, .75)
for k, f in enumerate((54, 73, 92)): s_ = 1.1 + .55 * k; A(s_creak(.3), 7, f - 7, .55); A(s_pop(), 7, f, .9); A(s_vineboom(s_), 7, f, .55 + .15 * k); A(s_splash(.7 + .2 * k, .8 + .6 * k), 7, f + 1, .55 + .12 * k); A(t_thunder(1.0, 1.0), 7, f, .28 + .06 * k)
A(s_squeak(900), 7, 97, .35); A(t_hit(1.6), 7, 113, .95); A(t_thunder(2.2, 1.0), 7, 113, .6); A(s_splash(1.2, 2.0), 7, 115, .7); A(s_thud(1.8), 7, 139, .7); A(s_whirr(.4, 160), 7, 146, .25)
A(s_creak(.9), 7, 168, .55); A(s_wind(1.4), 7, 180, .6); A(t_rumble(1.0), 7, 182, .8); A(t_thunder(1.3, 1.0), 7, 204, .5)
A(s_tick(), 7, 240, .6); A(s_tick(), 7, 247, .5); A(s_splash(.8, .8), 7, 254, .55); A(s_engine(1.0, 50, 130), 7, 256, .45); A(s_splash(.6, .6), 7, 268, .45)
# 8 argue
A(s_splash(.6, .5), 8, 2, .35); A(s_squeak(1050), 8, 18, .5); A(s_squeak(1250), 8, 26, .45); A(s_boing(260), 8, 29, .4)
for k in range(10): A(s_paper(), 8, 45 + 3.9 * k, .65, .4 * (-1) ** k)
for k in range(5): A(s_croak(88 + 34 * (k % 2), .24), 8, 48 + 7 * k, .6, -.35 * (-1) ** k)
A(s_ding(1318), 8, 52, .3); A(s_scratch(), 8, 86, .55); A(s_whoosh(.35), 8, 91, .5); A(s_thud(1.2), 8, 104, .6); A(s_tick(), 8, 110, .7); A(s_tick(), 8, 116, .5)
# 9 Sahara
A(t_chirp(), 9, 4, .4); A(t_chirp(), 9, 20, .35); A(s_splash(.6, .6), 9, 14, .4); A(s_splash(.6, .6), 9, 30, .4); A(s_whoosh(1.0, False), 9, 45, .9); A(s_sand(1.2), 9, 47, .9); A(s_slide(1000, 160, .8), 9, 46, .4); A(s_quack(290, .22, .4), 9, 54, .45)
A(s_vineboom(1.3), 9, 66, .8); A(s_wind(2.4), 9, 66, .55); A(s_tick(), 9, 101, .8); A(s_tink(), 9, 102, .5); A(s_tick(), 9, 107, .7); A(s_quack(175, .34, .05), 9, 114, .62)
# camera cuts, badges
cuts = [(1, 50), (2, 34), (2, 75), (2, 120), (3, 60), (3, 97), (3, 146), (3, 187), (4, 38), (4, 73), (4, 123), (5, 32), (6, 31), (6, 85), (7, 47), (7, 108), (7, 166), (7, 251), (8, 45), (8, 86)]
for d, f in cuts: A(s_whoosh(.22, d % 2 == 0), d, f - 3, .32)
# scene changes: the sound of the thing that hides the cut
def rustle(d, f, g=.55): A(s_whoosh(.45), d, f - 7, .5); A(s_patter(), d, f - 5, g); A(s_dirtrain(.35), d, f - 3, g * .5)
A(s_whoosh(.5), 1, 91, .7); A(s_thud(2.0), 1, 99, 1.0); rustle(2, 2, .45)                                   # giant leg steps past, out from behind the tree
A(s_splash(.9, 1.2), 2, 148, .9); A(s_bubbles(.5), 2, 149, .7); A(s_splash(.8, 1.0), 3, 2, .75)            # lens goes under, comes up
rustle(3, 222, 1.0); A(s_whoosh(.5), 3, 217, .8); A(under(s_whoosh(.7)), 4, 161, .95); A(under(t_rumble(.5)), 4, 163, .6); A(s_bubbles(.6), 5, 2, .5)      # behind the palm; the big fish swims past
A(s_bubbles(.6), 5, 66, .8); A(s_splash(1.0, 1.2), 5, 76, .85)                                             # up through the surface
A(s_growl(.8), 6, 137, .8); A(t_rumble(.7), 6, 138, .8); A(s_whoosh(.5), 6, 139, .6); A(s_splash(.8, .9), 7, 3, .6)      # the teeth glide past the lens
rustle(8, 0, 1.1); A(s_whoosh(.5), 7, 274, .9); A(t_rumble(2.4), 8, 64, .55); A(s_whirr(.35, 150), 8, 117, .45); A(s_whoosh(.4), 8, 118, .8); A(s_gulp(.8), 8, 124, .6); A(s_whoosh(.4, False), 9, 0, .6)      # into his eye and out again
A(t_insects(1.2), 9, 60, .5); A(s_ding(1046), 9, 73, .35); A(s_whoosh(.55), 9, 111, .8); A(s_whoosh(.62), 9, 116, 1.0)                                                  # night, morning
for d, f in ((1, 62), (3, 163), (3, 168), (4, 96), (6, 125), (7, 114), (7, 139), (9, 78)): A(s_pop(), d, f, .8)
S0 = tn(n_total); air = lp(R.standard_normal((2, n_total)), 700, 1) * (.8 + .2 * np.sin(TAU * .11 * S0)); SFX += air / np.sqrt((air ** 2).mean()) * dbg(-47)
put(SFX, t_insects(DUR), 0, .07)

# ================================================================ MUSIC: stings only (climb into every change, da-dum after jokes, scary swell on the river)
FT = 53
for d, f, dur, m0, m1 in ((3, 113, .5, 55, 72), (3, 132, .55, 60, 84), (4, 106, .75, 52, 70), (5, 64, .7, 57, 81), (6, 66, .85, 58, 86), (7, 54, .4, 45, 57), (7, 73, .45, 50, 63), (7, 92, .5, 55, 70)):
    t = at(d, f); M(riser(dur, m0, m1), t - dur * .9, .55)
    if d < 7:
        for k, q in enumerate((24, 28, 31)): M(glock(m2f(FT + q), .5, R, .9), t + .06 + .05 * k, .40)
M(brass(m2f(29), 1.3, .95, R, 'tuba'), at(7, 113), .9); M(brass(m2f(36), 1.3, .85, R, 'tuba'), at(7, 113), .7); M(pad([m2f(41), m2f(48), m2f(53), m2f(56)], 1.9, .7, R, .08, .8, 1100), at(7, 112), .9)          # he is a Spinosaurus: big low chord
M(pad([m2f(38), m2f(39), m2f(45)], 1.6, .6, R, 1.2, .25, 800), at(7, 166), .9); M(riser(1.35, 38, 62), at(7, 170), .55)                                                         # drum up the roar ... and nothing
for d, f, dur in ((2, 2, 1.3), (2, 37, 1.4), (7, 1, 1.5)): M(pad([m2f(41), m2f(47), m2f(48)], dur, .5, R, .35, .4, 750), at(d, f), .65)
for i, (d, f) in enumerate(((2, 141), (3, 213), (4, 157), (5, 91), (6, 136), (7, 267), (8, 112))):
    lo = (0, -5) if i % 2 else (7, 0)
    for k, q in enumerate(lo): t = at(d, f) + .16 * k; M(brass(m2f(FT - 12 + q), .13 + .12 * k, .6, R, 'tuba'), t, .55); M(pluck(m2f(FT + 12 + q), .6, R, .5, .5), t, .5)
for k, q in enumerate((24, 28, 31, 36)): M(glock(m2f(FT + q), .5, R, 1.0), at(1, 36) + .06 * k, .4)
for k, q in enumerate((48, 51, 55)): M(pluck(m2f(q), .5, R, 1.2, .3), at(9, 78) + .14 * k, .5)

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
t_ = np.arange(n_total) / SR; _e = np.clip((t_ - DUR + .62) / .2, 0, 1); SFX *= dbg(9 * np.clip((.45 - t_) / .2, 0, 1) + 12 * _e)[None, :]; MUS *= dbg(8 * _e)[None, :]      # full sound from the first sample, so the loop has no dip
qk = SHOT[P[6]]['start'] + 204 / 24; hush = 1 - np.clip(np.minimum((t_ - qk - .62) / .04, (qk + 1.94 - t_) / .06), 0, 1) * .93; SFX *= hush[None, :]; MUS *= hush[None, :]          # dead silence around the quack
# effects step back under every spoken word: above 200 Hz the bed stays 7 dB below the voice, the deep boom keeps its punch
from scipy.ndimage import maximum_filter1d, uniform_filter1d
def env(x, w): return np.sqrt(uniform_filter1d(x ** 2, ns(w)) + 1e-12)
lowS = np.stack([lp(c, 200, 2) for c in SFX]); lowM = np.stack([lp(c, 200, 2) for c in MUS]); hiS, hiM = SFX - lowS, MUS - lowM
talk = np.zeros(n_total)
for q in TL['shots']:
    for l in q['lines']:
        for w in l['words']: talk[max(0, ns(w[1] - .03)):ns(w[2] + .02)] = 1
ve = maximum_filter1d(env(Vx, .06), ns(.12)); be = maximum_filter1d(env((hiS + hiM).mean(0), .03), ns(.05)); gb = np.where(talk > 0, np.clip(ve * dbg(-7) / be, .10, 1), 1.0); gb = uniform_filter1d(gb, ns(.035)); gl = uniform_filter1d(np.where(talk > 0, .62, 1.0), ns(.06))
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
