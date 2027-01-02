"""pawlab.py -- <dir> : the paws of the fox from below and from the side, on an empty stage"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math; from rcore import *; import beast, jungle2, look5, anim, sculpt; from beast import *
out = sys.argv[sys.argv.index('--') + 1]; os.makedirs(out, exist_ok=True); sc = reset(1, 8); sc.render.resolution_x, sc.render.resolution_y = 760, 620
jungle2.sky2(); s = sun(62, 47, 5.4, '#ffe9b0', 3.0); s.name = 'keysun'; fill(242, 30, 1.5, '#cfe8f2').name = 'fillsun'; jungle2.look_nodes(); sc.view_settings.exposure = -.12
import story3; k = Fox('fx')
look5.rim(); look5.ao(); look5.stone(); look5.lights(); look5.colour()
upd(); cd = bpy.data.cameras.new('cam'); c = bpy.data.objects.new('cam', cd); sc.collection.objects.link(c); sc.camera = c
def shot(n, p, l, lens): c.location = p; c.rotation_euler = (Vector(l) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens; sc.render.filepath = f'{out}/{n}.png'; bpy.ops.render.render(write_still=True)

Fx(k, 10); upd(); shot('1below', (.9, -.5, -.75), (0, 0, .03), 50); shot('2paw', (.55, -.25, -.30), (.2, -.08, .03), 60); shot('3side', (.9, -1.1, .12), (.05, 0, .12), 50); print('PAW done')
