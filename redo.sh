#!/bin/bash
# redo.sh <out.mp4>: waits for the 8 redone clips (tBr0-7, frames 844-973), puts them in full/, builds, checks. Old pictures are kept in old/head/
cd /home/user/ham1; O=$1; n=0
while :; do
  git fetch -q --depth 1 --filter=blob:limit=60m origin +pigeon-render:refs/remotes/origin/pigeon-render
  R=$(python3 - <<'P'
import subprocess as sp, os
T='out/redo'; os.makedirs(T,exist_ok=True); miss=[]
for k in range(8):
    n=f'tBr{k}'; p=f'{T}/{n}.mp4'
    if os.path.exists(p): continue
    q=f'parts/hd/{n}.mp4'; log='logs/h_'+n+'.log'; d=open(q,'rb').read() if os.path.exists(q) and os.path.exists(log) and 'DONE' in open(log).read() else None
    for v in (1,2,4):
        if d: break
        r=sp.run(['git','show',f'origin/pigeon-render:hamhd{v}/{n}.mp4'],capture_output=True); d=r.stdout if not r.returncode else None
    if d: open(p+'.t','wb').write(d)
    if d and not sp.run(['ffmpeg','-v','error','-f','mp4','-i',p+'.t','-f','null','-'],capture_output=True).stderr: os.replace(p+'.t',p)
    else: miss.append(n)
print(' '.join(miss))
P
); [ -z "$R" ] && break; [ "$R" != "$L" ] && echo "$(date +%H:%M) waiting for $R"; L=$R; sleep 30; done
mkdir -p old/head; python3 - <<'P'
import subprocess as sp, os, glob, shutil
for k in range(8):
    a,b=844+130*k//8,844+130*(k+1)//8; D=f'out/redo/p{k}'; os.makedirs(D,exist_ok=True); sp.run(['ffmpeg','-v','error','-y','-i',f'out/redo/tBr{k}.mp4','-vsync','0',D+'/%04d.png'],check=True); g=sorted(glob.glob(D+'/*.png')); assert len(g)==b-a,(k,len(g),b-a)
    for f,p in zip(range(a,b),g):
        o=f'old/head/v_{f:04d}.png'
        if not os.path.exists(o): shutil.move(f'full/v_{f:04d}.png',o)
        shutil.move(p,f'full/v_{f:04d}.png')
print('REPLACED 130')
P
CRF=20 ./mkprev.sh $O --frames full --step 1; ./checkall.sh $O; python3 seam.py; python3 joins.py | grep -v " ok"; echo JOINS-LISTED; echo FINALDONE
