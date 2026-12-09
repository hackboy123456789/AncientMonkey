"""Vertical 1080x1920 Shorts: 6 parts composed without burned captions, blurred bg,
16:9 frame centered, title + part badge, big word-timed captions (funny words yellow)."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
W, H = 1080, 1920
VID_H = 608
VID_Y = (H - VID_H) // 2 - 60
F = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
PARTS = [
    (0.0, 37.875, 'THE KING OF THE SKY?'),
    (37.875, 68.2917, 'BUILT LIKE A POOL NOODLE'),
    (68.2917, 101.6667, 'POLE VAULTING FOR LUNCH'),
    (101.6667, 136.875, 'NO TEETH. NO CHEWING.'),
    (136.875, 170.75, 'EVERYTHING WANTED IT DEAD'),
    (170.75, 202.875, 'REPLACED BY A PIGEON'),
]
N = len(PARTS)
FUNNY = {'sucked', 'airplane', 'fighter', 'jet', 'king', 'about', 'spell', 'mom', 'hey', 'texas', 'dinosaur', 'chat',
         'face', 'noodle', 'hollow', 'pole', 'vaulter', 'every', 'single', 'lunch', 'everyone', 'saw', 'judging',
         'emergency', 'nope', 'umbrella', 'nightmare', 'stork', 'toothless', 'gulp', 'self-esteem', 'stiff', 'five',
         'snack', 'tent', 'poles', 'picky', 'hands', 'pressure', 'kidnapping', 'asteroid', 'birds', 'pigeons',
         'pigeon', 'legend', 'wobbly', 'glorious', 'kite'}
TL = json.load(open('timeline.json'))
words = [w for s in TL['shots'] for l in s['lines'] for w in l['words']]
OUT = 'out/shorts'
TMP = os.path.join(OUT, 'tmp')
os.makedirs(TMP, exist_ok=True)


def font(n):
    return ImageFont.truetype(F, n)


def title_png(p, sub, path):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((W // 2, 200), 'WHY IT SUCKED TO BE A', font=font(56), fill=(255, 255, 255), stroke_width=7, stroke_fill=(0, 0, 0), anchor='mm')
    d.text((W // 2, 290), 'QUETZALCOATLUS', font=font(92), fill=(255, 214, 0), stroke_width=9, stroke_fill=(0, 0, 0), anchor='mm')
    d.text((W // 2, 385), sub, font=font(54), fill=(255, 70, 50), stroke_width=7, stroke_fill=(0, 0, 0), anchor='mm')
    bw, bh, by = 300, 86, 490
    d.rounded_rectangle((W // 2 - bw // 2, by - bh // 2, W // 2 + bw // 2, by + bh // 2), 24, fill=(225, 30, 30), outline=(0, 0, 0), width=6)
    d.text((W // 2, by), f'PART {p}/{N}', font=font(58), fill=(255, 255, 255), anchor='mm')
    if p < N:
        d.text((W // 2, H - 150), f'PART {p + 1} NEXT  →', font=font(46), fill=(255, 255, 255), stroke_width=5, stroke_fill=(0, 0, 0), anchor='mm')
    im.save(path)


def caption_png(ws, path):
    im = Image.new('RGBA', (W, 300), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = font(92)
    toks = [w.upper() for w in ws]
    sp = d.textlength(' ', font=f)
    widths = [d.textlength(t, font=f) for t in toks]
    total = sum(widths) + sp * (len(toks) - 1)
    if total > W - 60:
        f = font(int(92 * (W - 60) / total))
        sp = d.textlength(' ', font=f)
        widths = [d.textlength(t, font=f) for t in toks]
        total = sum(widths) + sp * (len(toks) - 1)
    x = (W - total) / 2
    for t, wd, raw in zip(toks, widths, ws):
        key = raw.lower().strip('.,!?;:\'"…')
        col = (255, 214, 0) if key in FUNNY else (255, 255, 255)
        d.text((x, 150), t, font=f, fill=col, stroke_width=10, stroke_fill=(0, 0, 0), anchor='lm')
        x += wd + sp
    im.save(path)


def chunks(a, b):
    out, cur = [], []
    ws = [w for w in words if a - 0.01 <= w[1] < b - 0.01]
    for i, w in enumerate(ws):
        if cur and (len(cur) == 3 or w[1] - cur[-1][2] > 0.17):
            out.append(cur)
            cur = []
        cur.append(w)
    if cur:
        out.append(cur)
    res = []
    for i, c in enumerate(out):
        s = c[0][1]
        nxt = out[i + 1][0][1] if i + 1 < len(out) else b
        e = min(nxt, c[-1][2] + 0.6)
        res.append((s - a, min(e, b) - a, [w[0] for w in c]))
    return res


def compose_part(p):
    a, b, _ = PARTS[p - 1]
    src = os.path.join(TMP, f'raw{p}.mp4')
    if not os.path.exists(src):
        subprocess.run([sys.executable, 'post/compose.py', '--from', str(a), '--to', str(b), '--out', src, '--nocap'],
                       check=True, stdout=subprocess.DEVNULL)
    return src


def vertical(p):
    a, b, sub = PARTS[p - 1]
    src = os.path.join(TMP, f'raw{p}.mp4')
    tp = os.path.join(TMP, f'title{p}.png')
    title_png(p, sub, tp)
    caps = chunks(a, b)
    inputs = ['-i', src, '-i', tp]
    for k, (s, e, ws) in enumerate(caps):
        cp = os.path.join(TMP, f'p{p}_c{k:03d}.png')
        caption_png(ws, cp)
        inputs += ['-i', cp]
    dur = b - a
    fc = [
        '[0:v]split[v1][v2]',
        f'[v1]scale=-2:{H},crop={W}:{H},boxblur=28:2,eq=brightness=-0.22:saturation=1.2[bg]',
        f'[v2]scale={W}:{VID_H}:flags=lanczos[fg]',
        f'[bg][fg]overlay=0:{VID_Y}[b0]',
        '[b0][1:v]overlay=0:0[c0]',
    ]
    last = 'c0'
    cap_y = VID_Y + VID_H + 50
    for k, (s, e, ws) in enumerate(caps):
        nxt = f'c{k + 1}'
        fc.append(f"[{last}][{k + 2}:v]overlay=0:{cap_y}:enable='between(t,{s:.3f},{e - 0.001:.3f})'[{nxt}]")
        last = nxt
    fc.append(f'[{last}]fade=t=in:st=0:d=0.25,fade=t=out:st={dur - 0.5:.3f}:d=0.5[vout]')
    fc.append(f'[0:a]afade=t=in:st=0:d=0.3,afade=t=out:st={dur - 0.7:.3f}:d=0.7[aout]')
    fcs = os.path.join(TMP, f'fc{p}.txt')
    open(fcs, 'w').write(';\n'.join(fc))
    dst = os.path.join(OUT, f'quetzalcoatlus_short{p}.mp4')
    cmd = ['ffmpeg', '-loglevel', 'error', '-y'] + inputs + ['-filter_complex_script', fcs, '-map', '[vout]', '-map', '[aout]',
           '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-r', '24',
           '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', dst]
    subprocess.run(cmd, check=True)
    print('done', dst, len(caps), 'captions', flush=True)


if __name__ == '__main__':
    with ThreadPoolExecutor(3) as ex:
        list(ex.map(compose_part, range(1, N + 1)))
    print('raw parts composed', flush=True)
    for p in range(1, N + 1):
        vertical(p)
