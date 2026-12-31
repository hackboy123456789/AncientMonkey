"""The tail never goes into the big tree or its branch: it feels for them and bends away (up, off the belly side), joint by joint, on every frame."""
import math, numpy as np, forest
from mathutils import Matrix, Vector, Euler
RAD = (.046, .066, .078, .074, .050, .012); XS = np.linspace(.62, 5.3, 95); RB = np.array([forest.Branch.rb(x) for x in XS]); C0_ = np.array([forest.Branch.c(x, 0) for x in XS]); G_ = np.array([forest.Branch.g(x) for x in XS])
def depth(p, r, b):
    """how far a ball (p, r) sits inside the trunk or the branch"""
    q = math.hypot(p.x, p.y); d = forest.rad(p.z) + forest.bark(math.atan2(p.y, p.x), p.z) - q + r if q < 1.4 and p.z < 6 else -9
    c = C0_.copy(); c[:, 2] -= b * G_; return max(d, float((RB - np.linalg.norm(c - np.array(p), axis=1)).max()) + r)
def loc(e): return e.matrix_parent_inverse @ Matrix.LocRotScale(e.location, e.rotation_euler, e.scale)
class Tail:
    """call it after Fx + upd: Tail()(fox, bend, size, thickness)"""
    def __init__(s): s.add = [0.0] * 8
    def __call__(s, d, b, sc, th, on=1.0, step=7, most=70, body=None):
        """body = meshes (a crocodile, his stone) the tail must stay out of, instead of the tree"""
        dep = depth
        if body:
            import bpy; from mathutils.bvhtree import BVHTree; dg = bpy.context.evaluated_depsgraph_get(); BV = []
            for o in body: BV.append((BVHTree.FromObject(o, dg), o.evaluated_get(dg).matrix_world.copy()))
            BV = [(t, w, w.inverted(), w.to_scale().x) for t, w in BV]
            def dep(p, r, b):
                m = -9
                for t, w, wi, k in BV:
                    c, n, _, ds = t.find_nearest(wi @ p, .6 / k)
                    if c is not None: q = w @ c; m = max(m, r - (p - q).length * (1 if (wi @ p - c).dot(n) >= 0 else -1))
                return m
            on, most = 1, 98
        W = d.tail[0][0].parent.matrix_world.copy()
        for i, (e, l, v) in enumerate(d.tail):
            ln = l.scale.x; r = [RAD[max(0, i - 1)] if i else .036, RAD[min(i, 5)]]; base = e.rotation_euler.y; need = 0
            if on > 0:
                for k in range(most // step + 1):
                    e.rotation_euler.y = base + math.radians(k * step); M = W @ loc(e)
                    if max(dep(M @ (v * ln * t), (r[0] + (r[1] - r[0]) * t) * th * sc * .92, b) for t in (.5, 1.0)) < (.004 if not body else -.035): need = k * step; break
                else: need = most if i else 0
            s.add[i] = max(need, s.add[i] - 9); e.rotation_euler.y = base + math.radians(s.add[i]); W = W @ loc(e)
