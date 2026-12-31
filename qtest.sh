cd /home/user/fox1/blender_t; B=/opt/blender-dl/blender-4.2.23-linux-x64/blender; rm -rf ../q; export PYTHONUNBUFFERED=1
( $B -b --factory-startup -P crun.py -- tB 1.0 16 ../q/a --mb --frames 6,7,8,62 > ../logs/qa.log 2>&1 ) &
( $B -b --factory-startup -P crun.py -- tB .75 12 ../q/b --mb --frames 6,7,8,62 > ../logs/qb.log 2>&1; $B -b --factory-startup -P crun.py -- tB 1.0 8 ../q/c --draft --mb --frames 6,7,8,62 > ../logs/qc.log 2>&1 ) &
wait; cd ..; for x in a b c; do echo $x; grep -h "Time:" logs/q$x.log | grep Saving | cut -c1-60; ls -l --time-sort=yes q/$x 2>/dev/null | awk '{print $5,$9}'; done
