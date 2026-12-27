# pj.py <take folder>... : picks the best take per sentence (wrong words, pitch near 150 Hz) and joins them with the pauses of perform.py
# -> voice/voice.wav + timeline.json. OVER="h1_ball_0=2,..." forces a take. Shots start on whole frames (24 fps).
import os; os.environ.setdefault('NUMBA_CACHE_DIR', '/tmp/claude-0/s/066324154002/scratchpad/sk/nc1'); os.environ.setdefault('HF_HUB_OFFLINE', '1')
import sys, os, re, json, subprocess, difflib, numpy as np, soundfile as sf
sys.path.insert(0, 'voice'); from fitcheck import S, trim; from lines import m as pitch
from concurrent.futures import ProcessPoolExecutor
D, SR, LEAD, TAIL, TG = sys.argv[1:], 24000, .22, .30, 150.0; N = [(s, k, r) for s, v in S.items() for k, r in enumerate(v)]; nm = lambda t: re.sub(r"[^a-z0-9' ]", '', t.lower().replace('-', ' ')).split(); OV = dict(x.split('=') for x in os.environ.get('OVER', '').split(',') if x)
def hz(f):
    try: return pitch(f)
    except Exception: return float('nan')
def words(text, w, n):
    q = text.split()
    if len(w) == len(q): return [[re.sub(r'[^\w\'-]', '', a), b, min(n, c)] for a, (_, b, c) in zip(q, w)]
    z = np.cumsum([0] + [len(a) + 1.5 for a in q]); z = z / z[-1] * n; return [[re.sub(r'[^\w\'-]', '', a), z[i], z[i + 1]] for i, a in enumerate(q)]
if __name__ == '__main__':
    os.makedirs('voice/cut', exist_ok=True); F = []
    for s, k, r in N:
        for d in D: a, _ = trim(f'{d}/{s}_{k}.wav'); f = f'voice/cut/{s}_{k}_{os.path.basename(d)}.wav'; sf.write(f, a / np.sqrt((a[np.abs(a) > .02] ** 2).mean()) * .12, SR); F.append(f)
    with ProcessPoolExecutor(4) as ex: P = dict(zip(F, ex.map(hz, F)))
    from faster_whisper import WhisperModel; import librosa
    cp = 'voice/heard.json'; H = json.load(open(cp)) if os.path.exists(cp) else {}; W = None; X = {}
    for s, k, r in N:
        C = []
        for d in D:
            b = os.path.basename(d); f = f'voice/cut/{s}_{k}_{b}.wav'; a = sf.read(f)[0]; n = len(a) / SR; key = f'{f}|{r[0]}|{n:.3f}'
            if key not in H: W = W or WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=3); H[key] = [(x.word.strip(), max(0, x.start - .2), max(0, x.end - .2)) for g in W.transcribe(librosa.resample(np.pad(a, 4800).astype('f4'), orig_sr=SR, target_sr=16000), word_timestamps=True, beam_size=5, initial_prompt='Fox, crocodile, Miacis.')[0] for x in g.words]
            w = H[key]; h, q = nm(' '.join(x[0] for x in w)), nm(r[0]); bad = sum(max(b_ - a_, d_ - c_) for t, a_, b_, c_, d_ in difflib.SequenceMatcher(None, q, h).get_opcodes() if t != 'equal'); st = 12 * np.log2(P[f] / TG) if P[f] == P[f] else 4; C.append((1.5 * bad + .45 * abs(st) + .6 * abs(n - len(r[0]) / 13.4), b, n, st, bad, ' '.join(h), w, f))
        C.sort(key=lambda c: c[0]); X[s, k] = C; print(f'{s}_{k}', ' '.join(f'[{c[1]}: {c[0]:.1f} len {c[2]:.2f} st {c[3]:+.1f} bad {c[4]}]' for c in C), '|', C[0][5])
    json.dump(H, open(cp, 'w')); L, Sh, t, seg = [], [], LEAD, []
    for i, (s, v) in enumerate(S.items()):
        t = round(t * 24) / 24 if i else t; st = t; ws = []
        for k, r in enumerate(v):
            C = X[s, k]; c = next(x for x in C if x[1] == OV[f'{s}_{k}']) if f'{s}_{k}' in OV else C[0]; seg.append((t, c[7])); W_ = words(r[0], c[6], c[2]); W_[-1][2] = max(W_[-1][2], c[2] - .06); ws += [[a, round(t + b, 3), round(t + e, 3)] for a, b, e in W_]; end = t + c[2]; t = end + r[4]
        L.append(dict(i=i, shot=s, voice='own_G', text=' '.join(r[0] for r in v), start=round(st, 3), speech_end=round(end, 3), end=round(t, 3), words=ws))
    T = np.ceil((end + TAIL) * 24) / 24; out = np.zeros(int(round(T * SR)))
    for a, f in seg: y = sf.read(f)[0]; n = 120; y[:n] *= np.linspace(0, 1, n); y[-4 * n:] *= np.linspace(1, 0, 4 * n); i = int(a * SR); y = y[:len(out) - i]; out[i:i + len(y)] += y
    b = [0] + [round((L[i]['start'] - .12) * 24) / 24 for i in range(1, len(L))] + [T]; Sh = [dict(id=l['shot'], start=round(b[i], 4), end=round(b[i + 1], 4), lines=[l]) for i, l in enumerate(L)]
    sf.write('voice/raw.wav', out / np.abs(out).max() * .85, SR); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'voice/raw.wav', '-af', 'highpass=f=80,equalizer=f=350:t=q:w=.9:g=-2,equalizer=f=1700:t=q:w=.8:g=2,treble=g=7:f=3200,acompressor=threshold=-24dB:ratio=3:attack=6:release=90:makeup=3,alimiter=limit=0.89:level=false', '-ar', str(SR), '-c:a', 'pcm_s16le', 'voice/voice.wav'], check=True)
    json.dump(dict(duration=round(T, 4), sr=SR, lines=L, shots=Sh), open('timeline.json', 'w'), indent=1); print('duration', T, 'frames', T * 24, 'pitch', round(np.nanmedian([P[f] for _, f in seg])), [(s['id'], round(s['start'] * 24), round(s['end'] * 24)) for s in Sh])
