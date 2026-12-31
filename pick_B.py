"""pick_B.py <folder> ... : for every take of every line: words right? (whisper), length against the old voice, middle pitch, pitch spread, loudness of the end. Writes voiceB/table.json with word times."""
import sys, os, json, glob, re, numpy as np, soundfile as sf, librosa
from faster_whisper import WhisperModel
s = open('perform3.py').read(); exec(s[s.index('S = {'):s.index('A = [(sid')]); L = [r[0] for r in S['open']]
m = WhisperModel(glob.glob('/root/.cache/huggingface/hub/models--Systran--faster-whisper-small/snapshots/*/')[0], compute_type='int8', cpu_threads=2); T = json.load(open('voiceB/table.json')) if os.path.exists('voiceB/table.json') else {}
N = lambda t: re.sub(r"[^a-z0-9 ]", '', t.lower().replace('-', ' ')).split()
for d in sys.argv[1:]:
    for k in range(len(L)):
        p = f'voiceB/{d}/{k}.wav'
        if not os.path.exists(p) or f'{d}/{k}' in T: continue
        y, sr = sf.read(p); y16 = librosa.resample(y, orig_sr=sr, target_sr=16000).astype('f'); f, v, _ = librosa.pyin(y.astype('f'), fmin=70, fmax=420, sr=sr, frame_length=1024); q = f[v & ~np.isnan(f)]
        g, _ = m.transcribe(np.pad(y16, (3200, 6400)), language='en', word_timestamps=True, beam_size=5, initial_prompt='A funny story about a fox, a crocodile, a branch, hooks, a squirrel and a Miacis.'); w = [[x.word.strip(), round(x.start - .2, 2), round(x.end - .2, 2)] for z in g for x in z.words]
        i = np.where(np.abs(y) > .015)[0]; ln = (i[-1] - i[0]) / sr if len(i) else 0; old = json.load(open(f'voice4/seg/{k}.json'))['len']; heard = ' '.join(x[0] for x in w); ok = N(re.sub(r'\b50\b', 'fifty', heard)) == N(L[k])
        T[f'{d}/{k}'] = dict(ok=ok, heard=heard, len=round(ln, 2), old=round(old, 2), a=i[0] / sr if len(i) else 0, med=round(float(np.median(q)), 1) if len(q) else 0, p10=round(float(np.percentile(q, 10)), 1) if len(q) else 0, p90=round(float(np.percentile(q, 90)), 1) if len(q) else 0, words=w)
        r = T[f'{d}/{k}']; print(d, k, 'OK ' if ok else 'BAD', r['len'], '/', r['old'], 'pitch', r['p10'], r['med'], r['p90'], '' if ok else heard, flush=True)
json.dump(T, open('voiceB/table.json', 'w'))
