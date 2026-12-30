"""Sound of the whole fox film (story 3) -> audio/full3.wav. First part: make_story3.py. Effects hang on the acting clock and are laid through tempo.inv, the music hangs on the film clock and changes with the mood."""
import os, sys; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H_, '../blender_t')); import tempo
s = open(os.path.join(H_, 'make_story3.py')).read(); s = s.replace('../story3_tl.json', '../story3_act.json').replace('D = 15.0', 'D = tempo.NF / 24').replace('i = int(f / 24 * SR)', 'i = int(tempo.inv(f) / 24 * SR)')
a_, b_ = s.index('P(np.concatenate([cut(\'birds\''), s.index('# ---- a little room'); room = s[b_:s.index('# ---- music')]; tail = s[s.index("v, q = sf.read"):]
exec(s[:a_])
SW, GR, WH = (lambda f, db, p=1.0, pan=0: P(cut('swish', 4.37, .34, p, lo=200), f, db, pan)), (lambda f, db, p=.85, a=4.84, d=1.2: P(cut('gator_growl', a, d, p, fi=.05, fo=.4), f, db, .25)), (lambda f, db, p=1.1: P(cut('whimper', 3.14, .27, p), f, db))
TH = lambda f, db, p=1.0: P(cut('padded', 6.83, .3, p), f, db); YP = lambda f, db, p=1.2: P(cut('tinybark', 8.38, .22, p), f, db); POP = lambda f, db, p=1.0: P(cut('pop', .14, .24, p), f, db); BO = lambda f, db, p=1.0: P(cut('boing', 2.83, .9, p, fo=.4), f, db); CK = lambda f, db, p=.8, d=.6: P(cut('splinter', 8.35, d, p, lo=120, fo=.15), f, db)
SCR = lambda f, db, n, a, b, p=1.1: P(fall(cut('monkey_scream', .80, 1.15, p, lo=500, fi=.02, fo=.06), a, b)[:int(n * SR)], f, db)
# ================================================ part two: the thin branch
heavy, bowl, ball, thin, bends, down5, teeth5 = w_('heavy'), w_('bowling'), w_('ball'), w_('thin'), w_('bends'), w_('down'), w_('teeth', 1); shr, W1, W2, W3 = w_('shrinks'), w_('fox', 1), w_('cat', 1), w_('kitten'); legs7, wob, slips, right7, mouth7 = w_('legs'), w_('wobble'), w_('slips'), w_('right', 1), w_('mouth'); short, tail8, long8, keep, just8, time8 = w_('short'), w_('tail'), w_('long', 1), w_('keep'), w_('just', 1), w_('time')
SLAPC = W3 + 7; FLY1 = SLAPC + 13; CH = short + 4; CH2 = time8 + 3; TOPB = keep + 5
SW(362, -4, 1.1); TH(heavy - 1, 0, .75); CK(heavy, -8, 1.0, .3)
for t in (bowl - 3, bowl + 4, ball + 1): P(cut('thumps', 14.88, .09, 1.0, fo=.04), t, -1); P(cut('creak', .15, .4, 1.0, fo=.1), t + 1, -10)
for t, g_, p_ in ((thin, -2, 1.0), (bends, 0, .85), (down5, 1, .72), (teeth5, 2, .62)): CK(t, g_, p_, .5); P(cut('trap', .56, .3, p_ * 1.1, lo=200), t, g_ - 6)
YP(thin + 4, -4); P(cut('bark_whine', 2.89, .4, 1.2, lo=400), bends + 5, -5); GR(bends + 2, -6, .8); SCR(teeth5 + 2, -7, .5, .9, 1.2)
P(fall(cut('stretch', 8.31, .5, 1.0, fi=.02, fo=.05), .8, 1.5), shr - 2, -4)
for t, p_ in ((W1, .8), (W2, 1.05), (W3, 1.45)): POP(t, 3, p_); P(cut('toonpunch', 3.05, .2, 1.2 * p_), t, -8)
YP(W1 + 3, -8, .85); P(cut('whine2', 1.0, .01, 1), W1, -60); YP(W3 + 3, -4, 1.7)
SW(SLAPC - 5, -1, .8); P(cut('smack', 14.95, .18, .8), SLAPC, 4); P(cut('toonpunch', .35, .41, .8), SLAPC, 1); P(cut('padded', 3.03, .38, .7), SLAPC, 1); BO(SLAPC + 1, -3, .8); P(cut('bear', .3, .8, 1.2, lo=100, fo=.3), SLAPC + 2, -5, .3); SCR(SLAPC + 1, -7, .45, 1.3, .9); TH(FLY1, 0, .95)
for i in range(6): P(cut('thumps', 14.88, .09, 1.7 + .12 * (i % 3), fo=.04), legs7 + i * 3.6, -5, .3 * (-1) ** i)
P(cut('creak', .15, .9, 1.3, fo=.2), wob - 3, -9); SCR(slips, -3, .55, 1.35, .85); SW(slips + 3, -3, .9); BO(slips + 9, -8, 1.2); GR(right7, -2, .8, 1.0, 1.2); P(cut('gator_hiss', 1.5, .8, .7, hi=3500, fi=.1, fo=.3), mouth7 - 3, -5); WH(right7 + 12, -5); WH(mouth7 + 6, -6, 1.3)
C_(mouth7 + 14, 1, 1.05, .2); YP(mouth7 + 16, -5, 1.6); SW(mouth7 + 10, -6, .9); SW(ball - 7, -7, 1.1); TH(ball + 1, 1, .7); POP(short, 3, 1.3); P(cut('slidewhistle', 38.9, .5, 1.1, fo=.05), short - 4, -9); SW(CH - 4, -3, .85); C_(CH, 3, .95, .2); YP(CH + 1, -4, 1.4)
P(fall(cut('stretch', 8.31, .6, .9, fi=.02, fo=.05), .7, 1.4), long8 - 8, -4); POP(long8 + 1, 2, .8); SW(TOPB - 6, -2, .9); TH(TOPB, 0, .95); SW(CH2 - 5, -3, .85); C_(CH2, 3, 1.0, .2); YP(CH2 + 2, -3, 1.5)
# ================================================ part three: lunch, the reveal, the loop
C0 = w_('now', 1) - 1; anyt, but9, food, nxt, croc9 = w_('anything'), w_('but', 3), w_('food'), w_('next'), w_('crocodile', 1); so10, feet, turn, way, tip, first, past, t10, steals, lunch, squir, still, that = w_('so', 4), w_('feet'), w_('turn', 1), w_('way'), w_('tiptoes'), w_('first'), w_('past'), w_('teeth', 2), w_('steals'), w_('lunch'), w_('lunch', end=1) + 4, w_('lunch', end=1) + 11, w_('lunch', end=1) + 18
small, ltail, back, notf, anym, mia = w_('small'), w_('long', 2), w_('backward'), w_('not', 1), w_('anymore'), w_('miacis'); and12, weird, dogs, bears, foxes = w_('and', 4), w_('weird'), w_('dogs'), w_('bears'), w_('foxes', 1); gpa, found, nice = w_('great-great-grandpa'), w_('found'), w_('nice'); GRAB, BITE3, SWAP, JUMP = steals + 3, lunch + 11, mia - 3, nice + 2
for i in range(9): P(cut('splinter', 8.35 + .01 * i, .08, 1.6, lo=600), C0 + 10 + i * 2.6, -6 - .3 * i, .4 * math.sin(i) if 'math' in globals() else 0)
SW(C0 + 2, -3, 1.2); SW(C0 + 14, -5, 1.4); YP(anyt + 9, -5, 1.3)
for i in range(4): P(cut('pant', .3 + i * .22, .14, 1.8, lo=700), but9 + 2 + i * 4, -9)
SW(food - 1, -5, .7); P(cut('gator_growl', 1.6, 1.2, .7, fi=.2, fo=.4), nxt + 3, -5, .3)
for i in range(6): P(cut('sandbag', 12.48, .05, 2.6, lo=1200), nxt + i * 3.1, -14, -.3)
P(cut('bark_whine', 2.89, .4, 1.3, lo=400), so10 - 8, -4); P(cut('creak', .15, .7, .8, fo=.1), turn - 4, -4); POP(turn, 2, 1.0); P(cut('splinter', 8.35, .3, .9), turn, -5); P(cut('creak', .15, .7, 1.1, fo=.1), way - 7, -4); POP(way, 4, 1.25); BO(way + 1, -7, 1.4)
for i in range(4): P(cut('splinter', 8.35, .07, 1.7, lo=600), tip + 6 + i * 5, -9, .1)
for i in range(4): P(cut('splinter', 8.35, .07, 1.9, lo=600), past + 2 + i * 4, -12, .1)
P(cut('gator_hiss', 1.5, 1.0, .6, hi=2500, fi=.2, fo=.3), past, -7, .3); SW(GRAB - 3, -1, 1.5); POP(GRAB, 4, 1.4); P(cut('sandbag', 12.48, .1, 1.8), GRAB, -3); P(cut('gator_growl', 1.0, .6, 1.25, fi=.03, fo=.2), GRAB + 7, -2, .3)
SW(lunch - 5, -7, 1.3); [P(cut('splinter', 8.35 + .01 * i, .07, 1.7, lo=600), lunch + 7 + i * 2, -10) for i in range(5)]; SW(BITE3 - 4, -2, .8); C_(BITE3, 4, .92, .2)
for i in range(3): P(cut('splinter', 8.35 + .05 * i, .12, 1.35, lo=900), squir + 8 + i * 4.2, -9)
YP(that - 1, -3, 1.4); TH(small + 1, -2, 1.1)
for t, p_ in ((small, 1.2), (ltail, 1.0), (back, .85)): POP(t, 1, p_)
for i in range(7): P(cut('wings', 28.9, .10, 1.2, lo=700), anym - 4 + i * 2.6, -4 + .5 * i, .3 * (-1) ** i)
POP(SWAP, 5, .62); P(cut('toonpunch', .35, .41, .7), SWAP, 0); BO(SWAP + 1, -5, .9); YP(mia + 6, -4, 1.1)
SW(mia + 7, -9, 1.4); TH(mia + 16, -4, 1.2); lat = w_('later'); [POP(t, g_, p_) for t, g_, p_ in ((lat - 9, -8, 1.5), (lat, -6, 1.35), (lat + 8, -4, 1.2))]; POP(dogs, 4, .9); P(cut('tinybark', 2.69, .23, .75), dogs + 2, 1); P(cut('tinybark', 2.69, .23, .8), dogs + 8, 0); POP(bears, 5, .5); P(cut('bear', .3, 1.0, .95, fo=.3), bears + 1, 3); CK(bears + 1, -2, .6, .6); POP(foxes, 4, 1.05); P(cut('bark_whine', 2.89, .4, 1.1, lo=400), foxes + 3, -2)
POP(gpa - 2, 2, .75); P(cut('sweet', .7, .35, 1.0), gpa - 2, -10); P(cut('gator_growl', .32, .8, .7, fi=.1, fo=.3), found + 3, -9, -.3); SW(JUMP, -5, 1.0); P(fall(cut('monkey_scream', 1.02, 1.0, 1.05, lo=500, fi=.02, fo=.02), .85, 1.1)[:int(.9 * SR)], JUMP + 8, -5)
z = [cut('birds', 11.8, 7.2, 1.0, lo=700, fi=.6, fo=.6), cut('birds', 22.0, 6.4, 1.0, lo=700, fi=.6, fo=.6)]; t = 0
while t < D: P_ = z[int(t) % 2]; i = int(t * SR); m = min(len(P_), AM.shape[1] - i); AM[:, i:i + m] += P_[:m] * 10 ** (-27 / 20); t += 5.9
exec(room)
# ================================================ music: the mood drives it. Film clock; T = acting frame -> seconds
MUS = np.zeros((2, NN + SR * 4)); T = lambda f: tempo.inv(f) / 24; r = rng(3); BPM = 156; e8 = 60 / BPM / 2
RT = (41, 41, 46, 48); MIN = (0, 3, 7, 12); MAJ = (0, 4, 7, 12)
def bed(t0, t1, mood, g=1.0, up=0):
    t, k = t0, 0; R0 = .8 * g
    while t < t1 - .03:
        bar, b = divmod(k, 8); root = RT[bar % 4] + up; ch = MAJ if mood in ('win', 'silly') else MIN
        if mood == 'sneak':
            m_ = (0, None, 7, None, 3, 7, 0, None)[b]
            if m_ is not None: M(pluck(m2f(root + m_), .7, r, .4), t, .42 * R0)
            if b % 2: M(brush(.35, r, .10), t, .20 * R0)
            if b in (3, 6): M(pluck(m2f(root + 24 + ch[(bar + b) % 4]), .5, r, .3), t, .16 * R0)
        elif mood == 'chase':
            M(pluck(m2f(root + (0, 0, 12, 0, 7, 0, 12, 10)[b]), .9, r, .3), t, .50 * R0); M(brush(.5, r, .08), t, .24 * R0); M(brush(.35, r, .06), t + e8 / 2, .16 * R0)
            if b % 4 == 2: M(snare(.75, r, .18), t, .30 * R0)
            if b in (0, 3, 6): M(brass(m2f(root + 12 + ch[(b // 3 + bar) % 3]), .13, .8, r), t, .24 * R0)
        elif mood in ('win', 'silly'):
            if b % 2 == 0: M(brass(m2f(root - (12 if b % 4 == 0 else 5)), .16, .7, r), t, .30 * R0)
            else: M(brush(.5, r, .10), t, .26 * R0); M(pluck(m2f(root + 12 + 4), .7, r, .2), t, .20 * R0)
            n_ = (12, 16, 19, 16, 24, 19, 16, 19)[(b + 3 * (bar % 2)) % 8]; M(glock(m2f(root + 24 + n_ - 12), .5, r, .5), t, .11 * R0)
            if mood == 'win' and b % 4 == 2: M(snare(.7, r, .16), t, .24 * R0)
        elif mood == 'creep':
            if b in (0, 1): M(timpani(m2f(29 + up), .8, r, .5), t, .34 * R0)
            if b == 4: M(pluck(m2f(root + (12, 13, 15, 13)[bar % 4]), .5, r, .6), t, .22 * R0)
        elif mood == 'weird':
            if b in (0, 3, 6): M(vibes(m2f(root + 24 + (0, 6, 11)[b // 3] + (bar % 2)), .6, r, .9), t, .20 * R0)
            if b % 2 == 0: M(pluck(m2f(root), .5, r, .3), t, .30 * R0)
        t += e8; k += 1
def hitb(f, ms=(41, 48, 53), g=.36, d=.22): [M(brass(m2f(m_ - 12), d, .85, r), T(f), g) for m_ in ms]; M(timpani(m2f(ms[0] - 12), .9, r, .9), T(f), .5)
def roll(f0, f1, g=.3):
    for t_, v_ in snare_roll(0, T(f1) - T(f0), .15, .8, r): M(snare(v_, r, .12), T(f0) + t_, g)
def run(f, up=True, g=.16, n=6): [M(glock(m2f(65 + (0, 2, 4, 5, 7, 9, 11, 12)[i if up else n - 1 - i]), .5, r, .4), T(f) + i * .045, g) for i in range(n)]
bed(T(B2 + 2), T(GRIN - 2), 'silly', .8); hitb(GRIN, (40, 46, 52)); bed(T(TAP - 2), T(UPW - 4), 'sneak', 1.0); hitb(UPW + 1, (41, 47, 53), .42, .4); bed(T(UPW + 12), T(LEAP), 'chase', 1.05); run(LEAP); bed(T(SL0), T(SOFA + 6), 'sneak', .7); bed(T(CLW - 4), T(P2 - 2), 'chase', .9, 2); hitb(P2, (45, 52, 57), .4); bed(T(NOW), T(heavy - 6), 'win', 1.0, 2)
bed(T(heavy), T(thin - 2), 'silly', .9); [hitb(t, (41 - i, 47 - i, 53 - i), .28 + .04 * i, .16) for i, t in enumerate((thin, bends, down5, teeth5))]; roll(shr - 8, W1 - 1, .22); [M(brass(m2f(m_), .16, .8, r), T(t), .30) for t, m_ in ((W1, 53), (W2, 57), (W3, 60))]; run(W3 + 1); bed(T(FLY1 - 3), T(slips - 2), 'silly', .9, 2)
bed(T(slips), T(time8 - 22), 'chase', 1.15); roll(slips, right7, .2); run(TOPB); bed(T(C0), T(but9 - 4), 'win', 1.1, 2); run(anyt); bed(T(but9), T(nxt - 4), 'silly', .7); hitb(nxt + 2, (38, 44, 50), .30, .5); bed(T(so10 + 3), T(way - 2), 'chase', .85, 1); hitb(way, (45, 52, 57), .34); bed(T(tip), T(past - 4), 'sneak', 1.0); bed(T(past - 2), T(GRAB - 2), 'creep', 1.3); bed(T(GRAB), T(BITE3), 'chase', 1.25, 2); hitb(BITE3); bed(T(squir), T(small - 4), 'win', 1.0, 2)
bed(T(small), T(anym - 4), 'silly', .8, 2); roll(anym - 4, SWAP - 1, .32); hitb(SWAP, (43, 55, 62, 67), .42, .6); run(SWAP + 2, n=8); bed(T(and12), T(dogs - 3), 'weird', 1.1); [hitb(t, ms, .30, .16) for t, ms in ((dogs, (43, 50, 55)), (bears, (36, 43, 48)), (foxes, (45, 52, 57)))]; bed(T(w_('so', 5) - 2), T(gpa - 4), 'silly', .8, 2); run(gpa - 2, False); bed(T(w_('and', 6)), T(JUMP), 'sneak', 1.0); run(JUMP + 2, True, n=8)
MUS = MUS[:, :NN + SR]
exec(tail.replace('story3.wav', 'full3.wav').replace('story3_fx.wav', 'full3_fx.wav').replace('-17 / 20', '-15.5 / 20'))
