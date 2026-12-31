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
    else: [M(glock(m2f(65 + q), .6, r, .4), a_4 + j * .05, .16) for j, q in enumerate((0, 4, 7, 12))]
'''
s = s[:i] + bell + s[i:]; s = s.replace("'full3.wav'", f"'{OUT}.wav'").replace("'full3_fx.wav'", f"'{OUT}_fx.wav'"); s = s.replace('exec(tail.', "exec(tail.replace('v * 1.12', 'v * 1.24')."); g = dict(globals()); g['__file__'] = os.path.join(H4, 'make_full3.py'); exec(compile(s, 'full4', 'exec'), g)
