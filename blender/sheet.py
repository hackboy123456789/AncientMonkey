"""Model check: blender -b -P sheet.py -- <model> -> look/m_<model>_<view>.png"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from rcore import *
import duck
m = sys.argv[sys.argv.index('--') + 1]; sc = reset(1, 8); sc.render.resolution_x, sc.render.resolution_y = 560, 420
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = lin('#bcd2dc'); w.node_tree.nodes['Background'].inputs[1].default_value = .8
sun(40, 45, 4, '#fff0d8', 4); fill(-120, 25, 1.4, '#cfe0ff'); box('fl', (60, 60, .01), (0, 0, -.006), pbr('fl', '#a9a08a', rough=.9))
T = {'duck': (.0, .22, .62), 'snout': (.1, .25, .9), 'full': (-.12, .24, 1.15), 'spino': (-.35, .62, 3.4), 'croc': (.3, .35, 2.4), 'fish': (0, .6, 2.6)}[m]
if m == 'duck': d = duck.Duck()
if m == 'snout': d = duck.Duck(snout=1, jaw=9)
if m == 'full': d = duck.Duck(snout=.8, tail=1, sail=1)
if m == 'spino': d = duck.Spino()
if m == 'croc': d = duck.Croc(gape=32)
if m == 'fish': d = duck.Fish(loc=(0, 0, .6))
if hasattr(d, 'hd'): d.lid(.35)
c = Cam(50)
for n, a in (('a', 42), ('b', 90), ('c', 8)):
    a = R(a); L_ = T[2] * 2.1; c.rig.location = (T[0] + math.cos(a) * L_, -math.sin(a) * L_, T[1] + L_ * .16); c.tgt.location = (T[0], 0, T[1]); sc.render.filepath = os.path.join(os.path.dirname(os.path.abspath(__file__)), f'../look/m_{m}_{n}.png'); bpy.ops.render.render(write_still=True)
