"""Sound of story 3, first 15 seconds -> audio/story3.wav. Every effect is a real recording (audio/real, CC0, see SOURCES.md), cut to one event and laid on its picture frame."""
import os, json, numpy as np
s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'make_audio.py')).read(); __file__ = os.path.abspath(__file__); exec(s[:s.index('# ---- key frames')])
import soundfile as sf; from scipy import signal
HW = json.load(open(os.path.join(HERE, '../story3_tl.json'))); D = 15.0; NN = round(D * SR); w_ = lambda x, k=0, end=0: round([w for w in HW['words'] if w[0].lower().strip(".,!?':") == x][k][1 + end] * 24)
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
T = w_("that's"), w_("that's", 1); HIT = 9; B2 = w_('landed') + 1; SIT = B2 + 20; EYE = w_('the'); GRIN = w_('teeth') - 1; SEE = GRIN + 8; SNK = w_('ago') - 7; UPW = w_('crocodile') - 2; SNAP = w_('safe') + 4; LEAP = w_('up') - 5; SLAP = LEAP + 10; SL0 = w_('climb') - 8; SOFA = w_('sofa'); CLW = w_('claws'); P1, P2 = w_('turn') + 1, w_('hooks'); NOW = w_('now'); SNAP2 = w_('sticks') + 7; TAP = w_('fifty') + 2; BRE = w_('million') + 2; FRZ = w_("that's") - 5; WAV = w_('rock', 2) - 2; BITE = SOFA + 10; HNG = SNAP2 + 9; SO2 = w_('so', 1)
# ---- drops on the rock, bounces, settles
P(cut('swish', 11.08, 1.1, .9, lo=250, fi=.004, fo=.08)[:int(.40 * SR)], 0, -11); P(fall(cut('monkey_scream', 1.03, .8, 1.05, lo=500, fi=.004, fo=.05), 1.10, .90)[:int(.38 * SR)], 0, -5, .1)
P(cut('padded', 3.03, .38, .75), HIT, 2); P(cut('bodydirt', 5.08, .47, .85), HIT, 0); P(cut('toonpunch', .35, .41, .9), HIT, -6); P(cut('boing', 2.83, 1.0, .95, fo=.4), HIT + 1, -6); P(cut('wings', 28.9, .30, 1.2, lo=900), HIT + 1, -15, -.3)
P(cut('padded', 6.83, .37, .8), B2, -2); P(cut('bark_whine', 2.89, .40, 1.05, lo=400), B2 + 2, -11, .1)
for i in range(5): P(cut('swish', 4.37, .14, 1.7, lo=500), B2 + 1 + i * 2.4, -14, .4 * (-1) ** i)
for i in range(3): P(cut('sandbag', 12.48, .16, 1.3, hi=2200), SIT - 6 + i * 3.7, -11, .1)
P(cut('sweet', .3, .5, 1.0), SIT + 2, -60)
# ---- the rock opens an eye, then a mouth full of teeth
P(cut('creak', .15, .9, .62, fo=.2), EYE - 6, -9, -.3); P(cut('pop', .14, .24, .62), HIT + 2, 1, -.3); P(cut('gator_growl', 1.0, .55, 1.25, fi=.02, fo=.25), HIT + 3, -5, -.3); P(cut('sandbag', 9.30, .3, 1.0), HIT + 8, -9, -.4); P(cut('woodfall', .02, .3, 1.0, hi=2200), HIT + 6, -11, -.4); P(cut('pop', .14, .24, .55), EYE, -7, -.3); P(cut('woodfall', .02, .3, .8, hi=1800), EYE + 5, -10, -.4)
P(cut('gator_growl', .32, 1.5, .85, fi=.05, fo=.4), GRIN - 2, 0, -.25); P(cut('sandbag', 9.30, .5, .7), GRIN + 9, -7, .2)
P(cut('tinybark', 2.69, .23, 1.25), SEE + 4, -2, .1); P(cut('swish', 5.49, .4, 1.3, lo=300), SEE + 2, -10); P(cut('padded', 6.83, .2, 1.1), SEE + 10, -9)
P(cut('whimper', 3.14, .27, .95), SEE + 14, -11, .1)
# ---- taps the rock twice; it breathes and lifts him; two big tiptoe steps; it snorts; he waves
for i in (0, 5): P(cut('sandbag', 12.48, .16, 1.1, hi=3000), TAP + i, -2, .1); P(cut('thumps', 14.88, .09, 1.6, fo=.04), TAP + i, -3, .1)
P(cut('gator_hiss', 1.5, .8, .6, hi=3000, fi=.12, fo=.3), BRE - 5, -4, -.1); P(cut('bark_whine', 2.89, .30, 1.35, lo=400), BRE, -6, .1); P(cut('padded', 6.83, .2, 1.0), BRE + 7, -7)
for i in range(2): P(cut('thumps', 14.88, .09, 2.2, fo=.04), SNK + 7 + i * 5, -8, .1 * (-1) ** i); P(cut('creak', .15, .3, 1.3, fo=.1), SNK + 5 + i * 5, -15, .1)
P(cut('gator_hiss', 1.5, .45, 1.5, lo=300, fi=.01, fo=.2), FRZ - 1, -2, -.3); P(cut('tinybark', 8.38, .15, 1.5), FRZ + 2, -9, .1)
for i in range(4): P(cut('swish', 5.49, .14, 1.8, lo=600), WAV + i * 3.6, -13, .2)
P(cut('sweet', .3, .5, 1.0), WAV + 1, -60); P(cut('gator_growl', 1.0, .7, 1.1, fi=.05, fo=.3), WAV + 9, -7, -.3); P(cut('whimper', 5.33, .4, 1.1), WAV + 13, -8, .1)
# ---- the rock stands up
P(cut('gator_growl', 4.84, 1.6, .75, fi=.1, fo=.5), UPW - 2, 0, 0); P(cut('barrel', 1.37, .23, .55), UPW + 5, -2)
for i in range(8): P(cut('sandbag', (6.42, 9.30, 7.73, 12.48)[i % 4], .25, .8 + .07 * i, hi=2500), UPW + 9 + i * 1.7, -6 - .4 * i, .5 * (-1) ** i)
P(fall(cut('monkey_scream', .80, 1.1, 1.15, lo=500, fi=.03, fo=.08), .85, 1.25)[:int(.5 * SR)], UPW + 3, -9, .1)
P(cut('swish', 4.37, .36, .9, lo=150), SNAP - 4, -4, -.2); C_(SNAP, 2, .95, 0); P(cut('tinybark', 8.38, .23, 1.2), SNAP + 1, -5, .2)
# ---- leap, splat, slides like a sofa
P(cut('swish', 4.37, .36, 1.1, lo=250), LEAP, -3); P(fall(cut('monkey_scream', 1.1, 1.2, 1.15, lo=500, fi=.02, fo=.05), .95, 1.3)[:int(.36 * SR)], LEAP, -7)
P(cut('smack', 14.95, .18, .8), SLAP, 3); P(cut('padded', 6.83, .37, .7), SLAP, 2); P(cut('toonpunch', 3.05, .34, .8), SLAP, -3); P(cut('wings', 32.85, .5, 1.0, lo=900), SLAP + 2, -14, .2)
for i in range(3): P(cut('sandbag', (6.42, 9.30)[i % 2], .22, .62, hi=900), LEAP + 9 + i * 7, -8, .4)
for a, b_, g in ((SL0, SL0 + 6, 0), (SOFA - 6, SOFA, 1), (SO2, SO2 + 5, 0)):                      # three slips, each with its squeak and a stop
    P(fall(cut('stretch', 8.31, .45, 1.0, fi=.02, fo=.08), 1.15, .80), a, -5 + g)
    for i in range(3): P(cut('slide', 1.68 + .03 * i, .13, 1.2 + .1 * (i % 2), lo=700), a + i * 2.2, -8 + g, -.1)
    P(cut('padded', 6.83, .2, .9), b_, -5)
P(cut('gator_growl', 1.0, .7, .8, fi=.15, fo=.1), BITE - 16, -9, .4); P(cut('swish', 4.37, .30, 1.0, lo=150), BITE - 4, -6, .3); C_(BITE, 2, .90, .2); P(cut('tinybark', 2.69, .23, 1.35), BITE + 1, -2, -.1)
# ---- hooks: one small pop, one big one
P(cut('pop', .14, .24, 1.25), P1, 0, -.1); P(cut('trap', .56, .20, 1.9, lo=700), P1, -9, -.1); P(cut('pop', .14, .24, .85), P2, 3, -.1); P(cut('trap', .56, .30, 1.5, lo=500), P2, -5, -.1); P(cut('splinter', 8.35, .30, 1.2, lo=300), P2 + 1, -7, -.2); P(cut('tinybark', 15.11, .20, 1.15), P2 + 4, -7, .1)
for t_ in (NOW + 3, NOW + 5.5, NOW + 9, NOW + 11.5): P(cut('splinter', 8.35 + .01 * (t_ % 5), .09, 1.5, lo=500), t_, -7, -.15); P(cut('thumps', 14.88, .09, 1.9, fo=.04), t_, -9, -.15)
P(cut('swish', 4.37, .30, 1.4, lo=300), SNAP2 - 1, -6, -.1); P(cut('tinybark', 8.38, .2, 1.3), SNAP2 + 1, -5, -.1); P(cut('splinter', 8.35, .25, 1.2, lo=300), SNAP2 + 6, -3, -.2); P(cut('creak', .15, .6, 1.2, fo=.2), HNG + 2, -11, -.2); P(cut('toonpunch', 3.05, .2, 1.4), HNG + 11, -14, -.1)
P(cut('swish', 4.37, .36, .9, lo=150), SNAP2 - 4, -5, .3); C_(SNAP2, 2, .93, .25); P(cut('gator_growl', 1.6, 1.0, .9, fi=.1, fo=.4), SNAP2 + 10, -8, .3)
P(np.concatenate([cut('birds', 11.8, 7.2, 1.0, lo=700, fi=.01, fo=.8), cut('birds', 22.0, 6.4, 1.0, lo=700, fi=.6, fo=.05), cut('birds', 11.8, 2.0, 1.0, lo=700, fi=.3, fo=.05)]), 0, -27, 0, AM)
# ---- a little room, so that all recordings live in the same forest
ir = np.random.default_rng(1).standard_normal((2, int(.35 * SR))) * np.exp(-np.arange(int(.35 * SR)) / SR / .07); ir = signal.sosfilt(signal.butter(1, [300, 4500], 'bp', fs=SR, output='sos'), ir, axis=1); ir /= np.sqrt((ir ** 2).sum(1, keepdims=True)); FX = FX + .16 * np.stack([signal.fftconvolve(FX[c], ir[c])[:FX.shape[1]] for c in (0, 1)])
# ---- music: small sneaky plucks; it stops when the teeth come, when the rock stands up and at the splat
r = rng(3); q8 = 60 / 124 / 2; TU = (41, None, 48, None, 44, 48, 41, None, 39, None, 46, None, 43, 46, 39, None)
def sneak(f0, f1, g=1.0, k=0):
    t = f0 / 24
    while t < f1 / 24:
        m_ = TU[k % 16]
        if m_: M(pluck(m2f(m_), .6, r, .4), t, .40 * g)
        if k % 4 == 2: M(brush(.4, r, .12), t, .22 * g)
        t += q8; k += 1
sneak(B2 + 2, GRIN - 2); sneak(SNK, UPW - 6, .9); sneak(UPW + 14, LEAP - 2, 1.1, 8); sneak(SL0, CLW, .8); sneak(NOW - 2, D * 24, 1.2)
for i, m_ in enumerate((41, 48, 53)): M(brass(m2f(m_ - 12), .35, .7, r), (P2 + i * 2.2) / 24, .30)
v, q = sf.read(os.path.join(HERE, '..', os.environ.get('FOXVOICE', 'voice4/voice.wav'))); v = signal.resample_poly(v, SR, q); v = np.pad(v, (0, max(0, NN - len(v))))[:NN]; env = signal.sosfiltfilt(signal.butter(2, 5, fs=SR, output='sos'), np.abs(v)); env = np.clip(env / (np.percentile(env, 90) + 1e-9), 0, 1)
from scipy.ndimage import minimum_filter1d, uniform_filter1d
def softlim(m, top=.80):                                                                    # turns loud spots down for a moment; never bends the wave (bent peaks sound like a robot)
    g = np.minimum(1, top / np.maximum(1e-9, np.abs(m).max(0))); w = int(.010 * SR); g = minimum_filter1d(g, 2 * w + 1); return m * uniform_filter1d(uniform_filter1d(g, w), w)
rms = lambda x: np.sqrt((x ** 2).mean()); vr = np.sqrt((v[env > .3] ** 2).mean()); FX, AM, MX = FX[:, :NN] * vr * .92, AM[:, :NN] * vr, MUS[:, :NN]; MX = MX / rms(MX) * vr * 10 ** (-17 / 20); lim = vr * 3.2; FX = np.tanh(FX / lim) * lim
mix = v * 1.12 + FX * (1 - .74 * env) + AM + MX * (1 - .5 * env); g = 10 ** ((-14.3 - integrated(mix)) / 20); mix = mix * g; mix = softlim(mix); sf.write(os.path.join(HERE, 'story3.wav'), mix.T, SR); sf.write(os.path.join(HERE, 'story3_fx.wav'), (FX + AM).T * g, SR); print('LUFS', round(integrated(mix), 2), 'peak', round(float(np.abs(mix).max()), 3))
