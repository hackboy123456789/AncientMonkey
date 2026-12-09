import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import numpy as np
W, H = 1280, 720
im = Image.open('thumb/raw.png').convert('RGB').resize((W, H), Image.LANCZOS)
a = np.asarray(im).astype(np.float32) / 255
yy, xx = np.mgrid[0:H, 0:W]
# eye glow (eye at ~ 0.597W, 0.385H)
ex, ey = 0.597 * W, 0.385 * H
d = np.hypot(xx - ex, yy - ey)
glow = np.exp(-(d / 70) ** 2)[..., None] * np.array([1.0, 0.75, 0.1])
a = a + glow * 0.55
# red haze from horizon
haze = np.exp(-((yy - 0.6 * H) / (0.18 * H)) ** 2)[..., None] * np.array([0.35, 0.02, 0.0])
a = a + haze * 0.5
# vignette
r = np.hypot((xx - W * .55) / (W * .62), (yy - H * .5) / (H * .62))
a = a * np.clip(1.25 - r ** 2 * 0.9, 0.12, 1)[..., None]
# contrast + grain
a = np.clip((a - 0.5) * 1.15 + 0.5, 0, 1)
rng = np.random.default_rng(3)
a = np.clip(a + rng.normal(0, 0.025, (H, W, 1)), 0, 1)
im = Image.fromarray((a * 255).astype(np.uint8))

def text_layer(txt, font, xy, fill, stroke=8, shadow=(180, 0, 0), blur=18):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    gl = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(gl).text(xy, txt, font=font, fill=shadow + (255,), stroke_width=stroke + 6, stroke_fill=shadow + (255,))
    gl = gl.filter(ImageFilter.GaussianBlur(blur))
    ImageDraw.Draw(lay).text(xy, txt, font=font, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))
    return Image.alpha_composite(gl, lay)

F = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
f1 = ImageFont.truetype(F, 74)
f2 = ImageFont.truetype(F, 150)
im = im.convert('RGBA')
im = Image.alpha_composite(im, text_layer("DON'T GO IN", f1, (48, 445), (240, 240, 240)))
lay = text_layer("THE WATER", f2, (36, 515), (230, 20, 20), stroke=10, shadow=(0, 0, 0), blur=10)
im = Image.alpha_composite(im, lay)
im.convert('RGB').save('thumb/thumbnail.png')
im.convert('RGB').save('thumb/thumbnail.jpg', quality=92)
print('ok')
