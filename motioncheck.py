"""Still-frame gate. Reference video: 3.5 % of frames nearly still (flow < 5 % of frame height / s, 12 fps). Same measure as the study.
usage: motioncheck.py <video.mp4> | --frames <dir with 12 fps frames per shot> [shot ...]   -> exit 1 if above LIMIT"""
import cv2, numpy as np, sys, os, glob
LIMIT = 3.5


def flow(gen, fps=12):
    prev, R = None, []
    for f in gen:
        g = cv2.cvtColor(cv2.resize(f, (144, 256), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
        if prev is not None:
            fl = cv2.calcOpticalFlowFarneback(prev, g, None, .5, 4, 21, 3, 5, 1.2, 0)
            G = cv2.GaussianBlur(g, (0, 0), 1.5); tex = np.hypot(cv2.Sobel(G, cv2.CV_32F, 1, 0), cv2.Sobel(G, cv2.CV_32F, 0, 1))
            w = (tex > np.percentile(tex, 50)) & (tex > 6)
            R.append(np.hypot(*fl[w].T).mean() / 256 * 100 * fps if w.sum() > 50 else 0)
        prev = g
    return np.array(R)


def video(p, fps=12):
    cap = cv2.VideoCapture(p); F = cap.get(5); i, nxt = 0, 0
    while True:
        ok, f = cap.read()
        if not ok: return
        if i >= nxt - 1e-6: nxt += F / fps; yield f
        i += 1


def rep(n, r):
    s = 100 * (r < 5).mean()
    print(f'{n:12s} frames {len(r):4d}  still {s:5.1f} %  median {np.median(r):5.1f}  slow at 24fps frames {[2 * int(k) for k in np.where(r < 5)[0]][:14]}')
    return (r < 5).sum(), len(r)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == '--frames':
        c = [rep(s, flow(cv2.imread(q) for q in sorted(glob.glob(f'{a[1]}/{s}/*.png')) if os.path.getsize(q) and int(os.path.basename(q)[:-4]) % 2 == 0)) for s in (a[2:] or sorted(os.listdir(a[1]))) if len(glob.glob(f'{a[1]}/{s}/*.png')) > 4]
    else:
        c = [rep(os.path.basename(a[0]), flow(video(a[0])))]
    t = 100 * sum(x for x, _ in c) / max(1, sum(n for _, n in c))
    print(f'TOTAL still {t:.1f} %  limit {LIMIT} -> {"PASS" if t <= LIMIT else "FAIL"}')
    sys.exit(int(t > LIMIT))
