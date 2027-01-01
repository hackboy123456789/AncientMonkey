"""FROM TO OUT : where every part of the cast stands in the picture (pixels), on each film frame -> npz ; two runs show which pictures really changed"""
import sys, os; sys.path.insert(0, os.environ['CODE'])
import bpy, clips, numpy as np
from rcore import *; from foxfilm import upd
sc = reset(1, 1); sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; step = clips.tB(); upd(); N = [o for o in bpy.data.objects if o.name.startswith(('fx', 'mi', 'dg', 'br', 'cr', 'mv_')) and o.type in ('EMPTY', 'MESH')]; R_ = {}; F0, F1 = int(os.environ['FROM']), int(os.environ['TO'])
for f in range(F1):
    step(f)
    if f < F0: continue
    upd(); dg = bpy.context.evaluated_depsgraph_get(); c = sc.camera; P = np.array(c.matrix_world.normalized().inverted()); L = c.data.lens / c.data.sensor_width; A = np.array([np.array(o.matrix_world)[:3] for o in N]); pts = np.concatenate([A[:, :, 3], A[:, :, 3] + A[:, :, 0] * .05, A[:, :, 3] + A[:, :, 2] * .05]); q = pts @ P[:3, :3].T + P[:3, 3]; R_[str(f)] = np.stack([q[:, 0] / np.maximum(1e-3, -q[:, 2]) * L * 1920, q[:, 1] / np.maximum(1e-3, -q[:, 2]) * L * 1920, -q[:, 2]], 1).astype('f')
np.savez(os.environ['OUT'], names=np.array([o.name for o in N]), **R_); print('DUMP done')
