"""Cut a stock-voice take into sentences and fit each to the approved length, so shots stay in time.
usage: jake.py <take.mp3> <shot,shot>   -> voice/segJ/<shot>_<k>.wav + .json"""
import sys, os, re, json, subprocess, numpy as np, soundfile as sf
from faster_whisper import WhisperModel
SR = 24000; take, shots = sys.argv[1], sys.argv[2].split(','); os.makedirs('voice/segJ', exist_ok=True)
raw = lambda sr, af='anull', src=take: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-af', af, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True).stdout, 'f4')
a = raw(SR); L = np.abs(a).max()
W = [w for s in WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=2).transcribe(raw(16000), word_timestamps=True)[0] for w in s.words]
S = [(sid, k, json.load(open(f'voice/seg/{sid}_{k}.json'))) for sid in shots for k in range(9) if os.path.exists(f'voice/seg/{sid}_{k}.json')]
n = [len(j['words']) for *_, j in S]; print('words heard', len(W), 'wanted', sum(n)); assert len(W) == sum(n), [w.word for w in W]
env = np.convolve(np.abs(a), np.ones(480) / 480, 'same'); i = 0; cuts = [0]
for c in n[:-1]:
    i += c; lo, hi = int((W[i - 1].end - .12) * SR), int((W[i].start + .12) * SR); cuts.append(lo + int(np.argmin(env[lo:hi])))
cuts.append(len(a)); i = 0; J = '/tmp/claude-0/s/066324154002/scratchpad/j.wav'
src = open('perform.py').read(); P = eval(src[src.index('S = {') + 4:src.index('\n}', src.index('S = {')) + 2]); TL = {l['shot']: l for l in json.load(open('timeline.json'))['lines']}
LO, HI, GAP = .90, 1.20, .07      # speech speed stays natural; sentences may slide inside their shot
for sid in shots:
    q = []; t = TL[sid]['start']
    for (z, k, j), s, e, c in zip(S, cuts, cuts[1:], n):
        if z != sid: continue
        x = a[s:e]; v = np.where(env[s:e] > .02 * L)[0]; s0, s1 = max(0, v[0] - 200), min(len(x), v[-1] + 900); d = sf.info(f'voice/seg/{sid}_{k}.wav').duration
        q.append(dict(k=k, j=j, x=x[s0:s1], own=(s1 - s0) / SR, d=d, at=t, off=(s + s0) / SR, W=W[i:i + c], r=float(np.clip((s1 - s0) / SR / d, LO, HI)))); i += c; t += d + P[sid][k][4]
    end = TL[sid]['end'] - .10; st = [z['at'] for z in q]; ln = [z['own'] / z['r'] for z in q]
    if sum(ln) + GAP * (len(q) - 1) > end - q[0]['at']: f = sum(ln) / (end - q[0]['at'] - GAP * (len(q) - 1)); ln = [z / f for z in ln]; [z.update(r=z['r'] * f) for z in q]
    for _ in range(200):          # push neighbours apart, half each
        for m in range(len(q) - 1):
            o = st[m] + ln[m] + GAP - st[m + 1]
            if o > 0: st[m] -= o / 2; st[m + 1] += o / 2
        st[0] = max(st[0], q[0]['at']); st[-1] = min(st[-1], end - ln[-1])
    for m in range(1, len(q)): st[m] = max(st[m], st[m - 1] + ln[m - 1] + .03)
    for z, t0, l in zip(q, st, ln):
        sf.write(J, z['x'], SR); y = raw(SR, f"rubberband=tempo={z['r']:.5f}:formant=preserved:pitchq=quality", J) if abs(z['r'] - 1) > .01 else z['x']
        y = y.astype(float); y[-240:] *= np.linspace(1, 0, 240); y *= .12 / np.sqrt((y[np.abs(y) > .02] ** 2).mean()); sf.write(f"voice/segJ/{sid}_{z['k']}.wav", y, SR, subtype='FLOAT')
        json.dump(dict(text=z['j']['text'], at=t0, words=[[o[0], *[round(float(np.clip((b - z['off']) / z['r'], 0, l)) + t0, 3) for b in (w.start, w.end)]] for o, w in zip(z['j']['words'], z['W'])]), open(f"voice/segJ/{sid}_{z['k']}.json", 'w'))
        print(sid, z['k'], 'speed x%.2f' % z['r'], 'moved %+.2f s' % (t0 - z['at']))
