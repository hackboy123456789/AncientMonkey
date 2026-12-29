"""blender -b -P runtest.py -- out n : fox and croc run on the spot over a moving striped floor, from the side and from the front."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, beast
from rcore import *
from beast import *
beast.FAST[0] = True; a = sys.argv[sys.argv.index('--') + 1:]; out = a[0]; which = a[1]; n = int(a[2])
sc = reset(1, 4); sc.render.resolution_x, sc.render.resolution_y = 420, 300; sc.eevee.taa_render_samples = 4; d = Fox('fx') if which == 'fox' else Croc('cr'); v = .165; fox = which == 'fox'
bars = [sphere(f'b{i}', (0, 0, 0), (.05, .8, .012), pbr('bar', '#6a4a30'), None, 12) for i in range(24)]
bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.data.materials.append(pbr('fl', '#b58a5c')); L_ = bpy.data.lights.new('s', 'SUN'); L_.energy = 3; o = bpy.data.objects.new('s', L_); sc.collection.objects.link(o); o.rotation_euler = (.7, .3, .4)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 45; sc.world = sc.world or bpy.data.worlds.new('w'); os.makedirs(out, exist_ok=True)
S = 1.0 if fox else 1.25; rate, st = (.104, .34) if fox else (.078, .38); A = v * st / (2 * rate) / S; print('A', A)
for f in range(n):
    if fox: Fx(d, f, None, run=f * rate, kind='run', A=A, lift=.20, L=1.15, tt=1.2, jaw=30, tongue=.6, ew=1.2, ba=30, ear=35, tz=8)
    else: Cr(d, f, None, s=S, run=f * rate, kind='run', A=A, lift=.34, jaw=30)
    for i, b in enumerate(bars): b.location = ((i * .4 - v * f) % 9.6 - 4.8, 0, 0)
    t = Vector((.05, 0, .42)) if fox else Vector((0, 0, .95)); k = 1 if fox else 2.6; cam.location = t + Vector((.0, -3.0, .35)) * k; cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler(); upd(); sc.render.filepath = f'{out}/{which}_{f:03d}.png'; bpy.ops.render.render(write_still=True)
