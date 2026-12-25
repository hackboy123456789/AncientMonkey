# lines.py <segdir> ... : middle pitch (Hz) of every sentence, side by side, and how far lines sit from each other
import sys, glob, os, numpy as np, soundfile as sf, librosa
from concurrent.futures import ProcessPoolExecutor
def m(f):
    y, s = sf.read(f); y = librosa.resample(y.astype('f4'), orig_sr=s, target_sr=16000); p = librosa.pyin(y, fmin=70, fmax=400, sr=16000, frame_length=1024, hop_length=320)[0]; e = librosa.feature.rms(y=y, frame_length=1024, hop_length=320)[0][:len(p)]; q = ~np.isnan(p) & (e > np.percentile(e, 35)); return float(np.median(p[q]))
if __name__ == '__main__':
    D = sys.argv[1:]; N = [os.path.basename(f)[:-4] for f in sorted(glob.glob(D[0] + '/*.wav'))]
    with ProcessPoolExecutor(4) as ex: R = np.array(list(ex.map(m, [f'{d}/{n}.wav' for n in N for d in D]))).reshape(len(N), len(D))
    for n, r in zip(N, R): print(f'{n:12s}', ' '.join(f'{x:6.0f}' for x in r))
    for d, c in zip(D, R.T): print(d, 'middle %.0f, spread between lines %.2f st, worst %.1f st' % (np.median(c), np.std(12 * np.log2(c / np.median(c))), np.abs(12 * np.log2(c / c[0])).max()))
