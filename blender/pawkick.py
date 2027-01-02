"""pawlab.py -- <dir> : the paws of the fox from below and from the side, on an empty stage"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math; from rcore import *; import beast, jungle2, look5, anim, sculpt; from beast import *
out = sys.argv[sys.argv.index('--') + 1]; os.makedirs(out, exist_ok=True); sc = reset(1, 8); sc.render.resolution_x, sc.render.resolution_y = 760, 620
jungle2.sky2(); s = sun(62, 47, 5.4, '#ffe9b0', 3.0); s.name = 'keysun'; fill(242, 30, 1.5, '#cfe8f2').name = 'fillsun'; jungle2.look_nodes(); sc.view_settings.exposure = -.12
import story3; k = Fox('fx')
look5.rim(); look5.ao(); look5.stone(); look5.lights(); look5.colour()
upd(); cd = bpy.data.cameras.new('cam'); c = bpy.data.objects.new('cam', cd); sc.collection.objects.link(c); sc.camera = c
def shot(n, p, l, lens): c.location = p; c.rotation_euler = (Vector(l) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens; sc.render.filepath = f'{out}/{n}.png'; bpy.ops.render.render(write_still=True)

from foxhook import kick
import mathutils
C = Vector((0, 0, .45))
for n, ph in (('k0', 2), ('k1', 5), ('k2', 9)):
    Fx(k, 10, feet=kick(ph, 1.35, 1.6, .20), L=1.15); upd()
    for q in (('f', 1), ('h', 1)):
        m = k.leg[q][4].matrix_world; p = m.translation; dn = (m.to_quaternion() @ Vector((0.25, 0, -1))).normalized(); shot(f'{n}_{q[0]}', tuple(p + dn * .62), tuple(p), 70)
print('PAW done')
