"""frames/<shot>/*.png (in timeline order) + overlays + vignette + audio/mix.wav -> out/triceratops.mp4"""
import json, os, subprocess, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
TL = json.load(open('timeline.json'))
OV = json.load(open('post/overlays.json'))
FPS = 24
seq = 'post/seq'
shutil.rmtree(seq, ignore_errors=True)
os.makedirs(seq)
k = 0
for s in TL['shots']:
    n = round(s['end'] * FPS) - round(s['start'] * FPS)
    d = os.path.join('frames', s['id'])
    have = sorted(f for f in os.listdir(d) if f.endswith('.png') and os.path.getsize(os.path.join(d, f)) > 0)
    if len(have) < n:
        print('WARNING', s['id'], len(have), '/', n)
    for i in range(n):
        src = os.path.join(d, have[min(i, len(have) - 1)])
        os.symlink(os.path.abspath(src), os.path.join(seq, f'{k:05d}.png'))
        k += 1
dur = k / FPS
print('frames', k, 'dur', round(dur, 2))

inputs = ['-framerate', str(FPS), '-i', f'{seq}/%05d.png', '-i', 'audio/mix.wav']
for o in OV:
    inputs += ['-loop', '1', '-framerate', str(FPS), '-t', f"{o['t1'] + 0.1:.3f}", '-i', o['png']]
fc = ['[0:v]scale=1920:1080:flags=lanczos,unsharp=5:5:0.6,vignette=angle=PI/5:mode=forward,eq=contrast=1.03:saturation=1.05,format=yuv420p,format=rgba[v0]']
last = 'v0'
for i, o in enumerate(OV):
    t0, t1, fd = o['t0'], o['t1'], o['fade']
    fc.append(f"[{i + 2}:v]format=rgba,fade=t=in:st={t0:.3f}:d={fd}:alpha=1,fade=t=out:st={max(t0, t1 - fd):.3f}:d={fd}:alpha=1[o{i}]")
    fc.append(f"[{last}][o{i}]overlay=0:0:enable='between(t,{t0:.3f},{t1:.3f})'[v{i + 1}]")
    last = f'v{i + 1}'
fc.append(f"[{last}]fade=t=in:st=0:d=0.6,fade=t=out:st={dur - 1.2:.3f}:d=1.2,format=yuv420p[vout]")
os.makedirs('out', exist_ok=True)
cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-stats'] + inputs + ['-filter_complex', ';'.join(fc), '-map', '[vout]', '-map', '1:a',
       '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
       '-t', f'{dur:.3f}', '-movflags', '+faststart', 'out/triceratops.mp4']
subprocess.run(cmd, check=True)
print('wrote out/triceratops.mp4')
