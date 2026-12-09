"""Scary long-form thumbnail from thumb/raw.png -> thumb/thumbnail.png/.jpg (1280x720)."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W, H = 1280, 720
im = Image.open('thumb/raw.png').convert('RGB').resize((W, H), Image.LANCZOS)
a = np.asarray(im).astype(np.float32) / 255
yy, xx = np.mgrid[0:H, 0:W]
rng = np.random.default_rng(7)

# night-storm grade: crush, desaturate, push to blood red / cold shadows
lum = a @ np.array([0.3, 0.59, 0.11])
a = a * 0.45 + lum[..., None] * 0.55 * np.array([1.0, 0.55, 0.5])
a = np.clip(a * 0.62, 0, 1) ** 1.35
sky = np.clip((0.47 * H - yy) / (0.2 * H), 0, 1)[..., None]           # 1 in the upper sky
storm = np.array([0.05, 0.02, 0.04]) + np.array([0.28, 0.02, 0.0]) * np.clip((yy - 0.15 * H) / (0.35 * H), 0, 1)[..., None]
a = a * (1 - sky * 0.85) + storm * sky * 0.85
# lightning bolt in the sky (upper left) + flash glow
bolt = Image.new('L', (W, H), 0)
d = ImageDraw.Draw(bolt)
x, y = 330, 0
pts = [(x, y)]
while y < 300:
    x += rng.uniform(-38, 30)
    y += rng.uniform(18, 34)
    pts.append((x, y))
d.line(pts, fill=255, width=5)
for k in (8, 15, 22):
    i = k % len(pts)
    bx, by = pts[i]
    br = [(bx, by)]
    for _ in range(4):
        bx += rng.uniform(-40, 10)
        by += rng.uniform(15, 28)
        br.append((bx, by))
    d.line(br, fill=170, width=2)
b = np.asarray(bolt).astype(np.float32) / 255
bg = np.asarray(bolt.filter(ImageFilter.GaussianBlur(26))).astype(np.float32) / 255
a = a + b[..., None] * np.array([0.9, 0.85, 1.0]) + bg[..., None] * np.array([0.9, 0.7, 1.0]) * 2.2 * sky
# blood-red rim light along silhouettes (brighter where the original was bright against the sky)
orig = np.asarray(im).astype(np.float32) / 255
edge = np.asarray(Image.fromarray((orig.mean(2) * 255).astype(np.uint8)).filter(ImageFilter.FIND_EDGES).filter(ImageFilter.GaussianBlur(2))).astype(np.float32) / 255
a = a + (edge * (1 - sky[..., 0]) * 0.0)[..., None]
# glowing eyes
def glow(ex, ey, r, col, k):
    d2 = np.hypot(xx - ex, yy - ey)
    return np.exp(-(d2 / r) ** 2)[..., None] * np.array(col) * k
a = a + glow(0.551 * W, 0.385 * H, 9, [1.0, 0.1, 0.02], 2.5) + glow(0.551 * W, 0.385 * H, 38, [1.0, 0.1, 0.0], 0.6)
a = a + glow(0.777 * W, 0.283 * H, 7, [1.0, 0.85, 0.1], 2.5) + glow(0.777 * W, 0.283 * H, 30, [1.0, 0.4, 0.0], 0.6)
# red ground haze + vignette + contrast + grain
a = a + np.exp(-((yy - 0.66 * H) / (0.08 * H)) ** 2)[..., None] * np.array([0.22, 0.01, 0.0])
r = np.hypot((xx - W * .58) / (W * .6), (yy - H * .48) / (H * .62))
a = a * np.clip(1.3 - r ** 2 * 0.95, 0.08, 1)[..., None]
a = np.clip((a - 0.45) * 1.2 + 0.45, 0, 1)
a = np.clip(a + rng.normal(0, 0.022, (H, W, 1)), 0, 1)
im = Image.fromarray((a * 255).astype(np.uint8)).convert('RGBA')


def text_layer(txt, font, xy, fill, stroke=8, shadow=(160, 0, 0), blur=16):
    gl = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(gl).text(xy, txt, font=font, fill=shadow + (255,), stroke_width=stroke + 6, stroke_fill=shadow + (255,))
    gl = gl.filter(ImageFilter.GaussianBlur(blur))
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).text(xy, txt, font=font, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))
    return Image.alpha_composite(gl, lay)


F = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
im = Image.alpha_composite(im, text_layer("T. REX'S", ImageFont.truetype(F, 92), (40, 470), (245, 240, 235)))
im = Image.alpha_composite(im, text_layer('WORST NIGHTMARE', ImageFont.truetype(F, 104), (34, 570), (235, 25, 20), stroke=10, shadow=(0, 0, 0), blur=10))
im.convert('RGB').save('thumb/thumbnail.png')
im.convert('RGB').save('thumb/thumbnail.jpg', quality=92)
print('ok')
