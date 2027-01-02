"""compose_B.py <frames> <out.mp4> <timeline> <sound> [seconds]: night version. Pictures + captions + our own signs (signs.py) + sound"""
import sys, os, json, math, subprocess, glob; from PIL import Image, ImageDraw, ImageFont
fr, out = sys.argv[1:3]; TL, SND, D = (sys.argv[3:6] + ['hook_tl.json', 'audio/hook.wav', 0][len(sys.argv) - 3:]); T = json.load(open(TL)); T['duration'] = float(D) or T['duration']; N = round(T['duration'] * 24); F = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf', 178); TI = ('NICE', 'ROCK?'); TEND = round([w for w in T['words'] if w[0].lower() == 'the'][0][1] * 24); LAND = {38: 9}.get(TEND, round(TEND * 9 / 38))
P = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', '24', '-i', '-', '-i', SND, '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-t', str(T['duration']), '-movflags', '+faststart', out], stdin=subprocess.PIPE)
import signs; SG = signs.make(T['words']); n_ = lambda s: s.lower().strip('.,!?'); at = lambda w, k=0: [x for x in T['words'] if n_(x[0]) == w][k]; UPZ = ((32.55, 34.0), (at('right', 1)[1] - .02, 27.46), (at('steals')[1] - .05, at('lunch')[1] - .05)); UPY = 420
W = []
for w in T['words']:                                                                        # a very long word is shown in three big parts
    if w[0].lower().startswith('great-great-'): a, d = w[1], w[2] - w[1]; W += [['GREAT-', a, a + .24 * d], ['GREAT-', a + .24 * d, a + .48 * d], ['GRANDPA.', a + .48 * d, w[2]]]
    else: W.append(w)
ZP = [(278, .05), (472, .05), (676, .05), (1146, .05)] if len(sys.argv) > 4 and N > 1300 else []          # small camera push on a punch word: (picture, size); in over 6 pictures, back over 16
def push(im, f):
    z = 0
    for a, k in ZP:
        x = (f - a) / 6 if f < a + 6 else 1 - (f - a - 6) / 16
        if 0 < x and f >= a: x = min(1, x); z = max(z, k * x * x * (3 - 2 * x))
    if not z: return im
    w, h = 1080 / (1 + z), 1920 / (1 + z); l, t = (1080 - w) / 2, (1920 - h) * .42
    return im.resize((1080, 1920), Image.BICUBIC, box=(l, t, l + w, t + h))
for f in range(N):
    p = f'{fr}/v_{f:04d}.png'; p = p if os.path.exists(p) else p[:-3] + 'jpg'; im = Image.open(p).convert('RGB').resize((1080, 1920), Image.LANCZOS); im = push(im, f); t = f / 24 + .02
    w = next((w for i, w in enumerate(W) if w[1] <= t < (min(W[i + 1][1], w[2] + .35) if i + 1 < len(W) else w[2] + .3)), None)
    if w and not (f < TEND and len(sys.argv) > 4):
        s = w[0].upper(); k = min(1, .8 + (t - w[1]) * 24 * .1); Y = s.strip('.,!?').lower() in ('crocodile', 'crocodiles', "crocodile's", 'fox', 'run', 'teeth', 'hooks', 'miacis', 'kitten', 'cat', 'lunch', 'grandpa', 'great-great-grandpa', 'bears', 'dogs')
        fo = F.font_variant(size=int(178 * k * min(1, 940 / F.getlength(s)))); ImageDraw.Draw(im).text((540, 235 if len(sys.argv) > 4 and at('thin')[1] - .02 <= w[1] < at('bends')[1] - .25 else 420 if len(sys.argv) > 4 and any(a <= w[1] < b for a, b in UPZ) else 1455 if t < 8.6 else 1400), s, font=fo, fill='#ffd21f' if Y else 'white', stroke_width=16, stroke_fill='black', anchor='mm')
    if f < TEND and len(sys.argv) > 4:                                                      # the title of the hook, on screen from the first picture
        d = ImageDraw.Draw(im); up = -900 * max(0, (f - TEND + 5) / 5) ** 2; k = min(1, max(0, (f - LAND) / 3)); k = k * k * (3 - 2 * k) + .10 * math.sin(math.pi * min(1, max(0, (f - LAND - 3) / 5)))   # when he lands the big title gets small: both lines together, towards the top
        for i, (x, c) in enumerate(zip(TI, ('white', '#ffd21f'))): a, b = ((540, 158, 214), (540, 350, 214))[i], ((540, 118, 124), (540, 229, 124))[i]; X, Y, Z = (a[n] + (b[n] - a[n]) * k for n in range(3)); d.text((X, Y + up), x, font=F.font_variant(size=int(Z)), fill=c, stroke_width=round(Z / 9.7), stroke_fill='black', anchor='mm')
    signs.draw(im, SG, t)
    P.stdin.write(im.tobytes())
P.stdin.close(); sys.exit(P.wait())
