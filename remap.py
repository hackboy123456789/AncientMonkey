"""remap.py : preview only. New start (sF sharp, sQ quick) + the rest from the old pictures sB, moved to the new voice clock -> sP/ (links)"""
import os, subprocess, json
E = lambda env, e: json.loads(subprocess.run(['python3', '-c', f"import sys,json;sys.path.insert(0,'blender_t');import tempo;print(json.dumps({e}))"], env={**{k: v for k, v in os.environ.items() if k != 'FOXTL'}, **env}, capture_output=True, text=True, check=True).stdout)
A = E(dict(FOXTL='voiceH/own/tl.json'), '[float(tempo.warp(f)) for f in range(tempo.NF)]'); B = E({}, f'[float(tempo.inv(a)) for a in {A}]'); os.makedirs('sP', exist_ok=True); n = [0, 0, 0]
for x in os.listdir('sP'): os.remove('sP/' + x)
for f, b in enumerate(B):
    for i, p in enumerate((f'sF/v_{f:04d}.jpg' if f < 600 else '', f'sQ/v_{f:04d}.png', f'sB/v_{min(1150, max(0, round(b))):04d}.png')):
        if p and os.path.exists(p): os.symlink(os.path.abspath(p), f'sP/v_{f:04d}.{p[-3:]}'); n[i] += 1; break
print('sharp, quick, old:', n)
