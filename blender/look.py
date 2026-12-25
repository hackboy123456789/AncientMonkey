"""Test pictures: blender -b -P look.py -- <shot> [res] [samples]"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, math, random
from rcore import *
import river, jungle2, anim, sculpt, penguin, pact, mosa, quetz, ice
from look2 import C3, mix, ss, vmat, raw
a_ = sys.argv[sys.argv.index('--') + 1:]; shot = a_[0]; res = float(a_[1]); smp = int(a_[2])
sc = reset(1, smp); sc.render.resolution_x, sc.render.resolution_y = int(1080 * res), int(1920 * res)
def cam(pos, look, lens=30, f=None, focus=None, roll=0):
    c = Cam(lens, f, focus); c.cam.data.clip_start = .02; c.rig.location, c.tgt.location = pos, look; c.cam.rotation_euler = (0, 0, R(roll)); return c
def stage(mood='noon'): river.make(mood, land=True, clear=1.6, plants=.7, trees=False, hills=False)
def wide(): sc.render.resolution_x, sc.render.resolution_y = int(1500 * res), int(1000 * res)
def p1(): wide(); stage(); d = penguin.Penguin(); pact.P(d, 5, hd=-55, jaw=14, lid=.12, smile=.4, fl=30, fr=12); cam((.10, -1.55, .42), (.02, 0, .30), 50)
def p2(): wide(); stage(); d = penguin.Penguin(); pact.P(d, 5, hd=-70, jaw=4, lid=.3, hy=20, ba=14, brow=.3, p=0, cp=14, fl=70, fr=95); e = penguin.Penguin('b', 'q1'); pact.P(e, 5, x=-.45, y=.2, hd=-150, r=0, fl=20); cam((.05, -1.9, .55), (-.18, 0, .30), 45)
def p3(): wide(); stage(); d = penguin.Penguin(); pact.P(d, 5, hd=-60, jaw=3, lid=.12, hy=4); cam((.12, -.80, .52), (.02, 0, .44), 55)
def m1(): wide(); stage(); d = mosa.Mosa(); mosa.swim(d, 5, z=1.0, s=.4, hd=-40, wag=14, jaw=16); cam((.3, -4.2, 1.3), (-.5, 0, .95), 40)
def m2(): wide(); stage(); d = mosa.Mosa(); mosa.swim(d, 5, z=1.0, s=.4, hd=-62, wag=8, jaw=28, hp=-8); cam((.75, -2.1, 1.05), (.32, -.55, 1.02), 45)
def q1(): wide(); stage(); d = quetz.Quetz(); quetz.Q(d, 5, s=.4, hd=-48, jaw=4, hy=6); cam((.1, -4.4, 1.2), (.05, 0, 1.0), 40)
def q2(): wide(); stage(); d = quetz.Quetz(); quetz.Q(d, 5, z=1.0, s=.4, hd=-60, p=-6, wing=dict(glide=1), np_=48, hp=-30, hip=70, knee=-30, jaw=10); cam((.6, -4.6, 1.7), (.0, 0, 1.95), 32)
def q3(): wide(); stage(); d = quetz.Quetz(); quetz.Q(d, 5, s=.4, hd=-50, jaw=3, ba=0, smile=.3); cam((.55, -1.5, 2.0), (.58, -.6, 1.88), 45)
def tall(): sc.render.resolution_x, sc.render.resolution_y = int(1080 * res), int(1920 * res)
def i1():
    tall(); st = ice.sea('ice'); st(5); ice.slab('fl', .62, ((35, .22, .20), (150, .20, .16)), 1); ice.foam('a', .62); d = penguin.Penguin(); pact.P(d, 5, hd=-62, jaw=12, lid=.10, smile=.3, fl=24, fr=60); cam((.12, -1.75, .42), (0, 0, .40), 34)
def i2():
    tall(); st = ice.sea('pink'); st(5); ice.slab('fl', .9, ((35, .3, .25),), 1); ice.foam('a', .9); d = quetz.Quetz(); quetz.Q(d, 5, s=.4, hd=-52, jaw=5); cam((.3, -4.6, .55), (.05, 0, 1.05), 34)
def i3():
    tall(); st = ice.under(); st(5); o = ice.slab('fl', .62, ((35, .22, .20),), 1, th=.3); o.location.z = 2.28; d = mosa.Mosa(); mosa.swim(d, 5, x=.1, y=.9, z=.9, s=.45, hd=-140, p=-18, wag=16, jaw=14); cam((.0, -3.4, .3), (0, 0, 1.0), 28)
def i4():
    tall(); ice.heaven(); d = quetz.Quetz(); quetz.Q(d, 5, z=0, s=.4, hd=-78, p=-4, r=6, wing=dict(glide=1), np_=44, hp=-28, hip=72, knee=-20, jaw=6, smile=.6); cam((.2, -4.4, .75), (.0, 0, 1.1), 30)
globals()[shot](); jungle2.fogify(); sc.render.filepath = os.path.join(HERE, f'../look/{shot}.png'); bpy.ops.render.render(write_still=True)
