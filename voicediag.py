"""voicediag.py file ... : numbers that separate a person from a machine voice"""
import sys, numpy as np, soundfile as sf, librosa
for f in sys.argv[1:]:
    y, sr = librosa.load(f, sr=24000, duration=45); y = y / np.abs(y).max()
    f0, v, p = librosa.pyin(y, fmin=70, fmax=400, sr=sr, frame_length=1200, hop_length=120); q = np.log2(f0) * 12; d1 = np.diff(q); ok = v[1:] & v[:-1]
    sm = np.convolve(np.nan_to_num(q), np.ones(9) / 9, 'same'); run = np.convolve(v.astype(float), np.ones(9), 'same') > 8.5; jit = np.std((q - sm)[run]) * 100
    S = np.abs(librosa.stft(y, n_fft=1024, hop_length=240)); fr = librosa.fft_frequencies(sr=sr, n_fft=1024); E = lambda a, b: 10 * np.log10((S[(fr >= a) & (fr < b)] ** 2).sum() / (S ** 2).sum())
    fl = librosa.feature.spectral_flatness(S=S[(fr > 3000) & (fr < 8000)] + 1e-7)[0]; vv = v[::2][:S.shape[1]]; n = min(len(vv), len(fl)); hf = fl[:n][vv[:n]].mean()
    r = librosa.feature.rms(y=y, frame_length=480, hop_length=240)[0]; db = 20 * np.log10(r + 1e-9); g = np.percentile(db, 3); loud = db[db > db.max() - 30]
    print(f"{f[-34:]:34s} pitch mid {np.nanmedian(f0):4.0f} spread {np.nanpercentile(q,90)-np.nanpercentile(q,10):4.1f}st jitter {jit:4.1f}c | 3-6k {E(3000,6000):5.1f} 6-11k {E(6000,11000):5.1f} dB | air in vowels {hf:.3f} | quietest {g:6.1f} dB loud-spread {loud.std():.1f}")
