"""The locals: small feathered raptors. Same skeleton as the hero's final form, own colours, narrow angry eyes, more teeth on show."""
import bpy, math
import numpy as np
from rcore import R
from look2 import C3, ss
from look3 import Pigeon3

PAL = dict(rust=('#2a1712', '#a4522a', '#efcf9a', '#1c1210', '#d8b23c'),        # dark, mid, light, stripe, legs
           olive=('#1d2418', '#7d7a35', '#e6dcae', '#161a10', '#c08a3a'),
           ash=('#221c22', '#7a5f58', '#e9dccb', '#171216', '#cf8f45'))


def recolour(o, pal):
    me = o.data; at = me.color_attributes.get('Col')
    if at is None: return
    n = len(at.data)
    if n != len(me.vertices): return
    c = np.empty(n * 4, 'f'); at.data.foreach_get('color', c); c = c.reshape(-1, 4); q = np.empty(n * 3, 'f'); me.vertices.foreach_get('co', q); q = q.reshape(-1, 3)
    dk, md, lt, sp, lg = [np.array(C3(k)) for k in pal]; rgb = c[:, :3]; L = rgb @ np.array([.25, .6, .15])
    u = np.clip(L / .24, 0, 1)[:, None]; v = np.clip((L - .24) / .36, 0, 1)[:, None]; new = dk + (md - dk) * u; new = new + (lt - new) * v
    nm = o.name
    if any(k in nm for k in ('_sh', '_toe', '_pad', '_ft_sickle_k')): new = lg * (.55 + .9 * np.clip(L / .3, 0, 1))[:, None]
    elif any(k in nm for k in ('coat_body', 'torso', '_thc', '_tail_c', '_tail_m')):                       # tiger bars over the back
        x = q[:, 0] + .10 * q[:, 2]; b = np.clip((np.sin(x * (105 if '_tail' in nm else 82)) - .15) * 2.2, 0, 1) * np.clip((q[:, 2] + .01) / .05, 0, 1) if '_thc' not in nm else np.clip((np.sin(q[:, 2] * 150) - .2) * 2, 0, 1) * .8
        new = new + (sp - new) * (b * .85)[:, None]
    red = (rgb[:, 0] > rgb[:, 1] * 2.6) & (rgb[:, 0] > .1)                                                 # mouth stays red, crest tips go bright
    if '_snout' in nm or '_jaw' in nm: new[red] = rgb[red]
    if '_crest' in nm: new[red] = np.array(C3('#d63a22'))
    c[:, :3] = np.clip(new, 0, 1); at.data.foreach_set('color', c.ravel())


class Raptor(Pigeon3):
    def __init__(self, name, loc, hd, s, pal='rust', brow=24):
        super().__init__(name, loc, hd); self.size.scale = (s,) * 3; self.k = s
        for o in [self.beak, self.fan, *self.wings]: o.scale = (.001,) * 3
        for o in [self.snout, self.tail, *self.arms, *self.sickles]: o.scale = (1,) * 3
        for o in self.root.children_recursive:
            if o.type == 'MESH': recolour(o, PAL[pal])
        for sd, e, lid in zip((1, -1), self.eyes, self.lids):
            e.scale = (1.34,) * 3; lid.rotation_euler = (R(brow * sd), R(-24), 0)                               # half shut, tilted: hungry
        for m in bpy.data.materials:
            if m.name.startswith(name + '_lidm') and m.use_nodes:
                from rcore import lin
                m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = lin(PAL[pal][1])
        for sd, a in zip((1, -1), self.arms): a.rotation_euler = (R(20 * sd), R(-38), 0)
        for sd, g in zip((1, -1), self.gaze): g.rotation_euler = (0, R(6), R(-12 * sd))                          # both eyes on dinner
