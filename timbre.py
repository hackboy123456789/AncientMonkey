import sys, numpy as np, librosa
M = {}
for f in sys.argv[1:]: y, sr = librosa.load(f, sr=24000); r = librosa.feature.rms(y=y, hop_length=512)[0]; c = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=16, hop_length=512)[1:, :len(r)]; M[f] = c[:, r > r.max() * .15].mean(1)
a = M[sys.argv[1]]; print({f[-14:]: round(float(np.linalg.norm(M[f] - a)), 1) for f in sys.argv[2:]})
