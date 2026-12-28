"""Compose the fox Short (1080x1920): 3D frames + hook text, one-word captions, yellow badges + audio/mix.wav.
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
STEP = int(sys.argv[sys.argv.index('--step') + 1]) if '--step' in sys.argv else 2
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
    if icon == '⚠️':                                  # our own red warning sign: easy to see on yellow
        ic = Image.new('RGBA', (292, 256), (0, 0, 0, 0)); q = ImageDraw.Draw(ic); q.polygon([(146, 6), (286, 250), (6, 250)], fill=(214, 36, 30)); q.rounded_rectangle((132, 84, 160, 176), 12, fill=(255, 255, 255)); q.ellipse((130, 194, 162, 226), fill=(255, 255, 255)); ic = ic.resize((82, 72), Image.LANCZOS)
    elif icon == '🦴':
        ic = emoji(icon, 64); m = Image.new('RGBA', (ic.width + 12, ic.height + 12), (0, 0, 0, 0)); a = ic.getchannel('A').filter(ImageFilter.MaxFilter(3))
        for x in range(0, 13, 3):
            for y in range(0, 13, 3): m.paste((60, 40, 10, 255), (x, y), a) if (x - 6) ** 2 + (y - 6) ** 2 <= 37 else None
        m.alpha_composite(ic, (6, 6)); ic = m
    else: ic = emoji(icon, 64)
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
def tries_img(n, lost):
    """Score card: TRY n with three teeth marks, n of them crossed out."""
    w, h = 520, 132; im = Image.new('RGBA', (w + 14, h + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((8, 12, w + 8, h + 12), 40, fill=(30, 10, 10, 140)); d.rounded_rectangle((4, 4, w + 2, h + 2), 40, fill=(255, 255, 255), outline=(40, 24, 20), width=7)
    t = outlined('TRIES' if not n else f'TRY {n}', 66, (40, 24, 20), stroke=0); im.alpha_composite(t, (34, (h - t.height) // 2 + 3))
    for k in range(3):
        x = 292 + 74 * k; d.rounded_rectangle((x, 38, x + 58, 98), 14, fill=(255, 206, 46) if k == n - 1 else (240, 232, 222), outline=(40, 24, 20), width=5)
        if k < lost: d.line((x + 12, 50, x + 46, 86), fill=(214, 36, 30), width=13); d.line((x + 46, 50, x + 12, 86), fill=(214, 36, 30), width=13)
    return im


EV = []


def ev(kind, t0, t1, **kw):
    EV.append(dict(kind=kind, t0=t0, t1=t1, **kw))


def badge(t0, icon, text, dur=1.7, y=300, x=.5):
    ev('img', t0, t0 + dur, im=pill(icon, text), x=x, y=y, pop=True)


def numb(t0, top, bottom, dur=1.8, x=0.78, y=420):
    ev('img', t0, t0 + dur, im=number_badge(top, bottom), x=x, y=y, pop=True)


def F(shot, word, k=0, end=False):
    """Second of a spoken word."""
    ws = [w for l in TL['lines'] if l['shot'] == shot for w in l['words'] if w[0].lower().strip(".,!?'") == word.lower()]; return ws[k][2 if end else 1]


# ---------------------------------------------------------------- graphics (badge list = script_review.md)
if '--notitle' not in sys.argv: ev('hook', 0.0, 2.6)                  # hook text from picture 1 (rule 1); --notitle = test version without it
def label(shot, w0, w1, warn, fix, k0=0, k1=0):
    """Warning sign on the problem, bone on the fix. Nothing else is ever written on the picture."""
    if warn: badge(F(shot, w0, k0), '⚠️', warn, 1.25, y=230)
    if fix: badge(F(shot, w1, k1), '🦴', fix, 1.25, y=230)
label('f2_claws', 'bad', 'needles', 'BAD CLAWS', 'SHARP CLAWS')
label('f3_small', 'heavy', 'small', 'TOO HEAVY', 'SMALL BODY')
label('f4_legs', 'shake', 'short', 'LONG LEGS', 'SHORT LEGS')
label('f5_tail', 'tips', 'long', 'TIPS OVER', 'LONG TAIL')
label('f6_feet', 'way', 'bendy', 'STUCK UP HERE', 'BENDY FEET')
badge(F('f8_name', 'miacis'), '🦊', 'MIACIS', 1.6, y=230)
C_ = lambda d, f=0: 0
POP = {}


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
        _capcache[word] = outlined(word.upper().strip('.,!?'), 88, (255, 255, 255), stroke=11)
    return _capcache[word]


# ---------------------------------------------------------------- frame source
TOTAL = round(TL['duration'] * FPS)


PARTS = sys.argv[sys.argv.index('--parts') + 1] if '--parts' in sys.argv else None    # folder of full-size clips: read straight from the videos (saves 3 GB of disk)
_pipe = {'g': None, 'p': None}


def from_parts(g):
    """Picture g out of the clips listed in parts.txt; runs forward, one ffmpeg per clip."""
    for l in open(os.path.join(ROOT, 'parts.txt')).read().split():
        c, a, b = l.split(',')[:3]; a, b = int(a), int(b)
        if a <= g < b: break
    else: raise SystemExit(f'no part holds picture {g}')
    if _pipe['g'] != g or _pipe['c'] != c:
        if _pipe['p']: _pipe['p'].stdout.close(); _pipe['p'].wait()
        _pipe['p'] = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', os.path.join(ROOT, PARTS, c + '.mp4'), '-vf', f'select=gte(n\\,{g - a})', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    d = _pipe['p'].stdout.read(W * H * 3)
    if len(d) != W * H * 3: raise SystemExit(f'picture {g} missing in {c}')
    _pipe.update(g=g + 1, c=c)
    return Image.frombytes('RGB', (W, H), d)


def src(g):
    """One long row of pictures v_0000 ... ; the preview has every 2nd one."""
    if PARTS: return from_parts(g)
    p = os.path.join(ROOT, PREV or FRAMES, f'v_{g // STEP * STEP if PREV else g:04d}.png')
    if not os.path.exists(p) and '--still' in sys.argv: return Image.new('RGB', (W, H), (120, 170, 190))
    return Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS)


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
        elif e['kind'] == 'tries':
            n = e['n']; q = t - (e['t1'] - .50); stamp = 0 < n < 3 and q >= 0; im = tries_img(n, n if stamp else max(0, n - 1)); k = min(1, age / .12) * (1 + .22 * (max(0, 1 - q / .15) if stamp else 0)) * min(1, (e['t1'] - t) / .10 + .05); im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.BICUBIC); im = im.rotate(5 * math.sin(age * 45) * max(0, 1 - (q if stamp else age) / .3), Image.BICUBIC, expand=True)
            fr.alpha_composite(im, (int(W / 2 - im.width / 2), int(230 - im.height / 2)))
        elif e['kind'] == 'hook':                     # readable on frame 0; jumps on the snap
            sc = 1.0 + .10 * max(0, 1 - age / .25); T0 = 10 / FPS; j = T0 <= t < T0 + .35
            dy = int(-30 * math.sin((t - T0) * 55) * (1 - (t - T0) / .35)) if j else 0; dy -= int(700 * max(0, (t - e['t1'] + .14) / .14) ** 2)
            for txt, sz, st, y in (('CROCODILES', 168, 20, 60), ('CAN RUN?', 168, 20, 225)):
                im = outlined(txt, sz, YEL, stroke=st); s = sc * min(1, (W - 90) / im.width); im = im.resize((int(im.width * s), int(im.height * s)), Image.BICUBIC); yy = y + dy
                if yy > -im.height: fr.alpha_composite(im, ((W - im.width) // 2, max(0, yy)) if yy >= 0 else ((W - im.width) // 2, 0), (0, 0 if yy >= 0 else -yy))
    c = cap_at(t)
    if c:
        im = cap_img(c[0]); a_ = t - c[1]; s = 1 + .16 * max(0, 1 - max(0, a_) / .10)
        if s > 1.01: im = im.resize((int(im.width * s), int(im.height * s)), Image.BICUBIC)
        fr.alpha_composite(im, ((W - im.width) // 2, int(H * .745 - im.height / 2)))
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
             '-preset', 'slow', '-crf', os.environ.get('CRF', '17'), '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', f'out/{name}.mp4']
        p = subprocess.Popen(c, stdin=subprocess.PIPE)
        for g in range(g0, g1):
            p.stdin.write(render(g).tobytes())
        p.stdin.close(); p.wait(); print('RANGE', name, g1 - g0); sys.exit(0)
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-i', 'audio/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
           '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', 'out/fox_short.mp4']
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for g in range(TOTAL):
        p.stdin.write(render(g).tobytes())
    p.stdin.close()
    p.wait()
    print('COMPOSED', TOTAL)
