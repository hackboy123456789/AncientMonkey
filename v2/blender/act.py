"""Acting layer. Every joint is a per-frame channel; gestures ADD onto it (tracks, pulses, looks, hops, walks), an idle layer keeps
the hero alive, overlap (tail, neck, wings lag the body) is derived from the motion, then everything is baked to f-curves.
Angles in degrees, distances in hero units (x size.scale), + pitch = nose down, + yaw = his left."""
import bpy, math, random
import numpy as np
from mathutils import Vector
from rcore import R, empty, key, Cam


def fcurves(o, path, arr):
    """arr (N, k): bake per-frame values straight into f-curves."""
    ad = o.animation_data or o.animation_data_create()
    if ad.action is None:
        ad.action = bpy.data.actions.new(o.name + '_act')
    arr = np.asarray(arr, float)
    if arr.ndim == 1:
        arr = arr[:, None]
    n = len(arr)
    for i in range(arr.shape[1]):
        fc = ad.action.fcurves.find(path, index=i)
        if fc:
            ad.action.fcurves.remove(fc)
        fc = ad.action.fcurves.new(path, index=i)
        fc.keyframe_points.add(n)
        co = np.empty(n * 2); co[0::2] = np.arange(n); co[1::2] = arr[:, i]
        fc.keyframe_points.foreach_set('co', co)
        fc.keyframe_points.foreach_set('interpolation', [1] * n)
        fc.update()


def ease(n):
    t = np.linspace(0, 1, max(n, 1) + 1)
    return t * t * (3 - 2 * t)


def gauss(v, s):
    k = int(4 * s) + 1
    w = np.exp(-0.5 * (np.arange(-k, k + 1) / s) ** 2); w /= w.sum()
    return np.convolve(np.pad(v, k, mode='edge'), w, 'valid')


class Act:
    def __init__(self, p, N, seed=1, s0=None):
        self.p, self.N, self.rng = p, N, random.Random(seed)
        self.F = np.arange(N, dtype=float)
        self.ch = {}
        self.tgt = {}
        self.s0 = s0 if s0 is not None else p.size.scale.x
        self.sz = np.full(N, float(self.s0))
        self.origin = p.root.location.copy()
        self.h0 = math.degrees(p.root.rotation_euler.z)

    def c(self, n):
        if n not in self.ch:
            self.ch[n] = np.zeros(self.N)
        return self.ch[n]

    # ---- primitives
    def tr(self, n, pts, add=True):
        """Eased track through (frame, value) points."""
        fs = [q[0] for q in pts]; vs = [q[1] for q in pts]
        v = np.full(self.N, float(vs[0]))
        for (f0, a), (f1, b) in zip(pts, pts[1:]):
            u = np.clip((self.F - f0) / max(f1 - f0, 1e-6), 0, 1); u = u * u * (3 - 2 * u)
            m = self.F >= f0
            v[m] = a + (b - a) * u[m]
        self.c(n)[:] += v
        return self

    def step(self, n, f, d, dur=5, ant=2, over=0.14, settle=5):
        """Move by d with anticipation, overshoot and settle."""
        t = self.F - f
        v = np.where(t < 0, 0.0, 1.0)
        m = (t >= 0) & (t < ant); v[m] = -0.12 * np.sin(np.pi * t[m] / max(ant, 1))
        a = t - ant
        m = (a >= 0) & (a < dur); u = a[m] / dur; v[m] = (1 + over) * u * u * (3 - 2 * u)
        a = a - dur
        m = (a >= 0) & (a < settle); u = a[m] / settle; v[m] = 1 + over * (1 - u) ** 2 * np.cos(u * np.pi)
        self.c(n)[:] += d * v
        return self

    def pulse(self, n, f, amp, up=3, hold=0, down=6):
        self.tr(n, [(f, 0), (f + up, amp), (f + up + hold, amp), (f + up + hold + down, 0)])
        return self

    def osc(self, n, f0, f1, amp, period, ph=0.0, decay=0.0):
        t = self.F - f0
        env = np.clip(t / 3, 0, 1) * np.clip((f1 - self.F) / 3, 0, 1)
        self.c(n)[:] += amp * env * np.exp(-decay * np.clip(t, 0, None)) * np.sin(2 * np.pi * (t / period + ph))
        return self

    def look(self, f, yaw=0, pitch=0, dur=5, roll=0, blink=True):
        """Eyes go first, head follows with overshoot, body turns a little; a blink covers big turns."""
        for n, v in (('hy', yaw), ('hp', pitch), ('hr', roll)):
            d = v - self.tgt.get(n, 0)
            self.tgt[n] = v
            if abs(d) > 0.1:
                self.step(n, f, d, dur)
        dy = max(-1, min(1, (yaw - self.tgt.get('g', 0)) / 40)); self.tgt['g'] = yaw
        self.pulse('gx', f - 2, dy, 2, 3, 6)
        if blink and abs(dy) > 0.95:
            self.blink(f + 1)
        return self

    def blink(self, f):
        self.pulse('lid', f - 2, 0.62, 2, 0, 2)
        return self

    def grow(self, f, to, dur=4, over=1.12, settle=6):
        i = max(0, min(self.N - 1, int(f)))
        a = self.sz[i]
        for g in range(i, self.N):
            t = g - f
            if t < dur:
                u = t / dur; v = a + (to * over - a) * u * u * (3 - 2 * u)
            elif t < dur + settle:
                u = (t - dur) / settle; v = to * (over + (1 - over) * (u * u * (3 - 2 * u)))
            else:
                v = to
            self.sz[g] = v
        return self

    # ---- gestures
    def hop(self, f, h=0.06, air=8, dx=0.0, dy=0.0, crouch=5, sq=0.8, turn=0):
        """Crouch (anticipation) -> ballistic hop -> squash -> settle. f = take-off frame."""
        N, F = self.N, self.F
        self.tr('bz', [(f - crouch, 0), (f - 1, -0.03), (f + 1, 0), (f + air - 1, 0), (f + air + 1, -0.028), (f + air + 6, 0)])
        self.tr('sq', [(f - crouch, 0), (f - 1, sq - 1), (f + 2, 0.16), (f + air - 2, 0.05), (f + air + 1, sq - 1), (f + air + 4, 0.07), (f + air + 8, 0)])
        u = np.clip((F - f) / air, 0, 1)
        self.c('rz')[:] += 4 * h * u * (1 - u)
        self.c('rx')[:] += dx * u; self.c('ry')[:] += dy * u; self.c('hd')[:] += turn * u
        self.tr('np', [(f - crouch, 0), (f - 1, 14), (f + 2, -12), (f + air, 14), (f + air + 6, 0)])
        self.tr('ws', [(f - 2, 0), (f + 2, 65), (f + air, 60), (f + air + 6, 0)])
        self.tr('wf', [(f - 2, 0), (f + 2, 45), (f + air // 2, -20), (f + air, 40), (f + air + 6, 0)])
        self.tr('ap', [(f - 2, 0), (f + 2, -45), (f + air, -30), (f + air + 6, 0)])
        for l in ('ll', 'lr'):
            self.tr(l, [(f - 1, 0), (f + 2, 22), (f + air - 2, -14), (f + air, 0)])
        return self

    def shake_off(self, f, amp=18, n=5, step=2):
        a = amp
        pts = [(f, 0)]
        for k in range(n):
            pts.append((f + step * (k + 1), a if k % 2 == 0 else -a)); a *= 0.72
        pts.append((f + step * (n + 1), 0))
        self.tr('hy', pts); self.tr('hr', [(q, -v * 0.5) for q, v in pts])
        self.tr('br', [(q + 1, v * 0.45) for q, v in pts]); self.tr('hd', [(q + 1, v * 0.25) for q, v in pts])
        self.tr('lid', [(f - 2, 0), (f, 0.6), (f + step * n, 0.6), (f + step * n + 3, 0)])
        return self

    def tremble(self, f0, f1, amp=1.0, period=3):
        self.osc('br', f0, f1, 3 * amp, period); self.osc('hy', f0, f1, 4 * amp, period, 0.3); self.osc('ry', f0, f1, 0.004 * amp, period, 0.1)
        return self

    def peck(self, f, depth=1.0, down=3, up=4):
        self.tr('bp', [(f - 3, 0), (f - 1, -5 * depth), (f + down, 34 * depth), (f + down + up, 0)])
        self.tr('np', [(f - 3, 0), (f - 1, -10 * depth), (f + down, 42 * depth), (f + down + up, 0)])
        self.tr('hp', [(f - 3, 0), (f + down, 28 * depth), (f + down + up, 0)])
        return self

    def flap(self, f0, f1, period=5, amp=50, spread=80):
        self.tr('ws', [(f0 - 2, 0), (f0 + 1, spread), (f1 - 1, spread), (f1 + 4, 0)])
        self.osc('wf', f0, f1, amp, period); self.osc('ap', f0, f1, amp * 0.6, period)
        self.osc('bz', f0, f1, 0.006, period, 0.5)
        return self

    def walk(self, f0, f1, period=12, amp=28, bob=1.0, run=False):
        """Planted walk with a real pigeon head-bob; travel matches the feet."""
        L = 0.112
        F = self.F
        t = np.clip(F - f0, 0, f1 - f0)
        v = 4 * L * math.sin(R(amp)) / period * (1.25 if run else 1.0)
        env = np.clip((F - f0) / 3, 0, 1) * np.clip((f1 - F) / 3, 0, 1)
        dx = v * np.clip(np.minimum((F - f0 + 1) / 3, (f1 - F + 1) / 3), 0, 1) * ((F >= f0) & (F < f1))
        self.c('rx')[:] += np.cumsum(dx)
        for l, ph in (('ll', 0.0), ('lr', 0.5)):
            u = (t / period + ph) % 1.0
            st = u < 0.5
            ang = np.where(st, -amp + 2 * amp * (u / 0.5), amp - 2 * amp * ((u - 0.5) / 0.5))
            lift = np.where(st, 0, np.sin((u - 0.5) * 2 * np.pi))
            self.c(l)[:] += ang * env
            self.c(l + 'z')[:] += -0.28 * np.clip(lift, 0, 1) * env
        w = 2 * np.pi * t / period
        self.c('bz')[:] += env * bob * (0.007 * np.cos(2 * w) - 0.004)
        self.c('br')[:] += env * bob * 4.5 * np.sin(w)
        self.c('hd')[:] += env * bob * 4 * np.sin(w + 0.6)
        nb = np.abs(((2 * t / period) % 1.0) * 2 - 1)          # thrust - hold - thrust
        self.c('nf')[:] += env * bob * 0.022 * (nb - 0.5) * 2
        self.c('np')[:] += env * bob * 9 * (nb - 0.5) * 2
        self.c('hp')[:] -= env * bob * 9 * (nb - 0.5) * 2
        self.osc('ws', f0, f1, 5, period); self.osc('ap', f0, f1, 14, period)
        return self

    def idle(self, amp=1.0, blinks=True, quiet=()):
        """Breathing, weight shifts, head drift, eye darts, irregular blinks. quiet = [(f0, f1)] deliberate holds."""
        F, r = self.F, self.rng
        env = np.ones(self.N)
        for a, b in quiet:
            env[(F >= a) & (F < b)] = 0.12
        env = gauss(env, 1.5) * amp
        def nz(n, a, per):
            ph = [r.uniform(0, 6.28) for _ in range(3)]
            self.c(n)[:] += env * a * (0.6 * np.sin(2 * np.pi * F / per + ph[0]) + 0.35 * np.sin(2 * np.pi * F / (per * 0.53) + ph[1]) + 0.2 * np.sin(2 * np.pi * F / (per * 0.31) + ph[2]))
        for n, a, per in (('hp', 4.5, 23), ('hy', 6, 31), ('hr', 5, 27), ('np', 4.0, 21), ('bp', 2.6, 25), ('br', 3.0, 29), ('hd', 3.0, 37), ('bz', 0.005, 19),
                          ('ry', 0.006, 33), ('sq', 0.018, 20), ('ap', 9, 24), ('ay', 6, 19), ('ws', 3, 22), ('fp', 9, 17), ('ty', 10, 26), ('nz', 0.004, 22)):
            nz(n, a, per)
        f = r.randint(6, 14)
        while f < self.N - 6:                                 # eye darts
            self.pulse('gx', f, r.choice((-0.5, 0.5, 0.35, -0.35)), 1, r.randint(4, 8), 2)
            if blinks and r.random() < 0.25:
                self.blink(f)
            f += r.randint(12, 24)
        return self

    # ---- bake
    def _x(self):
        pass

    def bake(self, ground=None):
        p, N, c = self.p, self.N, self.c
        s = self.sz
        # overlap: tail, neck and wings answer the body's motion a few frames late
        vb = np.gradient(gauss(c('bp'), 0.8)); az = np.gradient(np.gradient(gauss(c('rz') + c('bz'), 1.0)))
        lag = lambda v, k: np.concatenate([np.full(k, v[0]), v[:-k]])
        fp = c('fp') - 2.2 * lag(vb, 2) + np.clip(lag(az, 2) * 2600, -35, 35)
        ty = c('ty') - 1.6 * lag(np.gradient(gauss(c('hd') + c('br') * 0.5, 0.8)), 2) * 2.0
        hd = np.radians(self.h0 + c('hd'))
        base = np.radians(self.h0 + c('path'))
        drx, dry = np.gradient(c('rx')), np.gradient(c('ry'))
        # path is integrated along the (slow) path heading so turns curve
        x = np.cumsum(np.concatenate([[c('rx')[0]], np.diff(c('rx'))]) * np.cos(base) * s - np.concatenate([[c('ry')[0]], np.diff(c('ry'))]) * np.sin(base) * s)
        y = np.cumsum(np.concatenate([[c('rx')[0]], np.diff(c('rx'))]) * np.sin(base) * s + np.concatenate([[c('ry')[0]], np.diff(c('ry'))]) * np.cos(base) * s)
        x += self.origin.x; y += self.origin.y
        gz = np.array([ground(a, b) for a, b in zip(x, y)]) if ground else np.full(N, self.origin.z)
        gz = gauss(gz, 1.5)
        self.X, self.Y, self.G, self.Zr = x, y, gz, c('rz') * s
        self.HD = np.degrees(base)
        Z = np.zeros(N)
        fcurves(p.root, 'location', np.stack([x, y, gz + c('rz') * s], 1))
        fcurves(p.root, 'rotation_euler', np.stack([Z, Z, hd + np.radians(c('path'))], 1))
        q = np.clip(1 + c('sq'), 0.45, 1.6)
        fcurves(p.size, 'scale', np.stack([s / np.sqrt(q), s / np.sqrt(q), s * q], 1))
        fcurves(p.body, 'location', np.stack([c('bx'), c('by'), 0.17 + c('bz')], 1))
        fcurves(p.body, 'rotation_euler', np.radians(np.stack([c('br'), c('bp'), c('bw')], 1)))
        fcurves(p.stance, 'rotation_euler', np.radians(np.stack([Z, c('sp'), Z], 1)))
        npi = c('np')
        fcurves(p.neck, 'location', np.stack([0.11 + c('nf'), Z, 0.07 + c('nz')], 1))
        fcurves(p.neck, 'rotation_euler', np.radians(np.stack([c('nr'), npi, c('ny')], 1)))
        fcurves(p.head, 'rotation_euler', np.radians(np.stack([c('hr'), c('hp'), c('hy')], 1)))
        fcurves(p.jaw, 'rotation_euler', np.radians(np.stack([Z, np.clip(c('jw'), 0, 60), Z], 1)))
        fcurves(p.fan, 'rotation_euler', np.radians(np.stack([Z, np.clip(fp, -60, 60), ty], 1)))
        seg = [p.tail] + p.tail_segs
        for i, e in enumerate(seg):
            k = 0.55 if i else 0.6
            fcurves(e, 'rotation_euler', np.radians(np.stack([Z, np.clip(lag(fp, 1 + 2 * i), -45, 45) * k, lag(ty, 1 + 2 * i) * (0.8 + 0.3 * i)], 1)))
        # lids 0 wide .. 0.5 rest .. 1 shut
        v = np.clip(0.42 + c('lid'), 0, 1)
        la = np.interp(v, (0, .5, 1), (-58, -20, 80))                                       # same as look2.lid_ang
        gx = np.clip(c('gx'), -1, 1) * 22; gz_ = np.clip(c('gz'), -1, 1) * 17          # the eye turns in its socket
        es = 1.35 * (1 + c('es'))
        for e, g, lid, sd in zip(p.eyes, p.gaze, p.lids, (1, -1)):
            fcurves(e, 'scale', np.stack([es] * 3, 1))
            fcurves(lid, 'rotation_euler', np.radians(np.stack([c('brow') * sd, la, Z], 1)))
            fcurves(g, 'rotation_euler', np.radians(np.stack([Z, -gz_, np.clip(gx - sd * c('cx'), -30, 30)], 1)))    # cx: both eyes turn in, towards the lens
        for i, w in enumerate(p.wings):
            sd = 1 if i == 0 else -1
            sp = np.clip(c('ws') + c('ws' + 'lr'[i]), 0, 92); k = np.clip(sp / 40, 0, 1)
            on = self.on('wings')
            fl = c('wf') + c('wf' + 'lr'[i]) + np.clip(lag(az, 1) * 2500, -30, 30) * k
            fcurves(w, 'rotation_euler', np.radians(np.stack([80 * k, fl, -sp * sd], 1)))
            fcurves(w, 'scale', np.stack([(1 + .6 * k) * on, (1 + .2 * k) * on, (1 + .35 * k) * on], 1))
        for i, a in enumerate(p.arms):
            sd = 1 if i == 0 else -1
            on = self.on('arms')
            j = 'lr'[i]
            fcurves(a, 'rotation_euler', np.radians(np.stack([(c('ar') + c('ar' + j)) * sd, c('ap') + c('ap' + j), (c('ay') + c('ay' + j)) * sd], 1)))
            fcurves(a, 'scale', np.stack([on] * 3, 1))
        for sd, l in ((1, 'll'), (-1, 'lr')):
            piv, ft = p.legs[sd]
            fcurves(piv, 'rotation_euler', np.radians(np.stack([Z, c(l), Z], 1)))
            fcurves(piv, 'scale', np.stack([Z + 1, Z + 1, np.clip(1 + c(l + 'z') + c('bz') / 0.115 * 0.9, 0.35, 1.8)], 1))
            fcurves(ft, 'rotation_euler', np.radians(np.stack([Z, -c(l) * 0.8 + c(l + 'f'), Z], 1)))
        for nm, ob in (('fan', p.fan), ('beak', p.beak), ('snout', p.snout)):
            fcurves(ob, 'scale', np.stack([self.on(nm)] * 3, 1))
        t = self.on('tail'); fcurves(p.tail, 'scale', np.stack([t, np.maximum(t, 0.3), np.maximum(t, 0.3)], 1) if t.max() > 0.01 else np.full((N, 3), 0.001))
        for i, k in enumerate(p.sickles):
            fcurves(k, 'scale', np.stack([self.on('sickle' + 'lr'[i])] * 3, 1))
            fcurves(k, 'rotation_euler', np.radians(np.stack([Z, c('sk') + c('sk' + 'lr'[i]), Z], 1)))
        return self

    parts = None

    def on(self, n):
        return np.maximum(self.parts.get(n, np.zeros(self.N)), 0.001)

    def have(self, **k):
        """Initial part state: have(beak=1, wings=1, ...)"""
        self.parts = {n: np.full(self.N, float(k.get(n, 0))) for n in ('beak', 'snout', 'fan', 'tail', 'wings', 'arms', 'sicklel', 'sickler')}
        return self

    def pop(self, n, f, to=1.0, dur=3, over=1.28, settle=7):
        a = self.parts[n]
        v0 = a[max(0, min(self.N - 1, f - 1))]
        for g in range(max(0, f), self.N):
            t = g - f + 1
            if to < v0:
                a[g] = max(to, v0 + (to - v0) * min(1, t / dur))
            elif t <= dur:
                a[g] = v0 + (to * over - v0) * (t / dur)
            elif t <= dur + settle:
                u = (t - dur) / settle
                a[g] = to * (1 + (over - 1) * math.exp(-3.2 * u) * math.cos(u * math.pi * 1.5))
            else:
                a[g] = to
        return self


def hero_cam(act, tab, lens=32, fstop=4.0, smooth=2.3, shakes=(), extra=None):
    """Continuous camera that travels WITH the hero, in polar coordinates round him (never through him).
    tab: (frame, azimuth from his front [+ = his left], frame height in hero units, camera height above look point,
          look height, look forward[, lens]). All in hero units except lens; frame height 0.7 = whole standing pigeon."""
    N = act.N
    F = np.arange(N, dtype=float)
    k = [t[0] for t in tab]
    col = lambda i, d=None: gauss(np.interp(F, k, [(t[i] if len(t) > i and t[i] is not None else d) for t in tab]), smooth)
    az, fh, ch, lz, lf, ln = col(1), col(2), col(3), col(4), col(5), col(6, lens)
    S = gauss(act.sz, 3.0) if act.sz.max() / act.sz.min() < 1.05 else gauss(act.camsize if hasattr(act, 'camsize') else act.sz, 5.0)
    raw = np.array([t[5] for t in tab], float); rz = np.array([t[4] for t in tab], float); rf = np.array([t[2] for t in tab], float)
    sn = np.array([act.parts['snout'][int(max(0, min(N - 1, t[0])))] > 0.5 for t in tab]) if act.parts else np.zeros(len(tab), bool)   # snout makes the head longer
    auto = np.where(rz >= 0.24, np.interp(rf, [0.3, 0.62], [0.15, 0.03]) + sn * np.interp(rf, [0.3, 0.7], [0.05, 0.03]), 0.02)      # portrait frame: keep him in the middle
    lf = gauss(np.interp(F, k, np.where((raw >= 0.17) | (raw < 0) | ((rz < 0.24) & (raw >= 0.1)) | (rz < 0.11), raw, auto)), smooth)
    fh = gauss(np.interp(F, k, np.where((rf >= 0.5) & (rf < 1.15), rf * 1.18, rf)), smooth)
    az = az + 2.2 * np.sin(2 * np.pi * F / 56 + 1.0); fh = fh * (1 + 0.018 * np.sin(2 * np.pi * F / 47))   # never locked off
    bpy.context.scene['macro'] = [float(v) for v in ((fh < 0.45) & (lz < 0.262)).astype(float)]          # detail close-ups: head may leave the frame
    X, Y, G = gauss(act.X, 3.0), gauss(act.Y, 3.0), gauss(act.G + act.Zr * 0.6, 2.5)
    HD = np.radians(gauss(act.HD, 4.0))
    lx, ly, lz_ = X + np.cos(HD) * lf * S, Y + np.sin(HD) * lf * S, G + lz * S
    if extra is not None:                       # other focus: (frames, weight, world xyz)
        for pts, w in extra:
            w = gauss(np.interp(F, [q[0] for q in w], [q[1] for q in w]), 2.0)
            P = np.array([pts(f) if callable(pts) else pts for f in range(N)])
            lx, ly, lz_ = lx + (P[:, 0] - lx) * w, ly + (P[:, 1] - ly) * w, lz_ + (P[:, 2] - lz_) * w
    d = np.maximum(fh * S * ln / 36.0, 0.16)
    a = HD + np.radians(az)
    cam = Cam(lens, fstop)
    fcurves(cam.rig, 'location', np.stack([lx + np.cos(a) * d, ly + np.sin(a) * d, np.maximum(lz_ + ch * S, G + 0.045 * S)], 1))
    fcurves(cam.tgt, 'location', np.stack([lx, ly, lz_], 1))
    fcurves(cam.cam.data, 'lens', ln)
    for (f, amp, n) in shakes:
        cam.shake(int(f), amp, n)
    cam.cam.data.clip_start = 0.02
    return cam
