"""Compose the goat Short (1080x1920): 3D frames + hook text, one-word captions, yellow badges + audio/mix.wav.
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
    t = outlined(text, 62, (40, 30, 10), stroke=0)
    ic = emoji(icon, 64)
    w, h = ic.width + t.width + 74, 108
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


@functools.lru_cache(None)
def clock_img(n, hot):
    """Small stopwatch with the seconds left."""
    r = 78; im = Image.new('RGBA', (2 * r + 24, 2 * r + 46), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx, cy = r + 12, r + 34; ring = (226, 52, 40) if hot else (40, 34, 30)
    d.rounded_rectangle((cx - 13, 2, cx + 13, 34), 6, fill=ring); d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255), outline=ring, width=12); a = 360 * n / 40
    if n: d.pieslice((cx - r + 15, cy - r + 15, cx + r - 15, cy + r - 15), -90, -90 + a, fill=(255, 190, 170) if hot else (255, 222, 120))
    t = outlined(str(n), 78, ring if hot else (30, 24, 20), stroke=0); im.alpha_composite(t, (cx - t.width // 2, cy - t.height // 2)); return im


EV = []


def ev(kind, t0, t1, **kw):
    EV.append(dict(kind=kind, t0=t0, t1=t1, **kw))


def badge(t0, icon, text, dur=1.7, y=300, x=.5):
    ev('img', t0, t0 + dur, im=pill(icon, text), x=x, y=y, pop=True)


def numb(t0, top, bottom, dur=1.8, x=0.78, y=420):
    ev('img', t0, t0 + dur, im=number_badge(top, bottom), x=x, y=y, pop=True)


def at(d, f):
    return TL['shots'][d - 1]['start'] + f / FPS


# ---------------------------------------------------------------- graphics (badge list = script_review.md)
ev('hook', 0.0, at(1, 46))
ev('clock', at(2, 117), at(8, 14))                                                   # the promise: 40 -> 0, T. rex runs on zero
badge(at(3, 45), '🎁', 'FREE BONUS HORN', 24 / FPS)
badge(at(4, 84), '⚖️', '6 TO 9 TONS', 32 / FPS)
badge(at(5, 72), '🦷', 'TEETH IN STACKS', 30 / FPS, y=205, x=.41)
badge(at(6, 61), '🛡️', 'SOLID BONE', 32 / FPS)
badge(at(7, 146), '🩹', 'HEALED BITE', 17 / FPS)
badge(at(7, 231), '🦖', 'TRICERATOPS', 38 / FPS)
numb(at(7, 247), '8', 'METERS', 22 / FPS, x=.17, y=470)
C_ = lambda d, f=0: round(at(d, f) * FPS)
POP = {C_(7, 38): .55, C_(7, 39): .20, C_(7, 87): .60, C_(7, 88): .30}      # crunch, museum camera. Scene changes live in the 3D world (blender/pas.py)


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
        _capcache[word] = outlined(word.upper().strip('.,!?'), 150 if word.startswith('Meh') else 88, YEL if word.startswith('Meh') else (255, 255, 255), stroke=11)
    return _capcache[word]


# ---------------------------------------------------------------- frame source
SHOTS = [(round(s['start'] * FPS), round(s['end'] * FPS), s['id']) for s in TL['shots']]
TOTAL = round(TL['duration'] * FPS)


def src(g):
    for f0, f1, sid in SHOTS:
        if f0 <= g < f1:
            f = g - f0; p = os.path.join(ROOT, PREV or FRAMES, f'{sid}_{f // 2 * 2 if PREV else f:04d}.png')
            if not os.path.exists(p) and '--still' in sys.argv: return Image.new('RGB', (W, H), (120, 170, 190))
            return Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS)
    raise SystemExit(f'no frame {g}')


def render(g):
    t = (g + .001) / FPS
    fr = src(g)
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
        elif e['kind'] == 'clock':
            left = max(0, math.ceil(40 - age - 1e-3)); beat = age % 1; u = min(1, max(0, (age - .75) / .35)); u = u * u * (3 - 2 * u); hot = left <= 5; k = 2.3 * (1 - u) + u; k *= min(1, age / .12) if age < .12 else 1; k *= 1 + (.16 if hot else .05) * max(0, 1 - beat / .2)
            if left == 0: k *= 1 + .35 * max(0, 1 - (age - 40) / .25); k *= max(.02, 1 - max(0, (age - 40.42) / .16))
            im = clock_img(left, hot); im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.BICUBIC)
            if left == 0 or hot: im = im.rotate(7 * math.sin(age * 40) * max(0, 1 - beat / .35), Image.BICUBIC)
            x, y = W * (.5 + .37 * u), 560 - 395 * u; fr.alpha_composite(im, (int(min(W - im.width, max(0, x - im.width / 2))), int(max(0, y - im.height / 2))))
        elif e['kind'] == 'hook':                     # readable on frame 0; jumps on the big slurp
            sc = 1.0 + .10 * max(0, 1 - age / .25); T0 = 28 / FPS; j = T0 <= t < T0 + .35
            dy = int(-30 * math.sin((t - T0) * 55) * (1 - (t - T0) / .35)) if j else 0; dy -= int(700 * max(0, (t - e['t1'] + .14) / .14) ** 2)
            for txt, sz, st, y in (('GOAT TO', 120, 15, 130), ('TRICERATOPS?', 118, 15, 262)):
                im = outlined(txt, sz, YEL, stroke=st); s = sc * min(1, (W - 90) / im.width); im = im.resize((int(im.width * s), int(im.height * s)), Image.BICUBIC); yy = y + dy
                if yy > -im.height: fr.alpha_composite(im, ((W - im.width) // 2, max(0, yy)) if yy >= 0 else ((W - im.width) // 2, 0), (0, 0 if yy >= 0 else -yy))
    c = cap_at(t)
    if c:
        im = cap_img(c[0]); a_ = t - c[1]; s = 1 + .16 * max(0, 1 - max(0, a_) / .10)
        if s > 1.01: im = im.resize((int(im.width * s), int(im.height * s)), Image.BICUBIC)
        fr.alpha_composite(im, ((W - im.width) // 2, int(H * (.775 if t < at(1, 20) or at(5, 43) <= t < at(5, 103) else .73) - im.height / 2)))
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
           '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', 'out/turtle_short.mp4']
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for g in range(TOTAL):
        p.stdin.write(render(g).tobytes())
    p.stdin.close()
    p.wait()
    print('COMPOSED', TOTAL)
