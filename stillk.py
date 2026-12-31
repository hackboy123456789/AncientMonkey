"""stillk.py <dir> [pattern] : still-picture check straight on drawn pictures (every 2nd film picture = 12 a second)"""
import sys, glob, cv2, numpy as np; src = open('motioncheck.py').read(); ns = {}; exec(src[:src.index('def video(')], ns); F = sorted(glob.glob(sys.argv[1] + '/v_*.*')); G = [[]]
for a in F:
    n = int(a[-8:-4])
    if G[-1] and n - G[-1][-1][0] != 2: G.append([])
    G[-1].append((n, a))
T = []
for g in G:
    r = ns['flow'](cv2.imread(a) for _, a in g); T += [(n, x) for (n, _), x in zip(g, r)]
w = [(n, round(float(x), 1)) for n, x in T if x < 5]; print(len(T), 'steps, still %.1f %%' % (100 * len(w) / len(T)), w)
