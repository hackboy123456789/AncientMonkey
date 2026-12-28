#!/bin/bash
# ./final.sh <out.mp4>: fetch the helpers' clips (foxhd1/2/4), check all parts, build the video straight from them, run all checks
cd /home/user/fox1; O=$1; git fetch -q origin pigeon-render
for l in $(cat parts.txt); do c=${l%%,*}; for v in 1 2 4; do git cat-file -e origin/pigeon-render:foxhd$v/$c.mp4 2>/dev/null && git show origin/pigeon-render:foxhd$v/$c.mp4 > parts/hd/$c.mp4; done; done
python3 joins.py || { echo "PARTS NOT READY"; exit 1; }
CRF=${CRF:-20} ./mkprev.sh $O --parts parts/hd --step 1 && ./checkall.sh $O; python3 seam.py; python3 stills.py $O; echo FINALDONE
