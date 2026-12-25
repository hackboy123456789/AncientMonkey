"""pick.py <dir> <out> scene:f1,f2 ...  bigger pictures"""
import sys, json
from PIL import Image, ImageDraw
TL = json.load(open('/home/user/turtle1/timeline.json')); L = [(TL['shots'][int(a.split(':')[0]) - 1]['id'], int(f)) for a in sys.argv[3:] for f in a.split(':')[1].split(',')]; w, h, c = 200, 356, 12; W = Image.new('RGB', (w * min(c, len(L)), h * ((len(L) + c - 1) // c)))
for i, (s, f) in enumerate(L): im = Image.open(f'{sys.argv[1]}/{s}_{f:04d}.png').convert('RGB').resize((w, h)); ImageDraw.Draw(im).text((3, 2), f'{s[:2]} {f}', fill=(255, 255, 0)); W.paste(im, (i % c * w, i // c * h))
W.save(sys.argv[2], quality=88)
