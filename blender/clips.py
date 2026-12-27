"""Clip list for crun. The film is two long takes; each is only split in parts for rendering (no cut is visible): frames count from the start of the video."""
import json, os
from simple import *; import film, simple
NP = {'tA': 4, 'tB': 12}; CL = []
def part(take):
    def go():
        st = getattr(simple, take)(); seen = []
        if take == 'tB': b_ = simple.F('h7_back', 'bite', 0, True) + 1; [st(f) for f in range(b_ + 2, b_ + 14)]      # where the hunter stands and the tooth starts
        def run(f):
            if not seen: simple.CH.clear(); [st(g) for g in range(max(0, f - 6), f)]; seen.append(1)                  # the camera follows the head a little late: it needs the frames before
            st(f)
        return run
    return go
for t_, a_, b_ in (('tA', 0, EA), ('tB', EA, NF)):
    n_ = NP[t_]
    for k_ in range(n_): c_ = f'{t_}{k_:02d}'; globals()[c_] = part(t_); CL.append((c_, 'v', a_ + (b_ - a_) * k_ // n_, a_ + (b_ - a_) * (k_ + 1) // n_))
CL += [('tA', 'v', 0, EA), ('tB', 'v', EA, NF)]                      # whole takes, for test pictures only
tA02b, tB08b = part('tA'), part('tB'); CL += [('tA02b', 'v', 293, 333), ('tB08b', 'v', 1308, 1341)]          # second halves, so two machines can share a part
for k_ in range(8): c_ = f'tBr{k_}'; globals()[c_] = part('tB'); CL.append((c_, 'v', 844 + 130 * k_ // 8, 844 + 130 * (k_ + 1) // 8))          # round 9: the head shrinks in plain sight
for k_ in range(8): c_ = f'tBs{k_}'; globals()[c_] = part('tB'); CL.append((c_, 'v', 911 + 63 * k_ // 8, 911 + 63 * (k_ + 1) // 8))          # camera glides back to the close view
ARCS, ZOOMS = {}, {}
PRE = lambda f: film.LIGHT[0].apply(f) if film.LIGHT[0] else None
