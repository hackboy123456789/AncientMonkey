"""skstrip.py <dir> <out> <scenes 1-8 comma> [step]: contact sheet with frame numbers"""
import sys, json, os
from PIL import Image, ImageDraw
d, out, sc, st = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(',')], int(sys.argv[4]) if len(sys.argv) > 4 else 8
TL = json.load(open('timeline.json')); fs = []
for k in sc:
    s = TL['shots'][k - 1]; n = round((s['end'] - s['start']) * 24); fs += [(s['id'], f) for f in range(0, n, st)]
w, h, c = 156, 277, 15; W = Image.new('RGB', (w * c, h * ((len(fs) + c - 1) // c)))
for i, (s, f) in enumerate(fs):
    p = f'{d}/{s}_{f // 2 * 2:04d}.png'
    if os.path.exists(p): im = Image.open(p).convert('RGB').resize((w, h)); ImageDraw.Draw(im).text((3, 2), f'{s[:2]} {f}', fill=(255, 255, 0)); W.paste(im, (i % c * w, i // c * h))
W.save(out, quality=88)
