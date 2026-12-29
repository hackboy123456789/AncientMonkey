#!/bin/bash
# sketch.sh <dir> <frames A> <frames B> : rough pictures, two at once, then one sheet
cd /home/user/fox1/blender_t; B=/opt/blender-dl/blender-4.2.23-linux-x64/blender; mkdir -p ../$1
for l in "$2" "$3"; do [ -n "$l" ] && QUICK=1 timeout 900 $B -b --factory-startup -P crun.py -- tB .20 2 ../$1 --draft --nograss --nocomp --frames $l 2>&1 | grep -E 'Error:|line |Trace' & done; wait
ffmpeg -v error -y -pattern_type glob -i "../$1/*.png" -vf "tile=12x${4:-4}" -frames:v 1 ../look/$1.jpg; ls ../$1 | wc -l
