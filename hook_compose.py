"""hook_compose.py <frames> <out.mp4> [timeline] [sound] [seconds]: pictures + one-word captions + sound of the opening"""
import sys, json, subprocess, glob; from PIL import Image, ImageDraw, ImageFont
fr, out = sys.argv[1:3]; TL, SND, D = (sys.argv[3:6] + ['hook_tl.json', 'audio/hook.wav', 0][len(sys.argv) - 3:]); T = json.load(open(TL)); T['duration'] = float(D) or T['duration']; N = round(T['duration'] * 24); F = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf', 104)
P = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', '24', '-i', '-', '-i', SND, '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-t', str(T['duration']), '-movflags', '+faststart', out], stdin=subprocess.PIPE)
W = T['words']
for f in range(N):
    p = f'{fr}/v_{f:04d}.png'; im = Image.open(p).convert('RGB').resize((1080, 1920), Image.LANCZOS); t = f / 24 + .02
    w = next((w for i, w in enumerate(W) if w[1] <= t < (min(W[i + 1][1], w[2] + .35) if i + 1 < len(W) else w[2] + .3)), None)
    if w:
        s = w[0]; k = min(1, .8 + (t - w[1]) * 24 * .1); fo = F.font_variant(size=int(104 * k * min(1, 960 / F.getlength(s)))); ImageDraw.Draw(im).text((540, 1390), s, font=fo, fill='#ffd21f' if s.strip('.,!?').lower() in ('crocodile', 'crocodiles', 'fox', 'run', 'teeth', 'hooks', 'miacis', 'kitten', 'cat', 'lunch', 'grandpa', 'great-great-grandpa', 'bears', 'dogs') else 'white', stroke_width=11, stroke_fill='black', anchor='mm')
    P.stdin.write(im.tobytes())
P.stdin.close(); sys.exit(P.wait())
