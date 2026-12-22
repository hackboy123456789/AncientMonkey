#!/bin/bash
# collect.sh: get all draft clips from the helpers and unpack them into prev/<scene>_<frame>.png ; lists what is missing
cd /home/user/duck1; git fetch -q origin duck-render; git fetch -q --depth 1 --filter=blob:limit=20m origin +pigeon-render:refs/remotes/origin/pigeon-render; python3 - "$@" <<'P'
import re, subprocess as sp, os, sys
s=open('blender/clips.py').read(); c=eval(re.search(r'CL = (\[.*?\n.*?\n.*?\n.*?\n.*?\)\])',s,re.S)[1]); miss=[]; bad=[]; LOCAL='d2a d3b d7b d9a d9b d9c d8a d3e'.split(); REDO='d6c d7d d7c d4c d7e d9c d8a d3e d2c d3c d4b'.split(); T='/home/user/duck1/out/dec'; os.makedirs(T,exist_ok=True); os.makedirs('prev',exist_ok=True)
for n,shot,a,b in c:
    if n in sys.argv[1:] or n in LOCAL: continue
    r=sp.run(['git','show',f'origin/pigeon-render:duckparts2/{n}.mp4'],capture_output=True)
    if r.returncode and n in REDO: miss.append(n); continue
    if r.returncode: r=sp.run(['git','show',f'origin/duck-render:parts/draft/{n}.mp4'],capture_output=True)
    if r.returncode: r=sp.run(['git','show',f'origin/pigeon-render:duckparts/{n}.mp4'],capture_output=True)       # helpers may only push to their own branch
    if r.returncode: miss.append(n); continue
    open(f'{T}/{n}.mp4','wb').write(r.stdout); d=f'{T}/{n}'; os.makedirs(d,exist_ok=True); [os.remove(f'{d}/{x}') for x in os.listdir(d)]; sp.run(['ffmpeg','-v','error','-y','-i',f'{T}/{n}.mp4','-vsync','0',f'{d}/%04d.png'],check=True)
    F=[f for f in range(a,b) if f%2==0]; got=sorted(os.listdir(d))
    if len(got)!=len(F): bad.append((n,len(got),len(F))); continue
    for f,g in zip(F,got): os.replace(f'{d}/{g}',f'prev/{shot}_{f:04d}.png')
print('MISSING',miss,'BAD',bad)
P
