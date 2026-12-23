"""Which clips stand still? usage: stillmap.py <video.mp4>"""
import sys, re, json, cv2, numpy as np
from motioncheck import flow
v = cv2.VideoCapture(sys.argv[1])
def gen():
    i = 0
    while True:
        ok, f = v.read()
        if not ok: return
        if i % 2 == 0: yield f
        i += 1
R = np.array(flow(gen())); T = json.load(open('timeline.json')); st = {s['id']: round(s['start'] * 24) for s in T['shots']}
C = eval(re.search(r'CL = (\[.*?\n.*?\n.*?\n.*?\n.*?\)\])', open('blender/clips.py').read(), re.S)[1]); tot = 0
for n, sh, a, b in C:
    q = [(f, R[(st[sh] + f) // 2 - 1]) for f in range(a, b) if (st[sh] + f) % 2 == 0 and 0 < (st[sh] + f) // 2 <= len(R)]; s = [f for f, x in q if x < 5]; tot += len(s); print(n, f'{len(s)}/{len(q)}', 'median', round(float(np.median([x for _, x in q])), 1), 'still at', s)
print('TOTAL', round(100 * tot / len(R), 1), '%')
