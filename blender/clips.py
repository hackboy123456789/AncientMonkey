"""Clip list for crun: one long take, split in parts only for rendering. Frames count from the start of the video."""
import os
from foxfilm import *; import foxfilm
CL = []; NPART = 16; LIGHT = [None]
def part(a):
    def go():
        st = foxfilm.tA(); seen = []
        def run(f):
            if not seen: [st(g) for g in range(max(0, f - 6), f)]; seen.append(1)
            st(f)
        if a > LEAP9: [st(g) for g in range(LEAP9 - 3, LEAP9 + 1)]; 
        return run
    return go
for k_ in range(NPART): c_ = f'tA{k_:02d}'; a_ = NF * k_ // NPART; globals()[c_] = part(a_); CL.append((c_, 'v', a_, NF * (k_ + 1) // NPART))
tA = part(NF); CL.append(('tA', 'v', 0, NF))
ARCS, ZOOMS = {}, {}; PRE = lambda f: None
