# more acting mixes for the same throat; prints pitch, swing (st), range. No pitch bending.
import sys, torch, numpy as np, librosa, warnings; warnings.filterwarnings('ignore'); torch.set_num_threads(1)
from kokoro import KPipeline
P = KPipeline(lang_code='a', repo_id='hexgrad/Kokoro-82M'); D = torch.load('voicetest/own_D.pt', weights_only=True); g = lambda n: P.load_voice(n)
pu, fe, mi = g('am_puck'), g('am_fenrir'), g('am_michael'); M = (pu + fe + mi) / 3; x = lambda v, k: M + k * (v - M)
C = dict(mi12=x(mi, 1.2), fe13mi13=(x(fe, 1.3) + x(mi, 1.3)) / 2, fe6mi4x15=x(.6 * fe + .4 * mi, 1.5), fe6mi4x2=x(.6 * fe + .4 * mi, 2.), fe4mi6x15=x(.4 * fe + .6 * mi, 1.5), fe16=x(fe, 1.6))
L = ["This penguin is dressed for first class.", "So he has to become the biggest thing that ever flew.", "Now he's a balloon in a tuxedo.", "Now nobody can afford to marry him.", "and pole-vaults into the sky!", "There's just one thing nobody taught him."]
for i, (k, v) in enumerate(C.items()):
    if i % 3 != int(sys.argv[1]): continue
    V = D.clone(); V[..., 128:] = v[..., 128:]; torch.save(V, f'voicetest/act_{k}.pt'); p = []; s = []
    for t in L:
        a = np.concatenate([np.asarray(r.audio) for r in P(t, voice=V, speed=1.05)]); y = librosa.resample(a, orig_sr=24000, target_sr=16000); f = librosa.pyin(y, fmin=65, fmax=400, sr=16000, frame_length=1024, hop_length=320)[0]; f = f[~np.isnan(f)]; p.append(f); s.append(np.std(12 * np.log2(f / np.median(f))))
    q = np.concatenate(p); print(f'{k:10s} pitch {np.median(q):5.1f} swing {np.std(12*np.log2(q/np.median(q))):.1f}  inside a line {np.mean(s):.1f}  range {12*np.log2(np.percentile(q,95)/np.percentile(q,5)):.1f} st', flush=True)
