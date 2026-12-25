# tries: throat half of our mix + the acting half of other free voices (pushed a bit); no pitch bending. Measures pitch and swing.
import sys, os, torch, numpy as np, soundfile as sf, librosa, warnings; warnings.filterwarnings('ignore'); torch.set_num_threads(2)
from kokoro import KPipeline
P = KPipeline(lang_code='a', repo_id='hexgrad/Kokoro-82M'); D = torch.load('voicetest/own_D.pt'); g = lambda n: P.load_voice(n)
pu, fe, mi = g('am_puck'), g('am_fenrir'), g('am_michael'); M = (pu + fe + mi) / 3
C = dict(own=D, puck=pu, fenrir=fe, michael=mi, own13=M + 1.35 * (D - M), puck13=M + 1.4 * (pu - M), fen13=M + 1.4 * (fe - M))
L = ["This penguin is dressed for first class.", "So he has to become the biggest thing that ever flew.", "Now he's a balloon in a tuxedo.", "Now nobody can afford to marry him.", "and pole-vaults into the sky!", "There's just one thing nobody taught him."]
n = int(sys.argv[1])
for i, (k, v) in enumerate(C.items()):
    if i % 2 != n: continue
    V = D.clone(); V[..., 128:] = v[..., 128:]; torch.save(V, f'voicetest/act_{k}.pt'); p = []; j = []
    for t in L:
        a = np.concatenate([np.asarray(r.audio) for r in P(t, voice=V, speed=1.05)]); y = librosa.resample(a, orig_sr=24000, target_sr=16000); f = librosa.pyin(y, fmin=65, fmax=400, sr=16000, frame_length=1024, hop_length=320)[0]; p.append(f[~np.isnan(f)])
    q = np.concatenate(p); print(f'{k:8s} pitch {np.median(q):5.1f} swing {np.std(12*np.log2(q/np.median(q))):.1f}  range {12*np.log2(np.percentile(q,95)/np.percentile(q,5)):.1f} st', flush=True)
