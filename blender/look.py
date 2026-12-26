"""Test pictures: blender -b -P look.py -- <shot> [res] [samples]"""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, math, random
from rcore import *
import river, jungle2, anim, sculpt, hamster, hact, allo
from look2 import C3, mix, ss, vmat, raw
a_ = sys.argv[sys.argv.index('--') + 1:]; shot = a_[0]; res = float(a_[1]); smp = int(a_[2]); hamster.FAST = '--fast' in a_
sc = reset(1, smp); sc.render.resolution_x, sc.render.resolution_y = int(1080 * res), int(1920 * res)
def cam(pos, look, lens=30, f=None, focus=None, roll=0):
    c = Cam(lens, f, focus); c.cam.data.clip_start = .02; c.rig.location, c.tgt.location = pos, look; c.cam.rotation_euler = (0, 0, R(roll)); return c
def stage(mood='noon', **k): return river.make(mood, land=True, **{**dict(clear=1.6, plants=.7, trees=False, hills=False), **k})
def wide(): sc.render.resolution_x, sc.render.resolution_y = int(1400 * res), int(1000 * res)
def h1(): wide(); stage(); d = hamster.Hamster(); hact.Hm(d, 5, hd=-50, jaw=14, smile=.3, hy=6); cam((.10, -1.25, .36), (.02, 0, .27), 50)
def h2(): wide(); stage(); d = hamster.Hamster(); hact.Hm(d, 5, hd=-35, z=.06, p=34, cp=8, hp=-40, run=.3, jaw=10); b = hamster.Ball(); b((.04, 0, 0), .33, 40, -35); cam((.10, -1.5, .42), (.04, 0, .31), 50)
def h3(): wide(); stage(); d = hamster.Hamster(); hact.Hm(d, 5, hd=-70, jaw=3, ck=1.7, lid=.1, brow=1); cam((.06, -.75, .42), (.02, 0, .38), 50)
def b1(): wide(); stage(); d = hamster.Brachio(); hact.B(d, 5, s=.4, hd=-32, jaw=8, smile=.3); cam((.2, -5.6, 1.3), (.1, 0, 1.25), 40)
def b2(): wide(); stage(); d = hamster.Brachio(); hact.B(d, 5, s=.4, hd=-32, fl=0, nl=.04, jaw=6); cam((.2, -4.2, .9), (.0, 0, .62), 40)
def b3(): wide(); stage(); d = hamster.Brachio(); hact.B(d, 5, s=.4, hd=-40, fl=1, nl=.10, jaw=6, tail=20); cam((.2, -4.6, 1.0), (.0, 0, .8), 40)
def b4(): wide(); stage(); d = hamster.Brachio(); hact.B(d, 5, s=.4, hd=-60, np_=20, ck=(1.8, 1.8), jaw=2); hh = d.hc; bpy.context.view_layer.update(); p = hh.matrix_world.translation; cam((p.x + .3, p.y - 2.0, p.z - .1), (p.x, p.y, p.z), 45)
def a1(): wide(); stage(); d = allo.Allo(); allo.A(d, 5, s=.4, hd=-42, jaw=12, wag=20); cam((.2, -3.2, .75), (-.1, 0, .55), 42)
def a2(): wide(); stage(); d = allo.Allo(); allo.A(d, 5, s=.4, hd=-50, jaw=24, p=22, crouch=.6, np_=-20, hp=-4, tz=-50, wag=25, tongue=.3, hr=14); cam((.35, -2.3, .55), (.12, -.1, .5), 42)
def a3(): wide(); stage(); d = allo.Allo(); allo.A(d, 5, s=.4, hd=-55, walk=.4, jaw=5); cam((.45, -1.7, .85), (.25, -.3, .72), 42)
if __name__ == '__main__': exec(open(os.path.join(HERE, 'look_more.py')).read()) if os.path.exists(os.path.join(HERE, 'look_more.py')) else None; globals()[shot](); jungle2.fogify(); sc.render.filepath = os.path.join(HERE, f'../look/{shot}.png'); bpy.ops.render.render(write_still=True)
