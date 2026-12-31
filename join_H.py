"""join_H.py <name> <take for part 0,1,2,3,4,5> [speed] : our narrator, whole parts in a row, with real breaths and a small quiet room -> voiceH/<name>/voice.wav + tl.json
No treble push (that was the hiss), no dead silence (that was the dead air), pauses are the reader's own (only long ones are cut to .31 s)."""
import sys, os, json, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
SR, FPS, LEAD, name, K, SPEED = 24000, 24, .10, sys.argv[1], sys.argv[2].split(','), float(sys.argv[3]) if len(sys.argv) > 3 else 1.; J = json.load(open('voiceH/s2.json')); out = f'voiceH/{name}'; os.makedirs(out, exist_ok=True); rng = np.random.default_rng(4)
GAP = [.28, .26, .34, .66, .40, .22]; BR = {1: 0, 2: 3, 3: 0, 4: 1, 5: 3}; HOLD = {(3, 'steals'): 0, (3, 'and'): .14}; Y = np.zeros(80 * SR); W = []; t = LEAD                       # GAP after each part; a breath before parts 1-5
fx = lambda a, b, y: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', a, '-f', 'f32le', '-'], input=y.astype('f').tobytes(), capture_output=True, check=True).stdout
for p, k in enumerate(K):
    f = f'voiceH/{k}/{p}.wav'; y, _ = sf.read(f); w = J[f]['words']; a = max(0, w[0][1] - .06); i = np.where(np.abs(y) > .012)[0]; a = max(0, i[0] / SR - .012); b = min(len(y) / SR, i[-1] / SR + .05); seg = [[a, None]]; hold = {}; e = np.convolve(np.abs(y), np.ones(480) / 480, 'same')
    for u, v in zip(w, w[1:]):
        if HOLD.get((p, v[0])): m = np.argmin(e[int((v[1] - .16) * SR):int((v[1] + .03) * SR)]) / SR + v[1] - .16; seg[-1][1] = m; hold[len(seg)] = HOLD[p, v[0]]; seg.append([m, None]); continue
                                                                            # cut only pauses that are too long, in their quiet middle
        q = np.where(e[int(u[2] * SR - .05 * SR):int(v[1] * SR + .05 * SR)] < .006)[0]
        if len(q) > .34 * SR: c0 = (u[2] - .05) + q[0] / SR; c1 = (u[2] - .05) + q[-1] / SR; cut = (c1 - c0) - .31; m = (c0 + c1) / 2; seg[-1][1] = m - cut / 2; seg.append([m + cut / 2, None])
    seg[-1][1] = b; z = np.zeros(0); T = []
    for si, (s0, s1) in enumerate(seg):
        x = y[int(s0 * SR):int(s1 * SR)].copy(); n = 240
        if si in hold: z = np.concatenate([z, np.zeros(int(hold[si] * SR))])
        if len(z): x[:n] *= np.linspace(0, 1, n); z[-n:] *= np.linspace(1, 0, n); T.append((s0, s1, (len(z) - n) / SR)); z = np.concatenate([z[:-n], z[-n:] + x[:n], x[n:]])
        else: T.append((s0, s1, 0.)); z = x
    at = lambda q: next((o + max(0, q - s0) for s0, s1, o in T if q <= s1), len(z) / SR)
    if abs(SPEED - 1) > .005: z = np.frombuffer(fx(f'atempo={SPEED}', 0, z), 'f').astype(float)
    z *= .115 / np.sqrt((z[np.abs(z) > .02] ** 2).mean()); n = int(.04 * SR); z[-n:] *= np.linspace(1, 0, n)
    if p in BR: h, _ = sf.read(f'voiceH/breath/{BR[p]}.wav'); h = h * 10 ** (-3.0 / 20); i0 = int((t - .06) * SR) - len(h); Y[i0:i0 + len(h)] += h
    j = int(t * SR); Y[j:j + len(z)] += z; W += [[x, round(t + at(q) / SPEED, 3), round(t + max(at(q) + .05, at(r)) / SPEED, 3)] for x, q, r in w]; t += len(z) / SR + GAP[p]
for a, b in zip(W, W[1:]): b[1] = max(b[1], a[1] + .04); a[2] = min(a[2], b[1] + .02)
d = round(t * FPS) / FPS; y = Y[:int(d * SR)]; ir = np.zeros(int(.09 * SR)); ir[0] = 1
for dt, g in ((.0043, .10), (.0079, .075), (.0127, .06), (.0191, .045)): ir[int(dt * SR)] += g
tl = rng.normal(0, 1, len(ir)) * np.exp(-np.arange(len(ir)) / (.016 * SR)) * .010; tl = sosfilt(butter(2, [300, 5000], 'band', fs=SR, output='sos'), tl); y = fftconvolve(y, ir + tl)[:len(y)]     # a small soft room
r = sosfilt(butter(1, [90, 2500], 'band', fs=SR, output='sos'), rng.normal(0, 1, len(y))); y += r / np.sqrt((r ** 2).mean()) * 10 ** (-60 / 20) * .6; y /= np.abs(y).max() / .85; sf.write(out + '/raw.wav', y, SR)
open(out + '/x.f32', 'wb').write(fx('highpass=f=70,equalizer=f=200:t=q:w=1:g=1,deesser=i=.25,acompressor=threshold=-20dB:ratio=1.8:attack=15:release=180,alimiter=limit=0.89:level=false', 0, y)); y = np.fromfile(out + '/x.f32', 'f'); os.remove(out + '/x.f32'); sf.write(out + '/voice.wav', y, SR, subtype='PCM_16'); json.dump(dict(duration=d, words=W), open(out + '/tl.json', 'w'), indent=1); print(name, d, 's', len(W), 'words', round(len(W) / d * 60), 'wpm', 'film pictures', round(d * FPS))
