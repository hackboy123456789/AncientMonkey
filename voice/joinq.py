# joinq.py: puts the picked takes on the locked timeline (every shot start stays) -> voice/Q/voice.wav + voice/Q/timeline.json
# OVER="p3_bones_0=2,..." forces a take. TONE = extra ffmpeg filter for the microphone sound.
import sys, os, re, json, subprocess, numpy as np, soundfile as sf
sys.path.insert(0, 'voice'); from fitcheck import S
SR, GAP, LATE, MAX = 24000, .06, float(os.environ.get('LATE', .30)), 1.16
C = json.load(open('voice/Qpick.json')); T = json.loads(subprocess.run(['git', 'show', '8698d22:timeline.json'], capture_output=True, text=True).stdout); OV = dict(x.split('=') for x in os.environ.get('OVER', '').split(',') if x)
out = np.zeros(int(T['duration'] * SR)); os.makedirs('voice/segQ', exist_ok=True); worst = 0
def words(text, w, n):      # script words with heard times; even split by letters when the count differs
    q = text.split()
    if len(w) == len(q): return [[re.sub(r'[^\w\'-]', '', a), b, min(n, c)] for a, (_, b, c) in zip(q, w)]
    z = np.cumsum([0] + [len(a) + 1.5 for a in q]); z = z / z[-1] * n; return [[re.sub(r'[^\w\'-]', '', a), z[i], z[i + 1]] for i, a in enumerate(q)]
for l, nx in zip(T['lines'], T['lines'][1:] + [None]):
    s = l['shot']; rows = S[s]; o, t = [], l['start']
    for k, r in enumerate(rows): o.append(t); t += sf.info(f'voice/seg/{s}_{k}.wav').duration + r[4]
    if not nx: o[-1] = min(o[-1], T['duration'] - .42 - (C[f'{s}_{len(rows) - 1}'][0][2]))      # last word ends .42 s before the loop
    end = (nx['start'] if nx else T['duration'] - .36) - .05; P = []
    for k in range(len(rows)):
        c = C[f'{s}_{k}']; P.append(next(x for x in c if x[1] == int(OV[f'{s}_{k}'])) if f'{s}_{k}' in OV else c[0])
    for sp in np.arange(1, MAX + .4, .01):
        st, p = [], -9
        for k, c in enumerate(P): st.append(max(o[k], p + GAP)); p = st[-1] + c[2] / sp
        if max(a - b for a, b in zip(st, o)) <= LATE and p <= end: break
    ws = []
    for k, c in enumerate(P):
        f = f'voice/segQ/{s}_{k}.wav'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'voice/Qcut/{s}_{k}_{c[1]}.wav'] + (['-af', f'rubberband=tempo={sp:.3f}:pitchq=quality'] if sp > 1.004 else []) + ['-ar', str(SR), '-c:a', 'pcm_f32le', f], check=True)
        y = sf.read(f)[0]; n = 120; y[:n] *= np.linspace(0, 1, n); y[-4 * n:] *= np.linspace(1, 0, 4 * n); i = int(st[k] * SR); y = y[:len(out) - i]; out[i:i + len(y)] += y
        W_ = words(rows[k][0], c[6], c[2]); W_[-1][2] = max(W_[-1][2], c[2] - .06)      # the last word lasts until the sound ends (caption + mixer)
        ws += [[a, round(st[k] + b / sp, 3), round(st[k] + e / sp, 3)] for a, b, e in W_]
    print(s, 'squeeze %.2f' % sp, 'late', [round(a - b, 2) for a, b in zip(st, o)], 'takes', [c[1] for c in P], '' if len(ws) == len(l['words']) else f"WORDS {len(ws)} vs {len(l['words'])}"); l['words'] = ws; l['speech_end'] = round(p, 3); l['voice'] = 'own_G'
for a, b in zip(T['shots'], T['lines']): a['lines'] = [b]
sf.write('voice/Q/raw.wav', out / np.abs(out).max() * .85, SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'voice/Q/raw.wav', '-af', os.environ.get('TONE', 'highpass=f=80,equalizer=f=350:t=q:w=.9:g=-2,equalizer=f=1700:t=q:w=.8:g=2,treble=g=7:f=3200') + ',acompressor=threshold=-24dB:ratio=3:attack=6:release=90:makeup=3,alimiter=limit=0.89:level=false', '-ar', str(SR), '-c:a', 'pcm_s16le', 'voice/Q/voice.wav'], check=True)
json.dump(T, open('voice/Q/timeline.json', 'w'), indent=1); print('duration', T['duration'])
