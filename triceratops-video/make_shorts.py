"""Vertical 1080x1920 Shorts from the 4 parts: blurred bg, full 16:9 frame centered, title + word-chunk captions."""
import json, os, subprocess, textwrap
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
W, H = 1080, 1920
VID_H = 608                       # 1080 wide 16:9
VID_Y = (H - VID_H) // 2 - 60     # 596
CUTS = [0, 43.25, 85.9583, 131.7917, 176.80]
F = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
TL = json.load(open('timeline.json'))
lines = [l for s in TL['shots'] for l in s['lines']]
OUT = 'out/shorts'
TMP = os.path.join(OUT, 'tmp')
os.makedirs(TMP, exist_ok=True)


def draw_text(d, xy, txt, font, fill, stroke, anchor='mm', sf=(0, 0, 0)):
    d.text(xy, txt, font=font, fill=fill, stroke_width=stroke, stroke_fill=sf, anchor=anchor)


def title_png(part, path):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f1 = ImageFont.truetype(F, 78)
    f2 = ImageFont.truetype(F, 62)
    draw_text(d, (W // 2, 250), 'TRICERATOPS', f1, (255, 255, 255), 8)
    draw_text(d, (W // 2, 345), "T. REX'S WORST NIGHTMARE", f2, (255, 60, 40), 8)
    # part badge
    bw, bh, by = 300, 86, 455
    d.rounded_rectangle((W // 2 - bw // 2, by - bh // 2, W // 2 + bw // 2, by + bh // 2), 24, fill=(225, 30, 30), outline=(0, 0, 0), width=6)
    draw_text(d, (W // 2, by), f'PART {part}/4', f2, (255, 255, 255), 0)
    if part < 4:
        f3 = ImageFont.truetype(F, 46)
        draw_text(d, (W // 2, H - 150), f'PART {part + 1} NEXT  →', f3, (255, 255, 255), 5)
    im.save(path)


def caption_png(txt, path):
    im = Image.new('RGBA', (W, 420), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(F, 84)
    wrapped = textwrap.wrap(txt.upper(), 18)
    y0 = 210 - (len(wrapped) - 1) * 50
    for i, ln in enumerate(wrapped):
        draw_text(d, (W // 2, y0 + i * 100), ln, f, (255, 255, 255), 10)
    im.save(path)


def chunks(l, n=4):
    """Split a narration line into ~n-word chunks timed by character share."""
    words = l["text"].split()
    if not words:
        return []
    groups = [words[i:i + n] for i in range(0, len(words), n)]
    if len(groups) > 1 and len(groups[-1]) == 1:
        last1 = groups.pop()
        groups[-1] = groups[-1] + last1
    total = sum(len(' '.join(g)) + 1 for g in groups)
    t = l['start']
    dur = l['speech_end'] - l['start']
    out = []
    for g in groups:
        txt = ' '.join(g)
        dt = dur * (len(txt) + 1) / total
        out.append((t, t + dt, txt))
        t += dt
    # hold last chunk through the pause
    s, e, txt = out[-1]
    out[-1] = (s, max(e, l['end']), txt)
    return out


for p in range(1, 5):
    a, b = CUTS[p - 1], CUTS[p]
    src = f'out/parts/triceratops_part{p}.mp4'
    tp = os.path.join(TMP, f'title{p}.png')
    title_png(p, tp)
    caps = []
    for l in lines:
        if l['start'] >= a - 0.01 and l['start'] < b - 0.01:
            for s, e, txt in chunks(l):
                caps.append((s - a, min(e, b) - a, txt))
    inputs = ['-i', src, '-i', tp]
    for k, (s, e, txt) in enumerate(caps):
        cp = os.path.join(TMP, f'p{p}_c{k:03d}.png')
        caption_png(txt, cp)
        inputs += ['-i', cp]
    fc = [
        f'[0:v]split[v1][v2]',
        f'[v1]scale=-2:{H},crop={W}:{H},boxblur=28:2,eq=brightness=-0.22:saturation=1.2[bg]',
        f'[v2]scale={W}:{VID_H}:flags=lanczos[fg]',
        f'[bg][fg]overlay=0:{VID_Y}[b0]',
        f'[b0][1:v]overlay=0:0[c0]',
    ]
    last = 'c0'
    cap_y = VID_Y + VID_H + 40
    for k, (s, e, txt) in enumerate(caps):
        nxt = f'c{k + 1}'
        fc.append(f"[{last}][{k + 2}:v]overlay=0:{cap_y}:enable='between(t,{s:.3f},{e - 0.001:.3f})'[{nxt}]")
        last = nxt
    fcs = os.path.join(TMP, f'fc{p}.txt')
    open(fcs, 'w').write(';\n'.join(fc))
    dst = os.path.join(OUT, f'triceratops_short{p}.mp4')
    cmd = ['ffmpeg', '-loglevel', 'error', '-y'] + inputs + ['-filter_complex_script', fcs, '-map', f'[{last}]', '-map', '0:a',
           '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-r', '24',
           '-c:a', 'copy', '-movflags', '+faststart', dst]
    subprocess.run(cmd, check=True)
    print('done', dst, len(caps), 'captions')
