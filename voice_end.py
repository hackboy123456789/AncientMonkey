"""voice_end.py <gain dB> [folder] : evens the voice -> voiceB/fit3/voice_end.wav
1. the last two words ('nice rock') get louder, so the film does not die away before the loop
2. sentence ends that sink under the other words are lifted, 6 dB at most, with soft ramps"""
import soundfile as sf, numpy as np, sys, json
x, q = sf.read((D := (sys.argv + ['voiceB/fit3'])[2] if len(sys.argv) > 2 else 'voiceB/fit3') + '/voice.wav'); g = float(sys.argv[1]); t = np.arange(len(x)) / q; m = x if x.ndim == 1 else x.mean(1); W = json.load(open(D + '/tl.json'))['words']
n = int(.03 * q); lv = lambda y, a, b: 20 * np.log10(max([np.sqrt((y[i:i + n] ** 2).mean()) for i in range(int(a * q), max(int(a * q) + 1, int(b * q) - n), n // 2)]) + 1e-9)
L = [lv(m, w[1], w[2]) for w in W]; med = np.median(L); G = np.zeros(len(x)); done = []
for w, l in zip(W[:-3], L):
    if w[0][-1] in '.,!?' and l < med - 3:
        k = min(6, med - 2.5 - l); G = np.maximum(G, np.interp(t, (w[1] - .06, w[1] + .02, w[2], w[2] + .08), (0, k, k, 0), 0, 0)); done.append((w[0], round(l - med, 1), round(k, 1)))
G += np.interp(t, [len(x) / q - k for k in (.76, .51, .36, .01)], (0, g * .5, g, g * 1.4)); e = 10 ** (G / 20); y = x * (e if x.ndim == 1 else e[:, None]); y = np.tanh(y / .95) * .95 if abs(y).max() > .95 else y; sf.write(D + '/voice_end.wav', y, q); print('lifted', done)
