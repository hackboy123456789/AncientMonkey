"""finds real in-breaths in a free (public domain) reading: noisy, soft, no pitch, .2-.5 s, right before speech -> voiceH/breath/*.wav"""
import sys, numpy as np, librosa, soundfile as sf
f = sys.argv[1]; y, sr = librosa.load(f, sr=24000); h = 240; r = librosa.feature.rms(y=y, frame_length=480, hop_length=h)[0]; db = 20 * np.log10(r + 1e-9); top = np.percentile(db, 95); f0, v, _ = librosa.pyin(y, fmin=65, fmax=400, sr=sr, frame_length=1200, hop_length=h); fl = librosa.feature.spectral_flatness(y=y, n_fft=1024, hop_length=h)[0]; n = min(map(len, (db, v, fl))); fln = np.percentile(db, 5)
ok = (db[:n] < top - 16) & (db[:n] > max(fln + 6, top - 48)) & ~v[:n]; ok = np.convolve(ok, np.ones(3), 'same') >= 2; i = 0; out = []
while i < n:
    if ok[i]:
        j = i
        while j < n and ok[j]: j += 1
        if 20 <= j - i <= 55 and i > 6 and db[i - 6:i - 1].mean() < top - 40 and db[j:j + 12].max() > top - 14: out.append((round(float(db[i:j].mean() - top), 1), i, j))
        i = j
    i += 1
for k, (d, i, j) in enumerate(out[:12]):
    z = y[(i - 1) * h:j * h].copy(); m = int(.05 * sr); z[:m] *= np.linspace(0, 1, m) ** 2; z[-m:] *= np.linspace(1, 0, m); S = np.abs(librosa.stft(z)); c = float((S.sum(1) * librosa.fft_frequencies(sr=sr)).sum() / S.sum()); print(k, d, 'dB', round(i / 100, 2), round((j - i) / 100, 2), 's centre', round(c)); sf.write(f'voiceH/breath/{k}.wav', z / np.sqrt((z ** 2).mean()) * .02, sr)
