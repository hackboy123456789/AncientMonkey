"""score_H.py <out.json> file ... : words heard (whisper) against the script part, words a minute, melody inside a sentence, how much sentences and their endings differ."""
import sys, json, re, glob, difflib, os, numpy as np, librosa
from faster_whisper import WhisperModel
s = open('perform3.py').read(); exec(s[s.index('S = {'):s.index('A = [(sid')]); L = [r[0] for r in S['open']]; PART = [(0, 5), (5, 10), (10, 18), (18, 23), (23, 26), (26, 30)]; N = lambda t: re.sub(r'[^a-z]', '', t.lower())
m = WhisperModel(glob.glob('/root/.cache/huggingface/hub/models--Systran--faster-whisper-small/snapshots/*/')[0], compute_type='int8', cpu_threads=2); R = json.load(open(sys.argv[1])) if os.path.exists(sys.argv[1]) else {}
for f in sys.argv[2:]:
    if f in R: continue
    a, b = PART[int(os.path.basename(f)[0])]; T = ' '.join(L[a:b]).split(); y, sr = librosa.load(f, sr=24000); y16 = librosa.resample(y, orig_sr=sr, target_sr=16000); g, _ = m.transcribe(np.pad(y16, (3200, 6400)), language='en', word_timestamps=True, beam_size=5, initial_prompt=' '.join(L[a:b]).replace('Miacis', 'Miacis'))
    H = [[x.word.strip(), x.start - .2, x.end - .2] for z in g for x in z.words]; H = [['Fifty' if x[0].startswith('50') else x[0], x[1], x[2]] for x in H]; sm = difflib.SequenceMatcher(None, [N(x[0]) for x in H], [N(x) for x in T], autojunk=False); W = [None] * len(T); bad = []
    for op, i, i2, j, j2 in sm.get_opcodes():
        if op == 'equal':
            for k in range(j2 - j): W[j + k] = [T[j + k], H[i + k][1], H[i + k][2]]
        else:
            t0 = H[i][1] if i < i2 else (H[i - 1][2] if i else 0); t1 = H[i2 - 1][2] if i < i2 else t0 + .1; n = max(1, j2 - j); bad.append(' '.join(x[0] for x in H[i:i2]) + ' <- ' + ' '.join(T[j:j2]))
            for k in range(j2 - j): W[j + k] = [T[j + k], t0 + (t1 - t0) * k / n, t0 + (t1 - t0) * (k + 1) / n]
    q = 12 * np.log2(np.load(f[:-4] + '.f0.npy')); c, se = 0, []
    for k in range(a, b): n = len(L[k].split()); z = q[max(0, int(W[c][1] * 100)):int(W[c + n - 1][2] * 100)]; z = z[~np.isnan(z)]; c += n; se.append([np.median(z), np.percentile(z, 95) - np.percentile(z, 5), z[-6:].mean() - np.median(z)] if len(z) > 15 else [np.nan] * 3)
    se = np.array(se); d = W[-1][2] - W[0][1]; r = R[f] = dict(words=W, bad=bad, len=round(d, 2), wpm=round(len(W) / d * 60), med=round(float(2 ** (np.nanmedian(q) / 12))), inline=round(float(np.nanmean(se[:, 1])), 1), between=round(float(np.nanstd(se[:, 0])), 1), ends=round(float(np.nanstd(se[:, 2])), 1))
    print(f"{f:18s} {r['len']:5.2f}s {r['wpm']} wpm {r['med']} Hz | in {r['inline']} between {r['between']} ends {r['ends']} | {bad}", flush=True)
    json.dump(R, open(sys.argv[1], 'w'))
