# pickq.py <take folder>...: best take per sentence of our designed voice G -> voice/segQ (cut, squeezed to the locked picture timing, word times) + voice/Qpick.json
# NEED="p1_ice_3 ..." FIRST=4 TARGET=151 : only judge extra takes of these sentences (numbered from FIRST) and add them to the list.
# cost: wrong words, pitch away from the middle, length over the room. Sentence starts may slip at most LATE s after the old ones; every shot still starts on its old frame.
import sys, os, re, json, subprocess, difflib, numpy as np, soundfile as sf
sys.path.insert(0, 'voice'); from fitcheck import S, trim; from lines import m as pitch
from concurrent.futures import ProcessPoolExecutor
D, SR, GAP, LATE = sys.argv[1:], 24000, .07, .28; N = [(s, k, r) for s, rows in S.items() for k, r in enumerate(rows) if f'{s}_{k}' in os.environ.get('NEED', f'{s}_{k}').split()]; I0 = int(os.environ.get('FIRST', 0)); nm = lambda t: re.sub(r"[^a-z0-9' ]", '', t.lower().replace('-', ' ')).split()
HARD = {'mosasaur', 'quetzalcoatlus'}
def hz(f):
    try: return pitch(f)
    except Exception: return float('nan')
if __name__ == '__main__':
    os.makedirs('voice/Qcut', exist_ok=True); F = []
    for s, k, r in N:
        for i, d in enumerate(D):
            a, _ = trim(f'{d}/{s}_{k}.wav'); f = f'voice/Qcut/{s}_{k}_{i + I0}.wav'; sf.write(f, a / np.sqrt((a[np.abs(a) > .02] ** 2).mean()) * .12, SR); F.append(f)
    with ProcessPoolExecutor(4) as ex: P = dict(zip(F, ex.map(hz, F)))
    from faster_whisper import WhisperModel
    W = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=4); T = float(os.environ.get('TARGET', np.nanmedian(list(P.values())))); out = {}; old = json.load(open('voice/Qpick.json')) if I0 else {}; out.update(old); print('middle pitch', round(T))
    for s, k, r in N:
        L = sf.info(f'voice/seg/{s}_{k}.wav').duration + r[4] - GAP; C = []
        for i in range(len(D)):
            f = f'voice/Qcut/{s}_{k}_{i + I0}.wav'; a = sf.read(f)[0]; import librosa; w = [x for g in W.transcribe(librosa.resample(np.pad(a, 4800).astype('f4'), orig_sr=SR, target_sr=16000), word_timestamps=True, beam_size=5, initial_prompt='Penguin, mosasaur, Quetzalcoatlus, pole-vaults.')[0] for x in g.words]
            h = nm(' '.join(x.word for x in w)); q = nm(r[0]); wrong = sum(max(b - a_, d_ - c) for t, a_, b, c, d_ in difflib.SequenceMatcher(None, q, h).get_opcodes() if t != 'equal' and not (set(q[a_:b]) & HARD)); n = len(a) / SR
            st = 12 * np.log2(P[f] / T) if P[f] == P[f] else 4; C.append((1.5 * wrong + .45 * abs(st) + 5 * max(0, n / L - 1.02), i + I0, round(n, 2), round(st, 1), wrong, ' '.join(h), [(x.word.strip(), max(0, x.start - .2), max(0, x.end - .2)) for x in w]))
        C += old.get(f'{s}_{k}', []); C.sort(key=lambda c: c[0]); out[f'{s}_{k}'] = C; print(f'{s}_{k} room {L:.2f}', ' '.join(f'[{c[1]}: {c[0]:.1f} len {c[2]} st {c[3]} bad {c[4]}]' for c in C), '|', C[0][5])
    json.dump(out, open('voice/Qpick.json', 'w'), default=float)
