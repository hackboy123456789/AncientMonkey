"""Two clocks. The moves and sounds were built on the acting clock (story3_act.json, the slow voice). tempo.warp(film frame) -> acting frame, tempo.inv(acting frame) -> film frame.
They meet at the first and the last word of every sentence, with a smooth curve between them, so a faster or slower voice drives the whole film."""
import json, os, bisect
D_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); L = lambda n: json.load(open(os.path.join(D_, n)))
ACT, NEW = L('story3_act.json'), L(os.environ.get('FOXTL', 'story3_tl.json')); W = lambda w: w.lower().strip(".,!?':")
NA, NF = round(ACT['duration'] * 24), round(NEW['duration'] * 24)
def _pairs():
    a = [w for w in ACT['words'] if W(w[0]) != 'because']; b = NEW['words']; assert [W(x[0]) for x in a] == [W(x[0]) for x in b], 'words differ'; P = [(0.0, 0.0)]; first = True
    for i, (x, y) in enumerate(zip(a, b)):
        last = y[0][-1] in '.!?'
        if first or last or W(y[0]) in ('steals', 'past', 'turn', 'short', 'long', 'dogs', 'bears', 'foxes', 'wobble', 'thin', 'grandpa'):
            p = (y[1] * 24, x[1] * 24)
            if p[0] - P[-1][0] > 5 and p[1] - P[-1][1] > 5: P.append(p)
        first = last
    while NF - P[-1][0] < 4: P.pop()
    return P + [(float(NF), float(NA))]
K = _pairs()
def _mono(P):
    n = len(P); h = [P[i + 1][0] - P[i][0] for i in range(n - 1)]; d = [(P[i + 1][1] - P[i][1]) / h[i] for i in range(n - 1)]; m = [d[0]] + [2 * d[i - 1] * d[i] / (d[i - 1] + d[i]) for i in range(1, n - 1)] + [d[-1]]; X = [p[0] for p in P]
    def g(x):
        if x <= X[0]: return P[0][1] + (x - X[0]) * m[0]
        if x >= X[-1]: return P[-1][1] + (x - X[-1]) * m[-1]
        i = bisect.bisect_right(X, x) - 1; t = (x - X[i]) / h[i]; a, b = P[i][1], P[i + 1][1]
        return (2 * t ** 3 - 3 * t * t + 1) * a + (t ** 3 - 2 * t * t + t) * h[i] * m[i] + (3 * t * t - 2 * t ** 3) * b + (t ** 3 - t * t) * h[i] * m[i + 1]
    return g
warp = _mono(K)
_tab = [warp(i / 4) for i in range(NF * 4 + 1)]
def inv(t):
    if t <= 0: return t / max(.2, (_tab[4] - _tab[0]))
    i = min(len(_tab) - 2, max(0, bisect.bisect_right(_tab, t) - 1)); return (i + (t - _tab[i]) / max(1e-6, _tab[i + 1] - _tab[i])) / 4
if __name__ == '__main__':
    sp = [warp(i + 1) - warp(i) for i in range(NF)]; print('film', NF, 'acting', NA, 'speed min %.2f max %.2f' % (min(sp), max(sp))); print([(round(a), round(b), round((K[i + 1][1] - b) / (K[i + 1][0] - a), 2)) for i, (a, b) in enumerate(K[:-1])])
