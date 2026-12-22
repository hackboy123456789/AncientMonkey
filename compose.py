"""Compose the duck Short (1080x1920): 3D frames + hook text, one-word captions, yellow badges, wipes + audio/mix.wav.
usage: python3 compose.py --prev prev [--still t1,t2] [--range a,b,name]"""
import functools, json, os, sys, math, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
TL = json.load(open('timeline.json'))
FPS = 24
W, H = 1080, 1920
F_CAP = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
F_HAND = os.path.join(ROOT, 'fonts', 'PatrickHand-Regular.ttf')
F_EMO = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
FRAMES = sys.argv[sys.argv.index('--frames') + 1] if '--frames' in sys.argv else os.path.join(ROOT, 'frames')
ROUGH = '--rough' in sys.argv
PREV = sys.argv[sys.argv.index('--prev') + 1] if '--prev' in sys.argv else None        # folder of 12 fps preview frames, all shots
YEL = (255, 206, 46)
SH = {s['id']: s for s in TL['shots']}
_W = [(w[0], w[1], w[2], s['id']) for s in TL['shots'] for l in s['lines'] for w in l['words']]
WORDS = []                                       # 'T.' + 'rex' is shown as one word
for q in _W:
    if q[0].lower().startswith('rex') and WORDS and WORDS[-1][0] == 'T.': WORDS[-1] = ('T. rex', WORDS[-1][1], q[2], q[3])
    else: WORDS.append(q)


def W_(sid, w, occ=1, end=False):
    n = 0
    for x, a, b, s in WORDS:
        if s == sid and x.lower().strip(".,!?'").startswith(w.lower()):
            n += 1
            if n == occ:
                return b if end else a
    raise KeyError((sid, w, occ))


def font(p, n):
    return ImageFont.truetype(p, n)


def emoji(ch, size):
    f = ImageFont.truetype(F_EMO, 109)
    im = Image.new('RGBA', (136, 128), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), ch, font=f, embedded_color=True)
    im = im.crop(im.getbbox())
    return im.resize((int(size * im.width / im.height), size), Image.LANCZOS)


def outlined(text, size, fill=(255, 255, 255), path=F_CAP, stroke=10, stroke_fill=(0, 0, 0)):
    f = font(path, size)
    d0 = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    x0, y0, x1, y1 = d0.textbbox((0, 0), text, font=f, stroke_width=stroke)
    im = Image.new('RGBA', (x1 - x0 + 8, y1 - y0 + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - x0, 4 - y0), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    return im


def pill(icon, text):
    """Yellow rounded badge with a dark outline, an emoji icon and bold dark text (our own design)."""
    t = outlined(text, 54, (40, 30, 10), stroke=0)
    ic = emoji(icon, 58)
    w, h = ic.width + t.width + 70, 96
    im = Image.new('RGBA', (w + 12, h + 12), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 10, w + 6, h + 10), 48, fill=(60, 40, 10, 140))
    d.rounded_rectangle((4, 4, w + 2, h + 2), 48, fill=YEL, outline=(70, 45, 10), width=6)
    im.alpha_composite(ic, (30, (h - ic.height) // 2 + 4))
    im.alpha_composite(t, (30 + ic.width + 16, (h - t.height) // 2 + 4))
    return im


def number_badge(top, bottom):
    r = 112
    im = Image.new('RGBA', (2 * r + 16, 2 * r + 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((10, 14, 2 * r + 10, 2 * r + 14), fill=(60, 40, 10, 140))
    d.ellipse((6, 6, 2 * r + 6, 2 * r + 6), fill=YEL, outline=(70, 45, 10), width=7)
    a = outlined(top, 84 if len(top) <= 3 else 64, (40, 30, 10), stroke=0)
    b = outlined(bottom, 34, (40, 30, 10), stroke=0)
    im.alpha_composite(a, (r + 6 - a.width // 2, r - a.height // 2 - 14))
    im.alpha_composite(b, (r + 6 - b.width // 2, r + 34))
    return im


EV = []


def ev(kind, t0, t1, **kw):
    EV.append(dict(kind=kind, t0=t0, t1=t1, **kw))


def badge(t0, icon, text, dur=1.7, y=300):
    ev('img', t0, t0 + dur, im=pill(icon, text), x=0.5, y=y, pop=True)


def numb(t0, top, bottom, dur=1.8, x=0.78, y=420):
    ev('img', t0, t0 + dur, im=number_badge(top, bottom), x=x, y=y, pop=True)


def at(d, f):
    return TL['shots'][d - 1]['start'] + f / FPS


# ---------------------------------------------------------------- graphics (badge list = script_review.md)
ev('hook', 0.0, at(1, 49))
badge(at(1, 62), '⏰', '95 MILLION YEARS EARLY', 39 / FPS)
badge(at(3, 168), '🦷', "GRAB, DON'T CHEW", 19 / FPS)
ev('pointer', at(3, 163), at(3, 184), text='CONE TEETH', tx=.80, ty=.515, cx=.72, cy=.600)
badge(at(4, 96), '🦴', 'DENSE BONES = LESS FLOAT', 26 / FPS)
badge(at(6, 113), '👗', 'PROBABLY FASHION', 31 / FPS)
badge(at(7, 114), '🦖', 'SPINOSAURUS', 24 / FPS)
numb(at(7, 139), '14', 'METERS', 27 / FPS, x=.80, y=430)
badge(at(9, 78), '❓', 'WHAT DO WE EVOLVE NEXT?', 34 / FPS)
WN = 14
C_ = lambda d, f=0: round(at(d, f) * FPS)
CUTS = [(C_(2), 'fern', 0), (C_(3), 'flash', 0), (C_(4), 'wave', 0), (C_(5), 'flash', 0), (C_(5, 76), 'wave', 1), (C_(7), 'flash', 0), (C_(8), 'fern', 1), (C_(9), 'trunk', 0)]
POP = {C_(4, 77): .55, C_(4, 78): .85, C_(4, 79): .35, C_(4, 118): .5, C_(4, 119): .7, C_(4, 120): .25, C_(7, 113): .6, C_(7, 114): .3, C_(9, 66): .8, C_(9, 67): .45, C_(9, 68): .2}      # X-ray on / off, big transformation, Sahara
FLASH = dict(flash=(255, 252, 240))


@functools.lru_cache(None)
def wipe_img(kind, i, flip):
    if kind == 'wave':                            # a sheet of water washes up past the lens, the cut sits behind it
        im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); u = i / (WN - 1); top = H * 1.15 - u * H * 2.45; bot = top + H * 1.28
        def edge(y, a, ph): return [(x, y + a * math.sin(x / 150 + ph) + a * .5 * math.sin(x / 61 + ph * 2)) for x in range(-20, W + 40, 20)]
        t_ = edge(top, 60, i * .8); b_ = edge(bot, 70, 2 + i * .7)
        d.polygon(t_ + b_[::-1], fill=(24, 128, 158, 255)); d.polygon(edge(top + 150, 50, 1 + i * .8) + edge(top + 420, 60, 3 + i * .6)[::-1], fill=(52, 168, 190, 255)); d.polygon(edge(bot - 420, 60, i * .9) + edge(bot - 260, 50, 1 + i)[::-1], fill=(18, 104, 138, 255))
        d.line(t_, fill=(235, 252, 255, 255), width=34); d.line(b_, fill=(215, 246, 252, 255), width=22)
        r = __import__('random').Random(5)
        for _ in range(60): x, y, q = r.uniform(0, W), r.uniform(top - 170, bot), r.uniform(5, 26); d.ellipse((x - q, y - q, x + q, y + q), fill=(225, 248, 255, 230))
        return im.filter(ImageFilter.GaussianBlur(3))
    im = Image.open(f'wipes/{kind}/{i:04d}.png').convert('RGBA').resize((W, H), Image.LANCZOS)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im


# ---------------------------------------------------------------- captions: ONE word at a time
def cap_at(t):
    cur = None
    for x, a, b, s in WORDS:
        if a - 0.02 <= t:
            cur = (x, a, b)
        else:
            break
    if cur and t <= cur[2] + 0.25:
        return cur
    return None


_capcache = {}


def cap_img(word):
    if word not in _capcache:
        _capcache[word] = outlined(word.upper().strip('.,!?'), 150 if word.startswith('Quack') else 88, YEL if word.startswith('Quack') else (255, 255, 255), stroke=11)
    return _capcache[word]


# ---------------------------------------------------------------- frame source
SHOTS = [(round(s['start'] * FPS), round(s['end'] * FPS), s['id']) for s in TL['shots']]
TOTAL = round(TL['duration'] * FPS)


def src(g):
    for f0, f1, sid in SHOTS:
        if f0 <= g < f1:
            f = g - f0; p = os.path.join(ROOT, PREV or 'frames', f'{sid}_{f // 2 * 2 if PREV else f:04d}.png')
            if not os.path.exists(p) and '--still' in sys.argv: return Image.new('RGB', (W, H), (120, 170, 190))
            return Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS)
    raise SystemExit(f'no frame {g}')


def render(g):
    t = (g + .001) / FPS
    fr = src(g)
    for f0, kind, _ in CUTS:
        i = g - f0
        if kind in FLASH and -5 <= i < 7:
            z = 1 + (.09 * (i + 6) ** 1.35 / 2.2 if i < 0 else .30 * (1 - i / 7) ** 3)
            w_, h_ = W / z, H / z; x_, y_ = (W - w_) / 2, (H - h_) * .42
            fr = fr.resize((W, H), Image.BICUBIC, box=(x_, y_, x_ + w_, y_ + h_))
            al = {-2: .25, -1: .70, 0: .92, 1: .55, 2: .28, 3: .10}.get(i, 0)
            if al: fr = Image.blend(fr, Image.new('RGB', (W, H), FLASH[kind]), al)
    if g in POP: fr = Image.blend(fr, Image.new('RGB', (W, H), (240, 252, 255)), POP[g])
    fr = fr.convert('RGBA')
    d = ImageDraw.Draw(fr)
    for e in EV:
        if not (e['t0'] <= t < e['t1']):
            continue
        age = t - e['t0']
        if e['kind'] == 'img':
            im = e['im']; s = min(1.0, (W - 70) / im.width)
            if age < 0.12: s *= 0.4 + 0.75 * age / 0.12
            elif age < 0.2: s *= 1.15 - 0.15 * (age - 0.12) / 0.08
            s = min(s, (W - 20) / im.width)
            if abs(s - 1) > 1e-3: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
            fr.alpha_composite(im, (int(e['x'] * W - im.width / 2), int(e['y'] - im.height / 2)))
        elif e['kind'] == 'pointer':
            k = min(1.0, age / 0.2); lab = outlined(e['text'], 76, YEL, stroke=12); cx, cy = e['cx'] * W, e['cy'] * H; x0, y0 = cx, cy + (40 if e['ty'] * H > cy else -40); q = (x0, y0, x0 + (e['tx'] * W - x0) * k, y0 + (e['ty'] * H - y0) * k)
            d.line(q, fill=(0, 0, 0), width=14); d.line(q, fill=(255, 255, 255), width=7); fr.alpha_composite(lab, (int(cx - lab.width / 2), int(cy - lab.height / 2)))
        elif e['kind'] == 'hook':                     # readable on frame 0; jumps when he hits the pond
            sc = 1.0 + .10 * max(0, 1 - age / .25); T0 = 35 / FPS; j = T0 <= t < T0 + .35
            dy = int(-30 * math.sin((t - T0) * 55) * (1 - (t - T0) / .35)) if j else 0; dy -= int(700 * max(0, (t - e['t1'] + .14) / .14) ** 2)
            for txt, sz, st, y in (('DUCK TO', 120, 15, 130), ('SPINOSAURUS?', 118, 15, 262)):
                im = outlined(txt, sz, YEL, stroke=st); s = sc * min(1, (W - 90) / im.width); im = im.resize((int(im.width * s), int(im.height * s)), Image.BICUBIC); yy = y + dy
                if yy > -im.height: fr.alpha_composite(im, ((W - im.width) // 2, max(0, yy)) if yy >= 0 else ((W - im.width) // 2, 0), (0, 0 if yy >= 0 else -yy))
    for f0, kind, flip in CUTS:
        i = g - f0 + WN // 2
        if kind not in FLASH and 0 <= i < WN: fr.alpha_composite(wipe_img(kind, i, flip))
    c = cap_at(t)
    if c:
        im = cap_img(c[0]); a_ = t - c[1]; s = 1 + .16 * max(0, 1 - max(0, a_) / .10)
        if s > 1.01: im = im.resize((int(im.width * s), int(im.height * s)), Image.BICUBIC)
        fr.alpha_composite(im, ((W - im.width) // 2, int(H * (.47 if at(1, 57) <= t < at(1, 101) else .73) - im.height / 2)))
    return fr.convert('RGB')


if __name__ == '__main__':
    os.makedirs('out', exist_ok=True)
    if '--still' in sys.argv:
        for tt in sys.argv[sys.argv.index('--still') + 1].split(','):
            render(int(float(tt) * FPS)).save(f'out/still_{float(tt):05.1f}.jpg', quality=90)
        sys.exit(0)
    if '--range' in sys.argv:
        a, b, name = sys.argv[sys.argv.index('--range') + 1].split(',')
        g0, g1 = int(float(a) * FPS), int(float(b) * FPS)
        c = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
             '-ss', a, '-t', str(float(b) - float(a)), '-i', 'audio/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264',
             '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', f'out/{name}.mp4']
        p = subprocess.Popen(c, stdin=subprocess.PIPE)
        for g in range(g0, g1):
            p.stdin.write(render(g).tobytes())
        p.stdin.close(); p.wait(); print('RANGE', name, g1 - g0); sys.exit(0)
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-i', 'audio/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
           '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', 'out/duck_short.mp4']
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for g in range(TOTAL):
        p.stdin.write(render(g).tobytes())
    p.stdin.close()
    p.wait()
    print('COMPOSED', TOTAL)
