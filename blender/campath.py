import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, clips, anim, forest, foxhook
from rcore import *
sc = reset(1, 1); step = clips.tA(); print('TA', tuple(forest.TA), 'SLAP', foxhook.SLAP, 'w', foxhook.climb_, foxhook.plan_, foxhook.prob_)
o = bpy.data.objects.get('oakA_trunk'); print('TRUNK', [round(x, 2) for x in o.dimensions], o.location)
for k in ('tfA29_2', 'tfA38_2', 'tfA14_2', 'tfA28_2'): print('PLANT', k, bpy.data.objects[k].location)
for f in range(198, 236, 2):
    step(f); bpy.context.view_layer.update(); c, l = anim.CAMNOW; e = bpy.data.objects.get('fx') or next(q for q in bpy.data.objects if q.name.startswith('fx') and q.type == 'EMPTY'); print('F', f, 'cam', [round(x, 2) for x in c], 'look', [round(x, 2) for x in l], 'fox', [round(x, 2) for x in e.matrix_world.translation], e.name)
