import os
from foxfilm import *; import foxhook
NH = foxhook.NH; CL = []; NPART = 4
def part(a, mk=foxhook.tH):
    def go():
        st = mk(); last = [int(os.environ.get('FROM', 0)) - 1]
        def run(f):                                                                      # hanging parts swing: always play from the start, in order
            if f <= last[0] - 12: last[0] = int(os.environ.get('FROM', 0)) - 1
            for g in range(last[0] + 1, f): st(g)
            st(f); last[0] = f
        return run
    return go
for k_ in range(NPART): c_ = f'tA{k_:02d}'; a_ = NH * k_ // NPART; globals()[c_] = part(a_); CL.append((c_, 'v', a_, NH * (k_ + 1) // NPART))
import story3; tB = part(0, story3.tB); CL.append(('tB', 'v', 0, __import__('tempo').NF)); tA = part(NH); CL.append(('tA', 'v', 0, NH)); ARCS, ZOOMS = {}, {}; PRE = lambda f: None
