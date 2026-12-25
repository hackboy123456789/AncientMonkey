# tone.py <glob> ... : pitch middle, swing, and buzz (how much voiced sound above 3 kHz is hard-locked to the pitch pulses: a vocoder sign) for voice takes
import sys, glob, numpy as np, soundfile as sf, librosa
for pat in sys.argv[1:]:
    P, R, J = [], [], []
    for f in sorted(glob.glob(pat)):
        y, s = sf.read(f); y = librosa.resample(y.astype('f4'), orig_sr=s, target_sr=16000)
        p, _, _ = librosa.pyin(y, fmin=65, fmax=400, sr=16000, frame_length=1024, hop_length=160); q = ~np.isnan(p); P += list(p[q])
        h = librosa.effects.preemphasis(y); X = np.abs(librosa.stft(h, n_fft=1024, hop_length=160))[:, :len(p)]; X = X[:, q[:X.shape[1]]]
        b = X[190:450] ** 2; R += list(10 * np.log10(np.exp(np.log(b + 1e-9).mean(0)) / (b.mean(0) + 1e-9)))      # spectral flatness 3-7 kHz: near 0 = natural breath, low = comb/buzz
        d = np.diff(np.log2(p)); d = d[~np.isnan(d)]; J += list(np.abs(d) * 1200)
    P = np.array(P); print(f'{pat:26s} pitch {np.median(P):5.1f}  swing {np.std(12*np.log2(P/np.median(P))):.1f} st  flat3-7k {np.median(R):.2f} dB  pitch step {np.mean(J):.1f} cents', flush=True)
