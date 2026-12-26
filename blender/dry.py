"""blender -b -P dry.py -- clip : runs the acting without pictures, prints the first error"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ['QUICK'] = '1'
import traceback, clips, anim
from rcore import *
cid = sys.argv[-1]; _, s, a, b = next(c for c in clips.CL if c[0] == cid); reset(1, 4); st = getattr(clips, cid)(); bad = 0
for f in range(a, b):
    try: st(f)
    except Exception: traceback.print_exc(); print('AT', f); bad += 1
    if bad > 1: break
print('DRY', cid, a, b, 'ok' if not bad else 'BAD')
