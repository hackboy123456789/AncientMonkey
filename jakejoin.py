"""Place the fitted Jake sentences on the approved timeline -> voice/J/voice.wav + voice/J/timeline.json. Missing sentences keep the own voice."""
import json, os, glob, copy, subprocess, numpy as np, soundfile as sf
SR = 24000; T = json.load(open('timeline.json')); y = np.zeros(int(T['duration'] * SR)); os.makedirs('voice/J', exist_ok=True); miss = []
for l in [*T['lines']]:
    fs = sorted(glob.glob(f"voice/segJ/{l['shot']}_*.json"))
    if not fs: miss.append(l['shot']); continue
    ws = []
    for f in fs:
        j = json.load(open(f)); a, _ = sf.read(f[:-5] + '.wav'); s = int(j['at'] * SR); a = a[:len(y) - s]; y[s:s + len(a)] += a; ws += j['words']
    for w, o in zip(l['words'], ws): w[1:] = o[1:]
    for s in T['shots']:
        for m in s['lines']:
            if m['shot'] == l['shot']: m['words'] = l['words']
sf.write('voice/J/raw.wav', y / np.abs(y).max() * .85, SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'voice/J/raw.wav', '-af', 'highpass=f=75,treble=g=5:f=2500,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,alimiter=limit=0.89:level=false', '-ar', str(SR), '-c:a', 'pcm_s16le', 'voice/J/voice.wav'], check=True)
json.dump(T, open('voice/J/timeline.json', 'w'), indent=1); print('still missing:', miss)
