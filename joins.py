"""joins.py: every clip has the right number of pictures, and the step between pictures around each border is smooth (a jump = the machines do not match)"""
import numpy as np, subprocess as sp, os, sys
P = [l.split(',')[:3] for l in open('parts.txt').read().split()]; w, h = 270, 480; bad = 0; ends = {}
for n, a, b in P:
    f = f'parts/hd/{n}.mp4'
    if not os.path.exists(f): print(n, 'MISSING'); bad = 1; continue
    r = sp.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', f'scale={w}:{h}:flags=area', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True)
    v = np.frombuffer(r.stdout, np.uint8).reshape(-1, h, w).astype(float); k = int(b) - int(a)
    if len(v) != k or r.stderr: print(n, 'WRONG', len(v), 'should be', k, r.stderr[:200]); bad = 1
    s = [abs(v[i + 1] - v[i]).mean() for i in range(len(v) - 1)]; print(n, len(v), 'biggest step %.1f at %d' % (max(s), int(a) + int(np.argmax(s)) + 1), 'same-picture pairs', sum(x < .02 for x in s)); ends[n] = (v[:3], v[-3:])
for (n, a, b), (m, _, _) in zip(P, P[1:] + P[:1]):
    if n in ends and m in ends:
        q = [*ends[n][1], *ends[m][0]]; d = [abs(q[i + 1] - q[i]).mean() for i in range(5)]; j = d[2] > 1.3 * max(d[1], d[3]) + .5
        print(n, '>', m, b, [round(x, 1) for x in d], 'JUMP?' if j else 'ok')
sys.exit(bad)
