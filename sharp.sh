#!/bin/bash
# sharp.sh <a> <b> : full-size pictures (1080x1920, 8 samples) for the final film -> sF/*.jpg ; finished ones are skipped, so it can be started again any time
export FOXTL=voiceB/slow/tl.json; cd /home/user/fox1; mkdir -p sF; ( while sleep 20; do for p in $(find sF -name 'v_*.png' -mmin +0.3); do n=$(basename $p .png); [ $((10#${n#v_})) -ge $1 ] && [ $((10#${n#v_})) -le $2 ] && ffmpeg -v error -y -i $p -q:v 1 -pix_fmt yuvj444p sF/$n.tmp.jpg && mv sF/$n.tmp.jpg sF/$n.jpg && rm $p; done; done ) & J=$!
F=$(python3 -c "
import os
print(','.join(str(f) for f in range($1,$2+1) if not any(os.path.exists(f'sF/v_{f:04d}.{e}') for e in ('jpg','png'))))")
cd blender_t; [ -n "$F" ] && /opt/blender-dl/blender-4.2.23-linux-x64/blender -b --factory-startup -P crun.py -- tB 1.0 8 ../sF --draft --mb --frames $F > ../logs/sharp_$1.log 2>&1; sleep 45; kill $J
