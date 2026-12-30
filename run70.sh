cd /home/user/fox1/blender_t; B=/opt/blender-dl/blender-4.2.23-linux-x64/blender; mkdir -p ../s70
$B -b --factory-startup -P crun.py -- tB .45 5 ../s70 --draft --mb --frames $(seq -s, 0 63),$(seq -s, 287 420) > ../logs/s70_a.log 2>&1 &
FROM=411 $B -b --factory-startup -P crun.py -- tB .45 5 ../s70 --draft --mb --frames $(seq -s, 421 434),$(seq -s, 503 616),$(seq -s, 802 849),$(seq -s, 1122 1150) > ../logs/s70_b.log 2>&1 &
wait; ls ../s70 | wc -l; grep -h "Error:" ../logs/s70_[ab].log | grep -v EGL | head -3
