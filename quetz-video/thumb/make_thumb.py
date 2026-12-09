"""thumb/raw.png -> thumb/thumbnail.jpg (1280x720): punchy grade, shocked pupil, big text, arrow to the pigeon."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, 'post')
sys.argv = ['x', '--nocap']
import compose as C
W, H = 1280, 720
im = Image.open('thumb/raw.png').convert('RGB').resize((W, H), Image.LANCZOS)
a = np.asarray(im).astype(np.float32) / 255
lum = a @ np.array([0.3, 0.59, 0.11])
a = lum[..., None] + (a - lum[..., None]) * 1.35          # saturation
a = np.clip((a - 0.5) * 1.15 + 0.5, 0, 1)                  # contrast
yy, xx = np.mgrid[0:H, 0:W]
r = np.hypot((xx - W * 0.55) / (W * 0.7), (yy - H * 0.5) / (H * 0.7))
a = a * np.clip(1.25 - r ** 2 * 0.6, 0.35, 1)[..., None]
im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
d = ImageDraw.Draw(im)
# shocked tiny pupil in the big white eye
ex, ey = 552, 199
d.ellipse((ex - 9, ey - 9, ex + 9, ey + 9), fill=(10, 8, 6, 255))
d.ellipse((ex - 4, ey - 6, ex, ey - 2), fill=(255, 255, 255, 255))
# arrow to the pigeon
arrow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
da = ImageDraw.Draw(arrow)
pts = [(1120, 420), (1060, 470), (1015, 500)]
da.line(pts, fill=(235, 30, 30, 255), width=16, joint='curve')
da.polygon([(990, 518), (1040, 468), (1050, 515)], fill=(235, 30, 30, 255))
sh = arrow.split()[3].filter(ImageFilter.GaussianBlur(4))
shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
shadow.putalpha(sh.point(lambda v: int(v * 0.7)))
im.alpha_composite(shadow, (4, 5))
im.alpha_composite(arrow)
t1 = C.rich('LOST TO A', 88, (255, 255, 255), 9)
t2 = C.rich('PIGEON?!', 132, (255, 214, 40), 12)
x0 = 668
s2 = min(1.0, (W - 20 - x0) / t2.width)
t2 = t2.resize((int(t2.width * s2), int(t2.height * s2)), Image.LANCZOS)
im.alpha_composite(t1, (x0 + (t2.width - t1.width) // 2, 14))
im.alpha_composite(t2, (x0, 112))
e = C.emoji_img('💀', 70)
im.alpha_composite(e, (1170, 300))
im.convert('RGB').save('thumb/thumbnail.png')
im.convert('RGB').save('thumb/thumbnail.jpg', quality=92)
print('ok')
