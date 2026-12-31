import sys, os, numpy as np, librosa
for f in sys.argv[1:]:
    o = f[:-4] + '.f0.npy'
    if not os.path.exists(o): y, sr = librosa.load(f, sr=24000); np.save(o, librosa.pyin(y, fmin=65, fmax=420, sr=sr, frame_length=1200, hop_length=240)[0])
