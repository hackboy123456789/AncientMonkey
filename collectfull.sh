#!/bin/bash
# collectfull.sh: final clips from the helpers (duckfull1/2/4) and from here (parts/full) -> full/<scene>_<frame>.png ; lists what is missing
cd /home/user/duck1; git fetch -q --depth 1 --filter=blob:limit=60m origin +pigeon-render:refs/remotes/origin/pigeon-render; python3 - <<'P'
import re, subprocess as sp, os
s=open('blender/clips.py').read(); c=eval(re.search(r'CL = (\[.*?\n.*?\n.*?\n.*?\n.*?\)\])',s,re.S)[1]); miss=[]; bad=[]; T='out/decfull'; os.makedirs(T,exist_ok=True); os.makedirs('full',exist_ok=True)
for n,shot,a,b in c:
    if all(os.path.exists(f'full/{shot}_{f:04d}.png') for f in range(a,b)): continue
    p=f'parts/full/{n}.mp4'; d=open(p,'rb').read() if os.path.exists(p) else None
    for v in (1,2,4):
        if d: break
        r=sp.run(['git','show',f'origin/pigeon-render:duckfull{v}/{n}.mp4'],capture_output=True); d=r.stdout if not r.returncode else None
    if not d: miss.append(n); continue
    open(f'{T}/{n}.mp4','wb').write(d); [os.remove(f'{T}/{x}') for x in os.listdir(T) if x.endswith('.png')]; sp.run(['ffmpeg','-v','error','-y','-i',f'{T}/{n}.mp4','-vsync','0',f'{T}/%04d.png'],check=True)
    got=sorted(x for x in os.listdir(T) if x.endswith('.png'))
    if len(got)!=b-a: bad.append((n,len(got),b-a)); continue
    for f,g in zip(range(a,b),got): os.replace(f'{T}/{g}',f'full/{shot}_{f:04d}.png')
print('MISSING',miss,'BAD',bad)
P
