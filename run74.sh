cd /home/user/fox1/blender_t; B=/opt/blender-dl/blender-4.2.23-linux-x64/blender; mkdir -p ../s74
$B -b --factory-startup -P crun.py -- tB .45 5 ../s74 --draft --mb --frames $(seq -s, 0 100) > ../logs/s74_a.log 2>&1 &
FROM=318 $B -b --factory-startup -P crun.py -- tB .45 5 ../s74 --draft --mb --frames $(seq -s, 328 436) > ../logs/s74_b.log 2>&1 &
wait
FROM=550 $B -b --factory-startup -P crun.py -- tB .45 5 ../s74 --draft --mb --frames $(seq -s, 560 606) > ../logs/s74_c.log 2>&1 &
FROM=1112 $B -b --factory-startup -P crun.py -- tB .45 5 ../s74 --draft --mb --frames $(seq -s, 1122 1150) > ../logs/s74_d.log 2>&1 &
wait; ls ../s74 | wc -l; grep -h "Error:" ../logs/s74_[abcd].log | grep -v EGL | head -3
