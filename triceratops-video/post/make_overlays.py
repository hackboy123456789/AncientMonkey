"""Title card, stat callouts and the timeline graphic as transparent 1920x1080 PNGs + post/overlays.json (png, t0, t1)."""
import json, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TL = json.load(open(os.path.join(ROOT, 'timeline.json')))
LN = {l['shot']: l for l in TL['lines']}
SH = {s['id']: s for s in TL['shots']}
W, H = 1920, 1080
FD = '/usr/share/fonts/opentype/inter/'
BLACK = FD + 'InterDisplay-Black.otf'
BOLD = FD + 'InterDisplay-Bold.otf'
SEMI = FD + 'InterDisplay-SemiBold.otf'
AMBER = (255, 176, 60, 255)
os.makedirs(os.path.join(HERE, 'ov'), exist_ok=True)


def wt(shot, w, occ=1):
    """time a word is spoken (char-fraction estimate within the line)"""
    l = LN[shot]
    t = l['text'].lower()
    i = -1
    for _ in range(occ):
        i = t.find(w.lower(), i + 1)
    return l['start'] + (l['speech_end'] - l['start']) * max(i, 0) / len(t)


def spaced(d, xy, text, font, fill, track, anchor_center=False):
    widths = [d.textlength(c, font=font) for c in text]
    total = sum(widths) + track * (len(text) - 1)
    x, y = xy
    if anchor_center:
        x -= total / 2
    for c, w in zip(text, widths):
        d.text((x, y), c, font=font, fill=fill)
        x += w + track
    return total


def shadowed(layer_fn, blur=10, alpha=170):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    layer_fn(ImageDraw.Draw(img))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    a = img.split()[3].filter(ImageFilter.GaussianBlur(blur)).point(lambda v: min(255, int(v * alpha / 255 * 1.6)))
    sh.putalpha(a)
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    out.alpha_composite(sh, (4, 6))
    out.alpha_composite(img)
    return out


def title(name, sub):
    def f(d):
        ft = ImageFont.truetype(BLACK, 190)
        fs = ImageFont.truetype(SEMI, 46)
        tw = spaced(d, (W / 2, 380), 'TRICERATOPS', ft, (255, 244, 225, 255), 18, True)
        d.rectangle([W / 2 - tw / 2, 610, W / 2 + tw / 2, 618], fill=AMBER)
        spaced(d, (W / 2, 650), sub, fs, (255, 230, 190, 255), 10, True)
    shadowed(f, 14, 200).save(os.path.join(HERE, 'ov', name))


def callout(name, big, small, side='left', y=780):
    def f(d):
        fb = ImageFont.truetype(BLACK, 96)
        fs = ImageFont.truetype(BOLD, 40)
        bw = d.textlength(big, font=fb)
        sw = spaced(d, (-9999, 0), small, fs, (0, 0, 0, 0), 5) if small else 0
        x = 110 if side == 'left' else W - 110 - max(bw, sw) - 34
        d.rectangle([x, y, x + 12, y + 160 if small else y + 110], fill=AMBER)
        d.text((x + 34, y - 8), big, font=fb, fill=(255, 248, 236, 255))
        if small:
            spaced(d, (x + 36, y + 112), small, fs, (255, 205, 140, 255), 5)
    shadowed(f, 10, 190).save(os.path.join(HERE, 'ov', name))


def timeline(name):
    def f(d):
        y = 820
        x0, x1 = 200, W - 200
        span = 150.0
        X = lambda mya: x1 - (mya / span) * (x1 - x0)
        d.rounded_rectangle([x0, y - 5, x1, y + 5], 5, fill=(255, 248, 236, 230))
        fl = ImageFont.truetype(BLACK, 46)
        fs = ImageFont.truetype(BOLD, 34)
        for mya, lab, sub, col in ((150, 'STEGOSAURUS', '~150 MILLION YEARS AGO', (200, 220, 255, 255)),
                                   (66, 'TRICERATOPS', '66 MILLION YEARS AGO', AMBER),
                                   (0, 'YOU', 'TODAY', (150, 255, 170, 255))):
            x = X(mya)
            d.ellipse([x - 20, y - 20, x + 20, y + 20], fill=col, outline=(20, 15, 10, 255), width=4)
            lw = d.textlength(lab, font=fl)
            sw = d.textlength(sub, font=fs)
            ax = min(max(x, 40 + max(lw, sw) / 2), W - 40 - max(lw, sw) / 2)
            d.text((ax - lw / 2, y - 100), lab, font=fl, fill=(255, 248, 236, 255))
            d.text((ax - sw / 2, y + 36), sub, font=fs, fill=col)
        # brackets: 84 My vs 66 My
        fb = ImageFont.truetype(BOLD, 36)
        for a, b, txt in ((150, 66, '84 MILLION YEARS'), (66, 0, '66 MILLION YEARS')):
            xa, xb = X(a) + 26, X(b) - 26
            yy = y + 110
            d.line([xa, yy, xb, yy], fill=(255, 255, 255, 200), width=3)
            d.line([xa, yy - 12, xa, yy + 12], fill=(255, 255, 255, 200), width=3)
            d.line([xb, yy - 12, xb, yy + 12], fill=(255, 255, 255, 200), width=3)
            tw = d.textlength(txt, font=fb)
            d.text(((xa + xb) / 2 - tw / 2, yy + 14), txt, font=fb, fill=(255, 255, 255, 230))
    shadowed(f, 10, 200).save(os.path.join(HERE, 'ov', name))


OV = []


def add(png, t0, t1, fade=0.35):
    OV.append(dict(png=os.path.join('post', 'ov', png), t0=round(t0, 3), t1=round(t1, 3), fade=fade))


callout('mya.png', '66 MILLION', 'YEARS AGO', 'left', 760)
add('mya.png', 0.6, 5.6)
title('title.png', 'THE DINOSAUR THAT FOUGHT BACK')
add('title.png', SH['hook_title']['start'] + 0.25, SH['hook_title']['end'] - 0.1, 0.25)
callout('name.png', '"THREE-HORNED FACE"', 'TRI · CERAT · OPS', 'left', 780)
add('name.png', wt('look_horns', 'three'), LN['look_horns']['speech_end'] - 2.6)
callout('len.png', 'UP TO 9 m', 'LONG', 'left', 760)
add('len.png', wt('size_walk', 'up to nine') - 0.2, wt('size_walk', 'twelve') - 0.15)
callout('wt.png', 'UP TO 12 TONS', 'MORE THAN 2 AFRICAN ELEPHANTS', 'left', 760)
add('wt.png', wt('size_walk', 'twelve'), SH['size_walk']['end'] - 0.1)
callout('skull.png', 'SKULL: OVER 2 m', 'ONE OF THE LARGEST EVER', 'right', 760)
add('skull.png', wt('size_skull', 'ever') + 0.2, SH['size_skull']['end'] - 0.1)
callout('teeth.png', 'UP TO 800 TEETH', 'CONSTANTLY REPLACED', 'right', 760)
add('teeth.png', wt('food_teeth', 'eight hundred'), SH['food_teeth']['end'] - 0.2)
callout('horns.png', 'HORNS ~1 m LONG', 'BUILT FOR BATTLE', 'right', 760)
add('horns.png', wt('trex_charge', 'meter-long'), SH['trex_charge']['end'] - 0.2)
callout('y1887.png', '1887', 'DENVER · "GIANT BISON" HORNS', 'left', 760)
add('y1887.png', SH['disc_dig']['start'] + 0.4, wt('disc_dig', 'the famous') + 1.5)
callout('y1889.png', '1889', 'TRICERATOPS IS NAMED', 'left', 760)
add('y1889.png', wt('disc_skull', 'two years'), SH['disc_skull']['end'] - 0.2)
timeline('timeline.png')
add('timeline.png', wt('end_fact', 'triceratops lived'), SH['end_fact']['end'] - 0.1, 0.5)
title('end.png', 'THREE HORNS · ONE SHIELD · NEVER BACKED DOWN')
add('end.png', wt('end_hero', 'triceratops.') - 0.1, TL['duration'], 0.6)
json.dump(OV, open(os.path.join(HERE, 'overlays.json'), 'w'), indent=1)
print(len(OV), 'overlays')
