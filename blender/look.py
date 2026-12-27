"""Test pictures of the cast: blender -b -P look.py -- out.png res samples what"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, time
from rcore import *
from mathutils import Vector
import river, jungle2, beast
from beast import *
a = sys.argv[sys.argv.index('--') + 1:]; out, res, smp, what = a[0], float(a[1]), int(a[2]), a[3]; t0 = time.time(); beast.FAST[0] = 'fast' in a
sc = reset(1, smp); sc.render.resolution_x, sc.render.resolution_y = round(1280 * res / 2) * 2, round(960 * res / 2) * 2; H = river.make('noon', land=True, near=-10, clear=1.6, plants=.3, trees=False, hills=True, flowers=.5)
c = Cam(35, 6)
def cam(p, l, n=35): c.rig.location, c.tgt.location = p, l; c.cam.data.lens = n
z = H(0, 0)
if what == 'fox':
    d = Fox(); Fx(d, 0, place((0, .3, z), (.75, -.65, 0)), s=1.6, jaw=10, brow=.4, gy=0, hy=-18, tz=-12); d2 = Fox('m2'); Fx(d2, 9, place((1.25, -.2, z), (.55, -.8, 0)), s=1.05, L=.5, tl=1.75, tt=.62, claw=1, turn=170, ears=.72, jaw=12, smile=.4, tz=-14, curl=-50, hy=-8); cam((.65, -3.3, 1.0), (.45, 0, .58), 38)
if what == 'face':
    d = Fox(); Fx(d, 0, place((0, 0, z), (.55, -.8, 0)), s=1.6, jaw=22, brow=.6, ew=1.05, smile=.3); cam((.75, -2.1, 1.15), (.28, -.45, .98), 45)
if what == 'croc':
    d = Croc(); Cr(d, 0, place((-.4, 1.2, z), (.80, -.6, 0)), jaw=20, ba=10, lid=.15, hy=-14, tz=-6); q = Fox(); Fx(q, 0, place((1.6, -.9, z), (.8, -.6, 0)), s=1.0, jaw=8); cam((.8, -4.8, 1.2), (.3, 0, .75), 34)
if what == 'run':
    d = Croc(); Cr(d, 4, place((-1.0, 1.0, z), (1, -.25, 0)), run=.30, jaw=34, ba=12); q = Fox(); Fx(q, 4, place((1.4, -.3, z), (1, -.25, 0)), run=.55, jaw=26, ear=40, ew=1.1, tongue=.3); cam((.3, -5.2, 1.1), (.1, 0, .7), 32)
jungle2.fogify(); sc.render.filepath = os.path.abspath(out); bpy.ops.render.render(write_still=True); print('LOOK', what, round(time.time() - t0))
