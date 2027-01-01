"""Our own little signs: a cream tag with a green coin and a hand-drawn picture on it. signs.make() -> list of (image, first second, last second). At most one at a time."""
import math; from PIL import Image, ImageDraw, ImageFont, ImageFilter
FT = lambda n: ImageFont.truetype('/home/user/fox1/fonts/LilitaOne-Regular.ttf', n); K = 3; INK, PAPER, LEAF, SUN, RED = '#2a1a12', '#fff4d8', '#3f8f3a', '#ffcf2e', '#e8452f'
def coin(d, x, y, r, kind):
    c = RED if kind in ('bad', 'heavy') else LEAF if kind != 'name' else SUN; d.ellipse((x - r, y - r, x + r, y + r), fill=c, outline=INK, width=int(r * .12)); L = lambda p, w, f=PAPER: d.line([(x + a * r, y + b * r) for a, b in p], fill=f, width=int(w * r), joint='curve')
    dot = lambda a, b, q, f=PAPER: d.ellipse((x + (a - q) * r, y + (b - q) * r, x + (a + q) * r, y + (b + q) * r), fill=f)
    if kind in ('bad', 'heavy'): L([(0, -.55), (0, .12)], .26); dot(0, .50, .15)
    if kind == 'hook': pts = [(-.42 + .62 * math.sin(t), -.50 + .98 * (1 - math.cos(t)) * .62) for t in [i / 14 * 2.5 for i in range(15)]]; [dot(a, b, .24 - .20 * i / 14) for i, (a, b) in enumerate(pts)]; [L([p, q], .40 - .34 * i / 14) for i, (p, q) in enumerate(zip(pts, pts[1:]))]
    if kind == 'small': dot(-.34, -.08, .36); dot(.24, .18, .20); dot(.60, .32, .11)
    if kind == 'tail': pts = [(-.55 + 1.05 * t, .42 - .95 * t + .30 * math.sin(t * 5.4)) for t in [i / 16 for i in range(17)]]; [dot(a, b, .08 + .13 * math.sin(math.pi * min(1, i / 13))) for i, (a, b) in enumerate(pts)]
    if kind in ('feet', 'feet0'): d.arc((x - .55 * r, y - .55 * r, x + .55 * r, y + .55 * r), 200, 500, fill=PAPER, width=int(.20 * r)); a = math.radians(500 - 360); px, py = .46 * math.cos(a), .46 * math.sin(a); d.polygon([(x + (px + dx) * r, y + (py + dy) * r) for dx, dy in ((-.32, .10), (.16, .30), (-.02, -.26))], fill=PAPER); dot(0, .02, .17)
    if kind == 'name': dot(0, .22, .30, INK); [dot(a, b, .13, INK) for a, b in ((-.42, -.08), (-.15, -.36), (.15, -.36), (.42, -.08))]
    if kind == 'age': L([(0, -.42), (0, .02), (.30, .22)], .17)
def tag(big, small='', kind='hook', stars=None, w=None):
    f, g = FT((150 if len(big) < 5 else 108) * K), FT(62 * K); tw = max(f.getlength(big), g.getlength(small) if small else 0); H = (212 if small or stars is not None else 118) * K; W = int(tw + (H * .92) + 62 * K); im = Image.new('RGBA', (W + 40 * K, H + 60 * K), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x0, y0 = 20 * K, 20 * K
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + 10 * K, x0 + W, y0 + H + 10 * K), H * .36, fill=(20, 10, 0, 120)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6 * K)))
    d.rounded_rectangle((x0, y0, x0 + W, y0 + H), H * .36, fill=PAPER, outline=INK, width=8 * K); r = H * .40; cx = x0 + H * .56; coin(d, cx, y0 + H / 2, r, kind); tx = (cx + r + x0 + W - 22 * K) / 2
    if stars is not None:
        d.text((tx, y0 + H * .33), big, font=FT(70 * K), fill=INK, anchor='mm')
        for i in range(5): sx, sy, q = tx + (i - 2) * 50 * K, y0 + H * .72, 23 * K; d.polygon([(sx + (q if j % 2 == 0 else q * .45) * math.sin(j * math.pi / 5), sy - (q if j % 2 == 0 else q * .45) * math.cos(j * math.pi / 5)) for j in range(10)], fill=SUN if i < stars else '#d8c9a8', outline=INK, width=3 * K)
    elif small: d.text((tx, y0 + H * .25), small, font=g, fill=LEAF if kind not in ('bad', 'heavy') else RED, anchor='mm'); d.text((tx, y0 + H * .64), big, font=f, fill=INK, anchor='mm')
    else: d.text((tx, y0 + H * .5), big, font=f, fill=INK, anchor='mm')
    im = im.resize((im.width // K, im.height // K), Image.LANCZOS); im.kind_ = kind; return im
def make(W):
    """W = spoken words [word, start, end]. Every sign hangs on a word."""
    n = lambda s: s.lower().strip('.,!?'); at = lambda w, k=0: [x for x in W if n(x[0]) == w][k]
    up = lambda k, kind: tag(f'{k}/4', 'UPGRADE', kind)
    def tiny(s): q = s.resize((int(s.width * .72), int(s.height * .72)), Image.LANCZOS); q.kind_ = s.kind_; return q      # he gets small, so his sign is small too (and stays clear of his face)
    return [(up(1, 'hook'), at('hooks')[1] - .05, at('curtain')[1]), (tiny(up(2, 'small')), at('kitten')[1] + .05, at('legs')[2]), (up(3, 'tail'), at('steady')[1] - .10, at('time')[2]),
            (up(4, 'feet'), at('around')[1] + .32, at("squirrel's")[2] + .1), (tag('my-AY-sis', 'MIACIS', 'name'), at('miacis')[1] + .45, at('weird')[1]), (tag('4/4', 'UPGRADE', 'feet0'), at('great-great-grandpa')[2] - .45, at('great-great-grandpa')[2] - .12), (tag('5/4', 'UPGRADE', 'age'), at('great-great-grandpa')[2] - .12, at('found')[1])]                  # the 4 gets knocked into a 5
def draw(im, S, t, right=1046, y=262):
    """One fixed place: top right. Pops in and out, never see-through."""
    for s, a, b in S:
        if a <= t < b:
            u, v = (t - a) * 24, (b - t) * 24; knock = s.kind_ == 'age'; z = ([1.30, 1.18, 1.0, .96, 1.0] if knock else [.55, .90, 1.10, 1.04, .98])[int(u)] if u < 5 else 1.0
            if v < 3 and s.kind_ != 'feet0': z = (.45, .80, 1.06)[max(0, int(v))]
            r = 6 * math.exp(-u / 3) * math.cos(u * 1.1) + .8 * math.sin(t * 3.0); q = s.resize((int(s.width * z), int(s.height * z)), Image.LANCZOS).rotate(r, Image.BICUBIC, expand=True); im.paste(q, (right - s.width // 2 - q.width // 2, {'feet': 172, 'small': 142}.get(s.kind_, y) - q.height // 2), q)
    return im
if __name__ == '__main__':
    import json; W = json.load(open('voiceB/mix1/tl.json'))['words']; S = make(W); B = Image.new('RGB', (1500, 1160), '#7a9a5a'); [B.paste(s, (30 + 740 * (i % 2), 20 + 280 * (i // 2)), s) for i, (s, a, b) in enumerate(S)]; B.save('/tmp/claude-0/s/066324154002/scratchpad/signs.png'); print([(round(a, 2), round(b - a, 2)) for s, a, b in S])
