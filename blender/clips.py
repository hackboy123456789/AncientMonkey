"""Clip list for crun: one entry per take, frames counted from the start of the video."""
from film import *; from film2 import *; import film
_b = F('h5_bite', 'bites') + 3
CL = [('tA', 'v', 0, EA), ('tB', 'v', EA, _b), ('tC', 'v', _b, NF)]; ARCS, ZOOMS = {}, {}
PRE = lambda f: film.LIGHT[0].apply(f) if film.LIGHT[0] else None
