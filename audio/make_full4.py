"""FOXVOICE=voiceB/<name>/voice.wav OUT=full4 python3 audio/make_full4.py : the sound of make_full3.py with another voice, plus a small bell for every sign. The upgrade signs climb the scale: 1, 2, 3, 4."""
import os, sys, json; H4 = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H4, os.path.join(H4, '..')]; OUT = os.environ.get('OUT', 'full4'); assert OUT != 'full3'
s = open(os.path.join(H4, 'make_full3.py')).read(); i = s.index('MUS = MUS[:, :NN + SR]')
bell = '''
import signs
W4 = json.load(open(os.path.join(H_, '..', os.path.dirname(os.environ.get('FOXVOICE', 'voice4/voice.wav')), 'tl.json')))['words'] if 'voiceB' in os.environ.get('FOXVOICE', '') else json.load(open(os.path.join(H_, '../story3_tl.json')))['words']
up_ = 0
for im_, a_4, b_4 in signs.make(W4):
    good = im_.kind_ in ('hook', 'small', 'tail', 'feet')
    if good: base = (65, 67, 69, 72)[up_]; up_ += 1; [M(glock(m2f(base + q), .5, r, .4), a_4 + j * .06, .20) for j, q in enumerate((0, 7, 12))]
    elif im_.kind_ in ('bad', 'heavy'): [M(brass(m2f(m_), .14, .5, r), a_4 + j * .11, .16) for j, m_ in enumerate((44, 41))]
    elif im_.kind_ != 'feet0': [M(glock(m2f(65 + q), .6, r, .4), a_4 + j * .05, .16) for j, q in enumerate((0, 4, 7, 12))]
[P(cut('sandbag', 12.48, .05, 2.9, lo=1400), food + 9 + i * 3.7, -13, .1) for i in range(5)]; C_(croc9 + 15, -3, 1.0, .2); BO(croc9 + 16, -11, 1.9)          # the beetle dances on his nose; he snaps, it hops
if os.environ.get('SWELL'):                                                                   # he stretches up tall and plops down tiny; later he swells up before he pops into the dog
    SWD = float(os.environ['SWELL'])
    P(cut('stretch', .85, .36, 1.45, lo=300, fi=.02, fo=.08), small + 2, SWD - 1, .1); P(cut('bodydirt', 3.18, .28, 1.45), small + 12.5, SWD - 3, .1)
    P(cut('stretch', 1.75, .64, 1.0, lo=250, fi=.10, fo=.03), lat - 3, SWD, .1)
WD = float(os.environ.get('WIND', '-8'))                                                    # he falls at the end: rising wind that runs into the first hit of the film, so the loop has no hole
P(cut('swish', 4.37, .34, .62, lo=700, fi=.22, fo=.004), tempo.warp(tempo.NF - 11.5), WD); P(cut('swish', 4.37, .34, .80, lo=900, fi=.10, fo=.004), tempo.warp(tempo.NF - 9.4), WD + 1); P(fall(cut('monkey_scream', .80, .8, 1.05, lo=600, fi=.10, fo=.004), 1.0, 1.10)[:int(.29 * SR)], tempo.warp(tempo.NF - 6.95), float(os.environ.get('SCRM', '-12')), .1)
'''
s = s[:i] + bell + s[i:]; s = s.replace("'full3.wav'", f"'{OUT}.wav'").replace("'full3_fx.wav'", f"'{OUT}_fx.wav'"); s = s.replace('exec(tail.', "exec(tail.replace('v * 1.12', 'v * 1.24')."); g = dict(globals()); g['__file__'] = os.path.join(H4, 'make_full3.py'); exec(compile(s, 'full4', 'exec'), g)
