"""Shot list of the penguin Short: (clip, scene, first frame, end frame), frames counted from the scene start. The shots live in s1.py .. s4.py."""
from clips_head import *
import os
CL = [('p1a', 'p1_ice', 0, 58), ('p1b', 'p1_ice', 58, 112), ('p1c', 'p1_ice', 112, 163),
 ('p2a', 'p2_mosa', 0, 60), ('p2b', 'p2_mosa', 60, 118), ('p2c', 'p2_mosa', 118, 161),
 ('p3a', 'p3_bones', 0, 32), ('p3b', 'p3_bones', 32, 90), ('p3c', 'p3_bones', 90, 126), ('p3d', 'p3_bones', 126, 172),
 ('p4a', 'p4_ring', 0, 55), ('p4b', 'p4_ring', 55, 101), ('p4c', 'p4_ring', 101, 130), ('p4d', 'p4_ring', 130, 179),
 ('p5a', 'p5_grow', 0, 48), ('p5b', 'p5_grow', 48, 95), ('p5c', 'p5_grow', 95, 121), ('p5d', 'p5_grow', 121, 157), ('p5e', 'p5_grow', 157, 203),
 ('p6a', 'p6_vault', 0, 58), ('p6b', 'p6_vault', 58, 111), ('p6c', 'p6_vault', 111, 146), ('p6d', 'p6_vault', 146, 187),
 ('p7a', 'p7_hello', 0, 46), ('p7b', 'p7_hello', 46, 92), ('p7c', 'p7_hello', 92, 122), ('p7d', 'p7_hello', 122, 157),
 ('p8a', 'p8_land', 0, 43), ('p8b', 'p8_land', 43, 95), ('p8c', 'p8_land', 95, 134), ('p8e', 'p8_land', 134, 157), ('p8d', 'p8_land', 157, 189)]
ARCS = dict(p1a=.0, p1b=-.25, p1c=.30, p2a=.75, p2b=-.42, p2c=.35, p3a=.40, p3b=.45, p3c=-.60, p3d=0, p4a=0, p4b=.35, p4c=-.55, p4d=0, p5a=.35, p5b=-.6, p5c=.60, p5d=-.70, p5e=.62, p6a=.62, p6b=-.35, p6c=.40, p6d=-.45, p7a=.45, p7b=-.30, p7c=.60, p7d=-.45, p8a=.45, p8b=-.5, p8c=0, p8e=0, p8d=0)
ZOOMS = dict(p1b=(1.22, 1.34, 0, .02), p1c=(1.05, 1.22, .05, 0), p2a=(1, 1.38, -.02, .02), p2b=(1.0, 1.22, -.05, .02), p2c=(1.10, 1.24, -.09, .02), p4b=(1.05, 1.20, -.02, 0), p5d=(1, 1.10, -.06, .06), p5e=(1, 1.45, .06, .26), p6a=(1, 1.42, .03, .24), p7b=(1.05, 1.40, 0, .12), p7d=(1.0, 1.22, .06, .06), p8a=(1.12, 1.36, .02, 0), p8b=(1.05, 1.18, 0, 0), p8c=(1.0, 1.0, 0, 0))
for _m in ('s1', 's2', 's3', 's4'):
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), _m + '.py')): exec(f'from {_m} import *')
