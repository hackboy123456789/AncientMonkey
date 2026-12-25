"""Shot list of the turtle Short: (clip, scene, first frame, end frame), frames counted from the scene start. The shots live in s1.py .. s4.py."""
from clips_head import *
import os
CL = [('t1a', 't1_cave', 0, 50), ('t1b', 't1_cave', 50, 88), ('t1c', 't1_cave', 88, 111), ('t1d', 't1_cave', 111, 134),
 ('t2a', 't2_tries', 0, 36), ('t2b', 't2_tries', 36, 72), ('t2c', 't2_tries', 72, 100), ('t2d', 't2_tries', 100, 146), ('t2e', 't2_tries', 146, 187), ('t2f', 't2_tries', 187, 222),
 ('t3a', 't3_plates', 0, 32), ('t3b', 't3_plates', 32, 66), ('t3c', 't3_plates', 66, 95), ('t3d', 't3_plates', 95, 140),
 ('t4a', 't4_grow', 0, 33), ('t4b', 't4_grow', 33, 83), ('t4c', 't4_grow', 83, 121), ('t4d', 't4_grow', 121, 158),
 ('t5a', 't5_belly', 0, 34), ('t5b', 't5_belly', 34, 69), ('t5c', 't5_belly', 69, 113), ('t5d', 't5_belly', 113, 169), ('t5e', 't5_belly', 169, 225),
 ('t6a', 't6_hammer', 0, 47), ('t6b', 't6_hammer', 47, 93), ('t6c', 't6_hammer', 93, 131), ('t6d', 't6_hammer', 131, 180),
 ('t7a', 't7_shins', 0, 26), ('t7b', 't7_shins', 26, 46), ('t7c', 't7_shins', 46, 94), ('t7d', 't7_shins', 94, 134), ('t7e', 't7_shins', 134, 182),
 ('t8a', 't8_neighbor', 0, 48), ('t8b', 't8_neighbor', 48, 74), ('t8c', 't8_neighbor', 74, 113), ('t8d', 't8_neighbor', 113, 150), ('t8e', 't8_neighbor', 150, 178)]
ARCS = dict(t1a=.35, t1b=.35, t1c=-.30, t1d=.30, t2a=.25, t2b=-.45, t2c=.60, t2d=-.30, t2e=.35, t2f=-.40, t3a=.35, t3b=-.65, t3c=.95, t3d=-.55, t4a=.30, t4b=-.30, t4c=.45, t4d=.32, t5a=-.30, t5b=.40, t5c=.45, t5d=-.35, t5e=.55, t6a=.65, t6b=-.45, t6c=.40, t6d=-.30, t7a=0, t7b=.30, t7c=-.35, t7d=.25, t7e=-.50, t8a=.50, t8b=.35, t8c=-.35, t8d=.25, t8e=-.40)
ZOOMS = dict(t5d=(1.0, 1.0, 0.0, -.36), t3a=(1.0, 1.0, 0.0, -.26), t5b=(1.0, 1.0, -.12, 0.0), t2b=(1.30, 1.15, 0.0, .02), t2d=(1.0, 1.35, 0.0, .05), t2f=(1.15, 1.10, .02, 0.0), t3b=(1.12, .94, .05, 0.0), t4b=(1.0, 1.12, 0.0, 0.0), t5a=(1.12, 1.05, 0.0, 0.0), t5e=(1.12, 1.05, -.10, 0.0), t6a=(1.10, 1.12, -.05, 0.0), t6b=(1.25, 1.30, -.15, -.02), t6c=(1.30, 1.06, -.12, 0.0),
 t7a=(1.30, 1.25, -.10, .02), t7b=(1.15, 1.20, -.05, 0.0), t7c=(1.0, 1.25, 0.0, 0.0), t7e=(1.15, 1.10, 0.0, .06), t8a=(1.10, 1.05, 0.0, 0.0), t8c=(1.12, 1.12, 0.0, .02))
for _m in ('s1', 's2', 's3', 's4'):
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), _m + '.py')): exec(f'from {_m} import *')
