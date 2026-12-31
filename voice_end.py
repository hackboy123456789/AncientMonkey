"""voice_end.py <gain dB> : lifts the last two words ('nice rock') so the film does not die away before the loop -> voiceB/fit3/voice_end.wav"""
import soundfile as sf, numpy as np, sys
x, q = sf.read('voiceB/fit3/voice.wav'); g = float(sys.argv[1]); t = np.arange(len(x)) / q
e = 10 ** (np.interp(t, (47.20, 47.45, 47.60, 47.95), (0, g * .5, g, g * 1.4)) / 20); y = x * (e if x.ndim == 1 else e[:, None]); y = np.tanh(y / .95) * .95 if abs(y).max() > .95 else y; sf.write('voiceB/fit3/voice_end.wav', y, q)
r = lambda a: round(float(20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9)), 1); print('last .5 s of the voice', [(r(x[int(a * q):int((a + .1) * q)]), r(y[int(a * q):int((a + .1) * q)])) for a in (47.45, 47.55, 47.65, 47.75, 47.85)])
