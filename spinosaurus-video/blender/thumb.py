"""Scary thumbnail scene. blender -b --factory-startup -P blender/thumb.py -- out.png [res] [samples]"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy
import core
from core import *
from cast import *
from kit import *

argv = sys.argv[sys.argv.index('--') + 1:]
out = argv[0]
res = float(argv[1]) if len(argv) > 1 else 1.0
samples = int(argv[2]) if len(argv) > 2 else 16
core.reset(res, samples)
sc = bpy.context.scene

riverbank()
sky('#05040c', '#3a0a10', ambient=0.05)          # blood-red horizon, black sky

moon = sun(az=150, el=25, strength=1.2)
moon.data.color = (0.55, 0.65, 1.0)

# spino rising out of the river, facing camera
sp = spino(loc=(0, -15, -2.2), heading=-90, color='#3f5e33', sail='#7a1e14')
sp.head_rot(0, pitch=22, yaw=-22)
sp.jawk(0, 62)
sp.body_rot(0, pitch=-8)
glow = flat('eyeglow', '#ffd21a')
for e in sp.eyes.e:
    e.white.data.materials.clear()
    e.white.data.materials.append(glow)
    e.lidk(0, 28)                                   # angry heavy lids
    key(e.pupil, 'scale', 0, (1.3, 0.3, 1.5))     # reptile slit
    e.look(0, 0, 0)

bpy.context.scene.frame_set(0)
h = wp(sp.skull, 0)
print('HEAD', tuple(h))
# red underlight + red rim from behind
def plight(name, loc, color, energy, size=1.0):
    ld = D.lights.new(name, 'POINT')
    ld.energy = energy
    ld.color = color
    ld.shadow_soft_size = size
    o = D.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    return o

plight('under', (h.x, h.y - 3.5, h.z - 3.0), (1.0, 0.12, 0.05), 6000, 1.5)
plight('rim', (h.x + 2, h.y + 6, h.z + 4), (1.0, 0.2, 0.1), 9000, 2.0)

bubbles('bub', (h.x, h.y - 1, -0.4), 0, 40, 14, 1.5, 3, 0.18, 2.5)

# kill clouds, darken + tint everything (toon mats are emission, lights barely matter)
for o in list(D.objects):
    if o.name.startswith('cloud'):
        D.objects.remove(o, do_unlink=True)
def grade(m, k, tint):
    if not m.use_nodes:
        return
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type == 'EMISSION':
            n.inputs['Strength'].default_value *= k
            src = n.inputs['Color']
            mul = nt.nodes.new('ShaderNodeMixRGB'); mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1
            mul.inputs[2].default_value = tint
            if src.links:
                nt.links.new(src.links[0].from_socket, mul.inputs[1])
            else:
                mul.inputs[1].default_value = src.default_value[:]
            nt.links.new(mul.outputs[0], src)
spm = set()
for o in D.objects:
    if o.name.startswith('spino'):
        for sl in o.material_slots:
            if sl.material: spm.add(sl.material.name)
for m in D.materials:
    if m.name in ('eyeglow', 'pupil', 'tooth') or 'ink' in m.name.lower():
        continue
    if m.name in spm:
        grade(m, 0.85, (1.0, 0.42, 0.38, 1))      # spino: red underglow feel
    else:
        grade(m, 0.22, (0.55, 0.6, 1.0, 1))       # world: dark moonlit blue
glow.node_tree.nodes['Emission'].inputs['Strength'].default_value = 4.0

cam = Cam(18)
cam.at(0, (h.x + 2.2, h.y - 4.6, -0.05), (h.x - 1.2, h.y - 0.6, h.z + 0.3))
sc.frame_set(0)
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print('DONE thumb')
