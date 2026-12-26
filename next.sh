#!/bin/bash
# next.sh: wait for the running draft, draw the changed ball shot, then build and check the whole draft
cd /home/user/ham1; until grep -q ALLDONE logs/rough.txt; do sleep 3; done; grep FAIL logs/rough.txt
PARTS="${PARTS:-tA01 tA02}" ./rough.sh .3 4 2 > logs/rough2.txt; grep FAIL logs/rough2.txt
python3 - <<'P'
import os
m=[g for g in range(0,round(24*__import__("json").load(open("timeline.json"))["duration"]),2) if not os.path.exists(f'prev/v_{g:04d}.png')]; print('MISSING',m)
P
./mkprev.sh look/${O:-hamster_preview}.mp4 --prev prev | tail -1; ./checkall.sh look/${O:-hamster_preview}.mp4 | tail -13; echo NEXTDONE
