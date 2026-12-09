"""Kokoro narration with per-line speed and '...' suspense pauses -> voice/voice.wav + timeline.json"""
import json, re, sys, os
import numpy as np, soundfile as sf
from kokoro import KPipeline

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lines import LINES

VOICE = os.environ.get('VOICE', 'am_fenrir')
SR = 24000
FPS = 24
LEAD = 0.5
SUSPENSE = 0.42   # gap for '...'
p = KPipeline(lang_code='a', repo_id='hexgrad/Kokoro-82M')


def tts(text, speed):
    aud = [a.numpy() if hasattr(a, 'numpy') else a for _, _, a in p(text, voice=VOICE, speed=speed)]
    a = np.concatenate(aud).astype(np.float32)
    # trim silence
    thr = 0.01
    idx = np.where(np.abs(a) > thr)[0]
    if len(idx):
        a = a[max(idx[0] - 240, 0): idx[-1] + 480]
    return a


out = [np.zeros(int(LEAD * SR), np.float32)]
t = LEAD
lines, shots = [], []
for i, (sid, text, speed, pause) in enumerate(LINES):
    parts = [s.strip() for s in re.split(r'\.\.\.', text) if s.strip()]
    start = t
    for j, part in enumerate(parts):
        # keep trailing punctuation natural: add '...' -> ',' feel by ending clip with period-less text
        seg = tts(part if j == len(parts) - 1 else part + ',', speed)
        out.append(seg)
        t += len(seg) / SR
        if j < len(parts) - 1:
            out.append(np.zeros(int(SUSPENSE * SR), np.float32))
            t += SUSPENSE
    speech_end = t
    out.append(np.zeros(int(pause * SR), np.float32))
    t += pause
    lines.append(dict(i=i, shot=sid, text=text, start=round(start, 3), speech_end=round(speech_end, 3), end=round(t, 3)))
    print(f'{sid:14s} {start:7.2f} {speech_end - start:5.2f}s  x{speed}')

wav = np.concatenate(out)
# normalize peak
wav = wav / max(1e-6, np.abs(wav).max()) * 0.89
os.makedirs('voice', exist_ok=True)
sf.write('voice/voice.wav', wav, SR)
dur = len(wav) / SR
# shots: each shot spans from its first line start (first shot from 0) to next shot start
order = []
for l in lines:
    if not order or order[-1] != l['shot']:
        order.append(l['shot'])
for k, sid in enumerate(order):
    ls = [l for l in lines if l['shot'] == sid]
    s = 0.0 if k == 0 else ls[0]['start'] - 0.15
    shots.append(dict(id=sid, start=s, lines=ls))
for k in range(len(shots)):
    shots[k]['end'] = shots[k + 1]['start'] if k + 1 < len(shots) else dur
# snap to frames
for s in shots:
    s['start'] = round(round(s['start'] * FPS) / FPS, 4)
    s['end'] = round(round(s['end'] * FPS) / FPS, 4)
json.dump(dict(duration=dur, sr=SR, lines=lines, shots=shots), open('timeline.json', 'w'), indent=1)
print('duration', round(dur, 2), 'shots', len(shots))
