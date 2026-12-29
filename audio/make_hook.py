"""Sound of opening version 3 -> audio/hook.wav. Every effect is a real recording (audio/real, CC0, see SOURCES.md), cut to one event and laid on its picture frame."""
import os, json, numpy as np
s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'make_audio.py')).read(); __file__ = os.path.abspath(__file__); exec(s[:s.index('# ---- key frames')])
import soundfile as sf; from scipy import signal
HW = json.load(open(os.path.join(HERE, '../hook_tl.json'))); D = HW['duration']; NN = round(D * SR); w_ = lambda x, k=0: round([w for w in HW['words'] if w[0].lower().strip(".,!?':") == x][k][1] * 24)
BR0, BR1 = 11, 17; BONK = w_('landed') + 1; SIT = BONK + 11; EYE = w_('crocodile') + 1; W2 = w_('worse'); SHK = W2 + 9; OFF = w_('it') - 1; TD = OFF + 11; LG = w_('some') + 2; SM = LG + 13; B1, B2, B3 = w_('run') + 14, w_('fifty') + 19, w_('climb') - 1; PL = w_('plan'); SLAP = w_('small') + 1; PR = w_('problem'); HES = w_("he's"); PEEL = w_('fox', 1) + 5; DOWN = PEEL + 9
RAW = {}
def cut(n, a, d, pitch=1.0, lo=None, hi=None, fi=.004, fo=.06, rev=False):
    """One event: file, start, length in seconds (of the recording), pitch factor (2 = octave up and twice as fast)."""
    if n not in RAW: x, q = sf.read(os.path.join(HERE, 'real', n + '.flac')); RAW[n] = (x if x.ndim == 1 else x.mean(1)), q
    x, q = RAW[n]; x = x[int(a * q):int((a + d) * q)]; m = max(8, int(len(x) / q / pitch * SR)); up = signal.resample_poly(x, SR, int(q * pitch)); y = up[:m]
    if lo: y = signal.sosfilt(signal.butter(2, lo, 'hp', fs=SR, output='sos'), y)
    if hi: y = signal.sosfilt(signal.butter(2, hi, 'lp', fs=SR, output='sos'), y)
    t = np.arange(len(y)) / SR; T = len(y) / SR; y = y * np.clip(t / fi, 0, 1) * np.clip((T - t) / fo, 0, 1)
    k = max(1, int(.03 * SR)); e = np.sqrt(np.convolve(y ** 2, np.ones(k) / k, 'same')).max() + 1e-9; y = y / e; return np.tanh(y * .55) / .55 * (y[::-1] / y if False else 1) if not rev else (np.tanh(y * .55) / .55)[::-1]
FX = np.zeros((2, NN + SR * 2)); AM = np.zeros_like(FX)
def P(y, f, db=0, pan=0.0, bus=None):
    """Lay it on frame f; 0 dB = as loud as the voice."""
    b = FX if bus is None else bus; i = int(f / 24 * SR); y = y[-i:] if i < 0 else y; i = max(0, i); g = 10 ** (db / 20); m = min(len(y), b.shape[1] - i); b[0, i:i + m] += y[:m] * g * np.cos((pan + 1) * np.pi / 4) * 1.414; b[1, i:i + m] += y[:m] * g * np.sin((pan + 1) * np.pi / 4) * 1.414
def warble(y, r=7.0, d=.5): t = np.arange(len(y)) / SR; return y * (1 - d * (.5 + .5 * np.sin(TAU * r * t)))
def fall(y, a, b):
    """Pitch slides from a to b."""
    n = len(y); r = np.interp(np.arange(n), (0, n), (a, b)); p = np.cumsum(r); return np.interp(p[p < n - 1], np.arange(n), y)
chomp = lambda p=1.0: [(cut('woodfall', .015, .16, .80 * p), 0, 1), (cut('trap', .56, .30, .72 * p, hi=3500), 0, -3), (cut('padded', 3.03, .25, .7 * p, hi=900), 0, -1)]
def C_(f, db, p=1.0, pan=-.15): [P(y, f + o, db + d, pan) for y, o, d in chomp(p)]
# ---- he falls: wind, scream, leaves
P(cut('swish', 11.0, 1.2, .8, lo=250, fi=.02, fo=.10), 0, -13); P(fall(cut('monkey_scream', .78, 1.0, 1.05, lo=500, fi=.01, fo=.05), 1.12, .92)[:int(.46 * SR)], 0, -5, .1)
P(cut('padded', 3.03, .38, .85), BR0, 0); P(cut('splinter', 8.35, .30, 1.1, lo=300), BR0, -6, -.2); P(cut('toonpunch', 2.40, .30, .95), BR0, -7); P(cut('tinybark', 15.11, .20, 1.15), BR0 + 1, -8, .1); P(cut('wings', 28.9, .46, 1.1, lo=900), BR0, -13, -.3)
P(cut('boing', 2.83, 1.2, .85, fo=.4), BR1 - 1, -5); P(cut('swish', 5.49, .5, 1.1, lo=300), BR1, -12)
P(fall(cut('monkey_scream', .90, 1.7, 1.12, lo=500, fi=.05, fo=.06), 1.25, .80)[:int(.86 * SR)], BR1 + 3, -8, 0); P(cut('swish', 19.5, 1.4, .9, lo=300, fi=.5, fo=.03)[-int(.7 * SR):], BONK - 16.8, -12)
# ---- lands on the nose
P(cut('bodydirt', 5.08, .47, .78), BONK, 4); P(cut('thumps', 3.40, .35, .75, hi=1200), BONK, 3); P(cut('toonpunch', .35, .41, .85), BONK, -3); P(cut('sandbag', 9.30, .7, .8), BONK, -3); P(cut('boing', 4.16, .8, 1.25, fo=.4), BONK + 3, -11)
P(cut('whimper', 3.14, .27, .9), BONK + 7, -9, .1); P(cut('bark_whine', 2.89, .48, .95, lo=400), SIT - 1, -10, .1)
# ---- one eye opens; he sees it
P(cut('creak', .15, .9, .62, fo=.2), EYE - 5, -11, -.25); P(cut('pop', .14, .24, .62), EYE, -2, -.25); P(cut('gator_growl', 4.84, 1.4, .85, fi=.1, fo=.4), EYE + 1, -9, -.25); P(cut('tinybark', 2.69, .23, 1.25), EYE + 10, -5, .15); P(cut('bodyfall', 2.58, .3, 1.2), EYE + 15, -12)
# ---- it stands up, shakes him, throws him
P(cut('gator_growl', .32, 1.9, .92, fi=.08, fo=.5), W2 - 2, -2, -.1); P(cut('sandbag', 6.42, .5, .7), W2 + 7, -4); P(cut('sandbag', 12.48, .18, .7), W2 + 11, -5)
for i in range(5): P(cut('swish', 4.37, .30, 1.15 + .12 * (i % 2), lo=250), SHK - 1 + i * 3.08, -7, .55 * (-1) ** i); P(cut('padded', 6.83, .2, 1.3), SHK + 1 + i * 3.08, -14, .4 * (-1) ** i)
P(warble(cut('monkey_scream', .80, 1.3, 1.18, lo=500, fi=.02, fo=.1)[:int(.60 * SR)], 7.8, .7), SHK, -8); P(cut('swish', 4.37, .36, .8, lo=150), OFF - 2, -2); P(fall(cut('monkey_scream', 1.1, 1.2, 1.15, lo=500, fi=.02, fo=.08), .85, 1.35)[:int(.40 * SR)], OFF, -6)
C_(OFF + 8, 2, .92, 0); P(cut('bodydirt', 1.65, .3, 1.35), TD, -6)
# ---- feet spin on the spot, then the chase
for i in range(9): P(cut('thumps', 9.18, .11, 1.9 + .08 * i, fo=.05), TD + 1 + i * 1.02, -8 + .3 * i, .15)
P(cut('swish', 4.37, .30, 1.5, lo=500), TD + 9.5, -5, .2)
def lands(phase, f0, f1):
    """Every moment a paw comes down: same clock as runstep in beast.py (front .44/.60, back 0/.13)."""
    o = []; g = f0
    while g < f1:
        for q, a in enumerate((.0, .13, .44, .60)):
            if int(phase(g + .05) - a + 9) > int(phase(g) - a + 9): o.append((g + .05, q))
        g += .05
    return o
for f, q in lands(lambda g: .104 * (g - TD) + .10 * min(g - TD, 12), TD + 11, SLAP - 9):          # light quick paws
    if not LG - 4 < f < LG + 7: P(cut('gallop', (8.99, 9.35, 9.80, 9.35)[q], .13, 1.35, hi=5200), f, -15 + (q == 0) * 2, .25)
for f, q in lands(lambda g: .078 * (g - TD), TD + 7, HES): P(cut('sandbag', (6.42, 9.30, 7.73, 12.48)[q], .20, .62, hi=900), f, -4.5 - (q % 2) * 2, -.35)      # heavy slow ones
C_(B1, 1, 1.0); P(cut('tinybark', 8.38, .23, 1.2), B1 + 2, -7, .3); P(cut('gator_growl', 1.6, 1.0, 1.05, fi=.08, fo=.3), B1 + 5, -9, -.3); C_(B2, 1, 1.06); P(cut('tinybark', 15.11, .22, 1.3), B2 + 2, -7, .3)
# ---- over the log, through the log
P(cut('swish', 4.37, .36, 1.1, lo=250), LG - 6, -5, .2); P(cut('bodydirt', 1.65, .3, 1.4), LG + 7, -9, .2)
P(cut('splinter', 17.03, .54, .85), SM, 2, -.1); P(cut('splinter', 8.23, .42, .75), SM, 1, .2); P(cut('barrel', 1.37, .23, .8), SM, 3); P(cut('splinter', 28.02, 1.1, 1.0, lo=500), SM + 3, -9, .3); P(cut('snarl', 2.56, .40, .62), SM + 3, -4, -.3); P(cut('woodfall', .02, .3, 1.1), SM + 14, -9, .5)
P(cut('gator_growl', .9, 1.3, 1.0, fi=.15, fo=.4), PL - 8, -10, -.3); P(cut('pop', .14, .24, 1.5), PL + 13, -5, .1); C_(B3, 1, .97); P(cut('swish', 4.37, .36, 1.3, lo=300), SLAP - 9, -5, .1)
# ---- splat, legs spin on bark, slides, peels off
P(cut('smack', 14.95, .18, .8), SLAP, 3); P(cut('padded', 6.83, .37, .7), SLAP, 2); P(cut('toonpunch', 3.05, .34, .8), SLAP, -2); P(cut('wings', 32.85, .5, 1.0, lo=900), SLAP + 2, -14, .2)
for i in range(11): P(cut('slide', 1.68 + .03 * (i % 3), .13, 1.25 + .1 * (i % 2), lo=700), PR - 2 + i * 1.8, -10, -.1); P(cut('thumps', 14.88, .09, 2.1, fo=.04), PR - 2 + i * 1.8, -13)
C_(PR + 9, 1, 1.03, .1); P(cut('tinybark', 8.38, .23, 1.3), PR + 10, -6, 0); P(cut('swish', 4.37, .30, 1.4, lo=400), PR + 9, -9, 0)
P(fall(cut('stretch', 8.31, 1.3, 1.05, fi=.05, fo=.15), 1.15, .75), HES - 7, -9); P(cut('whimper', 1.85, .13, .8), HES + 3, -10, .1)
P(cut('stretch', 6.56, .24, 1.2), PEEL - 1, -4); P(cut('pop', .14, .24, .95), PEEL + 2, -2); P(cut('bodydirt', 3.10, .45, 1.1), DOWN, 1); P(cut('boing', 5.52, .8, 1.35, fo=.4), DOWN + 1, -10)
P(cut('gator_hiss', 1.5, 1.6, .8, hi=6000, fi=.25, fo=.2), DOWN + 6, -9, .3); P(cut('gator_growl', 1.0, 1.6, .75, fi=.3, fo=.15), DOWN + 8, -3, .2); P(cut('whimper', 5.33, .53, 1.1), DOWN + 16, -5, -.1)
P(np.concatenate([cut('birds', 11.8, 7.2, 1.0, lo=700, fi=.01, fo=.8), cut('birds', 22.0, 6.4, 1.0, lo=700, fi=.6, fo=.05)]), 0, -29, 0, AM)
# ---- a little room, so that all recordings live in the same forest
ir = np.random.default_rng(1).standard_normal((2, int(.35 * SR))) * np.exp(-np.arange(int(.35 * SR)) / SR / .07); ir = signal.sosfilt(signal.butter(1, [300, 4500], 'bp', fs=SR, output='sos'), ir, axis=1); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True)); FX = FX + .16 * np.stack([signal.fftconvolve(FX[c], ir[c])[:FX.shape[1]] for c in (0, 1)])
# ---- music: soft steps after the landing, a running beat for the chase, dead silence at the splat
b = 60 / 172; k = 0; t = (TD + 9) / 24; r = rng(3)
for i, m_ in enumerate((41, 44, 41, 46, 45)): M(pluck(m2f(m_), .7, r, .5), SIT / 24 + i * .19, .30)
while t < (SLAP - 2) / 24:
    M(pluck(m2f((41, 48, 44, 48, 46, 53, 45, 52)[k % 8]), .8, r, .35), t, .40); M(brush(.5, r, .16), t + b / 2, .28)
    if k % 2 == 0: M(brass(m2f((29, 32, 34, 33)[(k // 2) % 4]), .20, .7, r), t, .32)
    t += b; k += 1
v, q = sf.read(os.path.join(HERE, '../voiceA/voice.wav')); v = signal.resample_poly(v, SR, q); v = np.pad(v, (0, max(0, NN - len(v))))[:NN]; env = signal.sosfiltfilt(signal.butter(2, 5, fs=SR, output='sos'), np.abs(v)); env = np.clip(env / (np.percentile(env, 90) + 1e-9), 0, 1)
rms = lambda x: np.sqrt((x ** 2).mean()); vr = np.sqrt((v[env > .3] ** 2).mean()); FX, AM, MX = FX[:, :NN] * vr * .92, AM[:, :NN] * vr, MUS[:, :NN]; MX = MX / rms(MX) * vr * 10 ** (-17 / 20); lim = vr * 3.2; FX = np.tanh(FX / lim) * lim
mix = v * 1.12 + FX * (1 - .42 * env) + AM + MX * (1 - .4 * env); g = 10 ** ((-14.3 - integrated(mix)) / 20); mix = mix * g; mix = np.where(np.abs(mix) > .6, np.sign(mix) * (.6 + .26 * np.tanh((np.abs(mix) - .6) / .26)), mix); sf.write(os.path.join(HERE, 'hook.wav'), mix.T, SR); sf.write(os.path.join(HERE, 'hook_fx.wav'), (FX + AM).T * g, SR); print('LUFS', round(integrated(mix), 2), 'peak', round(float(np.abs(mix).max()), 3))
