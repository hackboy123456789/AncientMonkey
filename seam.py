# seam.py [wav]: loudness of the first and last .4 s (loop jump)
import sys, numpy as np, soundfile as sf
a, r = sf.read(sys.argv[1] if len(sys.argv) > 1 else 'audio/mix.wav'); n = int(.4 * r); d = lambda x: 10 * np.log10((x ** 2).mean() + 1e-12); s, e = d(a[:n]), d(a[-n:]); print('start %.1f end %.1f step %.1f dB' % (s, e, s - e))
