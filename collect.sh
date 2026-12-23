#!/bin/bash
# collect.sh: get all draft clips from the helpers and unpack them into prev/<scene>_<frame>.png ; lists what is missing
cd /home/user/duck1; git fetch -q origin duck-render; git fetch -q --depth 1 --filter=blob:limit=20m origin +pigeon-render:refs/remotes/origin/pigeon-render; python3 - "$@" <<'P'
import re, subprocess as sp, os, sys
s=open('blender/clips.py').read(); c=eval(re.search(r'CL = (\[.*?\n.*?\n.*?\n.*?\n.*?\)\])',s,re.S)[1]); miss=[]; bad=[]; T='/home/user/duck1/out/dec'; os.makedirs(T,exist_ok=True); os.makedirs('prev',exist_ok=True)
for n,shot,a,b in c:
    if n in sys.argv[1:]: continue
    for v in (6,5,4,3):                                                       # newest folder wins
        r=sp.run(['git','show',f'origin/pigeon-render:duckparts{v}/{n}.mp4'],capture_output=True)
        if not r.returncode: break
    if r.returncode: miss.append(n); continue
    open(f'{T}/{n}.mp4','wb').write(r.stdout); d=f'{T}/{n}'; os.makedirs(d,exist_ok=True); [os.remove(f'{d}/{x}') for x in os.listdir(d)]; sp.run(['ffmpeg','-v','error','-y','-i',f'{T}/{n}.mp4','-vsync','0',f'{d}/%04d.png'],check=True)
    F=[f for f in range(a,b) if f%2==0]; got=sorted(os.listdir(d))
    if len(got)!=len(F): bad.append((n,len(got),len(F))); continue
    for f,g in zip(F,got): os.replace(f'{d}/{g}',f'prev/{shot}_{f:04d}.png')
print('MISSING',miss,'BAD',bad)
P
