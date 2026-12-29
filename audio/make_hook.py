"""Sound of the new opening -> audio/hook.wav"""
import os, json, numpy as np
s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'make_audio.py')).read(); __file__ = os.path.abspath(__file__); exec(s[:s.index('# ---- key frames')])
import soundfile as sf; from scipy import signal
HW = json.load(open(os.path.join(HERE, '../hook_tl.json'))); D = HW['duration']; w_ = lambda x, k=0: round([w for w in HW['words'] if w[0].lower().strip(".,!?':") == x][k][1] * 24)
eye_, fifty_, ago_, some_, run_, fif_, mil_, plan_, climb_, small_, prob_, hes_, foxw = [w_(*x) for x in (('crocodile',), ('worse',), ('news', 1), ('it',), ('run',), ('fifty',), ('some',), ('plan',), ('climb',), ('small',), ('problem',), ("he's",), ('fox', 1))]
OFF = some_ - 2; TD = OFF + 9; SLAP = small_ + 1
def scream(d=.5, f0=640, f1=520): n = ns(d); t = np.arange(n) / SR; u = t / d; f = np.interp(u, (0, .25, 1), (f0 * .9, f0, f1)) * (1 + .035 * np.sin(TAU * 11 * t)); p = TAU * np.cumsum(f) / SR; x = np.tanh(1.8 * sum(np.sin(k * p) / k for k in range(1, 9))); return norm_((bp(x, 800, 1500, 2) + .6 * bp(x, 1800, 3400, 2) + .05 * R.standard_normal(n)) * np.clip(t / .012, 0, 1) * np.clip((d - t) / .05, 0, 1))
A(scream(.48), 0, .55); A(s_fallwhistle(.5), 0, .28); A(s_whoosh(.3), 3, .3); A(s_bonk(430), 12, 1.0); A(s_thud(1.2), 12, .8); A(s_boing(170), 13, .38); A(s_leaves(.7), 6, .12); A(s_thud(.5), 23, .3)
A(s_snore(.35), 24, .16); A(s_tink(), w_('just') - 1, .5); A(s_slab(.7), w_('just'), .28); A(s_heart(), eye_ + 9, .5); A(s_squeak(900), fifty_ - 6, .2); A(s_growl(1.0), fifty_ - 4, .34); [A(s_foot(2.2), ago_ - 14 + 6 * i, .5) for i in range(3)]; A(s_creak(.7), fifty_ + 6, .2)
A(scream(.42, 720, 600), OFF, .45); A(s_whoosh(.3), OFF, .4); A(s_chomp(1.6), OFF + 7, .75); A(s_foot(1.0), TD, .4)
for f in np.arange(TD + 3, SLAP - 8, 3.4): A(s_step(.6), f, .18)
for f in np.arange(TD + 6, foxw, 9.6): A(s_foot(2.6), f, .42)
A(t_roar(1.0, 80), run_ + 1, .42); A(s_chomp(1.8), run_ + 8, .7); A(s_chomp(1.7), fif_ + 17, .6); A(s_chomp(1.7), mil_ + 9, .6); A(s_squeak(1000), fif_ + 18, .2); A(s_ding(1760), plan_ + 1, .30); A(s_whoosh(.35), climb_ - 1, .3); A(s_chomp(1.5), climb_, .55); A(s_whoosh(.3), SLAP - 8, .4)
A(s_slap(), SLAP, 1.0); A(s_thud(1.0), SLAP, .8); A(s_splat(), SLAP + 1, .35)
A(s_slide(1500, 520, max(.5, (foxw + 12 - hes_) / 24)), hes_ - 1, .16); A(s_squeak(700), hes_ + 6, .18); A(s_growl(1.1), foxw + 8, .5)
T0 = (OFF - 4) / 24; b = 60 / 168; k = 0; t = T0; r = rng(3)                                     # music: soft creeping plucks, then a running beat, sudden stop at the slap
for i, m in enumerate((41, 41, 44, 41, 46, 45)): M(pluck(m2f(m), .7, r, .5), (land := 24 / 24) + i * .36, .32)
while t < (SLAP - 2) / 24:
    M(pluck(m2f((41, 48, 44, 48, 46, 53, 45, 52)[k % 8]), .8, r, .35), t, .40); M(brush(.5, r, .16), t + b / 2, .28); 
    if k % 2 == 0: M(brass(m2f((29, 32, 34, 33)[(k // 2) % 4]), .20, .7, r), t, .36)
    t += b / 1; k += 1
for i, m in enumerate((44, 43, 42, 41)): M(brass(m2f(m), .22 if i < 3 else .6, .5, r), (hes_ - 16 + i * 7) / 24, .16)
v, q = sf.read(os.path.join(HERE, '../voiceA/voice.wav')); v = signal.resample_poly(v, SR, q); n = round(D * SR); v = np.pad(v, (0, max(0, n - len(v))))[:n]
env = signal.sosfiltfilt(signal.butter(2, 6, fs=SR, output='sos'), np.abs(v)); env = np.clip(env / (np.percentile(env, 90) + 1e-9), 0, 1)
S_x, M_x = SFX[:, :n], MUS[:, :n]; rms = lambda x: np.sqrt((x ** 2).mean()); vr = np.sqrt((v[env > .3] ** 2).mean()); M_x = M_x / rms(M_x) * vr * 10 ** (-15 / 20); S_x = S_x / (np.abs(S_x).max() + 1e-9) * vr * 4.6
mix = v + S_x * (1 - .50 * env) + M_x * (1 - .45 * env); g = 10 ** ((-14.5 - integrated(mix)) / 20); mix = np.tanh(mix * g * 1.0 / .84) * .84; sf.write(os.path.join(HERE, 'hook.wav'), mix.T, SR); print('LUFS', integrated(mix), 'peak', np.abs(mix).max(), 'voice/music', 20 * np.log10(vr / rms(M_x)))
