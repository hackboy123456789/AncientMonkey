import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from rcore import *
from rcast import *
argv = sys.argv[sys.argv.index('--') + 1:]
out = argv[0]; res = float(argv[1]); smp = int(argv[2]); which = argv[3] if len(argv) > 3 else 'trike'
reset(res, smp)
az, el = 55, 30
world(sun_dir=sun_vec(az, el))
sun(az, el, 5.5, '#ffe9c8', 2.0)
ter = terrain(mat=ground_mat('ground'))
forest(ter, n_trees=40, n_ferns=90, n_cycads=8, n_palms=6, n_rocks=8, keep_clear=[(0, 0, 7)])
mountains()
if which == 'trike':
    t = Trike('trike', (0, 0, ground_z(ter, 0, 0)), 20)
    t.head_rot(0, pitch=-8, yaw=-15)
    c = Cam(40, 4.0)
    c.at(0, (10, -6.5, 2.0), (2.6, 0, 2.0))
else:
    t = TRex('rex', (0, 0, ground_z(ter, 0, 0)), 20)
    t.jawk(0, 25)
    c = Cam(35, 4.0)
    c.at(0, (12, -14, 2.5), (0.5, 0, 3.4))
grade('#b9c2c6', 30, 260, 0.7, lift=(1.0, 1.0, 1.02), gain=(1.03, 1.0, 0.96))
bpy.context.scene.frame_set(0)
bpy.context.scene.render.filepath = out
bpy.ops.render.render(write_still=True)
print('DONE')
