"""Per-frame comedic compositor: frames/<shot>/NNNN.png -> zooms, shakes, freezes, meme stamps, emoji,
word-by-word highlighted captions -> ffmpeg (+ audio/mix.wav) -> out/quetzalcoatlus.mp4

python3 post/compose.py [--from SEC] [--to SEC] [--out FILE] [--nocap]"""
import json, os, sys, math, subprocess, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
TL = json.load(open('timeline.json'))
FPS = 24
W_, H_ = 1920, 1080
SHOTS = TL['shots']
F_BLACK = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
F_CAP = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
F_EMO = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
args = sys.argv[1:]
opt = {a: args[i + 1] for i, a in enumerate(args) if a.startswith('--') and i + 1 < len(args) and not args[i + 1].startswith('--')}
T_FROM = float(opt.get('--from', 0))
T_TO = float(opt.get('--to', TL['duration']))
OUT = opt.get('--out', 'out/quetzalcoatlus.mp4')
NOCAP = '--nocap' in args

SH = {s['id']: s for s in SHOTS}
WORDS = []  # (word, start, end, shot)
for s in SHOTS:
    for l in s['lines']:
        for w in l.get('words', []):
            WORDS.append((w[0], w[1], w[2], s['id']))


def W(sid, w, occ=1, end=False):
    n = 0
    for x, a, b, s in WORDS:
        if s == sid and x.lower().strip('.,!?').startswith(w.lower()):
            n += 1
            if n == occ:
                return b if end else a
    raise KeyError((sid, w, occ))


def S0(sid):
    return SH[sid]['start']


def S1(sid):
    return SH[sid]['end']


def TF(sid, f):
    return (round(S0(sid) * FPS) + f) / FPS


# ------------------------------------------------------------------ text rendering
_fc = {}


def font(path, size):
    k = (path, size)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(path, size)
    return _fc[k]


def is_emoji(c):
    o = ord(c)
    return o >= 0x1F000 or 0x2190 <= o <= 0x2BFF or o in (0x2702, 0x2705, 0x2708, 0x2709, 0x270A, 0x270B, 0x2728, 0x274C, 0x2753, 0x2757, 0x26A1, 0x26FA, 0x2614, 0x2602, 0x23F0)


def emoji_img(ch, size):
    f = font(F_EMO, 109)
    im = Image.new('RGBA', (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 10), ch, font=f, embedded_color=True)
    bb = im.getbbox() or (0, 0, 1, 1)
    im = im.crop(bb)
    s = size / 109 * 1.05
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)


def rich(text, size, fill=(255, 255, 255), stroke=None, stroke_fill=(0, 0, 0), path=F_BLACK, shadow=True):
    """Text with inline emoji -> RGBA image."""
    stroke = max(2, size // 9) if stroke is None else stroke
    segs = []
    buf = ''
    for c in text:
        if c in '️‍':
            continue
        if is_emoji(c):
            if buf:
                segs.append(('t', buf))
                buf = ''
            segs.append(('e', c))
        else:
            buf += c
    if buf:
        segs.append(('t', buf))
    f = font(path, size)
    parts = []
    for kind, v in segs:
        if kind == 't':
            bb = f.getbbox(v, stroke_width=stroke)
            im = Image.new('RGBA', (bb[2] - bb[0] + 4, int(size * 1.35) + 2 * stroke), (0, 0, 0, 0))
            ImageDraw.Draw(im).text((2 - bb[0], stroke), v, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
            parts.append(im)
        else:
            e = emoji_img(v, int(size * 1.05))
            pad = Image.new('RGBA', (e.width + size // 8, int(size * 1.35) + 2 * stroke), (0, 0, 0, 0))
            pad.alpha_composite(e, (size // 16, max(0, (pad.height - e.height) // 2 - size // 12)))
            parts.append(pad)
    wsum = sum(p.width for p in parts)
    h = max(p.height for p in parts)
    out = Image.new('RGBA', (wsum + 20, h + 20), (0, 0, 0, 0))
    x = 10
    for p in parts:
        out.alpha_composite(p, (x, 10 + (h - p.height) // 2))
        x += p.width
    if shadow:
        a = out.split()[3]
        sh = Image.new('RGBA', out.size, (0, 0, 0, 0))
        sh.putalpha(a.filter(ImageFilter.GaussianBlur(size / 14)).point(lambda v: int(v * 0.6)))
        base = Image.new('RGBA', (out.width + 8, out.height + 8), (0, 0, 0, 0))
        base.alpha_composite(sh, (6, 8))
        base.alpha_composite(out, (0, 0))
        out = base
    return out


def multiline(lines_, gap=0):
    ims = [l if isinstance(l, Image.Image) else rich(*l) for l in lines_]
    w = max(i.width for i in ims)
    h = sum(i.height for i in ims) + gap * (len(ims) - 1)
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    y = 0
    for i in ims:
        out.alpha_composite(i, ((w - i.width) // 2, y))
        y += i.height + gap
    return out


def boxed(im, pad=24, color=(15, 15, 18, 215), radius=26, outline=None):
    out = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    d.rounded_rectangle((0, 0, out.width - 1, out.height - 1), radius, fill=color, outline=outline, width=6 if outline else 0)
    out.alpha_composite(im, (pad, pad))
    return out


# ------------------------------------------------------------------ special graphics
def group_chat():
    w, h = 560, 760
    im = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, w + 20, h + 20), 60, fill=(20, 20, 24, 255), outline=(70, 70, 80, 255), width=8)
    d.rounded_rectangle((40, 40, w, h), 44, fill=(242, 242, 247, 255))
    d.rectangle((40, 84, w, 170), fill=(250, 250, 252, 255))
    d.rounded_rectangle((40, 40, w, 120), 44, fill=(250, 250, 252, 255))
    im.alpha_composite(rich('DINO SQUAD 🦖', 34, (20, 20, 20), 0, shadow=False), (150, 92))
    im.alpha_composite(rich('Trike, Rex, Steggy +46', 20, (120, 120, 130), 0, shadow=False, path=F_CAP), (165, 135))
    msgs = [('Trike', 'party at the swamp tonight 🎉', False), ('Rex', 'ill bring snacks 🍖', False),
            ('Steggy', 'is the tall weird one coming?', False), ('Trike', 'who??', False), ('Rex', 'lol no 😂', False)]
    y = 200
    for who, txt, me in msgs:
        t = rich(txt, 26, (20, 20, 20), 0, shadow=False, path=F_CAP)
        n = rich(who, 18, (110, 110, 120), 0, shadow=False, path=F_CAP)
        im.alpha_composite(n, (70, y))
        bw = t.width + 30
        d.rounded_rectangle((60, y + 30, 60 + bw, y + 30 + t.height + 4), 24, fill=(228, 228, 234, 255))
        im.alpha_composite(t, (75, y + 32))
        y += t.height + 52
    ban = rich('Quetz was not added 🚫', 26, (200, 40, 40), 0, shadow=False, path=F_CAP)
    im.alpha_composite(ban, ((w + 40 - ban.width) // 2, h - 40))
    return im


def pool_noodle():
    im = Image.new('RGBA', (900, 220), (0, 0, 0, 0))
    a = np.zeros((220, 900, 4), np.float32)
    yy = np.arange(220)[:, None]
    shade = 0.55 + 0.45 * np.sin(np.clip((yy - 30) / 160, 0, 1) * np.pi)
    a[30:190, 60:840, 0] = 1.0 * shade[30:190]
    a[30:190, 60:840, 1] = 0.35 * shade[30:190]
    a[30:190, 60:840, 2] = 0.75 * shade[30:190]
    a[30:190, 60:840, 3] = 1
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8), 'RGBA')
    d = ImageDraw.Draw(im)
    d.ellipse((790, 30, 890, 190), fill=(255, 120, 210, 255), outline=(150, 40, 120, 255), width=4)
    d.ellipse((828, 92, 852, 128), fill=(140, 30, 100, 255))
    d.ellipse((10, 30, 110, 190), fill=(230, 80, 180, 255))
    return im


def scorecards():
    cards = []
    for sc_ in ('9.8', '9.7', '10'):
        c = Image.new('RGBA', (170, 130), (0, 0, 0, 0))
        d = ImageDraw.Draw(c)
        d.rounded_rectangle((0, 0, 169, 129), 14, fill=(250, 250, 250, 255), outline=(30, 30, 30, 255), width=5)
        t = rich(sc_, 64, (20, 20, 20), 0, shadow=False)
        c.alpha_composite(t, ((170 - t.width) // 2, (130 - t.height) // 2))
        cards.append(c)
    out = Image.new('RGBA', (3 * 190, 130), (0, 0, 0, 0))
    for i, c in enumerate(cards):
        out.alpha_composite(c, (i * 190, 0))
    return multiline([out, rich('JUDGES', 34, (255, 230, 60))], 6)


def title_card():
    top = rich('WHY IT SUCKED TO BE A', 62, (255, 255, 255))
    big = rich('QUETZALCOATLUS', 150, (255, 214, 40), 14)
    return multiline([top, big], -10)


def end_card():
    return boxed(multiline([rich('QUETZALCOATLUS NORTHROPI', 58, (255, 214, 40)),
                            rich('10 m wingspan  •  head 2.5 m  •  ~250 kg', 38, (255, 255, 255), 4, path=F_CAP),
                            rich('68–66 million years ago  •  Texas 🤠', 38, (255, 255, 255), 4, path=F_CAP),
                            rich('pool noodle legend 🏆', 44, (255, 120, 210), 5)], 12), 40, (10, 10, 14, 200))


# ------------------------------------------------------------------ events
EV = []   # dicts with type, t0, t1, ...


def stamp(t0, t1, im, x=0.5, y=0.3, rot=0.0, pop=True, wiggle=0.0, fade=0.12, scale=1.0, drift=(0, 0)):
    if isinstance(im, tuple):
        im = rich(*im)
    EV.append(dict(type='stamp', t0=t0, t1=t1, im=im, x=x, y=y, rot=rot, pop=pop, wiggle=wiggle, fade=fade, scale=scale, drift=drift))


def txt(t0, t1, text, size=110, color=(255, 255, 255), **kw):
    stamp(t0, t1, rich(text, size, color), **kw)


def zoom(t0, t1, z=1.25, cx=0.5, cy=0.5, att=0.08, rel=0.1):
    EV.append(dict(type='zoom', t0=t0, t1=t1, z=z, cx=cx, cy=cy, att=att, rel=rel))


def shake(t0, dur=0.4, amp=18):
    EV.append(dict(type='shake', t0=t0, t1=t0 + dur, amp=amp))


def freeze(t0, t1):
    EV.append(dict(type='freeze', t0=t0, t1=t1))


def flash(t0, dur=0.25, col=(255, 255, 255)):
    EV.append(dict(type='flash', t0=t0, t1=t0 + dur, col=col))


def tint(t0, t1, mode='bw'):
    EV.append(dict(type='tint', t0=t0, t1=t1, mode=mode))


YEL, RED, WHT, PNK, GRN, CYN = (255, 214, 40), (240, 50, 40), (255, 255, 255), (255, 120, 210), (90, 230, 110), (90, 210, 255)

# ---- HOOK
txt(W('hook_cliff', 'giraffe'), W('hook_cliff', 'with'), '🦒 TALL', 90, YEL, x=0.74, y=0.22, rot=6)
txt(W('hook_cliff', 'fighter'), S1('hook_cliff'), '✈️ 10 METERS', 100, CYN, x=0.27, y=0.22, rot=-5)
zoom(W('hook_cliff', 'fighter'), S1('hook_cliff'), 1.12, 0.45, 0.4, 0.3)
txt(W('hook_cliff2', 'king'), S1('hook_cliff2'), '👑 KING OF THE SKY 👑', 120, YEL, y=0.22)
ff = round(W('hook_fail', 'about') * FPS) - round(S0('hook_fail') * FPS) - 6
t_imp = TF('hook_fail', ff + 16)
zoom(t_imp, S1('hook_fail'), 1.45, 0.6, 0.6, 0.06)
shake(t_imp, 0.5, 26)
txt(t_imp + 0.1, S1('hook_fail') - 0.1, 'OOF. 💀', 150, RED, x=0.3, y=0.28, rot=-8)
t_ti = W('hook_title', 'quetzalcoatlus')
stamp(t_ti - 0.1, S1('hook_title') - 0.05, title_card(), y=0.24, fade=0.2)
txt(W('hook_title', 'sucked'), S1('hook_title') - 0.05, '(it really did)', 60, WHT, x=0.5, y=0.43, rot=-3)

# ---- INTRO
txt(W('intro_name', 'problem'), W('intro_name', 'named') - 0.1, 'PROBLEM #1: THE NAME', 90, YEL, y=0.15)
stamp(W('intro_name', 'quetzalcoatlus'), W('intro_name', 'nobody', 1), rich('QUETZ-AL-CO-AT-LUS??', 100, WHT), y=0.32, rot=-3)
txt(W('intro_name', 'aztec'), W('intro_name', 'nobody', 1), '(named after an Aztec god 🐍)', 54, WHT, y=0.45)
txt(W('intro_name', 'spell'), W('intro_name', 'its'), 'KWETZALKOWATLUS ❌', 80, RED, x=0.3, y=0.25, rot=-8)
txt(W('intro_name', 'spell') + 0.35, W('intro_name', 'its'), 'QUESADILLACOATLUS ❌', 80, RED, x=0.66, y=0.4, rot=6)
txt(W('intro_name', 'say'), W('intro_name', 'its'), '🤷', 160, WHT, x=0.5, y=0.62)
t_hey = W('intro_name', 'hey')
freeze(t_hey - 0.05, S1('intro_name'))
zoom(t_hey - 0.05, S1('intro_name'), 1.3, 0.5, 0.42, 0.05)
txt(t_hey, S1('intro_name'), 'HEY, YOU. 👋', 130, YEL, y=0.2, rot=-4)
txt(W('intro_texas', 'texas', 1), W('intro_texas', 'because') - 0.1, 'TEXAS, 1971 🤠', 110, YEL, x=0.32, y=0.2, rot=-5)
txt(W('intro_texas', 'college'), W('intro_texas', 'because') - 0.1, '🎓 found by a student', 60, WHT, x=0.3, y=0.34)
txt(W('intro_texas', 'texas', 2), S1('intro_texas'), "EVERYTHING'S BIGGER IN TEXAS 🤠", 92, YEL, y=0.22, rot=-3)
zoom(W('intro_texas', 'texas', 2), S1('intro_texas'), 1.15, 0.45, 0.4, 0.1)
txt(W('intro_notdino', 'problem'), W('intro_notdino', 'not') - 0.05, 'PROBLEM #2', 90, YEL, y=0.15)
txt(W('intro_notdino', 'dinosaur'), W('intro_notdino', 'it', 2), '❌ NOT A DINOSAUR', 120, RED, y=0.22, rot=-4)
zoom(W('intro_notdino', 'dinosaur'), W('intro_notdino', 'it', 2), 1.2, 0.72, 0.45)
txt(W('intro_notdino', 'pterosaur'), W('intro_notdino', 'and', 1), '✅ PTEROSAUR (flying reptile)', 84, GRN, y=0.22)
stamp(W('intro_notdino', 'group') - 0.3, S1('intro_notdino'), group_chat(), x=0.76, y=0.5, rot=3, scale=0.95)
txt(W('intro_size', 'giraffe'), W('intro_size', 'its') - 0.1, '🦒 ~5 m  =  QUETZ ~5 m', 84, YEL, y=0.15)
txt(W('intro_size', 'head'), W('intro_size', 'and') - 0.1, 'HEAD: 2.5 m 😳', 100, YEL, x=0.62, y=0.2, rot=4)
txt(W('intro_size', 'you'), W('intro_size', 'and') - 0.1, 'YOU: 1.75 m 🧍', 80, WHT, x=0.3, y=0.36, rot=-3)
txt(W('intro_size', 'ten'), W('intro_size', 'that') - 0.1, '↔️ 10 METERS ↔️', 130, CYN, y=0.17)
zoom(W('intro_size', 'ten'), W('intro_size', 'that'), 1.1, 0.5, 0.45, 0.2)
txt(W('intro_size', 'small'), S1('intro_size'), '✈️ SMALL AIRPLANE', 100, CYN, x=0.32, y=0.17, rot=-4)
txt(W('intro_size', 'face'), S1('intro_size'), '...WITH A FACE 🙂', 100, YEL, x=0.66, y=0.32, rot=5)
txt(W('intro_weight', 'two'), W('intro_weight', 'because'), '⚖️ ~250 KG', 130, YEL, x=0.7, y=0.24, rot=5)
txt(W('intro_weight', 'hollow'), W('intro_weight', 'that'), '🦴 HOLLOW BONES', 100, WHT, x=0.3, y=0.2, rot=-4)
stamp(W('intro_weight', 'pool') - 0.1, S1('intro_weight'), pool_noodle(), x=0.5, y=0.3, rot=-6, wiggle=4)
txt(W('intro_weight', 'pool'), S1('intro_weight'), 'POOL NOODLE 🏊', 110, PNK, y=0.5, rot=3)
zoom(W('intro_weight', 'pool') - 0.1, S1('intro_weight'), 1.18, 0.5, 0.5, 0.1)

# ---- FLYING
txt(W('fly_takeoff', 'scientists'), W('fly_takeoff', 'every') - 0.1, '💪 ARM-POWERED LAUNCH', 96, YEL, y=0.16)
txt(W('fly_takeoff', 'pole'), W('fly_takeoff', 'every') - 0.1, 'like a POLE VAULTER 🤸', 80, WHT, y=0.3, rot=-3)
for k, (w_, z_) in enumerate((('every', 1.12), ('single', 1.26), ('time', 1.42))):
    t_ = W('fly_takeoff', w_)
    txt(t_, S1('fly_takeoff'), w_.upper() + '.', 150 + 20 * k, YEL if k < 2 else RED, x=0.22 + 0.28 * k, y=0.24 + 0.08 * k, rot=(-6, 4, -3)[k])
    zoom(t_, W('fly_takeoff', ('single', 'time', 'time')[k], end=k == 2) + (0.0 if k < 2 else 0.5), z_, 0.55, 0.45, 0.05, 0.05)
txt(W('fly_lunch', 'olympic'), S1('fly_lunch'), '🏅 OLYMPIC POLE VAULT', 100, YEL, y=0.15)
stamp(W('fly_lunch', 'vault'), S1('fly_lunch'), scorecards(), x=0.8, y=0.42, rot=2)
txt(W('fly_lunch', 'lunch'), S1('fly_lunch'), '...for LUNCH 🥪', 110, WHT, x=0.3, y=0.4, rot=-4)
t_f = S1('fly_fail') - 0.6
freeze(t_f, S1('fly_fail'))
zoom(t_f, S1('fly_fail'), 1.3, 0.5, 0.45, 0.05)
tint(t_f, S1('fly_fail'), 'bw')
txt(t_f, S1('fly_fail'), 'uh oh.', 120, WHT, y=0.25)
txt(W('fly_fail2', 'everyone'), S1('fly_fail2'), 'EVERYONE SAW.', 140, RED, y=0.2, rot=-3)
txt(W('fly_fail2', 'saw'), S1('fly_fail2'), '👀', 150, WHT, x=0.25, y=0.45)
txt(W('fly_fail2', 'saw') + 0.15, S1('fly_fail2'), '👀', 150, WHT, x=0.15, y=0.6)
zoom(W('fly_fail2', 'saw'), S1('fly_fail2'), 1.2, 0.6, 0.6, 0.05)
txt(W('fly_soar', 'glorious'), W('fly_soar', 'it', 3), '✨ GLORIOUS ✨', 120, YEL, y=0.2)
txt(W('fly_soar', 'ten'), W('fly_soar', 'silently'), '🪁 10-METER KITE', 90, CYN, x=0.3, y=0.2, rot=-4)
txt(W('fly_soar', 'judging'), S1('fly_soar'), '🤨 judging you.', 100, WHT, x=0.62, y=0.25, rot=4)
zoom(W('fly_soar', 'judging'), S1('fly_soar'), 1.3, 0.5, 0.45, 0.4)
ftd = round(W('fly_land', 'touchdown') * FPS) - round(S0('fly_land') * FPS) + 4
txt(W('fly_land', 'graceful'), W('fly_land', 'and') - 0.1, 'GRACEFUL TOUCHDOWN? 🦢', 90, WHT, y=0.18)
zoom(TF('fly_land', ftd), TF('fly_land', ftd) + 0.6, 1.25, 0.5, 0.55, 0.05)
shake(TF('fly_land', ftd), 0.6, 30)
txt(W('fly_land', 'controlled'), S1('fly_land'), '🚨 CONTROLLED EMERGENCY 🚨', 96, RED, y=0.2, wiggle=3)

# ---- FOOD
txt(W('food_walk', 'pelican'), W('food_walk', 'nope'), 'dive like a pelican? 🐦🌊', 80, WHT, y=0.2)
txt(W('food_walk', 'nope'), W('food_walk', 'scientists'), 'NOPE.', 190, RED, y=0.32, rot=-6)
zoom(W('food_walk', 'nope'), W('food_walk', 'scientists'), 1.2, 0.5, 0.45, 0.04)
txt(W('food_walk', 'on', 2), W('food_walk', 'with'), 'ON ALL FOURS 🐾', 100, YEL, y=0.2, rot=3)
txt(W('food_walk', 'angry'), S1('food_walk'), 'ANGRY UMBRELLA ☂️😠', 110, YEL, y=0.2, rot=-3)
zoom(W('food_walk', 'angry'), S1('food_walk'), 1.25, 0.48, 0.5, 0.05)
txt(W('food_hunt', 'nightmare'), W('food_hunt', 'looking'), 'NIGHTMARE STORK', 130, RED, y=0.2)
zoom(W('food_hunt', 'nightmare'), W('food_hunt', 'looking'), 1.15, 0.4, 0.35, 0.05)
txt(W('food_hunt', 'small'), S1('food_hunt'), '🦎 (run, buddy)', 70, WHT, x=0.68, y=0.62, rot=4)
txt(W('food_hunt', 'toothless'), S1('food_hunt'), 'TOOTHLESS 🦷❌', 100, YEL, x=0.35, y=0.2, rot=-3)
txt(W('food_gulp', 'no', 1), W('food_gulp', 'so') - 0.1, 'NO TEETH = NO CHEWING', 90, YEL, y=0.15)
for k, (who, w_) in enumerate((('🦖 BABY DINO', 'baby'), ('🦎 LIZARD', 'lizard'), ('📉 SELF-ESTEEM', 'your'))):
    t_ = W('food_gulp', w_)
    t2 = W('food_gulp', 'gulp', k + 1)
    txt(t_, t2 + 0.9 if k < 2 else S1('food_gulp'), who, 80, WHT, x=0.25, y=0.2 + 0.1 * k, rot=-3)
    txt(t2, t2 + 0.9 if k < 2 else S1('food_gulp'), 'GULP!', 150 + 30 * k, YEL if k < 2 else RED, x=0.68, y=0.35, rot=(8, -6, 4)[k])
    zoom(t2, t2 + 0.7, 1.12 + 0.08 * k, 0.4, 0.4, 0.04)
txt(W('food_neck', 'stiff'), W('food_neck', 'so') - 0.1, 'SUPER STIFF 🪵', 110, YEL, y=0.18, rot=-3)
t_turn = W('food_neck', 'turning') - 0.15
for k in range(5):
    tb = t_turn + k * (S1('food_neck') - t_turn) / 5
    txt(tb, S1('food_neck') if k == 4 else tb + (S1('food_neck') - t_turn) / 5, f'{k + 1}', 180, YEL, x=0.85, y=0.25, pop=True)
txt(W('food_neck', 'five'), S1('food_neck'), '🚚 5-POINT TURN', 100, WHT, x=0.35, y=0.2, rot=-3)

# ---- PREDATORS
txt(W('pred_baby', 'neighbors'), W('pred_baby', 'as'), 'THE NEIGHBORS 🏘️', 90, WHT, y=0.16)
txt(W('pred_baby', 'snack'), S1('pred_baby'), 'SNACK WITH LEGS 🍗', 110, YEL, y=0.2, rot=-3)
zoom(W('pred_baby', 'snack'), W('pred_baby', 'everything'), 1.2, 0.48, 0.55, 0.06)
txt(W('pred_baby', 'everything'), S1('pred_baby'), '😰', 160, WHT, x=0.8, y=0.5)
txt(W('pred_adult', 'alone'), W('pred_adult', 'because'), '😎 adults: mostly left alone', 70, WHT, y=0.16)
txt(W('pred_adult', 'nightmare'), S1('pred_adult'), 'NIGHTMARE MADE OF TENT POLES ⛺', 84, RED, y=0.16, rot=-2)
zoom(W('pred_adult', 'nightmare'), S1('pred_adult'), 1.12, 0.5, 0.35, 0.3)
txt(W('pred_trex', 'tyrannosaurus'), W('pred_trex', 'lived'), '🦖 T. REX', 120, RED, x=0.7, y=0.2, rot=4)
txt(W('pred_trex', 'picky'), W('pred_trex', 'now') - 0.1, 'NOT PICKY 🍽️', 110, YEL, y=0.2, rot=-3)
zoom(W('pred_trex', 'picky') - 0.3, W('pred_trex', 'now') - 0.1, 1.2, 0.7, 0.4, 0.05)
txt(W('pred_trex', 'hands'), S1('pred_trex'), '🖐️ ON YOUR HANDS 🖐️', 100, YEL, y=0.2, wiggle=4)
txt(W('pred_vault', 'escape'), W('pred_vault', 'a', 1), 'ESCAPE PLAN:', 90, WHT, y=0.16)
txt(W('pred_vault', 'olympic'), W('pred_vault', 'under'), '🏅 POLE VAULT', 110, YEL, y=0.26, rot=-3)
zoom(TF('pred_vault', 76), TF('pred_vault', 76) + 0.5, 1.2, 0.3, 0.55, 0.04)
shake(TF('pred_vault', 76), 0.4, 20)
txt(W('pred_vault', 'no'), S1('pred_vault'), 'NO PRESSURE 😅', 120, YEL, y=0.2, rot=3)
txt(W('pred_storm', 'hang'), W('pred_storm', 'a', 2), '🪂 LIVING HANG GLIDER', 90, CYN, y=0.17)
txt(W('pred_storm', 'kidnapping'), S1('pred_storm'), "IT'S A KIDNAPPING 🌪️", 110, RED, y=0.2, rot=-4, wiggle=4)
txt(W('pred_storm', 'kidnapping') + 0.8, S1('pred_storm'), 'YEET', 170, YEL, x=0.72, y=0.45, rot=12)

# ---- ENDING
txt(W('end_asteroid', 'sixty'), W('end_asteroid', 'the', 1), '66 MILLION YEARS AGO', 90, WHT, y=0.16)
t_hit = W('end_asteroid', 'hit')
flash(t_hit + 0.05, 0.6)
shake(t_hit + 0.05, 0.9, 24)
txt(W('end_birds', 'pterosaur'), W('end_birds', 'and'), '🪦 ALL PTEROSAURS: GONE', 84, WHT, y=0.16)
zoom(W('end_birds', 'birds'), W('end_birds', 'pigeons'), 1.25, 0.5, 0.5, 0.04)
txt(W('end_birds', 'birds'), W('end_birds', 'pigeons'), 'BIRDS.', 150, WHT, y=0.2)
zoom(W('end_birds', 'pigeons'), S1('end_birds'), 1.6, 0.5, 0.5, 0.04)
txt(W('end_birds', 'pigeons'), S1('end_birds'), 'PIGEONS. 🐦', 170, YEL, y=0.2, rot=-4)
txt(W('end_final', 'biggest'), W('end_final', 'and'), '🏆 BIGGEST FLYER EVER', 100, YEL, y=0.16)
txt(W('end_final', 'replaced'), S1('end_final'), 'REPLACED BY THIS 👇', 110, RED, y=0.18, rot=-3)
txt(W('end_outro', 'rest'), W('end_outro', 'a', 2), '🪦 R.I.P. BIG GUY', 110, WHT, y=0.18)
stamp(W('end_outro', 'legend', 2) - 0.6, S1('end_outro') - 0.1, end_card(), y=0.36, fade=0.3)

# ------------------------------------------------------------------ captions
FUNNY = set('''giraffe fighter jet airplane king sky yeah quetzalcoatlus sucked hey you texas dinosaur pterosaur group chat face pool noodle
hollow vaulter every single time olympic lunch everyone saw glorious judging emergency nope umbrella angry nightmare stork gulp
self-esteem five point turn snack legs tent poles picky hands pressure kidnapping asteroid birds pigeons pigeon legend wobbly weird
stiff toothless pelican kite hey aztec spell'''.split())


def chunks():
    out = []
    for s in SHOTS:
        for l in s['lines']:
            ws = l.get('words', [])
            cur = []
            for i, w in enumerate(ws):
                cur.append(w)
                gap = ws[i + 1][1] - w[2] if i + 1 < len(ws) else 9
                if len(cur) >= 3 or gap > 0.17 or w[0][-1:] in '.!?,' or i == len(ws) - 1:
                    out.append(cur)
                    cur = []
    res = []
    for i, c in enumerate(out):
        t0 = c[0][1] - 0.05
        t1 = c[-1][2] + 0.25
        if i + 1 < len(out):
            t1 = min(t1, out[i + 1][0][1] - 0.05)
        res.append((t0, t1, c))
    return res


CH = chunks()
_capc = {}
CAP_SIZE = 66


def word_img(w, active, funny):
    k = (w, active, funny)
    if k not in _capc:
        col = YEL if (funny or active) else WHT
        if active and funny:
            col = (255, 90, 60)
        size = int(CAP_SIZE * (1.18 if (active and funny) else 1.0))
        _capc[k] = rich(w.upper(), size, col, 7, path=F_CAP, shadow=True)
    return _capc[k]


def caption(t):
    for t0, t1, c in CH:
        if t0 <= t < t1:
            ims = []
            for w, a, b in c:
                key_ = w.lower().strip('.,!?')
                active = a - 0.03 <= t < b + 0.05
                ims.append(word_img(w, active, key_ in FUNNY))
            wsum = sum(i.width for i in ims) - 14 * (len(ims) - 1)
            h = max(i.height for i in ims)
            out = Image.new('RGBA', (wsum, h), (0, 0, 0, 0))
            x = 0
            for i in ims:
                out.alpha_composite(i, (x, h - i.height))
                x += i.width - 14
            pop = min(1.0, (t - t0) / 0.08)
            return out, 0.85 + 0.15 * pop
    return None, 1


# ------------------------------------------------------------------ frame source
SHOT_F0 = []
for s in SHOTS:
    SHOT_F0.append((round(s['start'] * FPS), round(s['end'] * FPS), s['id']))
TOTAL = round(TL['duration'] * FPS)


def src_path(g):
    for a, b, sid in SHOT_F0:
        if a <= g < b:
            i = g - a
            d = os.path.join('frames', sid)
            p = os.path.join(d, f'{i:04d}.png')
            while i > 0 and (not os.path.exists(p) or os.path.getsize(p) == 0):
                i -= 1
                p = os.path.join(d, f'{i:04d}.png')
            return p if os.path.exists(p) else None
    if g < SHOT_F0[0][0]:
        return src_path(SHOT_F0[0][0])
    return src_path(SHOT_F0[-1][1] - 1)


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def render(g):
    t = g / FPS
    sg = g
    for e in EV:
        if e['type'] == 'freeze' and e['t0'] <= t < e['t1']:
            sg = int(round(e['t0'] * FPS))
    p = src_path(sg)
    img = Image.open(p).convert('RGB') if p else Image.new('RGB', (960, 540), (0, 0, 0))
    sw, shh = img.size
    z, cx, cy, dx, dy = 1.0, 0.5, 0.5, 0.0, 0.0
    for e in EV:
        if e['type'] == 'zoom' and e['t0'] <= t < e['t1'] + e['rel']:
            k = ease((t - e['t0']) / e['att']) if t < e['t1'] else 1 - ease((t - e['t1']) / e['rel'])
            zz = 1 + (e['z'] - 1) * k
            z *= zz
            cx = cx + (e['cx'] - cx) * k
            cy = cy + (e['cy'] - cy) * k
        if e['type'] == 'shake' and e['t0'] <= t < e['t1']:
            a = e['amp'] * (1 - (t - e['t0']) / (e['t1'] - e['t0']))
            rnd = random.Random(g)
            dx += rnd.uniform(-a, a)
            dy += rnd.uniform(-a, a)
    bw_, bh_ = sw / z, shh / z
    x0 = min(max(cx * sw - bw_ / 2 + dx * sw / W_, 0), sw - bw_)
    y0 = min(max(cy * shh - bh_ / 2 + dy * shh / H_, 0), shh - bh_)
    if z > 1.001 or dx or dy:
        if z <= 1.001:
            z2 = 1.03
            bw_, bh_ = sw / z2, shh / z2
            x0 = min(max((sw - bw_) / 2 + dx * sw / W_, 0), sw - bw_)
            y0 = min(max((shh - bh_) / 2 + dy * shh / H_, 0), shh - bh_)
        frame = img.resize((W_, H_), Image.BICUBIC, box=(x0, y0, x0 + bw_, y0 + bh_))
    else:
        frame = img.resize((W_, H_), Image.BICUBIC)
    for e in EV:
        if e['type'] == 'tint' and e['t0'] <= t < e['t1']:
            frame = ImageOps.grayscale(frame).convert('RGB')
        if e['type'] == 'flash' and e['t0'] <= t < e['t1']:
            k = 1 - (t - e['t0']) / (e['t1'] - e['t0'])
            frame = Image.blend(frame, Image.new('RGB', frame.size, e['col']), min(1.0, k * 1.2))
    frame = frame.convert('RGBA')
    for e in EV:
        if e['type'] != 'stamp' or not (e['t0'] <= t < e['t1']):
            continue
        im = e['im']
        age = t - e['t0']
        s = e['scale']
        if e['pop']:
            if age < 0.08:
                s *= 0.3 + 0.95 * age / 0.08
            elif age < 0.16:
                s *= 1.25 - 0.25 * (age - 0.08) / 0.08
        rot = e['rot'] + (e['wiggle'] * math.sin(age * 18) if e['wiggle'] else 0)
        alpha = min(1.0, (e['t1'] - t) / e['fade']) if e['fade'] else 1.0
        if not e['pop']:
            alpha = min(alpha, age / 0.12)
        if abs(s - 1) > 1e-3:
            im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
        if rot:
            im = im.rotate(rot, Image.BICUBIC, expand=True)
        if alpha < 0.999:
            a = im.split()[3].point(lambda v: int(v * max(alpha, 0)))
            im = im.copy()
            im.putalpha(a)
        px = int(e['x'] * W_ - im.width / 2 + e['drift'][0] * age)
        py = int(e['y'] * H_ - im.height / 2 + e['drift'][1] * age)
        _paste_clip(frame, im, px, py)
    if not NOCAP:
        cimg, s = caption(t)
        if cimg is not None:
            if s < 0.999:
                cimg = cimg.resize((int(cimg.width * s), int(cimg.height * s)), Image.BICUBIC)
            if cimg.width > W_ - 80:
                r = (W_ - 80) / cimg.width
                cimg = cimg.resize((int(cimg.width * r), int(cimg.height * r)), Image.BICUBIC)
            frame.alpha_composite(cimg, ((W_ - cimg.width) // 2, int(H_ * 0.86 - cimg.height / 2)))
    return frame.convert('RGB')


def _paste_clip(frame, im, px, py):
    x0, y0 = max(px, 0), max(py, 0)
    x1, y1 = min(px + im.width, W_), min(py + im.height, H_)
    if x1 <= x0 or y1 <= y0:
        return
    frame.alpha_composite(im.crop((x0 - px, y0 - py, x1 - px, y1 - py)), (x0, y0))


if __name__ == '__main__':
    g0, g1 = int(round(T_FROM * FPS)), min(TOTAL, int(round(T_TO * FPS)))
    if '--still' in opt:
        for tt in opt['--still'].split(','):
            render(int(round(float(tt) * FPS))).save(f'stills/post_{float(tt):06.2f}.jpg', quality=88)
        sys.exit(0)
    os.makedirs(os.path.dirname(OUT) or '.', exist_ok=True)
    dur = (g1 - g0) / FPS
    vf = 'unsharp=5:5:0.5,vignette=angle=PI/5:mode=forward,eq=contrast=1.03:saturation=1.06'
    if g0 == 0:
        vf += ',fade=t=in:st=0:d=0.4'
    if g1 == TOTAL:
        vf += f',fade=t=out:st={dur - 1.0:.3f}:d=1.0'
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W_}x{H_}', '-r', str(FPS), '-i', '-',
           '-ss', f'{T_FROM:.3f}', '-t', f'{dur:.3f}', '-i', 'audio/mix.wav', '-vf', vf, '-map', '0:v', '-map', '1:a',
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
           '-movflags', '+faststart', '-shortest', OUT]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for g in range(g0, g1):
        pr.stdin.write(render(g).tobytes())
        if (g - g0) % 240 == 0:
            print('frame', g, '/', g1, flush=True)
    pr.stdin.close()
    pr.wait()
    print('wrote', OUT)
