"""blender -b -P probe.py -- take f1,f2.. : prints where head, feet and the picture edges are (0..1 of the frame), no picture drawn"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ['QUICK'] = '1'
import bpy, clips
from rcore import *
from bpy_extras.object_utils import world_to_camera_view as wv
cid, fs = sys.argv[-2:]; _, s, a, b = next(c for c in clips.CL if c[0] == cid); sc = reset(1, 4); sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; st = getattr(clips, cid)(); bpy.context.view_layer.update(); hc = [o for o in bpy.data.objects if o.name.endswith('_hc')]; print('HC', [o.name for o in hc], [o.name for o in bpy.data.objects if 'head' in o.name][:8])
for f in map(int, fs.split(',')):
    for g in range(max(a, f - 6), f + 1): st(g)
    bpy.context.view_layer.update(); cam = sc.camera
    for o in [o for o in bpy.data.objects if o.name.endswith(('_head', '_hc'))]: p = o.matrix_world.translation; q = wv(sc, cam, p); print('PR', f, o.name, 'at', [round(x, 2) for x in p], 'pic', round(q.x, 2), round(1 - q.y, 2), 'dist', round(q.z, 1))
