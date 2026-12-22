"""Look test: pigeon / half-way / raptor in the Cretaceous Mongolian scrub. -> stills/look_{stage}.png"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy
import rcore
from rcore import Cam
from mathutils import Vector
from tri_shots import env_day, place_on
from pcast import PigeonRaptor, add_fuzz, tufts

OUT = '/home/user/pigeon-raptor/stills'
os.makedirs(OUT, exist_ok=True)
for stage in sys.argv[sys.argv.index('--') + 1:][0].split(','):
    rcore.reset(0.5, 16)
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 1080 // 2, 1920 // 2
    import pshots
    ter = pshots.world()
    p = PigeonRaptor('pr', place_on(ter, 0, 0), -30)
    s = 1.0
    if stage in ('mid', 'raptor'):
        s = 3.2
        for o in (p.snout,):
            o.scale = (1, 1, 1)
        p.beak.scale = (0.001,) * 3
    if stage == 'raptor':
        s = 3.4
        p.tail.scale = (1, 1, 1); p.fan.scale = (0.001,) * 3
        for a in p.arms: a.scale = (1, 1, 1)
        for w in p.wings: w.scale = (0.001,) * 3
        for k in p.sickles: k.scale = (1, 1, 1)
        p.jaw.rotation_euler = (0, 0.3, 0)
    p.size.scale = (s, s, s)
    tufts(p)
    sc.frame_set(0)
    bpy.context.view_layer.update()
    H = p.head.matrix_world.translation.copy()
    B = p.body.matrix_world.translation.copy()
    cam = Cam(40, 2.0)
    d = 0.9 * s
    cam.at(0, tuple(B + Vector((0.2 * d, -1.05 * d, 0.05 * s))), tuple((H + B) / 2), 32)
    sc.frame_set(0)
    sc.render.filepath = f'{OUT}/look_{stage}.png'
    bpy.ops.render.render(write_still=True)
