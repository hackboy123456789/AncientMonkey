cd /home/user/fox1/blender_t; B=/opt/blender-dl/blender-4.2.23-linux-x64/blender; export QUICK=1 EVERY=1 TAG=p
for r in "0 64" "287 434"; do set -- $r; FROM=$1 TO=$2 nice -n 12 $B -b --factory-startup -P hits.py > ../logs/hP_$1.log 2>&1; done; cd ..; python3 look_hits.py p
